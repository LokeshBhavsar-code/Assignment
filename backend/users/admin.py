from django.contrib import admin

from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'first_name',
                     'last_name', 'phone_number', 'city', 
                     'is_active', 'is_staff', 'is_superuser')
    
    list_filter = ('is_active', 'is_staff', 'is_superuser')

    search_fields = ('username', 'email', 'first_name', 
                     'last_name', 'phone_number', 'city')
    
    ordering = ('username',)
