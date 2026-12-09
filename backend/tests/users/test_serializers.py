import pytest
from django.contrib.auth import get_user_model

from users.serializer import (
    UserLoginSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
)

User = get_user_model()


def registration_data(**overrides):
    data = {
        "username": "newuser",
        "email": "new@example.com",
        "first_name": "New",
        "last_name": "User",
        "phone_number": "9876543210",
        "city": "Pune",
        "password": "Secure@123",
    }
    data.update(overrides)
    return data


@pytest.mark.django_db
class TestUserRegistrationSerializer:

    def test_accepts_valid_registration_data(self):
        serializer = UserRegistrationSerializer(data=registration_data())

        assert serializer.is_valid(), serializer.errors

    def test_rejects_invalid_phone_number(self):
        serializer = UserRegistrationSerializer(
            data=registration_data(phone_number="123")
        )

        assert not serializer.is_valid()
        assert "phone_number" in serializer.errors

    def test_rejects_invalid_email(self):
        serializer = UserRegistrationSerializer(
            data=registration_data(email="not-an-email")
        )

        assert not serializer.is_valid()
        assert "email" in serializer.errors

    def test_rejects_weak_password(self):
        serializer = UserRegistrationSerializer(
            data=registration_data(password="alllowercase")
        )

        assert not serializer.is_valid()
        assert "password" in serializer.errors

    def test_create_hashes_password(self):
        serializer = UserRegistrationSerializer(data=registration_data())
        assert serializer.is_valid(), serializer.errors

        user = serializer.save()

        assert user.check_password("Secure@123")


@pytest.mark.django_db
class TestUserProfileSerializer:

    def test_profile_includes_user_details_but_not_password(self):
        user = User.objects.create_user(**registration_data())

        data = UserProfileSerializer(user).data

        assert data["username"] == "newuser"
        assert data["phone_number"] == "9876543210"
        assert "password" not in data


class TestUserLoginSerializer:

    def test_password_is_write_only(self):
        serializer = UserLoginSerializer(
            data={"username": "newuser", "password": "Secure@123"}
        )

        assert serializer.is_valid(), serializer.errors
        assert "password" not in serializer.data