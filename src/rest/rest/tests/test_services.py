from django.test import SimpleTestCase

from ..errors import ValidationError
from ..services import TodoService
from .fakes import FakeTodoRepository


class TodoServiceTests(SimpleTestCase):
    def setUp(self):
        self.repo = FakeTodoRepository()
        self.service = TodoService(self.repo, max_description_length=10)

    def test_create_trims_whitespace(self):
        todo = self.service.create_todo("  buy milk  ")
        self.assertEqual(todo.description, "buy milk")

    def test_create_rejects_blank_description(self):
        with self.assertRaises(ValidationError):
            self.service.create_todo("   ")
        self.assertEqual(self.repo.todos, [])

    def test_create_rejects_too_long_description(self):
        with self.assertRaises(ValidationError) as ctx:
            self.service.create_todo("x" * 11)
        self.assertEqual(ctx.exception.status, 400)

    def test_create_accepts_description_of_exact_max_length(self):
        todo = self.service.create_todo("x" * 10)
        self.assertEqual(len(todo.description), 10)

    def test_list_returns_what_the_repository_holds(self):
        self.service.create_todo("first")
        self.service.create_todo("second")
        self.assertEqual(
            [t.description for t in self.service.list_todos()], ["second", "first"]
        )
