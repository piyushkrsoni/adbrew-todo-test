from ..entities import Todo
from ..repository import TodoRepository


class FakeTodoRepository(TodoRepository):
    """In-memory repository for tests. Newest todo first, like the real one."""

    def __init__(self):
        self.todos = []

    def list(self):
        return list(reversed(self.todos))

    def create(self, description):
        todo = Todo(id=str(len(self.todos) + 1), description=description)
        self.todos.append(todo)
        return todo
