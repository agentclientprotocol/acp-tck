"""Unit tests for the W3C trace-context `_meta` judging behind ACP-META-002."""

from __future__ import annotations

import pytest

from tck.v1.conformance.test_extensibility import _meta_objects
from tck.v1.protocol import is_valid_traceparent, judge_w3c_meta

_TRACEPARENT = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"


@pytest.mark.parametrize(
    "value",
    [_TRACEPARENT, "01-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01-extra"],
)
def test_valid_traceparent(value):
    assert is_valid_traceparent(value)


@pytest.mark.parametrize(
    "value",
    [
        "not-a-trace-id",
        "",
        None,
        123,
        "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331",  # no flags
        "00-0AF7651916CD43DD8448EB211C80319C-b7ad6b7169203331-01",  # uppercase hex
        "00-00000000000000000000000000000000-b7ad6b7169203331-01",  # all-zero trace id
        "00-0af7651916cd43dd8448eb211c80319c-0000000000000000-01",  # all-zero parent id
        "ff-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01",  # version ff
        "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01-extra",  # v00 takes no suffix
    ],
)
def test_invalid_traceparent(value):
    assert not is_valid_traceparent(value)


def test_judge_w3c_meta_skips_null_values():
    assert judge_w3c_meta({"traceparent": None, "tracestate": None, "baggage": None}) == (0, [])


def test_judge_w3c_meta_flags_only_the_bad_root_keys():
    assert judge_w3c_meta({"traceparent": _TRACEPARENT, "tracestate": "a=b", "baggage": "k=v"}) == (3, [])
    judged, problems = judge_w3c_meta({"traceparent": "nope", "tracestate": 5, "baggage": None})
    assert judged == 2
    assert problems == ["traceparent='nope'", "tracestate=5"]
    assert judge_w3c_meta({"com.example/x": "y"}) == (0, [])


def test_meta_objects_finds_nested_objects_but_not_keys_inside_a_meta():
    message = {
        "result": {"_meta": {"traceparent": "a", "com.example/x": {"_meta": {"traceparent": "inner"}}}},
        "params": {"update": {"content": [{"_meta": {"baggage": "k=v"}}]}},
    }
    metas = _meta_objects(message)
    assert {"traceparent": "a", "com.example/x": {"_meta": {"traceparent": "inner"}}} in metas
    assert {"baggage": "k=v"} in metas
    assert len(metas) == 2
