from django.contrib import admin
from .models import Barber


@admin.register(Barber)
class BarberAdmin(admin.ModelAdmin):
    list_display = ['public_name', 'user', 'phone', 'active', 'can_manage_own_schedule', 'created_at']
    list_filter = ['active', 'can_manage_own_schedule']
    search_fields = ['public_name', 'user__username', 'user__email', 'phone']
    raw_id_fields = ['user']
