from django.db import models
from django.utils import timezone


class Resource(models.Model):
    RESOURCE_TYPES = [
        ('computer_lab', 'Computer Lab'),
        ('mac_lab', 'Mac Lab'),
        ('electronics_lab', 'Electronics Lab'),
        ('seminar_hall', 'Seminar Hall'),
        ('auditorium', 'Auditorium'),
        ('conference_room', 'Conference Room'),
        ('project_room', 'Project Room'),
    ]

    name = models.CharField(max_length=150)
    resource_type = models.CharField(max_length=50, choices=RESOURCE_TYPES)
    location = models.CharField(max_length=150, help_text='e.g., Block 3, Room 204')
    capacity = models.PositiveIntegerField(default=30)
    description = models.TextField(blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['resource_type', 'name']

    def __str__(self):
        return f"{self.name} ({self.location})"

    def current_active_booking(self):
        """Return the approved booking active right now, if any."""
        now = timezone.localtime()
        return self.bookings.filter(
            status='approved',
            booking_date=now.date(),
            start_time__lte=now.time(),
            end_time__gt=now.time(),
        ).select_related('student').first()

    def upcoming_approved_bookings(self):
        """Return approved bookings scheduled from now onwards."""
        now = timezone.localtime()
        return self.bookings.filter(
            status='approved',
        ).filter(
            models.Q(booking_date__gt=now.date()) |
            models.Q(booking_date=now.date(), end_time__gt=now.time())
        ).order_by('booking_date', 'start_time')

    @property
    def is_currently_available(self):
        """True if admin allows the resource and no approved booking is active right now."""
        return self.is_available and self.current_active_booking() is None
