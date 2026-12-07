"""Storage for todos: an interface and its MongoDB implementation."""
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import List

from pymongo import ASCENDING, DESCENDING
from pymongo.errors import PyMongoError

from .entities import Todo
from .errors import StorageError


class TodoRepository(ABC):
    """What the service needs from a storage. Any database can implement it."""

    @abstractmethod
    def list(self) -> List[Todo]:
        ...

    @abstractmethod
    def create(self, description: str) -> Todo:
        ...


class MongoTodoRepository(TodoRepository):
    def __init__(self, db, collection, sort_field, descending, limit):
        self._collection = db[collection]
        self._sort = (sort_field, DESCENDING if descending else ASCENDING)
        self._limit = limit

    def list(self):
        try:
            cursor = self._collection.find().sort(*self._sort).limit(self._limit)
            return [self._to_todo(doc) for doc in cursor]
        except PyMongoError as exc:
            raise StorageError("could not list todos") from exc

    def create(self, description):
        now = datetime.now(timezone.utc)
        # MongoDB keeps milliseconds only, so cut the same here to return what is stored.
        created_at = now.replace(microsecond=now.microsecond // 1000 * 1000)
        doc = {"description": description, "created_at": created_at}
        try:
            result = self._collection.insert_one(doc)
        except PyMongoError as exc:
            raise StorageError("could not create todo") from exc
        doc["_id"] = result.inserted_id
        return self._to_todo(doc)

    @staticmethod
    def _to_todo(doc):
        created_at = doc.get("created_at")
        if created_at is not None and created_at.tzinfo is None:
            # MongoDB hands datetimes back without a timezone, but they are stored as UTC.
            created_at = created_at.replace(tzinfo=timezone.utc)
        return Todo(
            id=str(doc["_id"]),
            description=doc["description"],
            created_at=created_at,
        )
