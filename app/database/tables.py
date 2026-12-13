from .databaseConnection import engine
from .base import Base

# Import every model
from ..models.user import User
from ..models.auth_session import AuthSession
from ..models.vehicle import Vehicle
from ..models.driving_session import DrivingSession
from ..models.telemetry import Telemetry
from ..models.diagnostic import Diagnostics
from ..models.session_summary import SessionSummary
from ..models.maintenance import Maintenance
from ..models.notification import Notification
from ..models.notification_device import NotificationDevice
from ..models.vehicle_health_assessment import (
    SystemHealthAssessment,
    VehicleHealthAssessment,
    VehicleHealthFinding,
)
# from ..models.ai_report import AIReport
# from ..models.alert import Alert


Base.metadata.create_all(bind=engine)

print("✅ All DriveSense AI tables created successfully.")