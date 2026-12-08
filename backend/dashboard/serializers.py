from rest_framework import serializers

from notifications.serializers import NotificationSerializer


class DashboardSummarySerializer(serializers.Serializer):
    vehicle_count = serializers.IntegerField()
    unread_notification_count = serializers.IntegerField()
    recent_notifications = NotificationSerializer(many=True)
