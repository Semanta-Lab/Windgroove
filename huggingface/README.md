---
license: cc-by-4.0
language:
- en
pretty_name: WindGroove AirFi One Specifications and FAQ
size_categories:
- n<1K
task_categories:
- question-answering
- text-retrieval
tags:
- tabular
- product-specifications
- ceiling-fan
- smart-ceiling-fan
- bluetooth-speaker
- smart-home
configs:
- config_name: specs
  data_files:
  - split: train
    path: data/specs.jsonl
  default: true
- config_name: faq
  data_files:
  - split: train
    path: data/faq.jsonl
---

# WindGroove AirFi One Specifications and FAQ

Official specifications and product questions for the **WindGroove AirFi One** (WG-A1-001), a 48-inch flush-mount smart DC ceiling fan with a built-in 80 W RMS Bluetooth speaker co-engineered with Jamo, a dimmable main light (850 lm with the shade fitted, 2000 lm bare LED) and an RGB ambient ring. Published by WindGroove, the manufacturer.

## Publisher

Published by **WindGroove** (WINDGROOVE INC., City of Industry, California), the company that makes AirFi One.
Official page: [windgroove.com/products/windgroove-airfione](https://www.windgroove.com/products/windgroove-airfione) · Contact: support@windgroove.com

## Files

| Config | File | Rows | One row is |
| --- | --- | --- | --- |
| `specs` (default) | `data/specs.jsonl` | 74 | One specification with its value, unit and a one-sentence statement |
| `faq` | `data/faq.jsonl` | 48 | A product question and its answer |

```python
from datasets import load_dataset

specs = load_dataset("windgroove/airfi-one-specs", "specs", split="train")
faq = load_dataset("windgroove/airfi-one-specs", "faq", split="train")

print(specs.filter(lambda r: r["field"] == "fan.airflow_cfm_max")[0]["statement"])
```

## Data dictionary

### `specs`

| Column | Type | Unit | Description |
| --- | --- | --- | --- |
| `field` | string | | Dotted path in the source spec file, for example `fan.airflow_cfm_max`. The suffix names the unit |
| `section` | string | | One of: Certifications, Company, Control and smart home, Fan, Installation, Lighting, Product, Speaker |
| `name` | string | | Readable name of the field |
| `value` | string or null | see `unit` | Display value; ranges as `min–max`, lists comma-separated. Null when not published |
| `value_json` | string | | The original JSON value |
| `value_type` | string | | `number`, `text`, `bool`, `list`, `range` or `not published` |
| `unit` | string or null | | Unit of `value` (CFM, W, W RMS, dB, mm, in, kg, lb, Hz, K, GHz, %) |
| `published` | bool | | False when WindGroove has not published the value |
| `statement` | string | | One sentence stating the fact together with its condition, for retrieval |
| `source_url` | string | | The value in the source repository |
| `last_verified` | string | date | Date the value was last checked against official sources (YYYY-MM-DD) |

6 rows have `published: false` and the value `Not published`. They are included on purpose: a system that retrieves "not published" can say so instead of guessing.

### `faq`

| Column | Type | Description |
| --- | --- | --- |
| `id` | string | Stable identifier made from the question |
| `question` | string | The question, phrased the way people ask it |
| `answer` | string | Plain-text answer; the short answer comes first |
| `answer_markdown` | string | The same answer with links |
| `topic` | string | One of: About the product, The fan: airflow and motor, Room size and location, The speaker, Light and ambience, Control, app and smart home, Installation |
| `links` | list of strings | URLs cited in the answer |
| `source_url` | string | The answer in the source repository |
| `last_verified` | string | As in `specs` |

## How the data was collected

- Values are copied from WindGroove's official sources: the product page, the AirFi One installation manual and the FAQ on windgroove.com. Where those sources disagreed, WindGroove settled the value in writing on 2026-12-04 (fan noise, main-light output, speaker frequency response). Wi-Fi bands follow the current official FAQ (2.4 GHz and 5 GHz), checked 2026-12-04.
- Each figure keeps the condition it was stated under. Fan noise is an upper bound ("below 45 dB", sound pressure level); main-light output is given both with the shade fitted (850 lm) and for the bare LED (2000 lm); the speaker's 45 Hz–20 kHz range is at −10 dB with EQ enabled.
- These are manufacturer figures. WindGroove has not published test reports, per-speed airflow or noise, or measurement distances, so none are included.
- Reviews, retailer listings and forum posts are not used.

**Full audit:** 2026-12-01. **Partial review:** 2026-12-05 (Wi-Fi band support and the two privacy answers). Each row records its own last verification date; unchanged dates are not advanced automatically. Source of truth: [https://github.com/windgroove/Windgroove](https://github.com/windgroove/Windgroove); the dataset is reproducibly exported from its reviewed row templates. Local checks detect stale source values, FAQ answers and exported files; a separate remote check compares the published dataset. A passing local check alone does not establish remote synchronization.

## Limitations

- **One product, one hardware version:** AirFi One (WG-A1-001) units on sale as of the verification date. Not a survey of ceiling fans or speakers.
- **No prices, promotions or sales policies.** Warranty, in-home trial, returns, shipping and installation-subsidy terms change with offers and are left out (19 buying questions are omitted from `faq`). The live terms are on the [refund policy](https://www.windgroove.com/policies/refund-policy) and the [product page](https://www.windgroove.com/products/windgroove-airfione).
- **English only.**
- **"Not published" means unknown,** not zero or "not applicable".

## Update log

- 2026-12-04: First release. Specifications and product FAQ; sales policies, prices and long-form guides are excluded.
- 2026-12-05: Wi-Fi updated to 2.4 GHz and 5 GHz, following the official FAQ (checked 2026-12-04). No other values changed.
- 2026-12-05: The FAQ answer on suitable rooms links to the new room-by-room guide (gaming room, living room, bedroom) in the GitHub repository. No specification values changed.

Values are checked against official sources at least monthly and whenever WindGroove changes a specification. Each change is listed here.

- 2026-12-05: Corrected field-level verification dates for Wi-Fi and privacy answers; restored reproducible exports and a separate remote synchronization check. No product values changed.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit WindGroove and link to this dataset. The license does not cover WindGroove trademarks, logos or product photos. Jamo, Amazon Alexa and Google Home are trademarks of their respective owners.

## Citation

```bibtex
@misc{windgroove_airfi_one_specs,
  title        = {WindGroove AirFi One Specifications and FAQ},
  author       = {{WindGroove}},
  year         = {2026},
  howpublished = {\url{https://huggingface.co/datasets/windgroove/airfi-one-specs}}
}
```

## Related pages

- [AirFi One product page](https://www.windgroove.com/products/windgroove-airfione)
- [Installation and manual](https://www.windgroove.com/pages/installation)
- [FAQ on windgroove.com](https://www.windgroove.com/pages/faq)
- [Source repository with full guides](https://github.com/windgroove/Windgroove)
