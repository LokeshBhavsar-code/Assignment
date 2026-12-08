from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Vehicle, VehicleDocument
from .serializers import VehicleDocumentSerializer, VehicleSerializer


class VehicleViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Vehicle.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class VehicleDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleDocumentSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return VehicleDocument.objects.filter(
            vehicle__owner=self.request.user
        ).select_related('vehicle')
