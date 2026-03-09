import uuid

from django.test import TestCase

from apps.accounts.models import User
from apps.todos.models import TodoItem, TodoList


class TodoListModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="user@example.com", password="testpass123")

    def test_create_todo_list(self):
        todo_list = TodoList.objects.create(title="Test List", owner=self.user)
        self.assertEqual(todo_list.title, "Test List")
        self.assertEqual(todo_list.owner, self.user)

    def test_todo_list_has_uuid_id(self):
        todo_list = TodoList.objects.create(title="Test List", owner=self.user)
        self.assertIsInstance(todo_list.id, uuid.UUID)

    def test_todo_list_has_timestamps(self):
        todo_list = TodoList.objects.create(title="Test List", owner=self.user)
        self.assertIsNotNone(todo_list.created_at)
        self.assertIsNotNone(todo_list.updated_at)

    def test_todo_list_str(self):
        todo_list = TodoList.objects.create(title="Test List", owner=self.user)
        self.assertEqual(str(todo_list), "Test List")

    def test_cascade_delete(self):
        todo_list = TodoList.objects.create(title="Test List", owner=self.user)
        TodoItem.objects.create(todo_list=todo_list, title="Item 1")
        self.user.delete()
        self.assertEqual(TodoList.objects.count(), 0)
        self.assertEqual(TodoItem.objects.count(), 0)


class TodoItemModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="user@example.com", password="testpass123")
        self.todo_list = TodoList.objects.create(title="Test List", owner=self.user)

    def test_create_todo_item(self):
        item = TodoItem.objects.create(todo_list=self.todo_list, title="Test Item")
        self.assertEqual(item.title, "Test Item")
        self.assertFalse(item.is_completed)

    def test_todo_item_has_uuid_id(self):
        item = TodoItem.objects.create(todo_list=self.todo_list, title="Test Item")
        self.assertIsInstance(item.id, uuid.UUID)

    def test_todo_item_has_timestamps(self):
        item = TodoItem.objects.create(todo_list=self.todo_list, title="Test Item")
        self.assertIsNotNone(item.created_at)
        self.assertIsNotNone(item.updated_at)

    def test_todo_item_str(self):
        item = TodoItem.objects.create(todo_list=self.todo_list, title="Test Item")
        self.assertEqual(str(item), "Test Item")

    def test_cascade_delete_on_list(self):
        TodoItem.objects.create(todo_list=self.todo_list, title="Item 1")
        TodoItem.objects.create(todo_list=self.todo_list, title="Item 2")
        self.todo_list.delete()
        self.assertEqual(TodoItem.objects.count(), 0)
