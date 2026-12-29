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
INTRO = "Custom software, AI systems, web platforms and hosting."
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
        f'<g id="tile-{i["slug"]}"><rect width="{cardw}" height="78" rx="10" fill="#252930" stroke="#3b4048"/>'
        + icon(i, (cardw-38)/2, 8, 24)
        + text(cardw/2, 64, i["label"], 12, MUTED, 700, "middle")
        + "</g>"
        for i in ICONS
    )


@lru_cache(maxsize=2)
def header(mobile=False):
    w,h = (MOBILE_WIDTH,466) if mobile else (DESKTOP_WIDTH,474)
    mid=w/2
    logo_w=244 if mobile else 268
    logo_h=logo_w*315/500
    step=154
    span=step*len(ICONS)
    rows=[]; row_defs=[]
    for row,y in enumerate((10,257) if mobile else (12,280)):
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
    logo_y=99 if mobile else 99
    body+=f'<ellipse cx="{mid}" cy="{logo_y+logo_h*.38}" rx="{logo_w*.43}" ry="{logo_h*.53}" fill="url(#identity-halo)"/><ellipse cx="{mid}" cy="{logo_y+logo_h*.85}" rx="{logo_w*.65}" ry="{logo_h*.23}" fill="url(#identity-halo)" opacity=".85"/>'
    body+=f'<image x="{mid-logo_w/2}" y="{logo_y}" width="{logo_w}" height="{logo_h}" xlink:href="data:image/png;base64,{LOGO}"/>'
    ty=372 if mobile else 393
    body+=text(mid,ty,TAGLINE,29 if mobile else 32,INK,700,"middle")
    lines=["Custom software, AI systems,","web platforms and hosting."]
    for n,line in enumerate(lines):
        body+=text(mid,ty+34+n*28,line,23 if mobile else 24,MUTED,500,"middle")
    return h,body+"</g>",defs


def heading(title, w):
    """Large, high-contrast title and a restrained orange underline."""
    mobile = w == MOBILE_WIDTH
    return (text(28,48,title,32 if mobile else 35,INK,700)
            + '<path d="M28 60H64" stroke="#f05423" stroke-width="3" stroke-linecap="round"/>')


def group_text(x, y, title, lines, mobile, title_size=None):
    """Open group with readable text; no repetitive boxes or grid rules."""
    body=text(x,y,title,title_size or (25 if mobile else 26),INK,700)
    for k,line in enumerate(lines):
        body+=text(x,y+32+k*28,line,23 if mobile else 22,MUTED)
    return body


@lru_cache(maxsize=2)
def technologies(mobile=False):
    w=MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body=heading("Engineering stack",w)
    # The AI capability leads. The tooling and protocols are explicitly named;
    # the other rows distinguish actual technologies from work capabilities.
    if mobile:
        y=99
        for i,(discipline,lines) in enumerate(STACK):
            body+=f'<g id="stack-{i}">'+group_text(28,y,discipline,lines,True)+'</g>'
            y+=32+(len(lines)-1)*28+43
        return y-8,body
    # The broad AI domain sits above two pairs of equally weighted disciplines.
    body+=f'<g id="stack-0">'+group_text(28,103,STACK[0][0],STACK[0][1],False,28)+'</g>'
    gap=34;cw=(w-56-gap)/2
    for i,(discipline,lines) in enumerate(STACK[1:],1):
        x=28+((i-1)%2)*(cw+gap)
        y=248+((i-1)//2)*128
        body+=f'<g id="stack-{i}">'+group_text(x,y,discipline,lines,False)+'</g>'
    return 473,body


CAPS=[
 ("Software & web",["Custom applications,", "websites and APIs."],'<path d="m9 8-6 8 6 8m14-16 6 8-6 8m-5-21-4 26"/>'),
 ("Infrastructure & hosting",["Managed hosting, networks", "and cloud services."],'<rect x="3" y="4" width="26" height="10" rx="2"/><rect x="3" y="18" width="26" height="10" rx="2"/><path d="M8 9h1m-1 14h1m6-14h9m-9 14h9"/>'),
 ("AI & automation",["AI-powered integrations", "and connected workflows."],'<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="21" y="21" width="8" height="8" rx="2"/><path d="M11 7h9a5 5 0 0 1 5 5v9M21 25h-9a5 5 0 0 1-5-5v-9"/>'),
 ("Managed IT & support",["Troubleshooting, upkeep", "and technical support."],'<path d="M4 17v-3a12 12 0 0 1 24 0v3M4 17h5v9H7a3 3 0 0 1-3-3zm24 0h-5v9h2a3 3 0 0 0 3-3zm-5 9c0 4-4 4-7 4"/>'),
]


@lru_cache(maxsize=2)
def capabilities(mobile=False):
    w=MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body=heading("What we build",w)
    # No internal dividers: capability icons are the signposts.
    for n,(title,lines,mark) in enumerate(CAPS):
        x=28 if mobile else 28+(n%2)*349
        y=91+n*111 if mobile else 91+(n//2)*124
        body+=f'<g transform="translate({x} {y-16})" fill="none" stroke="{ORANGE}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{mark}</g>'
        tx=x+44
        body+=text(tx,y+5,title,25 if mobile else 24,INK,700)
        for k,line in enumerate(lines):
            # The desktop card has less room than the mobile single column.
            body+=text(tx,y+39+k*28,line,23 if mobile else 21,MUTED)
    return (536 if mobile else 330),body


def assurance(title, pillars, mobile=False):
    """Distinct engineering principles, spaced without a table-like grid."""
    w=MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body=heading(title,w)
    if title=="Security":
        body+=f'''<g transform="translate({w-91} 10) scale(.57)">
<path d="M48 2 91 18v28c0 27-17 44-43 57C22 90 5 73 5 46V18Z" fill="#24272c" stroke="{ORANGE}" stroke-width="3.2" stroke-linejoin="round"/>
<path d="M48 11 82 24v22c0 21-12 35-34 47C26 81 14 67 14 46V24Z" fill="none" stroke="#5b433b" stroke-width="1.6" stroke-linejoin="round"/>
<path d="m28 51 13 13 27-28" fill="none" stroke="{ORANGE}" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>
</g>'''
    else:
        body+=(f'<g transform="translate({w-91} 14)" fill="none" stroke="{ORANGE}" stroke-linecap="round" stroke-linejoin="round">'
               '<path d="M0 25h11l7-17 11 35 8-18h15" stroke-width="3.2"/></g>')
    # Mobile gets a full measure per principle, rather than tiny paired cells.
    if mobile:
        y=99
        for label,lines in pillars:
            body+=group_text(28,y,label,(" ".join(lines),),True)
            y+=86
        return y-10,body
    for i,(label,lines) in enumerate(pillars):
        x=28+(i%2)*349
        y=103+(i//2)*126
        body+=group_text(x,y,label,lines,False)
    return 322,body


@lru_cache(maxsize=2)
def security(mobile=False):
    return assurance("Security",SECURITY,mobile)


@lru_cache(maxsize=2)
def reliability(mobile=False):
    return assurance("Reliability",RELIABILITY,mobile)


@lru_cache(maxsize=2)
def standards(mobile=False):
    w=MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    # Two-line title on mobile preserves size instead of shrinking it.
    if mobile:
        body=text(28,43,"Standards &",32,INK,700)
        body+=text(28,79,"interoperability",32,INK,700)
        body+='<path d="M28 91H64" stroke="#f05423" stroke-width="3" stroke-linecap="round"/>'
        y=128
    else:
        body=heading("Standards & interoperability",w)
        y=103
    # All categories and statuses read at the same size. The final line is
    # deliberately as large as the body text, not an obscure disclaimer.
    for label,items in STANDARDS:
        body+=text(28,y,label,25 if mobile else 26,INK,700)
        for k,item in enumerate(items):
            body+=text(28,y+34+k*29,item,22,MUTED)
        y+=34+(len(items)-1)*29+54
    if mobile:
        body+=text(28,y,"Project-specific targets,",23,MUTED)
        body+=text(28,y+28,"not certifications.",23,MUTED)
        return y+60,body
    body+=text(28,y,STANDARDS_NOTE,23,MUTED)
    return y+37,body


def profile_description(project_titles):
    """Use the same description for the SVG title and GitHub image alternative."""
    capabilities_text = ", ".join(
        title.replace("&", "and") for title, _, _ in CAPS
    )
    return (
        f"Geek Powered — {TAGLINE} What we build: {capabilities_text}."
        + " Engineering stack: " + "; ".join(
            f"{name}: {', '.join(items)}" for name,items in STACK
        ) + ". Security: " + ", ".join(label for label,_ in SECURITY)
        + ". Reliability: " + ", ".join(label for label,_ in RELIABILITY)
        + ". Standards & interoperability: "
        + "; ".join(f"{label}: {', '.join(items)}" for label,items in STANDARDS)
        + f". {STANDARDS_NOTE} Portfolio: " + "; ".join(project_titles)
        + f". Contact Geek Powered: {CONTACT_EMAIL}."
    )



def compose(portfolio_svg, portfolio_height, project_titles, mobile=False):
    w=MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    hh,head,defs=header(mobile)
    ch,caps=capabilities(mobile)
    th,tech=technologies(mobile)
    sh,secure=security(mobile)
    rh,reliable=reliability(mobile)
    sth,standard=standards(mobile)
    sections=[(hh,head),(ch,caps),(th,tech),(sh,secure),(rh,reliable),(sth,standard),(portfolio_height,portfolio_svg)]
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
