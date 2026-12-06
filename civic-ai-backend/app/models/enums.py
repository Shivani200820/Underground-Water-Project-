
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    CITIZEN = "CITIZEN"
    AUTHORITY = "AUTHORITY"


class ComplaintStatus(str, Enum):
    SUBMITTED = "SUBMITTED"
    IN_REVIEW = "IN_REVIEW"
    ASSIGNED = "ASSIGNED"
    RESOLVED = "RESOLVED"
    REJECTED = "REJECTED"


class DeviceStatus(str, Enum):
    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    MAINTENANCE = "MAINTENANCE"


class ValveStatus(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    UNKNOWN = "UNKNOWN"


class LeakageStatus(str, Enum):
    NORMAL = "NORMAL"
    SUSPECTED_LEAKAGE = "SUSPECTED_LEAKAGE"
    SENSOR_ERROR = "SENSOR_ERROR"


class AlertSeverity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class AlertStatus(str, Enum):
    ACTIVE = "ACTIVE"
    RESOLVED = "RESOLVED"


class ControlAction(str, Enum):
    OPEN = "OPEN"
    CLOSE = "CLOSE"


class CommandStatus(str, Enum):
    PENDING = "PENDING"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class RoadInspectionStatus(str, Enum):
    PENDING_INSPECTION = "PENDING_INSPECTION"
    ASSIGNED = "ASSIGNED"
    RESOLVED = "RESOLVED"
