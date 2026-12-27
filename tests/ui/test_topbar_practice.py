"""M12 question 15, answered in M15: with example data loaded, the top bar says the sample file places the practice
addresses, not the computer's "Addresses will not be placed". A real batch still shows the computer's backend."""
import dataclasses

from tools import screen_fixtures as F
from wholecount import copy
from wholecount.ui.frame.topbar import backend_text


def test_practice_shows_the_sample_line_whatever_the_computer_has():
    v = F.after_run()
    for backend in ("none", "reference", "geosupport"):
        practice = dataclasses.replace(v, practice=True, backend=backend, release="25C")
        assert backend_text(practice) == (copy.get("top.backend.sample"), "")


def test_a_real_batch_shows_the_computers_backend():
    v = dataclasses.replace(F.after_run(), practice=False, backend="none")
    assert backend_text(v) == (copy.get("top.backend.none"), "")
    v = dataclasses.replace(v, backend="reference")
    assert backend_text(v) == (copy.get("top.backend.reference"), "")
