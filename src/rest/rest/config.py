"""Runtime configuration for the todos API.

Every tunable value lives here and is read from environment variables, with
safe defaults. The config is loaded and validated once, when this module is
first imported, so a bad value stops the server at start-up instead of
failing on a request later.
"""
import os
from dataclasses import dataclass


def _get_int(name, default):
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError:
        raise RuntimeError("{} must be an integer, got {!r}".format(name, raw))


def _get_bool(name, default):
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes")


@dataclass(frozen=True)
class Config:
    max_description_length: int
    max_body_bytes: int
    todos_collection: str
    list_sort_field: str
    list_sort_desc: bool
    list_limit: int

    @classmethod
    def from_env(cls):
        cfg = cls(
            max_description_length=_get_int("MAX_DESCRIPTION_LENGTH", 500),
            max_body_bytes=_get_int("MAX_BODY_BYTES", 10000),
            todos_collection=os.environ.get("TODOS_COLLECTION", "todos"),
            list_sort_field=os.environ.get("LIST_SORT_FIELD", "_id"),
            list_sort_desc=_get_bool("LIST_SORT_DESC", True),
            list_limit=_get_int("LIST_LIMIT", 100),
        )
        cfg.validate()
        return cfg

    def validate(self):
        if self.max_description_length <= 0:
            raise RuntimeError("MAX_DESCRIPTION_LENGTH must be > 0")
        if self.max_body_bytes <= 0:
            raise RuntimeError("MAX_BODY_BYTES must be > 0")
        if self.list_limit <= 0:
            raise RuntimeError("LIST_LIMIT must be > 0")
        if not self.todos_collection:
            raise RuntimeError("TODOS_COLLECTION must not be empty")
        if not self.list_sort_field:
            raise RuntimeError("LIST_SORT_FIELD must not be empty")


config = Config.from_env()
