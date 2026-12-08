import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from vehicles.models import Vehicle, VehicleDocument

User = get_user_model()


@pytest.mark.django_db
class TestVehicleModels:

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

    def create_vehicle(self, owner, registration_number='MH12AG7256'):
        return Vehicle.objects.create(
            owner=owner,
            make='Honda',
            model='City',
            year=2022,
            registration_number=registration_number,
            color='White',
        )

    def test_vehicle_is_owned_by_user(self):
        owner = self.create_user('owner')
        vehicle = self.create_vehicle(owner)

        assert vehicle.owner == owner
        assert str(vehicle) == 'MH12AG7256'

    def test_registration_number_must_be_unique(self):
        self.create_vehicle(self.create_user('first'))

        with pytest.raises(IntegrityError):
            with transaction.atomic():
                self.create_vehicle(self.create_user('second'))

    def test_vehicle_document_stores_expiry_date(self):
        vehicle = self.create_vehicle(self.create_user('owner'))
        document = VehicleDocument.objects.create(
            vehicle=vehicle,
            document_type=VehicleDocument.DocumentType.PUC,
            expiry_date='2026-12-25',
        )

        assert document.vehicle == vehicle
        assert document.get_document_type_display() == 'PUC'
