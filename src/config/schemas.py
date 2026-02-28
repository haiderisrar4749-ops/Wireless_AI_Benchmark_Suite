"""JSON schema validation for benchmark tasks."""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema

from src.config.settings import SCHEMAS_DIR

_SCHEMA_CACHE: dict[str, dict] = {}


def _load_schema(name: str) -> dict:
    if name not in _SCHEMA_CACHE:
        path = SCHEMAS_DIR / f"{name}.json"
        _SCHEMA_CACHE[name] = json.loads(path.read_text())
    return _SCHEMA_CACHE[name]


def validate_task(data: dict) -> None:
    """Validate a task dict against the task JSON schema.

    Raises jsonschema.ValidationError on failure.
    """
    schema = _load_schema("task_schema")
    jsonschema.validate(instance=data, schema=schema)
