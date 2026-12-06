from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserRoleUpdate,
)

from app.schemas.complaint import (
    ComplaintCreate,
    ComplaintUpdate,
    ComplaintStatusUpdate,
    ComplaintResponse,
)

from app.schemas.device import (
    DeviceCreate,
    DeviceUpdate,
    DeviceResponse,
    DeviceStatusUpdate,
)

from app.schemas.sensor_reading import (
    SensorReadingCreate,
    SensorReadingResponse,
)

from app.schemas.leakage_alert import (
    LeakageAlertCreate,
    LeakageAlertStatusUpdate,
    LeakageAlertResponse,
)

from app.schemas.control_command import (
    ControlCommandCreate,
    ControlCommandStatusUpdate,
    ControlCommandResponse,
)

from app.schemas.road_inspection_alert import (
    RoadInspectionAssignRequest,
    RoadInspectionAlertResponse,
)