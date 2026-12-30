"""Content and responsive artwork for the public engineering profile."""
import base64
from functools import lru_cache
from html import escape
import json
from pathlib import Path

if __package__:
    from .lakeshore import lakeshore
else:
    from lakeshore import lakeshore

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "profile/assets"
ICONS = json.loads((ROOT / "assets-source/technologies.json").read_text())
LOGO = base64.b64encode((ASSETS / "logo.png").read_bytes()).decode()
DESKTOP_WIDTH, TABLET_WIDTH, MOBILE_WIDTH, NARROW_WIDTH = 800, 500, 300, 240
WIDTHS = (DESKTOP_WIDTH, TABLET_WIDTH, MOBILE_WIDTH, NARROW_WIDTH)
TILE_STEP = 58
INK, MUTED, DETAIL = "var(--ink)", "var(--body)", "var(--detail)"
ORANGE, RULE, SURFACE = "var(--accent)", "var(--rule)", "var(--surface)"
TAGLINE = "Build. Host. Secure. Automate."
INTRO = "Software, AI & hosting in Wisconsin"
CONTACT_URL = "https://geekpowered.com/consultation/"
COMPANY_URL = "https://geekpowered.com/"
PORTFOLIO_URL = "https://geekpowered.com/portfolio/"
PROFILE_ALT = ("Geek Powered. Build. Host. Secure. Automate. "
               "Expand the text profile and project list below for details.")

# Each discipline pairs an outcome with the tools that support it.
# Line breaks only come into play on the two smallest artboards.
STACK = (
    ("AI & agent engineering", ("Agents that use tools", "across applications"),
     ("Agent orchestration", "Model integrations", "MCP", "OpenClaw")),
    ("Software engineering", ("Custom applications", "and websites"),
     ("Python", "Go", "PHP", "JavaScript", "Vue", "Node.js")),
    ("Data & integrations", ("Inventory and price updates", "across storefronts"),
     ("SQL", "REST APIs", "Data pipelines")),
    ("Infrastructure", ("Managed hosting", "and networks"),
     ("Linux", "Proxmox", "Docker", "NGINX")),
    ("Platform engineering", ("Automated builds", "and deployments"),
     ("GitHub Actions", "CI/CD", "Deployment automation")),
)
SECURITY = (
    ("Secure by design", "Assess design risks"),
    ("Access control", "Limit access by role"),
    ("Defense in depth", "Secure apps and hosts"),
    ("Supply chain security", "Audit dependencies"),
)
RELIABILITY = (
    ("Verified engineering", "Run regression tests"),
    ("Controlled delivery", "Validate releases"),
    ("Operational visibility", "Monitor system health"),
    ("Recoverability", "Test backup restores"),
)
ASSURANCE_NOTE = "Practices vary by project."
STANDARDS = (
    ("Proposed targets", (
        "WCAG 2.2 AA — accessibility",
        "OWASP ASVS — application security",
        "NIST SSDF — secure development",
    )),
    ("Verified experience", (
        "Accessibility — keyboard, focus and contrast",
        "OAuth 2.0 / OIDC — identity",
        "MCP — tool integrations",
    )),
    ("Planned architecture", ("OpenAPI 3.1 — API contracts", "JSON Schema — data validation")),
)
STANDARDS_NOTE = "Targets vary by project. No certification claimed."

# CSS variables let the body follow GitHub's color scheme. Keep the cover in dusk colors.
THEME = """
:root{--ink:#fff4e8;--body:#d0d6df;--detail:#adb8c7;--accent:#ff985e;
      --rule:#383947;--surface:#1e202d;--paper:#0d1117}
@media(prefers-color-scheme:light){
  :root{--ink:#211d32;--body:#323e4d;--detail:#536072;--accent:#a8411d;
        --rule:#ded7d4;--surface:#fff3e6;--paper:#fff}
}
text{font-family:Arial,Helvetica,"Liberation Sans",sans-serif}
.display{font-family:Georgia,"Times New Roman","Liberation Serif",serif;letter-spacing:-.025em}
"""
TYPE = {
    "tagline": (41, 27, 30, 25), "section": (31, 25, 24, 21),
    "label": (19, 19, 18, 17), "body": (17, 17, 16, 15),
    "metadata": (16, 16, 15, 14), "project": (26, 22, 19, 18),
}


def font(role, width):
    return TYPE[role][WIDTHS.index(width)]


def inset(width):
    return 4 if width <= MOBILE_WIDTH else 8


def text(x, y, content, size, color=INK, weight=400, anchor="start", length=None):
    # Keep tight, single-line labels inside their columns even when the host
    # substitutes a wider sans serif for Arial.
    fit = f' textLength="{length}" lengthAdjust="spacingAndGlyphs"' if length else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}"{fit} '
            f'text-anchor="{anchor}" fill="{color}">{escape(content)}</text>')


def group(x, y, body):
    return f'<g transform="translate({x} {y})">{body}</g>'


def display(*args, **kwargs):
    return text(*args, **kwargs).replace("<text ", '<text class="display" ')


def heading(title, width):
    return display(inset(width), 0, title, font("section", width), weight=700)


def rule(width, y):
    return f'<path d="M{inset(width)} {y}H{width-inset(width)}" stroke="{RULE}"/>'


@lru_cache(maxsize=len(WIDTHS))
def header(width):
    height, artwork, body = lakeshore(width)
    logo_w, logo_y, center, lead_y, gap = {
        DESKTOP_WIDTH: (163, 25, 199, 184, 46),
        TABLET_WIDTH: (124, 10, 127, 125, 31),
        MOBILE_WIDTH: (128, 12, 150, 130, 32),
        NARROW_WIDTH: (112, 15, 120, 115, 27),
    }[width]
    body += (f'<image id="brand-lockup" x="{center-logo_w/2}" y="{logo_y}" width="{logo_w}" '
             f'height="{logo_w*.63}" xlink:href="data:image/png;base64,{LOGO}"/>')
    for i, phrase in enumerate(("Build. Host.", "Secure. Automate.")):
        size = font("tagline", width)
        body += display(center, lead_y+i*gap, phrase, size, "#fff6e5", 700, "middle",
                        length=round(size * (7.8 if i else 5.1)))
    intro_size = (19, 15, 15, 13)[WIDTHS.index(width)]
    body += text(center, lead_y+gap+round(intro_size*1.9), INTRO, intro_size, "#ffcf9d",
                 anchor="middle", length=round(intro_size*15.1))
    return height, f'<g clip-path="url(#cover)">{body}</g>', artwork


def technology_strip(width):
    span = TILE_STEP * len(ICONS)
    marks = "".join(
        f'<g id="tile-{icon["slug"]}" transform="scale({26/icon.get("viewBoxSize",24)})">'
        f'<path d="{icon["path"]}" fill="{DETAIL}"/></g>'
        for icon in ICONS
    )
    # Lead with a cross-section of the tools even in a narrow static frame.
    lead = ("modelcontextprotocol", "python", "docker", "githubactions", "vuedotjs", "linux")
    ordered = sorted(ICONS, key=lambda i: lead.index(i["slug"]) if i["slug"] in lead else len(lead))
    strip = "".join(f'<use xlink:href="#tile-{icon["slug"]}" x="{i*TILE_STEP}"/>'
                    for i, icon in enumerate(ordered))
    defs = f"""{marks}<g id="tile-strip">{strip}</g>

<linearGradient id="fade"><stop offset=".014" stop-color="black"/><stop offset=".09" stop-color="white"/>
<stop offset=".91" stop-color="white"/><stop offset=".986" stop-color="black"/></linearGradient>
<mask id="tile-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="30"><rect width="{width}" height="30" fill="url(#fade)"/></mask>

<style>{THEME}
@keyframes stream{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}}}
.flow{{animation:stream {len(ICONS)*3}s linear infinite}}
@media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}
</style>"""
    # Keep full marks inside the fade at rest, with room for the moving
    # strip to enter from the left before the cycle restarts.
    offset = (width-26) % TILE_STEP / 2
    if offset < 16:
        offset += TILE_STEP / 2
    body = group(0, 0, f'<g mask="url(#tile-mask)"><g transform="translate({offset} 0)">'
                  f'<g class="flow"><use xlink:href="#tile-strip" x="{-span}"/><use xlink:href="#tile-strip"/>'
                  f'<use xlink:href="#tile-strip" x="{span}"/></g></g></g>')
    return body, defs


def discipline_lines(index, outcome, tools, width):
    """Keep meaningful phrases together on phones."""
    small = width <= MOBILE_WIDTH
    description = [" ".join(outcome)]
    if small and (index in (0, 2) or width == NARROW_WIDTH):
        description = outcome
    tech = [" · ".join(tools)]
    if small and index == 0:
        tech = [tools[0], tools[1], " · ".join(tools[2:])]
    elif ((width == NARROW_WIDTH and index in (2, 3))
          or (small and index in (1, 4)) or (width == TABLET_WIDTH and index == 0)):
        split = 3 if index == 1 else 2
        tech = [" · ".join(tools[:split]), " · ".join(tools[split:])]
    return description, tech


def engineering_stack(width):
    wide = width == DESKTOP_WIDTH
    left = inset(width)
    body = heading("What we build", width)
    y = 42
    for i, (label, outcome, tools) in enumerate(STACK):
        summary, technologies = discipline_lines(i, outcome, tools, width)
        if i:
            body += rule(width, y-27)
        label_width = (207, 197, 177, 124, 191)[i] if wide else None
        item = text(left, y, label, font("label", width), ORANGE, 700, length=label_width)
        x = 249 if wide else left
        if not wide:
            y += 24
        for line in summary:
            item += text(x, y, line, font("body", width), INK)
            y += 23
        for line in technologies:
            item += text(x, y, line, font("metadata", width), DETAIL)
            y += 20
        body += f'<g id="discipline-{i}">{item}</g>'
        y += 24
    return y-44, body


def compose(portfolio, portfolio_height, width):
    y, body, defs = header(width)
    strip, marks = technology_strip(width)
    gap = 48 if width <= MOBILE_WIDTH else 56
    y += gap
    body += group(0, y, portfolio)
    y += portfolio_height
    height, content = engineering_stack(width)
    body += group(0, y+gap, content)
    y += height+gap
    body += group(0, y+32, strip)
    height = y+80
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
<title id="title">{escape(PROFILE_ALT)}</title><defs>{defs}{marks}</defs>
<rect width="{width}" height="{height}" fill="var(--paper)"/>{body}
</svg>
"""
