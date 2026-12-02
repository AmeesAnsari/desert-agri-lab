import pytest

from desert_agri import get_crop, irrigation_plan, leaching_requirement, relative_yield


def test_leaching_requirement_fao29_formula():
    palm = get_crop("date_palm")  # threshold ECe 4.0 dS/m
    assert leaching_requirement(3.0, palm) == pytest.approx(3.0 / (20 - 3.0))


def test_water_too_salty_is_refused():
    with pytest.raises(ValueError):
        leaching_requirement(13.0, get_crop("tomato"))


def test_relative_yield_maas_hoffman():
    tomato = get_crop("tomato")  # 2.5 dS/m threshold, 9.9 %/dS/m
    assert relative_yield(2.0, tomato) == 100
    assert relative_yield(5.0, tomato) == pytest.approx(100 - 9.9 * 2.5)
    assert relative_yield(50, tomato) == 0


def test_plan_arithmetic_and_units():
    p = irrigation_plan("date_palm", "mid", 42, 30, 25.1, 196, ecw=3.0, area_m2=100)
    assert p.etc_mm == pytest.approx(0.95 * p.et0_mm)
    assert p.gross_mm == pytest.approx(p.etc_mm / (0.9 * (1 - p.leaching_fraction)))
    assert p.litres == pytest.approx(p.gross_mm * 100)  # 1 mm over 1 m² is 1 litre
    assert any("leaching" in r for r in p.reasons)


def test_saltier_water_needs_more_water():
    fresh = irrigation_plan("tomato", "mid", 35, 22, 25.1, 60, ecw=0.5, area_m2=1)
    salty = irrigation_plan("tomato", "mid", 35, 22, 25.1, 60, ecw=3.0, area_m2=1)
    assert salty.gross_mm > fresh.gross_mm
    assert salty.expected_yield_pct < fresh.expected_yield_pct


def test_rain_reduces_need():
    dry = irrigation_plan("barley", "mid", 28, 15, 25.1, 30, ecw=1.0, area_m2=1)
    wet = irrigation_plan("barley", "mid", 28, 15, 25.1, 30, ecw=1.0, area_m2=1, rain_mm=2)
    assert wet.gross_mm < dry.gross_mm


def test_unknown_crop_and_stage():
    with pytest.raises(ValueError):
        irrigation_plan("rice", "mid", 30, 20, 25, 100, 1.0, 1)
    with pytest.raises(ValueError):
        irrigation_plan("tomato", "harvest", 30, 20, 25, 100, 1.0, 1)
