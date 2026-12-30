"""Update the public profile from the company's portfolio-only WordPress RSS feed."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo
import re
import textwrap
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
import xml.etree.ElementTree as ET

if __package__:
    from .build_profile_assets import ALT, BOARD_SOURCES, TOOLS_SOURCES, banner, equipment
else:
    from build_profile_assets import ALT, BOARD_SOURCES, TOOLS_SOURCES, banner, equipment

SITE_TIMEZONE = ZoneInfo("America/Chicago")
ROOT = Path(__file__).resolve().parents[1]
FEED = "https://geekpowered.com/category/portfolio-projects/feed/"
MAX_BYTES = 2_000_000
SNAPSHOT = Path("assets-source/portfolio.json")
GENERATED_SVG = re.compile(r"profile(?:-tools)?(?:-mobile|-tablet|-narrow|-compact)?(?:-[0-9a-f]{16})?\.svg")


def trusted_url(url: str) -> bool:
    u = urlsplit(url)
    return (u.scheme == "https" and u.netloc == "geekpowered.com"
            and not u.query and not u.fragment
            and bool(re.fullmatch(r"/[a-z0-9][a-z0-9/-]*/?", u.path))
            and "//" not in u.path)


class SameSiteRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not trusted_url(newurl):
            raise ValueError("Unexpected redirect outside the public site")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


@dataclass(frozen=True)
class Project:
    title: str
    url: str
    published: datetime
    description: str = ""


class ExcerptParser(HTMLParser):
    """Extract visible text from an RSS excerpt, without executing its HTML."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden += 1
        elif tag in {"p", "br", "li", "div"}:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden = max(0, self.hidden - 1)
        elif tag in {"p", "li", "div"}:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def extract_excerpt(raw: str) -> str:
    parser = ExcerptParser()
    parser.feed(raw)
    parser.close()
    text = " ".join("".join(parser.parts).split())
    text = re.sub(r"\s*The post .+? appeared first on .+?\.?$", "", text)
    text = re.sub(r"\s*(?:\[&hellip;\]|\[\.\.\.\]|\[…\]|Read More|Continue reading)\s*$", "", text, flags=re.I)
    return textwrap.shorten(text, width=260, placeholder="…") if text else ""


def parse_feed(raw: bytes) -> list[Project]:
    if len(raw) > MAX_BYTES:
        raise ValueError("Oversized RSS document")
    # WordPress can prepend blank lines before the XML declaration.
    xml = raw.decode("utf-8-sig").lstrip(" \t\r\n")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)", xml, re.I):
        raise ValueError("Unsafe RSS document")
    doc = ET.fromstring(xml)
    channel = doc.find("channel")
    if doc.tag != "rss" or channel is None:
        raise ValueError("Expected RSS 2.0")
    if "portfolio projects" not in (channel.findtext("title") or "").lower():
        raise ValueError("Expected the Portfolio Projects category, not the general blog")
    projects = []
    for item in channel.findall("item"):
        title = " ".join((item.findtext("title") or "").split())
        url = (item.findtext("link") or "").strip()
        date = parsedate_to_datetime(item.findtext("pubDate") or "")
        if not title or len(title) > 240 or not trusted_url(url) or date.tzinfo is None:
            raise ValueError("Invalid portfolio item; leaving the current profile unchanged")
        projects.append(Project(title, url, date, extract_excerpt(item.findtext("description") or "")))
    if not projects:
        raise ValueError("The portfolio feed has no published projects")
    return sorted({item.url: item for item in projects}.values(), key=lambda item: (item.published, item.url), reverse=True)[:30]


def fetch() -> bytes:
    request = Request(FEED, headers={"User-Agent": "GeekPowered-Profile/1.0",
                                    "Accept": "application/rss+xml, application/xml, text/xml"})
    with build_opener(SameSiteRedirect()).open(request, timeout=25) as response:
        raw = response.read(MAX_BYTES + 1)
    return raw


def snapshot_text(projects: list[Project]) -> str:
    return json.dumps([
        {"title": p.title, "url": p.url, "published": p.published.isoformat(),
         "description": p.description}
        for p in projects
    ], ensure_ascii=False, indent=2) + "\n"


def load_snapshot(path: Path) -> list[Project]:
    """Read the last successful portfolio refresh without accessing the network."""
    raw = path.read_bytes()
    if len(raw) > MAX_BYTES:
        raise ValueError("Oversized portfolio snapshot")
    rows = json.loads(raw)
    if not isinstance(rows, list) or not 1 <= len(rows) <= 30:
        raise ValueError("Invalid portfolio snapshot")
    projects = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"title", "url", "published", "description"}:
            raise ValueError("Invalid portfolio snapshot entry")
        if not all(isinstance(value, str) for value in row.values()):
            raise ValueError("Invalid portfolio snapshot field")
        p = Project(row["title"], row["url"], datetime.fromisoformat(row["published"]), row["description"])
        if not p.title.strip() or len(p.title) > 240 or not trusted_url(p.url) or p.published.tzinfo is None or len(p.description) > 260:
            raise ValueError("Invalid portfolio snapshot metadata")
        projects.append(p)
    if len({p.url for p in projects}) != len(projects):
        raise ValueError("Duplicate portfolio snapshot URL")
    return sorted(projects, key=lambda item: (item.published, item.url), reverse=True)


def region(document: str, name: str) -> tuple[int, int]:
    """Return the writable area inside a single, ordered pair of markers."""
    start, end = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    if document.count(start) != 1 or document.count(end) != 1 or document.index(start) > document.index(end):
        raise ValueError(f"README must contain one ordered {name} marker pair")
    return document.index(start) + len(start), document.index(end)


def project_list(projects: list[Project], featured: set[str]) -> str:
    """Show additional feed links once. The hand-written stories stay put."""
    rows = []
    for project in projects:
        if project.url in featured:
            continue
        date = project.published.astimezone(SITE_TIMEZONE)
        rows.append(f'<li><a href="{escape(project.url, quote=True)}">{escape(project.title)}</a>'
                    f' · {date:%b %Y}</li>')
    links = "<ul>\n" + "\n".join(rows) + "\n</ul>\n" if rows else ""
    return links.rstrip() or '<p><a href="https://geekpowered.com/portfolio/">Full portfolio</a></p>'


def build_outputs(projects: list[Project], root: Path = ROOT) -> dict[Path, str]:
    readme = root / "profile/README.md"
    old = readme.read_text(encoding="utf-8")
    top, bottom = region(old, "BANNER")
    tools, captions = region(old, "TOOLS")
    start, end = region(old, "PORTFOLIO")
    if not bottom < tools < captions < start:
        raise ValueError("Expected banner, tools and portfolio in that order")
    featured = set(re.findall(r'href="([^"]+)"', old[captions:start]))
    portfolio = project_list(projects, featured)

    outputs = {}

    def picture(prefix, sources, draw, alt):
        names = {}
        for suffix in dict.fromkeys([""] + [key for key, _ in sources]):
            svg = draw(suffix)
            version = sha256(svg.encode("utf-8")).hexdigest()[:16]
            names[suffix] = f"profile{prefix}{suffix}-{version}.svg"
            outputs[readme.parent / "assets" / names[suffix]] = svg
        lines = ["<p><picture>"]
        for suffix, stop in sources:
            lines.append(f'  <source media="(max-width: {stop}px)" srcset="assets/{names[suffix]}">')
        lines.append(f'  <img src="assets/{names[""]}" width="100%" alt="{escape(alt)}">')
        lines.append("</picture></p>")
        return "\n" + "\n".join(lines) + "\n"

    outputs[root / SNAPSHOT] = snapshot_text(projects)
    outputs[readme] = (
        old[:top] + picture("", BOARD_SOURCES, banner, "Geek Powered")
        + old[bottom:tools] + picture("-tools", TOOLS_SOURCES, equipment, ALT)
        + old[captions:start] + "\n" + portfolio + "\n" + old[end:]
    )
    return outputs


def update(projects: list[Project], root: Path = ROOT, *, check: bool = False) -> bool:
    """Return whether output differs; in check mode, never write anything."""
    outputs = build_outputs(projects, root)
    changed = {path: content for path, content in outputs.items()
               if not path.exists() or path.read_text(encoding="utf-8") != content}
    assets = root / "profile/assets"
    obsolete = [path for path in assets.glob("profile*.svg")
                if GENERATED_SVG.fullmatch(path.name) and path not in outputs]
    if not check:
        for path, content in changed.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        for path in obsolete:
            path.unlink()
    return bool(changed or obsolete)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--fixture", type=Path, help="Use an explicit RSS test fixture.")
    source.add_argument("--offline", action="store_true", help="Build using the last committed portfolio snapshot.")
    parser.add_argument("--check", action="store_true", help="Check generated files against the offline snapshot; do not write.")
    args = parser.parse_args()
    if args.fixture:
        projects = parse_feed(args.fixture.read_bytes())
    elif args.offline or args.check:
        projects = load_snapshot(ROOT / SNAPSHOT)
    else:
        projects = parse_feed(fetch())
    changed = update(projects, check=args.check)
    if args.check and changed:
        parser.exit(1, "Generated profile is stale; run with --offline to rebuild.\n")
    print("Updated profile" if changed else "Profile unchanged")


if __name__ == "__main__":
    main()
