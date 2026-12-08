from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class AccountsTests(TestCase):
    def test_student_registration_creates_user_and_group(self):
        response = self.client.post(reverse('register'), {
            'username': 'student1',
            'first_name': 'Aryan',
            'last_name': 'Sharma',
            'email': 'aryan@example.com',
            'password1': 'CampusPass123!',
            'password2': 'CampusPass123!',
        })
        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='student1')
        self.assertTrue(user.groups.filter(name='Student').exists())
        self.assertFalse(user.is_staff)

    def test_login_sets_session_and_cookie(self):
        User.objects.create_user(username='student2', password='Password123!')
        response = self.client.post(reverse('login'), {
            'username': 'student2',
            'password': 'Password123!',
        })
        self.assertRedirects(response, reverse('resource_list'))
        self.assertEqual(self.client.session['user_role'], 'Student')
        self.assertEqual(response.cookies['campussource_user'].value, 'student2')
