"""Synthetic soil-moisture series with labelled sensor faults, for testing the checks."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

FIELD_CAPACITY = 32.0
WILTING_POINT = 12.0
IRRIGATION_HOUR = 5  # valves open at 05:00, before the heat


@dataclass(frozen=True)
class Fault:
    kind: str
    start: int
    end: int


def clean_series(days: int = 14, seed: int = 0) -> tuple[list[float], set[int]]:
    """Hourly volumetric water content (%) for a drip-irrigated plot, watered once a day."""
    rng = random.Random(seed)
    v = FIELD_CAPACITY
    out: list[float] = []
    irrigation: set[int] = set()
    for h in range(days * 24):
        hour = h % 24
        if hour == IRRIGATION_HOUR:
            v = FIELD_CAPACITY
            irrigation.add(h)
        else:
            k = 0.05 if 8 <= hour <= 18 else 0.015  # dries faster in the day
            v = WILTING_POINT + (v - WILTING_POINT) * math.exp(-k)
        out.append(round(v + rng.gauss(0, 0.05), 2))
    return out, irrigation


def with_faults(days: int = 14, seed: int = 0) -> tuple[list[float], set[int], list[Fault]]:
    """A clean series with one fault of each kind, placed away from irrigation and each other."""
    rng = random.Random(seed + 1000)
    readings, irrigation = clean_series(days, seed)
    faults: list[Fault] = []
    taken: list[tuple[int, int]] = []

    def slot(length: int, margin: int = 4) -> int:
        while True:
            s = rng.randrange(24, len(readings) - length - 24)
            span = range(s - margin, s + length + margin)
            near_valve = any(h in irrigation for h in span)
            clash = any(not (s + length + margin < a or s - margin > b) for a, b in taken)
            if not near_valve and not clash:
                taken.append((s, s + length - 1))
                return s

    s = slot(3)
    for h in range(s, s + 3):
        readings[h] = rng.choice((-5.0, 75.0))
    faults.append(Fault("out_of_range", s, s + 2))

    s = slot(1)
    readings[s] = round(readings[s] + rng.choice((-1, 1)) * rng.uniform(12, 20), 2)
    faults.append(Fault("spike", s, s))

    s = slot(6)
    for i, h in enumerate(range(s, len(readings))):
        if h in irrigation:
            break
        readings[h] = round(readings[h] + min(i + 1, 6) * 1.5, 2)
    faults.append(Fault("unexpected_wetting", s, s + 5))

    # A stuck sensor ignores the valve, so it may span an irrigation hour.
    s = rng.randrange(24, len(readings) - 48)
    while any(not (s + 24 < a - 4 or s > b + 4) for a, b in taken):
        s = rng.randrange(24, len(readings) - 48)
    stuck = readings[s]
    for h in range(s, s + 24):
        readings[h] = stuck
    faults.append(Fault("flatline", s, s + 23))
    return readings, irrigation, faults
