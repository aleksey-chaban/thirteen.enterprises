import json
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from scripts.build import ROOT, MARKER, PUBLIC_FILES, build

DUMMY = "0" * 32


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.beacons = []
        self.canonicals = []
        self.headings = 0
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("src") == "https://static.cloudflareinsights.com/beacon.min.js":
            self.beacons.append(attrs)
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))
        if tag == "h1":
            self.headings += 1


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / "dist"
        self.source = (ROOT / "index.html").read_text(encoding="utf-8")

    def test_no_literal_beacon_in_source(self):
        self.assertEqual(self.source.count(MARKER), 1)
        self.assertNotIn("data-cf-beacon", self.source)
        self.assertEqual(Page(self.source).beacons, [])

    def test_build_injects_only_deferred_beacon(self):
        build(self.output, DUMMY, require_analytics=True)
        html = (self.output / "index.html").read_text(encoding="utf-8")
        page = Page(html)
        self.assertEqual(len(page.beacons), 1)
        beacon = page.beacons[0]
        self.assertIn("defer", beacon)
        self.assertEqual(json.loads(beacon["data-cf-beacon"]), {"token": DUMMY})
        self.assertEqual(page.canonicals, ["https://thirteen.enterprises/"])
        self.assertEqual(page.headings, 1)
        self.assertNotIn(MARKER, html)
        inserted = next(line for line in html.splitlines() if "data-cf-beacon" in line)
        self.assertEqual(html.replace(inserted, MARKER), self.source)
        actual_files = {p.relative_to(self.output).as_posix() for p in self.output.rglob("*") if p.is_file()}
        self.assertEqual(actual_files, set(PUBLIC_FILES) | {"index.html", ".nojekyll"})
        for name in PUBLIC_FILES:
            self.assertEqual((self.output / name).read_bytes(), (ROOT / name).read_bytes())

    def test_custom_404_is_published(self):
        build(self.output, DUMMY, require_analytics=True)
        html = (self.output / "404.html").read_text(encoding="utf-8")
        self.assertIn("<h1>404 · Page not found</h1>", html)
        self.assertIn('<a href="/">Return to Thirteen Enterprises</a>', html)
        self.assertIn('<meta name="robots" content="noindex">', html)
        self.assertEqual(Page(html).headings, 1)
        self.assertEqual(Page(html).canonicals, [])
        self.assertEqual(Page(html).beacons, [])

    def test_unconfigured_preview_omits_beacon(self):
        build(self.output, "")
        page = Page((self.output / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(page.beacons, [])

    def test_bad_or_missing_production_token_fails_before_output(self):
        for value in ("", "bad'", "0" * 31, "x" * 32):
            with self.subTest(value_length=len(value)):
                with self.assertRaises(ValueError):
                    build(self.output, value, require_analytics=True)
                self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
