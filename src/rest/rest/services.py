"""Business rules for todos. Knows nothing about HTTP or MongoDB."""
from .errors import ValidationError
from .repository import TodoRepository


class TodoService:
    def __init__(self, repository: TodoRepository, max_description_length: int):
        self._repository = repository
        self._max_description_length = max_description_length

    def list_todos(self):
        return self._repository.list()

    def create_todo(self, description):
        description = description.strip()
        if not description:
            raise ValidationError("description is required")
        if len(description) > self._max_description_length:
            raise ValidationError(
                "description must be at most {} characters".format(
                    self._max_description_length
                )
            )
        return self._repository.create(description)
