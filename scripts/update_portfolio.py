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


def render(projects: list[Project], mobile: bool = False) -> str:
    if not projects:
        raise ValueError("No portfolio projects to render")
    w, h = (480, 342) if mobile else (960, 290)
    ns = "http://www.w3.org/2000/svg"
    def text(x, y, value, size, color="#f5f3ef", weight=500, anchor="start"):
        return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(value)}</text>'
    slides = []
    for index, project in enumerate(projects):
        # Character bounds deliberately leave room for proportional text.
        title_lines = textwrap.wrap(project.title, width=29 if mobile else 48,
                                    max_lines=3 if mobile else 2, placeholder="…")
        summary_lines = textwrap.wrap(project.description, width=44 if mobile else 82,
                                      max_lines=4 if mobile else 3, placeholder="…")
        pub = f"{project.published.strftime('%B')} {project.published.day}, {project.published.year}"
        slide = f'<g transform="translate({index*w} 0)">'
        slide += text(25, 108, pub, 16, "#ff885f", 700)
        y = 140
        for line in title_lines:
            slide += text(25, y, line, 24 if mobile else 29, weight=700)
            y += 27 if mobile else 33
        y += 7
        for line in summary_lines:
            slide += text(25, y, line, 17 if mobile else 19, "#bbc1c9")
            y += 21
        # Slide position displays even in a viewer that does not animate.
        for n in range(len(projects)) if len(projects) <= 12 else ():
            slide += f'<circle cx="{25+n*10}" cy="{h-22}" r="3" fill="{"#f05423" if n==index else "#5c6169"}"/>'
        slide += text(w-25, h-16, f"{index+1:02d} / {len(projects):02d}   View portfolio →", 15, "#ff885f", 700, "end")
        slides.append(slide+"</g>")
    # Duplicate the first slide after the last for a seamless loop. Each slide
    # holds for 5.4s and transitions for .6s. No scripts or remote references.
    count = len(projects)
    keyframes = []
    for n in range(count):
        start, hold = n/count*100, (n+.9)/count*100
        keyframes.append(f"{start:.5f}%,{hold:.5f}%{{transform:translateX(-{n*w}px)}}")
    keyframes.append(f"100%{{transform:translateX(-{count*w}px)}}")
    css = ("@keyframes portfolio{" + "".join(keyframes) + "} "
           f".track{{animation:portfolio {count*6}s ease-in-out infinite}} "
           "@media(prefers-reduced-motion:reduce){.track{animation:none}}") if count > 1 else ""
    body = "".join(slides)
    if count > 1:
        body += f'<g transform="translate({count*w} 0)">{slides[0]}</g>'
    return f"""<svg xmlns="{ns}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">Portfolio — {escape("; ".join(p.title for p in projects))}</title>
<defs><clipPath id="clip"><rect x="0" y="91" width="{w}" height="{h-91}" rx="12"/></clipPath><style>{css}</style></defs>
<rect width="{w}" height="{h}" rx="12" fill="#181a1e"/>
<rect x="24" y="26" width="5" height="34" rx="2" fill="#f05423"/>
{text(41,53,"Portfolio",29 if mobile else 34,weight=700)}
{text(25,80,"Projects we’ve delivered.",16 if mobile else 19,"#bbc1c9")}
<path d="M25 92H{w-25}" stroke="#3d4148"/>
<g clip-path="url(#clip)"><g class="track">{body}</g></g>
</svg>
"""


def update(projects: list[Project], root: Path = ROOT) -> bool:
    readme = root / "profile/README.md"
    card = root / "profile/assets/latest-project.svg"
    mobile_card = root / "profile/assets/latest-project-mobile.svg"
    old = readme.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise ValueError("README must contain one ordered portfolio marker pair")
    alt = escape("Portfolio showcase: " + "; ".join(p.title for p in projects), quote=True)
    links = "\n".join(f'<li><a href="{escape(p.url, quote=True)}">{escape(p.title)}</a>' + (f' — {escape(p.description)}' if p.description else "") + "</li>" for p in projects)
    link = (f'<a href="https://geekpowered.com/portfolio/"><picture>\n'
            '  <source media="(max-width: 600px)" srcset="assets/latest-project-mobile.svg">\n'
            f'  <img src="assets/latest-project.svg" width="100%" alt="{alt}">\n'
            '</picture></a>\n\n'
            '<details>\n<summary>Browse individual projects</summary>\n<ul>\n'
            + links + '\n</ul>\n</details>')
    new = old[:old.index(START)+len(START)] + "\n" + link + "\n" + old[old.index(END):]
    svg, mobile_svg = render(projects), render(projects, mobile=True)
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
    projects = parse_feed(args.fixture.read_bytes() if args.fixture else fetch())
    print("Updated portfolio card" if update(projects) else "Portfolio card unchanged")


if __name__ == "__main__":
    main()
