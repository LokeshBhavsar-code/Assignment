from datetime import date, timedelta

from django.utils import timezone

from vehicles.models import VehicleDocument

from .models import Notification

EXPIRY_REMINDER_DAYS = 5


class ExpiryNotificationService:

    @staticmethod
    def create_due_notifications(today: date | None = None) -> int:
        today = today or timezone.localdate()
        latest_reminder_date = today + timedelta(days=EXPIRY_REMINDER_DAYS)
        documents = VehicleDocument.objects.select_related(
            'vehicle'
        ).filter(
            expiry_date__gt=today,
            expiry_date__lte=latest_reminder_date,
        )

        created_count = 0
        for document in documents:
            expiry_date = document.expiry_date
            days_remaining = (expiry_date - today).days
            document_name = document.get_document_type_display()
            notification, created = Notification.objects.get_or_create(
                document=document,
                expiry_date=expiry_date,
                defaults={
                    'user_id': document.vehicle.owner_id,
                    'title': f'{document_name} expires in {days_remaining} days',
                    'message': (
                        f'{document_name} for vehicle '
                        f'{document.vehicle.registration_number} expires on '
                        f'{expiry_date:%d/%m/%Y}.'
                    ),
                },
            )
            if created:
                created_count += 1

        return created_count
