"""Errors shared by the layers of the todos API."""


class ValidationError(Exception):
    """The client sent something invalid. Carries the HTTP status to answer with."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


class StorageError(Exception):
    """The storage backend failed. Hides which database is used."""
