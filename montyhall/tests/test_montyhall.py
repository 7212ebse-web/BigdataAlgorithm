import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import montyhall as mh  # noqa: E402


def test_host_never_opens_car_or_pick():
    rng = random.Random(0)
    for _ in range(2000):
        r = mh.choose(mh.new_round(rng), rng.choice(mh.DOORS), rng)
        assert r.opened not in (r.car, r.pick)


def test_switch_goes_to_remaining_door():
    r = mh.decide(mh.choose(mh.Round(car=2), 0), switch=True)
    assert r.final == 2 and r.won and r.switched


def test_large_simulation_matches_theory():
    s = mh.simulate(mh.Stats(), 20000, random.Random(42))
    assert s.total == 20000
    assert s.stay_rate == pytest.approx(1 / 3, abs=0.02)
    assert s.switch_rate == pytest.approx(2 / 3, abs=0.02)
    assert len(s.history) == 20000


def test_streamlit_app_renders():
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    assert not at.exception
    at.button(key="pick0").click().run()
    assert not at.exception
