from django.core.management.base import BaseCommand

from notifications.services import ExpiryNotificationService


class Command(BaseCommand):
    help = 'Create in-app notifications for vehicle documents expiring soon.'

    def handle(self, *args, **options):
        created_count = ExpiryNotificationService.create_due_notifications()
        self.stdout.write(
            self.style.SUCCESS(
                f'Created {created_count} expiry notification(s).'
            )
        )
