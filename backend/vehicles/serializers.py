from rest_framework import serializers

from .models import Vehicle, VehicleDocument


class VehicleSerializer(serializers.ModelSerializer):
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
