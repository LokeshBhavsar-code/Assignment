from django.conf import settings
from django.db import models


class Vehicle(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vehicles',
    )
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.PositiveSmallIntegerField()
    registration_number = models.CharField(max_length=20, unique=True)
    color = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('registration_number',)

    def __str__(self):
        return self.registration_number


class VehicleDocument(models.Model):
    class DocumentType(models.TextChoices):
        PUC = 'puc', 'PUC'
        INSURANCE = 'insurance', 'Insurance'
        LICENCE = 'licence', 'Licence'

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE,
        related_name='documents',
    )
    document_type = models.CharField(
        max_length=12,
        choices=DocumentType.choices,
    )
    expiry_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('expiry_date', 'id')
        constraints = [
            models.UniqueConstraint(
                fields=('vehicle', 'document_type'),
                name='unique_document_type_per_vehicle',
            ),
        ]

    def __str__(self):
        return f'{self.vehicle.registration_number} - {self.get_document_type_display()}'
