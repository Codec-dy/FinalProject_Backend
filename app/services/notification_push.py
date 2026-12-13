import json
import logging
import os
from pathlib import Path

import firebase_admin
from dotenv import load_dotenv
from firebase_admin.exceptions import FirebaseError
from firebase_admin import credentials, messaging
from google.auth.exceptions import DefaultCredentialsError
from sqlalchemy.orm import Session

from ..models.notification import Notification
from ..models.notification_device import NotificationDevice
from ..models.vehicle import Vehicle

logger = logging.getLogger(__name__)

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def send_notification_push(db: Session, notification: Notification) -> int:
    devices = (
        db.query(NotificationDevice)
        .join(Vehicle, Vehicle.user_id == NotificationDevice.user_id)
        .filter(Vehicle.id == notification.vehicle_id)
        .all()
    )
    if not devices:
        logger.info(
            "No push devices registered for vehicle %s",
            notification.vehicle_id,
        )
        return 0

    try:
        app = firebase_admin.get_app()
    except ValueError:
        try:
            service_account_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
            if service_account_json:
                service_account_info = json.loads(service_account_json)
                firebase_credentials = credentials.Certificate(
                    service_account_info
                )
                app = firebase_admin.initialize_app(firebase_credentials)
            else:
                app = firebase_admin.initialize_app()
        except json.JSONDecodeError:
            logger.exception(
                "FIREBASE_SERVICE_ACCOUNT_JSON is not valid JSON; notification "
                "%s was stored but push delivery failed",
                notification.id,
            )
            return 0
        except (
            DefaultCredentialsError,
            FirebaseError,
            OSError,
            TypeError,
            ValueError,
        ):
            logger.exception(
                "Firebase Admin could not initialize; notification %s was stored "
                "but push delivery failed",
                notification.id,
            )
            return 0

    sent_count = 0
    for device in devices:
        message = messaging.Message(
            notification=messaging.Notification(
                title=notification.header,
                body=notification.notes,
            ),
            data={
                "notification_id": str(notification.id),
                "event_type": notification.event_type,
                "vehicle_id": str(notification.vehicle_id),
            },
            token=device.fcm_token,
        )
        try:
            messaging.send(message, app=app)
            sent_count += 1
        except (FirebaseError, ValueError):
            logger.exception(
                "Push delivery failed for notification %s",
                notification.id,
            )

    return sent_count
