"""Plain data objects used between the layers."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Todo:
    id: str
    description: str
    created_at: Optional[datetime] = None
