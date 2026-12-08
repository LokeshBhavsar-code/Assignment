
import uuid

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:

    def test_user_creation(self):
        user = User.objects.create_user(
            username="lokesh",
            email="lokesh@example.com",
            password="Secure@123",
            first_name="Lokesh",
            last_name="Bhavsar",
            phone_number="9876543210",
            city="Pune"
        )

        assert user.username == "lokesh"
        assert user.email == "lokesh@example.com"

    def test_uuid_generation(self):
        user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="Secure@123",
            first_name="Test",
            last_name="User",
            phone_number="9876543210",
            city="Pune"
        )

        assert isinstance(user.id, uuid.UUID)

    def test_password_is_hashed(self):
        user = User.objects.create_user(
            username="passworduser",
            email="password@example.com",
            password="Secure@123",
            first_name="Password",
            last_name="User",
            phone_number="9876543210",
            city="Pune"
        )

        assert user.password != "Secure@123"
        assert user.check_password("Secure@123")

    def test_string_representation(self):
        user = User.objects.create_user(
            username="lokesh",
            email="lokesh@example.com",
            password="Secure@123",
            first_name="Lokesh",
            last_name="Bhavsar",
            phone_number="9876543210",
            city="Pune"
        )

        assert str(user) == "lokesh"

    def test_email_must_be_unique(self):
        User.objects.create_user(
            username="firstuser",
            email="same@example.com",
            password="Secure@123",
            first_name="First",
            last_name="User",
            phone_number="9876543210",
            city="Pune",
        )

        with pytest.raises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(
                    username="seconduser",
                    email="same@example.com",
                    password="Secure@123",
                    first_name="Second",
                    last_name="User",
                    phone_number="8765432109",
                    city="Pune",
                )
