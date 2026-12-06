
from pydantic import BaseModel


class ComplaintStatistics(BaseModel):
    total_complaints: int
    pending_complaints: int
    resolved_complaints: int
    rejected_complaints: int


class DeviceStatistics(BaseModel):
    total_devices: int
    online_devices: int
    offline_devices: int
    maintenance_devices: int


class LeakageStatistics(BaseModel):
    total_leakage_alerts: int
    active_leakage_alerts: int
    resolved_leakage_alerts: int


class RoadInspectionStatistics(BaseModel):
    total_road_inspections: int
    pending_road_inspections: int
    resolved_road_inspections: int


class DashboardOverview(BaseModel):
    total_complaints: int
    pending_complaints: int
    resolved_complaints: int
    rejected_complaints: int

    total_devices: int
    online_devices: int
    offline_devices: int
    maintenance_devices: int

    total_leakage_alerts: int
    active_leakage_alerts: int
    resolved_leakage_alerts: int

    total_road_inspections: int
    pending_road_inspections: int
    resolved_road_inspections: int
