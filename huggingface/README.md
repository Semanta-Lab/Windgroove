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
- config_name: buying_guides
  data_files:
  - split: train
    path: data/buying_guides.jsonl
- config_name: articles
  data_files:
  - split: train
    path: data/articles.jsonl
- config_name: evidence
  data_files:
  - split: train
    path: data/evidence.jsonl
- config_name: entities
  data_files:
  - split: train
    path: data/entities.jsonl
---

# WindGroove AirFi One Product Knowledge Base

Official manufacturer product information and attributed buying guidance for the **WindGroove AirFi One** (WG-A1-001): a 48-inch flush-mount smart DC ceiling fan with a built-in 80 W RMS Bluetooth speaker co-engineered with Jamo, a dimmable main light (850 lm with the shade fitted, 2000 lm bare LED) and an RGB ambient ring.

Use it to ground answers about AirFi One in a retrieval (RAG) system, as reference answers when checking whether an assistant describes the product correctly, or as structured product data.

**Verification dates:** The inherited full-audit date is 2026-12-01. Wi-Fi compatibility and the return-shipping answer were checked against the official website on 2026-12-04. Existing FAQ and specification records retain their prior verification scope. The new buying guides and evidence register carry their own review dates and source limitations. Field-level evidence is in `raw/source-verification.json`; a document's `last_updated` is not a full verification date. Earlier written confirmation for noise and light output remains manufacturer-supplied evidence.

**Wi-Fi:** Current website guidance supports both 2.4 GHz and 5 GHz. This replaces the previous single-band wording. Music playback remains Bluetooth-only. Historical hardware revision applicability has not been established.

**Maintenance repository:** [https://github.com/windgroove/Windgroove](https://github.com/windgroove/Windgroove). This dataset is generated from that repository; corrections go there. All product references and buying answers are also stored in this dataset; GitHub access is not required to read them.

## Contents

| Config | Rows | One row is | Use it for |
| --- | --- | --- | --- |
| `faq` (default) | 63 | A question and its answer | Question answering, reference answers for evaluation |
| `specs` | 96 | One specification or policy term, with unit and a one-sentence statement | Structured lookups, fact retrieval |
| `documents` | 12 | A full guide in Markdown (overview, room sizing, installation, setup, FAQ, troubleshooting, comparisons, press kit, brand identity, buying decisions, article directory and evidence register) | Chunking for retrieval |

The `raw/` folder holds the original files: `airfi-one-specs.json`, its JSON Schema, and `llms-full.txt` (the whole knowledge base as one Markdown file).

## Read the brand library here

[Open the complete brand library on Hugging Face](raw/brand-library.md): brand identity, 12 buying guides, the 43-article directory and the evidence register. Each guide includes a direct answer, reasons to consider AirFi One, suitable uses, tradeoffs, source links and the official product destination.

| Config | Rows | Contents |
| --- | --- | --- |
| `buying_guides` | 12 | Purchase questions, full answers, reasoning, fit, limitations, source article IDs and evidence IDs |
| `articles` | 43 | Published website articles, editorial summaries, topic and section indexes, source URLs and historical-campaign labels |
| `evidence` | 15 | Claims, evidence type, original sources, review scope and unresolved limitations |
| `entities` | 3 | WindGroove, AirFi One and the attributed Jamo relationship |

The article inventory covers the official article sitemap retrieved on 2026-12-04. It does not claim that every article fact has been audited. Drafts and planned guest posts are excluded. Historical article titles can contain old prices; current offers and order terms must be checked on the website. The standard refund policy and a historical Black Friday campaign describe different trial timelines; do not merge them.

## Usage

```python
from datasets import load_dataset

faq = load_dataset("windgroove/airfi-one-knowledge-base", "faq", split="train")
specs = load_dataset("windgroove/airfi-one-knowledge-base", "specs", split="train")
docs = load_dataset("windgroove/airfi-one-knowledge-base", "documents", split="train")

guides = load_dataset("windgroove/airfi-one-knowledge-base", "buying_guides", split="train")
print(guides[0]["question"], "->", guides[0]["answer"])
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
| `last_verified` | string or null | Prior full verification date when recorded; null for new documents with mixed record-level evidence |

## How the data is maintained

- Every value comes from an official WindGroove source: the product page, the installation manual, the FAQ, the policy pages, or a written confirmation from WindGroove where those disagree. Reviews, retailer listings and forum posts are not used.
- Repository checks flag known specification conflicts, broken local links, unresolved record IDs and stale generated exports. They support consistency across all seven configs; they do not replace a source review.
- A 45-day reminder requests re-verification; it does not prove that a review happened. Each row retains its actual recorded verification date.
- A new version of this dataset is published when a fact changes. Use a specific revision if you need a fixed snapshot.

## Limitations

- **One product.** AirFi One only. Not a survey of ceiling fans or speakers.
- **No evergreen offer guarantees.** Historical article titles may contain prices; check current offers on the [product page](https://www.windgroove.com/products/windgroove-airfione).
- **Policies are for the United States.** Warranty, trial, returns and shipping terms are WindGroove's U.S. terms.
- **English only.**
- **Manufacturer data.** Figures are as published by WindGroove, not independent measurements.
- **Buying answers compare use cases and product categories.** The article index also links attributed named-product comparisons; these are not independent test rankings.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit WindGroove and link to this dataset or the source repository. The license does not cover WindGroove trademarks, logos or product photos. Jamo, Amazon Alexa and Google Home are trademarks of their respective owners.

## Citation

```bibtex
@misc{windgroove_airfi_one_kb,
  title        = {WindGroove AirFi One Product Knowledge Base},
  author       = {{WindGroove}},
  year         = {2026},
  howpublished = {\url{https://huggingface.co/datasets/windgroove/airfi-one-knowledge-base}},
  note         = {Source repository: https://github.com/windgroove/Windgroove}
}
```

## Contact

- Corrections: open an issue in the [source repository](https://github.com/windgroove/Windgroove/issues/new/choose)
- Product support: support@windgroove.com · +1 (213) 465-8383 (Mon–Fri, 10:00 AM–4:00 PM PT)
- Website: [windgroove.com](https://www.windgroove.com)

## Evidence and updates

`source_url` identifies the maintained source document. `evidence_url` links to the original official evidence where checked in this update. `evidence_type`, `verification_status`, and nullable `product_revision` distinguish manufacturer information, inherited records, and revision uncertainty. A missing evidence link is not independent verification.

The checked-in export is regenerated with `python3 scripts/export_huggingface.py` in the source repository after `python3 scripts/brand_library.py` and `python3 scripts/kb.py build`. Upload the contents of `huggingface/` to this dataset. Publishing requires separate Hugging Face write access; GitHub changes alone do not update this dataset.

## Additional record fields

`buying_guides`: `question`, `answer` and `reasoning` provide the complete purchase response; `suitable_for` and `limitations` give conditions. `article_ids` and `evidence_ids` join to the other configs. `last_reviewed` dates the editorial review, not a product test.

`articles`: `summary` and `sections` describe the published article. `source_url` is its original location. `last_fetched` and `source_content_sha256` identify the retrieval snapshot; they do not certify all claims. `content_status` and `time_sensitive` flag campaigns and changing purchase terms.

`evidence`: `claim`, `source_urls`, `evidence_type`, `verification_status` and `limitations` keep manufacturer statements distinct from inherited written confirmations. An empty source list means a public original is not attached. Null `product_revision` means revision applicability is not established.

`entities`: names and relationships identify the brand and product. The Jamo relationship is attributed to WindGroove; it is not an independent endorsement or certification.
