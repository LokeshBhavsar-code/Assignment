from datetime import date, timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from vehicles.models import VehicleDocument

from .models import Notification

IN_APP_REMINDER_DAYS = 5


class ExpiryNotificationService:

    @staticmethod
    def create_due_notifications(today: date | None = None) -> int:
        today = today or timezone.localdate()
        latest_reminder_date = today + timedelta(days=IN_APP_REMINDER_DAYS)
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

            if (
                days_remaining == settings.EXPIRY_REMINDER_DAYS
                and notification.email_sent_at is None
            ):
                sent_count = send_mail(
                    subject=f'Reminder: {document_name} expires in {days_remaining} days',
                    message=(
                        f'Hello {document.vehicle.owner.get_full_name() or document.vehicle.owner.username},\n\n'
                        f'The {document_name.lower()} for your vehicle '
                        f'{document.vehicle.registration_number} expires on '
                        f'{expiry_date:%d/%m/%Y}.\n\n'
                        'Please renew it before it expires.'
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[document.vehicle.owner.email],
                    fail_silently=False,
                )
                if sent_count != 1:
                    raise RuntimeError(
                        f'Could not send expiry reminder for document {document.pk}.'
                    )
                notification.email_sent_at = timezone.now()
                notification.save(update_fields=('email_sent_at',))

        return created_count
