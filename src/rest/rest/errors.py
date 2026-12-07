"""Errors used by the layers of the todos API."""


class ValidationError(Exception):
    """The client sent bad input. Carries the HTTP status to return."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


class StorageError(Exception):
    """The database failed. Hides which database is used."""
