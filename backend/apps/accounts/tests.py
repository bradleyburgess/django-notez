from django.test import TestCase

from apps.accounts.models import User


class UserModelTest(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(email="user@example.com", password="testpass123")
        self.assertEqual(user.email, "user@example.com")
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password("testpass123"))

    def test_create_user_no_email_raises(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="testpass123")

    def test_create_superuser(self):
        user = User.objects.create_superuser(email="admin@example.com", password="testpass123")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_create_superuser_not_staff_raises(self):
        with self.assertRaises(ValueError):
            User.objects.create_superuser(email="admin@example.com", password="testpass123", is_staff=False)

    def test_create_superuser_not_superuser_raises(self):
        with self.assertRaises(ValueError):
            User.objects.create_superuser(email="admin@example.com", password="testpass123", is_superuser=False)

    def test_user_str(self):
        user = User.objects.create_user(email="user@example.com", password="testpass123")
        self.assertEqual(str(user), "user@example.com")

    def test_user_has_uuid_id(self):
        import uuid
        user = User.objects.create_user(email="user@example.com", password="testpass123")
        self.assertIsInstance(user.id, uuid.UUID)

    def test_user_has_timestamps(self):
        user = User.objects.create_user(email="user@example.com", password="testpass123")
        self.assertIsNotNone(user.created_at)
        self.assertIsNotNone(user.updated_at)
