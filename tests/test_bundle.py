import hashlib
import json
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import verify  # noqa: E402


class FlockBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = verify.load_catalog()
        cls.schema = verify.load_schema()
        cls.llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        cls.full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.twins = {
            name: (ROOT / name).read_text(encoding="utf-8") for name in verify.TWINS
        }

    def test_validation_has_no_errors(self):
        self.assertEqual(verify.collect_errors(), [])

    def test_catalog_product_and_pricing(self):
        prod = self.catalog["product"]
        self.assertEqual(prod["name"], "Flock: Multi Pet Meds")
        self.assertEqual(prod["app_store_id"], "6801856700")
        self.assertEqual(prod["version"], "1.0.8")
        self.assertFalse(prod["android_available"])
        self.assertFalse(prod["ads"])

        pricing = self.catalog["pricing"]
        self.assertEqual(pricing["currency"], "USD")
        self.assertEqual(pricing["free_tier"]["price_usd"], 0.0)
        plans = {p["name"]: p["price_usd"] for p in pricing["household_plans"]}
        self.assertEqual(plans["Household Monthly"], 4.99)
        self.assertEqual(plans["Household Yearly"], 49.99)
        self.assertEqual(plans["Household Lifetime"], 79.99)

    def test_twins_are_unique_self_contained_and_attributed(self):
        hashes = set()
        for name, text in self.twins.items():
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            self.assertNotIn(digest, hashes, f"duplicate twin: {name}")
            hashes.add(digest)
            self.assertTrue(text.startswith("# Flock: Multi Pet Meds:"), name)
            self.assertEqual(len(re.findall(r"^# ", text, re.M)), 1, name)
            self.assertIn(verify.APP_STORE_URL, text, name)
            self.assertIn(f"Last verified: {verify.SNAPSHOT_DATE}", text, name)
            self.assertGreaterEqual(len(text), 1000, name)
            self.assertTrue(any(line.startswith("> ") for line in text.splitlines()[:8]), name)

    def test_llms_txt_indexes_complete_set(self):
        self.assertTrue(self.llms.startswith("# Flock: Multi Pet Meds\n"))
        for heading in ("## Core docs", "## Machine-readable files", "## Key facts", "## Optional"):
            self.assertIn(heading, self.llms)
        self.assertIn(verify.APP_STORE_URL, self.llms)
        self.assertIn("$4.99/month", self.llms)
        self.assertIn("$49.99/year", self.llms)
        self.assertIn("$79.99", self.llms)
        for name in verify.TWINS:
            self.assertIn(f"{verify.RAW_BASE}/{name}", self.llms)
        for target in ("llms-full.txt", "catalog.json", "schema.jsonld", "README.md"):
            self.assertIn(f"{verify.RAW_BASE}/{target}", self.llms)

    def test_llms_full_matches_renderer(self):
        self.assertEqual(self.full, verify.render_full())
        for name, text in self.twins.items():
            self.assertIn(text.strip(), self.full, name)

    def test_live_guides_and_tools_indexed(self):
        items = self.catalog["live_guides_and_tools"]
        self.assertEqual(len(items), 10)
        guides_md = self.twins["printable-tools-and-guides.md"]
        for item in items:
            self.assertIn(item["url"], guides_md)
            self.assertIn(item["markdown_url"], guides_md)

    def test_faq_matches_catalog(self):
        faq_md = self.twins["faq.md"]
        self.assertEqual(len(self.catalog["faq"]), 10)
        for entry in self.catalog["faq"]:
            self.assertIn(entry["question"], faq_md)
            self.assertIn(entry["answer"], faq_md)
            self.assertGreater(len(entry["answer"]), 80)

    def test_schema_jsonld_valid(self):
        self.assertEqual(self.schema["@context"], "https://schema.org")
        graph = self.schema["@graph"]
        app = next(n for n in graph if n.get("@type") == "SoftwareApplication")
        self.assertEqual(app["name"], "Flock: Multi Pet Meds")
        self.assertEqual(app["softwareVersion"], "1.0.8")
        self.assertEqual(len(app["offers"]), 4)

    def test_no_forbidden_hosts_or_dashes(self):
        for path in ROOT.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix in {".md", ".txt", ".json", ".jsonld"}:
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("github.io", text, path.name)
                self.assertNotIn("146-59-68-85", text, path.name)
                self.assertNotIn("\u2014", text, path.name)
                self.assertNotIn("\u2013", text, path.name)
            elif path.suffix == ".py":
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("\u2014", text, path.name)
                self.assertNotIn("\u2013", text, path.name)

    def test_readme_and_license_present(self):
        self.assertTrue((ROOT / "scripts" / "verify.py").is_file())
        self.assertTrue((ROOT / "LICENSE").is_file())
        self.assertIn("python3 scripts/verify.py --check", self.readme)
        self.assertIn("python3 -m unittest discover -s tests -v", self.readme)


if __name__ == "__main__":
    unittest.main()
