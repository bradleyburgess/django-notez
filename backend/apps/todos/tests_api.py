import json

from django.test import TestCase, Client

from apps.accounts.models import User


def get_auth_token(client, email="test@example.com", password="TestPass123!"):
    """Helper to sign up and get a JWT access token."""
    response = client.post(
        "/_allauth/app/v1/auth/signup",
        data=json.dumps({"email": email, "password": password}),
        content_type="application/json",
    )
    return response.json()["meta"]["access_token"]


class TodoListAPITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.token = get_auth_token(self.client)
        self.auth_headers = {"HTTP_AUTHORIZATION": f"Bearer {self.token}"}

    def test_create_todo_list(self):
        response = self.client.post(
            "/api/todos/lists",
            data=json.dumps({"title": "My List"}),
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["title"], "My List")
        self.assertIn("id", data)
        self.assertIn("created_at", data)

    def test_list_todo_lists(self):
        self.client.post(
            "/api/todos/lists",
            data=json.dumps({"title": "List 1"}),
            content_type="application/json",
            **self.auth_headers,
        )
        self.client.post(
            "/api/todos/lists",
            data=json.dumps({"title": "List 2"}),
            content_type="application/json",
            **self.auth_headers,
        )
        response = self.client.get("/api/todos/lists", **self.auth_headers)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)

    def test_get_todo_list(self):
        create_resp = self.client.post(
            "/api/todos/lists",
            data=json.dumps({"title": "My List"}),
            content_type="application/json",
            **self.auth_headers,
        )
        list_id = create_resp.json()["id"]
        response = self.client.get(f"/api/todos/lists/{list_id}", **self.auth_headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "My List")

    def test_update_todo_list(self):
        create_resp = self.client.post(
            "/api/todos/lists",
            data=json.dumps({"title": "Old Title"}),
            content_type="application/json",
            **self.auth_headers,
        )
        list_id = create_resp.json()["id"]
        response = self.client.patch(
            f"/api/todos/lists/{list_id}",
            data=json.dumps({"title": "New Title"}),
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "New Title")

    def test_delete_todo_list(self):
        create_resp = self.client.post(
            "/api/todos/lists",
            data=json.dumps({"title": "To Delete"}),
            content_type="application/json",
            **self.auth_headers,
        )
        list_id = create_resp.json()["id"]
        response = self.client.delete(f"/api/todos/lists/{list_id}", **self.auth_headers)
        self.assertEqual(response.status_code, 204)

    def test_unauthenticated_request(self):
        response = self.client.get("/api/todos/lists")
        self.assertEqual(response.status_code, 401)

    def test_user_isolation(self):
        """Users cannot see other users' todo lists."""
        self.client.post(
            "/api/todos/lists",
            data=json.dumps({"title": "User 1 List"}),
            content_type="application/json",
            **self.auth_headers,
        )
        token2 = get_auth_token(self.client, email="other@example.com", password="OtherPass123!")
        response = self.client.get(
            "/api/todos/lists",
            HTTP_AUTHORIZATION=f"Bearer {token2}",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 0)


class TodoItemAPITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.token = get_auth_token(self.client)
        self.auth_headers = {"HTTP_AUTHORIZATION": f"Bearer {self.token}"}
        # Create a list to work with
        resp = self.client.post(
            "/api/todos/lists",
            data=json.dumps({"title": "Test List"}),
            content_type="application/json",
            **self.auth_headers,
        )
        self.list_id = resp.json()["id"]

    def test_create_todo_item(self):
        response = self.client.post(
            f"/api/todos/lists/{self.list_id}/items",
            data=json.dumps({"title": "Buy milk"}),
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["title"], "Buy milk")
        self.assertFalse(data["is_completed"])

    def test_list_todo_items(self):
        self.client.post(
            f"/api/todos/lists/{self.list_id}/items",
            data=json.dumps({"title": "Item 1"}),
            content_type="application/json",
            **self.auth_headers,
        )
        self.client.post(
            f"/api/todos/lists/{self.list_id}/items",
            data=json.dumps({"title": "Item 2"}),
            content_type="application/json",
            **self.auth_headers,
        )
        response = self.client.get(
            f"/api/todos/lists/{self.list_id}/items",
            **self.auth_headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_update_todo_item(self):
        create_resp = self.client.post(
            f"/api/todos/lists/{self.list_id}/items",
            data=json.dumps({"title": "Not done"}),
            content_type="application/json",
            **self.auth_headers,
        )
        item_id = create_resp.json()["id"]
        response = self.client.patch(
            f"/api/todos/lists/{self.list_id}/items/{item_id}",
            data=json.dumps({"is_completed": True}),
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["is_completed"])

    def test_delete_todo_item(self):
        create_resp = self.client.post(
            f"/api/todos/lists/{self.list_id}/items",
            data=json.dumps({"title": "To Remove"}),
            content_type="application/json",
            **self.auth_headers,
        )
        item_id = create_resp.json()["id"]
        response = self.client.delete(
            f"/api/todos/lists/{self.list_id}/items/{item_id}",
            **self.auth_headers,
        )
        self.assertEqual(response.status_code, 204)

    def test_get_single_item(self):
        create_resp = self.client.post(
            f"/api/todos/lists/{self.list_id}/items",
            data=json.dumps({"title": "Single Item"}),
            content_type="application/json",
            **self.auth_headers,
        )
        item_id = create_resp.json()["id"]
        response = self.client.get(
            f"/api/todos/lists/{self.list_id}/items/{item_id}",
            **self.auth_headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Single Item")
