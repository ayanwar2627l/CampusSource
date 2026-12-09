import datetime
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from bookings.models import Booking
from .models import Resource


class ResourceTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='stud1', password='Password123!')
        self.admin = User.objects.create_user(username='admin1', password='Password123!', is_staff=True)
        self.lab = Resource.objects.create(
            name='AI Computer Lab',
            resource_type='computer_lab',
            location='Block 3, Room 301',
            capacity=40,
            is_available=True,
        )

    def test_search_resources(self):
        self.client.login(username='stud1', password='Password123!')
        response = self.client.get(reverse('resource_list'), {'q': 'AI'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AI Computer Lab')

    def test_admin_can_add_and_toggle_resource(self):
        self.client.login(username='admin1', password='Password123!')
        response = self.client.post(reverse('add_resource'), {
            'name': 'Seminar Hall A',
            'resource_type': 'seminar_hall',
            'location': 'Block 1, 2nd Floor',
            'capacity': 100,
            'description': 'Main seminar hall',
            'is_available': True,
        })
        self.assertRedirects(response, reverse('manage_resources'))
        self.assertTrue(Resource.objects.filter(name='Seminar Hall A').exists())

        self.client.post(reverse('toggle_availability', args=[self.lab.pk]))
        self.lab.refresh_from_db()
        self.assertFalse(self.lab.is_available)

    def test_approved_booking_marks_unavailable_until_end_time(self):
        now = timezone.localtime()
        start = (now - datetime.timedelta(minutes=10)).time().replace(second=0, microsecond=0)
        end = (now + datetime.timedelta(minutes=30)).time().replace(second=0, microsecond=0)
        if end <= start:
            return  # Skip edge case right around midnight

        booking = Booking.objects.create(
            student=self.student,
            resource=self.lab,
            booking_date=now.date(),
            start_time=start,
            end_time=end,
            purpose='Active Session',
            status='pending',
        )

        # Admin approves from manage_resources dashboard
        self.client.login(username='admin1', password='Password123!')
        response = self.client.post(reverse('update_booking_status', args=[booking.pk, 'approved']), {
            'next': 'manage_resources',
        })
        self.assertRedirects(response, reverse('manage_resources'))

        # Resource is now unavailable until end_time
        self.assertFalse(self.lab.is_currently_available)
        dash = self.client.get(reverse('manage_resources'))
        self.assertContains(dash, f"Unavailable until {end.strftime('%H:%M')}")
        # Once end_time has passed, resource becomes available again
        booking.end_time = (now - datetime.timedelta(minutes=1)).time().replace(second=0, microsecond=0)
        booking.save()
        self.assertTrue(self.lab.is_currently_available)

    def test_rag_assistant_retrieves_matching_resource(self):
        self.lab.description = '  .'
        self.lab.save()
        small_room = Resource.objects.create(
            name='Small Project Room',
            resource_type='project_room',
            location='Block 5, Room 108',
            capacity=20,
            description='Workstations for small team projects.',
        )
        self.client.login(username='stud1', password='Password123!')
        response = self.client.get(reverse('ask_assistant'), {'q': 'Where can I do machine learning for 35 students?'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AI Computer Lab')
        self.assertNotContains(response, small_room.name)
        self.assertContains(response, 'Retrieved Context:')
