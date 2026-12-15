"""Unit tests for the v1 ACP-QUOTA-003 judging (`repeated_snapshots`) over a synthetic transcript."""

from __future__ import annotations

import json
from typing import Any

from tck.common.harness import Direction, TranscriptEntry
from tck.v1.conformance.test_quota import repeated_snapshots, snapshot_of


def _entry(direction: Direction, message: dict[str, Any]) -> TranscriptEntry:
    return TranscriptEntry.build(direction, json.dumps({"jsonrpc": "2.0", **message}).encode(), 0.0)


def _update(**params: Any) -> TranscriptEntry:
    return _entry(Direction.RECEIVED, {"method": "quota/status_update", "params": params})


def _status(**result: Any) -> TranscriptEntry:
    return _entry(Direction.RECEIVED, {"id": 1, "result": result})


_POOL = {"poolId": "plan", "meters": []}


def test_an_update_equal_to_the_status_result_is_repeated():
    status = _status(pools=[_POOL])
    update = _update(pools=[_POOL])
    assert repeated_snapshots([status, update], status) == (1, [{"pools": [_POOL]}])


def test_an_update_equal_to_the_previous_update_is_repeated_and_a_changed_one_is_not():
    status = _status(pools=[])
    first, same, changed = _update(pools=[_POOL]), _update(pools=[_POOL]), _update(pools=[])
    compared, repeated = repeated_snapshots([status, first, same, changed], status)
    assert (compared, len(repeated)) == (3, 1)


def test_meta_is_ignored_when_comparing():
    status = _status(pools=[], _meta={"a": 1})
    update = _update(pools=[], _meta={"a": 2})
    assert repeated_snapshots([status, update], status)[1] == [{"pools": [], "_meta": {"a": 2}}]
    assert snapshot_of({"pools": [], "_meta": {"x": 1}}) == snapshot_of({"pools": []})


def test_an_update_with_no_earlier_snapshot_is_not_compared():
    """No `quota/status` success, so the first update has nothing to equal; the second is compared."""
    error = _entry(Direction.RECEIVED, {"id": 1, "error": {"code": -32603, "message": "no data"}})
    assert repeated_snapshots([error, _update(pools=[])], error) == (0, [])
    assert repeated_snapshots([error, _update(pools=[]), _update(pools=[])], error) == (1, [{"pools": []}])
    assert repeated_snapshots([_update(pools=[])], None) == (0, [])


def test_sent_lines_and_other_notifications_are_ignored():
    status = _status(pools=[])
    sent = _entry(Direction.SENT, {"method": "quota/status_update", "params": {"pools": []}})
    other = _entry(Direction.RECEIVED, {"method": "auth/status_update", "params": {"pools": []}})
    assert repeated_snapshots([status, sent, other], status) == (0, [])
