# Hugging Face maintenance

The public dataset remains windgroove/airfi-one-specs, with specifications and product FAQ only. The original full-audit date is retained; dates are changed only for checked fields in data/source-verification.json.

Reviewed row templates live in data/hf-source. The exporter compares every spec value with data/airfi-one-specs.json and every included FAQ answer with docs/faq.md. A changed source requires review of the corresponding template; it cannot silently export an outdated answer. Update display values and statements together when reviewing a changed specification.

Run `python scripts/export_huggingface.py` then `python scripts/export_huggingface.py --check`. Normal GitHub validation checks the exported files. Run `python scripts/export_huggingface.py --check-remote` to compare all three deployed files at one pinned HF commit. Local success alone is not evidence of remote sync.

The manual Hugging Face synchronization workflow can check the remote or publish and then check it. Publication requires repository secret HF_TOKEN with write access to windgroove/airfi-one-specs. No credential is stored in the repository. Without that credential or browser access, the prepared exports must be uploaded by an authorized maintainer. Do not report a pending upload as completed.
