"""URL routes."""
from django.urls import path, include, re_path
from .views import TodoListView, todo_service

urlpatterns = [
    # The slash is optional, so /todos and /todos/ both work.
    re_path(r'^todos/?$', TodoListView.as_view(service=todo_service), name='todos'),
]
