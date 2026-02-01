import os
import uuid
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .models import Reservation
from shared.http_resilience import CircuitBreaker, Bulkhead, resilient_request, CircuitOpen

INVENTORY_URL = os.getenv("INVENTORY_URL")
PAYMENT_URL = os.getenv("PAYMENT_URL")
NOTIFICATION_URL = os.getenv("NOTIFICATION_URL")

# Circuit breakers por dependencia
cb_inventory = CircuitBreaker(fail_max=4, reset_timeout_s=10)
cb_payment = CircuitBreaker(fail_max=3, reset_timeout_s=15)
cb_notification = CircuitBreaker(fail_max=3, reset_timeout_s=10)

# Bulkheads (limita concurrencia hacia dependencias lentas)
bh_payment = Bulkhead(max_concurrency=10)
bh_inventory = Bulkhead(max_concurrency=20)

async def purchase(session: AsyncSession, event_id: str, seat_number: int, email: str, amount: float):
    reservation_id = str(uuid.uuid4())
    notes: list[str] = []

    async with httpx.AsyncClient() as client:
        # 1) Reservar asiento (si inventory cae → fallo controlado)
        try:
            async with bh_inventory:
                r = await resilient_request(
                    client, cb_inventory, "POST",
                    f"{INVENTORY_URL}/reserve",
                    timeout_s=2.5,
                    json={"event_id": event_id, "seat_number": seat_number, "reservation_id": reservation_id},
                )
            data = r.json()
            if not data.get("ok"):
                return False, reservation_id, "RECHAZADO", [data.get("message", "Inventario rechazó la reserva")]
        except CircuitOpen:
            return False, reservation_id, "RECHAZADO", ["Circuito de inventario abierto (rechazo rápido)"]
        except Exception as e:
            return False, reservation_id, "RECHAZADO", [f"Inventario no disponible: {type(e).__name__}"]

        # 2) Pago (si tarda 20s → timeout + retry + circuit)
        payment_ok = True
        try:
            async with bh_payment:
                r = await resilient_request(
                    client, cb_payment, "POST",
                    f"{PAYMENT_URL}/pay",
                    timeout_s=3.0,   # clave: no cuelga 20s
                    json={"reservation_id": reservation_id, "amount": amount},
                )
            if not r.json().get("ok"):
                payment_ok = False
        except CircuitOpen:
            payment_ok = False
            notes.append("Circuito de pago abierto (fallo rápido)")
        except Exception as e:
            payment_ok = False
            notes.append(f"Pago fallido/tiempo de espera: {type(e).__name__}")

        # 3) Persistir reserva (si pago falla, guardas estado PAYMENT_FAILED)
        status = "CONFIRMADO" if payment_ok else "PAGO_FALLIDO"
        session.add(Reservation(
            reservation_id=reservation_id,
            event_id=event_id,
            seat_number=seat_number,
            email=email,
            amount=amount,
            status=status
        ))
        await session.commit()

        # 4) Notificación BEST-EFFORT (si cae, NO rompe compra)
        try:
            _ = await resilient_request(
                client, cb_notification, "POST",
                f"{NOTIFICATION_URL}/send",
                timeout_s=1.5,
                json={"email": email, "subject": "Tu reserva", "body": f"Reserva {reservation_id} - {status}"},
            )
        except Exception:
            notes.append("Notificación fallida (no crítica)")

        return True, reservation_id, status, notes

async def get_reservation(session: AsyncSession, reservation_id: str):
    res = await session.execute(select(Reservation).where(Reservation.reservation_id == reservation_id))
    r = res.scalar_one_or_none()
    if not r:
        return None
    return {
        "reservation_id": r.reservation_id,
        "event_id": r.event_id,
        "seat_number": r.seat_number,
        "email": r.email,
        "amount": r.amount,
        "status": r.status,
    }
