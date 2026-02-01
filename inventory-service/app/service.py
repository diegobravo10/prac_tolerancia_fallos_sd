from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy import text
from .models import Seat

async def init_event(session: AsyncSession, event_id: str, seats: int = 10):
    # crea asientos si no existen
    res = await session.execute(select(Seat).where(Seat.event_id == event_id).limit(1))
    if res.scalar_one_or_none():
        return

    session.add_all([Seat(event_id=event_id, seat_number=i) for i in range(1, seats + 1)])
    await session.commit()

async def reserve_seat(session: AsyncSession, event_id: str, seat_number: int, reservation_id: str):
    # Bloqueo: evita que dos users reserven el mismo asiento al mismo tiempo
    # Postgres: SELECT ... FOR UPDATE
    q = select(Seat).where(
        Seat.event_id == event_id,
        Seat.seat_number == seat_number
    ).with_for_update()

    res = await session.execute(q)
    seat = res.scalar_one_or_none()
    if not seat:
        return False, "Asiento no encontrado"

    if seat.is_reserved:
        return False, "Asiento ya reservado"

    seat.is_reserved = True
    seat.reserved_by = reservation_id
    await session.commit()
    return True, "Asiento reservado"
