import math

import pytest

from desert_agri import et0_hargreaves, extraterrestrial_radiation


def test_ra_matches_fao56_example_8():
    # FAO-56 Example 8: 20°S on 3 September (day 246) gives Ra = 32.2 MJ m-2 day-1.
    assert extraterrestrial_radiation(-20, 246) == pytest.approx(32.2, abs=0.05)


def test_ra_is_higher_in_summer_than_winter_in_dubai():
    assert extraterrestrial_radiation(25.1, 172) > extraterrestrial_radiation(25.1, 355) + 10


def test_hargreaves_matches_hand_calculation():
    ra = extraterrestrial_radiation(25.1, 196)
    expected = 0.0023 * (36 + 17.8) * math.sqrt(12) * 0.408 * ra
    assert et0_hargreaves(42, 30, 25.1, 196) == pytest.approx(expected)


def test_uae_summer_et0_is_plausible():
    assert 6 < et0_hargreaves(42, 30, 25.1, 196) < 9


@pytest.mark.parametrize("args", [(30, 35, 25, 100), (35, 30, 95, 100), (35, 30, 25, 0)])
def test_rejects_bad_input(args):
    with pytest.raises(ValueError):
        et0_hargreaves(*args)
