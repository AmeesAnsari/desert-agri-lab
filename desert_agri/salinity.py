"""Salinity: how much extra water flushes salt below the roots, and what yield to expect.

Formulas from FAO Irrigation and Drainage Paper 29 (Ayers and Westcot, 1985):
the leaching requirement LR = ECw / (5 * ECe - ECw) (after Rhoades, 1974), and the
Maas-Hoffman yield response, Y = 100 - b * (ECe - a).
"""

from __future__ import annotations

from .crops import Crop

# FAO-29 rule of thumb: with a leaching fraction of about 15-20%, average root-zone
# salinity (ECe) settles near 1.5 times the irrigation water's salinity (ECw).
ECE_PER_ECW = 1.5


def leaching_requirement(ecw: float, crop: Crop) -> float:
    """Fraction of applied water that must drain below the roots to hold ECe at the crop's threshold."""
    if ecw < 0:
        raise ValueError("ECw cannot be negative")
    limit = 5 * crop.ece_threshold
    if ecw >= limit:
        raise ValueError(f"water at {ecw} dS/m is too salty to irrigate {crop.name} without yield loss")
    return ecw / (limit - ecw)


def expected_ece(ecw: float) -> float:
    return ECE_PER_ECW * ecw


def relative_yield(ece: float, crop: Crop) -> float:
    """Expected yield as a percentage of the crop's potential at soil salinity ECe (dS/m)."""
    return max(0.0, min(100.0, 100.0 - crop.ece_slope * (ece - crop.ece_threshold)))
