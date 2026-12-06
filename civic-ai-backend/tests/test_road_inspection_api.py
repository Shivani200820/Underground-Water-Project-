
from datetime import datetime, timezone

from app.models.device import Device
from app.models.leakage_alert import LeakageAlert
from app.models.road_inspection_alert import RoadInspectionAlert
from app.models.enums import (
    UserRole,
    DeviceStatus,
    ValveStatus,
    LeakageStatus,
    AlertSeverity,
    AlertStatus,
    RoadInspectionStatus,
)


def create_test_inspection(db_session, assigned_to=None):
    device = Device(
        device_code="TEST-DEVICE-001",
        device_name="Test Water Device",
        location="Main Road",
        api_key_hash="test-hash",
        status=DeviceStatus.ONLINE,
        valve_status=ValveStatus.UNKNOWN,
    )

    db_session.add(device)
    db_session.commit()
    db_session.refresh(device)

    leakage = LeakageAlert(
        device_id=device.id,
        leakage_status=LeakageStatus.SUSPECTED_LEAKAGE,
        severity=AlertSeverity.HIGH,
        status=AlertStatus.ACTIVE,
        flow_difference=2.5,
        message="Test leakage detected",
        location=device.location,
        detected_at=datetime.now(timezone.utc),
    )

    db_session.add(leakage)
    db_session.commit()
    db_session.refresh(leakage)

    inspection = RoadInspectionAlert(
        leakage_alert_id=leakage.id,
        assigned_to=assigned_to,
        severity=AlertSeverity.HIGH,
        location=device.location,
        description="Test road inspection required",
        latitude=18.5204,
        longitude=73.8567,
        status=(
            RoadInspectionStatus.ASSIGNED
            if assigned_to
            else RoadInspectionStatus.PENDING_INSPECTION
        ),
    )

    db_session.add(inspection)
    db_session.commit()
    db_session.refresh(inspection)

    return inspection


def test_admin_can_view_road_inspection_alerts(
    client, db_session, create_user, auth_headers
):
    admin = create_user(
        "road_admin@gmail.com",
        UserRole.ADMIN,
    )

    create_test_inspection(db_session)

    response = client.get(
        "/api/road-inspection/alerts",
        headers=auth_headers(admin),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_citizen_cannot_view_road_inspection_alerts(
    client, create_user, auth_headers
):
    citizen = create_user(
        "road_citizen@gmail.com",
        UserRole.CITIZEN,
    )

    response = client.get(
        "/api/road-inspection/alerts",
        headers=auth_headers(citizen),
    )

    assert response.status_code == 403


def test_admin_can_assign_inspection_to_authority(
    client, db_session, create_user, auth_headers
):
    admin = create_user(
        "assign_admin@gmail.com",
        UserRole.ADMIN,
    )

    authority = create_user(
        "road_authority@gmail.com",
        UserRole.AUTHORITY,
    )

    inspection = create_test_inspection(db_session)

    response = client.patch(
        f"/api/road-inspection/alerts/{inspection.id}/assign",
        json={"assigned_to": authority.id},
        headers=auth_headers(admin),
    )

    assert response.status_code == 200
    assert response.json()["assigned_to"] == authority.id
    assert response.json()["status"] == "ASSIGNED"


def test_authority_cannot_assign_inspection(
    client, db_session, create_user, auth_headers
):
    authority = create_user(
        "cannot_assign@gmail.com",
        UserRole.AUTHORITY,
    )

    another_authority = create_user(
        "another_authority@gmail.com",
        UserRole.AUTHORITY,
    )

    inspection = create_test_inspection(db_session)

    response = client.patch(
        f"/api/road-inspection/alerts/{inspection.id}/assign",
        json={"assigned_to": another_authority.id},
        headers=auth_headers(authority),
    )

    assert response.status_code == 403


def test_assigned_authority_can_resolve_inspection(
    client, db_session, create_user, auth_headers
):
    authority = create_user(
        "resolve_authority@gmail.com",
        UserRole.AUTHORITY,
    )

    inspection = create_test_inspection(
        db_session,
        assigned_to=authority.id,
    )

    response = client.patch(
        f"/api/road-inspection/alerts/{inspection.id}/resolve",
        headers=auth_headers(authority),
    )

    assert response.status_code == 200
    assert response.json()["status"] == "RESOLVED"
    assert response.json()["inspected_at"] is not None


def test_authority_cannot_resolve_another_authority_inspection(
    client, db_session, create_user, auth_headers
):
    authority_one = create_user(
        "authority_one@gmail.com",
        UserRole.AUTHORITY,
    )

    authority_two = create_user(
        "authority_two@gmail.com",
        UserRole.AUTHORITY,
    )

    inspection = create_test_inspection(
        db_session,
        assigned_to=authority_one.id,
    )

    response = client.patch(
        f"/api/road-inspection/alerts/{inspection.id}/resolve",
        headers=auth_headers(authority_two),
    )

    assert response.status_code == 403


def test_unknown_inspection_returns_404(
    client, create_user, auth_headers
):
    admin = create_user(
        "unknown_admin@gmail.com",
        UserRole.ADMIN,
    )

    response = client.get(
        "/api/road-inspection/alerts/9999",
        headers=auth_headers(admin),
    )

    assert response.status_code == 404
