
from datetime import datetime, timedelta, timezone

from app.services.leakage_detection_service import (
    calculate_flow_difference,
    get_alert_severity,
)


def test_calculate_flow_difference():
    difference, percentage = calculate_flow_difference(
        inlet_flow=12.5,
        outlet_flow=10.0,
    )

    assert difference == 2.5
    assert percentage == 20.0


def test_calculate_flow_difference_when_inlet_is_zero():
    difference, percentage = calculate_flow_difference(
        inlet_flow=0,
        outlet_flow=0,
    )

    assert difference == 0
    assert percentage == 0


def test_high_severity():
    severity = get_alert_severity(35.0)

    assert severity.value == "HIGH"


def test_medium_severity():
    severity = get_alert_severity(20.0)

    assert severity.value == "MEDIUM"
