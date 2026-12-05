# Changelog

Versions are tagged when product facts change. Each release attaches `data/airfi-one-specs.json` and `llms-full.txt`.

## Unreleased
- Added `docs/use-cases.md`: AirFi One in a gaming room, living room and bedroom, with what to keep separately (a wired headset for competitive play, a soundbar for TV dialogue)
- Installation subsidy is now $100 per eligible unit with about 2 business days processing, as stated in the refund policy; promotional extra credits are not included (schema 2.2)
- FAQ: added refund timing (about 3–5 business days after approval), the 5-business-day window to report shipping damage, and two privacy questions answered from WindGroove's privacy policy (data is not sold; how to request access or deletion)
- The Hugging Face dataset is `windgroove/airfi-one-specs`: specifications and the product FAQ only (sales policies, prices and long-form guides left out). It is generated from this repository and maintained outside it; the `huggingface/` export folder was removed
- 2026-12-04: Expanded both platform editions with 12 buying guides, 43 published article summaries, 15 evidence records and 3 brand/product entities. Added standalone reading copies, source-conflict labels and cross-record/export validation. Historical campaign titles are retained as references, not current offers.
- 2026-12-04: Transferred the existing repository to the independent windgroove organization and updated canonical repository, citation, schema and dataset source URLs.
- 2026-12-04: Aligned Wi-Fi with the current official FAQ (2.4 GHz and 5 GHz), superseding the earlier single-band entry below; clarified return shipping exceptions and added field-level provenance. The full-audit date remains unchanged; only rechecked records receive a new verification date.
- Added the installation subsidy (no amount; it changes with offers) and that claiming it ends return eligibility; noted that promotions can extend the trial window (schema 2.1)
- **Breaking (schema 2.0):** `fan.noise_db_min` is now `fan.noise_db_max`; `lighting.main.lumens` is split into `lumens_bare` and `lumens_with_shade`; new `confirmations` field
- Wi-Fi corrected to 2.4 GHz only, noise to "below 45 dB", and main light to 850 lm with the shade fitted (2000 lm bare LED), per WindGroove's written confirmation received 2026-12-04
- Linked three more blog guides that now agree with the spec file (remote and app guide, remote and app troubleshooting, music with the fan on)
- Checks now require a condition next to every light-output figure and reject "as low as … dB" and dual-band wording
- Listed the WindGroove organization on Hugging Face in `Organization.sameAs`
- Linked nine WindGroove blog guides that agree with the spec file, from README, room sizing, smart-home setup, comparisons and llms.txt
- Added motor power (32 W) and main light power (15 W LED) from the product page, checked 2026-12-02
- Added a JSON Schema for the spec file, a schema.org `Product` file without price (`data/airfi-one.jsonld`), `llms-full.txt`, and `FAQPage` / `Organization` snippets for windgroove.com
- Added `scripts/kb.py`: generates the derived files and checks that every number in the prose matches the spec file
- Added issue forms for corrections and unanswered questions, contributing, support and security pages, and citation metadata
- `LICENSE` now holds the full CC BY 4.0 text; the copyright and trademark notice moved to `NOTICE.md`
- `website-snippets/product-schema.jsonld` renamed to `product-schema.liquid` (it is a Shopify Liquid snippet, not plain JSON-LD); availability is now dynamic
- Replaced placeholder repository links in `llms.txt`

## v1.0.0 — 2026-12-01
- Initial release: AirFi One specifications, room sizing, installation checklist, smart-home setup, FAQ, troubleshooting, comparisons, press kit
- Filled specs from the installation manual and refund policy (model, weight, mounting, wiring, voltage, app platforms, warranty and trial terms)
- Machine-readable specs (`data/airfi-one-specs.json`) and schema.org snippet
