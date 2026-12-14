from booking_manager import BookingManager


def test_create_booking():
    manager = BookingManager(["A", "B"])

    error = manager.create_booking("b1", "A", 10, 12)

    assert error is None
    assert manager.get_active_ids() == ["b1"]


def test_duplicate_id():
    manager = BookingManager(["A", "B"])

    manager.create_booking("b1", "A", 10, 12)
    error = manager.create_booking("b1", "B", 12, 14)

    assert error == "duplicate_id"


def test_unknown_room():
    manager = BookingManager(["A", "B"])

    error = manager.create_booking("b1", "C", 10, 12)

    assert error == "unknown_room"


def test_invalid_interval():
    manager = BookingManager(["A", "B"])

    error = manager.create_booking("b1", "A", 15, 10)

    assert error == "invalid_interval"


def test_overlap():
    manager = BookingManager(["A", "B"])

    manager.create_booking("b1", "A", 10, 12)
    error = manager.create_booking("b2", "A", 11, 13)

    assert error == "overlap"


def test_adjacent_bookings_are_allowed():
    manager = BookingManager(["A", "B"])

    manager.create_booking("b1", "A", 10, 12)
    error = manager.create_booking("b2", "A", 12, 14)

    assert error is None


def test_cancel_booking():
    manager = BookingManager(["A", "B"])

    manager.create_booking("b1", "A", 10, 12)
    error = manager.cancel_booking("b1")

    assert error is None
    assert manager.get_active_ids() == []


def test_cancel_inactive_booking():
    manager = BookingManager(["A", "B"])

    error = manager.cancel_booking("b1")

    assert error == "not_active"


def test_rejected_booking_does_not_reserve_id():
    manager = BookingManager(["A", "B"])

    manager.create_booking("b1", "A", 10, 12)
    manager.create_booking("b2", "A", 11, 13)

    error = manager.create_booking("b2", "B", 10, 12)

    assert error is None
