import logging
import os

from pymongo import MongoClient
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .config import config
from .errors import StorageError, ValidationError
from .repository import MongoTodoRepository
from .services import TodoService
from .validators import read_description

logger = logging.getLogger(__name__)

mongo_uri = 'mongodb://' + os.environ["MONGO_HOST"] + ':' + os.environ["MONGO_PORT"]
db = MongoClient(mongo_uri)['test_db']

# The only place where the pieces are wired together.
todo_service = TodoService(
    MongoTodoRepository(
        db,
        collection=config.todos_collection,
        sort_field=config.list_sort_field,
        descending=config.list_sort_desc,
        limit=config.list_limit,
    ),
    max_description_length=config.max_description_length,
)


def todo_to_dict(todo):
    return {
        "id": todo.id,
        "description": todo.description,
        "created_at": todo.created_at.isoformat() if todo.created_at else None,
    }


class TodoListView(APIView):
    # Only JSON bodies are accepted. Anything else gets 415 from DRF.
    parser_classes = [JSONParser]

    # Injected in urls.py, so the view does not depend on a concrete service.
    service = None
    max_body_bytes = config.max_body_bytes

    def get(self, request):
        todos = self.service.list_todos()
        return Response([todo_to_dict(t) for t in todos], status=status.HTTP_200_OK)

    def post(self, request):
        description = read_description(request, self.max_body_bytes)
        todo = self.service.create_todo(description)
        return Response(todo_to_dict(todo), status=status.HTTP_201_CREATED)

    def handle_exception(self, exc):
        """One place that turns errors into JSON responses."""
        if isinstance(exc, ValidationError):
            return Response({"error": exc.message}, status=exc.status)

        if isinstance(exc, StorageError):
            # Log the details, but do not leak them to the client.
            logger.error("Storage error while handling /todos", exc_info=exc)
            return Response(
                {"error": "Database unavailable, please try again"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        try:
            # DRF's own errors (bad JSON, wrong content type, 405...) become
            # proper responses here. Anything unknown is re-raised by DRF.
            return super().handle_exception(exc)
        except Exception:
            logger.exception("Unexpected error while handling /todos")
            return Response(
                {"error": "Internal server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
