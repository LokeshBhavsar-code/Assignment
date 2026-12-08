from rest_framework.routers import DefaultRouter

from .views import VehicleDocumentViewSet, VehicleViewSet

app_name = 'vehicles'

router = DefaultRouter()
router.register('vehicles', VehicleViewSet, basename='vehicle')
router.register(
    'vehicle-documents',
    VehicleDocumentViewSet,
    basename='vehicle-document',
)

urlpatterns = router.urls
