"""Compose the organization profile at GitHub's actual column widths."""
import base64
from dataclasses import dataclass
from functools import lru_cache
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets-source"
ICONS = json.loads((SOURCE / "technologies.json").read_text())
LOGO = base64.b64encode((ROOT / "profile/assets/logo.png").read_bytes()).decode()
FACE = base64.b64encode((SOURCE / "adwaita-latin.woff2").read_bytes()).decode()
INK, MUTED, DETAIL = "#f4f5f7", "#c5c8ce", "#a6adb9"
ORANGE, BG, RULE = "#ff723d", "#16181c", "#353940"
TAGLINE_LINES = ("Build. Host.", "Secure. Automate.")
TAGLINE = " ".join(TAGLINE_LINES)
INTRO_LINES = ("We’re developers and sysadmins.", "We write code and run servers.")
INTRO = " ".join(INTRO_LINES)
CONTACT_URL = "https://geekpowered.com/consultation/"
COMPANY_URL = "https://geekpowered.com/"
PORTFOLIO_URL = "https://geekpowered.com/portfolio/"
PROFILE_ALT = "Geek Powered. Build. Host. Secure. Automate. Read the profile and browse individual projects below."

FEATURES = (
    ("AI agents", "Tool integrations and automation", "Python · MCP"),
    ("Software", "Web apps and publishing tools", "PHP · Vue · Go"),
    ("Infrastructure", "Managed hosting and networks", "Linux · Proxmox"),
    ("Integrations", "Catalog and inventory sync", "SQL · REST APIs"),
)
PRINCIPLES = (
    ("Security & reliability", "We test backups by restoring them."),
    ("Accessibility & standards", "Keyboard access and open APIs."),
)


@dataclass(frozen=True)
class Layout:
    width: int
    margin: int
    columns: int
    logo: int
    headline: int
    heading: int
    label: int
    body: int
    small: int
    project: int
    step: int


LAYOUTS = {
    "desktop": Layout(800, 34, 2, 192, 36, 23, 18, 16, 14, 22, 110),
    "compact": Layout(616, 24, 2, 160, 29, 20, 17, 15, 14, 21, 89),
    "tablet": Layout(444, 21, 1, 145, 23, 20, 17, 15, 14, 20, 67),
    "mobile": Layout(300, 15, 1, 122, 23, 18, 16, 14, 13, 18, 53),
    "narrow": Layout(244, 12, 1, 110, 21, 17, 15, 13, 12, 16, 44),
}
# The overview sidebar appears at 768px and narrows the README again.
SOURCES = [(359, "narrow"), (450, "mobile"), (699, "tablet"),
           (767, "compact"), (924, "tablet"), (1100, "compact")]


def text(x, y, content, size, color=INK, weight=400, anchor="start", mono=False):
    style = ' class="mono"' if mono else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}"{style} '
            f'text-anchor="{anchor}" fill="{color}">{escape(content)}</text>')


def group(y, body):
    return f'<g transform="translate(0 {y})">{body}</g>'


def rect(x, y, w, h, color, attrs=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {attrs}/>'


@lru_cache(maxsize=5)
def header(layout):
    width = layout.width
    mid = width / 2
    phone = width <= 300
    logo_w = layout.logo
    top = 16 if phone else 22
    # The ribbon aligns with the glasses. The fade fully clears the face;
    # the same moving marks emerge on the far side in their own colors.
    step, size = layout.step, 20 if phone else 24
    span = step * len(ICONS)
    tiles, marks = [], []
    # Keep recognizable tools at rest when motion is turned off.
    order = ("wordpress", "python", "docker", "vuedotjs", "githubactions", "nginx")
    lookup = {item["slug"]: item for item in ICONS}
    ordered = [lookup[key] for key in order] + [item for item in ICONS if item["slug"] not in order]
    ordered = ordered[4:] + ordered[:4]
    for icon in ordered:
        slug = icon["slug"]
        side = size * (1.17 if slug in ("go", "docker", "php", "n8n") else 1)
        x, y = (step - side) / 2, (size * 1.2 - side) / 2
        marks.append(f'<g id="tile-{slug}"><path transform="translate({x:g} {y:g}) '
                     f'scale({side / icon.get("viewBoxSize", 24)})" d="{icon["path"]}"/></g>')
        tint = {"flask":"#ebedef", "php":"#9c9ed3", "python":"#58a6dc",
                "css":"#a984e7", "wordpress":"#55afdd", "woocommerce":"#bb8adf"}.get(slug, "#"+icon["color"])
        frame = ""
        if width > 456:
            label = {"githubactions": "Actions", "woocommerce": "Woo"}.get(slug, icon["label"])
            frame = (rect(5, -9, step-10, 61, "#1c1f24", 'rx="4" stroke="#2b2f35"') +
                     text(step/2, 42, label, 12 if width <= 616 else 13, MUTED, anchor="middle"))
        tiles.append((frame, slug, tint))

    gap = logo_w * .265 / width
    feather = step * .39 / width
    stops = [(0,0), (.018,0), (feather*1.52,1), (.5-gap-feather,1), (.5-gap,0),
             (.5+gap,0), (.5+gap+feather,1), (1-feather*1.52,1), (.982,0), (1,0)]
    gradient = "".join(f'<stop offset="{o:.4f}" stop-color="{"white" if a else "black"}"/>' for o,a in stops)
    mask_height = 65 if width > 456 else size*1.2 + 2

    def strip(colored):
        return "".join(f'<g transform="translate({j*step} {11 if width>456 else 0})">{frame}'
                       f'<use xlink:href="#tile-{slug}" fill="{tint if colored else "#a6aeb9"}"/></g>'
                       for j,(frame, slug, tint) in enumerate(tiles))

    definitions = f"""
{''.join(marks)}
<linearGradient id="tile-fade">{gradient}</linearGradient>
<mask id="tile-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="{mask_height}">
  {rect(0, 0, width, mask_height, 'url(#tile-fade)')}
</mask>
<clipPath id="input">{rect(0,0,mid,mask_height,'white')}</clipPath>
<clipPath id="output">{rect(mid,0,mid,mask_height,'white')}</clipPath>
<g id="tile-strip">{strip(True)}</g>
<g id="ribbon"><use xlink:href="#tile-strip"/><use xlink:href="#tile-strip" x="{span}"/></g>
<style>

@keyframes stream{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}}}
.flow{{animation:stream {len(ICONS)*3.5}s linear infinite}}
@media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}
</style>"""
    # Apply a neutral tint to the input only, without an SVG raster filter.
    definitions += (f'<g id="neutral">{strip(False)}</g><g id="input-band"><use xlink:href="#neutral"/>'
                    f'<use xlink:href="#neutral" x="{-span}"/><use xlink:href="#neutral" x="{span}"/></g>')
    band_y = top + logo_w * .303 - mask_height / 2 - (7 if width>456 else 0)
    offset = round(mid - step*.5)
    band = (f'<g transform="translate(0 {band_y:g})" mask="url(#tile-mask)">'
            f'<g clip-path="url(#input)" opacity=".75"><g class="flow"><use xlink:href="#input-band" x="{offset}"/></g></g>'
            f'<g clip-path="url(#output)" opacity=".94"><g class="flow"><use xlink:href="#ribbon" x="{offset}"/></g></g></g>')
    body = band + (f'<image id="brand-lockup" x="{mid-logo_w/2}" y="{top}" width="{logo_w}" '
                   f'height="{logo_w*.63:g}" xlink:href="data:image/png;base64,{LOGO}"/>')
    y = round(top+logo_w*.63) + layout.headline + (3 if phone else 9)
    for index, line in enumerate(TAGLINE_LINES if phone else (TAGLINE,)):
        if index:
            y += layout.headline + 3
        body += text(mid, y, line, layout.headline, weight=660, anchor="middle")
    intro = INTRO_LINES if width <= 456 else (INTRO,)
    y += layout.body + 13
    for line in intro:
        body += text(mid, y, line, layout.body, MUTED, anchor="middle")
        y += layout.body + 5
    return y + (7 if phone else 14), body, definitions


def heading(title, layout):
    return text(layout.margin, layout.heading, title, layout.heading, weight=660)


def section(layout, principles=False):
    rows = PRINCIPLES if principles else FEATURES
    label = "Engineering principles" if principles else "What we build"
    m, w = layout.margin, layout.width
    two = layout.columns == 2
    phone = w <= 300
    gap = 30 if two else 0
    col_width = (w - 2*m - gap) / layout.columns
    y = layout.heading + (12 if phone else 16)
    body = heading(label, layout) + rect(m, y, w - m*2, 1, RULE)
    start = y + layout.label + (13 if phone else 18)
    pitch = layout.label + layout.body + (23 if phone else 30)
    if not principles and two:
        pitch += layout.small + 8
    for i, (name, desc, *tools) in enumerate(rows):
        x = m + (i % layout.columns)*(col_width+gap)
        baseline = start + (i//layout.columns)*pitch
        d = baseline + layout.body + 7
        if not principles:
            body += f'<g id="capability-{i}">'
        body += text(x, baseline, name, layout.label, weight=610)
        body += text(x, d, desc, layout.body, MUTED)
        if tools:
            if not two:
                body += text(w-m, baseline, tools[0], layout.small, DETAIL, anchor="end", mono=True)
            else:
                body += text(x, d+layout.small+7, tools[0], layout.small, DETAIL, mono=True)
            body += '</g>'
    last = d + (layout.small+7 if not principles and two else 0)
    return last + (30 if phone else 37), body


def compose(portfolio, portfolio_height, layout):
    top, banner, definitions = header(layout)
    sections = [(top, banner), section(layout), section(layout, principles=True),
                (portfolio_height, portfolio)]
    blocks = []
    height = 0
    for section_height, content in sections:
        blocks.append(group(height, content))
        height += section_height
    width = layout.width
    stroke = 3 if width <= 456 else 4
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
<title id="title">{escape(PROFILE_ALT)}</title>
<defs>
<style>
@font-face{{font-family:Profile;src:url(data:font/woff2;base64,{FACE}) format("woff2");font-weight:100 900}}
text{{font-family:Profile,Arial,Helvetica,sans-serif;letter-spacing:0; font-optical-sizing:none}}
text[font-weight="660"]{{letter-spacing:-.024em;word-spacing:.035em}}
.mono{{font-family:ui-monospace,Consolas,"Liberation Mono",monospace;letter-spacing:0}}
</style>
{definitions}<clipPath id="frame"><rect width="{width}" height="{height}" rx="5"/></clipPath></defs>
<g clip-path="url(#frame)">
  {rect(0,0,width,height,BG)}
  {rect(0,0,stroke,height,'#f05423')}
  {"".join(blocks)}
</g>
</svg>
"""
