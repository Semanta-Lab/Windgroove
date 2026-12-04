# Data files

| File | What it is |
| --- | --- |
| [`airfi-one-specs.json`](airfi-one-specs.json) | Every published AirFi One spec and policy term. **Edit this file**; everything else is checked against it |
| [`airfi-one-specs.schema.json`](airfi-one-specs.schema.json) | JSON Schema (draft 2020-12) for the file above |
| [`airfi-one.jsonld`](airfi-one.jsonld) | schema.org `Product`, generated from the spec file by `scripts/kb.py build`. Contains no price or availability |

Stable raw URL for integrations:

```
https://raw.githubusercontent.com/Semanta-Lab/Windgroove/main/data/airfi-one-specs.json
```

## Conventions

- **`null` means not published** by WindGroove, or official sources disagree. It never means zero or "no".
- **Units are in the field name:** `_in` inches, `_ft` feet, `_mm` millimetres, `_kg`, `_lb`, `_w` watts, `_w_rms` watts RMS, `_hz`, `_db`, `_k` kelvin, `_cfm` cubic feet per minute, `_ghz`.
- **Two-number arrays are ranges** `[minimum, maximum]`: `dimming_percent`, `processing_business_days`, `transit_business_days`.
- **`last_verified`** is the date every value was last checked against the URLs in `sources`.
- **`schema_version`** changes when fields are added (minor) or renamed or removed (major). Pin to a release tag if you need a fixed shape.
- **No price.** It changes with promotions; read it from the [product page](https://www.windgroove.com/products/windgroove-airfione).

## Fields

| Section | Contents |
| --- | --- |
| `fan` | Size, weight, mounting, blades, motor (`type`, `power_w`, `reversible`), speeds, airflow, noise, electrical input, wiring, location rating |
| `audio` | Total and per-driver power, enclosure, frequency response, music sources, multi-unit sync |
| `lighting` | Main light (`lumens_with_shade` as installed, `lumens_bare` for the LED alone, CRI, colour temperatures, dimming range, power) and RGB ambient ring |
| `control` | Remote, app, voice assistants, Wi-Fi bands |
| `installation` | Electrician recommendation, outlet box, minimum clearances |
| `warranty`, `trial`, `installation_subsidy`, `returns`, `shipping` | Policy terms from the refund policy and FAQ. Amounts that change with offers are `null` |
| `company` | Contact details |

`fan.noise_db_max` means operating noise is below this value. `control.wifi.bands_ghz` lists the bands units on sale support. `confirmations` records written answers from WindGroove that settle values where official sources disagreed, and which fields they cover.

`fan.motor.power_w` is the motor's power as published on the product page. `fan.power_consumption_w` is the draw of the whole fixture (motor, lights and speaker together), which WindGroove has not published.
