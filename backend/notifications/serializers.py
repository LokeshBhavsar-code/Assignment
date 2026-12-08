from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    vehicle_registration_number = serializers.CharField(
        source='document.vehicle.registration_number',
        read_only=True,
    )
    document_type = serializers.CharField(
        source='document.get_document_type_display',
        read_only=True,
    )

    class Meta:
        model = Notification
        fields = (
            'id',
            'title',
            'message',
            'vehicle_registration_number',
            'document_type',
            'expiry_date',
            'is_read',
            'created_at',
        )
        read_only_fields = fields
