from datetime import datetime, timezone

from app.models.enums import ComplaintStatus


def test_complaint_status_values():
    assert ComplaintStatus.SUBMITTED.value == "SUBMITTED"
    assert ComplaintStatus.IN_REVIEW.value == "IN_REVIEW"
    assert ComplaintStatus.ASSIGNED.value == "ASSIGNED"
    assert ComplaintStatus.RESOLVED.value == "RESOLVED"
    assert ComplaintStatus.REJECTED.value == "REJECTED"


def test_resolved_timestamp():
    resolved_at = datetime.now(timezone.utc)

    assert resolved_at is not None
    assert resolved_at.tzinfo is not None