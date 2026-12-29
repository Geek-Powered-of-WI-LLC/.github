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

if __package__:
    from .build_profile_assets import compose, ORANGE
else:
    from build_profile_assets import compose, ORANGE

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
    w, h = (480, 306) if mobile else (960, 265)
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
        slide = f'<g transform="translate({-index*w} 0)">'
        slide += text(32, 84, pub, 16, "#bbc1c9", 600)
        y = 115
        for line in title_lines:
            slide += text(32, y, line, 24 if mobile else 29, weight=700)
            y += 26 if mobile else 31
        y += 4
        for line in summary_lines:
            slide += text(32, y, line, 17 if mobile else 19, "#bbc1c9")
            y += 20
        # An ordinal progress bar, not dots that resemble interactive controls.
        barw=126 if mobile else 168
        slide += f'<rect x="32" y="{h-24}" width="{barw}" height="3" rx="1.5" fill="#393e45"/><rect x="32" y="{h-24}" width="{barw*(index+1)/len(projects)}" height="3" rx="1.5" fill="{ORANGE}"/>'
        slide += text(w-32, h-17, f"Project {index+1:02d} of {len(projects):02d}", 15, "#bbc1c9", 600, "end")
        slides.append(slide+"</g>")
    # Place slides to the left of the first, then move the track positively.
    # Duplicate the first at the leftmost end for a seamless loop. Each slide
    # holds for 5.4s and transitions for .6s. No scripts or remote references.
    count = len(projects)
    keyframes = []
    for n in range(count):
        start, hold = n/count*100, (n+.9)/count*100
        keyframes.append(f"{start:.5f}%,{hold:.5f}%{{transform:translateX({n*w}px)}}")
    keyframes.append(f"100%{{transform:translateX({count*w}px)}}")
    css = ("@keyframes portfolio{" + "".join(keyframes) + "} "
           f".track{{animation:portfolio {count*6}s ease-in-out infinite}} "
           "@media(prefers-reduced-motion:reduce){.track{animation:none}}") if count > 1 else ""
    body = "".join(slides)
    if count > 1:
        body += f'<g transform="translate({-count*w} 0)">{slides[0]}</g>'
    portfolio = f"""<defs><clipPath id="portfolio-clip"><rect x="5" y="62" width="{w-5}" height="{h-62}"/></clipPath><style>{css}</style></defs>
{text(32,48,"Portfolio",30 if mobile else 34,weight=700)}

<g clip-path="url(#portfolio-clip)"><g class="track">{body}</g></g>"""
    return compose(portfolio, h, [p.title for p in projects], mobile)



def update(projects: list[Project], root: Path = ROOT) -> bool:
    readme = root / "profile/README.md"
    card = root / "profile/assets/profile.svg"
    mobile_card = root / "profile/assets/profile-mobile.svg"
    old = readme.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise ValueError("README must contain one ordered portfolio marker pair")
    alt = escape("Geek Powered — Build. Host. Secure. Automate. What we build: software and web, infrastructure and hosting, automation, managed IT and support. Security and reliability: network and firewall hardening, backup solutions and disaster recovery. Core technologies: Linux, Proxmox, WordPress, PHP, JavaScript / Vue, GitHub Actions. Portfolio: " + "; ".join(p.title for p in projects) + ". Start a conversation: info@geekpowered.com.", quote=True)
    links = "\n".join(f'<li><a href="{escape(p.url, quote=True)}">{escape(p.title)}</a>' + (f' — {escape(p.description)}' if p.description else "") + "</li>" for p in projects)
    link = ('<picture>\n'
            '  <source media="(max-width: 600px)" srcset="assets/profile-mobile.svg">\n'
            f'  <img src="assets/profile.svg" width="100%" alt="{alt}">\n'
            '</picture>\n\n'
            '<p align="center"><strong><a href="mailto:info@geekpowered.com">Start a conversation →</a></strong><br><a href="https://geekpowered.com/">Company website</a> · <a href="https://geekpowered.com/portfolio/">Portfolio</a></p>\n\n'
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
