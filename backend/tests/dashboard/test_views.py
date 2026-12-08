import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

from vehicles.models import Vehicle

User = get_user_model()


@pytest.mark.django_db
class TestDashboardViews:

    def test_home_page_serves_the_frontend(self):
        response = APIClient().get('/')

        assert response.status_code == 200
        assert b'Vehicle details' in response.content
        assert b'/static/Frontend/app.js' in response.content

    def test_dashboard_returns_summary_for_authenticated_user(self):
        user = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='Secure@123',
            first_name='Test',
            last_name='User',
            phone_number='9876543210',
            city='Pune',
        )
        Vehicle.objects.create(
            owner=user,
            make='Honda',
            model='City',
            year=2022,
            registration_number='MH12AG7256',
            color='White',
        )
        client = APIClient()
        client.force_authenticate(user=user)

        response = client.get(reverse('dashboard:summary'))

        assert response.status_code == 200
        assert response.data == {
            'vehicle_count': 1,
            'unread_notification_count': 0,
            'recent_notifications': [],
        }

    def test_dashboard_requires_authentication(self):
        response = APIClient().get(reverse('dashboard:summary'))

        assert response.status_code == 401
