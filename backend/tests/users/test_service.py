
from unittest.mock import MagicMock, Mock, patch

from users.services import (
    UserLoginService,
    UserProfileService,
    UserRegistrationService,
)


class TestUserRegistrationService:

    @patch("users.services.get_user_model")
    def test_register_user_with_validated_data(self, mock_get_user_model):
        mock_user = Mock()
        mock_get_user_model.return_value.objects.create_user.return_value = mock_user

        data = {
            "username": "lokesh",
            "email": "lokesh@example.com",
            "password": "Secure@123",
        }

        result = UserRegistrationService.register(data)

        assert result == mock_user
        mock_get_user_model.return_value.objects.create_user.assert_called_once_with(
            **data
        )


class TestUserLoginService:

    @patch("users.services.authenticate")
    def test_authenticate_valid_user(self, mock_authenticate):
        mock_user = Mock()
        mock_authenticate.return_value = mock_user

        result = UserLoginService.authenticate_user(
            "lokesh",
            "Secure@123"
        )

        assert result == mock_user
        mock_authenticate.assert_called_once_with(
            username="lokesh",
            password="Secure@123",
        )

    @patch("users.services.authenticate")
    def test_authenticate_invalid_user(self, mock_authenticate):
        mock_authenticate.return_value = None

        result = UserLoginService.authenticate_user(
            "lokesh",
            "WrongPassword"
        )

        assert result is None

    @patch("users.services.RefreshToken")
    def test_generate_tokens(self, mock_refresh_token):
        mock_refresh = MagicMock()
        mock_refresh.access_token = "access-token"
        mock_refresh.__str__.return_value = "refresh-token"
        mock_refresh_token.for_user.return_value = mock_refresh

        user = Mock()
        result = UserLoginService.generate_tokens(user)

        assert result["access"] == "access-token"
        assert result["refresh"] == "refresh-token"
        mock_refresh_token.for_user.assert_called_once_with(user)


class TestUserProfileService:

    def test_get_profile(self):
        user = Mock()

        result = UserProfileService.get_profile(user)

        assert result == user
