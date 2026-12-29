"""Update the public profile from the company's portfolio-only WordPress RSS feed."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import textwrap
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
import xml.etree.ElementTree as ET

if __package__:
    from .build_profile_assets import profile_description, CONTACT_URL, COMPANY_URL, PORTFOLIO_URL, FEATURES, PRINCIPLES, STACK, SECURITY, RELIABILITY, STANDARDS, STANDARDS_NOTE, INTRO, TAGLINE
    from .portfolio_svg import render
else:
    from build_profile_assets import profile_description, CONTACT_URL, COMPANY_URL, PORTFOLIO_URL, FEATURES, PRINCIPLES, STACK, SECURITY, RELIABILITY, STANDARDS, STANDARDS_NOTE, INTRO, TAGLINE
    from portfolio_svg import render

ROOT = Path(__file__).resolve().parents[1]
FEED = "https://geekpowered.com/category/portfolio-projects/feed/"
MAX_BYTES = 2_000_000
SNAPSHOT = Path("assets-source/portfolio.json")
START, END = "<!-- PORTFOLIO:START -->", "<!-- PORTFOLIO:END -->"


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
    xml = raw.decode("utf-8-sig")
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
    card = root / "profile/assets/profile.svg"
    mobile_card = root / "profile/assets/profile-mobile.svg"
    old = readme.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise ValueError("README must contain one ordered portfolio marker pair")
    alt = escape(profile_description([p.title for p in projects]), quote=True)
    links = "\n".join(f'<li><a href="{escape(p.url, quote=True)}">{escape(p.title)}</a>' + f' <small>({p.published.strftime("%B")} {p.published.day}, {p.published.year})</small>' + (f' — {escape(p.description)}' if p.description else "") + "</li>" for p in projects)
    capabilities = "\n".join(f"<li><strong>{escape(title)}</strong> — {escape(' '.join(lines))} ({escape(tools)})</li>" for title, lines, tools in FEATURES)
    technologies = "\n".join(
        f"<li><strong>{escape(name)}</strong> — {escape(' — '.join(items))}</li>"
        for name,items in STACK
    )
    def principle_list(pillars):
        return "\n".join(f"<li><strong>{escape(label)}</strong> — {escape(' '.join(lines))}</li>"
                         for label,lines in pillars)
    standards = "\n".join(f"<li><strong>{escape(label)}</strong> — {escape(', '.join(items))}</li>"
                          for label,items in STANDARDS)
    principles = "\n".join(f"<li><strong>{escape(label)}</strong> — {escape(detail)}</li>" for label, detail in PRINCIPLES)
    profile_text = ('<details>\n<summary>Read the profile as text</summary>\n'
                    f'<p><strong>Geek Powered — {escape(TAGLINE)}</strong> {escape(INTRO)}</p>\n'
                    f'<p><strong>What we build</strong></p>\n<ul>\n{capabilities}\n</ul>\n'
                    f'<p><strong>Engineering stack</strong></p>\n<ul>\n{technologies}\n</ul>\n'
                    f'<p><strong>Engineering principles</strong></p>\n<ul>\n{principles}\n</ul>\n'
                    '<p>These are project-specific engineering priorities, not universal controls.</p>\n'
                    f'<p><strong>Security</strong></p>\n<ul>\n{principle_list(SECURITY)}\n</ul>\n'
                    f'<p><strong>Reliability</strong></p>\n<ul>\n{principle_list(RELIABILITY)}\n</ul>\n'
                    f'<p><strong>Standards &amp; interoperability</strong></p>\n<ul>\n{standards}\n</ul>\n'
                    f'<p>{escape(STANDARDS_NOTE)}</p>\n</details>\n\n')
    link = ('<picture>\n'
            '  <source media="(max-width: 600px)" srcset="assets/profile-mobile.svg">\n'
            f'  <img src="assets/profile.svg" width="100%" alt="{alt}">\n'
            '</picture>\n\n'
            f'<p align="left"><strong><a href="{CONTACT_URL}">Contact Us</a> · <a href="{COMPANY_URL}">Who We Are</a> · <a href="{PORTFOLIO_URL}">Portfolio</a></strong></p>\n\n'
            + profile_text + '<details>\n<summary>Browse individual projects</summary>\n<ul>\n'
            + links + '\n</ul>\n</details>')
    new = old[:old.index(START)+len(START)] + "\n" + link + "\n" + old[old.index(END):]
    svg, mobile_svg = render(projects), render(projects, mobile=True)
    ET.fromstring(svg)
    ET.fromstring(mobile_svg)
    return {readme: new, card: svg, mobile_card: mobile_svg,
            root / SNAPSHOT: snapshot_text(projects)}


def update(projects: list[Project], root: Path = ROOT, *, check: bool = False) -> bool:
    """Return whether output differs; in check mode, never write anything."""
    outputs = build_outputs(projects, root)
    changed = {path: content for path, content in outputs.items()
               if not path.exists() or path.read_text(encoding="utf-8") != content}
    if not check:
        for path, content in changed.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    return bool(changed)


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
