"""Irrigation and sensor tools for hot, saline, water-scarce farms."""

from .crops import CROPS, Crop, get_crop
from .plan import Plan, irrigation_plan
from .salinity import leaching_requirement, relative_yield
from .sensors import Finding, check
from .water import et0_hargreaves, extraterrestrial_radiation

__all__ = [
    "CROPS", "Crop", "Finding", "Plan", "check", "et0_hargreaves", "extraterrestrial_radiation",
    "get_crop", "irrigation_plan", "leaching_requirement", "relative_yield",
]
__version__ = "0.1.0"
