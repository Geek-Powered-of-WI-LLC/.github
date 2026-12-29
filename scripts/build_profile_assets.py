"""Build the self-contained profile graphics from the checked-in logo and icon paths."""
import base64
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "profile/assets"
ICONS = json.loads((ROOT / "assets-source/technologies.json").read_text())
LOGO = base64.b64encode((ASSETS / "logo.png").read_bytes()).decode()
INK, MUTED, ORANGE, BG = "#f5f3ef", "#bbc1c9", "#f05423", "#181a1e"


def svg(w, h, title, body, defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<defs>{defs}</defs>
<rect width="{w}" height="{h}" rx="12" fill="{BG}"/>
{body}
</svg>
'''


def text(x, y, content, size=20, color=INK, weight=500, anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(content)}</text>'


def icon(i, x, y, size):
    color = "#" + i["color"]
    # Solid brand-color glyph; light backing for dark marks, dark backing for bright marks.
    lum = sum(int(color[j:j+2],16)*v for j,v in [(1,.2126),(3,.7152),(5,.0722)])
    plate = "#e9e7e2" if lum < 135 else "#292d33"
    return (f'<rect x="{x}" y="{y}" width="{size+14}" height="{size+14}" rx="8" fill="{plate}"/>'
            f'<g transform="translate({x+7} {y+7}) scale({size/i.get('viewBoxSize',24)})"><path fill="{color}" d="{i["path"]}"/></g>')


def header(mobile=False):
    w,h = (480,350) if mobile else (960,382)
    mid=w/2
    panelw=270 if mobile else 356
    logo_w=216 if mobile else 276
    logo_h=logo_w*315/500
    # Two independently offset rows share the same right-to-left seamless loop.
    cardw,step=144,154
    span=step*len(ICONS)
    rows=[]
    row_defs=[]
    for row,y in enumerate((31,125) if mobile else (40,142)):
        order=ICONS[row*8:]+ICONS[:row*8]
        cards=[]
        for n,i in enumerate(order):
            x=n*step
            cards.append(f'<g transform="translate({x} {y})"><rect width="{cardw}" height="78" rx="10" fill="#252930" stroke="#3b4048"/>{icon(i,(cardw-38)/2,8,24)}{text(80,64,i["label"],12,MUTED,700,"middle")}</g>')
        seq="".join(cards)
        row_defs.append(f'<g id="row{row}">{seq}</g>')
        rows.append(f'<g transform="translate({-row*77} 0)"><g class="flow"><use xlink:href="#row{row}"/><use xlink:href="#row{row}" x="{span}"/></g></g>')
    defs=f'''<linearGradient id="fade"><stop stop-color="#000"/><stop offset=".15" stop-color="#fff"/><stop offset=".85" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="edges"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
<clipPath id="crop"><rect width="{w}" height="{h}" rx="12"/></clipPath>
<style>@keyframes stream{{from{{transform:translateX(0px)}}to{{transform:translateX(-{span}px)}}}} .flow{{animation:stream {len(ICONS)*2.2}s linear infinite}} @media(prefers-reduced-motion:reduce){{.flow{{animation:none}}}}</style>{"".join(row_defs)}'''
    y=20
    body=f'<g clip-path="url(#crop)"><g mask="url(#edges)" opacity=".72">{"".join(rows)}</g>'
    body+=f'<rect x="{mid-panelw/2}" y="{y}" width="{panelw}" height="{logo_h+40}" rx="18" fill="#181a1e" stroke="#3a3e44"/>'
    body+=f'<image x="{mid-logo_w/2}" y="{y+17}" width="{logo_w}" height="{logo_h}" xlink:href="data:image/png;base64,{LOGO}"/>'
    ty=238 if mobile else 266
    body+=f'<rect x="{mid-31}" y="{ty-47}" width="62" height="4" rx="2" fill="{ORANGE}"/>'
    body+=text(mid,ty,"Build. Host. Secure. Automate.",23 if mobile else 38,INK,700,"middle")
    if mobile:
        for n,line in enumerate(["Custom software, web platforms and hosting.","Security and maintainability at the core."]):
            body+=text(mid,ty+45+n*24,line,17,MUTED,500,"middle")
    else:
        body+=text(mid,ty+42,"Custom software, web platforms, hosting and automation.",22,MUTED,500,"middle")
        body+=text(mid,ty+68,"Security and maintainability at the core.",22,MUTED,500,"middle")
    return svg(w,h,"Geek Powered — Build. Host. Secure. Automate. Custom software, web platforms, hosting and automation.",body+"</g>",defs)


def heading(title, subtitle, w):
    return (f'<rect x="24" y="26" width="5" height="34" rx="2" fill="{ORANGE}"/>'
            +text(41,53,title,29 if w==480 else 34,INK,700)
            +text(25,83,subtitle,16 if w==480 else 19,MUTED))


def technologies(mobile=False):
    w=480 if mobile else 960
    cols=3 if mobile else 7
    gap=8; margin=24; cw=(w-2*margin-gap*(cols-1))/cols; ch=91
    rows=(len(ICONS)+cols-1)//cols
    h=103+rows*(ch+gap)+17
    body=heading("Technologies","Tools we build and operate with.",w)
    for n,i in enumerate(ICONS):
        x=margin+(n%cols)*(cw+gap); y=102+(n//cols)*(ch+gap)
        color="#"+i["color"]
        body+=f'<g transform="translate({x} {y})"><rect width="{cw}" height="{ch}" rx="7" fill="#24272d"/><rect x="0" y="0" width="{cw}" height="3" rx="1.5" fill="{color}"/>'
        body+=icon(i,cw/2-28,8,42)+text(cw/2,78,i["label"],14 if i["label"]=="GitHub Actions" else 16 if i["label"]=="WooCommerce" else 17,INK,700,"middle")+"</g>"
    return svg(w,h,"Technologies: "+", ".join(i["label"] for i in ICONS),body)


CAPS=[
 ("Software & web",["Custom applications, websites,","APIs and integrations."]),
 ("Infrastructure & hosting",["Managed systems, hosting,","networks and cloud services."]),
 ("Automation",["Connected workflows and","repeatable software delivery."]),
 ("Security & reliability",["Hardening, backups and","operational resilience."]),
]

def capabilities(mobile=False):
    w=480 if mobile else 960
    h=426 if mobile else 292
    body=heading("What we build","Practical technology for real organizations.",w)
    for n,(title,lines) in enumerate(CAPS):
        x=25 if mobile else 25+(n%2)*466
        y=108+n*77 if mobile else 110+(n//2)*86
        body+=f'<path d="M{x} {y}h{w-50 if mobile else 443}" stroke="#3d4148"/>'
        body+=f'<circle cx="{x+9}" cy="{y+21}" r="4" fill="{ORANGE}"/>'
        body+=text(x+23,y+27,title,22 if mobile else 24,INK,700)
        body+=text(x+23,y+50," ".join(lines),16 if mobile else 17,MUTED)
    return svg(w,h,"What we build: "+"; ".join(title+": "+" ".join(lines) for title,lines in CAPS),body)


def connect(mobile=False):
    w,h=(480,166) if mobile else (960,138)
    body=f'<rect x="24" y="24" width="5" height="36" rx="2" fill="{ORANGE}"/>'+text(42,53,"Build with us",30 if mobile else 36,INK,700)
    body+=text(25,83,"Have a project or want to collaborate?",19,MUTED)
    body+=text(25,124 if mobile else 112,"Start a conversation  →",23,"#ff885f",700)
    return svg(w,h,"Build with us. Have a project or want to collaborate? Email Geek Powered.",body)


def main():
    for name,fn in (("header",header),("technologies",technologies),("capabilities",capabilities),("connect",connect)):
        for mobile in (False,True):
            (ASSETS/(name+("-mobile" if mobile else "")+".svg")).write_text(fn(mobile))


if __name__=="__main__":
    main()
