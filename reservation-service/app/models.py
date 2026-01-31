from sqlalchemy import String, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base

class Reservation(Base):
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    reservation_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    event_id: Mapped[str] = mapped_column(String(64), index=True)
    seat_number: Mapped[int] = mapped_column(Integer)
    email: Mapped[str] = mapped_column(String(120))
    amount: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(32), default="CONFIRMED")  # CONFIRMED | PAYMENT_FAILED
