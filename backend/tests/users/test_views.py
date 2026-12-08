
import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient  # type: ignore

User = get_user_model()


@pytest.mark.django_db
class TestUserViews:

    def setup_method(self):
        self.client = APIClient()

    def create_user(self):
        return User.objects.create_user(
            username="lokesh",
            email="lokesh@example.com",
            password="Secure@123",
            first_name="Lokesh",
            last_name="Bhavsar",
            phone_number="9876543210",
            city="Pune"
        )

    def test_user_registration(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "first_name": "New",
                "last_name": "User",
                "phone_number": "9876543210",
                "city": "Pune",
                "password": "Secure@123"
            },
            format="json"
        )

        assert response.status_code == 201
        assert "access" in response.data
        assert "refresh" in response.data
        assert response.data["user"]["username"] == "newuser"
        assert User.objects.get(username="newuser").check_password("Secure@123")

    def test_registration_rejects_invalid_phone_number(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "first_name": "New",
                "last_name": "User",
                "phone_number": "123",
                "city": "Pune",
                "password": "Secure@123"
            },
            format="json"
        )

        assert response.status_code == 400
        assert not User.objects.filter(username="newuser").exists()

    def test_user_login(self):
        self.create_user()

        response = self.client.post(
            reverse("users:login"),
            {
                "username": "lokesh",
                "password": "Secure@123"
            },
            format="json"
        )

        assert response.status_code == 200
        assert "access" in response.data

    def test_invalid_login(self):
        self.create_user()

        response = self.client.post(
            reverse("users:login"),
            {
                "username": "lokesh",
                "password": "WrongPassword@123"
            },
            format="json"
        )

        assert response.status_code == 401

    def test_authenticated_user_profile(self):
        user = self.create_user()
        login_response = self.client.post(
            reverse("users:login"),
            {"username": user.username, "password": "Secure@123"},
            format="json",
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}"
        )

        response = self.client.get(reverse("users:profile"))

        assert response.status_code == 200
        assert response.data["username"] == "lokesh"

    def test_unauthenticated_user_profile(self):
        response = self.client.get(reverse("users:profile"))

        assert response.status_code == 401
