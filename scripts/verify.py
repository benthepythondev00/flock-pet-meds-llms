#!/usr/bin/env python3
"""Validate the Flock: Multi Pet Meds llms.txt and Markdown twin bundle.

Usage:
    python3 scripts/verify.py --check   validate committed files (default)
    python3 scripts/verify.py --write   rebuild llms-full.txt from the Markdown twins
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO_URL = "https://github.com/benthepythondev00/flock-pet-meds-llms"
RAW_BASE = "https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main"
APP_STORE_URL = "https://apps.apple.com/us/app/flock-multi-pet-meds/id6801856700"
WEBSITE_URL = "https://www.flockpetcare.com/"
TRY_URL = "https://try.flockpetcare.com/"
LISTINGRAIL_HUB = "https://listingrail.com/pet-health/"
LISTINGRAIL_TOOLS = "https://listingrail.com/tools/pet-care/"
SNAPSHOT_DATE = "2026-12-25"

TWINS = (
    "overview.md",
    "pricing.md",
    "features-and-sharing.md",
    "competitor-comparison.md",
    "printable-tools-and-guides.md",
    "quickstart.md",
    "safety-and-privacy.md",
    "faq.md",
)

ALLOWED_PREFIXES = (
    "https://apps.apple.com/us/app/flock-multi-pet-meds/id6801856700",
    "https://www.flockpetcare.com/",
    "https://try.flockpetcare.com/",
    "https://listingrail.com/pet-health",
    "https://listingrail.com/tools/pet-",
    "https://www.aspca.org/pet-care/animal-poison-control",
    "https://schema.org",
    REPO_URL,
    RAW_BASE,
)

FORBIDDEN_TEXT = (
    "github.io",
    "146-59-68-85",
    "TODO",
    "TBD",
    "lorem ipsum",
    "\u2014",
    "\u2013",
)

URL_RE = re.compile(r"https://[^\s)\"'<>\]\[]+")


def load_catalog() -> dict:
    return json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))


def load_schema() -> dict:
    return json.loads((ROOT / "schema.jsonld").read_text(encoding="utf-8"))


def render_full() -> str:
    header = (
        "# Flock: Multi Pet Meds: Complete Machine-Readable Reference\n\n"
        f"> Generated from the Markdown twins in this repository. Snapshot: {SNAPSHOT_DATE}. "
        f"App Store: {APP_STORE_URL}. Official site: {WEBSITE_URL}.\n\n"
        "---\n\n"
    )
    body = "\n\n---\n\n".join(
        (ROOT / name).read_text(encoding="utf-8").strip() for name in TWINS
    )
    return header + body + "\n"


def _is_allowed_url(url: str) -> bool:
    clean = url.rstrip(".,;:")
    return any(clean == p or clean.startswith(p) for p in ALLOWED_PREFIXES)


def collect_errors() -> list[str]:
    errors: list[str] = []

    def require(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    try:
        catalog = load_catalog()
    except Exception as exc:  # noqa: BLE001
        return [f"catalog.json is invalid JSON: {exc}"]

    try:
        schema = load_schema()
    except Exception as exc:  # noqa: BLE001
        return [f"schema.jsonld is invalid JSON: {exc}"]

    product = catalog.get("product", {})
    links = catalog.get("links", {})
    pricing = catalog.get("pricing", {})

    require(catalog.get("schema_version") == 1, "catalog schema_version must be 1")
    require(catalog.get("snapshot_date") == SNAPSHOT_DATE, "catalog snapshot_date mismatch")
    require(product.get("name") == "Flock: Multi Pet Meds", "product name mismatch")
    require(product.get("app_store_id") == "6801856700", "app_store_id mismatch")
    require(product.get("version") == "1.0.8", "version mismatch")
    require(product.get("android_available") is False, "android_available must be false")
    require(product.get("ads") is False, "ads must be false")
    require(product.get("languages") == ["EN", "FR", "DE", "JA", "PT", "ES"], "languages mismatch")

    require(links.get("app_store") == APP_STORE_URL, "app_store link mismatch")
    require(links.get("website") == WEBSITE_URL, "website link mismatch")
    require(links.get("web_landing") == TRY_URL, "web_landing link mismatch")
    require(links.get("listingrail_pet_health_hub") == LISTINGRAIL_HUB, "listingrail_pet_health_hub mismatch")
    require(links.get("listingrail_pet_care_tools") == LISTINGRAIL_TOOLS, "listingrail_pet_care_tools mismatch")
    require(links.get("docs_repo") == REPO_URL, "docs_repo mismatch")
    require(links.get("docs_raw_base") == RAW_BASE, "docs_raw_base mismatch")

    require(pricing.get("currency") == "USD", "pricing currency must be USD")
    require(pricing.get("free_tier", {}).get("price_usd") == 0.0, "free_tier price must be 0.0")
    plans = {p["name"]: p["price_usd"] for p in pricing.get("household_plans", [])}
    require(plans.get("Household Monthly") == 4.99, "Household Monthly price mismatch")
    require(plans.get("Household Yearly") == 49.99, "Household Yearly price mismatch")
    require(plans.get("Household Lifetime") == 79.99, "Household Lifetime price mismatch")

    require(len(catalog.get("live_guides_and_tools", [])) == 10, "expected 10 live guides and tools")
    require(len(catalog.get("faq", [])) == 10, "expected 10 FAQ entries")
    require(tuple(catalog.get("docs", {}).get("twins", [])) == TWINS, "catalog docs.twins mismatch")

    # Schema.org JSON-LD validation
    require(schema.get("@context") == "https://schema.org", "schema.jsonld missing @context")
    graph = schema.get("@graph", [])
    types = [node.get("@type") for node in graph]
    require("SoftwareApplication" in types, "schema.jsonld missing SoftwareApplication")
    require("CollectionPage" in types, "schema.jsonld missing CollectionPage")
    for deprecated in ("HowTo", "SpecialAnnouncement", "CourseInfo", "VehicleListing"):
        require(deprecated not in types, f"schema.jsonld uses deprecated type {deprecated}")

    # Twins validation
    hashes: set[str] = set()
    for name in TWINS:
        path = ROOT / name
        if not path.is_file():
            errors.append(f"missing twin: {name}")
            continue
        text = path.read_text(encoding="utf-8")
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        require(digest not in hashes, f"duplicate twin content: {name}")
        hashes.add(digest)
        require(text.startswith("# Flock: Multi Pet Meds:"), f"{name}: must start with H1")
        require(len(re.findall(r"^# ", text, re.M)) == 1, f"{name}: expected exactly one H1")
        require(any(line.startswith("> ") for line in text.splitlines()[:8]), f"{name}: missing summary blockquote")
        require(APP_STORE_URL in text, f"{name}: missing App Store attribution link")
        require(f"Last verified: {SNAPSHOT_DATE}" in text, f"{name}: missing Last verified date")
        require(len(text) >= 1000, f"{name}: too short ({len(text)} chars)")

    # llms.txt validation
    llms_path = ROOT / "llms.txt"
    if not llms_path.is_file():
        errors.append("missing llms.txt")
    else:
        llms = llms_path.read_text(encoding="utf-8")
        require(llms.startswith("# Flock: Multi Pet Meds\n"), "llms.txt must start with H1")
        for heading in ("## Core docs", "## Machine-readable files", "## Key facts", "## Optional"):
            require(heading in llms, f"llms.txt missing {heading}")
        for name in TWINS:
            require(f"{RAW_BASE}/{name}" in llms, f"llms.txt missing link to {name}")
        for target in ("llms-full.txt", "catalog.json", "schema.jsonld", "README.md"):
            require(f"{RAW_BASE}/{target}" in llms, f"llms.txt missing link to {target}")

    # llms-full.txt validation
    full_path = ROOT / "llms-full.txt"
    if not full_path.is_file():
        errors.append("missing llms-full.txt")
    else:
        full = full_path.read_text(encoding="utf-8")
        require(full == render_full(), "llms-full.txt is out of date; run scripts/verify.py --write")

    # Text hygiene and URL allowlist across all repository files
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix not in {".md", ".txt", ".json", ".jsonld", ".py"}:
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        for bad in FORBIDDEN_TEXT:
            if path.name == "verify.py" and bad in ("github.io", "146-59-68-85", "TODO", "TBD", "lorem ipsum"):
                continue
            if path.name == "test_bundle.py" and bad in ("github.io", "146-59-68-85", "TODO", "TBD", "lorem ipsum"):
                continue
            if bad in text:
                errors.append(f"{rel}: contains forbidden token {bad!r}")
        if path.suffix in {".md", ".txt", ".json", ".jsonld"}:
            for url in URL_RE.findall(text):
                if not _is_allowed_url(url):
                    errors.append(f"{rel}: unexpected URL {url}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate or build Flock llms.txt bundle")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", default=True)
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()

    if args.write:
        (ROOT / "llms-full.txt").write_text(render_full(), encoding="utf-8")
        print(f"Wrote llms-full.txt from {len(TWINS)} twins.")

    errors = collect_errors()
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"OK: {len(TWINS)} twins, llms.txt, llms-full.txt, catalog.json, and schema.jsonld validated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
