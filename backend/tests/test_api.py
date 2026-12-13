"""
Integration tests for API endpoints.
"""
import pytest
from django.test import TestCase, Client
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework import status


class APITestBase(TestCase):
    """Base test class with common setup."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com',
        )
        self.token = Token.objects.create(user=self.user)
        self.headers = {'HTTP_AUTHORIZATION': f'Token {self.token.key}'}


class DashboardAPITest(APITestBase):
    """Test Dashboard API."""

    def test_dashboard_unauthorized(self):
        response = self.client.get('/api/dashboard/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_dashboard_authorized(self):
        response = self.client.get('/api/dashboard/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('bot_status', response.json())
        self.assertIn('stats', response.json())

    def test_health_check(self):
        response = self.client.get('/api/health/')
        self.assertIn(response.status_code, [200, 503])
        self.assertIn('checks', response.json())


class PostsAPITest(APITestBase):
    """Test Posts API."""

    def test_list_posts(self):
        response = self.client.get('/api/content/posts/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_post(self):
        data = {
            'title': 'Test Post',
            'content': 'Test content',
            'status': 'draft',
        }
        response = self.client.post(
            '/api/content/posts/create/',
            data,
            content_type='application/json',
            **self.headers,
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_categories_list(self):
        response = self.client.get('/api/content/categories/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class CommentsAPITest(APITestBase):
    """Test Comments API."""

    def test_list_comments(self):
        response = self.client.get('/api/comments/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_comment_stats(self):
        response = self.client.get('/api/comments/stats/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_comments', response.json())


class SchedulerAPITest(APITestBase):
    """Test Scheduler API."""

    def test_schedule_config(self):
        response = self.client.get('/api/scheduler/config/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_schedule_status(self):
        response = self.client.get('/api/scheduler/status/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class AIAPITest(APITestBase):
    """Test AI API."""

    def test_list_providers(self):
        response = self.client.get('/api/ai/providers/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_ai_health(self):
        response = self.client.get('/api/ai/health/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class AuthAPITest(APITestBase):
    """Test Authentication API."""

    def test_login_success(self):
        data = {
            'username': 'testuser',
            'password': 'testpass123',
        }
        response = self.client.post(
            '/api/users/login/',
            data,
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.json())

    def test_login_wrong_password(self):
        data = {
            'username': 'testuser',
            'password': 'wrongpass',
        }
        response = self.client.post(
            '/api/users/login/',
            data,
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile(self):
        response = self.client.get('/api/users/profile/', **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
