from pydantic import BaseModel

class ReserveRequest(BaseModel):
    event_id: str
    seat_number: int
    reservation_id: str

class ReserveResponse(BaseModel):
    ok: bool
    message: str
