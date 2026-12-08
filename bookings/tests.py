import datetime
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from resources.models import Resource
from .models import Booking


class BookingTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='stud1', password='Password123!')
        self.admin = User.objects.create_user(username='admin1', password='Password123!', is_staff=True)
        self.resource = Resource.objects.create(
            name='Mac Lab',
            resource_type='mac_lab',
            location='Block 2, Room 105',
            capacity=30,
        )
        self.tomorrow = timezone.localdate() + datetime.timedelta(days=1)

    def test_student_can_book_and_cancel(self):
        self.client.login(username='stud1', password='Password123!')
        response = self.client.post(reverse('book_resource', args=[self.resource.pk]), {
            'booking_date': self.tomorrow.isoformat(),
            'start_time': '10:00',
            'end_time': '12:00',
            'purpose': 'iOS Workshop',
        })
        self.assertRedirects(response, reverse('my_bookings'))
        booking = Booking.objects.get(student=self.student)
        self.assertEqual(booking.status, 'pending')

        self.client.post(reverse('cancel_booking', args=[booking.pk]))
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'cancelled')

    def test_admin_can_approve_booking(self):
        booking = Booking.objects.create(
            student=self.student,
            resource=self.resource,
            booking_date=self.tomorrow,
            start_time=datetime.time(14, 0),
            end_time=datetime.time(16, 0),
            purpose='Project Demo',
        )
        self.client.login(username='admin1', password='Password123!')
        response = self.client.post(reverse('update_booking_status', args=[booking.pk, 'approved']), {
            'status': 'approved',
        })
        self.assertRedirects(response, reverse('all_bookings'))
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'approved')

        # Admin can also edit/change status later (e.g., to rejected/disapproved)
        self.client.post(reverse('update_booking_status', args=[booking.pk, 'approved']), {
            'status': 'rejected',
        })
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'rejected')

        # Student dashboard reflects the updated status
        self.client.login(username='stud1', password='Password123!')
        dash = self.client.get(reverse('resource_list'))
        self.assertContains(dash, 'Disapproved: 1')
