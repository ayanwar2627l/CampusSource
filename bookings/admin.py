from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('resource', 'student', 'booking_date', 'start_time', 'end_time', 'status')
    list_filter = ('status', 'booking_date')
    search_fields = ('resource__name', 'student__username', 'purpose')
