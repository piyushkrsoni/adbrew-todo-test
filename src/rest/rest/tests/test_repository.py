from datetime import datetime, timezone
from unittest.mock import MagicMock

from django.test import SimpleTestCase
from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from ..errors import StorageError
from ..repository import MongoTodoRepository


class MongoTodoRepositoryTests(SimpleTestCase):
    def setUp(self):
        self.collection = MagicMock()
        db = {"todos": self.collection}
        self.repo = MongoTodoRepository(
            db, collection="todos", sort_field="_id", descending=True, limit=5
        )

    def test_list_maps_documents_and_applies_sort_and_limit(self):
        cursor = self.collection.find.return_value.sort.return_value.limit
        cursor.return_value = [{"_id": "a1", "description": "one"}]

        todos = self.repo.list()

        self.collection.find.return_value.sort.assert_called_once_with("_id", DESCENDING)
        cursor.assert_called_once_with(5)
        self.assertEqual([(t.id, t.description) for t in todos], [("a1", "one")])

    def test_create_stores_the_description_and_returns_the_todo(self):
        self.collection.insert_one.return_value.inserted_id = "b2"

        todo = self.repo.create("write tests")

        stored = self.collection.insert_one.call_args[0][0]
        self.assertEqual(stored["description"], "write tests")
        self.assertEqual((todo.id, todo.description), ("b2", "write tests"))
        self.assertIsNotNone(todo.created_at)

    def test_list_returns_created_at_as_utc(self):
        # MongoDB gives back naive datetimes.
        doc = {"_id": "a1", "description": "one", "created_at": datetime(2026, 1, 2, 3, 4, 5)}
        cursor = self.collection.find.return_value.sort.return_value.limit
        cursor.return_value = [doc]

        todo = self.repo.list()[0]

        self.assertEqual(todo.created_at, datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc))

    def test_create_returns_the_same_time_that_is_stored(self):
        self.collection.insert_one.return_value.inserted_id = "b2"

        todo = self.repo.create("x")

        stored = self.collection.insert_one.call_args[0][0]["created_at"]
        self.assertEqual(todo.created_at, stored)
        self.assertEqual(todo.created_at.microsecond % 1000, 0)

    def test_list_wraps_database_errors(self):
        self.collection.find.side_effect = PyMongoError("down")
        with self.assertRaises(StorageError):
            self.repo.list()

    def test_create_wraps_database_errors(self):
        self.collection.insert_one.side_effect = PyMongoError("down")
        with self.assertRaises(StorageError):
            self.repo.create("x")
