"""Tests for the registry helper. No network: only local files and URL classification."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugins", "ba", "scripts", "ba.py")


class BaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = os.path.join(self.tmp.name, "home")
        self.work = os.path.join(self.tmp.name, "work")
        os.makedirs(self.work)
        self.doc = os.path.join(self.work, "spec.md")
        with open(self.doc, "w", encoding="utf-8") as f:
            f.write("# Spec v1\n")

    def tearDown(self):
        self.tmp.cleanup()

    def ba(self, *args, ok=True):
        env = dict(os.environ, BA_HOME=self.home, PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.work, env=env,
                           capture_output=True, text=True, encoding="utf-8")
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def js(self, *args):
        return json.loads(self.ba(*args).stdout)

    def test_detect(self):
        cases = {
            "https://github.com/acme/docs": ("github", {"repo": "acme/docs", "ref": "", "subpath": ""}),
            "https://github.com/acme/docs/tree/main/specs/api": ("github", {"ref": "main", "subpath": "specs/api"}),
            "https://github.com/acme/docs.git": ("github", {"repo": "acme/docs"}),
            "acme/docs": ("github", {"repo": "acme/docs"}),
            "https://acme.atlassian.net/wiki/spaces/PRD/pages/123456/Checkout": ("confluence", {"page_id": "123456", "space": "PRD"}),
            "https://docs.google.com/document/d/1AbC_d-9/edit": ("gdoc", {"doc_id": "1AbC_d-9", "doc_kind": "document"}),
            "https://docs.google.com/spreadsheets/d/xyz/edit#gid=0": ("gdoc", {"doc_kind": "spreadsheets"}),
            "https://claude.ai/public/artifacts/abc-123": ("artifact", {}),
            "https://example.com/handbook.md": ("url", {}),
            "notion page about pricing": ("other", {}),
        }
        for loc, (typ, extra) in cases.items():
            got = self.js("detect", loc)
            self.assertEqual(got["type"], typ, loc)
            for k, v in extra.items():
                self.assertEqual(got.get(k), v, f"{loc}: {k}")

    def test_detect_local(self):
        self.assertEqual(self.js("detect", self.doc)["type"], "file")
        self.assertEqual(self.js("detect", self.work)["type"], "folder")

    def test_file_lifecycle(self):
        added = self.js("add", self.doc, "--title", "Pricing spec", "--purpose", "pricing rules")
        src = added["added"]
        self.assertEqual(src["id"], "pricing-spec")
        self.assertTrue(src["fingerprint"].startswith("sha256:"))
        self.assertTrue(os.path.isfile(os.path.join(self.home, "INDEX.md")))

        dup = self.ba("add", self.doc, ok=False)
        self.assertNotEqual(dup.returncode, 0)
        self.assertIn("Already added", dup.stderr)

        self.assertEqual(self.js("check")[0]["status"], "unchanged")
        with open(self.doc, "w", encoding="utf-8") as f:
            f.write("# Spec v2\n")
        res = self.js("check", "pricing-spec")[0]
        self.assertEqual(res["status"], "changed")

        self.js("set", "pricing-spec", "fingerprint=" + res["new"], "--synced")
        self.assertEqual(self.js("check")[0]["status"], "unchanged")

        self.assertIn("pricing-spec", self.ba("context").stdout)
        self.ba("remove", "pricing-spec")
        self.assertEqual(self.js("list", "--json"), [])
        self.assertFalse(os.path.exists(os.path.join(self.home, "INDEX.md")))

    def test_folder_fingerprint_changes(self):
        self.js("add", self.work, "--title", "Docs folder")
        with open(os.path.join(self.work, "new.md"), "w", encoding="utf-8") as f:
            f.write("new\n")
        self.assertEqual(self.js("check")[0]["status"], "changed")

    def test_manual_types_and_unique_ids(self):
        a = self.js("add", "https://acme.atlassian.net/wiki/spaces/P/pages/1/A", "--title", "Checkout", "--fingerprint", "v3")
        b = self.js("add", "https://acme.atlassian.net/wiki/spaces/P/pages/2/B", "--title", "Checkout", "--fingerprint", "v1")
        self.assertEqual(a["added"]["id"], "checkout")
        self.assertEqual(b["added"]["id"], "checkout-2")
        res = self.js("check", "checkout")[0]
        self.assertEqual(res["status"], "manual")
        self.assertEqual(res["old"], "v3")

    def test_unicode_title(self):
        src = self.js("add", self.doc, "--title", "Quy tắc hoàn tiền")["added"]
        self.assertEqual(self.js("show", src["id"])["title"], "Quy tắc hoàn tiền")

    def test_config(self):
        self.js("config", "jira_project=WPB", "slack_channel=#ba-daily")
        self.assertEqual(self.js("config")["jira_project"], "WPB")
        self.assertNotIn("slack_channel", self.js("config", "slack_channel="))

    def test_context_empty_and_stale(self):
        first = self.ba("context").stdout  # fresh install: setup hint
        self.assertIn("/ba:setup", first)
        self.js("add", self.doc, "--title", "Old doc")
        self.js("set", "old-doc", "checked_at=2000-01-01T00:00:00Z")
        self.assertIn("Stale: 1", self.ba("context").stdout)

    def test_doctor(self):
        d = self.js("doctor")
        names = {c["name"] for c in d["local_checks"]}
        self.assertTrue({"python", "git", "github-cli", "library-folder"} <= names)

    def test_custom(self):
        c = self.js("custom")
        self.assertFalse(any(f["customized"] for f in c["files"]))
        os.makedirs(os.path.join(self.home, "custom"))
        with open(os.path.join(self.home, "custom", "instructions.md"), "w", encoding="utf-8") as f:
            f.write("- Write in Vietnamese\n")
        self.js("config", "language=vi")
        c = self.js("custom")
        self.assertTrue([f for f in c["files"] if f["file"] == "instructions.md"][0]["customized"])
        self.js("add", self.doc, "--title", "Doc")
        ctx = self.ba("context").stdout
        self.assertIn("Team instructions", ctx)
        self.assertIn("Language for BA output: vi", ctx)

    def test_unknown_id(self):
        self.assertNotEqual(self.ba("show", "nope", ok=False).returncode, 0)


if __name__ == "__main__":
    unittest.main()
