"""Guard against accidental publication of private files or stale downloads."""

import json
import hashlib
import stat
import unittest
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"
ARCHIVE = DIST / "business-before-agents-v0.1-preview.6.zip"
PREFIX = "business-before-agents-v0.1-preview.6/"
PACKAGE_EXTRAS = {
    "ATTRIBUTION.md", "BOOTSTRAP.md", "LICENSE", "SECURITY.md",
    "LICENSES/CC-BY-4.0.txt", "LICENSES/MIT.txt", "bootstrap.json",
    "platforms/chatgpt/GITHUB_GUIDED_SETUP.md",
    "platforms/chatgpt/PROJECT_SETUP.md",
    "platforms/claude/GITHUB_GUIDED_SETUP.md",
    "platforms/claude/PROJECT_SETUP.md",
    "platforms/local-ai/OPENWEBUI_SETUP.md",
}


class PageAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.csp = None
        self.referrer_policy = None
        self.scripts = []
        self.script_attrs = []
        self.stylesheets = []
        self.inline_handlers = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "content-security-policy":
            self.csp = attrs.get("content")
        if tag == "meta" and attrs.get("name", "").lower() == "referrer":
            self.referrer_policy = attrs.get("content")
        if tag == "script":
            self.scripts.append(attrs.get("src"))
            self.script_attrs.append(attrs)
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.stylesheets.append(attrs.get("href"))
        self.inline_handlers.extend(key for key in attrs if key.startswith("on"))


class PublicPackageTests(unittest.TestCase):
    def test_earlier_website_download_remains_the_published_revision(self):
        earlier = DIST / "business-before-agents-v0.1-preview.zip"
        self.assertEqual(
            hashlib.sha256(earlier.read_bytes()).hexdigest(),
            "82c54c8564b1dd54e79fb1cb3c31a074cd8bddecd289d1469fd34ba735df376b",
        )
        previous = DIST / "business-before-agents-v0.1-preview.2.zip"
        self.assertEqual(
            hashlib.sha256(previous.read_bytes()).hexdigest(),
            "908251293b5eaab130abe91e5db92c0b7d40827e5b1d70aa36a4f822f360c4c2",
        )
        previous = DIST / "business-before-agents-v0.1-preview.3.zip"
        self.assertEqual(
            hashlib.sha256(previous.read_bytes()).hexdigest(),
            "6f6678d9019b0cd4ca13db3adedc35f3fb3ce8349506cafd6d2695497ed17380",
        )
        previous = DIST / "business-before-agents-v0.1-preview.4.zip"
        self.assertEqual(
            hashlib.sha256(previous.read_bytes()).hexdigest(),
            "ecf3ebe90f76c6a6cfea5a33a3b7a2a889949f144dc9332fd510da83abbea237",
        )
        previous = DIST / "business-before-agents-v0.1-preview.5.zip"
        self.assertEqual(
            hashlib.sha256(previous.read_bytes()).hexdigest(),
            "2a17ad637ca4f58ba4440048ec31fd63f78d0b1e9e4f12ff7a571cf5eb2f43fe",
        )

    def test_download_checksum_matches_archive_and_checker(self):
        digest = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
        expected = (DIST / "SHA256SUMS.txt").read_text().strip()
        self.assertEqual(expected, f"{digest}  {ARCHIVE.name}")
        install = (DIST / "install.html").read_text()
        self.assertIn(f'data-sha256="{digest}"', install)
        self.assertIn(f"<code>{digest}</code>", install)

    def test_checksum_and_extension_guidance_is_versioned(self):
        release = json.loads((ROOT / "bootstrap.json").read_text())["release"]
        for path in (
            "BOOTSTRAP.md",
            "platforms/chatgpt/GITHUB_GUIDED_SETUP.md",
            "platforms/claude/GITHUB_GUIDED_SETUP.md",
            "dist/install.html",
        ):
            with self.subTest(path=path):
                self.assertIn("SHA256SUMS.txt", (ROOT / path).read_text())
        extension_link = f"/tree/{release}/experimental/agentic-build-handoff"
        for path in ("templates/PRELIMINARY_ASSESSMENT_TEMPLATE.md", "dist/extension.html"):
            with self.subTest(path=path):
                self.assertIn(extension_link, (ROOT / path).read_text())

    def test_guided_setup_points_to_the_packaged_release(self):
        manifest = json.loads((ROOT / "bootstrap.json").read_text())
        release = manifest["release"]
        self.assertIn(f"Release: **{release}**", (ROOT / "BOOTSTRAP.md").read_text())
        install = (DIST / "install.html").read_text()
        for path in (
            "BOOTSTRAP.md",
            "platforms/chatgpt/GITHUB_GUIDED_SETUP.md",
            "platforms/claude/GITHUB_GUIDED_SETUP.md",
        ):
            self.assertIn(f"/blob/{release}/{path}", install)

    def test_archive_contains_only_current_public_files(self):
        manifest = json.loads((ROOT / "bootstrap.json").read_text())
        allowed = set(manifest["required_files"]) | set(manifest["optional_files"]) | PACKAGE_EXTRAS
        with ZipFile(ARCHIVE) as archive:
            self.assertIsNone(archive.testzip())
            names = [info.filename for info in archive.infolist()]
            self.assertEqual(len(names), len(set(names)), "Duplicate ZIP entry")
            files = set()
            for info in archive.infolist():
                name = info.filename
                self.assertTrue(name.startswith(PREFIX), name)
                relative = name[len(PREFIX):]
                self.assertNotIn("\\", relative, name)
                parts = PurePosixPath(relative).parts
                self.assertNotIn("..", parts, name)
                if info.is_dir():
                    continue
                self.assertTrue(parts, name)
                self.assertIn(relative, allowed, name)
                self.assertNotEqual((info.external_attr >> 16) & 0o170000, stat.S_IFLNK, name)
                source = ROOT.joinpath(*parts)
                self.assertTrue(source.is_file(), name)
                self.assertEqual(archive.read(name), source.read_bytes(), f"Stale archive file: {name}")
                files.add(relative)
            self.assertEqual(files, allowed)

    def test_static_pages_use_local_assets_and_restrictive_csp(self):
        pages = list(DIST.glob("*.html"))
        self.assertTrue(pages)
        self.assertFalse((DIST / "_headers").exists(), "This host serves _headers as a file")
        policies = set()
        for page in pages:
            with self.subTest(page=page.name):
                parsed = PageAssets()
                parsed.feed(page.read_text())
                self.assertIsNotNone(parsed.csp)
                policies.add(parsed.csp)
                self.assertEqual(parsed.referrer_policy, "no-referrer")
                self.assertIn("default-src 'none'", parsed.csp)
                self.assertIn("script-src 'self'", parsed.csp)
                self.assertIn("https://cloud.umami.is", parsed.csp)
                self.assertIn("connect-src https://gateway.umami.is", parsed.csp)
                self.assertIn("object-src 'none'", parsed.csp)
                self.assertNotIn("unsafe-inline", parsed.csp)
                self.assertNotIn("unsafe-eval", parsed.csp)
                self.assertFalse(parsed.inline_handlers)
                analytics = [attrs for attrs in parsed.script_attrs if attrs.get("src") == "https://cloud.umami.is/script.js"]
                self.assertEqual(len(analytics), 1, "Exactly one Umami tracker is expected")
                self.assertEqual(analytics[0].get("data-website-id"), "b95029de-4117-4ffe-8521-6fcc055de2a6")
                self.assertEqual(analytics[0].get("data-domains"), "business-before-agents.pureboard1.chatgpt.site")
                self.assertEqual(analytics[0].get("data-exclude-search"), "true")
                self.assertEqual(analytics[0].get("data-exclude-hash"), "true")
                self.assertEqual(analytics[0].get("data-do-not-track"), "true")
                for asset in parsed.scripts + parsed.stylesheets:
                    self.assertIsNotNone(asset, "Inline script is not allowed")
                    if asset == "https://cloud.umami.is/script.js":
                        continue
                    self.assertFalse(asset.startswith(("http:", "https:", "//", "/")), asset)
                    self.assertTrue((DIST / asset).is_file(), asset)
        self.assertEqual(len(policies), 1, "All public pages should use the same CSP")


if __name__ == "__main__":
    unittest.main()
