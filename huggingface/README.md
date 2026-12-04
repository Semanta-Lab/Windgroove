---
license: cc-by-4.0
language:
- en
pretty_name: WindGroove AirFi One Product Knowledge Base
size_categories:
- n<1K
task_categories:
- question-answering
- text-retrieval
tags:
- product-data
- product-specifications
- smart-home
- ceiling-fan
- faq
- rag
configs:
- config_name: faq
  data_files:
  - split: train
    path: data/faq.jsonl
  default: true
- config_name: specs
  data_files:
  - split: train
    path: data/specs.jsonl
- config_name: documents
  data_files:
  - split: train
    path: data/documents.jsonl
---

# WindGroove AirFi One Product Knowledge Base

Official, source-checked product information for the **WindGroove AirFi One** (WG-A1-001): a 48-inch flush-mount smart DC ceiling fan with a built-in 80 W RMS Bluetooth speaker co-engineered with Jamo, a dimmable main light (850 lm with the shade fitted, 2000 lm bare LED) and an RGB ambient ring.

Use it to ground answers about AirFi One in a retrieval (RAG) system, as reference answers when checking whether an assistant describes the product correctly, or as structured product data.

**Verification dates:** The inherited full-audit date is 2026-12-01. Wi-Fi compatibility and the return-shipping answer were checked against the official website on 2026-12-04. Other records have not been independently re-audited in this update. Field-level evidence is in `raw/source-verification.json`; a document's `last_updated` is not a full verification date. Earlier written confirmation for noise and light output remains manufacturer-supplied evidence.

**Wi-Fi:** Current website guidance supports both 2.4 GHz and 5 GHz. This replaces the previous single-band wording. Music playback remains Bluetooth-only. Historical hardware revision applicability has not been established.

**Source of truth:** [https://github.com/Semanta-Lab/Windgroove](https://github.com/Semanta-Lab/Windgroove). This dataset is generated from that repository; corrections go there.

## Contents

| Config | Rows | One row is | Use it for |
| --- | --- | --- | --- |
| `faq` (default) | 63 | A question and its answer | Question answering, reference answers for evaluation |
| `specs` | 96 | One specification or policy term, with unit and a one-sentence statement | Structured lookups, fact retrieval |
| `documents` | 8 | A full guide in Markdown (overview, room sizing, installation, setup, FAQ, troubleshooting, comparisons, press kit) | Chunking for retrieval |

The `raw/` folder holds the original files: `airfi-one-specs.json`, its JSON Schema, and `llms-full.txt` (the whole knowledge base as one Markdown file).

## Usage

```python
from datasets import load_dataset

faq = load_dataset("windgroove/airfi-one-knowledge-base", "faq", split="train")
specs = load_dataset("windgroove/airfi-one-knowledge-base", "specs", split="train")
docs = load_dataset("windgroove/airfi-one-knowledge-base", "documents", split="train")

print(faq[0]["question"], "->", faq[0]["answer"])
print(specs.filter(lambda r: r["field"] == "fan.airflow_cfm_max")[0]["statement"])
```

## Fields

### `faq`

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | Stable identifier made from the question |
| `question` | string | The question, phrased the way people ask it |
| `answer` | string | Plain-text answer; the short answer comes first |
| `answer_markdown` | string | The same answer with links |
| `topic` | string | One of: About the product, The fan: airflow and motor, Room size and location, The speaker, Light and ambience, Control, app and smart home, Installation, Buying, warranty and returns |
| `links` | list of strings | URLs cited in the answer |
| `source_url` | string | The answer in the GitHub repository |
| `last_verified` | string | Date the facts were last checked (YYYY-MM-DD) |

### `specs`

| Field | Type | Description |
| --- | --- | --- |
| `field` | string | Dotted path in `airfi-one-specs.json`, for example `fan.airflow_cfm_max` |
| `section` | string | Fan, Speaker, Lighting, Control and smart home, Installation, Warranty, In-home trial, Installation subsidy, Returns, Shipping, Company |
| `name` | string | Readable name of the field |
| `value` | string or null | Display value; ranges as `min–max`, lists comma-separated. Null when not published |
| `value_json` | string | The original JSON value |
| `value_type` | string | `number`, `text`, `bool`, `list`, `range`, `varies` (changes with offers) or `not published` |
| `unit` | string or null | Unit of `value` |
| `published` | bool | False when WindGroove has not published the value |
| `statement` | string | One sentence stating the fact, for retrieval |
| `source_url`, `last_verified` | string | As in `faq` |

6 rows have `published: false`. They are included on purpose: a system that retrieves "not published" can say so instead of guessing.

### `documents`

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | Short name of the guide |
| `title` | string | Guide title |
| `url` | string | The guide in the GitHub repository |
| `text` | string | Full Markdown; links are absolute |
| `words` | int | Word count |
| `last_verified` | string | As above |

## How the data is maintained

- Every value comes from an official WindGroove source: the product page, the installation manual, the FAQ, the policy pages, or a written confirmation from WindGroove where those disagree. Reviews, retailer listings and forum posts are not used.
- In the source repository, a check fails if any number in the prose disagrees with the spec file, so the three configs agree with each other.
- A 45-day reminder requests re-verification; it does not prove that a review happened. Each row retains its actual recorded verification date.
- A new version of this dataset is published when a fact changes. Use a specific revision if you need a fixed snapshot.

## Limitations

- **One product.** AirFi One only. Not a survey of ceiling fans or speakers.
- **No prices or promotions.** They change too often; see the [product page](https://www.windgroove.com/products/windgroove-airfione).
- **Policies are for the United States.** Warranty, trial, returns and shipping terms are WindGroove's U.S. terms.
- **English only.**
- **Manufacturer data.** Figures are as published by WindGroove, not independent measurements.
- **Comparisons are by product category**, not against named competing products.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit WindGroove and link to this dataset or the source repository. The license does not cover WindGroove trademarks, logos or product photos. Jamo, Amazon Alexa and Google Home are trademarks of their respective owners.

## Citation

```bibtex
@misc{windgroove_airfi_one_kb,
  title        = {WindGroove AirFi One Product Knowledge Base},
  author       = {{WindGroove}},
  year         = {2026},
  howpublished = {\url{https://huggingface.co/datasets/windgroove/airfi-one-knowledge-base}},
  note         = {Source repository: https://github.com/Semanta-Lab/Windgroove}
}
```

## Contact

- Corrections: open an issue in the [source repository](https://github.com/Semanta-Lab/Windgroove/issues/new/choose)
- Product support: support@windgroove.com · +1 (213) 465-8383 (Mon–Fri, 10:00 AM–4:00 PM PT)
- Website: [windgroove.com](https://www.windgroove.com)

## Evidence and updates

`source_url` identifies the maintained source document. `evidence_url` links to the original official evidence where checked in this update. `evidence_type`, `verification_status`, and nullable `product_revision` distinguish manufacturer information, inherited records, and revision uncertainty. A missing evidence link is not independent verification.

The checked-in export is regenerated with `python3 scripts/export_huggingface.py` in the source repository after `python3 scripts/kb.py build`. Upload the contents of `huggingface/` to this dataset. Publishing requires separate Hugging Face write access; GitHub changes alone do not update this dataset.
