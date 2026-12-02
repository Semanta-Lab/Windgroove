The facts in this repository were last verified more than 45 days ago.

Check every value in `data/airfi-one-specs.json` against the official sources:

- [ ] [Product page](https://www.windgroove.com/products/windgroove-airfione): fan, speaker, light and control specifications
- [ ] [Installation manual](https://www.windgroove.com/pages/installation): model, weight, dimensions, wiring, voltage, clearances, troubleshooting
- [ ] [FAQ](https://www.windgroove.com/pages/faq): shipping, payment, trial, returns
- [ ] [Refund policy](https://www.windgroove.com/policies/refund-policy): warranty, trial and return terms
- [ ] [Contact page](https://www.windgroove.com/pages/contact): email, phone, hours, showroom
- [ ] Any `null` value in the spec file that WindGroove has since published

Then:

1. Update the spec file and the prose that mentions any changed value.
2. Set `last_verified` in the spec file and the matching dates in `README.md` and `docs/faq.md`.
3. Run `python3 scripts/kb.py build` and `python3 scripts/kb.py check`.
4. Add the changes to `CHANGELOG.md` and tag a release if any fact changed.
