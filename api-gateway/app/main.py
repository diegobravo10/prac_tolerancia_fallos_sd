import os
import httpx
from fastapi import FastAPI, Request, HTTPException
from .rate_limit import SlidingWindowRPS
from fastapi.middleware.cors import CORSMiddleware


RESERVATION_URL = os.getenv("RESERVATION_URL")
RATE_LIMIT_RPS = int(os.getenv("RATE_LIMIT_RPS", "30"))

limiter = SlidingWindowRPS(RATE_LIMIT_RPS)
app = FastAPI(title="api-gateway")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # laboratorio — abierto
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        if not limiter.allow():
            raise HTTPException(status_code=429, detail="Gateway overloaded (rate limit)")
    return await call_next(request)

@app.post("/api/purchase")
async def purchase(payload: dict):
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{RESERVATION_URL}/purchase",
            json=payload,
            timeout=10.0   # mayor que timeout interno reservation
        )

        return r.json()


@app.get("/api/reservation/{reservation_id}")
async def get_reservation(reservation_id: str):
    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(
                f"{RESERVATION_URL}/reservation/{reservation_id}",
                timeout=3.0
            )
            return r.json()

        except httpx.RequestError:
            raise HTTPException(503, "Reservation service unavailable")


# Pasarela para activar chaos desde el frontend (opcional, útil)
@app.post("/api/chaos/inventory_crash/{enabled}")
async def chaos_inventory(enabled: bool):
    async with httpx.AsyncClient() as client:
        r = await client.post("http://inventory-service:8000/chaos/crash/%s" % str(enabled).lower())
        return r.json()

@app.post("/api/chaos/payment_latency/{seconds}")
async def chaos_payment(seconds: int):
    async with httpx.AsyncClient() as client:
        r = await client.post(f"http://payment-service:8000/chaos/latency/{seconds}")
        return r.json()

@app.post("/api/chaos/notification_down/{enabled}")
async def chaos_notification(enabled: bool):
    async with httpx.AsyncClient() as client:
        r = await client.post("http://notification-service:8000/chaos/down/%s" % str(enabled).lower())
        return r.json()
