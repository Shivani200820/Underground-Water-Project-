from app.models.enums import UserRole, DeviceStatus


def register_test_device(client, admin_headers):
    response = client.post(
        "/api/devices/",
        headers=admin_headers,
        json={
            "device_code": "ESP32-TEST-001",
            "device_name": "Test Water Sensor",
            "location": "Main Road",
            "latitude": 18.5204,
            "longitude": 73.8567,
        },
    )

    assert response.status_code == 201

    return response.json()


def test_admin_can_register_device(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "deviceadmin@example.com",
        role=UserRole.ADMIN,
    )

    response = client.post(
        "/api/devices/",
        headers=auth_headers(admin),
        json={
            "device_code": "ESP32-001",
            "device_name": "Water Sensor 1",
            "location": "Main Road",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["device"]["device_code"] == "ESP32-001"
    assert data["device_api_key"]
    assert "api_key_hash" not in data["device"]


def test_citizen_cannot_register_device(
    client,
    create_user,
    auth_headers,
):
    citizen = create_user(
        "devicecitizen@example.com",
        role=UserRole.CITIZEN,
    )

    response = client.post(
        "/api/devices/",
        headers=auth_headers(citizen),
        json={
            "device_code": "ESP32-002",
            "device_name": "Water Sensor 2",
            "location": "Main Road",
        },
    )

    assert response.status_code == 403


def test_device_rejects_invalid_api_key(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "invaliddeviceadmin@example.com",
        role=UserRole.ADMIN,
    )

    device_data = register_test_device(
        client,
        auth_headers(admin),
    )

    device_id = device_data["device"]["id"]

    response = client.post(
        "/api/iot/heartbeat",
        headers={
            "X-Device-ID": str(device_id),
            "X-Device-API-Key": "wrong-api-key",
        },
    )

    assert response.status_code == 401


def test_device_can_send_sensor_reading(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "sensoradmin@example.com",
        role=UserRole.ADMIN,
    )

    device_data = register_test_device(
        client,
        auth_headers(admin),
    )

    device_id = device_data["device"]["id"]
    api_key = device_data["device_api_key"]

    response = client.post(
        "/api/iot/readings",
        headers={
            "X-Device-ID": str(device_id),
            "X-Device-API-Key": api_key,
        },
        json={
            "inlet_flow": 100.5,
            "outlet_flow": 95.2,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["device_id"] == device_id
    assert data["inlet_flow"] == 100.5
    assert data["outlet_flow"] == 95.2


def test_device_heartbeat_updates_online_status(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "heartbeatadmin@example.com",
        role=UserRole.ADMIN,
    )

    device_data = register_test_device(
        client,
        auth_headers(admin),
    )

    device_id = device_data["device"]["id"]
    api_key = device_data["device_api_key"]

    response = client.post(
        "/api/iot/heartbeat",
        headers={
            "X-Device-ID": str(device_id),
            "X-Device-API-Key": api_key,
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == DeviceStatus.ONLINE.value
    assert response.json()["last_seen_at"] is not None


def test_authority_can_view_sensor_readings(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "historyadmin@example.com",
        role=UserRole.ADMIN,
    )

    authority = create_user(
        "historyauthority@example.com",
        role=UserRole.AUTHORITY,
    )

    device_data = register_test_device(
        client,
        auth_headers(admin),
    )

    device_id = device_data["device"]["id"]
    api_key = device_data["device_api_key"]

    client.post(
        "/api/iot/readings",
        headers={
            "X-Device-ID": str(device_id),
            "X-Device-API-Key": api_key,
        },
        json={
            "inlet_flow": 120.0,
            "outlet_flow": 115.0,
        },
    )

    response = client.get(
        f"/api/iot/devices/{device_id}/readings",
        headers=auth_headers(authority),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["inlet_flow"] == 120.0