import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

from vehicles.models import Vehicle, VehicleDocument

User = get_user_model()


@pytest.mark.django_db
class TestVehicleViews:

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

    def create_vehicle(self, owner, registration_number):
        return Vehicle.objects.create(
            owner=owner,
            make='Honda',
            model='City',
            year=2022,
            registration_number=registration_number,
            color='White',
        )

    def test_create_vehicle_assigns_authenticated_owner(self):
        owner = self.create_user('owner')
        client = APIClient()
        client.force_authenticate(user=owner)

        response = client.post(
            reverse('vehicles:vehicle-list'),
            {
                'make': 'Honda',
                'model': 'City',
                'year': 2022,
                'registration_number': 'MH12AG7256',
                'color': 'White',
            },
            format='json',
        )

        assert response.status_code == 201
        assert Vehicle.objects.get().owner == owner

    def test_vehicle_list_only_returns_current_users_vehicles(self):
        owner = self.create_user('owner')
        another_user = self.create_user('another')
        self.create_vehicle(owner, 'MH12AG7256')
        self.create_vehicle(another_user, 'MH14BC1234')
        client = APIClient()
        client.force_authenticate(user=owner)

        response = client.get(reverse('vehicles:vehicle-list'))

        assert response.status_code == 200
        assert [item['registration_number'] for item in response.data] == [
            'MH12AG7256',
        ]

    def test_unauthenticated_request_is_rejected(self):
        response = APIClient().get(reverse('vehicles:vehicle-list'))

        assert response.status_code == 401

    def test_owner_can_add_an_expiry_document(self):
        owner = self.create_user('owner')
        vehicle = self.create_vehicle(owner, 'MH12AG7256')
        client = APIClient()
        client.force_authenticate(user=owner)

        response = client.post(
            reverse('vehicles:vehicle-document-list'),
            {
                'vehicle': vehicle.pk,
                'document_type': 'puc',
                'expiry_date': '2026-12-25',
            },
            format='json',
        )

        assert response.status_code == 201
        assert VehicleDocument.objects.get().vehicle == vehicle

    def test_user_cannot_add_document_to_another_users_vehicle(self):
        owner = self.create_user('owner')
        another_user = self.create_user('another')
        vehicle = self.create_vehicle(owner, 'MH12AG7256')
        client = APIClient()
        client.force_authenticate(user=another_user)

        response = client.post(
            reverse('vehicles:vehicle-document-list'),
            {
                'vehicle': vehicle.pk,
                'document_type': 'puc',
                'expiry_date': '2026-12-25',
            },
            format='json',
        )

        assert response.status_code == 400
        assert not VehicleDocument.objects.exists()
