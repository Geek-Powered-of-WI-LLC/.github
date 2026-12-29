"""Static sections of the unified, self-contained organization profile."""
import base64
from functools import lru_cache
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "profile/assets"
ICONS = json.loads((ROOT / "assets-source/technologies.json").read_text())
LOGO = base64.b64encode((ASSETS / "logo.png").read_bytes()).decode()
INK, MUTED, DETAIL = "#f5f4f2", "#c6c9cf", "#aab0ba"
ORANGE, BG, RULE = "#f05423", "#181a1e", "#32363d"
DESKTOP_WIDTH, MOBILE_WIDTH = 720, 420
DESKTOP_MARGIN, MOBILE_MARGIN = 32, 24
TILE_STEP = 130
TYPE = {
    "tagline": (33, 32), "section": (26, 27), "capability": (22, 24),
    "body": (20, 23), "metadata": (18, 19), "project": (25, 25),
}

TAGLINE_LINES = ("Build. Host.", "Secure. Automate.")
TAGLINE = " ".join(TAGLINE_LINES)
INTRO = "Software, AI & managed hosting."
CONTACT_URL = "https://geekpowered.com/consultation/"
COMPANY_URL = "https://geekpowered.com/"
PORTFOLIO_URL = "https://geekpowered.com/portfolio/"
PROFILE_ALT = "Geek Powered. Build. Host. Secure. Automate. Read the profile and browse individual projects below."

# Both image layouts and the accessible README use this copy.
FEATURES = (
    ("AI & agent engineering", "Agent workflows and automation", "Python · MCP"),
    ("Software engineering", "Custom applications and websites", "PHP · Vue"),
    ("Infrastructure", "Hosting, networks, and managed IT", "Linux · Proxmox"),
    ("Data & integrations", "Data pipelines and API integrations", "SQL · REST APIs"),
)
PRINCIPLES = (
    ("Security & reliability", "Limit access and test recovery."),
    ("Accessibility & interoperability", "Keyboard access, open protocols."),
)


def font(role, mobile=False):
    return TYPE[role][int(mobile)]


def inset(mobile=False):
    return MOBILE_MARGIN if mobile else DESKTOP_MARGIN


def text(x, y, content, size, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(content)}</text>')


@lru_cache(maxsize=1)
def tile_definitions():
    return "".join(
        f'<g id="tile-{icon["slug"]}"><rect width="116" height="57" rx="7" fill="#23272d" stroke="#383d44"/>'
        f'<g transform="translate(46 7) scale({24 / icon.get("viewBoxSize", 24)})">'
        f'<path d="{icon["path"]}" fill="#9ea6b2"/></g>'
        + text(58, 46, icon["label"], 13, MUTED, anchor="middle")
        + "</g>"
        for icon in ICONS
    )


@lru_cache(maxsize=2)
def header(mobile=False):
    width = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    mid = width / 2
    logo_width = 202 if mobile else 214
    logo_height = logo_width * 315 / 500
    span = TILE_STEP * len(ICONS)
    stream = "".join(
        f'<use xlink:href="#tile-{icon["slug"]}" x="{index * TILE_STEP}"/>'
        for index, icon in enumerate(ICONS)
    )
    # The moving band stays continuous at the center. Its soft dip in opacity
    # keeps the foreground legible while some tile detail remains visible.
    definitions = f"""{tile_definitions()}
<linearGradient id="tile-fade">
  <stop stop-color="#000"/><stop offset=".12" stop-color="#fff"/>
  <stop offset=".26" stop-color="#fff"/><stop offset=".50" stop-color="#505050"/>
  <stop offset=".74" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/>
  <stop offset="1" stop-color="#000"/>
</linearGradient>
<mask id="tile-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="58">
  <rect width="{width}" height="58" fill="url(#tile-fade)"/>
</mask>
<g id="tile-strip">{stream}</g>
<style>
@keyframes stream{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}}}
.flow{{animation:stream {len(ICONS) * 2.2}s linear infinite}}
@media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}
</style>"""
    band = (f'<g transform="translate(0 56)" mask="url(#tile-mask)" opacity=".54">'
            f'<g class="flow"><use xlink:href="#tile-strip"/><use xlink:href="#tile-strip" x="{span}"/></g></g>')
    body = band + (f'<image id="brand-lockup" x="{mid - logo_width / 2}" y="10" width="{logo_width}" '
                   f'height="{logo_height}" xlink:href="data:image/png;base64,{LOGO}"/>')
    if mobile:
        for line, content in enumerate(TAGLINE_LINES):
            body += text(mid, 161 + line * 38, content, font("tagline", mobile), weight=700, anchor="middle")
        intro_y = 228
    else:
        body += text(mid, 170, TAGLINE, font("tagline"), weight=700, anchor="middle")
        intro_y = 199
    body += text(mid, intro_y, INTRO, font("body", mobile), MUTED, anchor="middle")
    return (246 if mobile else 215), body, definitions


def heading(title, mobile=False):
    return text(inset(mobile), 29, title, font("section", mobile), weight=600)


@lru_cache(maxsize=2)
def capabilities(mobile=False):
    body = [heading("What we build", mobile)]
    column_step = (DESKTOP_WIDTH - 2 * DESKTOP_MARGIN + 28) / 2
    for index, (title, description, tools) in enumerate(FEATURES):
        x = MOBILE_MARGIN if mobile else DESKTOP_MARGIN + (index % 2) * column_step
        y = 68 + (index if mobile else index // 2) * (81 if mobile else 85)
        body.append(
            f'<g id="capability-{index}">'
            + text(x, y, title, font("capability", mobile), weight=600)
            + text(x, y + 26, description, font("body", mobile), MUTED)
            + text(x, y + 49, tools, font("metadata", mobile), DETAIL)
            + "</g>"
        )
    return (380 if mobile else 211), "".join(body)


@lru_cache(maxsize=2)
def principles(mobile=False):
    body = [heading("Engineering principles", mobile)]
    for index, (label, description) in enumerate(PRINCIPLES):
        y = 66 + index * 61
        body.append(text(inset(mobile), y, label, font("capability", mobile), weight=600))
        body.append(text(inset(mobile), y + 26, description, font("body", mobile), MUTED))
    return 170, "".join(body)


def compose(portfolio_svg, portfolio_height, mobile=False):
    width = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    header_height, banner, definitions = header(mobile)
    sections = [(header_height, banner), capabilities(mobile), principles(mobile),
                (portfolio_height, portfolio_svg)]
    blocks = []
    height = 0
    for section_height, content in sections:
        blocks.append(f'<g transform="translate(0 {height})">{content}</g>')
        height += section_height
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
<title id="title">{escape(PROFILE_ALT)}</title>
<defs>{definitions}<clipPath id="frame"><rect width="{width}" height="{height}" rx="10"/></clipPath></defs>
<g clip-path="url(#frame)">
  <rect width="{width}" height="{height}" fill="{BG}"/>
  <path d="M2.5 0V{height}" stroke="{ORANGE}" stroke-width="5"/>
  {"".join(blocks)}
</g>
</svg>
"""
