"""Static sections of the unified, self-contained organization profile."""
import base64
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "profile/assets"
ICONS = json.loads((ROOT / "assets-source/technologies.json").read_text())
BY_SLUG = {i["slug"]: i for i in ICONS}
LOGO = base64.b64encode((ASSETS / "logo.png").read_bytes()).decode()
INK, MUTED, ORANGE, BG = "#f5f3ef", "#bbc1c9", "#f05423", "#181a1e"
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


def icon(i, x, y, size):
    color = "#" + i["color"]
    lum = sum(int(color[j:j+2],16)*v for j,v in [(1,.2126),(3,.7152),(5,.0722)])
    plate = "#e9e7e2" if lum < 135 else "#292d33"
    return (f'<rect x="{x}" y="{y}" width="{size+14}" height="{size+14}" rx="8" fill="{plate}"/>'
            f'<g transform="translate({x+7} {y+7}) scale({size/i.get("viewBoxSize",24)})"><path fill="{color}" d="{i["path"]}"/></g>')


def header(mobile=False):
    w,h = (480,346) if mobile else (960,408)
    mid=w/2
    logo_w=250 if mobile else 344
    logo_h=logo_w*315/500
    cardw,step=144,154
    span=step*len(ICONS)
    rows=[]; row_defs=[]
    for row,y in enumerate((31,132) if mobile else (42,148)):
        order=ICONS[row*8:]+ICONS[:row*8]
        cards=[]
        for n,i in enumerate(order):
            cards.append(f'<g transform="translate({n*step} {y})"><rect width="{cardw}" height="78" rx="10" fill="#252930" stroke="#3b4048"/>{icon(i,(cardw-38)/2,8,24)}{text(cardw/2,64,i["label"],12,MUTED,700,"middle")}</g>')
        row_defs.append(f'<g id="row{row}">{"".join(cards)}</g>')
        rows.append(f'<g transform="translate({-row*77} 0)"><g class="flow"><use xlink:href="#row{row}"/><use xlink:href="#row{row}" x="{span}"/></g></g>')
    # Fade the stream at both outer edges and behind the logo, without a panel.
    defs=f'''<linearGradient id="fade"><stop stop-color="#000"/><stop offset=".14" stop-color="#fff"/><stop offset=".33" stop-color="#000"/><stop offset=".67" stop-color="#000"/><stop offset=".86" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="edges"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
<clipPath id="banner-crop"><rect x="5" width="{w-5}" height="{h}"/></clipPath>
<style>@keyframes stream{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0px)}}}} .flow{{animation:stream {len(ICONS)*2.2}s linear infinite}} @media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}</style>{"".join(row_defs)}'''
    body=f'<g clip-path="url(#banner-crop)"><g mask="url(#edges)" opacity=".74">{"".join(rows)}</g>'
    body+=f'<image x="{mid-logo_w/2}" y="24" width="{logo_w}" height="{logo_h}" xlink:href="data:image/png;base64,{LOGO}"/>'
    ty=250 if mobile else 309
    body+=text(mid,ty,"Build. Host. Secure. Automate.",23 if mobile else 38,INK,700,"middle")
    lines=["Custom software, web platforms and hosting.","Security and maintainability at the core."] if mobile else ["Custom software, web platforms, hosting and automation.","Security and maintainability at the core."]
    for n,line in enumerate(lines):
        body+=text(mid,ty+(36 if mobile else 39)+n*(24 if mobile else 27),line,17 if mobile else 22,MUTED,500,"middle")
    return h,body+"</g>",defs


def heading(title, w):
    return text(32,48,title,30 if w==480 else 34,INK,700)


def technologies(mobile=False):
    w=480 if mobile else 960
    cols=2 if mobile else 3
    gap=14; margin=32; cw=(w-2*margin-gap*(cols-1))/cols; ch=119
    rows=(len(CORE)+cols-1)//cols
    h=69+rows*(ch+gap)+14
    body=heading("Core technologies",w)
    for n,(category,label,slugs) in enumerate(CORE):
        x=margin+(n%cols)*(cw+gap);y=68+(n//cols)*(ch+gap)
        color="#"+BY_SLUG[slugs[0]]["color"]
        body+=f'<g transform="translate({x} {y})"><rect width="{cw}" height="{ch}" rx="8" fill="#24272d" stroke="#393e45"/><rect x="0" y="0" width="{cw}" height="3" rx="1.5" fill="{color}"/>'
        for k,slug in enumerate(slugs):
            ix=cw/2-27 if len(slugs)==1 else cw/2-57+k*60
            body+=icon(BY_SLUG[slug],ix,10,40)
        body+=text(cw/2,85,label,19 if mobile else 23,INK,700,"middle")+text(cw/2,105,category,14 if mobile else 15,MUTED,500,"middle")+"</g>"
    return h,body


CAPS=[
 ("Software & web",["Custom applications, websites,", "APIs and integrations."]),
 ("Infrastructure & hosting",["Managed systems, hosting,", "networks and cloud services."]),
 ("Automation",["Connected workflows and", "repeatable software delivery."]),
 ("Security & reliability",["Hardening, backups and", "operational resilience."]),
]


def capabilities(mobile=False):
    w=480 if mobile else 960
    h=384 if mobile else 248
    body=heading("What we build",w)
    for n,(title,lines) in enumerate(CAPS):
        x=32 if mobile else 32+(n%2)*458
        y=76+n*76 if mobile else 76+(n//2)*82
        body+=f'<circle cx="{x+5}" cy="{y+13}" r="3.5" fill="{ORANGE}"/>'
        body+=text(x+18,y+19,title,22 if mobile else 24,INK,700)
        body+=text(x+18,y+42," ".join(lines),16 if mobile else 17,MUTED)
    return h,body


def connect(mobile=False):
    w,h=(480,143) if mobile else (960,132)
    body=heading("Build with us",w)
    body+=text(32,80,"Have a project or want to collaborate?",19,MUTED)
    body+=text(32,112,"info@geekpowered.com",22,"#ff885f",700)
    return h,body


def compose(portfolio_svg, portfolio_height, project_titles, mobile=False):
    w=480 if mobile else 960
    hh,head,defs=header(mobile)
    ch,caps=capabilities(mobile)
    th,tech=technologies(mobile)
    fh,footer=connect(mobile)
    sections=[(hh,head),(ch,caps),(th,tech),(portfolio_height,portfolio_svg),(fh,footer)]
    total=sum(h for h,_ in sections)
    out=[]; y=0
    for i,(height,body) in enumerate(sections):
        if i:
            # Short accent notch and restrained horizontal rule align to the spine.
            out.append(f'<path d="M5 {y+1}H29" stroke="{ORANGE}" stroke-width="3"/><path d="M32 {y+1}H{w-32}" stroke="#393e45"/>')
        out.append(f'<g transform="translate(0 {y})">{body}</g>')
        y+=height
    title="Geek Powered — Build. Host. Secure. Automate. What we build: software, infrastructure, automation and security. Core technologies: "+", ".join(label for _,label,_ in CORE)+". Portfolio: "+"; ".join(project_titles)+". Build with us: info@geekpowered.com."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{total}" viewBox="0 0 {w} {total}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title><defs>{defs}<clipPath id="frame"><rect width="{w}" height="{total}" rx="12"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{total}" fill="{BG}"/>{"".join(out)}<path d="M3 0V{total}" stroke="{ORANGE}" stroke-width="6"/></g>
</svg>
'''
