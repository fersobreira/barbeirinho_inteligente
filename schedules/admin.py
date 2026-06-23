from django.contrib import admin
from .models import WorkingHour, BlockedTime


@admin.register(WorkingHour)
class WorkingHourAdmin(admin.ModelAdmin):
    list_display = ['barber', 'get_weekday_display', 'start_time', 'end_time', 'break_start', 'break_end', 'active']
    list_filter = ['barber', 'active', 'weekday']
    search_fields = ['barber__public_name']


@admin.register(BlockedTime)
class BlockedTimeAdmin(admin.ModelAdmin):
    list_display = ['barber', 'date', 'start_time', 'end_time', 'reason', 'created_by', 'created_at']
    list_filter = ['barber', 'date']
    search_fields = ['barber__public_name', 'reason']
    raw_id_fields = ['created_by']
