from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts.update_portfolio import Project, extract_excerpt, parse_feed, render, trusted_url, update

FIXTURE = Path(__file__).with_name("portfolio.xml").read_bytes()


class PortfolioTests(unittest.TestCase):
    def test_latest_by_publication_not_document_order(self):
        project = parse_feed(FIXTURE)
        self.assertEqual(project.title, "Geek Powered Photo Booth — Available for Rent")
        self.assertEqual(project.published.day, 9)
        self.assertIn("WordPress", project.description)

    def test_extract_excerpt_is_plain_and_bounded(self):
        raw = '<p>PHP &amp; JavaScript.</p><script>bad()</script><style>bad</style><p>Read More</p>'
        self.assertEqual(extract_excerpt(raw), "PHP & JavaScript.")
        self.assertEqual(extract_excerpt(""), "")
        self.assertLessEqual(len(extract_excerpt("long paragraph " * 100)), 260)

    def test_mobile_variant_and_missing_excerpt(self):
        project = Project("Example & test", "https://geekpowered.com/example/",
                          datetime.now(timezone.utc))
        mobile = ET.fromstring(render(project, mobile=True))
        self.assertEqual(mobile.attrib["width"], "480")
        self.assertIn("Example &amp; test", render(project, mobile=True))

    def test_bad_input_fails(self):
        for raw in (b"<html>error</html>", b"<!DOCTYPE rss><rss/>",
                    FIXTURE.replace(b"Portfolio Projects", b"Blog"),
                    FIXTURE.replace(b"geekpowered.com/geek-powered-photo-booth", b"evil.example/geek-powered-photo-booth"),
                    FIXTURE.replace(b"Thu, 09 Jul 2026 12:00:00 +0000", b"invalid")):
            with self.subTest(raw=raw[:60]), self.assertRaises((ValueError, ET.ParseError)):
                parse_feed(raw)

    def test_url_allowlist(self):
        self.assertTrue(trusted_url("https://geekpowered.com/test-project/"))
        for url in ("https://evil.example/project/", "https://geekpowered.com@evil.example/project/",
                    "http://geekpowered.com/project/", "https://geekpowered.com/project/?x=1",
                    "https://geekpowered.com/../project/", "https://geekpowered.com:443/project/"):
            self.assertFalse(trusted_url(url))

    def test_escaped_title_and_long_title(self):
        project = Project('<script> & "hello" ' + "long title " * 20,
                          "https://geekpowered.com/example/", datetime.now(timezone.utc))
        xml = ET.fromstring(render(project))
        ns = {"s": "http://www.w3.org/2000/svg"}
        self.assertIsNone(xml.find(".//s:script", ns))
        self.assertIn("&lt;script&gt; &amp;", render(project))
        self.assertLessEqual(len(xml.findall("s:text", ns)), 7)

    def test_update_is_idempotent_and_preserves_surrounding_content(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "profile/assets").mkdir(parents=True)
            readme = root / "profile/README.md"
            initial = "before\n<!-- PORTFOLIO:START -->\n<!-- PORTFOLIO:END -->\nafter\n"
            readme.write_text(initial)
            project = parse_feed(FIXTURE)
            self.assertTrue(update(project, root))
            new = readme.read_text()
            self.assertIn(project.url, new)
            self.assertIn("assets/latest-project-mobile.svg", new)
            self.assertIn(project.description, new)
            mobile = root / "profile/assets/latest-project-mobile.svg"
            self.assertTrue(mobile.exists())
            self.assertEqual(ET.parse(mobile).getroot().attrib["width"], "480")
            self.assertTrue(new.startswith("before\n"))
            self.assertTrue(new.endswith("\nafter\n"))
            self.assertFalse(update(project, root))
            self.assertEqual(new, readme.read_text())

    def test_broken_markers_leave_files_unchanged(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "profile/assets").mkdir(parents=True)
            readme = root / "profile/README.md"
            card = root / "profile/assets/latest-project.svg"
            readme.write_text("broken")
            card.write_text("previous")
            with self.assertRaises(ValueError):
                update(parse_feed(FIXTURE), root)
            self.assertEqual(card.read_text(), "previous")
            self.assertEqual(readme.read_text(), "broken")


if __name__ == "__main__":
    unittest.main()
