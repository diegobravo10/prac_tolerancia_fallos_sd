from pydantic import BaseModel

class PurchaseRequest(BaseModel):
    event_id: str
    seat_number: int
    email: str
    amount: float

class PurchaseResponse(BaseModel):
    ok: bool
    reservation_id: str
    status: str
    notes: list[str] = []
