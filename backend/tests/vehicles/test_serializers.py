import pytest

from vehicles.models import Vehicle
from vehicles.serializers import VehicleDocumentSerializer, VehicleSerializer
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestVehicleSerializers:

    def create_user(self):
        return User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='Secure@123',
            first_name='Test',
            last_name='User',
            phone_number='9876543210',
            city='Pune',
        )

    def test_vehicle_serializer_accepts_vehicle_details(self):
        serializer = VehicleSerializer(data={
            'make': 'Honda',
            'model': 'City',
            'year': 2022,
            'registration_number': 'MH12AG7256',
            'color': 'White',
        })

        assert serializer.is_valid(), serializer.errors

    def test_vehicle_owner_is_read_only(self):
        serializer = VehicleSerializer()

        assert serializer.fields['owner'].read_only

    def test_document_serializer_accepts_expiry_details(self):
        owner = self.create_user()
        vehicle = Vehicle.objects.create(
            owner=owner,
            make='Honda',
            model='City',
            year=2022,
            registration_number='MH12AG7256',
            color='White',
        )
        serializer = VehicleDocumentSerializer(data={
            'vehicle': vehicle.pk,
            'document_type': 'puc',
            'expiry_date': '2026-12-25',
        })

        assert serializer.is_valid(), serializer.errors
