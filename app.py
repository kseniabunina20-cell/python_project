from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

from booking_manager import BookingManager

manager = BookingManager(["A", "B"])

app = FastAPI(title="Meeting Room Booking API")


class BookingRequest(BaseModel):
    id: str
    room: str
    start: int
    end: int


@app.get("/state")
def get_state():
    return {"active_ids": manager.get_active_ids()}


@app.post("/bookings", status_code=201)
def create_booking(request: BookingRequest):
    error = manager.create_booking(
        request.id,
        request.room,
        request.start,
        request.end,
    )

    if error:
        status_codes = {
            "duplicate_id": 409,
            "unknown_room": 404,
            "invalid_interval": 422,
            "overlap": 409,
        }

        raise HTTPException(
            status_code=status_codes[error],
            detail=error,
        )

    return {"id": request.id}


@app.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: str):
    error = manager.cancel_booking(booking_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return Response(status_code=204)
