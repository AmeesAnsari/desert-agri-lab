"""Quality checks for hourly soil-moisture readings (volumetric water content, %).

A planner is only as good as its sensors. These checks catch the common failures before
a bad reading drives an irrigation decision, and flag wetting that no irrigation explains,
which usually means a leaking line or emitter.
"""

from __future__ import annotations

from dataclasses import dataclass

VWC_MIN, VWC_MAX = 0.0, 60.0
FLATLINE_HOURS = 12
SPIKE_POINTS = 8.0
WETTING_POINTS = 1.5  # healthy soil never gets wetter without water, so a small sustained rise counts
WETTING_WINDOW = 3


@dataclass(frozen=True)
class Finding:
    kind: str  # "out_of_range" | "flatline" | "spike" | "unexpected_wetting"
    start: int  # hour index, inclusive
    end: int  # hour index, inclusive
    detail: str


def _in_range(v: float) -> bool:
    return VWC_MIN <= v <= VWC_MAX


def check(readings: list[float], irrigation_hours: set[int] | frozenset[int] = frozenset()) -> list[Finding]:
    """Return findings for a series of hourly readings. `irrigation_hours` are the hours a valve opened."""
    out: list[Finding] = []
    n = len(readings)

    # Impossible values.
    i = 0
    while i < n:
        if not _in_range(readings[i]):
            j = i
            while j + 1 < n and not _in_range(readings[j + 1]):
                j += 1
            out.append(Finding("out_of_range", i, j, f"{readings[i]:.1f}% is outside {VWC_MIN:.0f}-{VWC_MAX:.0f}%"))
            i = j + 1
        else:
            i += 1

    # A stuck sensor repeats the same value; real soil always moves a little.
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(readings[j + 1] - readings[i]) < 0.01:
            j += 1
        if j - i + 1 >= FLATLINE_HOURS:
            out.append(Finding("flatline", i, j, f"stuck at {readings[i]:.1f}% for {j - i + 1} hours"))
        i = j + 1

    # A single reading that jumps and comes straight back.
    spikes: set[int] = set()
    for k in range(1, n - 1):
        a, b, c = readings[k - 1], readings[k], readings[k + 1]
        if not (_in_range(a) and _in_range(b) and _in_range(c)):
            continue
        up, down = b - a, c - b
        if abs(up) > SPIKE_POINTS and abs(down) > SPIKE_POINTS and up * down < 0:
            out.append(Finding("spike", k, k, f"jumped {up:+.1f} points for one hour"))
            spikes.add(k)

    # Soil getting wetter, and staying wetter, with no valve open: a leak or a mis-scheduled zone.
    k = WETTING_WINDOW
    while k < n - 2:
        window = readings[k - WETTING_WINDOW : k + 3]
        valve = any(h in irrigation_hours for h in range(k - WETTING_WINDOW, k + 1))
        rise = readings[k] - readings[k - WETTING_WINDOW]
        sustained = readings[k + 2] - readings[k - WETTING_WINDOW] >= WETTING_POINTS
        clean = all(_in_range(v) for v in window) and not any(h in spikes for h in range(k - WETTING_WINDOW, k + 3))
        if not valve and rise >= WETTING_POINTS and sustained and clean:
            out.append(Finding("unexpected_wetting", k - WETTING_WINDOW, k, f"rose {rise:.1f} points with no irrigation"))
            k += WETTING_WINDOW + 3
        else:
            k += 1
    return sorted(out, key=lambda f: (f.start, f.kind))
