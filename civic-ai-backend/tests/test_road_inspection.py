
from app.models.enums import AlertSeverity
from app.services.road_inspection_service import (
    calculate_inspection_priority,
)


def test_low_severity_priority():
    result = calculate_inspection_priority(
        AlertSeverity.LOW,
        duration_seconds=60,
        reading_count=3,
    )

    assert result == AlertSeverity.LOW


def test_medium_severity_priority():
    result = calculate_inspection_priority(
        AlertSeverity.MEDIUM,
        duration_seconds=60,
        reading_count=3,
    )

    assert result == AlertSeverity.MEDIUM


def test_high_severity_priority():
    result = calculate_inspection_priority(
        AlertSeverity.HIGH,
        duration_seconds=60,
        reading_count=3,
    )

    assert result == AlertSeverity.HIGH


def test_duration_increases_priority():
    result = calculate_inspection_priority(
        AlertSeverity.LOW,
        duration_seconds=300,
        reading_count=3,
    )

    assert result == AlertSeverity.MEDIUM


def test_reading_count_increases_priority():
    result = calculate_inspection_priority(
        AlertSeverity.LOW,
        duration_seconds=60,
        reading_count=5,
    )

    assert result == AlertSeverity.MEDIUM


def test_priority_never_exceeds_high():
    result = calculate_inspection_priority(
        AlertSeverity.HIGH,
        duration_seconds=600,
        reading_count=10,
    )

    assert result == AlertSeverity.HIGH
