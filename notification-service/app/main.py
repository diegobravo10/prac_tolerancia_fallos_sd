from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from . import chaos


app = FastAPI(title="notification-service")

class NotifyRequest(BaseModel):
    email: str
    subject: str
    body: str

@app.post("/send")
async def send(req: NotifyRequest):
    if chaos.DOWN:
        raise HTTPException(status_code=503, detail="notification service down (simulated)")
    return {"ok": True}

@app.post("/chaos/down/{enabled}")
async def chaos_down(enabled: bool):
    chaos.set_down(enabled)
    return {"down": enabled}
