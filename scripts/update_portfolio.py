"""Update the public profile from the company's portfolio-only WordPress RSS feed."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
from html import escape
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
        projects.append(Project(title, url, date))
    if not projects:
        raise ValueError("The portfolio feed has no published projects")
    return max(projects, key=lambda item: (item.published, item.url))


def fetch() -> bytes:
    request = Request(FEED, headers={"User-Agent": "GeekPowered-Profile/1.0",
                                    "Accept": "application/rss+xml, application/xml, text/xml"})
    with build_opener(SameSiteRedirect()).open(request, timeout=25) as response:
        raw = response.read(MAX_BYTES + 1)
    return raw


def render(project: Project) -> str:
    # A bounded, monospace title keeps the card readable even with longer posts.
    lines = textwrap.wrap(project.title, width=38, max_lines=4, placeholder="…")
    title = "\n".join(
        f'  <text x="30" y="{77 + i*29}" font-family="monospace" font-size="23" font-weight="700" fill="#f5f5f5">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    published = f"{project.published.strftime('%B')} {project.published.day}, {project.published.year}"
    height = 126 + len(lines)*29
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{height}" viewBox="0 0 640 {height}" role="img" aria-labelledby="title">
  <title id="title">{escape(project.title)} — {published}</title>
  <rect x="1" y="1" width="638" height="{height-2}" rx="12" fill="#202328" stroke="#45484d"/>
  <rect x="1" y="1" width="5" height="{height-2}" rx="2.5" fill="#f05423"/>
  <text x="30" y="35" font-family="Arial, sans-serif" font-size="13" font-weight="700" letter-spacing="1.3" fill="#d0d0d0">PROJECT PORTFOLIO</text>
{title}
  <text x="30" y="{height-28}" font-family="Arial, sans-serif" font-size="15" fill="#d0d0d0">{published}</text>
  <text x="610" y="{height-28}" text-anchor="end" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#ff895f">Read case study →</text>
</svg>
'''


def update(project: Project, root: Path = ROOT) -> bool:
    readme = root / "profile/README.md"
    card = root / "profile/assets/latest-project.svg"
    old = readme.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise ValueError("README must contain one ordered portfolio marker pair")
    link = (f'<p align="center"><a href="{escape(project.url, quote=True)}">'
            f'<img src="assets/latest-project.svg" width="100%" alt="{escape(project.title, quote=True)}">'
            '</a></p>')
    new = old[:old.index(START)+len(START)] + "\n" + link + "\n" + old[old.index(END):]
    svg = render(project)
    ET.fromstring(svg)  # validate before touching either generated file
    changed = new != old or not card.exists() or card.read_text(encoding="utf-8") != svg
    if changed:
        card.write_text(svg, encoding="utf-8")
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
