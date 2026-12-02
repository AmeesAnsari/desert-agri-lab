from desert_agri import check
from desert_agri.__main__ import main, overlaps
from desert_agri.simulate import clean_series, with_faults


def test_clean_series_has_no_findings():
    for seed in range(20):
        readings, irrigation = clean_series(seed=seed)
        assert check(readings, irrigation) == []


def test_every_injected_fault_is_found():
    for seed in range(30):
        readings, irrigation, faults = with_faults(seed=seed)
        found = check(readings, irrigation)
        for fault in faults:
            assert any(overlaps(f, fault) for f in found), (seed, fault)


def test_irrigation_is_not_a_leak():
    readings, irrigation = clean_series(seed=1)
    assert not [f for f in check(readings, irrigation) if f.kind == "unexpected_wetting"]
    # Without the valve log, the daily irrigation would look like unexplained wetting.
    assert [f for f in check(readings, set()) if f.kind == "unexpected_wetting"]


def test_cli_runs(capsys):
    assert main(["plan", "--tmax", "42", "--tmin", "30", "--date", "2026-07-15"]) == 0
    assert "Date palm: apply" in capsys.readouterr().out
    assert main(["bench", "--seeds", "5"]) == 0
    assert main(["plan", "--tmax", "20", "--tmin", "30"]) == 2
