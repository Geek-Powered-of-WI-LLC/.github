"""Update the public profile from the company's portfolio-only WordPress RSS feed."""
from __future__ import annotations

import argparse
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

ROOT = Path(__file__).resolve().parents[1]
FEED = "https://geekpowered.com/category/portfolio-projects/feed/"
MAX_BYTES = 2_000_000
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


def parse_feed(raw: bytes) -> Project:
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
    return max(projects, key=lambda item: (item.published, item.url))


def fetch() -> bytes:
    request = Request(FEED, headers={"User-Agent": "GeekPowered-Profile/1.0",
                                    "Accept": "application/rss+xml, application/xml, text/xml"})
    with build_opener(SameSiteRedirect()).open(request, timeout=25) as response:
        raw = response.read(MAX_BYTES + 1)
    return raw


def render(project: Project, mobile: bool = False) -> str:
    width = 480 if mobile else 960
    title_size = 23 if mobile else 25
    title_lines = textwrap.wrap(project.title, width=30 if mobile else 64,
                                max_lines=3 if mobile else 2, placeholder="…")
    summary_lines = textwrap.wrap(project.description, width=45 if mobile else 100,
                                  max_lines=4 if mobile else 2, placeholder="…")
    pub = f"{project.published.strftime('%B')} {project.published.day}, {project.published.year}"
    y = 57
    lines = []
    for line in title_lines:
        lines.append(f'<text x="24" y="{y}" font-family="Arial,sans-serif" font-weight="700" font-size="{title_size}" fill="#f5f5f5">{escape(line)}</text>')
        y += 29
    if summary_lines:
        y += 2
        for line in summary_lines:
            lines.append(f'<text x="24" y="{y}" font-family="Arial,sans-serif" font-size="18" fill="#c8cbd1">{escape(line)}</text>')
            y += 23
    height = y + 41
    content = "\n  ".join(lines)
    label = f"{project.title} — {project.description} — {pub}" if project.description else f"{project.title} — {pub}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
  <title id="title">{escape(label)}</title>
  <rect x="1" y="1" width="{width-2}" height="{height-2}" rx="10" fill="#202328" stroke="#45484d"/>
  <path d="M2 20Q2 2 20 2H73" stroke="#f05423" stroke-width="3" fill="none"/>
  <text x="24" y="27" font-family="Arial,sans-serif" font-size="14" font-weight="700" fill="#c8cbd1">{pub}</text>
  {content}
  <path d="M24 {height-46}H{width-24}" stroke="#45484d"/>
  <text x="{width-24}" y="{height-20}" text-anchor="end" font-family="Arial,sans-serif" font-size="16" font-weight="700" fill="#ff895f">Read project →</text>
</svg>
"""


def update(project: Project, root: Path = ROOT) -> bool:
    readme = root / "profile/README.md"
    card = root / "profile/assets/latest-project.svg"
    mobile_card = root / "profile/assets/latest-project-mobile.svg"
    old = readme.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise ValueError("README must contain one ordered portfolio marker pair")
    alt = escape(project.title + (": " + project.description if project.description else ""), quote=True)
    link = (f'<a href="{escape(project.url, quote=True)}"><picture>\n'
            '  <source media="(max-width: 600px)" srcset="assets/latest-project-mobile.svg">\n'
            f'  <img src="assets/latest-project.svg" width="100%" alt="{alt}">\n'
            '</picture></a>')
    new = old[:old.index(START)+len(START)] + "\n" + link + "\n" + old[old.index(END):]
    svg, mobile_svg = render(project), render(project, mobile=True)
    ET.fromstring(svg)
    ET.fromstring(mobile_svg)
    changed = (new != old or not card.exists() or card.read_text(encoding="utf-8") != svg
               or not mobile_card.exists() or mobile_card.read_text(encoding="utf-8") != mobile_svg)
    if changed:
        card.write_text(svg, encoding="utf-8")
        mobile_card.write_text(mobile_svg, encoding="utf-8")
        readme.write_text(new, encoding="utf-8")
    return changed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", type=Path, help="Use local RSS for offline development; never used in CI.")
    args = parser.parse_args()
    project = parse_feed(args.fixture.read_bytes() if args.fixture else fetch())
    print("Updated portfolio card" if update(project) else "Portfolio card unchanged")


if __name__ == "__main__":
    main()
