
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.device import Device
from app.models.sensor_reading import SensorReading
from app.models.leakage_alert import LeakageAlert
from app.models.enums import (
    LeakageStatus,
    AlertSeverity,
    AlertStatus,
)
from app.services.road_inspection_service import (
    create_road_inspection_alert,
)


def to_utc_naive(value: datetime) -> datetime:
    """
    Convert datetime to naive UTC for consistent
    comparison with MySQL DateTime values.
    """
    if value.tzinfo is None:
        return value

    return value.astimezone(timezone.utc).replace(tzinfo=None)


def calculate_flow_difference(
    inlet_flow: float,
    outlet_flow: float,
) -> tuple[float, float]:
    """
    Calculate absolute flow difference and percentage.
    """
    difference = abs(inlet_flow - outlet_flow)

    if inlet_flow <= 0:
        return difference, 0.0

    percentage = (difference / inlet_flow) * 100

    return difference, percentage


def is_qualifying_reading(
    reading: SensorReading,
) -> bool:
    """
    Check minimum inlet flow and configured
    flow difference threshold.
    """

    if reading.inlet_flow < settings.LEAKAGE_MIN_INLET_FLOW:
        return False

    _, percentage = calculate_flow_difference(
        reading.inlet_flow,
        reading.outlet_flow,
    )

    return percentage >= settings.LEAKAGE_THRESHOLD_PERCENT


def get_qualifying_streak(
    db: Session,
    device_id: int,
    current_reading: SensorReading,
) -> list[SensorReading]:
    """
    Get consecutive qualifying readings ending at
    the current reading.

    A reading gap greater than the configured maximum
    resets the qualifying streak.
    """

    readings = (
        db.query(SensorReading)
        .filter(SensorReading.device_id == device_id)
        .order_by(SensorReading.recorded_at.desc())
        .all()
    )

    if not readings:
        return []

    # Only process the newest reading.
    if readings[0].id != current_reading.id:
        return []

    streak = []

    previous_time = None

    for reading in readings:

        if not is_qualifying_reading(reading):
            break

        current_time = to_utc_naive(reading.recorded_at)

        if previous_time is not None:

            gap_seconds = (
                previous_time - current_time
            ).total_seconds()

            if (
                gap_seconds <= 0
                or gap_seconds >
                settings.LEAKAGE_MAX_READING_GAP_SECONDS
            ):
                break

        streak.append(reading)
        previous_time = current_time

    return streak


def has_sustained_flow_difference(
    readings: list[SensorReading],
) -> bool:
    """
    Confirm minimum reading count and duration.
    """

    if len(readings) < settings.LEAKAGE_MIN_READINGS:
        return False

    newest_time = to_utc_naive(readings[0].recorded_at)

    oldest_time = to_utc_naive(readings[-1].recorded_at)

    duration_seconds = (
        newest_time - oldest_time
    ).total_seconds()

    return (
        duration_seconds
        >= settings.LEAKAGE_MIN_DURATION_SECONDS
    )


def get_alert_severity(
    difference_percentage: float,
) -> AlertSeverity:
    """
    Assign severity based on configured thresholds.
    """

    if (
        difference_percentage
        >= settings.LEAKAGE_HIGH_SEVERITY_PERCENT
    ):
        return AlertSeverity.HIGH

    return AlertSeverity.MEDIUM


def create_leakage_alert(
    db: Session,
    device: Device,
    reading: SensorReading,
    duration_seconds: float,
    reading_count: int,
) -> LeakageAlert | None:
    """
    Create a leakage alert and its linked road inspection alert.
    Prevent duplicate active leakage alerts.
    """

    existing_alert = (
        db.query(LeakageAlert)
        .filter(
            LeakageAlert.device_id == device.id,
            LeakageAlert.status == AlertStatus.ACTIVE,
        )
        .first()
    )

    if existing_alert:
        create_road_inspection_alert(
            db=db,
            leakage_alert=existing_alert,
            device=device,
            duration_seconds=duration_seconds,
            reading_count=reading_count,
        )

        db.commit()
        return None

    difference, percentage = calculate_flow_difference(
        reading.inlet_flow,
        reading.outlet_flow,
    )

    severity = get_alert_severity(percentage)

    alert = LeakageAlert(
        device_id=device.id,
        leakage_status=LeakageStatus.SUSPECTED_LEAKAGE,
        severity=severity,
        status=AlertStatus.ACTIVE,
        flow_difference=difference,
        message=(
            "Sustained inlet and outlet flow difference detected. "
            f"Measured difference: {percentage:.2f}%. "
            "Physical leakage requires inspection."
        ),
        location=device.location,
        detected_at=datetime.now(timezone.utc),
    )

    db.add(alert)
    db.flush()

    create_road_inspection_alert(
        db=db,
        leakage_alert=alert,
        device=device,
        duration_seconds=duration_seconds,
        reading_count=reading_count,
    )

    db.commit()
    db.refresh(alert)

    return alert



def process_sensor_reading(
    db: Session,
    device: Device,
    reading: SensorReading,
) -> LeakageAlert | None:
    """
    Analyze a newly stored sensor reading.

    Create a leakage alert and linked road inspection alert
    only after sustained flow difference is confirmed.
    """

    if not is_qualifying_reading(reading):
        return None

    streak = get_qualifying_streak(
        db=db,
        device_id=device.id,
        current_reading=reading,
    )

    if not has_sustained_flow_difference(streak):
        return None

    newest_time = to_utc_naive(streak[0].recorded_at)
    oldest_time = to_utc_naive(streak[-1].recorded_at)

    duration_seconds = (
        newest_time - oldest_time
    ).total_seconds()

    return create_leakage_alert(
        db=db,
        device=device,
        reading=reading,
        duration_seconds=duration_seconds,
        reading_count=len(streak),
    )
