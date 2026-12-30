"""Content and responsive artwork for the public engineering profile."""
import base64
from functools import lru_cache
from html import escape
import json
from pathlib import Path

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
INTRO = "Software, AI & managed hosting"
CONTACT_URL = "https://geekpowered.com/consultation/"
COMPANY_URL = "https://geekpowered.com/"
PORTFOLIO_URL = "https://geekpowered.com/portfolio/"
PROFILE_ALT = ("Geek Powered. Build. Host. Secure. Automate. "
               "Expand the text profile and project list below for details.")

# Service examples answer what clients get. The stack describes how we build it.
FEATURES = (
    ("AI agents", ("Workflows that", "connect tools")),
    ("Software", ("Custom apps", "and websites")),
    ("Infrastructure", ("Managed hosting", "and networks")),
    ("Integrations", ("Catalog and", "inventory sync")),
)
STACK = (
    ("AI & agent engineering", ("Agent orchestration", "Model integrations", "MCP", "OpenClaw")),
    ("Software engineering", ("Python", "Go", "PHP", "JavaScript", "Vue", "Node.js")),
    ("Data & integrations", ("SQL", "REST APIs", "Data pipelines")),
    ("Infrastructure", ("Linux", "Proxmox", "Docker", "NGINX")),
    ("Platform engineering", ("GitHub Actions", "CI/CD", "Deployment automation")),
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

# CSS variables let the body follow GitHub's color scheme. The logo has white
# lenses and lettering, so its circuit board stays dark in both themes.
THEME = """
:root{--ink:#f5f6fa;--body:#d0d6df;--detail:#adb8c7;--accent:#ff8251;
      --rule:#394452;--surface:#151c25;--paper:#0d1117;--lead:#281e1c}
@media(prefers-color-scheme:light){
  :root{--ink:#161e29;--body:#323e4d;--detail:#536072;--accent:#b33709;
        --rule:#d0d8e2;--surface:#f3f6fa;--paper:#fff;--lead:#fff1e9}
}
text{font-family:Arial,Helvetica,"Liberation Sans",sans-serif}
"""
TYPE = {
    "tagline": (42, 29, 26, 22), "section": (28, 25, 21, 20),
    "label": (19, 18, 17, 16), "body": (17, 17, 16, 15),
    "metadata": (15, 15, 14, 14), "project": (24, 22, 19, 18),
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


def heading(title, width, y=0, x=None):
    length = 278 if width == MOBILE_WIDTH and title == "Standards & interoperability" else None
    return text(inset(width) if x is None else x, y, title, font("section", width), weight=700, length=length)


def rule(width, y):
    return f'<path d="M{inset(width)} {y}H{width-inset(width)}" stroke="{RULE}"/>'


def circuitry(x, y, scale=1):
    """Mirror the routing pattern on the two sides of the brand lockup."""
    paths = ("M0 0h42l25 25h40", "M0 13h36l25 25h24", "M0 26h30l25 25h15",
             "M0 76h25l14-14h38", "M0 89h32l14-14h48", "M0 102h36l13-13h57")
    ends = ((107, 25), (85, 38), (70, 51), (77, 62), (94, 75), (106, 89))
    traces = ""
    for n, (path, (cx, cy)) in enumerate(zip(paths, ends)):
        color = "#ff713b" if n in (1, 4) else "#455363"
        traces += (f'<path d="{path}" stroke="{color}" stroke-width="1.6" fill="none"/>'
                   f'<circle cx="{cx}" cy="{cy}" r="3.2" fill="#111923" stroke="{color}" stroke-width="1.6"/>')
    return f'<g transform="translate({x} {y}) scale({scale} {abs(scale)})">{traces}</g>'


@lru_cache(maxsize=len(WIDTHS))
def header(width):
    small = width <= MOBILE_WIDTH
    height, logo_w, center, y, lead_x, lead_y, gap, trace = {
        DESKTOP_WIDTH: (210, 212, 184, 35, 378, 77, 49, 1.14),
        TABLET_WIDTH: (165, 151, 104, 33, 215, 60, 34, .65),
        MOBILE_WIDTH: (234, 145, 150, 13, 150, 141, 30, .91),
        NARROW_WIDTH: (226, 134, 120, 13, 120, 132, 30, .70),
    }[width]
    span = TILE_STEP * len(ICONS)
    marks = "".join(
        f'<g id="tile-{icon["slug"]}" transform="scale({26/icon.get("viewBoxSize",24)})">'
        f'<path d="{icon["path"]}" fill="#bbc7d4"/></g>'
        for icon in ICONS
    )
    # The resting frame should represent the whole stack even on a phone.
    lead = ("modelcontextprotocol", "python", "docker", "githubactions", "vuedotjs", "linux")
    ordered = sorted(ICONS, key=lambda i: lead.index(i["slug"]) if i["slug"] in lead else len(lead))
    strip = "".join(f'<use xlink:href="#tile-{icon["slug"]}" x="{i*TILE_STEP}"/>'
                    for i, icon in enumerate(ordered))
    defs = f"""{marks}<g id="tile-strip">{strip}</g>
<pattern id="grid" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#35414f"/></pattern>
<linearGradient id="fade"><stop offset=".014" stop-color="black"/><stop offset=".09" stop-color="white"/>
<stop offset=".91" stop-color="white"/><stop offset=".986" stop-color="black"/></linearGradient>
<mask id="tile-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="30"><rect width="{width}" height="30" fill="url(#fade)"/></mask>
<clipPath id="board"><rect width="{width}" height="{height+52}" rx="12"/></clipPath>
<style>{THEME}
@keyframes stream{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}}}
.flow{{animation:stream {len(ICONS)*3}s linear infinite}}
@media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}
</style>"""
    body = (f'<rect width="{width}" height="{height+52}" fill="#101720"/>'
            f'<rect width="{width}" height="{height}" fill="url(#grid)"/>')
    route_y = y + logo_w * .23 - trace * 51
    body += circuitry(0, route_y, trace)
    if small:
        body += circuitry(width, route_y, -trace)
    else:
        body += circuitry(width, -6, -trace * .72)
        body += f'<path d="M{lead_x-30} 30V{height-30}" stroke="#36414d"/>'
    body += (f'<image id="brand-lockup" x="{center-logo_w/2}" y="{y}" width="{logo_w}" '
             f'height="{logo_w*.63}" xlink:href="data:image/png;base64,{LOGO}"/>')
    anchor = "middle" if small else "start"
    for i, phrase in enumerate(("Build. Host.", "Secure. Automate.")):
        size = font("tagline", width)
        line = text(lead_x, lead_y+i*gap, phrase, size, "#fff", 700, anchor,
                    length=round(size * (8.7 if i else 5.55)))
        body += line.replace(".", '<tspan fill="#ff6933">.</tspan>')
    body += text(lead_x, lead_y+gap+(32 if width == DESKTOP_WIDTH else 26), INTRO,
                 21 if width == DESKTOP_WIDTH else (14 if width == NARROW_WIDTH else 16), "#ced7e2", anchor=anchor)
    body += f'<path d="M0 {height}H{width}" stroke="#33404f"/>'
    # Keep full marks inside the fade at rest, with room for the moving
    # strip to enter from the left before the cycle restarts.
    offset = (width-26) % TILE_STEP / 2
    if offset < 16:
        offset += TILE_STEP / 2
    body += group(0, height+13, f'<g mask="url(#tile-mask)"><g transform="translate({offset} 0)">'
                  f'<g class="flow"><use xlink:href="#tile-strip" x="{-span}"/><use xlink:href="#tile-strip"/>'
                  f'<use xlink:href="#tile-strip" x="{span}"/></g></g></g>')
    return height+52, f'<g clip-path="url(#board)">{body}</g>', defs


# An orange signal travels through the four service illustrations.
DRAWINGS = (
    ("M5 9h10l7 11-7 11H5L0 20ZM22 20h11M10 9V3h19M10 31v6h19",
     "M6 20h8m-4-4v8M29 0h6v6h-6zM33 17h6v6h-6zM29 34h6v6h-6z"),
    ("M2 6h36v29H2zM2 13h36M7 9.5h1m4 0h1",
     "M13 19l-5 5 5 5m14-10 5 5-5 5m-5-11-4 12"),
    ("M2 4h36v12H2zM2 21h36v12H2zM8 10h9M8 27h9M20 33v5m-6 0h12",
     "M29 10h3M29 27h3"),
    ("M5 9a15 5 0 1 0 30 0a15 5 0 1 0-30 0V30c0 3 6 5 14 5M35 9v8M5 19c0 3 7 5 14 5",
     "M23 26h16l-4-4m4 12H23l4 4"),
)


@lru_cache(maxsize=len(WIDTHS))
def capabilities(width):
    cols = {DESKTOP_WIDTH: 4, NARROW_WIDTH: 1}.get(width, 2)
    step = (width - 2*inset(width)) / cols
    row_height = {MOBILE_WIDTH: 136, NARROW_WIDTH: 88}.get(width, 108)
    body = heading("What we build", width)
    for i, ((label, lines), (outline, signal)) in enumerate(zip(FEATURES, DRAWINGS)):
        x = inset(width) + step * (i % cols)
        y = 24 + (i // cols) * row_height
        drawing = (f'<g fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-width="2">'
                   f'<path d="{outline}" stroke="{INK}"/><path d="{signal}" stroke="{ORANGE}"/></g>')
        side = width in (TABLET_WIDTH, NARROW_WIDTH)
        tx, ty = (53, 18) if side else (0, 66)
        item = drawing + text(tx, ty, label, font("label", width), weight=700)
        for j, line in enumerate(lines):
            item += text(tx, ty+23+j*21, line, font("body", width), MUTED)
        body += f'<g id="capability-{i}">{group(x,y,item)}</g>'
    return y+ty+44, body


@lru_cache(maxsize=len(WIDTHS))
def engineering_stack(width):
    small, wide = width <= MOBILE_WIDTH, width == DESKTOP_WIDTH
    left = inset(width)
    body = heading("Engineering stack", width)
    y = 48
    for i, (label, tools) in enumerate(STACK):
        lines = [" · ".join(tools)]
        if small and i == 0:
            lines = [tools[0], tools[1], " · ".join(tools[2:])]
        elif (width == NARROW_WIDTH and i in (2, 3)) or (small and i in (1, 4)) or (not wide and i == 0):
            split = 3 if i == 1 else 2
            lines = [" · ".join(tools[:split]), " · ".join(tools[split:])]
        step = (46 if wide else 62) + (len(lines)-1)*22
        if i == 0:
            body += f'<rect x="{left}" y="{y-27}" width="{width-2*left}" height="{step}" rx="7" fill="var(--lead)"/>'
        elif i > 1:
            body += rule(width, y-(28 if wide else 24))
        x = left+10
        label_width = (207, 197, 177, 124, 191)[i] if wide else None
        item = text(x, y, label, font("label", width), ORANGE if not i else INK, 700, length=label_width)
        for j, line in enumerate(lines):
            item += text(249 if wide else x, y+(0 if wide else 22)+j*22, line, font("body", width), MUTED)
        body += f'<g id="discipline-{i}">{item}</g>'
        y += step
    return y-(46 if wide else 40), body


def assurance_column(width, x, y, title, practices, path):
    icon = f'<path d="{path}" stroke="{ORANGE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    body = group(x, y-(18 if width <= MOBILE_WIDTH else 21), icon) + heading(title, width, y, x+34)
    for i, (_, action) in enumerate(practices):
        baseline = y+34+i*26
        body += f'<circle cx="{x+5}" cy="{baseline-6}" r="2.5" fill="{ORANGE}"/>'
        body += text(x+18, baseline, action, font("body", width), MUTED)
    return body


@lru_cache(maxsize=len(WIDTHS))
def assurance(width):
    left = inset(width)
    stacked = width <= MOBILE_WIDTH
    body = assurance_column(width, left, 0, "Security", SECURITY,
                            "M12 1 22 5v6q0 8-10 13Q2 19 2 11V5ZM7 12l3 3 7-7")
    y = 156 if stacked else 0
    body += assurance_column(width, left if stacked else width/2+6, y, "Reliability", RELIABILITY,
                             "M0 13h6l4-10 5 19 4-9h6")
    body += text(left, y+146, ASSURANCE_NOTE, font("metadata", width), DETAIL)
    return y+146, body


@lru_cache(maxsize=len(WIDTHS))
def standards(width):
    wide = width == DESKTOP_WIDTH
    left = inset(width)
    if width == NARROW_WIDTH:
        body = heading("Standards &", width) + heading("interoperability", width, 24)
        y = 62
    else:
        body = heading("Standards & interoperability", width)
        y = 42
    for label, items in STANDARDS:
        body += text(left, y, label, font("label", width), weight=700)
        names = [item.split(" — ")[0] for item in items]
        lines = [" · ".join(names)]
        if width <= MOBILE_WIDTH and len(names) == 3:
            lines = [names[0], " · ".join(names[1:])]
        for i, line in enumerate(lines):
            body += text(249 if wide else left, y+(0 if wide else 23)+i*21, line, font("body", width), MUTED)
        y += (35 if wide else 60) + (len(lines)-1)*21
    notes = ["Targets vary by project.", "No certification claimed."] if width <= MOBILE_WIDTH else [STANDARDS_NOTE]
    for i, note in enumerate(notes):
        body += text(left, y+i*20, note, font("metadata", width), DETAIL)
    return y+(len(notes)-1)*20, body


def compose(portfolio, portfolio_height, width):
    y, body, defs = header(width)
    gap = 47 if width <= MOBILE_WIDTH else 60
    for section in (capabilities, engineering_stack, assurance, standards):
        height, content = section(width)
        y += gap
        body += group(0, y, content)
        y += height
        if section in (engineering_stack, assurance):
            body += rule(width, y+gap//3)
    y += gap
    body += group(0, y, portfolio)
    height = y + portfolio_height
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
<title id="title">{escape(PROFILE_ALT)}</title><defs>{defs}</defs>
<rect width="{width}" height="{height}" fill="var(--paper)"/>{body}
</svg>
"""
