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
    ("AI & agent engineering", ("MCP · OpenClaw", "Agent orchestration · Model integrations")),
    ("Software engineering", ("Python · Go · PHP", "JavaScript · Vue · Node.js")),
    ("Data & integrations", ("SQL · REST APIs", "Data pipelines")),
    ("Infrastructure", ("Linux · Proxmox", "Docker · NGINX")),
    ("Platform engineering", ("GitHub Actions · CI/CD", "Deployment automation")),
)

SECURITY = (
    ("Secure by design", ("Security-conscious design and code.",)),
    ("Access control", ("Identity, authorization, least privilege.",)),
    ("Defense in depth", ("App and infrastructure protection.",)),
    ("Supply chain security", ("Dependencies and controlled changes.",)),
)

RELIABILITY = (
    ("Verified engineering", ("Regression tests and acceptance criteria.",)),
    ("Controlled delivery", ("Reviewed changes and validated releases.",)),
    ("Operational visibility", ("System health and diagnostic monitoring.",)),
    ("Recoverability", ("Backup architecture and recovery validation.",)),
)

# Experience, proposed engineering targets and planned architecture are
# separate statuses; none is a claim of company-wide compliance.
STANDARDS = (
    ("Proposed engineering targets", (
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
STANDARDS_NOTE = "Project-specific; no certification claimed."
ASSURANCE_NOTE = "Practices vary by project and scope."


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


# Service-oriented capabilities introduce what we deliver; the next
# section describes the disciplines and tools, without repeating them here.
FEATURES = (
    ("AI & automation", ("Agent workflows and automation",)),
    ("Software & web", ("Custom applications and websites",)),
    ("Infrastructure & hosting", ("Hosting, networks and managed IT",)),
    ("Data & integrations", ("Data pipelines & API integrations",)),
)


def columns(w):
    return MARGIN, MARGIN + (w-2*MARGIN+24)//2


def group(x, y, label, lines, mobile=False, label_size=None):
    """Editorial label and regular-weight supporting lines, no card chrome."""
    out = text(x,y,label,label_size or font("capability",mobile),INK,600)
    for j,line in enumerate(lines):
        out += text(x,y+26+j*25,line,font("body",mobile),MUTED,400)
    return out


@lru_cache(maxsize=2)
def capabilities(mobile=False):
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body = heading("What we build", w)
    for i,(label,lines) in enumerate(FEATURES):
        x = MARGIN if mobile else columns(w)[i%2]
        y = 68+(i if mobile else i//2)*(69 if mobile else 71)
        body += f'<g id="capability-{i}">'+group(x,y,label,lines,mobile)+'</g>'
    return (326 if mobile else 193),body


@lru_cache(maxsize=2)
def engineering_stack(mobile=False):
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body = heading("Engineering stack",w)
    # Lead with AI: verified capabilities and tools receive one full-width
    # row, while the other four disciplines form an open desktop grid.
    # No competing accent on each technology or invented badge.
    label,lines = STACK[0]
    # A single editorial lead for AI makes the discipline unmistakable;
    # all four other groups are open columns/rows, not a card grid.
    lead_y=44
    lead_h=98 if mobile else 78
    body += f'<rect x="{MARGIN}" y="{lead_y}" width="{w-2*MARGIN}" height="{lead_h}" rx="8" fill="#202329"/>'
    body += f'<g id="discipline-0">'+group(MARGIN+12,lead_y+26,label,lines if mobile else ("MCP · OpenClaw · Agent orchestration · Model integrations",),mobile)+'</g>'
    if mobile:
        y=lead_y+lead_h+32
        for i,(label,lines) in enumerate(STACK[1:],1):
            detail=" · ".join(lines)
            visible=(detail,) if i in (2,3) else lines
            body += f'<g id="discipline-{i}">'+group(MARGIN,y,label,visible,mobile)+'</g>'
            y += 26+(len(visible)-1)*25+33
        return y-8,body
    for i,(label,lines) in enumerate(STACK[1:],1):
        x = columns(w)[(i-1)%2]
        y = 149+((i-1)//2)*88
        body += f'<g id="discipline-{i}">'+group(x,y,label,lines,False)+'</g>'
    return 309,body


def assurance_column(x, y, title, pillars, mobile):
    # Separate Security and Reliability headings, with one semantic icon
    # each. Same rhythm and scale, no additional boxes or dividers.
    out = text(x,y,title,font("section",mobile),INK,600)
    icon_x = x+(142 if title=="Security" else 163)
    if title=="Security":
        out += f'<g transform="translate({icon_x} {y-22})" fill="none" stroke="{ORANGE}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2 22 6v6c0 6-4.5 10-10 13C6.5 22 2 18 2 12V6Z"/><path d="m7 13 3 3 7-7"/></g>'
    else:
        out += f'<g transform="translate({icon_x} {y-22})" fill="none" stroke="{ORANGE}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M0 14h5l4-9 6 18 4-9h6"/></g>'
    pos=y+39
    for label,lines in pillars:
        if mobile:
            single = " ".join(lines)
            # Preserve the exact wording; avoid squeezing in two narrow columns.
            visible = textwrap.wrap(single,width=40,break_on_hyphens=False)
        else:
            visible = textwrap.wrap(" ".join(lines),width=30,break_on_hyphens=False)
        out += group(x,pos,label,visible,mobile,label_size=22 if not mobile else 23)
        pos += 26 + (len(visible)-1)*25 + 30
    return pos,out


@lru_cache(maxsize=2)
def assurance(mobile=False):
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    if mobile:
        end,security_body=assurance_column(MARGIN,32,"Security",SECURITY,True)
        end,reliability_body=assurance_column(MARGIN,end+20,"Reliability",RELIABILITY,True)
        body=security_body+reliability_body
    else:
        end,security_body=assurance_column(columns(w)[0],32,"Security",SECURITY,False)
        end2,reliability_body=assurance_column(columns(w)[1],32,"Reliability",RELIABILITY,False)
        end=max(end,end2)
        body=security_body+reliability_body
    body += text(MARGIN,end-9,ASSURANCE_NOTE,font("metadata",mobile),DETAIL)
    return end+14,body


@lru_cache(maxsize=2)
def standards(mobile=False):
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    body = heading("Standards & interoperability",w)
    # Explicit, plainly labeled statuses. Each line has meaning, rather
    # than a wall of acronyms or an implied certification badge.
    summaries = (
        ("WCAG 2.2 AA · OWASP ASVS", "NIST SSDF"),
        ("Accessibility work", "OAuth 2.0 / OIDC · MCP"),
        ("OpenAPI 3.1 · JSON Schema",),
    )
    y=68
    for (label,_),summary in zip(STANDARDS,summaries):
        lines=summary if mobile else (" · ".join(summary),)
        body += group(MARGIN,y,label,lines,mobile)
        y += 26 + (len(lines)-1)*25 + 38
    body += text(MARGIN,y-4,STANDARDS_NOTE,font("metadata",mobile),DETAIL)
    return y+19,body


def profile_description(project_titles):
    """Use the same description for the SVG title and GitHub image alternative."""
    capabilities_text = "; ".join(f"{label}: {' '.join(lines)}" for label,lines in FEATURES)
    stack_text = "; ".join(f"{label}: {', '.join(lines)}" for label,lines in STACK)
    security_text = "; ".join(f"{label}: {' '.join(lines)}" for label,lines in SECURITY)
    reliability_text = "; ".join(f"{label}: {' '.join(lines)}" for label,lines in RELIABILITY)
    standard_text = "; ".join(f"{label}: {', '.join(items)}" for label,items in STANDARDS)
    return (
        f"Geek Powered — {TAGLINE} {INTRO} What we build: {capabilities_text}. "
        f"Engineering stack: {stack_text}. Security: {security_text} "
        f"Reliability: {reliability_text} {ASSURANCE_NOTE} "
        f"Standards and interoperability: {standard_text}. {STANDARDS_NOTE} "
        + "Portfolio: " + "; ".join(project_titles)
        + ". Full profile and individual project descriptions are available below."
    )



def compose(portfolio_svg, portfolio_height, project_titles, mobile=False):
    w=MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    hh,head,defs=header(mobile)
    ch,caps=capabilities(mobile)
    eh,eng=engineering_stack(mobile)
    ah,assure=assurance(mobile)
    sh,std=standards(mobile)
    sections=[(hh,head),(ch,caps),(eh,eng),(ah,assure),(sh,std),(portfolio_height,portfolio_svg)]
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
