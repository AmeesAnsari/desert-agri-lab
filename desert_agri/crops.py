"""Crop parameters used by the planner.

Crop coefficients (Kc) are from FAO-56 Table 12. Salt tolerance (threshold ECe in dS/m
and percent yield loss per dS/m above it) is from Ayers and Westcot (1985), *Water
quality for agriculture*, FAO Irrigation and Drainage Paper 29, Table 4, after Maas and
Hoffman. These are general values; local varieties and soils differ.
"""

from __future__ import annotations

from dataclasses import dataclass

STAGES = ("initial", "mid", "late")


@dataclass(frozen=True)
class Crop:
    name: str
    kc_initial: float
    kc_mid: float
    kc_late: float
    ece_threshold: float  # dS/m: soil salinity with no yield loss
    ece_slope: float  # % yield lost per dS/m above the threshold

    def kc(self, stage: str) -> float:
        if stage not in STAGES:
            raise ValueError(f"stage must be one of {', '.join(STAGES)}")
        return {"initial": self.kc_initial, "mid": self.kc_mid, "late": self.kc_late}[stage]


CROPS: dict[str, Crop] = {
    "date_palm": Crop("Date palm", 0.90, 0.95, 0.95, 4.0, 3.6),
    "tomato": Crop("Tomato", 0.60, 1.15, 0.80, 2.5, 9.9),
    "cucumber": Crop("Cucumber", 0.60, 1.00, 0.75, 2.5, 13.0),
    "barley": Crop("Barley", 0.30, 1.15, 0.25, 8.0, 5.0),
}


def get_crop(key: str) -> Crop:
    try:
        return CROPS[key]
    except KeyError:
        raise ValueError(f"unknown crop {key!r}; choose from {', '.join(CROPS)}") from None
