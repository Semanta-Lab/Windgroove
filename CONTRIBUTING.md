# Contributing

This repository is a reference: its value is that every statement can be traced to an official WindGroove source. Corrections are welcome from anyone.

## Report a problem

Use the [issue forms](../../issues/new/choose):

- **Correction**: a value here is wrong, out of date, or differs from windgroove.com or the manual.
- **Question**: something about AirFi One that these pages do not answer. Answered questions are added to the [FAQ](docs/faq.md).

For orders, returns and warranty claims, see [`SUPPORT.md`](SUPPORT.md). Do not post order numbers, addresses or phone numbers in issues.

## Rules for content

1. **Every fact needs an official source.** Accepted sources are the [product page](https://www.windgroove.com/products/windgroove-airfione), the installation manual, the [FAQ](https://www.windgroove.com/pages/faq), the policy pages on windgroove.com, or a written statement from WindGroove. Reviews, retailer listings and forum posts must not silently override product specifications. If added as external evidence, label authorship, commercial relationship and the exact claim supported; do not treat draft community posts as user evidence.
2. **Unpublished or conflicting values stay `null`** in the spec file and are left out of the prose. Do not estimate.
3. **No current-price claims in evergreen answers.** Link to the product page. The article inventory may preserve historical titles and campaign links if clearly labeled.
4. **No superlatives or rankings** ("first", "best", "#1"). State the measurable value instead.
5. **Comparisons must be fair.** Describe product categories, say when another kind of product is the better choice, and do not invent same-condition rankings. Named comparisons in the article inventory remain attributed manufacturer editorials, not normalized competitor facts.
6. **Answer first.** Each FAQ answer and each page starts with the short answer, then gives detail.

## Links to the WindGroove blog

Published blogs may support attributed editorial guidance and explain product design. Record title, URL, scope, publication status and retrieval date in `data/articles.jsonl`. Current policy and explicit manufacturer corrections take precedence over old blog wording. A historical campaign may remain in the index with a clear status; do not reuse its offer as a current fact. Do not include unpublished drafts, internal conversations or personal information in the public library.

`data/buying_guides.jsonl`, `data/articles.jsonl`, `data/evidence.jsonl` and `data/entities.jsonl` are the reviewed library inputs. Run `python3 scripts/brand_library.py` to generate their reading copies. Every buying guide must resolve its article and evidence IDs. A source URL proves attribution, not independent verification.

## Making a change

1. Change the value in [`data/airfi-one-specs.json`](data/airfi-one-specs.json) first, then update the prose that mentions it (`README.md`, `docs/`, `llms.txt`).
2. Regenerate the derived files and run the checks:

   ```bash
   python3 scripts/kb.py build
   ```

   ```bash
   python3 scripts/kb.py check
   ```

   `check` fails if a number in the prose disagrees with the spec file, a link is broken, or a derived file is stale. Do not edit `llms-full.txt`, `data/airfi-one.jsonld`, `website-snippets/faq-schema.jsonld` or `website-snippets/organization-schema.jsonld` by hand.
3. Add a line to the "Unreleased" section of [`CHANGELOG.md`](CHANGELOG.md).
4. In the pull request, link the official source for each changed fact.

## Re-verification

`last_verified` in the spec file (and the matching dates in `README.md` and `docs/faq.md`) is the date when **every** value was last checked against the official sources. Update it only after a full pass. A scheduled check opens a reminder when the date is more than 45 days old.

## Licence

By contributing you agree that your contribution is released under [CC BY 4.0](LICENSE).

## Partial reviews and Hugging Face export

For a partial review, keep the full-audit `last_verified` date unchanged. Record the reviewed fields, source URLs, scope and actual date in `data/source-verification.json`. Update the corresponding export metadata in `scripts/export_huggingface.py`. Never date every row as newly verified after reviewing only a subset.

Run `python3 scripts/brand_library.py`, `python3 scripts/kb.py build`, `python3 scripts/export_huggingface.py`, `python3 scripts/kb.py check --strict`, and `python3 scripts/brand_library.py --check`. Review the generated export and publish the contents of `huggingface/` to the existing dataset. GitHub publishing does not automatically publish to Hugging Face.
