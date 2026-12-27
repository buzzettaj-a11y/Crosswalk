"""M15 question 1, answered: on a large batch a decision runs in the background, the way Process does, so the window
stays responsive. The decision is checked at once on a copy, so a refusal still shows at once and starts nothing. The
results it brings back equal a decision made the old way, and one Undo takes it back. Small batches stay immediate."""
from tests.support.example_session import PLAN, example_session, key
from tests.support.m11 import window_for
from tests.ui.conftest import settle
from wholecount.session import commands as C

UI = {"reviewer_asked": True}


def _keep_one(s):
    g = PLAN["decisions"]["copy_groups"][0]
    members = {key(s, x) for x in g["rows"]}
    grp = next(x for x in s.results.groups if set(x.members) == members)
    return C.KeepOneInCopyGroup(grp.group_id, key(s, g["keep"]))


def _window(qtbot, qapp, s, rows):
    w = window_for(qtbot, qapp, s, stage="review", ui=UI)
    w.bridge.decision_job_rows = rows
    return w


def test_a_large_batch_decides_in_the_background(qtbot, qapp, tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    s = example_session(tmp_path / "a")
    w = _window(qtbot, qapp, s, rows=0)
    before, version = s.results.digest(), s.results.version
    cmd = _keep_one(s)
    with qtbot.waitSignal(w.bridge.runner.finished, timeout=60000):
        result = w.bridge.dispatch(cmd)
        assert result.ok and w.bridge.runner.running
        assert s.results.version == version and s.results.digest() == before     # nothing changes until it's done
    settle(qapp)
    assert s.history.stack[-1] is cmd and not s.stale
    assert s.results.version > version

    same = example_session(tmp_path / "b")
    same.history.execute(_keep_one(same))
    assert s.results.digest() == same.results.digest()

    w.bridge.undo()
    settle(qapp)
    assert s.results.digest() == before and cmd not in s.history.stack


def test_a_refusal_shows_at_once_and_starts_no_job(qtbot, qapp, tmp_path):
    s = example_session(tmp_path)
    w = _window(qtbot, qapp, s, rows=0)
    result = w.bridge.dispatch(C.KeepOneInCopyGroup("no-such-group", "x"))
    assert not result.ok and w.bridge.last_refusal == "group_changed"
    assert not w.bridge.runner.running and len(s.decisions) == 0


def test_a_small_batch_still_decides_at_once(qtbot, qapp, tmp_path):
    s = example_session(tmp_path)
    w = _window(qtbot, qapp, s, rows=10_000)
    version = s.results.version
    assert w.bridge.dispatch(_keep_one(s)).ok
    assert not w.bridge.runner.running and s.results.version > version


def test_the_ticker_names_the_action(qtbot, qapp, tmp_path):
    from wholecount import copy
    from wholecount.ui.jobs.steps import steps_of

    assert copy.get("action.decide")
    assert [st.short for st in steps_of("decide")] == ["reapply", "people", "count_balance"]
