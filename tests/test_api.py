import os
import subprocess
import sys

from fastapi.testclient import TestClient

from app import app, manager

client = TestClient(app)


def setup_function():
    """Очищает состояние перед каждым тестом."""
    manager.bookings.clear()
    manager.used_ids.clear()


def test_create_booking_api():
    response = client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )

    assert response.status_code == 201
    assert response.json() == {"id": "b1"}


def test_get_state_api():
    client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )

    response = client.get("/state")

    assert response.status_code == 200
    assert response.json() == {"active_ids": ["b1"]}


def test_cancel_booking_api():
    client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )

    response = client.delete("/bookings/b1")

    assert response.status_code == 204
    assert response.content == b""


def test_duplicate_id_api():
    client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )

    response = client.post(
        "/bookings",
        json={"id": "b1", "room": "B", "start": 12, "end": 14},
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "duplicate_id"}


def test_unknown_room_api():
    response = client.post(
        "/bookings",
        json={"id": "b1", "room": "C", "start": 10, "end": 12},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "unknown_room"}


def test_invalid_interval_api():
    response = client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 15, "end": 10},
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "invalid_interval"}


def test_overlap_api():
    client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )

    response = client.post(
        "/bookings",
        json={"id": "b2", "room": "A", "start": 11, "end": 13},
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "overlap"}


def test_cancel_inactive_booking_api():
    response = client.delete("/bookings/b1")

    assert response.status_code == 404
    assert response.json() == {"detail": "not_active"}


def test_missing_field_api():
    response = client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10},
    )

    assert response.status_code == 422


def test_malformed_json_api():
    response = client.post(
        "/bookings",
        content='{"id": "b1", "room": ',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422


def test_state_unchanged_after_rejected_booking():
    client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )

    response = client.post(
        "/bookings",
        json={"id": "b2", "room": "A", "start": 11, "end": 13},
    )

    assert response.status_code == 409

    state_response = client.get("/state")

    assert state_response.json() == {"active_ids": ["b1"]}


def test_empty_id_api():
    response = client.post(
        "/bookings",
        json={
            "id": "",
            "room": "A",
            "start": 10,
            "end": 12,
        },
    )

    assert response.status_code == 422


def test_invalid_id_characters_api():
    response = client.post(
        "/bookings",
        json={
            "id": "бронь!",
            "room": "A",
            "start": 10,
            "end": 12,
        },
    )

    assert response.status_code == 422


def test_float_start_is_rejected():
    response = client.post(
        "/bookings",
        json={
            "id": "b_float",
            "room": "A",
            "start": 10.5,
            "end": 12,
        },
    )

    assert response.status_code == 422


def test_string_start_is_rejected():
    response = client.post(
        "/bookings",
        json={
            "id": "b_string",
            "room": "A",
            "start": "10",
            "end": 12,
        },
    )

    assert response.status_code == 422


def test_boolean_end_is_rejected():
    response = client.post(
        "/bookings",
        json={
            "id": "b_boolean",
            "room": "A",
            "start": 10,
            "end": True,
        },
    )

    assert response.status_code == 422


def test_rejected_booking_id_can_be_reused():
    client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )

    rejected_response = client.post(
        "/bookings",
        json={"id": "b2", "room": "A", "start": 11, "end": 13},
    )

    assert rejected_response.status_code == 409

    retry_response = client.post(
        "/bookings",
        json={"id": "b2", "room": "B", "start": 10, "end": 12},
    )

    assert retry_response.status_code == 201
    assert retry_response.json() == {"id": "b2"}


def test_cancelled_booking_id_cannot_be_reused():
    create_response = client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )
    assert create_response.status_code == 201

    cancel_response = client.delete("/bookings/b1")
    assert cancel_response.status_code == 204

    retry_response = client.post(
        "/bookings",
        json={"id": "b1", "room": "B", "start": 10, "end": 12},
    )

    assert retry_response.status_code == 409
    assert retry_response.json() == {"detail": "duplicate_id"}


def test_complete_booking_scenario():
    first_response = client.post(
        "/bookings",
        json={"id": "b1", "room": "A", "start": 10, "end": 12},
    )
    assert first_response.status_code == 201

    overlap_response = client.post(
        "/bookings",
        json={"id": "b2", "room": "A", "start": 11, "end": 12},
    )
    assert overlap_response.status_code == 409
    assert overlap_response.json() == {"detail": "overlap"}

    state_response = client.get("/state")
    assert state_response.json() == {"active_ids": ["b1"]}

    adjacent_response = client.post(
        "/bookings",
        json={"id": "b3", "room": "A", "start": 12, "end": 13},
    )
    assert adjacent_response.status_code == 201

    second_room_response = client.post(
        "/bookings",
        json={"id": "b4", "room": "B", "start": 10, "end": 12},
    )
    assert second_room_response.status_code == 201

    cancel_response = client.delete("/bookings/b1")
    assert cancel_response.status_code == 204

    retry_response = client.post(
        "/bookings",
        json={"id": "b5", "room": "A", "start": 10, "end": 12},
    )
    assert retry_response.status_code == 201

    final_state = client.get("/state")
    assert final_state.json() == {
        "active_ids": ["b3", "b4", "b5"],
    }


def test_app_config_environment_variable(tmp_path):
    """Проверяет загрузку комнат из файла APP_CONFIG."""

    config_path = tmp_path / "config.json"
    config_path.write_text(
        '{"rooms": ["A"]}',
        encoding="utf-8",
    )

    project_dir = os.path.dirname(os.path.dirname(__file__))
    env = os.environ.copy()
    env["APP_CONFIG"] = str(config_path)

    script = """
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.post(
    "/bookings",
    json={"id": "b1", "room": "B", "start": 10, "end": 12},
)

assert response.status_code == 404
assert response.json() == {"detail": "unknown_room"}
"""

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=project_dir,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
