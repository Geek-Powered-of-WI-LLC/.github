"""An imaginary Wisconsin lakeshore at dusk, drawn in SVG at build time."""
from random import Random


def pine(x, y, height, ink):
    return (f'<g transform="translate({x} {y}) scale({height/100:.3f})" fill="{ink}">'
            '<path d="M0-100 -11-70 -6-72 -18-51 -10-54 -22-30 -13-34 -29-8 -3-13 -3 0H3V-13L27-8 14-34 23-29 10-54 17-51 6-72 11-69Z"/></g>')


def shop(x, width, height, wall, roof, rng):
    """A street of lit brick storefronts. The lower panes reflect in the water."""
    y = 243 - height
    facade = (f'<path fill="{wall}" d="M{x} 243v-{height}h{width}v{height}Z"/>'
              f'<path fill="#202038" d="M{x+width-6} {y}h6v{height}h-6Z"/>')
    if roof:
        facade += f'<path d="M{x-3} {y}l{width//2+3}-14 {width//2+3} 14Z" fill="#27223a"/>'
    else:
        facade += f'<path d="M{x-1} {y}h{width+2}m-1 5h-{width}" stroke="#261e36" stroke-width="2"/>'
    for wx in range(x+5, x+width-10, 9):
        for wy in range(230, y+6, -13):
            pane = rng.choice(("#ffda89", "#ff9968", "#ffbd69", "#38293b", "#211f38"))
            facade += f'<path fill="{pane}" d="M{wx} {wy}h5v8h-5Z"/>'
    return facade


def town(compact):
    # A fixed seed keeps offline builds and content-addressed URLs stable.
    rng = Random(27)
    scene = []
    for x in range(10, 795, 17):
        y = rng.randrange(4, 93)
        scene.append(f'<circle cx="{x}" cy="{y}" r="{rng.choice((.6,.9,1.3))}" fill="#ffe5c1" opacity=".65"/>')
    scene.append('''<circle cx="553" cy="163" r="98" fill="#ffd478" opacity=".11"/>
<circle cx="553" cy="163" r="73" fill="#ffcf7b" opacity=".19"/>
<circle cx="553" cy="163" r="54" fill="#fff0ab"/>
<g fill="#ffd59b" opacity=".72">
<path d="M398 138h188l-60-4-12-5-27-2-24 5Z"/>
<path d="M543 154h140l-17-3-35-1-24-3-39 5Z"/>
<path d="M607 100h178l-62-4-22-6-19 3-19 3Z"/></g>
<g fill="none" stroke="#352139" stroke-width="2" stroke-linecap="round">
<path d="M462 89q7-1 12 5 3-8 12-10M488 70q4 0 8 4 3-6 10-7M515 88q3 0 7 4 2-5 7-6"/></g>
<path d="M0 196Q180 122 340 168T532 183Q609 152 683 166T800 147V246H0Z" fill="#c46155"/>
<path d="M0 148Q140 107 296 175T510 204Q563 178 659 182T800 160V246H0Z" fill="#87445a"/>
<path d="M0 174Q135 163 268 190T504 223Q677 201 800 172V250H0Z" fill="#513555"/>''')
    for x in range(308, 816, 8):
        scene.append(pine(x, 236, rng.randrange(17, 46), "#513555"))
    scene.append('''<g stroke="#30223a" stroke-width="3" fill="none">
<path d="M660 212l12-102h30l13 102M670 142l40 42m-5-42-41 42M686 122v85" />
<path d="M666 144h42m-48 43h54M687 79V60" stroke-width="2"/></g>
<path d="M660 86l27-13 27 13v27l-13 12h-27l-14-12Z" fill="#33273c"/>
<path d="M660 86l27-13-13 13v26l5 13h-5l-14-12Z" fill="#b45b53"/>
<path d="M657 87h60m-59 24h58" stroke="#201b32" stroke-width="3"/>
<circle cx="687" cy="60" r="2.5" fill="#ffab64"/>
<path fill="#31253e" d="M590 223v-45h5v-20l7-27 7 27v20h5v45Z"/>
<circle cx="602" cy="168" r="4" fill="#ffcf80"/>''')
    for x in range(392, 796, 26):
        scene.append(shop(x, 26, rng.randrange(24, 46), "#654058", True, rng))
    x = 427
    for i, w in enumerate((35, 44, 32, 41, 42, 40, 47, 35, 36, 39)):
        scene.append(shop(x, w, rng.randrange(30, 60), ("#8e4651", "#462941", "#693747")[i%3], i%3 == 0, rng))
        x += w
    scene.append('''<path fill="url(#lake)" d="M0 242H800V330H0Z"/>
<path d="M0 244H800" stroke="#231f39" stroke-width="6"/>''')
    for x in (460, 488, 516, 531, 545, 554, 565, 580, 612, 662, 679, 720, 745):
        for j in range(10):
            y = 249+j*6+rng.randrange(4)
            right = rng.randrange(5, 33)
            color = "#ffe798" if 510 < x < 595 else "#ff8e61"
            scene.append(f'<path d="M{x-right//2+rng.randrange(-11,12)} {y}h{right}" stroke="{color}" '
                         f'stroke-width="{rng.choice((1,2,3))}" opacity="{rng.randrange(2,9)/10}"/>')
    scene.append('<path fill="#161b30" d="M0 190Q243 167 370 228L474 265 387 276 506 299 535 323H0ZM800 195L751 223 713 252 671 261 744 266 689 298 593 322H800Z"/>')
    left = ((356,236,121),(391,246,79)) if compact else ((397,246,98),(423,254,56))
    for x, y, h in (*left, (454,260,28),
                    (722,247,70),(748,236,128),(783,220,176),(799,235,101)):
        scene.append(pine(x, y+5, h, "#161b30"))
    return "".join(scene)


def lakeshore(width):
    """Reframe the same shoreline below the lettering on small screens."""
    compact = width <= 300
    height = {800: 320, 500: 220, 300: 357, 240: 309}[width]
    scale = width/(492 if compact else 800)
    origin = height-320*scale
    defs = f"""<linearGradient id="sky" x2="0" y2="1">
<stop stop-color="#181b36"/><stop offset=".25" stop-color="#583557"/>
<stop offset=".43" stop-color="#e76f56"/><stop offset=".61" stop-color="#ffad58"/></linearGradient>
<linearGradient id="lake" x2="0" y2="1"><stop stop-color="#d5685c"/><stop offset="1" stop-color="#343152"/></linearGradient>
<linearGradient id="shade" x2="{'0' if compact else '1'}" y2="{'1' if compact else '0'}">
<stop stop-color="#14192e"/><stop offset="{'.40' if compact else '.28'}" stop-color="#171b30" stop-opacity=".96"/>
<stop offset="{'.65' if compact else '.56'}" stop-color="#171b30" stop-opacity="0"/></linearGradient>
<clipPath id="cover"><rect width="{width}" height="{height}" rx="12"/></clipPath>"""
    body = (f'<rect width="{width}" height="{height}" fill="#181b36"/>'
            f'<g transform="translate({width-800*scale:.2f} {origin:.2f}) scale({scale:.6f})">'
            f'<rect width="800" height="320" fill="url(#sky)"/>{town(compact)}</g>'
            f'<rect width="{width}" height="{height}" fill="url(#shade)"/>')
    return height, defs, body
