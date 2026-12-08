from datetime import date

import pytest
from django.contrib.auth import get_user_model

from notifications.models import Notification
from notifications.services import ExpiryNotificationService
from vehicles.models import Vehicle, VehicleDocument

User = get_user_model()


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
