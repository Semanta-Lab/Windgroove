# Contributing

This repository is a reference: its value is that every statement can be traced to an official WindGroove source. Corrections are welcome from anyone.

## Report a problem

Use the [issue forms](../../issues/new/choose):

- **Correction**: a value here is wrong, out of date, or differs from windgroove.com or the manual.
- **Question**: something about AirFi One that these pages do not answer. Answered questions are added to the [FAQ](docs/faq.md).

For orders, returns and warranty claims, see [`SUPPORT.md`](SUPPORT.md). Do not post order numbers, addresses or phone numbers in issues.

## Rules for content

1. **Every fact needs an official source.** Accepted sources are the [product page](https://www.windgroove.com/products/windgroove-airfione), the installation manual, the [FAQ](https://www.windgroove.com/pages/faq), the policy pages on windgroove.com, or a written statement from WindGroove. Reviews, retailer listings and forum posts are not sources.
2. **Unpublished or conflicting values stay `null`** in the spec file and are left out of the prose. Do not estimate.
3. **No prices or promotions.** They change too often; link to the product page.
4. **No superlatives or rankings** ("first", "best", "#1"). State the measurable value instead.
5. **Comparisons must be fair.** Describe product categories, say when another kind of product is the better choice, and do not make claims about named competitors.
6. **Answer first.** Each FAQ answer and each page starts with the short answer, then gives detail.

## Links to the WindGroove blog

Blog posts are linked as further reading, not used as sources. Before a post is linked, check every AirFi One value in it against the spec file. Do not link a post that states a price, a value that differs from the spec file, or a policy term the policy pages do not state. If a linked post later changes and disagrees, remove the link and open a correction issue.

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

Run `python3 scripts/kb.py build`, then `python3 scripts/export_huggingface.py`, then `python3 scripts/kb.py check --strict`. Review the generated export and publish the contents of `huggingface/` to the existing dataset. GitHub publishing does not automatically publish to Hugging Face.
