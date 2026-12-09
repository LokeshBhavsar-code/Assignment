from datetime import date

import django
import pytest
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import override_settings
from notifications.models import Notification
from notifications.services import ExpiryNotificationService
from vehicles.models import Vehicle, VehicleDocument

User = get_user_model()
MAIL_BACKEND_SETTINGS = (
    {
        'MAILERS': {
            'default': {
                'BACKEND': 'django.core.mail.backends.locmem.EmailBackend',
            },
        },
    }
    if django.VERSION >= (6, 1)
    else {
        'EMAIL_BACKEND': 'django.core.mail.backends.locmem.EmailBackend',
    }
)


@pytest.mark.django_db
class TestExpiryNotificationService:

    def create_document(self, expiry_date):
        user = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='Secure@123',
            first_name='Test',
            last_name='User',
            phone_number='9876543210',
            city='Pune',
        )
        vehicle = Vehicle.objects.create(
            owner=user,
            make='Honda',
            model='City',
            year=2022,
            registration_number='MH12AG7256',
            color='White',
        )
        return VehicleDocument.objects.create(
            vehicle=vehicle,
            document_type=VehicleDocument.DocumentType.PUC,
            expiry_date=expiry_date,
        )

    def test_creates_one_reminder_in_five_day_window(self):
        self.create_document(date(2026, 12, 25))
        today = date(2026, 12, 20)

        created_count = ExpiryNotificationService.create_due_notifications(today)

        notification = Notification.objects.get()
        assert created_count == 1
        assert notification.title == 'PUC expires in 5 days'
        assert 'MH12AG7256' in notification.message
        assert notification.expiry_date == date(2026, 12, 25)

    def test_does_not_duplicate_a_reminder(self):
        self.create_document(date(2026, 12, 25))
        today = date(2026, 12, 20)

        first_count = ExpiryNotificationService.create_due_notifications(today)
        second_count = ExpiryNotificationService.create_due_notifications(today)

        assert first_count == 1
        assert second_count == 0
        assert Notification.objects.count() == 1

    def test_does_not_notify_for_expiry_more_than_five_days_away(self):
        self.create_document(date(2026, 12, 26))

        created_count = ExpiryNotificationService.create_due_notifications(
            date(2026, 12, 20)
        )

        assert created_count == 0
        assert not Notification.objects.exists()

    @override_settings(
        **MAIL_BACKEND_SETTINGS,
        DEFAULT_FROM_EMAIL='reminders@example.com',
        EXPIRY_REMINDER_DAYS=2,
    )
    def test_sends_one_email_two_days_before_expiry(self):
        self.create_document(date(2026, 12, 25))

        created_count = ExpiryNotificationService.create_due_notifications(
            date(2026, 12, 23)
        )
        notification = Notification.objects.get()

        assert created_count == 1
        assert len(mail.outbox) == 1
        assert mail.outbox[0].from_email == 'reminders@example.com'
        assert mail.outbox[0].to == ['owner@example.com']
        assert 'MH12AG7256' in mail.outbox[0].body
        assert notification.email_sent_at is not None

        ExpiryNotificationService.create_due_notifications(date(2026, 12, 23))

        assert len(mail.outbox) == 1

    @override_settings(
        **MAIL_BACKEND_SETTINGS,
        EXPIRY_REMINDER_DAYS=2,
    )
    def test_does_not_send_email_outside_configured_reminder_day(self):
        self.create_document(date(2026, 12, 25))

        ExpiryNotificationService.create_due_notifications(date(2026, 12, 22))

        assert mail.outbox == []
        assert Notification.objects.get().email_sent_at is None

    @override_settings(EXPIRY_REMINDER_DAYS=2)
    def test_failed_email_is_reported_and_not_marked_as_sent(self, monkeypatch):
        from notifications import services

        document = self.create_document(date(2026, 12, 25))
        monkeypatch.setattr(services, 'send_mail', lambda **kwargs: 0)

        with pytest.raises(RuntimeError, match='Could not send expiry reminder'):
            ExpiryNotificationService.create_due_notifications(date(2026, 12, 23))

        assert Notification.objects.get(document=document).email_sent_at is None
