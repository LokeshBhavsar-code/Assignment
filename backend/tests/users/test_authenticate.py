
import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient  # type: ignore
from rest_framework_simplejwt.tokens import RefreshToken  # type: ignore

User = get_user_model()


@pytest.mark.django_db
class TestJWTAuthentication:

    def setup_method(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username="lokesh",
            email="lokesh@example.com",
            password="Secure@123",
            first_name="Lokesh",
            last_name="Bhavsar",
            phone_number="9876543210",
            city="Pune"
        )

    def test_valid_access_token(self):
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.get(reverse("users:profile"))

        assert response.status_code == 200

    def test_invalid_access_token(self):
        self.client.credentials(
            HTTP_AUTHORIZATION="Bearer invalid.token.value"
        )

        response = self.client.get(reverse("users:profile"))

        assert response.status_code == 401

    def test_missing_access_token(self):
        response = self.client.get(reverse("users:profile"))

        assert response.status_code == 401

    def test_refresh_token_generation(self):
        refresh = RefreshToken.for_user(self.user)

        assert str(refresh.access_token)
        assert str(refresh)
