import pytest
from django.contrib.auth import get_user_model

from dashboard.services import DashboardService
from notifications.models import Notification
from vehicles.models import Vehicle, VehicleDocument

User = get_user_model()


@pytest.mark.django_db
class TestDashboardService:

    def create_user(self, username):
        return User.objects.create_user(
            username=username,
            email=f'{username}@example.com',
            password='Secure@123',
            first_name='Test',
            last_name='User',
            phone_number='9876543210',
            city='Pune',
        )

    def test_summary_counts_only_current_users_data(self):
        owner = self.create_user('owner')
        another_user = self.create_user('another')
        vehicle = Vehicle.objects.create(
            owner=owner,
            make='Honda',
            model='City',
            year=2022,
            registration_number='MH12AG7256',
            color='White',
        )
        document = VehicleDocument.objects.create(
            vehicle=vehicle,
            document_type=VehicleDocument.DocumentType.PUC,
            expiry_date='2026-12-25',
        )
        Notification.objects.create(
            user=owner,
            document=document,
            expiry_date=document.expiry_date,
            title='PUC expires soon',
            message='PUC expires soon.',
        )
        Vehicle.objects.create(
            owner=another_user,
            make='Honda',
            model='City',
            year=2022,
            registration_number='MH14BC1234',
            color='White',
        )

        summary = DashboardService.get_summary(owner)

        assert summary['vehicle_count'] == 1
        assert summary['unread_notification_count'] == 1
        assert len(summary['recent_notifications']) == 1
