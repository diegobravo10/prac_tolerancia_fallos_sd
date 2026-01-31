from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from .db import Base, engine, get_db
from .schemas import PurchaseRequest, PurchaseResponse
from .service import purchase, get_reservation

app = FastAPI(title="reservation-service")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.post("/purchase", response_model=PurchaseResponse)
async def do_purchase(req: PurchaseRequest, db: AsyncSession = Depends(get_db)):
    ok, rid, status, notes = await purchase(db, req.event_id, req.seat_number, req.email, req.amount)
    return {"ok": ok, "reservation_id": rid, "status": status, "notes": notes}

@app.get("/reservation/{reservation_id}")
async def read_reservation(reservation_id: str, db: AsyncSession = Depends(get_db)):
    data = await get_reservation(db, reservation_id)
    if not data:
        raise HTTPException(status_code=404, detail="Not found")
    return data
