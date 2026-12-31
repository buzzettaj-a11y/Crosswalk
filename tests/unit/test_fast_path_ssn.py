"""M11 question 2, answered in M15: the session's fast path runs the same column check as Match your columns, so a Client ID
column of SSN-shaped values stops it, and a default doesn't clear it. It names the table and field, never a value."""
import pytest

from tests.fixtures.session import r_fixture
from tests.support.m11 import write_csv
from wholecount.engine.geo.backend import NoBackend
from wholecount.session.runner import Blocked, fast_path
from wholecount.session.survey import survey

SSNS = [f"{100 + i:03d}-{10 + i:02d}-{1000 + i:04d}" for i in range(10)]
HEADER = ["First Name", "Last Name", "Member Number", "DOB", "Zip"]


def _session(tmp_path, ids):
    p = write_csv(tmp_path / "t.csv", HEADER, [[f"Ana{i}", f"Lee{i}", ids[i], f"01/1{i}/1980", "11201"] for i in range(10)])
    s = r_fixture.session(tmp_path / "w", backend=NoBackend(), paths=[p])
    s.keep_sensitive = frozenset({"Member Number"})
    s.setup.set("mappings", ("t.csv", 0, "Client_ID"), "Member Number")
    return s


def test_the_fast_path_stops_on_an_ssn_shaped_client_id(tmp_path):
    s = _session(tmp_path, SSNS)
    assert [b.kind for b in survey(s).blocks] == ["ssn_shaped_id"]
    with pytest.raises(Blocked) as got:
        fast_path(s)
    assert got.value.field == "Client_ID"
    assert not any(v in str(got.value) for v in SSNS)


def test_ordinary_ids_go_through(tmp_path):
    s = _session(tmp_path, [f"M{i}" for i in range(10)])
    assert not isinstance(fast_path(s), Blocked)
