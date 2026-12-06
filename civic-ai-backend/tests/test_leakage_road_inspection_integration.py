
from datetime import datetime, timezone
from types import SimpleNamespace

from app.models.device import Device
from app.models.enums import (
    DeviceStatus,
    ValveStatus,
    AlertSeverity,
    AlertStatus,
)
from app.models.leakage_alert import LeakageAlert
from app.models.road_inspection_alert import RoadInspectionAlert
from app.services.leakage_detection_service import create_leakage_alert


def create_test_device(db_session):
    device = Device(
        device_code="INTEGRATION-DEVICE-001",
        device_name="Integration Test Device",
        location="Main Road",
        api_key_hash="integration-test-hash",
        status=DeviceStatus.ONLINE,
        valve_status=ValveStatus.UNKNOWN,
        latitude=18.5204,
        longitude=73.8567,
    )

    db_session.add(device)
    db_session.commit()
    db_session.refresh(device)

    return device


def test_leakage_alert_automatically_creates_road_inspection(
    db_session,
):
    device = create_test_device(db_session)

    reading = SimpleNamespace(
        inlet_flow=12.5,
        outlet_flow=10.0,
    )

    alert = create_leakage_alert(
        db=db_session,
        device=device,
        reading=reading,
        duration_seconds=120,
        reading_count=3,
    )

    assert alert is not None

    inspection = (
        db_session.query(RoadInspectionAlert)
        .filter(
            RoadInspectionAlert.leakage_alert_id == alert.id
        )
        .first()
    )

    assert inspection is not None
    assert inspection.location == device.location
    assert inspection.latitude == device.latitude
    assert inspection.longitude == device.longitude
    assert inspection.status.value == "PENDING_INSPECTION"


def test_duplicate_road_inspection_alert_is_not_created(
    db_session,
):
    device = create_test_device(db_session)

    reading = SimpleNamespace(
        inlet_flow=12.5,
        outlet_flow=10.0,
    )

    first_alert = create_leakage_alert(
        db=db_session,
        device=device,
        reading=reading,
        duration_seconds=120,
        reading_count=3,
    )

    second_result = create_leakage_alert(
        db=db_session,
        device=device,
        reading=reading,
        duration_seconds=180,
        reading_count=4,
    )

    assert first_alert is not None
    assert second_result is None

    leakage_count = (
        db_session.query(LeakageAlert)
        .filter(LeakageAlert.device_id == device.id)
        .count()
    )

    inspection_count = (
        db_session.query(RoadInspectionAlert)
        .filter(
            RoadInspectionAlert.leakage_alert_id
            == first_alert.id
        )
        .count()
    )

    assert leakage_count == 1
    assert inspection_count == 1
