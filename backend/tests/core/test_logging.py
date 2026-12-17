import json
import logging

from apps.core.logging import JsonFormatter, RequestIdFilter
from apps.core.request_context import request_id_var


def _make_record(**extra: object) -> logging.LogRecord:
    record = logging.LogRecord("library", logging.INFO, __file__, 1, "Lesson %s", ("42",), None)
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_json_formatter_includes_request_id_and_extra_fields() -> None:
    token = request_id_var.set("req-123")
    try:
        record = _make_record(lesson_count=3)
        RequestIdFilter().filter(record)
        output = json.loads(JsonFormatter().format(record))
    finally:
        request_id_var.reset(token)

    assert output["message"] == "Lesson 42"
    assert output["level"] == "INFO"
    assert output["request_id"] == "req-123"
    assert output["lesson_count"] == 3
