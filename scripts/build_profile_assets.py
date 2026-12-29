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
SECURITY_LINES = ("Network & firewall hardening", "Backup solutions & disaster recovery")
INTRO = "Custom software, web platforms, hosting and automation."
CONTACT_URL = "https://geekpowered.com/consultation/"
COMPANY_URL = "https://geekpowered.com/"
PORTFOLIO_URL = "https://geekpowered.com/portfolio/"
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
    lines=["Custom software, web platforms,","hosting and automation."] if mobile else [INTRO]
    for n,line in enumerate(lines):
        body+=text(mid,ty+(27 if mobile else 34)+n*23,line,19 if mobile else 23,MUTED,500,"middle")
    return h,body+"</g>",defs


def heading(title, w):
    return text(32,48,title,30 if w==480 else 34,INK,700)


@lru_cache(maxsize=2)
def technologies(mobile=False):
    w=480 if mobile else 960
    cols=2
    gap=12; margin=32; cw=(w-2*margin-gap*(cols-1))/cols
    ch=125 if mobile else 96
    rows=(len(CORE)+cols-1)//cols
    h=65+rows*(ch+gap)+8
    body=heading("Core technologies",w)
    for n,(category,label,slugs) in enumerate(CORE):
        x=margin+(n%cols)*(cw+gap);y=65+(n//cols)*(ch+gap)
        body+=f'<g transform="translate({x} {y})"><rect width="{cw}" height="{ch}" rx="7" fill="#23262b" stroke="#3a3e45"/>'
        # Fixed icon slot for every technology. Pair JS/Vue inside one plate,
        # preserving both marks without pushing the label out of alignment.
        pw,ph=(82,58) if mobile else (80,64)
        ix=(cw-pw)/2 if mobile else 14
        iy=8 if mobile else (ch-ph)/2
        body+=f'<rect x="{ix}" y="{iy}" width="{pw}" height="{ph}" rx="8" fill="#2d3239"/>'
        size=46 if mobile else 50
        if len(slugs)==2:
            size=32 if mobile else 33
        for k,slug in enumerate(slugs):
            dx=ix+(pw-size)/2 if len(slugs)==1 else ix+(pw-2*size-6)/2+k*(size+6)
            dy=iy+(ph-size)/2
            body+=f'<g transform="translate({dx} {dy}) scale({size/BY_SLUG[slug].get("viewBoxSize",24)})"><use xlink:href="#icon-{slug}"/></g>'
        if mobile:
            body+=text(cw/2,89,label,20,INK,700,"middle")+text(cw/2,110,category,16,MUTED,500,"middle")
        else:
            tx=ix+pw+16
            body+=text(tx,43,label,25,INK,700)+text(tx,67,category,18,MUTED)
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


@lru_cache(maxsize=2)
def security(mobile=False):
    w=480 if mobile else 960
    h=246 if mobile else 185
    # A single layered shield, with prevention and recovery as the two
    # distinct service areas. Avoid badges suggesting a certification.
    body=heading("Security & reliability",w)
    sx,sy=(34,91) if mobile else (34,70)
    shield_scale=1.08 if mobile else 1.02
    body+=f'''<defs><linearGradient id="shield-fill" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#30343a"/><stop offset="1" stop-color="#1b1e23"/></linearGradient></defs>
<g transform="translate({sx} {sy}) scale({shield_scale})">
<path d="M48 2 91 18v28c0 27-17 44-43 57C22 90 5 73 5 46V18Z" fill="url(#shield-fill)" stroke="{ORANGE}" stroke-width="2.2" stroke-linejoin="round"/>
<path d="M48 11 82 24v22c0 21-12 35-34 47C26 81 14 67 14 46V24Z" fill="none" stroke="#5b433b" stroke-width="1.4" stroke-linejoin="round"/>
<path d="m28 51 13 13 27-28" fill="none" stroke="{ORANGE}" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>
</g>'''
    services=(
        ("Protect", ("Network & firewall", "hardening")),
        ("Recover", ("Backup solutions &", "disaster recovery")),
    )
    for i,(label,lines) in enumerate(services):
        x=(160 if mobile else 166+i*378)
        y=(85+i*79 if mobile else 91)
        body+=text(x,y,label,24 if mobile else 26,INK,700)
        for k,line in enumerate(lines):
            body+=text(x,y+27+k*24,line,20 if mobile else 22,MUTED)
    if not mobile:
        body+='<path d="M516 76v79" stroke="#353a41"/>'
    return h,body


def profile_description(project_titles):
    """Use the same description for the SVG title and GitHub image alternative."""
    capabilities_text = ", ".join(
        title[:1].lower() + title[1:].replace("&", "and") for title, _, _ in CAPS
    )
    return (
        f"Geek Powered — {TAGLINE} What we build: {capabilities_text}."
        + " Security and reliability services: " + "; ".join(SECURITY_LINES).lower() + "."
        + " Core technologies: " + ", ".join(label for _, label, _ in CORE)
        + ". Portfolio: " + "; ".join(project_titles)
        + f". Contact Geek Powered: {CONTACT_EMAIL}."
    )


def compose(portfolio_svg, portfolio_height, project_titles, mobile=False):
    w=480 if mobile else 960
    hh,head,defs=header(mobile)
    ch,caps=capabilities(mobile)
    th,tech=technologies(mobile)
    sh,secure=security(mobile)
    sections=[(hh,head),(ch,caps),(th,tech),(sh,secure),(portfolio_height,portfolio_svg)]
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
