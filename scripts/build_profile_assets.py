"""Static sections of the unified, self-contained organization profile."""
import base64
import json
import textwrap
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
MARGIN = 32
DETAIL = "#a6adb7"
# Fixed role-based typography: tagline > section > capability > body > metadata.
TYPE = {
    "tagline": (34, 30), "section": (28, 27), "capability": (23, 24),
    "body": (20, 22), "metadata": (19, 20), "project": (27, 26),
}

def font(role, mobile=False):
    return TYPE[role][int(mobile)]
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


def text(x, y, content, size=20, color=INK, weight=400, anchor="start"):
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
    w,h = (MOBILE_WIDTH,226) if mobile else (DESKTOP_WIDTH,232)
    mid=w/2
    logo_w=198 if mobile else 224
    logo_h=logo_w*315/500
    step=154
    span=step*len(ICONS)
    rows=[]; row_defs=[]
    for row,y in enumerate((9,77)):
        order=ICONS[row*8:]+ICONS[:row*8]
        cards=[]
        for n,i in enumerate(order):
            cards.append(f'<use xlink:href="#tile-{i["slug"]}" x="{n*step}" y="{y}"/>')
        row_defs.append(f'<g id="row{row}">{"".join(cards)}</g>')
        rows.append(f'<g transform="translate({-row*77} 0)"><g class="flow"><use xlink:href="#row{row}"/><use xlink:href="#row{row}" x="{span}"/></g></g>')
    # The two existing animated strips now flank the identity in the same
    # vertical band. A luminance mask fades both the outside edges and centre
    # to zero: no dark plate, no moving marks crossing the logo.
    left = .17 if mobile else .26
    centre_start = .28 if mobile else .36
    stops = ((0,"#000"),(.08,"#fff"),(left,"#fff"),(centre_start,"#000"),
             (1-centre_start,"#000"),(1-left,"#fff"),(.92,"#fff"),(1,"#000"))
    fade = "".join(f'<stop offset="{x:.2f}" stop-color="{c}"/>' for x,c in stops)
    defs=f'''{icon_definitions()}{technology_tile_definitions()}<linearGradient id="fade">{fade}</linearGradient>
<mask id="edges"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
<clipPath id="banner-crop"><rect x="5" width="{w-5}" height="{h}"/></clipPath>
<style>@keyframes stream{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}}} .flow{{animation:stream {len(ICONS)*2.2}s linear infinite}} @media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}</style>{"".join(row_defs)}'''
    body=f'<g clip-path="url(#banner-crop)"><g mask="url(#edges)" opacity=".62">{"".join(rows)}</g>'
    logo_y=13
    body+=f'<image x="{mid-logo_w/2}" y="{logo_y}" width="{logo_w}" height="{logo_h}" xlink:href="data:image/png;base64,{LOGO}"/>'
    ty=186 if not mobile else 180
    body+=text(mid,ty,TAGLINE,font("tagline",mobile),INK,700,"middle")
    body+=text(mid,ty+29,INTRO,font("body",mobile),MUTED,400,"middle")
    return h,body+"</g>",defs


def heading(title, w):
    """Section typography, without repeated underlines or decorative rules."""
    return text(MARGIN,32,title,font("section", w == MOBILE_WIDTH),INK,600)


# The main graphic is an editorial summary, not an inventory. Keep each
# capability with the technologies that illustrate it; retain the wider stack
# and the scope-qualified assurance details in the HTML text alternative.
FEATURES = (
    ("AI & agent engineering", ("Agent workflows and automation",), "Python · MCP"),
    ("Software engineering", ("Custom applications and websites",), "Go · PHP · Vue"),
    ("Infrastructure", ("Hosting, networks and managed IT",), "Linux · Proxmox · Docker"),
    ("Data & integrations", ("Data pipelines & API integrations",), "SQL · REST APIs"),
)
PRINCIPLES = (
    ("Security & reliability", "Secure design, access control, tests, recovery."),
    ("Accessibility & interoperability", "Accessible design, open protocols."),
)


@lru_cache(maxsize=2)
def capabilities(mobile=False):
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body = heading("What we build", w)
    # One common outer margin; consistent columns without cards or separators.
    column_step = (w-2*MARGIN+24)//2
    for i, (title, lines, tools) in enumerate(FEATURES):
        x = MARGIN if mobile else MARGIN + (i % 2) * column_step
        y = 69 + (i if mobile else i // 2) * (86 if mobile else 91)
        body += f'<g id="capability-{i}">'
        body += text(x,y,title,font("capability",mobile),INK,600)
        body += text(x,y+26,lines[0],font("body",mobile),MUTED,400)
        body += text(x,y+50,tools,font("metadata",mobile),DETAIL,400)
        body += '</g>'
    return (397 if mobile else 235), body


@lru_cache(maxsize=2)
def principles(mobile=False):
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body = heading("Engineering principles", w)
    # Editorial statements, not left/right table cells. Mobile wraps under
    # each label and preserves the same content and typographic hierarchy.
    for i, (label, detail) in enumerate(PRINCIPLES):
        if mobile:
            y = 67 + i * 83
            body += text(MARGIN,y,label,font("capability",mobile),INK,600)
            lines = textwrap.wrap(detail, width=35)
            for j,line in enumerate(lines):
                body += text(MARGIN,y+25+j*24,line,font("body",mobile),MUTED,400)
        else:
            # Inline lead-in keeps the words connected rather than creating a
            # separate label and right-justified column.
            body += f'<text x="{MARGIN}" y="{66+i*33}" font-family="Arial,Helvetica,sans-serif" font-size="{font("body")}" fill="{MUTED}"><tspan fill="{INK}" font-weight="600">{escape(label)}</tspan><tspan dx="8">— {escape(detail)}</tspan></text>'
    return (197 if mobile else 124), body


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
    for height,body in sections:
        out.append(f'<g transform="translate(0 {y})">{body}</g>')
        y+=height
    title=profile_description(project_titles)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{total}" viewBox="0 0 {w} {total}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title><defs>{defs}<clipPath id="frame"><rect width="{w}" height="{total}" rx="12"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{total}" fill="{BG}"/>{"".join(out)}<path d="M3 0V{total}" stroke="{ORANGE}" stroke-width="6"/></g>
</svg>
'''
