from datetime import datetime, timezone
from hashlib import sha256
from html import escape
import json
import re
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts.build_profile_assets import ALT, AREAS, FRAMES, LAYOUTS, banner, equipment
from scripts.update_portfolio import (
    ROOT, Project, extract_excerpt, load_snapshot, parse_feed, project_list, snapshot_text,
    trusted_url, update,
)

SAMPLE = """before
<!-- BANNER:START -->
<!-- BANNER:END -->
<!-- TOOLS:START -->
<!-- TOOLS:END -->
Handwritten copy
<!-- PORTFOLIO:START -->
<!-- PORTFOLIO:END -->
after
"""
FIXTURE = Path(__file__).with_name("portfolio.xml").read_bytes()
NS = {"s":"http://www.w3.org/2000/svg"}


class PortfolioTests(unittest.TestCase):
    def test_all_projects_newest_first(self):
        projects = parse_feed(FIXTURE)
        self.assertEqual(len(projects), 7)
        self.assertEqual(parse_feed(b"\n\n" + FIXTURE), projects)
        self.assertEqual(projects[0].title, "Geek Powered Photo Booth — Available for Rent")
        self.assertEqual(projects[0].published.day, 9)
        self.assertIn("WordPress", projects[0].description)
        self.assertEqual([p.published for p in projects], sorted((p.published for p in projects), reverse=True))

    def test_extract_excerpt_is_plain_and_bounded(self):
        raw = '<p>PHP &amp; JavaScript.</p><script>bad()</script><style>bad</style><p>Read More</p>'
        self.assertEqual(extract_excerpt(raw), "PHP & JavaScript.")
        self.assertEqual(extract_excerpt(""), "")
        self.assertLessEqual(len(extract_excerpt("long paragraph " * 100)), 260)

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

    def test_self_contained_static_header(self):
        for suffix, (width, height, *_) in FRAMES.items():
            with self.subTest(suffix=suffix):
                svg = banner(suffix)
                root = ET.fromstring(svg)
                self.assertEqual(root.get("viewBox"), f"0 0 {width} {height}")
                self.assertEqual(root.find("s:title", NS).text, "Geek Powered")
                self.assertNotIn("__", svg)
                ids = [n.get("id") for n in root.iter() if n.get("id")]
                self.assertEqual(len(ids), len(set(ids)))
                for node in root.iter():
                    self.assertNotIn(node.tag.split("}")[-1], ("script", "animate", "text", "foreignObject"))
                    if node.get("href"):
                        ref = node.get("href")
                        if node.tag.endswith("}image"):
                            self.assertTrue(ref.startswith("data:image/png;base64,"))
                        else:
                            self.assertIn(ref, ["#" + name for name in ids])

    def test_engineering_grid_labels_and_alternative(self):
        readme = (ROOT / "profile/README.md").read_text()
        self.assertIn(f'alt="{escape(ALT)}"', readme)
        for suffix, (width, columns, *_) in LAYOUTS.items():
            with self.subTest(suffix=suffix):
                svg = equipment(suffix)
                root = ET.fromstring(svg)
                self.assertNotIn("__", svg)
                self.assertEqual(int(root.get("width")), width)
                self.assertEqual(root.find("s:title", NS).text, ALT)
                labels = root.findall("s:text", NS)
                self.assertEqual([el.text for el in labels], [s for _, name, tools in AREAS for s in (name, tools)])
                self.assertEqual(len({element.get("x") for element in labels}), columns)
                self.assertEqual(len({element.get("y") for element in labels}), 2 * len(AREAS) // columns)
                self.assertNotIn("<script", svg)
                self.assertNotIn("http://", svg.split(">", 1)[1])

    def test_projects_have_native_links_with_no_duplicate_features(self):
        html = (ROOT / "profile/README.md").read_text()
        for project in load_snapshot(ROOT / "assets-source/portfolio.json"):
            self.assertEqual(html.count(f'href="{project.url}"'), 1)
        self.assertIn('alt="Geek Powered"', html)
        self.assertEqual(html.count("<details>"), 2)
        self.assertNotIn("<details open", html)
        self.assertIn("mailto:info@geekpowered.com", html)
        self.assertEqual(re.findall(r'max-width: (\d+)px', html), ["480", "1000", "359", "469", "699", "767", "924", "1100"])

    def test_featured_story_can_outlive_feed(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "profile").mkdir()
            readme = root / "profile/README.md"
            projects = parse_feed(FIXTURE)
            story = f'<a href="{projects[0].url}">Story by the team</a>'
            readme.write_text(SAMPLE.replace("Handwritten copy", story))
            update(projects, root)
            self.assertEqual(readme.read_text().count(projects[0].url), 1)
            self.assertIn(escape(projects[1].title), readme.read_text())
            update(projects[2:], root)
            self.assertIn(story, readme.read_text())
            self.assertNotIn(projects[1].url, readme.read_text())
            self.assertEqual(load_snapshot(root / "assets-source/portfolio.json"), projects[2:])

    def test_full_portfolio_fallback_when_all_stories_are_featured(self):
        projects = parse_feed(FIXTURE)
        html = project_list(projects, {p.url for p in projects})
        self.assertIn('href="https://geekpowered.com/portfolio/"', html)
        self.assertNotIn("<ul>", html)

    def test_wisconsin_month_at_utc_boundary(self):
        project = Project("Story", "https://geekpowered.com/story/",
                          datetime(2026, 3, 1, 2, tzinfo=timezone.utc))
        self.assertIn("Feb 2026", project_list([project], set()))

    def test_snapshot_roundtrip_and_validation(self):
        projects = parse_feed(FIXTURE)
        with tempfile.TemporaryDirectory() as path:
            snapshot = Path(path) / "portfolio.json"
            snapshot.write_text(snapshot_text(projects))
            self.assertEqual(load_snapshot(snapshot), projects)
            snapshot.write_text(snapshot_text(projects).replace("geekpowered.com", "evil.example"))
            with self.assertRaises(ValueError):
                load_snapshot(snapshot)

    def test_check_and_unchanged_outputs_do_not_write(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "profile/assets").mkdir(parents=True)
            readme = root / "profile/README.md"
            readme.write_text(SAMPLE)
            projects = parse_feed(FIXTURE)
            self.assertTrue(update(projects, root))
            paths = [p for p in root.rglob("*") if p.is_file()]
            before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths}
            self.assertFalse(update(projects, root))
            self.assertFalse(update(projects, root, check=True))
            self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths})
            card = next((root / "profile/assets").glob("profile-[0-9a-f]*.svg"))
            card.write_text("stale")
            self.assertTrue(update(projects, root, check=True))
            self.assertEqual(card.read_text(), "stale")
            self.assertTrue(update(projects, root))
            self.assertEqual(card.read_bytes(), before[card][0])
            self.assertEqual(readme.stat().st_mtime_ns, before[readme][1])

    def test_update_idempotent_and_preserves_surrounding_content(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "profile/assets").mkdir(parents=True)
            readme = root / "profile/README.md"
            readme.write_text(SAMPLE)
            projects = parse_feed(FIXTURE)
            self.assertTrue(update(projects, root))
            new = readme.read_text()
            for project in projects:
                self.assertIn(project.url, new)
            for card in (root / "profile/assets").glob("profile*.svg"):
                version = sha256(card.read_bytes()).hexdigest()[:16]
                self.assertTrue(card.name.endswith(f"-{version}.svg"))
                self.assertIn(f"assets/{card.name}", new)
            self.assertIn("Handwritten copy", new)
            self.assertTrue(new.startswith("before\n"))
            self.assertTrue(new.endswith("\nafter\n"))
            self.assertFalse(update(projects, root))
            self.assertEqual(new, readme.read_text())

    def test_feed_changes_leave_banner_urls_alone(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            assets = root / "profile/assets"
            assets.mkdir(parents=True)
            readme = root / "profile/README.md"
            readme.write_text(SAMPLE)
            unrelated = assets / "profile-not-generated.svg"
            unrelated.write_text("keep")
            legacy = assets / "profile-narrow-0000000000000000.svg"
            legacy.write_text("old")
            projects = parse_feed(FIXTURE)
            self.assertTrue(update(projects, root))
            self.assertFalse(legacy.exists())
            before = {card.name: card.stat().st_mtime_ns for card in assets.iterdir()}
            self.assertEqual(len(before), len(FRAMES) + len(LAYOUTS) + 1)
            self.assertTrue(update(projects[1:], root))
            self.assertEqual(before, {card.name: card.stat().st_mtime_ns for card in assets.iterdir()})
            self.assertNotIn(projects[0].url, readme.read_text())
            self.assertEqual(unrelated.read_text(), "keep")
            self.assertFalse(update(projects[1:], root, check=True))

    def test_title_cannot_inject_markup(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root/"profile/assets").mkdir(parents=True)
            readme=root/"profile/README.md"
            readme.write_text(SAMPLE)
            project=Project('<img src="bad">',"https://geekpowered.com/example/",datetime.now(timezone.utc))
            update([project],root)
            self.assertNotIn('<img src="bad">',readme.read_text())
            self.assertIn('&lt;img src=',readme.read_text())

    def test_broken_markers_leave_files_unchanged(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "profile/assets").mkdir(parents=True)
            readme = root / "profile/README.md"
            card = root / "profile/assets/profile.svg"
            card.write_text("previous")
            for invalid in ("broken", SAMPLE + SAMPLE, SAMPLE.replace("TOOLS:END", "missing"), SAMPLE.replace("BANNER:END", "oops"),
                            SAMPLE.replace("BANNER:END", "swap").replace("PORTFOLIO:START", "BANNER:END")
                            .replace("swap", "PORTFOLIO:START")):
                readme.write_text(invalid)
                with self.assertRaises(ValueError):
                    update(parse_feed(FIXTURE), root)
                self.assertEqual(readme.read_text(), invalid)
            self.assertEqual(card.read_text(), "previous")


if __name__ == "__main__":
    unittest.main()
