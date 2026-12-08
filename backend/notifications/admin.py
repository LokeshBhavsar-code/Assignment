from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'expiry_date', 'is_read', 'created_at')
    list_filter = ('is_read', 'expiry_date')
    search_fields = ('title', 'user__username', 'document__vehicle__registration_number')
