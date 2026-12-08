import pytest
from django.contrib.auth import get_user_model

from notifications.models import Notification
from notifications.serializers import NotificationSerializer
from vehicles.models import Vehicle, VehicleDocument

User = get_user_model()


@pytest.mark.django_db
def test_notification_serializer_includes_vehicle_and_document():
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
        message='PUC for MH12AG7256 expires on 25/12/2026.',
    )

    data = NotificationSerializer(notification).data

    assert data['vehicle_registration_number'] == 'MH12AG7256'
    assert data['document_type'] == 'PUC'
