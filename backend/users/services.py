from django.contrib.auth import authenticate, get_user_model
from rest_framework_simplejwt.tokens import RefreshToken  # type: ignore


class UserRegistrationService:

    @staticmethod
    def register(validated_data):
        User = get_user_model()
        return User.objects.create_user(**validated_data)


class UserLoginService:

    @staticmethod
    def authenticate_user(username, password):
        user = authenticate(
            username=username,
            password=password
        )

        if user is None:
            return None

        return user

    @staticmethod
    def generate_tokens(user):
        refresh = RefreshToken.for_user(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token)
        }


class UserProfileService:

    @staticmethod
    def get_profile(user):
        return user
