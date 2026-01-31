from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from .db import Base, engine, get_db
from .schemas import ReserveRequest, ReserveResponse
from .service import init_event, reserve_seat
from .chaos import set_crash, check_crash

app = FastAPI(title="inventory-service")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.post("/init/{event_id}")
async def init(event_id: str, db: AsyncSession = Depends(get_db)):
    check_crash()
    await init_event(db, event_id=event_id, seats=10)
    return {"ok": True}

@app.post("/reserve", response_model=ReserveResponse)
async def reserve(req: ReserveRequest, db: AsyncSession = Depends(get_db)):
    check_crash()
    ok, msg = await reserve_seat(db, req.event_id, req.seat_number, req.reservation_id)
    return {"ok": ok, "message": msg}

# Chaos endpoint
@app.post("/chaos/crash/{enabled}")
async def chaos_crash(enabled: bool):
    set_crash(enabled)
    return {"crash": enabled}
