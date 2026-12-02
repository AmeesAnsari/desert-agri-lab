# desert-agri-lab

[![CI](https://github.com/AmeesAnsari/desert-agri-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/AmeesAnsari/desert-agri-lab/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Irrigation planning, salinity management and soil-sensor checks for farms in hot, saline, water-scarce places like the UAE. It is pure Python with no dependencies, every number has a published source, and the reasoning behind each plan is written out so a farmer or agronomist can check it.

## What it does

- **How much to water today.** Reference evapotranspiration from daily max and min temperature (Hargreaves, FAO-56), times the crop coefficient for the growth stage, adjusted for rain and the irrigation method's efficiency.
- **How much extra to flush salt.** The leaching requirement for your water's salinity and the crop's tolerance (FAO-29), and the yield you can expect at that salinity.
- **Whether the sensors can be trusted.** Hourly soil-moisture checks for impossible values, stuck sensors, one-hour spikes, and wetting that no irrigation explains, which usually means a leak.

```console
$ desert-agri plan --crop date_palm --tmax 42 --tmin 30 --date 2026-07-15 --ecw 3 --area 100
Date palm: apply 9.0 mm today (898 litres over 100 m²)
  - Reference evapotranspiration (Hargreaves) is 7.0 mm/day at 30-42 °C.
  - Date palm in its mid stage uses Kc 0.95, so the crop needs 6.7 mm/day.
  - Water at 3.0 dS/m needs a leaching fraction of 18% to keep root-zone salinity at the crop's limit.
  - Drip irrigation is about 90% efficient, so apply 9.0 mm.
  - At this water salinity, expect about 98% of potential yield.
```

Crops: date palm, tomato, cucumber and barley. Methods: drip, sprinkler and surface.

## Install

```bash
pip install -e ".[dev]"
desert-agri plan --help
desert-agri check --seed 3     # sensor checks on a synthetic series
desert-agri bench --seeds 200  # measure the sensor checks
pytest -q
```

## Sensor checks: what has been measured

On 200 synthetic 14-day hourly series, each with one fault of every kind:

| Fault | Detected |
|---|---|
| Out-of-range readings | 200/200 |
| Stuck sensor (flatline) | 200/200 |
| One-hour spike | 200/200 |
| Unexplained wetting (leak) | 200/200 |

800 of 802 findings matched an injected fault (99.8% precision). **This is synthetic data.** Real sensors drift, get buried by sand and respond to dew and fog, so precision in the field has to be measured on real deployments before anyone relies on it.

## Sources

- Allen, Pereira, Raes and Smith (1998), [*Crop evapotranspiration*](https://www.fao.org/4/x0490e/x0490e00.htm), FAO Irrigation and Drainage Paper 56: equations 21 (extraterrestrial radiation) and 52 (Hargreaves), and Table 12 (crop coefficients). The tests reproduce the paper's Example 8.
- Ayers and Westcot (1985), [*Water quality for agriculture*](https://www.fao.org/4/t0234e/t0234e00.htm), FAO Irrigation and Drainage Paper 29: the leaching requirement and the salt-tolerance table (after Maas and Hoffman).

## Limits

- Hargreaves uses temperature only. It is less accurate than Penman-Monteith, especially on the humid coast; calibrate against a local weather station when you can.
- Crop coefficients and salt tolerances are general published values. Local varieties, soils and growing conditions differ.
- This is a research tool, not agronomic advice. Check its plans against local expertise before using them on a farm.

## License

MIT
