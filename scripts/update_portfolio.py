"""Update the public profile from the company's portfolio-only WordPress RSS feed."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, replace
from datetime import datetime
from email.utils import parsedate_to_datetime
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import textwrap
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
import xml.etree.ElementTree as ET

if __package__:
    from .build_profile_assets import (
        COMPANY_URL, CONTACT_URL, INTRO, PORTFOLIO_URL, PROFILE_ALT, TAGLINE,
        ASSURANCE_NOTE, RELIABILITY, SECURITY, STACK, STANDARDS, STANDARDS_NOTE, WIDTHS,
    )
    from .portfolio_svg import project_date, render
else:
    from build_profile_assets import (
        COMPANY_URL, CONTACT_URL, INTRO, PORTFOLIO_URL, PROFILE_ALT, TAGLINE,
        ASSURANCE_NOTE, RELIABILITY, SECURITY, STACK, STANDARDS, STANDARDS_NOTE, WIDTHS,
    )
    from portfolio_svg import project_date, render

ROOT = Path(__file__).resolve().parents[1]
FEED = "https://geekpowered.com/category/portfolio-projects/feed/"
MAX_BYTES = 2_000_000
SNAPSHOT = Path("assets-source/portfolio.json")
HEADLINES = Path("assets-source/portfolio-headlines.json")
SUMMARIES = Path("assets-source/portfolio-summaries.json")
START, END = "<!-- PORTFOLIO:START -->", "<!-- PORTFOLIO:END -->"
GENERATED_SVG = re.compile(r"profile(?:-mobile|-tablet|-narrow)?(?:-[0-9a-f]{16})?\.svg")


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
            raise ValueError("Invalid portfolio item; leaving the current card unchanged")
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


def build_outputs(projects: list[Project], root: Path = ROOT) -> dict[Path, str]:
    readme = root / "profile/README.md"
    old = readme.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise ValueError("README must contain one ordered portfolio marker pair")
    # Full feed titles stay on the links, with shorter headlines on the slides.
    # A case study can have an authored summary for the small profile surface.
    summaries_path = root / SUMMARIES
    summaries = json.loads(summaries_path.read_text(encoding="utf-8")) if summaries_path.exists() else {}
    showcase = [replace(project, description=summaries.get(project.url, project.description))
                for project in projects]
    alt = escape(PROFILE_ALT, quote=True)
    projects_html = []
    for project in showcase:
        description = f" — {escape(project.description)}" if project.description else ""
        projects_html.append(
            f'<li><a href="{escape(project.url, quote=True)}">{escape(project.title)}</a> '
            f'({project_date(project)}){description}</li>'
        )
    links = "\n".join(projects_html)

    def section(heading, rows):
        items = "\n".join(f"<li><strong>{escape(label)}</strong> — {escape(description)}</li>"
                          for label, description in rows)
        return f"<h3>{escape(heading)}</h3>\n<ul>\n{items}\n</ul>\n"

    profile_text = (
        '<details>\n<summary>Read the profile as text</summary>\n'
        f'<p><strong>Geek Powered — {escape(TAGLINE)}</strong> {escape(INTRO)}.</p>\n'
        + section("What we build", ((label, " ".join(lines)) for label, lines, _ in STACK))
        + section("Engineering stack", ((label, " · ".join(tools)) for label, _, tools in STACK))
        + '</details>\n\n'
    )
    practices = (
        '<details>\n<summary>Practices and standards</summary>\n'
        + section("Security", SECURITY)
        + section("Reliability", RELIABILITY)
        + f'<p>{escape(ASSURANCE_NOTE)}</p>\n'
        + section("Standards & interoperability", ((label, ", ".join(items)) for label, items in STANDARDS))
        + f'<p>{escape(STANDARDS_NOTE)}</p>\n</details>\n\n'
    )
    # Open on the local newspaper case study when it is still in the
    # feed. The complete link list above stays in publication order.
    lead = "https://geekpowered.com/preserving-local-journalism-online-for-a-new-generation/"
    showcase.sort(key=lambda project: project.url != lead)
    headlines_path = root / HEADLINES
    headlines = json.loads(headlines_path.read_text(encoding="utf-8")) if headlines_path.exists() else {}
    showcase = [replace(project, title=headlines.get(project.url, project.title))
                for project in showcase]

    # GitHub's organization sidebar appears at 768px, narrowing the column
    # again. Use a middle layout there as well as on large phones.
    assets = readme.parent / "assets"
    images = {}
    for suffix, width in zip(("", "-tablet", "-mobile", "-narrow"), WIDTHS):
        svg = render(showcase, width)
        ET.fromstring(svg)
        version = sha256(svg.encode("utf-8")).hexdigest()[:16]
        images[assets / f"profile{suffix}-{version}.svg"] = svg
    desktop, tablet, mobile, narrow = (path.name for path in images)
    link = ('<picture>\n'
            f'  <source media="(max-width: 359px)" srcset="assets/{narrow}">\n'
            f'  <source media="(max-width: 480px)" srcset="assets/{mobile}">\n'
            f'  <source media="(max-width: 1000px)" srcset="assets/{tablet}">\n'
            f'  <img src="assets/{desktop}" width="100%" alt="{alt}">\n'
            '</picture>\n\n'
            f'<p><a href="{CONTACT_URL}">Contact</a> · <a href="{COMPANY_URL}">About</a> · '
            f'<a href="{PORTFOLIO_URL}">Portfolio</a></p>\n\n'
            + '<details>\n<summary>Browse individual projects</summary>\n<ul>\n'
            + links + '\n</ul>\n</details>\n\n' + practices + profile_text.rstrip())
    new = old[:old.index(START)+len(START)] + "\n" + link + "\n" + old[old.index(END):]
    return {**images,
            root / SNAPSHOT: snapshot_text(projects), readme: new}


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
