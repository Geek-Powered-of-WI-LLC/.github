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
SECURITY_LINES = ("Network and firewall hardening,", "backup solutions and disaster recovery.")
CORE = [
    ("Operating systems", "Linux", ("linux",)),
    ("Infrastructure", "Proxmox", ("proxmox",)),
    ("Web platforms", "WordPress", ("wordpress",)),
    ("Backend", "PHP", ("php",)),
    ("Frontend", "JavaScript / Vue", ("javascript", "vuedotjs")),
    ("Delivery", "GitHub Actions", ("githubactions",)),
]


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
    w,h = (480,342) if mobile else (960,402)
    mid=w/2
    logo_w=250 if mobile else 344
    logo_h=logo_w*315/500
    step=154
    span=step*len(ICONS)
    rows=[]; row_defs=[]
    for row,y in enumerate((31,132) if mobile else (42,148)):
        order=ICONS[row*8:]+ICONS[:row*8]
        cards=[]
        for n,i in enumerate(order):
            cards.append(f'<use xlink:href="#tile-{i["slug"]}" x="{n*step}" y="{y}"/>')
        row_defs.append(f'<g id="row{row}">{"".join(cards)}</g>')
        rows.append(f'<g transform="translate({-row*77} 0)"><g class="flow"><use xlink:href="#row{row}"/><use xlink:href="#row{row}" x="{span}"/></g></g>')
    # The original logo PNG is transparent. Dim only the moving artwork with
    # overlapping edge and soft elliptical masks, not a panel behind the logo.
    defs=f'''{icon_definitions()}{technology_tile_definitions()}<linearGradient id="fade"><stop stop-color="#000"/><stop offset=".13" stop-color="#fff"/><stop offset=".87" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<radialGradient id="logo-fade" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{logo_w*.88}" gradientTransform="translate({mid} {24+logo_h/2}) scale(1 .85)"><stop stop-color="#121212"/><stop offset=".55" stop-color="#303030"/><stop offset=".82" stop-color="#b0b0b0"/><stop offset="1" stop-color="#fff"/></radialGradient>
<mask id="logo-soft"><rect width="{w}" height="{h}" fill="url(#logo-fade)"/></mask>
<mask id="edges"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
<clipPath id="banner-crop"><rect x="5" width="{w-5}" height="{h}"/></clipPath>
<style>@keyframes stream{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}}} .flow{{animation:stream {len(ICONS)*2.2}s linear infinite}} @media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}</style>{"".join(row_defs)}'''
    body=f'<g clip-path="url(#banner-crop)"><g mask="url(#edges)" opacity=".64"><g mask="url(#logo-soft)">{"".join(rows)}</g></g>'
    body+=f'<image x="{mid-logo_w/2}" y="24" width="{logo_w}" height="{logo_h}" xlink:href="data:image/png;base64,{LOGO}"/>'
    ty=244 if mobile else 304
    body+=text(mid,ty,TAGLINE,23 if mobile else 38,INK,700,"middle")
    lines=["Custom software, web platforms and hosting.","Security and maintainability at the core."] if mobile else ["Custom software, web platforms, hosting and automation.","Security and maintainability at the core."]
    for n,line in enumerate(lines):
        body+=text(mid,ty+(36 if mobile else 39)+n*(24 if mobile else 27),line,17 if mobile else 22,MUTED,500,"middle")
    return h,body+"</g>",defs


def heading(title, w):
    return text(32,48,title,30 if w==480 else 34,INK,700)


@lru_cache(maxsize=2)
def technologies(mobile=False):
    w=480 if mobile else 960
    cols=2
    gap=12; margin=32; cw=(w-2*margin-gap*(cols-1))/cols
    ch=119 if mobile else 96
    rows=(len(CORE)+cols-1)//cols
    h=65+rows*(ch+gap)+8
    body=heading("Core technologies",w)
    for n,(category,label,slugs) in enumerate(CORE):
        x=margin+(n%cols)*(cw+gap);y=65+(n//cols)*(ch+gap)
        body+=f'<g transform="translate({x} {y})"><rect width="{cw}" height="{ch}" rx="7" fill="#23262b" stroke="#3a3e45"/>'
        size=46 if mobile else 52
        plate=size+14
        # Consistent dark backing and alignment; the actual marks keep their brand colors.
        for k,slug in enumerate(slugs):
            if mobile:
                ix=cw/2-plate/2 if len(slugs)==1 else cw/2-plate-3+k*(plate+6)
                iy=8
            else:
                ix=12+k*(plate+5)
                iy=(ch-plate)/2
            body+=icon(BY_SLUG[slug],ix,iy,size,uniform=True)
        if mobile:
            body+=text(cw/2,88,label,20,INK,700,"middle")+text(cw/2,108,category,14,MUTED,500,"middle")
        else:
            tx=12+len(slugs)*(plate+5)+12
            body+=text(tx,43,label,25,INK,700)+text(tx,66,category,16,MUTED)
        body+="</g>"
    return h,body


CAPS=[
 ("Software & web",["Custom applications, websites,", "APIs and integrations."],'<path d="m9 8-6 8 6 8m14-16 6 8-6 8m-5-21-4 26"/>'),
 ("Infrastructure & hosting",["Managed hosting, servers,", "networks and cloud services."],'<rect x="3" y="4" width="26" height="10" rx="2"/><rect x="3" y="18" width="26" height="10" rx="2"/><path d="M8 9h1m-1 14h1m6-14h9m-9 14h9"/>'),
 ("Automation",["Connected workflows and", "repeatable software delivery."],'<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="21" y="21" width="8" height="8" rx="2"/><path d="M11 7h9a5 5 0 0 1 5 5v9M21 25h-9a5 5 0 0 1-5-5v-9"/>'),
 ("Managed IT & support",["Troubleshooting, maintenance", "and hands-on technical support."],'<path d="M4 17v-3a12 12 0 0 1 24 0v3M4 17h5v9H7a3 3 0 0 1-3-3zm24 0h-5v9h2a3 3 0 0 0 3-3zm-5 9c0 4-4 4-7 4"/>'),
]


@lru_cache(maxsize=2)
def capabilities(mobile=False):
    w=480 if mobile else 960
    h=424 if mobile else 262
    body=heading("What we build",w)
    for n,(title,lines,mark) in enumerate(CAPS):
        x=32 if mobile else 32+(n%2)*458
        y=72+n*82 if mobile else 76+(n//2)*87
        body+=f'<g transform="translate({x} {y+6})" fill="none" stroke="{ORANGE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{mark}</g>'
        body+=text(x+48,y+26,title,22 if mobile else 24,INK,700)
        for k,line in enumerate(lines):
            body+=text(x+48,y+48+k*20,line,17,MUTED)
    return h,body


@lru_cache(maxsize=2)
def security(mobile=False):
    w=480 if mobile else 960
    h=144 if mobile else 150
    sx,sy=(35,32) if mobile else (45,22)
    body=f'<g transform="translate({sx} {sy}) scale({.82 if mobile else 1.15})"><path d="M48 2 91 18v28c0 27-17 44-43 57C22 90 5 73 5 46V18Z" fill="#24272c" stroke="{ORANGE}" stroke-width="2.8" stroke-linejoin="round"/><path d="m28 51 13 13 27-28" fill="none" stroke="{ORANGE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>'
    x=132 if mobile else 184
    body+=text(x,51,"Security & reliability",28 if mobile else 34,INK,700)
    lines=SECURITY_LINES if mobile else [" ".join(SECURITY_LINES)]
    for k,line in enumerate(lines):
        body+=text(x,83+k*24,line,17 if mobile else 20,MUTED)
    return h,body


@lru_cache(maxsize=2)
def connect(mobile=False):
    w,h=(480,133) if mobile else (960,125)
    body=text(32,47,"Start a conversation",31 if mobile else 37,ORANGE,700)
    body+=text(32,77,"Have a project or want to collaborate?",19,MUTED)
    body+=text(32,105,CONTACT_EMAIL,19,INK,600)
    return h,body


def profile_description(project_titles):
    """Use the same description for the SVG title and GitHub image alternative."""
    capabilities_text = ", ".join(
        title[:1].lower() + title[1:].replace("&", "and") for title, _, _ in CAPS
    )
    return (
        f"Geek Powered — {TAGLINE} What we build: {capabilities_text}."
        + " Security and reliability: " + " ".join(SECURITY_LINES).lower()
        + " Core technologies: " + ", ".join(label for _, label, _ in CORE)
        + ". Portfolio: " + "; ".join(project_titles)
        + f". Start a conversation: {CONTACT_EMAIL}."
    )


def compose(portfolio_svg, portfolio_height, project_titles, mobile=False):
    w=480 if mobile else 960
    hh,head,defs=header(mobile)
    ch,caps=capabilities(mobile)
    th,tech=technologies(mobile)
    sh,secure=security(mobile)
    fh,footer=connect(mobile)
    sections=[(hh,head),(ch,caps),(th,tech),(sh,secure),(portfolio_height,portfolio_svg),(fh,footer)]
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
