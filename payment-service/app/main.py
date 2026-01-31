import asyncio
from fastapi import FastAPI
from pydantic import BaseModel
from . import chaos


app = FastAPI(title="payment-service")

class PayRequest(BaseModel):
    reservation_id: str
    amount: float

@app.post("/pay")
async def pay(req: PayRequest):
    if chaos.LATENCY_S > 0:
        await asyncio.sleep(chaos.LATENCY_S)
    return {"ok": True, "payment_id": f"PAY-{req.reservation_id}"}

@app.post("/chaos/latency/{seconds}")
async def chaos_latency(seconds: int):
    chaos.set_latency(seconds)
    return {"latency_s": seconds}

