"""Crop water demand from temperature: FAO-56 extraterrestrial radiation and Hargreaves ET0.

References
----------
Allen, Pereira, Raes and Smith (1998), *Crop evapotranspiration*, FAO Irrigation and
Drainage Paper 56: equation 21 (extraterrestrial radiation, Ra), equation 52
(Hargreaves reference evapotranspiration) and Table 12 (crop coefficients).
"""

from __future__ import annotations

import math

GSC = 0.0820  # solar constant, MJ m-2 min-1


def extraterrestrial_radiation(lat_deg: float, day_of_year: int) -> float:
    """Ra in MJ m-2 day-1 for a latitude (degrees, south negative) and day of year (FAO-56 eq. 21)."""
    if not -90 <= lat_deg <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    if not 1 <= day_of_year <= 366:
        raise ValueError("day_of_year must be between 1 and 366")
    phi = math.radians(lat_deg)
    dr = 1 + 0.033 * math.cos(2 * math.pi * day_of_year / 365)
    delta = 0.409 * math.sin(2 * math.pi * day_of_year / 365 - 1.39)
    ws = math.acos(max(-1.0, min(1.0, -math.tan(phi) * math.tan(delta))))
    return (24 * 60 / math.pi) * GSC * dr * (
        ws * math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * math.sin(ws)
    )


def et0_hargreaves(tmax: float, tmin: float, lat_deg: float, day_of_year: int) -> float:
    """Reference evapotranspiration in mm/day from daily max and min air temperature (FAO-56 eq. 52).

    Hargreaves needs only temperature, which suits farms without a full weather station.
    It is less accurate than Penman-Monteith, especially near the coast where humidity
    and wind matter; calibrate against a local station when one is available.
    """
    if tmax < tmin:
        raise ValueError("tmax must be at least tmin")
    ra = extraterrestrial_radiation(lat_deg, day_of_year)
    tmean = (tmax + tmin) / 2
    return 0.0023 * (tmean + 17.8) * math.sqrt(tmax - tmin) * 0.408 * ra
