"""Checks on the shape of an incoming HTTP request."""
from .errors import ValidationError


def read_description(request, max_body_bytes):
    """Return the raw "description" string from a POST /todos request."""
    # Check the declared size before the body is parsed.
    try:
        content_length = int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        raise ValidationError("Invalid Content-Length header")
    if content_length > max_body_bytes:
        raise ValidationError("Request body too large", 413)

    # The view's JSONParser has already rejected bodies that are not valid JSON.
    payload = request.data
    if not isinstance(payload, dict):
        raise ValidationError("Body must be a JSON object")

    description = payload.get("description")
    if not isinstance(description, str):
        raise ValidationError("description is required")
    return description
