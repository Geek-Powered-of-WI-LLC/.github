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
INK, MUTED, ORANGE, BG = "#f5f3ef", "#bbc1c9", "#f05423", "#181a1e"
TAGLINE = "Build. Host. Secure. Automate."
CONTACT_EMAIL = "info@geekpowered.com"
INTRO = "Custom software, AI systems, web platforms and hosting."
CONTACT_URL = "https://geekpowered.com/consultation/"
COMPANY_URL = "https://geekpowered.com/"
PORTFOLIO_URL = "https://geekpowered.com/portfolio/"
# One content model for both image layouts and the real Markdown text.
STACK = (
    ("AI & agent engineering", (
        ("MCP", "modelcontextprotocol"), ("Agent orchestration", None),
        ("Model integrations", None), ("OpenClaw", None),
    )),
    ("Software engineering", (
        ("Python", "python"), ("Go", "go"), ("PHP", "php"),
        ("JavaScript", "javascript"), ("Vue", "vuedotjs"), ("Node.js", "nodedotjs"),
    )),
    ("Data & integrations", (
        ("SQL", None), ("REST APIs", None), ("Data pipelines", None),
    )),
    ("Infrastructure", (
        ("Linux", "linux"), ("Proxmox", "proxmox"), ("Docker", "docker"), ("NGINX", "nginx"),
    )),
    ("Platform engineering", (
        ("GitHub Actions", "githubactions"), ("CI/CD", None), ("Deployment automation", None),
    )),
)

SECURITY = (
    ("Secure by design", ("Security-conscious", "architecture and code.")),
    ("Access control", ("Identity, authorization", "and least privilege.")),
    ("Defense in depth", ("Application and", "infrastructure protection.")),
    ("Supply chain security", ("Dependency oversight", "and controlled changes.")),
)

RELIABILITY = (
    ("Verified engineering", ("Regression testing and", "acceptance criteria.")),
    ("Controlled delivery", ("Reviewed changes and", "validated deployments.")),
    ("Operational visibility", ("System health and", "diagnostic monitoring.")),
    ("Recoverability", ("Backup architecture and", "recovery validation.")),
)

# Distinguish standards being adopted as targets from implemented protocols
# and planned technical standards. These are not compliance certifications.
STANDARDS = (
    ("Engineering targets", ("WCAG 2.2 AA", "OWASP ASVS", "NIST SSDF")),
    ("Protocols in use", ("OAuth 2.0 / OIDC", "MCP")),
    ("Planned architecture", ("OpenAPI 3.1", "JSON Schema")),
)
STANDARDS_NOTE = "Targets guide project requirements; no certification implied."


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
    w,h = (480,438) if mobile else (960,478)
    mid=w/2
    logo_w=244 if mobile else 310
    logo_h=logo_w*315/500
    step=154
    span=step*len(ICONS)
    rows=[]; row_defs=[]
    for row,y in enumerate((10,257) if mobile else (12,296)):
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
    logo_y=99 if mobile else 102
    body+=f'<ellipse cx="{mid}" cy="{logo_y+logo_h*.38}" rx="{logo_w*.43}" ry="{logo_h*.53}" fill="url(#identity-halo)"/><ellipse cx="{mid}" cy="{logo_y+logo_h*.85}" rx="{logo_w*.65}" ry="{logo_h*.23}" fill="url(#identity-halo)" opacity=".85"/>'
    body+=f'<image x="{mid-logo_w/2}" y="{logo_y}" width="{logo_w}" height="{logo_h}" xlink:href="data:image/png;base64,{LOGO}"/>'
    ty=371 if mobile else 411
    body+=text(mid,ty,TAGLINE,25 if mobile else 38,INK,700,"middle")
    lines=["Custom software, AI systems,","web platforms and hosting."] if mobile else [INTRO]
    for n,line in enumerate(lines):
        body+=text(mid,ty+(27 if mobile else 34)+n*23,line,19 if mobile else 23,MUTED,500,"middle")
    return h,body+"</g>",defs


def heading(title, w):
    """Consistent editorial typography with the last word in brand orange."""
    font_size = 30 if w == 480 else 36
    lead, sep, accent = title.rpartition(" ")
    return (f'<text x="32" y="49" font-family="Arial,Helvetica,sans-serif" '
            f'font-size="{font_size}" font-weight="700" letter-spacing="-.45" fill="{INK}">'
            f'{escape(lead + sep)}<tspan fill="{ORANGE}">{escape(accent)}</tspan></text>')


def stack_item(label, slug, x, y, mobile):
    """A small brand mark where a real one is available, otherwise text."""
    if slug:
        mark = BY_SLUG[slug]
        size = 24
        # Shared neutral plate, consistent baseline and size across the marks.
        body = f'<rect x="{x}" y="{y-25}" width="32" height="32" rx="6" fill="#292d33"/>'
        body += (f'<g transform="translate({x+4} {y-21}) '
                 f'scale({size/mark.get("viewBoxSize",24)})"><use xlink:href="#icon-{slug}"/></g>')
        x += 41
    else:
        body = ""
    return body + text(x,y,label,18 if mobile else 19,INK,600)


@lru_cache(maxsize=2)
def technologies(mobile=False):
    w = 480 if mobile else 960
    body = heading("Engineering stack",w)
    y = 72
    item_x = 32 if mobile else 320
    for i,(discipline,items) in enumerate(STACK):
        cols = 2 if mobile or discipline == "Platform engineering" else 3
        item_width = (w-32-item_x)/cols
        rows = (len(items)+cols-1)//cols
        body += f'<g id="stack-{i}">'
        body += text(32,y+22,discipline,23 if mobile else 24,INK,700)
        item_y = y+58 if mobile else y+23
        for j,(label,slug) in enumerate(items):
            x = item_x + (j%cols)*item_width
            body += stack_item(label,slug,x,item_y+(j//cols)*39,mobile)
        body += "</g>"
        y = item_y+(rows-1)*39+27
        if i < len(STACK)-1:
            body += f'<path d="M32 {y}H{w-32}" stroke="#30343a"/>'
            y += 13
    return y+4,body


CAPS=[
 ("Software & web",["Custom applications, websites,", "APIs and integrations."],'<path d="m9 8-6 8 6 8m14-16 6 8-6 8m-5-21-4 26"/>'),
 ("Infrastructure & hosting",["Managed hosting, servers,", "networks and cloud services."],'<rect x="3" y="4" width="26" height="10" rx="2"/><rect x="3" y="18" width="26" height="10" rx="2"/><path d="M8 9h1m-1 14h1m6-14h9m-9 14h9"/>'),
 ("AI & automation",["AI-powered integrations and", "connected workflows."],'<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="21" y="21" width="8" height="8" rx="2"/><path d="M11 7h9a5 5 0 0 1 5 5v9M21 25h-9a5 5 0 0 1-5-5v-9"/>'),
 ("Managed IT & support",["Troubleshooting, maintenance", "and hands-on technical support."],'<path d="M4 17v-3a12 12 0 0 1 24 0v3M4 17h5v9H7a3 3 0 0 1-3-3zm24 0h-5v9h2a3 3 0 0 0 3-3zm-5 9c0 4-4 4-7 4"/>'),
]


@lru_cache(maxsize=2)
def capabilities(mobile=False):
    w=480 if mobile else 960
    h=459 if mobile else 278
    body=heading("What we build",w)
    for n,(title,lines,mark) in enumerate(CAPS):
        x=32 if mobile else 32+(n%2)*458
        y=75+n*94 if mobile else 76+(n//2)*96
        body+=f'<g transform="translate({x} {y+7})" fill="none" stroke="{ORANGE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{mark}</g>'
        body+=text(x+48,y+26,title,24 if mobile else 25,INK,700)
        for k,line in enumerate(lines):
            body+=text(x+48,y+51+k*23,line,20 if mobile else 19,MUTED)
    return h,body


def assurance(title, pillars, mobile=False):
    """Render four engineering principles in an open two-column composition."""
    w = 480 if mobile else 960
    body = heading(title,w)
    if title == "Security":
        body += f'''<g transform="translate({w-85} 15) scale(.48)">
<path d="M48 2 91 18v28c0 27-17 44-43 57C22 90 5 73 5 46V18Z" fill="#24272c" stroke="{ORANGE}" stroke-width="3.2" stroke-linejoin="round"/>
<path d="M48 11 82 24v22c0 21-12 35-34 47C26 81 14 67 14 46V24Z" fill="none" stroke="#5b433b" stroke-width="1.6" stroke-linejoin="round"/>
<path d="m28 51 13 13 27-28" fill="none" stroke="{ORANGE}" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>
</g>'''
    else:
        body += (f'<g transform="translate({w-85} 19)" fill="none" stroke="{ORANGE}" stroke-linecap="round" stroke-linejoin="round">'
                 '<path d="M0 25h11l7-17 11 35 8-18h15" stroke-width="2.8"/></g>')
    gap = 18 if mobile else 40
    cw = (w-64-gap)/2
    row_h = 106 if mobile else 102
    x0, y0 = 32, 77
    for i,(label,lines) in enumerate(pillars):
        x=x0+(i%2)*(cw+gap)
        y=y0+(i//2)*row_h
        body += text(x,y+22,label,19 if mobile else 24,INK,700)
        for k,line in enumerate(lines):
            body += text(x,y+49+k*23,line,18 if mobile else 21,MUTED)
    body += f'<path d="M{w/2} {y0}V{y0+row_h*2-14}" stroke="#30343a"/>'
    body += f'<path d="M32 {y0+row_h-6}H{w-32}" stroke="#30343a"/>'
    return y0+2*row_h+2,body


@lru_cache(maxsize=2)
def security(mobile=False):
    return assurance("Security",SECURITY,mobile)


@lru_cache(maxsize=2)
def reliability(mobile=False):
    return assurance("Reliability",RELIABILITY,mobile)


@lru_cache(maxsize=2)
def standards(mobile=False):
    w = 480 if mobile else 960
    body = heading("Standards & interoperability",w)
    y = 78
    if mobile:
        for i,(label,items) in enumerate(STANDARDS):
            body += text(32,y+20,label,22,INK,700)
            # Each group uses a single readable line or two rows, no badges.
            for k,item in enumerate(items):
                body += text(32,y+49+k*25,item,20,MUTED)
            y += 62+(len(items)-1)*25
            if i < len(STANDARDS)-1:
                body += f'<path d="M32 {y}H{w-32}" stroke="#30343a"/>'
                y += 15
        body += text(32,y+18,"Targets guide project requirements;",18,MUTED)
        body += text(32,y+41,"no certification implied.",18,MUTED)
        return y+57,body
    gap=26;cw=(w-64-2*gap)/3
    for i,(label,items) in enumerate(STANDARDS):
        x=32+i*(cw+gap)
        body += text(x,y+20,label,23,INK,700)
        for k,item in enumerate(items):
            body += text(x,y+50+k*27,item,21,MUTED)
        if i:
            body += f'<path d="M{x-gap/2} {y}v112" stroke="#30343a"/>'
    body += text(32,y+146,STANDARDS_NOTE,18,MUTED)
    return y+167,body


def profile_description(project_titles):
    """Use the same description for the SVG title and GitHub image alternative."""
    capabilities_text = ", ".join(
        title[:1].lower() + title[1:].replace("&", "and") for title, _, _ in CAPS
    )
    return (
        f"Geek Powered — {TAGLINE} What we build: {capabilities_text}."
        + " Engineering stack: " + "; ".join(
            f"{name}: {', '.join(label for label, _ in items)}" for name,items in STACK
        ) + ". Security: " + ", ".join(label for label,_ in SECURITY)
        + ". Reliability: " + ", ".join(label for label,_ in RELIABILITY)
        + ". Standards & interoperability: "
        + "; ".join(f"{label}: {', '.join(items)}" for label,items in STANDARDS)
        + f". {STANDARDS_NOTE} Portfolio: " + "; ".join(project_titles)
        + f". Contact Geek Powered: {CONTACT_EMAIL}."
    )



def compose(portfolio_svg, portfolio_height, project_titles, mobile=False):
    w=480 if mobile else 960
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
            out.append(f'<path d="M6 {y+1}H{w-24}" stroke="#30343a"/>')
        out.append(f'<g transform="translate(0 {y})">{body}</g>')
        y+=height
    title=profile_description(project_titles)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{total}" viewBox="0 0 {w} {total}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title><defs>{defs}<clipPath id="frame"><rect width="{w}" height="{total}" rx="12"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{total}" fill="{BG}"/>{"".join(out)}<path d="M3 0V{total}" stroke="{ORANGE}" stroke-width="6"/></g>
</svg>
'''
