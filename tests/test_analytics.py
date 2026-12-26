import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.beacons = []
        self.canonicals = []
        self.headings = 0
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("src") == "https://static.cloudflareinsights.com/beacon.min.js":
            self.beacons.append(attrs)
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))
        if tag == "h1":
            self.headings += 1

class AnalyticsTests(unittest.TestCase):
    def test_one_deferred_beacon_and_unchanged_canonical(self):
        page = Page()
        page.feed((Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(len(page.beacons), 1)
        beacon = page.beacons[0]
        self.assertIn("defer", beacon)
        self.assertRegex(json.loads(beacon["data-cf-beacon"])["token"], r"^[0-9a-f]{32}$")
        self.assertEqual(page.canonicals, ["https://thirteen.enterprises/"])
        self.assertEqual(page.headings, 1)

if __name__ == "__main__":
    unittest.main()
