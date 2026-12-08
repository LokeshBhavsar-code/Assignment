from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from rest_framework import serializers  # type: ignore

User = get_user_model()

PHONE_VALIDATOR = RegexValidator(
    r'^[6-9][0-9]{9}$',
    message="Phone number must be a valid 10-digit Indian mobile number."
)
PASSWORD_VALIDATOR = RegexValidator(
    regex=r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]+$',
    message=(
        "Password must contain at least one uppercase letter, "
        "one lowercase letter, one number, and one special character."
    )
)


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'phone_number',
            'city',
            'is_active',
        )
        read_only_fields = fields


class UserRegistrationSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField(
        max_length=15,
        validators=[PHONE_VALIDATOR],
    )
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[PASSWORD_VALIDATOR],
        style={'input_type': 'password'},
    )

    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'phone_number',
            'city',
            'password',
        )
        read_only_fields = ('id',)

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
    )