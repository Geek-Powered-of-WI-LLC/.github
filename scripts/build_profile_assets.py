"""Static sections of the unified, self-contained organization profile."""
import base64
import json
from html import escape
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "profile/assets"
ICONS = json.loads((ROOT / "assets-source/technologies.json").read_text())
BY_SLUG = {i["slug"]: i for i in ICONS}
LOGO = base64.b64encode((ASSETS / "logo.png").read_bytes()).decode()
INK, MUTED, ORANGE, BG = "#f5f3ef", "#c5c9cf", "#f05423", "#181a1e"
DESKTOP_WIDTH, MOBILE_WIDTH = 720, 480
TAGLINE = "Build. Host. Secure. Automate."
CONTACT_EMAIL = "info@geekpowered.com"
INTRO = "Software, AI systems & managed hosting."
CONTACT_URL = "https://geekpowered.com/consultation/"
COMPANY_URL = "https://geekpowered.com/"
PORTFOLIO_URL = "https://geekpowered.com/portfolio/"
# One content model for both image layouts and the real Markdown text.
STACK = (
    ("AI & agent engineering", ("Agent orchestration", "Model integration", "MCP protocol · OpenClaw framework")),
    ("Software engineering", ("Python · Go · PHP", "JavaScript · Vue · Node.js")),
    ("Data & integrations", ("SQL & data pipelines", "REST API integrations")),
    ("Infrastructure", ("Linux · Proxmox", "Docker · NGINX")),
    ("Platform engineering", ("GitHub Actions · CI/CD", "Deployment automation")),
)

SECURITY = (
    ("Secure design", ("Security-conscious", "architecture and code.")),
    ("Access control", ("Identity, authorization", "& least privilege.")),
    ("Defense in depth", ("App and infrastructure", "protection.")),
    ("Supply chain", ("Dependency review", "and safe updates.")),
)

RELIABILITY = (
    ("Verified changes", ("Regression tests and", "acceptance criteria.")),
    ("Controlled delivery", ("Change review", "and deployment checks.")),
    ("Operational visibility", ("System health and", "diagnostic monitoring.")),
    ("Recovery readiness", ("Backups and restore", "verification.")),
)

# Targets, implemented protocols and planned specifications have distinct
# statuses. The copy explains their purpose without implying certification.
STANDARDS = (
    ("Engineering targets", (
        "WCAG 2.2 AA — accessibility",
        "OWASP ASVS — application security",
        "NIST SSDF — secure development",
    )),
    ("Protocols in use", ("OAuth 2.0 / OIDC — identity", "MCP — model integration")),
    ("Planned architecture", ("OpenAPI 3.1 — API contracts", "JSON Schema — data validation")),
)
STANDARDS_NOTE = "Project-specific targets, not certifications."


def text(x, y, content, size=20, color=INK, weight=500, anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(content)}</text>'


def icon(i, x, y, size, uniform=False):
    color = "#" + i["color"]
    lum = sum(int(color[j:j+2],16)*v for j,v in [(1,.2126),(3,.7152),(5,.0722)])
    plate = "#2d3239" if uniform else ("#e9e7e2" if lum < 135 else "#292d33")
    return (f'<rect x="{x}" y="{y}" width="{size+14}" height="{size+14}" rx="8" fill="{plate}"/>'
            f'<g transform="translate({x+7} {y+7}) scale({size/i.get("viewBoxSize",24)})"><use xlink:href="#icon-{i["slug"]}"/></g>')


@lru_cache(maxsize=1)
def icon_definitions():
    """One vector path per brand, shared by the banner and core cards."""
    return "".join(
        f'<path id="icon-{i["slug"]}" fill="#{i["color"]}" d="{i["path"]}"/>'
        for i in ICONS
    )


@lru_cache(maxsize=1)
def technology_tile_definitions():
    """Each moving tile is authored once, and instanced into both rows."""
    cardw = 144
    return "".join(
        f'<g id="tile-{i["slug"]}"><rect width="{cardw}" height="60" rx="8" fill="#252930" stroke="#3b4048"/>'
        + icon(i, (cardw-34)/2, 4, 20)
        + text(cardw/2, 53, i["label"], 12, MUTED, 700, "middle")
        + "</g>"
        for i in ICONS
    )


@lru_cache(maxsize=2)
def header(mobile=False):
    w,h = (MOBILE_WIDTH,352) if mobile else (DESKTOP_WIDTH,352)
    mid=w/2
    logo_w=204 if mobile else 211
    logo_h=logo_w*315/500
    step=154
    span=step*len(ICONS)
    rows=[]; row_defs=[]
    for row,y in enumerate((8,211)):
        order=ICONS[row*8:]+ICONS[:row*8]
        cards=[]
        for n,i in enumerate(order):
            cards.append(f'<use xlink:href="#tile-{i["slug"]}" x="{n*step}" y="{y}"/>')
        row_defs.append(f'<g id="row{row}">{"".join(cards)}</g>')
        rows.append(f'<g transform="translate({-row*77} 0)"><g class="flow"><use xlink:href="#row{row}"/><use xlink:href="#row{row}" x="{span}"/></g></g>')
    # Soft elliptical shading defines the identity without a visible panel.
    # The two moving strips continue to frame the transparent logo.
    defs=f'''{icon_definitions()}{technology_tile_definitions()}<linearGradient id="fade"><stop stop-color="#000"/><stop offset=".13" stop-color="#fff"/><stop offset=".87" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<radialGradient id="identity-halo"><stop stop-color="#3b4048" stop-opacity=".52"/><stop offset=".46" stop-color="#353941" stop-opacity=".32"/><stop offset="1" stop-color="#22252a" stop-opacity="0"/></radialGradient>
<mask id="edges"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
<clipPath id="banner-crop"><rect x="5" width="{w-5}" height="{h}"/></clipPath>
<style>@keyframes stream{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}}} .flow{{animation:stream {len(ICONS)*2.2}s linear infinite}} @media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}</style>{"".join(row_defs)}'''
    body=f'<g clip-path="url(#banner-crop)"><g mask="url(#edges)" opacity=".70">{"".join(rows)}</g>'
    logo_y=72
    body+=f'<ellipse cx="{mid}" cy="{logo_y+logo_h*.38}" rx="{logo_w*.43}" ry="{logo_h*.53}" fill="url(#identity-halo)"/><ellipse cx="{mid}" cy="{logo_y+logo_h*.85}" rx="{logo_w*.65}" ry="{logo_h*.23}" fill="url(#identity-halo)" opacity=".85"/>'
    body+=f'<image x="{mid-logo_w/2}" y="{logo_y}" width="{logo_w}" height="{logo_h}" xlink:href="data:image/png;base64,{LOGO}"/>'
    ty=304
    body+=text(mid,ty,TAGLINE,29 if mobile else 32,INK,700,"middle")
    body+=text(mid,ty+29,INTRO,22 if mobile else 24,MUTED,500,"middle")
    return h,body+"</g>",defs


def heading(title, w):
    """Large, high-contrast title and a restrained orange underline."""
    mobile = w == MOBILE_WIDTH
    return (text(28,48,title,32 if mobile else 35,INK,700)
            + '<path d="M28 60H64" stroke="#f05423" stroke-width="3" stroke-linecap="round"/>')


# The main graphic is an editorial summary, not an inventory. Keep each
# capability with the technologies that illustrate it; retain the wider stack
# and the scope-qualified assurance details in the HTML text alternative.
FEATURES = (
    ("AI & agent engineering", ("Agent workflows and automation",), "Python · MCP"),
    ("Software engineering", ("Custom applications and websites",), "Go · PHP · Vue"),
    ("Infrastructure", ("Hosting, networks and managed IT",), "Linux · Proxmox · Docker"),
    ("Data & integrations", ("Data pipelines, API integration",), "SQL · REST APIs"),
)
PRINCIPLES = (
    ("Security & reliability", "Access control, testing and recovery"),
    ("Accessibility & interoperability", "Accessible UI and open protocols"),
)


@lru_cache(maxsize=2)
def capabilities(mobile=False):
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body = heading("What we build", w)
    # Deliberate 2 × 2 grouping at desktop; full-width readable rows on mobile.
    for i, (title, lines, tools) in enumerate(FEATURES):
        x = 28 if mobile else 28 + (i % 2) * 349
        y = 94 + (i if mobile else i // 2) * (100 if mobile else 108)
        body += f'<g id="capability-{i}">'
        body += text(x, y, title, 25, INK, 700)
        body += text(x, y + 29, lines[0], 22 if mobile else 21, MUTED)
        body += text(x, y + 55, tools, 22 if mobile else 21, "#eead91", 600)
        body += '</g>'
    return (475 if mobile else 280), body


@lru_cache(maxsize=2)
def principles(mobile=False):
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    # One concise statement of priorities, rather than three consecutive grids.
    body = heading("Engineering principles", w)
    for i, (label, detail) in enumerate(PRINCIPLES):
        if mobile:
            y = 93 + i * 65
            body += text(28, y, label, 24, INK, 700)
            body += text(28, y + 28, detail, 22, MUTED)
        else:
            y = 94 + i * 35
            body += text(28, y, label, 22, INK, 700)
            body += text(w-28, y, detail, 20, MUTED, 500, "end")
    return (209 if mobile else 151), body


def profile_description(project_titles):
    """Use the same description for the SVG title and GitHub image alternative."""
    capabilities_text = "; ".join(
        f"{title}: {' '.join(lines)} ({tools})" for title, lines, tools in FEATURES
    )
    return (
        f"Geek Powered — {TAGLINE} {INTRO} What we build: {capabilities_text}. "
        + "Engineering principles: "
        + "; ".join(f"{label}: {detail}" for label, detail in PRINCIPLES)
        + ". Portfolio: " + "; ".join(project_titles)
        + ". Full profile and individual project descriptions are available below."
    )



def compose(portfolio_svg, portfolio_height, project_titles, mobile=False):
    w=MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    hh,head,defs=header(mobile)
    ch,caps=capabilities(mobile)
    ph,principle=principles(mobile)
    sections=[(hh,head),(ch,caps),(ph,principle),(portfolio_height,portfolio_svg)]
    total=sum(h for h,_ in sections)
    out=[]; y=0
    for i,(height,body) in enumerate(sections):
        if i:
            out.append(f'<path d="M28 {y+1}H{w-28}" stroke="#30343a"/>')
        out.append(f'<g transform="translate(0 {y})">{body}</g>')
        y+=height
    title=profile_description(project_titles)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{total}" viewBox="0 0 {w} {total}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title><defs>{defs}<clipPath id="frame"><rect width="{w}" height="{total}" rx="12"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{total}" fill="{BG}"/>{"".join(out)}<path d="M3 0V{total}" stroke="{ORANGE}" stroke-width="6"/></g>
</svg>
'''
