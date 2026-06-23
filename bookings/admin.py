from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'customer_name', 'customer_phone', 'barber', 'service',
        'date', 'start_time', 'end_time', 'status', 'source', 'created_at'
    ]
    list_filter = ['status', 'source', 'barber', 'date']
    search_fields = ['customer_name', 'customer_phone', 'customer_email']
    raw_id_fields = ['created_by']
    date_hierarchy = 'date'
