from django.conf import settings
from django.db import models

from vehicles.models import VehicleDocument


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    document = models.ForeignKey(
        VehicleDocument,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    expiry_date = models.DateField()
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    email_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)
        constraints = [
            models.UniqueConstraint(
                fields=('document', 'expiry_date'),
                name='unique_expiry_notification_per_date',
            ),
        ]

    def __str__(self):
        return self.title
