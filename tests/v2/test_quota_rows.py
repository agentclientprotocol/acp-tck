"""Unit tests for the v2 ACP-QUOTA-003 judging (`repeated_snapshots`) over a synthetic transcript."""

from __future__ import annotations

import json
from typing import Any

from tck.common.harness import Direction, TranscriptEntry
from tck.v2.conformance.test_quota import repeated_snapshots, snapshot_of


def _entry(direction: Direction, message: dict[str, Any]) -> TranscriptEntry:
    return TranscriptEntry.build(direction, json.dumps({"jsonrpc": "2.0", **message}).encode(), 0.0)


def _update(**params: Any) -> TranscriptEntry:
    return _entry(Direction.RECEIVED, {"method": "quota/status_update", "params": params})


def _status(**result: Any) -> TranscriptEntry:
    return _entry(Direction.RECEIVED, {"id": 1, "result": result})


_POOL = {"poolId": "plan", "meters": []}


def test_an_update_equal_to_the_status_result_is_not_repeated():
    """A `quota/status` response is not a sent snapshot, so the first update is not compared."""
    assert repeated_snapshots([_status(pools=[_POOL]), _update(pools=[_POOL])]) == (0, [])


def test_an_update_equal_to_the_previous_update_is_repeated_and_a_changed_one_is_not():
    first, same, changed = _update(pools=[_POOL]), _update(pools=[_POOL]), _update(pools=[])
    compared, repeated = repeated_snapshots([_status(pools=[]), first, same, changed])
    assert (compared, len(repeated)) == (2, 1)
    assert repeated == [{"pools": [_POOL]}]


def test_the_status_result_between_two_updates_does_not_reset_the_comparison():
    update = _update(pools=[_POOL])
    assert repeated_snapshots([update, _status(pools=[]), _update(pools=[_POOL])]) == (1, [{"pools": [_POOL]}])


def test_meta_is_ignored_when_comparing():
    first, second = _update(pools=[], _meta={"a": 1}), _update(pools=[], _meta={"a": 2})
    assert repeated_snapshots([first, second])[1] == [{"pools": [], "_meta": {"a": 2}}]
    assert snapshot_of({"pools": [], "_meta": {"x": 1}}) == snapshot_of({"pools": []})


def test_the_first_update_is_not_compared():
    assert repeated_snapshots([_update(pools=[])]) == (0, [])
    assert repeated_snapshots([_update(pools=[]), _update(pools=[])]) == (1, [{"pools": []}])


def test_sent_lines_and_other_notifications_are_ignored():
    sent = _entry(Direction.SENT, {"method": "quota/status_update", "params": {"pools": []}})
    other = _entry(Direction.RECEIVED, {"method": "auth/status_update", "params": {"pools": []}})
    assert repeated_snapshots([_status(pools=[]), sent, other]) == (0, [])


def test_an_array_line_still_contributes_its_updates():
    """v2 has no batches (`ACP-TRANSPORT-001` judges that), but the updates an array line carries are read."""
    line = TranscriptEntry.build(
        Direction.RECEIVED,
        json.dumps(
            [
                {"jsonrpc": "2.0", "method": "quota/status_update", "params": {"pools": []}},
                {"jsonrpc": "2.0", "method": "quota/status_update", "params": {"pools": []}},
            ]
        ).encode(),
        0.0,
    )
    assert repeated_snapshots([line]) == (1, [{"pools": []}])
