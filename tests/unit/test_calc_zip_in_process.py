"""M11 question 1, answered in M15: the Calculate the ZIP step gets the same address lookup Process uses, so it fills ZIPs
when Geosupport or a reference file is present. Exact matches only (P-PREP-5). With no lookup it still says so."""
from tests.fixtures.session import r_fixture
from wholecount.engine.geo.backend import NoBackend
from wholecount.engine.geo.zipresolve import zip_resolver
from wholecount.engine.prepare.steps import Step
from wholecount.session import commands as C
from wholecount.session.runner import process
from wholecount.session.survey import preview_step, survey

HEADER = ["Client_ID", "First_Name", "Last_Name", "DOB", "Address_1", "City", "State", "Zip", "Program"]
ROWS = [["Z1", "Ada", "Lee", "1980-01-01", "10 Oak St", "Brooklyn", "NY", "", "Housing"],
        ["Z2", "Ben", "Cruz", "1981-02-02", "99 Elm St", "Brooklyn", "NY", "", "Housing"],
        ["Z3", "Cara", "Diaz", "1982-03-03", "500 Nowhere Ave", "Brooklyn", "NY", "", "Youth"]]
STEP = Step("u1", "calc_zip", {"street_col": "Address_1", "city_col": "City", "zip_col": "Zip", "mode": "blanks",
                               "name": "Zip_calculated"}, origin="added")


def _session(tmp_path, backend):
    path = r_fixture.write(tmp_path / "in" / "z.csv", ROWS)
    s = r_fixture.session(tmp_path, backend=backend, paths=[path])
    s.history.execute(C.SetupChange("steps", ("z.csv", 0), [STEP]))
    process(s)
    return s


def _calculated(s):
    w = s.results.works[0]
    return w.prepared.values("Zip_calculated"), w.prepared.values("Zip_calculated_note")


def test_process_fills_the_zip_from_the_reference(tmp_path):
    s = _session(tmp_path, r_fixture.reference())
    zips, notes = _calculated(s)
    assert zips == ["11201", "11201", ""]
    assert notes == ["zip_found", "zip_found", "zip_not_worked_out"]
    result = s.results.works[0].prepared.results[0]
    assert not result.amber and result.counts["found"] == 2


def test_the_dry_run_on_tidy_up_uses_the_same_lookup(tmp_path):
    s = _session(tmp_path, r_fixture.reference())
    key = next(iter(survey(s).works))
    result = preview_step(s, key, STEP)
    assert not result.amber and result.counts["found"] == 2


def test_with_no_lookup_it_still_says_so(tmp_path):
    s = _session(tmp_path, NoBackend())
    zips, notes = _calculated(s)
    assert zips == ["", "", ""] and set(notes) == {"no_lookup_available"}
    assert zip_resolver(NoBackend()) is None


def test_only_an_exact_high_match_gives_a_zip():
    class Low:
        name = "geosupport"

        def lookup(self, house, street, place):
            from wholecount.engine.geo.types import GeoResult
            return GeoResult("low", "matched_street_only", 40.0, -73.0, "Brooklyn", "11201", None, None, "geosupport", None)
    assert zip_resolver(Low()).zip_for("10 Oak St", "Brooklyn") is None
    assert zip_resolver(r_fixture.reference()).zip_for("Oak St", "Brooklyn") is None      # no house number
