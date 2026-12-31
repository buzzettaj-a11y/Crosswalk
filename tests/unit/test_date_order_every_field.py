"""M11 question 3, answered in M15: during Process, every date field uses its own answer from Match your columns (date
order and the two-digit year rule), not only Date_of_Birth."""
from tests.fixtures.session import r_fixture
from tests.support.m11 import write_csv
from wholecount.engine.dateorder import DateFieldSetting, DateOrder, TwoDigitRule
from wholecount.engine.geo.backend import NoBackend
from wholecount.engine.schema import FieldType
from wholecount.session import commands as C
from wholecount.session.runner import process

HEADER = ["Client ID", "First Name", "Last Name", "DOB", "Visit Date", "Zip"]
ROWS = [["V1", "Ana", "Lee", "1980-01-02", "03/04/2020", "11201"],
        ["V2", "Bo", "Roe", "1981-02-03", "05/06/2021", "11201"],
        ["V3", "Cy", "Kim", "1982-03-04", "07/08/22", "11201"]]


def _session(tmp_path, visit_setting=None):
    p = write_csv(tmp_path / "v.csv", HEADER, ROWS)
    s = r_fixture.session(tmp_path / "w", backend=NoBackend(), paths=[p])
    s.history.execute(C.SetupChange("schema", "schema", s.schema().add_custom("Visit_Date", FieldType.DATE)))
    s.history.execute(C.SetupChange("mappings", ("v.csv", 0, "Visit_Date"), "Visit Date"))
    if visit_setting is not None:
        s.history.execute(C.SetupChange("date_orders", ("v.csv", 0, "Visit_Date"), visit_setting))
    process(s)
    return s


def _visits(s):
    return [r.value("Visit_Date") for r in sorted(s.results.rows.values(), key=lambda r: r.row_number)]


def test_a_custom_date_field_uses_its_own_order_answer(tmp_path):
    day_first = _session(tmp_path / "d", DateFieldSetting(DateOrder.DAY_FIRST, TwoDigitRule(50)))
    month_first = _session(tmp_path / "m", DateFieldSetting(DateOrder.MONTH_FIRST, TwoDigitRule(50)))
    assert _visits(day_first) == ["2020-04-03", "2021-06-05", "2022-08-07"]
    assert _visits(month_first) == ["2020-03-04", "2021-05-06", "2022-07-08"]


def test_the_two_digit_rule_is_the_fields_own(tmp_path):
    s = _session(tmp_path, DateFieldSetting(DateOrder.MONTH_FIRST, TwoDigitRule(10)))
    assert _visits(s)[2] == "1922-07-08"
