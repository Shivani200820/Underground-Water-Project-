
from datetime import datetime, timedelta, timezone

from app.core.security import hash_device_api_key
from app.models.device import Device
from app.models.enums import DeviceStatus, ValveStatus, UserRole


DEVICE_API_KEY = "test-device-api-key"

def create_test_device(
    db_session,
    last_seen_at=None,
    device_code="TEST-DEVICE-001",
):
    device = Device(
        device_code=device_code,
        device_name="Test Water Device",
        location="Test Road",
        status=DeviceStatus.ONLINE,
        valve_status=ValveStatus.UNKNOWN,
        api_key_hash=hash_device_api_key(DEVICE_API_KEY),
        last_seen_at=last_seen_at or datetime.now(timezone.utc),
    )

    db_session.add(device)
    db_session.commit()
    db_session.refresh(device)

    return device

def device_headers(device):
    return {
        "X-Device-ID": str(device.id),
        "X-Device-API-Key": DEVICE_API_KEY,
    }


def test_admin_can_create_control_command(
    client, db_session, create_user, auth_headers
):
    admin = create_user("admin_control@test.com", UserRole.ADMIN)
    device = create_test_device(db_session)

    response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "OPEN",
            "reason": "Testing valve control",
        },
        headers=auth_headers(admin),
    )

    assert response.status_code == 201
    assert response.json()["action"] == "OPEN"
    assert response.json()["status"] == "PENDING"


def test_citizen_cannot_create_control_command(
    client, db_session, create_user, auth_headers
):
    citizen = create_user("citizen_control@test.com")
    device = create_test_device(db_session)

    response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "OPEN",
            "reason": "Testing valve control",
        },
        headers=auth_headers(citizen),
    )

    assert response.status_code == 403


def test_offline_device_rejects_command(
    client, db_session, create_user, auth_headers
):
    admin = create_user("offline_admin@test.com", UserRole.ADMIN)
    device = create_test_device(db_session)
    device.status = DeviceStatus.OFFLINE
    db_session.commit()

    response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "OPEN",
            "reason": "Testing offline device",
        },
        headers=auth_headers(admin),
    )

    assert response.status_code == 409


def test_stale_device_rejects_command(
    client, db_session, create_user, auth_headers
):
    admin = create_user("stale_admin@test.com", UserRole.ADMIN)

    old_heartbeat = datetime.now(timezone.utc) - timedelta(seconds=180)
    device = create_test_device(db_session, old_heartbeat)

    response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "OPEN",
            "reason": "Testing stale heartbeat",
        },
        headers=auth_headers(admin),
    )

    assert response.status_code == 409


def test_device_can_poll_acknowledge_and_report_result(
    client, db_session, create_user, auth_headers
):
    admin = create_user("workflow_admin@test.com", UserRole.ADMIN)
    device = create_test_device(db_session)

    command_response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "OPEN",
            "reason": "Testing command workflow",
        },
        headers=auth_headers(admin),
    )

    assert command_response.status_code == 201
    command_id = command_response.json()["id"]

    headers = device_headers(device)

    pending_response = client.get(
        "/api/iot/commands/pending",
        headers=headers,
    )

    assert pending_response.status_code == 200
    assert pending_response.json()["id"] == command_id

    ack_response = client.post(
        f"/api/iot/commands/{command_id}/ack",
        headers=headers,
    )

    assert ack_response.status_code == 200
    assert ack_response.json()["status"] == "ACKNOWLEDGED"

    result_response = client.post(
        f"/api/iot/commands/{command_id}/result",
        json={"actual_valve_status": "OPEN"},
        headers=headers,
    )

    assert result_response.status_code == 200
    assert result_response.json()["status"] == "COMPLETED"


def test_device_rejects_invalid_api_key(
    client, db_session, create_user, auth_headers
):
    admin = create_user("key_admin@test.com", UserRole.ADMIN)
    device = create_test_device(db_session)

    client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "OPEN",
            "reason": "Testing invalid key",
        },
        headers=auth_headers(admin),
    )

    response = client.get(
        "/api/iot/commands/pending",
        headers={
            "X-Device-ID": str(device.id),
            "X-Device-API-Key": "wrong-api-key",
        },
    )

    assert response.status_code == 401


def test_result_before_acknowledgement_is_rejected(
    client, db_session, create_user, auth_headers
):
    admin = create_user("result_admin@test.com", UserRole.ADMIN)
    device = create_test_device(db_session)

    command_response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "CLOSE",
            "reason": "Testing result validation",
        },
        headers=auth_headers(admin),
    )

    command_id = command_response.json()["id"]

    response = client.post(
        f"/api/iot/commands/{command_id}/result",
        json={"actual_valve_status": "CLOSED"},
        headers=device_headers(device),
    )

    assert response.status_code == 409


def test_device_rejects_second_unfinished_command(
    client, db_session, create_user, auth_headers
):
    admin = create_user("duplicate_admin@test.com", UserRole.ADMIN)
    device = create_test_device(db_session)

    first_response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "OPEN",
            "reason": "First control command",
        },
        headers=auth_headers(admin),
    )

    assert first_response.status_code == 201

    second_response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "CLOSE",
            "reason": "Second control command",
        },
        headers=auth_headers(admin),
    )

    assert second_response.status_code == 409

def test_unknown_device_returns_404(
    client, create_user, auth_headers
):
    admin = create_user("unknown_device_admin@test.com", UserRole.ADMIN)

    response = client.post(
        "/api/control/devices/999/commands",
        json={
            "device_id": 999,
            "action": "OPEN",
            "reason": "Test unknown device",
        },
        headers=auth_headers(admin),
    )

    assert response.status_code == 404

def test_device_cannot_acknowledge_another_devices_command(
    client, db_session, create_user, auth_headers
):
    admin = create_user("cross_device_admin@test.com", UserRole.ADMIN)

    device_one = create_test_device(
        db_session,
        device_code="TEST-DEVICE-001",
    )

    device_two = create_test_device(
        db_session,
        device_code="TEST-DEVICE-002",
    )

    command_response = client.post(
        f"/api/control/devices/{device_one.id}/commands",
        json={
            "device_id": device_one.id,
            "action": "OPEN",
            "reason": "Test cross device security",
        },
        headers=auth_headers(admin),
    )

    assert command_response.status_code == 201

    command_id = command_response.json()["id"]

    ack_response = client.post(
        f"/api/iot/commands/{command_id}/ack",
        headers=device_headers(device_two),
    )

    assert ack_response.status_code == 404


def test_mismatched_valve_result_marks_command_failed(
    client, db_session, create_user, auth_headers
):
    admin = create_user("mismatch_admin@test.com", UserRole.ADMIN)
    device = create_test_device(db_session)

    command_response = client.post(
        f"/api/control/devices/{device.id}/commands",
        json={
            "device_id": device.id,
            "action": "CLOSE",
            "reason": "Test mismatched valve result",
        },
        headers=auth_headers(admin),
    )

    assert command_response.status_code == 201
    command_id = command_response.json()["id"]

    ack_response = client.post(
        f"/api/iot/commands/{command_id}/ack",
        headers=device_headers(device),
    )

    assert ack_response.status_code == 200
    assert ack_response.json()["status"] == "ACKNOWLEDGED"

    result_response = client.post(
        f"/api/iot/commands/{command_id}/result",
        json={"actual_valve_status": "OPEN"},
        headers=device_headers(device),
    )

    assert result_response.status_code == 200
    assert result_response.json()["status"] == "FAILED"

    db_session.refresh(device)
    assert device.valve_status == ValveStatus.OPEN