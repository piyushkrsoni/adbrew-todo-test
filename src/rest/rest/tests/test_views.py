from unittest.mock import MagicMock

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory

from ..errors import StorageError
from ..services import TodoService
from ..views import TodoListView
from .fakes import FakeTodoRepository


class TodoListViewTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.repo = FakeTodoRepository()
        self.service = TodoService(self.repo, max_description_length=20)
        self.view = TodoListView.as_view(service=self.service)

    def post_json(self, data, view=None):
        request = self.factory.post("/todos/", data, format="json")
        return (view or self.view)(request)

    def test_get_returns_an_empty_list(self):
        response = self.view(self.factory.get("/todos/"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])

    def test_post_creates_a_todo_and_get_returns_it(self):
        response = self.post_json({"description": "  learn docker "})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["description"], "learn docker")

        listed = self.view(self.factory.get("/todos/")).data
        self.assertEqual([t["description"] for t in listed], ["learn docker"])

    def test_post_rejects_blank_description(self):
        self.assertEqual(self.post_json({"description": "  "}).status_code, 400)

    def test_post_rejects_too_long_description(self):
        self.assertEqual(self.post_json({"description": "x" * 21}).status_code, 400)

    def test_post_rejects_missing_or_wrong_type_description(self):
        self.assertEqual(self.post_json({}).status_code, 400)
        self.assertEqual(self.post_json({"description": 5}).status_code, 400)

    def test_post_rejects_non_object_body(self):
        self.assertEqual(self.post_json([1, 2]).status_code, 400)

    def test_post_rejects_invalid_json(self):
        request = self.factory.post("/todos/", "{bad", content_type="application/json")
        self.assertEqual(self.view(request).status_code, 400)

    def test_post_rejects_non_json_content_type(self):
        request = self.factory.post("/todos/", "hi", content_type="text/plain")
        self.assertEqual(self.view(request).status_code, 415)

    def test_post_rejects_oversized_body(self):
        small = TodoListView.as_view(service=self.service, max_body_bytes=20)
        response = self.post_json({"description": "x" * 15}, view=small)
        self.assertEqual(response.status_code, 413)

    def test_unsupported_method_returns_405(self):
        response = self.view(self.factory.delete("/todos/"))
        self.assertEqual(response.status_code, 405)

    def test_storage_error_returns_503_and_hides_details(self):
        service = MagicMock()
        service.list_todos.side_effect = StorageError("mongo host x unreachable")
        view = TodoListView.as_view(service=service)

        with self.assertLogs("rest.views", level="ERROR"):
            response = view(self.factory.get("/todos/"))

        self.assertEqual(response.status_code, 503)
        self.assertNotIn("mongo", response.data["error"].lower())

    def test_unexpected_error_returns_500(self):
        service = MagicMock()
        service.list_todos.side_effect = RuntimeError("bug")
        view = TodoListView.as_view(service=service)

        with self.assertLogs("rest.views", level="ERROR"):
            response = view(self.factory.get("/todos/"))

        self.assertEqual(response.status_code, 500)
