"""Render the component layout for each width of the GitHub profile."""
from base64 import b64encode
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets-source"
MARKS = {item["slug"]: item for item in json.loads((SOURCE / "technologies.json").read_text())}
# Board width, height, logo width, chip offset from centre and routing scale.
FRAMES = {
    "": (840, 192, 216, 188, 1),
    "-tablet": (620, 172, 194, 166, .81),
    "-mobile": (360, 144, 174, 139, .66),
}


def banner(suffix):
    width, height, logo, inset, scale = FRAMES[suffix]
    template = (SOURCE / "board.svg").read_text(encoding="utf-8")
    paths, chips = [], []
    for direction, tools in [(-1, ("python", "vuedotjs", "php")),
                             (1, ("docker", "linux", "modelcontextprotocol"))]:
        x = inset * direction
        paths.append(f'<use href="#bus" transform="translate({x} 0) scale({-direction*scale} {scale})"/>')
        for tool, (dx, dy) in zip(tools, [(0, 0), (116, -48), (116, 48)]):
            if dx and suffix == "-mobile":
                continue
            mark = MARKS[tool]
            size = 34 if tool in ("docker", "php") else 30
            ratio = size / mark.get("viewBoxSize", 24)
            chips.append(f'<g transform="translate({x+direction*dx*scale:g} {dy*scale:g}) scale({scale})">'
                         f'<use href="#chip"/><path fill="#d3dde7" d="{mark["path"]}" '
                         f'transform="translate({-size/2} {-size/2}) scale({ratio})"/></g>')
    values = dict(W=width, H=height, X=width/2, Y=height/2, R=logo/2, TOP=logo*.30,
                  SIZE=logo, LH=logo*.63, TRACES="\n".join(paths), CHIPS="\n".join(chips),
                  LOGO=b64encode((ROOT / "profile/assets/logo.png").read_bytes()).decode("ascii"))
    for name, value in values.items():
        template = template.replace(f"__{name}__", str(value))
    ET.fromstring(template)
    return template


# A single source for the printed captions and the image alternative.
AREAS = (
    ("workstation", "Software", "PHP · Vue · Go"),
    ("agent", "AI agents", "Python · MCP"),
    ("data", "Integrations", "SQL · APIs"),
    ("servers", "Infrastructure", "Linux · Proxmox"),
)
ALT = ". ".join(f"{name} with {tools.replace(' · ', ', ')}" for _, name, tools in AREAS) + "."
# Width, columns, cell height, illustration scale, title and tool sizes
LAYOUTS = {
    "": (800, 4, 129, .81, 19, 16),
    "-compact": (620, 4, 124, .76, 18, 15),
    "-tablet": (456, 2, 119, .69, 18, 16),
    "-mobile": (300, 2, 113, .64, 17, 15),
    "-narrow": (240, 2, 104, .56, 15, 14),
}


def equipment(suffix):
    width, columns, pitch, scale, title, body = LAYOUTS[suffix]
    gap = 9 if columns == 2 else 0
    height = pitch * (len(AREAS) // columns) + gap - 8
    art, labels = [], []
    for index, (icon, name, tools) in enumerate(AREAS):
        row, col = divmod(index, columns)
        x, y = (col + .5) * width / columns, row * (pitch + gap)
        art.append(f'<use href="#{icon}" transform="translate({x-39*scale:g} {y+4}) scale({scale})"/>')
        if col and not row:
            edge = col * width / columns
            art.append(f'<path d="M{edge:g} 10v{height-19}" stroke="var(--line)" stroke-width="1"/>')
        labels.append(f'<text x="{x:g}" y="{y+pitch-body-21}" font-size="{title}" '
                      f'font-weight="600" fill="var(--ink)">{escape(name)}</text>')
        labels.append(f'<text x="{x:g}" y="{y+pitch-14}" font-size="{body}" '
                      f'fill="var(--copy)">{escape(tools)}</text>')
    template = (SOURCE / "equipment.svg").read_text(encoding="utf-8")
    return (template.replace("__W__", str(width)).replace("__H__", str(height))
            .replace("__TITLE__", escape(ALT)).replace("__ILLUSTRATIONS__", "\n".join(art))
            .replace("__LABELS__", "\n".join(labels)))

# GitHub adds a sidebar at 768px, so the README column gets narrower again.
BOARD_SOURCES = [("-mobile", 480), ("-tablet", 1000)]
TOOLS_SOURCES = [
    ("-narrow", 359), ("-mobile", 469), ("-tablet", 699),
    ("-compact", 767), ("-tablet", 924), ("-compact", 1100),
]
