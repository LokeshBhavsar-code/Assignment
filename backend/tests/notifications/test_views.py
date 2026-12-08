import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

from notifications.models import Notification
from vehicles.models import Vehicle, VehicleDocument

User = get_user_model()


@pytest.mark.django_db
class TestNotificationViews:

    def create_notification(self, username, registration_number):
        user = User.objects.create_user(
            username=username,
            email=f'{username}@example.com',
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
            registration_number=registration_number,
            color='White',
        )
        document = VehicleDocument.objects.create(
            vehicle=vehicle,
            document_type=VehicleDocument.DocumentType.PUC,
            expiry_date='2026-12-25',
        )
        notification = Notification.objects.create(
            user=user,
            document=document,
            expiry_date=document.expiry_date,
            title='PUC expires in 5 days',
            message='PUC for this vehicle expires soon.',
        )
        return user, notification

    def test_user_only_sees_their_notifications(self):
        owner, own_notification = self.create_notification('owner', 'MH12AG7256')
        self.create_notification('another', 'MH14BC1234')
        client = APIClient()
        client.force_authenticate(user=owner)

        response = client.get(reverse('notifications:list'))

        assert response.status_code == 200
        assert [item['id'] for item in response.data] == [
            own_notification.pk,
        ]

    def test_user_can_mark_their_notification_read(self):
        owner, notification = self.create_notification('owner', 'MH12AG7256')
        client = APIClient()
        client.force_authenticate(user=owner)

        response = client.post(
            reverse('notifications:mark-read', args=[notification.pk])
        )

        assert response.status_code == 200
        assert response.data['is_read']
        notification.refresh_from_db()
        assert notification.is_read

    def test_user_cannot_mark_another_users_notification_read(self):
        _, notification = self.create_notification('owner', 'MH12AG7256')
        another_user = User.objects.create_user(
            username='another',
            email='another@example.com',
            password='Secure@123',
            first_name='Another',
            last_name='User',
            phone_number='8765432109',
            city='Pune',
        )
        client = APIClient()
        client.force_authenticate(user=another_user)

        response = client.post(
            reverse('notifications:mark-read', args=[notification.pk])
        )

        assert response.status_code == 404
