"""A daily irrigation plan for one plot, with the reasoning written out."""

from __future__ import annotations

from dataclasses import dataclass, field

from .crops import get_crop
from .salinity import expected_ece, leaching_requirement, relative_yield
from .water import et0_hargreaves

EFFICIENCY = {"drip": 0.90, "sprinkler": 0.75, "surface": 0.60}


@dataclass
class Plan:
    crop: str
    et0_mm: float
    kc: float
    etc_mm: float
    net_mm: float
    leaching_fraction: float
    gross_mm: float
    litres: float
    expected_yield_pct: float
    reasons: list[str] = field(default_factory=list)


def irrigation_plan(
    crop: str,
    stage: str,
    tmax: float,
    tmin: float,
    lat_deg: float,
    day_of_year: int,
    ecw: float,
    area_m2: float,
    method: str = "drip",
    rain_mm: float = 0.0,
) -> Plan:
    """Water to apply today. 1 mm over 1 m2 is 1 litre.

    gross = (ETc - rain) / (efficiency * (1 - LR)), where ETc = Kc * ET0.
    Rain is treated as fully effective, which is reasonable for the light rain of
    desert climates and generous for heavy storms.
    """
    if area_m2 <= 0:
        raise ValueError("area must be positive")
    if method not in EFFICIENCY:
        raise ValueError(f"method must be one of {', '.join(EFFICIENCY)}")
    c = get_crop(crop)
    et0 = et0_hargreaves(tmax, tmin, lat_deg, day_of_year)
    kc = c.kc(stage)
    etc = kc * et0
    net = max(0.0, etc - rain_mm)
    lr = leaching_requirement(ecw, c)
    eff = EFFICIENCY[method]
    gross = net / (eff * (1 - lr))
    yield_pct = relative_yield(expected_ece(ecw), c)
    reasons = [
        f"Reference evapotranspiration (Hargreaves) is {et0:.1f} mm/day at {tmin:.0f}-{tmax:.0f} °C.",
        f"{c.name} in its {stage} stage uses Kc {kc:.2f}, so the crop needs {etc:.1f} mm/day.",
    ]
    if rain_mm:
        reasons.append(f"Rain covers {min(rain_mm, etc):.1f} mm of that.")
    reasons.append(
        f"Water at {ecw:.1f} dS/m needs a leaching fraction of {lr:.0%} to keep root-zone salinity at the crop's limit."
    )
    reasons.append(f"{method.capitalize()} irrigation is about {eff:.0%} efficient, so apply {gross:.1f} mm.")
    if yield_pct < 100:
        reasons.append(f"At this water salinity, expect about {yield_pct:.0f}% of potential yield.")
    return Plan(c.name, et0, kc, etc, net, lr, gross, gross * area_m2, yield_pct, reasons)
