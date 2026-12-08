from django.contrib import admin

from .models import Vehicle, VehicleDocument


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('registration_number', 'make', 'model', 'year', 'owner')
    search_fields = ('registration_number', 'make', 'model', 'owner__username')
    list_filter = ('year', 'color')


@admin.register(VehicleDocument)
class VehicleDocumentAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'document_type', 'expiry_date')
    list_filter = ('document_type', 'expiry_date')
    search_fields = ('vehicle__registration_number',)
