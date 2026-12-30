from datetime import datetime, timezone
from hashlib import sha256
from html import escape
import json
import re
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts.build_profile_assets import (
    FEATURES, ICONS, LAYOUTS, PRINCIPLES, PROFILE_ALT, SOURCES, TAGLINE,
)
from scripts.update_portfolio import (
    SUMMARIES, Project, extract_excerpt, load_snapshot, parse_feed, render, snapshot_text,
    trusted_url, update,
)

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

    def test_escaped_title_and_empty_description(self):
        project = Project('<script> & "hello" ' + "long title " * 20,
                          "https://geekpowered.com/example/", datetime.now(timezone.utc))
        for mobile in (False,True):
            svg = render([project], mobile)
            xml = ET.fromstring(svg)
            self.assertIsNone(xml.find(".//s:script", NS))
            self.assertIn("&lt;script&gt; &amp;", svg)
            self.assertNotIn("@keyframes portfolio",svg)
            self.assertEqual(xml.attrib["width"], str(LAYOUTS["mobile" if mobile else "desktop"].width))

    def test_animated_showcase_retains_all_projects(self):
        projects = parse_feed(FIXTURE)
        for mobile in (False,True):
            svg=render(projects,mobile)
            xml=ET.fromstring(svg)
            track=xml.find(".//s:g[@class='track']",NS)
            self.assertEqual(len(track),len(projects)+1)
            self.assertIn("prefers-reduced-motion:reduce",svg)
            self.assertIn("42s",svg)
            self.assertEqual(xml.find("s:title", NS).text, PROFILE_ALT)

    def test_portfolio_moves_right_and_wraps_without_reversing(self):
        projects = parse_feed(FIXTURE)
        for mobile in (False, True):
            svg = render(projects, mobile)
            root = ET.fromstring(svg)
            w = int(root.attrib["width"]) - 2 * LAYOUTS["mobile" if mobile else "desktop"].margin
            track = root.find(".//s:g[@class='track']", NS)
            slides = list(track)
            for index, slide in enumerate(slides[:-1]):
                self.assertEqual(slide.attrib["transform"], f"translate({-index*w} 0)")
            self.assertEqual(slides[-1].attrib["transform"], f"translate({-len(projects)*w} 0)")
            self.assertEqual(ET.tostring(slides[-1][0]), ET.tostring(slides[0]))
            css = next(node.text for node in root.findall(".//s:style", NS) if "@keyframes portfolio" in (node.text or ""))
            keyframes = re.findall(r"translateX\((-?\d+)px\)", css)
            offsets = [int(v) for v in keyframes]
            self.assertEqual(offsets, list(range(0, (len(projects)+1)*w, w)))
            self.assertEqual(-len(projects)*w + offsets[-1], 0)
            self.assertEqual(offsets[0], 0)
            self.assertIn("01 / 07", svg)
            self.assertNotIn('cx=', ET.tostring(track, encoding="unicode"))
            self.assertNotIn("01 / 07", ET.tostring(track, encoding="unicode"))
            status = root.find(".//s:g[@id='portfolio-status']", NS)
            self.assertIsNotNone(status)
            groups = [child for child in status if child.attrib.get("class", "").startswith("status ")]
            self.assertEqual(len(groups), len(projects))
            for i, group in enumerate(groups):
                self.assertNotIn("transform", group.attrib)
                self.assertEqual(group.attrib["opacity"], "1" if i == 0 else "0")
                self.assertIn(f"{i+1:02d} / 07", ET.tostring(group, encoding="unicode"))
            self.assertIn("steps(1,end)", css)
            self.assertIn(".track,.status{animation:none}", css)

    def test_continuous_composition_and_left_to_right_stream(self):
        for mobile in (False, True):
            svg = render(parse_feed(FIXTURE), mobile)
            root = ET.fromstring(svg)
            span = LAYOUTS["mobile" if mobile else "desktop"].step * len(ICONS)
            self.assertIn(f"from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}", svg)
            self.assertIsNotNone(root.find('.//s:rect[@fill="#f05423"]', NS))
            self.assertEqual(len(root.findall(".//s:svg", NS)), 0)
            self.assertIn("Engineering principles", svg)
            self.assertEqual(len([node for node in root.iter() if node.attrib.get("id","").startswith("capability-")]),4)
            self.assertNotIn("Build with us", svg)
            band = root.find(".//s:g[@mask='url(#tile-mask)']", NS)
            logo = root.find(".//s:image[@id='brand-lockup']", NS)
            self.assertIsNotNone(band)
            siblings = next(list(node) for node in root.iter() if band in list(node))
            self.assertLess(siblings.index(band), siblings.index(logo))
            self.assertIn('id="neutral"', svg)
            self.assertEqual(len(root.findall(".//s:g[@class='flow']",NS)), 2)
            stops = root.findall(".//s:linearGradient[@id='tile-fade']/s:stop", NS)
            self.assertEqual([s.get("stop-color") for s in stops[4:6]], ["black", "black"])
            self.assertNotIn("identity-halo",svg)
            self.assertNotRegex(svg, r'd="M5 \d+H29"')

    def test_compact_composition_and_content(self):
        projects = parse_feed(FIXTURE)
        for mobile in (False, True):
            root = ET.fromstring(render(projects,mobile))
            visible = ["".join(t.itertext()) for t in root.findall(".//s:text",NS)]
            headings = ["What we build","Engineering principles","Portfolio"]
            self.assertEqual([s for s in visible if s in headings],headings)
            for title, description, tools in FEATURES:
                self.assertIn(title, visible)
                self.assertIn(description, visible)
                self.assertIn(tools,visible)
            for label, description in PRINCIPLES:
                self.assertIn(label, visible)
                self.assertIn(description, visible)
            # Size budget for the representative seven-project fixture, scaled
            # to the screenshot reference and narrow mobile content widths.
            scale = (277 if mobile else 520) / int(root.attrib["width"])
            self.assertLessEqual(int(root.attrib["height"]) * scale, 910 if mobile else 680)
            self.assertNotIn("Planned architecture",visible)
            self.assertNotIn("Engineering targets",visible)
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root/"profile/assets").mkdir(parents=True)
            (root/"profile/README.md").write_text("<!-- PORTFOLIO:START -->\n<!-- PORTFOLIO:END -->")
            update(projects,root)
            readme=(root/"profile/README.md").read_text()
            for title, description, tools in FEATURES:
                for value in (title, description, tools):
                    self.assertIn(escape(value), readme)
            for label, description in PRINCIPLES:
                self.assertIn(escape(label), readme)
                self.assertIn(escape(description), readme)
            self.assertIn("<h3>Engineering principles</h3>", readme)
            self.assertNotIn("Engineering targets", readme)

    def test_authored_summaries_do_not_replace_feed_data(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "profile").mkdir()
            (root / "profile/README.md").write_text("<!-- PORTFOLIO:START -->\n<!-- PORTFOLIO:END -->")
            projects = parse_feed(FIXTURE)
            summaries = root / SUMMARIES
            summaries.parent.mkdir()
            summaries.write_text(json.dumps({projects[0].url: "An authored summary."}))
            self.assertTrue(update(projects, root))
            readme = (root / "profile/README.md").read_text()
            self.assertIn("An authored summary.", readme)
            self.assertIn(escape(projects[1].description), readme)
            self.assertEqual(load_snapshot(root / "assets-source/portfolio.json"), projects)
            self.assertFalse(update(projects, root))

    def test_type_hierarchy_and_project_metadata(self):
        projects = parse_feed(FIXTURE)
        for mobile in (False, True):
            with self.subTest(mobile=mobile):
                root = ET.fromstring(render(projects,mobile))
                all_text = root.findall(".//s:text",NS)
                by_text = {"".join(t.itertext()): t for t in all_text}
                size = lambda t: int(t.get("font-size"))
                tagline = by_text["Build. Host." if mobile else TAGLINE]
                heading = by_text["What we build"]
                cap = by_text[FEATURES[0][0]]
                body = by_text[FEATURES[0][1]]
                tech = by_text[FEATURES[0][2]]
                self.assertGreater(size(tagline),size(heading))
                self.assertGreater(size(heading),size(cap))
                self.assertGreater(size(cap),size(body))
                self.assertGreater(size(body),size(tech))
                self.assertEqual(body.get("font-weight"),"400")
                self.assertEqual(tech.get("font-weight"),"400")
                track = root.find(".//s:g[@class='track']",NS)
                for project,slide in zip(projects,track):
                    lines = slide.findall("s:text",NS)
                    title = [t.text for t in lines if size(t)==LAYOUTS["mobile" if mobile else "desktop"].project]
                    self.assertEqual(" ".join(title), project.title)
                    self.assertGreater(size(lines[0]),size(lines[-1]))
                    self.assertEqual(lines[-1].get("font-weight"),"400")
                    self.assertIn(str(project.published.year),lines[-1].text)
                    self.assertEqual([float(t.get("y")) for t in lines],
                                     sorted(float(t.get("y")) for t in lines))

    def test_authored_mobile_size_at_328px(self):
        summaries = json.loads((Path(__file__).parents[1] / SUMMARIES).read_text())
        projects = parse_feed(FIXTURE)
        authored = [Project(p.title, p.url, p.published, summaries[p.url]["summary"]) for p in projects]
        root = ET.fromstring(render(authored, mobile=True, captions=summaries))
        self.assertLessEqual(int(root.get("height")) * 328 / int(root.get("width")), 910)

    def test_project_and_discipline_animation_stay_together(self):
        projects = parse_feed(FIXTURE)
        captions = {projects[0].url: {"area": "Software", "title": "Event photo booth"}}
        for layout in LAYOUTS.values():
            svg = render(projects, layout=layout, captions=captions)
            root = ET.fromstring(svg)
            track = root.find(".//s:g[@class='track']", NS)
            self.assertEqual(track[0][0].text, "Event photo booth")
            self.assertEqual(track[0][-2].text, "Software")
            self.assertEqual(len({el[-1].get("y") for el in list(track)[:-1]}), 1)
            self.assertIn("animation:area1 42s steps(1,end)", svg)
            self.assertIn("animation:status-0 42s steps(1,end)", svg)
            self.assertIn(".timer{animation:none;display:none}", svg)
            self.assertNotIn("@keyframes area0", svg)

    def test_sidebar_reflows_tablet_and_phone(self):
        widths = [w for w, _ in SOURCES]
        self.assertEqual(widths, sorted(set(widths)))
        for width, expected in [(320, "narrow"), (375, "mobile"), (600, "tablet"),
                                (767, "compact"), (768, "tablet"), (1000, "compact"), (1280, "desktop")]:
            self.assertEqual(next((key for limit, key in SOURCES if width <= limit), "desktop"), expected)

    def test_svg_references_are_local_and_unique(self):
        for mobile in (False, True):
            root = ET.fromstring(render(parse_feed(FIXTURE), mobile))
            ids = [node.attrib["id"] for node in root.iter() if "id" in node.attrib]
            self.assertEqual(len(ids), len(set(ids)))
            for node in root.findall(".//s:use", NS):
                ref = node.attrib["{http://www.w3.org/1999/xlink}href"]
                self.assertTrue(ref.startswith("#"))
                self.assertIn(ref[1:], ids)
            tiles = [f"tile-{icon['slug']}" for icon in ICONS if f"tile-{icon['slug']}" in ids]
            self.assertEqual(len(tiles), len(ICONS))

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
            readme.write_text("<!-- PORTFOLIO:START -->\n<!-- PORTFOLIO:END -->")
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
            readme.write_text("before\n<!-- PORTFOLIO:START -->\n<!-- PORTFOLIO:END -->\nafter\n")
            projects = parse_feed(FIXTURE)
            self.assertTrue(update(projects, root))
            new = readme.read_text()
            for project in projects:
                self.assertIn(project.url, new)
            for card in (root / "profile/assets").glob("profile*.svg"):
                version = sha256(card.read_bytes()).hexdigest()[:16]
                self.assertTrue(card.name.endswith(f"-{version}.svg"))
                self.assertIn(f"assets/{card.name}", new)
            self.assertIn("https://geekpowered.com/portfolio/",new)
            self.assertIn("Read the profile as text",new)
            self.assertIn("Browse individual projects",new)
            self.assertIn('href="https://geekpowered.com/consultation/">Contact</a>', new)
            self.assertIn('<p><a href="https://geekpowered.com/">Website</a>', new)
            self.assertNotIn("Start a conversation",new)
            self.assertNotIn("<details open",new)
            self.assertTrue(new.startswith("before\n"))
            self.assertTrue(new.endswith("\nafter\n"))
            mobile = next((root / "profile/assets").glob("profile-mobile-*.svg"))
            self.assertEqual(ET.parse(mobile).getroot().attrib["width"], str(LAYOUTS["mobile"].width))
            self.assertFalse(update(projects, root))
            self.assertEqual(new, readme.read_text())

    def test_profile_asset_urls_change_with_feed_content(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            assets = root / "profile/assets"
            assets.mkdir(parents=True)
            readme = root / "profile/README.md"
            readme.write_text("<!-- PORTFOLIO:START -->\n<!-- PORTFOLIO:END -->")
            unrelated = assets / "profile-not-generated.svg"
            unrelated.write_text("keep")
            legacy = assets / "profile.svg"
            legacy.write_text("old")
            projects = parse_feed(FIXTURE)
            self.assertTrue(update(projects, root))
            self.assertFalse(legacy.exists())
            before = {card.name for card in assets.iterdir()} - {unrelated.name}
            self.assertEqual(len(before), len(LAYOUTS))
            self.assertTrue(update(projects[1:], root))
            after = {card.name for card in assets.iterdir()} - {unrelated.name}
            self.assertEqual(len(after), len(LAYOUTS))
            self.assertFalse(before & after)
            self.assertTrue(all(name in readme.read_text() for name in after))
            self.assertEqual(unrelated.read_text(), "keep")
            self.assertFalse(update(projects[1:], root, check=True))

    def test_title_cannot_inject_markup(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root/"profile/assets").mkdir(parents=True)
            readme=root/"profile/README.md"
            readme.write_text("<!-- PORTFOLIO:START -->\n<!-- PORTFOLIO:END -->")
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
            readme.write_text("broken")
            card.write_text("previous")
            with self.assertRaises(ValueError):
                update(parse_feed(FIXTURE), root)
            self.assertEqual(card.read_text(), "previous")


if __name__ == "__main__":
    unittest.main()
