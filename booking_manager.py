class BookingManager:
    """Управляет бронированиями двух переговорных комнат."""

    def __init__(self, rooms: list[str]):
        self.rooms = rooms
        self.bookings = {}
        self.used_ids = set()

    def get_active_ids(self) -> list[str]:
        """Возвращает отсортированный список активных бронирований."""
        return sorted(self.bookings.keys())

    def create_booking(
        self,
        booking_id: str,
        room: str,
        start: int,
        end: int,
    ) -> str | None:
        """Создаёт бронирование или возвращает код ошибки."""

        if booking_id in self.used_ids:
            return "duplicate_id"

        if room not in self.rooms:
            return "unknown_room"

        if not (0 <= start < end <= 24):
            return "invalid_interval"

        for booking in self.bookings.values():
            if booking["room"] == room:
                if start < booking["end"] and booking["start"] < end:
                    return "overlap"

        self.bookings[booking_id] = {
            "room": room,
            "start": start,
            "end": end,
        }
        self.used_ids.add(booking_id)

        return None

    def cancel_booking(self, booking_id: str) -> str | None:
        """Отменяет активное бронирование."""

        if booking_id not in self.bookings:
            return "not_active"

        del self.bookings[booking_id]

        return None
