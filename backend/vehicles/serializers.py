import re

from rest_framework import serializers

from .models import Vehicle, VehicleDocument

REGISTRATION_NUMBER_PATTERN = re.compile(
    r'^[A-Z]{2}\d{2}[A-Z]{1,3}\d{1,4}$'
)


class VehicleSerializer(serializers.ModelSerializer):
    year = serializers.IntegerField(min_value=1886, max_value=2100)

    class Meta:
        model = Vehicle
        fields = (
            'id',
            'owner',
            'make',
            'model',
            'year',
            'registration_number',
            'color',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'owner', 'created_at', 'updated_at')

    def validate_registration_number(self, value):
        registration_number = ''.join(value.split()).upper()
        if not REGISTRATION_NUMBER_PATTERN.fullmatch(registration_number):
            raise serializers.ValidationError(
                'Enter a valid Indian vehicle registration number, '
                'for example MH12AG7256.'
            )
        return registration_number


class VehicleDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleDocument
        fields = (
            'id',
            'vehicle',
            'document_type',
            'expiry_date',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def validate_vehicle(self, vehicle):
        request = self.context.get('request')
        if request is not None and vehicle.owner_id != request.user.pk:
            raise serializers.ValidationError(
                'You can only manage documents for your own vehicles.'
            )
        return vehicle
