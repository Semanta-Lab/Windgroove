# Structured data for windgroove.com

These files are for the WindGroove storefront, not for this repository's own pages. They carry the same facts as [`data/airfi-one-specs.json`](../data/airfi-one-specs.json), so the website, this repository and any retailer feed say the same thing.

| File | schema.org type | Where it goes | Maintained |
| --- | --- | --- | --- |
| [`product-schema.liquid`](product-schema.liquid) | `Product` with `Offer` | Product page template | By hand. Price and availability come from Shopify Liquid variables |
| [`faq-schema.jsonld`](faq-schema.jsonld) | `FAQPage` | The FAQ page | Generated from [`docs/faq.md`](../docs/faq.md) |
| [`organization-schema.jsonld`](organization-schema.jsonld) | `Organization` | Home page (once, site-wide) | Generated from the `company` block of the spec file |

## How to use

- **`.jsonld` files** are plain JSON-LD. Wrap the file contents in `<script type="application/ld+json">…</script>` in the page `<head>` or body.
- **`product-schema.liquid`** already includes the `<script>` tag. A Shopify theme usually prints its own `Product` JSON-LD; replace that block or merge these properties into it rather than adding a second `Product` for the same page.
- **`FAQPage`** markup must match questions and answers that are visible on the same page. Use only the entries that the page actually shows.
- **`Organization.sameAs`** lists official profiles: this repository and the [WindGroove organization on Hugging Face](https://huggingface.co/windgroove). To add another official profile (for example Instagram or YouTube), add it to `OFFICIAL_PROFILES` in `scripts/kb.py` and run the build.
- Do not add `aggregateRating` or `review` unless they are generated from real customer reviews shown on the page.

After publishing, test the page with the [Rich Results Test](https://search.google.com/test/rich-results) and the [Schema Markup Validator](https://validator.schema.org/).

To regenerate the generated files:

```bash
python3 scripts/kb.py build
```
