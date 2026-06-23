from django.contrib import admin
from .models import BusinessSettings


@admin.register(BusinessSettings)
class BusinessSettingsAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'whatsapp', 'opening_time', 'closing_time', 'active']
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('name', 'logo', 'address', 'phone', 'whatsapp', 'instagram')
        }),
        ('Horários', {
            'fields': ('opening_time', 'closing_time', 'appointment_interval_minutes', 'default_timezone')
        }),
        ('Status', {
            'fields': ('active',)
        }),
    )
