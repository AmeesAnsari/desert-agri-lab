"""Command line: `desert-agri plan`, `desert-agri check` and `desert-agri bench`."""

from __future__ import annotations

import argparse
import datetime as dt
import sys

from .crops import CROPS, STAGES
from .plan import EFFICIENCY, irrigation_plan
from .sensors import check
from .simulate import with_faults

KINDS = ("out_of_range", "flatline", "spike", "unexpected_wetting")


def cmd_plan(a: argparse.Namespace) -> int:
    day = dt.date.fromisoformat(a.date).timetuple().tm_yday
    p = irrigation_plan(a.crop, a.stage, a.tmax, a.tmin, a.lat, day, a.ecw, a.area, a.method, a.rain)
    print(f"{p.crop}: apply {p.gross_mm:.1f} mm today ({p.litres:,.0f} litres over {a.area:,.0f} m²)")
    for r in p.reasons:
        print(f"  - {r}")
    return 0


def overlaps(f, fault) -> bool:
    return f.kind == fault.kind and not (f.end < fault.start or f.start > fault.end)


def cmd_bench(a: argparse.Namespace) -> int:
    hits = {k: 0 for k in KINDS}
    false_pos = 0
    findings = 0
    for seed in range(a.seeds):
        readings, irrigation, faults = with_faults(seed=seed)
        found = check(readings, irrigation)
        findings += len(found)
        for fault in faults:
            hits[fault.kind] += any(overlaps(f, fault) for f in found)
        false_pos += sum(not any(overlaps(f, fault) for fault in faults) for f in found)
    print(f"Sensor checks on {a.seeds} synthetic 14-day series, one fault of each kind per series\n")
    print("| Fault | Detected |")
    print("|---|---|")
    for k in KINDS:
        print(f"| {k} | {hits[k]}/{a.seeds} |")
    precision = (findings - false_pos) / findings if findings else 1.0
    print(f"\nFindings: {findings}, false alarms: {false_pos}, precision {precision:.1%}")
    print("Synthetic data only: field precision has to be measured on real sensors.")
    return 0


def cmd_check(a: argparse.Namespace) -> int:
    readings, irrigation, _ = with_faults(seed=a.seed)
    for f in check(readings, irrigation):
        print(f"day {f.start // 24 + 1} {f.start % 24:02d}:00  {f.kind:<19} {f.detail}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="desert-agri", description="Irrigation and sensor tools for hot, saline, water-scarce farms.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="today's irrigation for one plot")
    p.add_argument("--crop", choices=sorted(CROPS), default="date_palm")
    p.add_argument("--stage", choices=STAGES, default="mid")
    p.add_argument("--tmax", type=float, required=True)
    p.add_argument("--tmin", type=float, required=True)
    p.add_argument("--lat", type=float, default=25.1)
    p.add_argument("--date", default=dt.date.today().isoformat())
    p.add_argument("--ecw", type=float, default=1.0, help="irrigation water salinity, dS/m")
    p.add_argument("--area", type=float, default=100.0, help="plot area, m²")
    p.add_argument("--method", choices=sorted(EFFICIENCY), default="drip")
    p.add_argument("--rain", type=float, default=0.0, help="rain today, mm")
    p.set_defaults(fn=cmd_plan)
    c = sub.add_parser("check", help="run the sensor checks on a synthetic series")
    c.add_argument("--seed", type=int, default=0)
    c.set_defaults(fn=cmd_check)
    b = sub.add_parser("bench", help="measure the sensor checks on synthetic faults")
    b.add_argument("--seeds", type=int, default=20)
    b.set_defaults(fn=cmd_bench)
    a = ap.parse_args(argv)
    try:
        return a.fn(a)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
