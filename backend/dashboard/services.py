from vehicles.models import Vehicle

from notifications.models import Notification


class DashboardService:

    @staticmethod
    def get_summary(user):
        recent_notifications = Notification.objects.filter(
            user=user
        ).select_related(
            'document__vehicle'
        ).order_by(
            '-created_at'
        )[:5]

        return {
            'vehicle_count': Vehicle.objects.filter(owner=user).count(),
            'unread_notification_count': Notification.objects.filter(
                user=user,
                is_read=False,
            ).count(),
            'recent_notifications': recent_notifications,
        }
