#!/usr/bin/env python3
"""Build and check the AirFi One knowledge base.

    python3 scripts/kb.py build                    regenerate the derived files
    python3 scripts/kb.py check                    validate data, links, facts and derived files
    python3 scripts/kb.py check --max-age-days 45  also fail if last_verified is older than that

Sources of truth (edit these):
    data/airfi-one-specs.json    every number and policy term
    README.md, docs/*.md         prose
    llms.txt                     summary for AI assistants

Derived files (never edit by hand, run `build`):
    llms-full.txt, data/airfi-one.jsonld,
    website-snippets/faq-schema.jsonld, website-snippets/organization-schema.jsonld

Standard library only. If the `jsonschema` package is installed, the spec file is
also validated against data/airfi-one-specs.schema.json (CI installs it).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The one place the repository address lives for generated files. After a transfer
# or rename, change it here, run `build`, and fix what `check` reports.
REPO_SLUG = "windgroove/Windgroove"
DEFAULT_BRANCH = "main"
REPO_URL = f"https://github.com/{REPO_SLUG}"
BLOB_URL = f"{REPO_URL}/blob/{DEFAULT_BRANCH}"
RAW_URL = f"https://raw.githubusercontent.com/{REPO_SLUG}/{DEFAULT_BRANCH}"

# Official WindGroove profiles listed in Organization.sameAs. Add only accounts WindGroove controls.
OFFICIAL_PROFILES = [
    "https://huggingface.co/windgroove",
]

SPECS = ROOT / "data" / "airfi-one-specs.json"
SCHEMA = ROOT / "data" / "airfi-one-specs.schema.json"
FAQ = ROOT / "docs" / "faq.md"

# Order of the documents in llms-full.txt.
FULL_TEXT_DOCS = [
    "docs/room-sizing.md",
    "docs/use-cases.md",
    "docs/installation-checklist.md",
    "docs/smart-home-setup.md",
    "docs/faq.md",
    "docs/troubleshooting.md",
    "docs/comparison.md",
    "docs/press-kit.md",
    "docs/brand-identity.md",
    "docs/buying-guides.md",
    "docs/article-library.md",
    "docs/evidence-register.md",
]
# README sections that the docs above cover in full, so llms-full.txt skips them.
README_SKIP = {"Contents", "FAQ", "Troubleshooting", "Machine-readable data", "Reuse, corrections and citation"}

LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)\)")


def read(path: Path | str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def load_specs() -> dict:
    return json.loads(read(SPECS))


def dump(obj: dict) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


# --------------------------------------------------------------------------- build


def absolutize(text: str, base_dir: str) -> str:
    """Turn relative Markdown links into links to this repository on GitHub."""

    def repl(m: re.Match) -> str:
        label, target = m.group(1), m.group(2)
        if re.match(r"[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
            return m.group(0)
        resolved = (ROOT / base_dir / target.split("#")[0]).resolve()
        try:
            rel = resolved.relative_to(ROOT).as_posix()
        except ValueError:  # e.g. ../../issues, which GitHub resolves to the repo's issues tab
            return f"[{label}]({REPO_URL}/{target.lstrip('./')})"
        anchor = "#" + target.split("#", 1)[1] if "#" in target else ""
        return f"[{label}]({BLOB_URL}/{rel}{anchor})"

    return LINK.sub(repl, text)


def split_sections(markdown: str) -> list[tuple[str, str]]:
    """Split on H1/H2 headings outside code fences -> [(heading text, block)]."""
    sections: list[tuple[str, list[str]]] = [("", [])]
    fenced = False
    for line in markdown.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        if not fenced and re.match(r"#{1,2} ", line):
            sections.append((line.lstrip("#").strip(), []))
        sections[-1][1].append(line)
    return [(title, "\n".join(lines)) for title, lines in sections]


def strip_rules(block: str) -> str:
    lines = [ln for ln in block.splitlines() if ln.strip() != "---"]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def build_llms_full(specs: dict) -> str:
    summary = next(ln for ln in read("llms.txt").splitlines() if ln.startswith("> "))
    out = [
        "# WindGroove AirFi One: full product reference",
        "",
        summary,
        "",
        f"Generated from {REPO_URL} (do not edit by hand). Inherited full specification audit: {specs['last_verified']}. "
        "Buying guidance and article inventory reviewed 2026-12-04; record-level evidence describes verification scope. "
        "Historical article titles may mention prices or campaigns; they are not current offers. "
        f"Current purchase terms: {specs['sources']['product_page']}.",
    ]
    intro_done = False
    for title, block in split_sections(read("README.md")):
        if title in README_SKIP:
            continue
        if title and not intro_done:  # intro: keep the definition paragraphs, drop the H1 and the status note
            block = "\n".join(ln for ln in block.splitlines() if not ln.startswith(("# ", "> ")))
            intro_done = True
        block = strip_rules(absolutize(block, "."))
        if block:
            out += ["", block]
    for doc in FULL_TEXT_DOCS:
        out += ["", "---", "", strip_rules(absolutize(read(doc), str(Path(doc).parent)))]
    out += ["", "---", "", "# Specifications (JSON)", "", "```json", read(SPECS).strip(), "```", ""]
    return "\n".join(out)


def prop(name: str, value, unit_code: str | None = None) -> dict:
    p = {"@type": "PropertyValue", "name": name, "value": value}
    if unit_code:
        p["unitCode"] = unit_code
    return p


def build_product_jsonld(specs: dict) -> str:
    fan, audio, light, ctl = specs["fan"], specs["audio"], specs["lighting"], specs["control"]
    woofer = next(d for d in audio["drivers"] if d["role"] == "woofer")
    fr = audio["frequency_response"]
    props = [
        prop("Blade span", fan["diameter_in"], "INH"),
        prop("Height", fan["height_mm"], "MMT"),
        prop("Mounting", fan["mounting"]),
        prop("Blades", fan["blades"]),
        prop("Motor type", fan["motor"]["type"]),
        prop("Motor power", fan["motor"]["power_w"], "WTT"),
        prop("Fan speeds", fan["speeds"]),
        prop("Reversible", fan["motor"]["reversible"]),
        prop("Maximum airflow (CFM)", fan["airflow_cfm_max"]),
        prop("Maximum operating noise (below)", fan["noise_db_max"], "2N"),
        prop("Rated input", fan["rated_input"]),
        prop("Location rating", fan["location"]),
        prop("Speaker output (RMS)", audio["total_output_w_rms"], "WTT"),
        prop("Woofer size", woofer["size_in"], "INH"),
        prop("Frequency response", f"{fr['low_hz']} Hz – {fr['high_hz'] // 1000} kHz ({fr['tolerance_db']} dB, {fr['condition']})"),
        prop("Music source", ", ".join(audio["music_source"])),
        prop("Wi-Fi music streaming", audio["wifi_streaming"]),
        prop("Main light output with shade fitted", light["main"]["lumens_with_shade"], "LUM"),
        prop("Main light output, bare LED", light["main"]["lumens_bare"], "LUM"),
        prop("Main light power", light["main"]["power_w"], "WTT"),
        prop("Colour rendering index (CRI)", light["main"]["cri"]),
        prop("Colour temperatures (K)", ", ".join(str(k) for k in light["main"]["cct_k"])),
        prop("Dimming range (%)", "–".join(str(v) for v in light["main"]["dimming_percent"])),
        prop("Ambient light", f"{light['ambient']['led_count']} {light['ambient']['type']} LEDs, {light['ambient']['preset_modes']} preset modes"),
        prop("Voice assistants", ", ".join(ctl["voice"])),
        prop("Wi-Fi bands (GHz)", ", ".join(str(b) for b in ctl["wifi"]["bands_ghz"])),
        prop("Warranty", f"{specs['warranty']['years']}-year {specs['warranty']['type']}"),
    ]
    doc = {
        "@context": "https://schema.org",
        "@type": "Product",
        "@id": specs["sources"]["product_page"] + "#product",
        "name": f"{specs['brand']} {specs['product']}",
        "description": specs["description"],
        "url": specs["sources"]["product_page"],
        "category": "Ceiling Fans",
        "brand": {"@type": "Brand", "name": specs["brand"]},
        "manufacturer": {"@type": "Organization", "name": specs["company"]["name"], "url": specs["company"]["website"]},
        "model": specs["model"],
        "mpn": specs["model"],
        "sku": specs["model"],
        "weight": {"@type": "QuantitativeValue", "value": fan["weight_kg"], "unitCode": "KGM"},
        "additionalProperty": [p for p in props if p["value"] is not None],
        "subjectOf": {"@type": "Dataset", "name": "AirFi One specifications", "url": f"{RAW_URL}/data/airfi-one-specs.json",
                      "dateModified": specs["last_verified"], "license": "https://creativecommons.org/licenses/by/4.0/"},
    }
    return dump(doc)


def build_org_jsonld(specs: dict) -> str:
    co = specs["company"]
    doc = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": co["website"] + "/#organization",
        "name": co["name"],
        "url": co["website"],
        "email": co["email"],
        "telephone": co["phone"],
        "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": co["email"],
                         "telephone": co["phone"], "areaServed": "US", "availableLanguage": "en"},
        "sameAs": [REPO_URL, *OFFICIAL_PROFILES],
    }
    m = re.fullmatch(r"(.+), (.+), ([A-Z]{2}) (\d{5})", co.get("showroom", ""))
    if m:
        doc["address"] = {"@type": "PostalAddress", "streetAddress": m.group(1), "addressLocality": m.group(2),
                          "addressRegion": m.group(3), "postalCode": m.group(4), "addressCountry": "US"}
    return dump(doc)


def faq_pairs() -> list[tuple[str, str]]:
    pairs, question, answer = [], None, []
    for line in read(FAQ).splitlines() + ["## end"]:
        if line.startswith("#") or line.strip() == "---":
            if question and answer:
                pairs.append((question, " ".join(answer)))
            question, answer = (line[4:].strip(), []) if line.startswith("### ") else (None, [])
        elif question and line.strip():
            answer.append(line.strip())
    return pairs


def build_faq_jsonld(_specs: dict) -> str:
    def html(text: str) -> str:
        text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        text = LINK.sub(lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', absolutize(text, "docs"))
        return re.sub(r"\*\*(.+?)\*\*", r"\1", text).replace("`", "")

    doc = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html(a)}}
            for q, a in faq_pairs()
        ],
    }
    return dump(doc)


GENERATED = {
    "llms-full.txt": build_llms_full,
    "data/airfi-one.jsonld": build_product_jsonld,
    "website-snippets/faq-schema.jsonld": build_faq_jsonld,
    "website-snippets/organization-schema.jsonld": build_org_jsonld,
}


def cmd_build(_args) -> int:
    specs = load_specs()
    for rel, builder in GENERATED.items():
        (ROOT / rel).write_text(builder(specs), encoding="utf-8")
        print(f"wrote {rel}")
    return 0


# --------------------------------------------------------------------------- check


def repo_files(*suffixes: str) -> list[Path]:
    return sorted(
        p for p in ROOT.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(ROOT).parts and p.suffix in suffixes
    )


def content_files() -> list[Path]:
    """Files that state product facts."""
    skip = {"CHANGELOG.md", "CONTRIBUTING.md", "LICENSE"}  # history, the rules themselves, legal text
    files = repo_files(".md", ".txt", ".liquid", ".jsonld")
    return [p for p in files if p.name not in skip and ".github" not in p.relative_to(ROOT).parts]


def slugify(heading: str) -> str:
    text = LINK.sub(r"\1", heading).replace("`", "").replace("*", "").strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def anchors(path: Path) -> set[str]:
    out, fenced = set(), False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("#"):
            out.add(slugify(line.lstrip("#")))
    return out


def check_json(errors: list[str]) -> None:
    for p in repo_files(".json", ".jsonld"):
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except ValueError as e:
            errors.append(f"{p.relative_to(ROOT)}: not valid JSON ({e})")


def check_schema(errors: list[str], strict: bool) -> None:
    try:
        import jsonschema
    except ImportError:
        msg = "jsonschema is not installed, so the spec file was not validated against its schema"
        errors.append(msg) if strict else print(f"note: {msg}")
        return
    validator = jsonschema.Draft202012Validator(json.loads(read(SCHEMA)), format_checker=jsonschema.FormatChecker())
    for err in sorted(validator.iter_errors(load_specs()), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(x) for x in err.absolute_path) or "(root)"
        errors.append(f"data/airfi-one-specs.json: {where}: {err.message}")


def check_yaml(errors: list[str]) -> None:
    try:
        import yaml
    except ImportError:
        return
    for p in repo_files(".yml", ".yaml", ".cff"):
        try:
            yaml.safe_load(p.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            errors.append(f"{p.relative_to(ROOT)}: not valid YAML ({str(e).splitlines()[0]})")


def check_links(errors: list[str]) -> None:
    own = re.compile(rf"(?:{re.escape(REPO_URL)}/(?:blob|tree)|https://raw\.githubusercontent\.com/{re.escape(REPO_SLUG)})/{DEFAULT_BRANCH}/([^)#\s]+)")
    for p in repo_files(".md", ".txt", ".cff", ".yml"):
        rel = p.relative_to(ROOT)
        text = p.read_text(encoding="utf-8")
        for target in own.findall(text):
            if not (ROOT / target).exists():
                errors.append(f"{rel}: links to {target} in this repository, which does not exist")
        if p.suffix != ".md":
            continue
        for _label, target in LINK.findall(text):
            if re.match(r"[a-z][a-z0-9+.-]*:", target):
                continue
            path_part, _, anchor = target.partition("#")
            dest = (p.parent / path_part).resolve() if path_part else p
            if ROOT not in dest.parents and dest != ROOT:
                continue  # ../../issues and similar resolve on github.com, not on disk
            if not dest.exists():
                errors.append(f"{rel}: broken link to {target}")
            elif anchor and dest.suffix == ".md" and anchor not in anchors(dest):
                errors.append(f"{rel}: no heading for #{anchor} in {dest.relative_to(ROOT)}")


def number(text: str) -> float:
    return float(text.replace(",", ""))


def fact_rules(specs: dict) -> list[tuple[str, str, set]]:
    """(what, regex with one capture group, the only values the spec file allows)."""
    fan, audio, main = specs["fan"], specs["audio"], specs["lighting"]["main"]
    driver_watts = {d.get("power_w_rms", d.get("power_w_rms_each")) for d in audio["drivers"]}
    return [
        ("airflow in CFM", r"(\d[\d,]*)\s*CFM", {fan["airflow_cfm_max"]}),
        ("fan noise in dB", r"(?<![\d−-])(\d+)\s*dB\b", {fan["noise_db_max"]}),
        ("speaker power in W RMS", r"(\d+)\s*W RMS", {audio["total_output_w_rms"]} | driver_watts),
        ("light output in lumens", r"(\d[\d,]*)[\s-]*(?:lm\b|lumens?\b)", {main["lumens_bare"], main["lumens_with_shade"]}),
        ("CRI", r"CRI\s*(\d+)", {main["cri"]}),
        ("colour temperature in K", r"\b(\d{4})\s?K\b", set(main["cct_k"])),
        ("weight in kg", r"([\d.]+)\s*kg\b", {fan["weight_kg"]}),
        ("weight in lb", r"([\d.]+)\s*lb\b", {fan["weight_lb"]}),
        ("dimension in mm", r"(\d[\d,]*)\s*mm\b", {fan["diameter_mm"], fan["height_mm"]}),
        ("number of fan speeds", r"(\d+)\s+(?:reversible\s+)?(?:fan\s+)?speeds\b", {fan["speeds"]}),
        ("warranty length in years", r"(\d+)-year", {specs["warranty"]["years"]}),
        ("trial length in days", r"(\d+)-day (?:in-home )?trial", {specs["trial"]["days"]}),
        ("return window in calendar days", r"(\d+)\s+calendar days",
         {specs["trial"]["days"], specs["returns"]["standard_days_after_delivery"]}),
    ]


def subsidy_amount_ok(prose: str, start: int, specs: dict) -> bool:
    """The one dollar figure allowed in answer prose: the installation subsidy from the refund
    policy, on a line that says 'subsidy'. It is a policy term, not a price."""
    amount = specs["installation_subsidy"]["amount_usd"]
    m = re.match(r"\s?(\d[\d,]*)", prose[start - 1:])
    return (amount is not None and m is not None and "subsid" in prose.lower()
            and number(m.group(1)) == float(amount))


def check_facts(errors: list[str]) -> None:
    specs = load_specs()
    company = specs["company"]
    phone_digits = re.sub(r"\D", "", company["phone"])
    banned = [
        (r"world['’]s first|best[- ]in[- ]class|revolutionary|game[- ]chang|unmatched|#1\b",
         "marketing superlative; this repository states verifiable facts only"),
        (r"\$\s?\d", "price; prices change, link to the product page instead"),
        (r"WINDGROOVE_ORG|\bTODO\b|\bTBD\b|lorem ipsum", "placeholder text"),
        (r"as (?:low|quiet|quietly) as \d+\s*dB", "noise is stated as 'below 45 dB' (WindGroove confirmation, 2026-12-04)"),
    ]
    if 5 in specs["control"]["wifi"]["bands_ghz"]:
        banned.append((r"2\.4\s?GHz (?:Wi-Fi )?only|5\s?GHz (?:networks? (?:are|is) |is )?not supported|cannot join a 5\s?GHz", "Wi-Fi wording conflicts with the current dual-band specification"))
    main = specs["lighting"]["main"]
    light_conditions = {float(main["lumens_bare"]): "bare", float(main["lumens_with_shade"]): "shade"}
    historical_titles = {"## " + r["title"] for r in (json.loads(line) for line in read("data/articles.jsonl").splitlines()) if r["time_sensitive"]}
    for p in content_files():
        rel = p.relative_to(ROOT)
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            where = f"{rel}:{n}"
            prose = re.sub(r"https?://\S+", "", line)  # URL slugs are not claims
            for what, pattern, allowed in fact_rules(specs):
                for found in re.findall(pattern, prose, flags=re.I):
                    if number(found) not in {float(a) for a in allowed}:
                        ok = ", ".join(str(a) for a in sorted(allowed))
                        errors.append(f"{where}: {what} is {found} here but {ok} in the spec file")
            for found in re.findall(r"(\d[\d,]*)[\s-]*(?:lm\b|lumens?\b)", prose, flags=re.I):
                word = light_conditions.get(number(found))
                if word and word not in prose.lower():
                    errors.append(f"{where}: {found} lm needs its condition on the same line ('{word}'): "
                                  f"{main['lumens_with_shade']} lm with the shade fitted, {main['lumens_bare']} lm bare LED")
            for model in re.findall(r"\bWG-[A-Z0-9]+-\d+\b", prose):
                if model != specs["model"]:
                    errors.append(f"{where}: model {model} is not {specs['model']}")
            for email in re.findall(r"[\w.+-]+@windgroove\.com", prose):
                if email != company["email"]:
                    errors.append(f"{where}: {email} is not the support address {company['email']}")
            for phone in re.findall(r"\+1[\s-]*\(?\d{3}\)?[\s-]*\d{3}-\d{4}", prose):
                if re.sub(r"\D", "", phone) != phone_digits:
                    errors.append(f"{where}: phone {phone} is not {company['phone']}")
            for date in re.findall(r"last verified:?\*{0,2}\s*(\d{4}-\d{2}-\d{2})", prose, flags=re.I):
                if date != specs["last_verified"]:
                    errors.append(f"{where}: says last verified {date}; the spec file says {specs['last_verified']}")
            for pattern, why in banned:
                # Preserve exact indexed source titles; never exempt prices in answer prose.
                if why.startswith("price;") and line.strip() in historical_titles:
                    continue
                for m in re.finditer(pattern, prose, flags=re.I):
                    if why.startswith("price;") and subsidy_amount_ok(prose, m.end(), specs):
                        continue
                    errors.append(f"{where}: '{m.group(0)}': {why}")
                    break


def check_release(errors: list[str]) -> None:
    released = re.search(r"^## v(\d+\.\d+\.\d+)", read("CHANGELOG.md"), flags=re.M)
    cited = re.search(r"^version:\s*\"?(\d+\.\d+\.\d+)", read("CITATION.cff"), flags=re.M)
    if released and cited and released.group(1) != cited.group(1):
        errors.append(f"CITATION.cff: version {cited.group(1)} but the latest release in CHANGELOG.md is {released.group(1)}")


def check_generated(errors: list[str]) -> None:
    specs = load_specs()
    for rel, builder in GENERATED.items():
        path = ROOT / rel
        if not path.exists() or path.read_text(encoding="utf-8") != builder(specs):
            errors.append(f"{rel}: out of date; run `python3 scripts/kb.py build` and commit the result")


def check_age(errors: list[str], max_days: int) -> None:
    verified = dt.date.fromisoformat(load_specs()["last_verified"])
    age = (dt.date.today() - verified).days
    if age > max_days:
        errors.append(f"facts were last verified {age} days ago ({verified}); the limit is {max_days}. "
                      "Re-check every value against the official sources, then update last_verified")


def cmd_check(args) -> int:
    errors: list[str] = []
    check_json(errors)
    if errors:  # everything below needs parseable JSON
        return report(errors)
    check_schema(errors, args.strict)
    if errors:  # the fact checks rely on the types the schema guarantees
        return report(errors)
    check_yaml(errors)
    check_links(errors)
    check_facts(errors)
    check_release(errors)
    check_generated(errors)
    if args.max_age_days is not None:
        check_age(errors, args.max_age_days)
    return report(errors)


def report(errors: list[str]) -> int:
    if not errors:
        print("ok: data, links, facts and derived files are consistent")
        return 0
    for e in errors:
        print(f"error: {e}")
    print(f"\n{len(errors)} problem(s)")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="regenerate the derived files").set_defaults(func=cmd_build)
    check = sub.add_parser("check", help="validate the repository")
    check.add_argument("--strict", action="store_true", help="fail if jsonschema is not installed")
    check.add_argument("--max-age-days", type=int, help="fail if last_verified is older than this many days")
    check.set_defaults(func=cmd_check)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
