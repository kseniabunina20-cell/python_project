import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field, StrictInt

from booking_manager import BookingManager

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = Path(
    os.environ.get(
        "APP_CONFIG",
        BASE_DIR / "examples" / "config.json",
    )
)

if not CONFIG_PATH.is_absolute():
    CONFIG_PATH = BASE_DIR / CONFIG_PATH

with CONFIG_PATH.open(encoding="utf-8") as config_file:
    config = json.load(config_file)

manager = BookingManager(config["rooms"])

app = FastAPI(title="Meeting Room Booking API")


class BookingRequest(BaseModel):
    id: str = Field(pattern=r"^[a-zA-Z0-9_-]+$")
    room: str
    start: StrictInt
    end: StrictInt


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
