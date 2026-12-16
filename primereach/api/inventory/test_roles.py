from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import UserRole


class RoleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.service = get_user_model().objects.create_user('inventory_reader')
        cls.token = Token.objects.create(user=cls.service)
        cls.admin = UserRole.objects.create(name='Admin User', email='admin@example.com', role='Admin')
        cls.staff = UserRole.objects.create(name='Staff User', email='staff@example.com', role='Staff')

    def setUp(self):
        self.client = APIClient()

    def actor(self, email):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}', HTTP_X_PRIME_USER_EMAIL=email)

    def test_initial_super_admin_and_email_matching(self):
        self.actor('JORENLEE.LUNA@LSU.EDU.PH')
        response = self.client.get('/api/roles/me/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {'role': 'Super Admin', 'can_edit_roles': True, 'can_delete_roles': True})
        self.assertEqual(UserRole.objects.get(email='jorenlee.luna@lsu.edu.ph').name, 'Jo Renlee S. Luna')

    def test_staff_and_unassigned_google_users_are_view_only(self):
        for email in ('staff@example.com', 'new@example.com'):
            self.actor(email)
            self.assertEqual(self.client.get('/api/roles/').status_code, 200)
            self.assertEqual(self.client.get('/api/products/').status_code, 200)
            self.assertEqual(self.client.get('/api/roles/me/').data['role'], 'Staff')
            self.assertEqual(self.client.post('/api/roles/', {'name': 'Forbidden', 'email': 'no@example.com', 'role': 'Admin'}).status_code, 403)
            self.assertEqual(self.client.patch(f'/api/roles/{self.staff.pk}/', {'role': 'Super Admin'}).status_code, 403)
            self.assertEqual(self.client.delete(f'/api/roles/{self.admin.pk}/').status_code, 403)
            self.assertEqual(self.client.post('/api/brands/', {'name': 'No'}).status_code, 403)

    def test_admin_can_create_and_edit_but_cannot_delete_or_escalate(self):
        self.actor('admin@example.com')
        created = self.client.post('/api/roles/', {'name': 'New User', 'email': 'NEW@example.com', 'role': 'Staff'})
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data['email'], 'new@example.com')
        self.assertEqual(self.client.patch(f"/api/roles/{created.data['id']}/", {'role': 'Admin'}).status_code, 200)
        self.assertEqual(self.client.post('/api/brands/', {'name': 'Allowed Brand'}).status_code, 201)
        self.assertEqual(self.client.delete(f"/api/roles/{created.data['id']}/").status_code, 403)
        self.assertEqual(self.client.patch(f'/api/roles/{self.admin.pk}/', {'role': 'Super Admin'}).status_code, 400)
        super_admin = UserRole.objects.get(email='jorenlee.luna@lsu.edu.ph')
        self.assertEqual(self.client.patch(f'/api/roles/{super_admin.pk}/', {'email': 'admin@example.com'}).status_code, 400)
        self.assertEqual(self.client.post('/api/roles/', {'name': 'Elevated', 'email': 'elevated@example.com', 'role': 'Super Admin'}).status_code, 400)

    def test_super_admin_can_manage_and_delete_roles(self):
        self.actor('jorenlee.luna@lsu.edu.ph')
        response = self.client.post('/api/roles/', {'name': 'Second Owner', 'email': 'owner@example.com', 'role': 'Super Admin'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.delete(f"/api/roles/{response.data['id']}/").status_code, 204)
        self.assertEqual(self.client.delete(f'/api/roles/{self.admin.pk}/').status_code, 204)
        self.actor('admin@example.com')
        self.assertEqual(self.client.get('/api/roles/me/').data['role'], 'Staff')
        self.assertEqual(self.client.post('/api/brands/', {'name': 'Revoked'}).status_code, 403)

    def test_last_super_admin_cannot_be_deleted_or_demoted(self):
        self.actor('jorenlee.luna@lsu.edu.ph')
        member = UserRole.objects.get(email='jorenlee.luna@lsu.edu.ph')
        self.assertEqual(self.client.delete(f'/api/roles/{member.pk}/').status_code, 400)
        self.assertEqual(self.client.patch(f'/api/roles/{member.pk}/', {'role': 'Staff'}).status_code, 400)

    def test_email_validation_and_duplicate_roles(self):
        self.actor('jorenlee.luna@lsu.edu.ph')
        for values in (
            {'email': 'ADMIN@example.com', 'role': 'Admin'},
            {'email': 'invalid', 'role': 'Staff'},
            {'email': 'new@example.com', 'role': 'Owner'},
        ):
            self.assertEqual(self.client.post('/api/roles/', {'name': 'New', **values}).status_code, 400)

    def test_browser_headers_and_other_tokens_cannot_impersonate_super_admin(self):
        self.client.credentials(HTTP_X_PRIME_USER_EMAIL='jorenlee.luna@lsu.edu.ph')
        self.assertIn(self.client.get('/api/roles/').status_code, (401, 403))
        other = get_user_model().objects.create_user('ordinary', email='other@example.com')
        token = Token.objects.create(user=other)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}', HTTP_X_PRIME_USER_EMAIL='jorenlee.luna@lsu.edu.ph')
        self.assertEqual(self.client.get('/api/roles/').status_code, 403)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        self.assertEqual(self.client.get('/api/roles/').status_code, 403)
