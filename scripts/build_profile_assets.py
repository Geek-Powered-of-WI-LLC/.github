"""Frame the same small Wisconsin illustration at three GitHub column widths."""
from base64 import b64encode
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
# Viewport, left edge of the landscape, logo inset, and sky shading stops.
# The narrow crop keeps the sun clear of the logo and trims the far trees.
FRAMES = {
    "": (800, 0, 52, ".26", ".59"),
    "-tablet": (600, -162, 27, ".30", ".55"),
    "-mobile": (440, -289, 17, ".38", ".52"),
}


def banner(suffix):
    width, shift, left, fall, end = FRAMES[suffix]
    template = (ROOT / "assets-source/ridge.svg").read_text(encoding="utf-8")
    logo = (ROOT / "profile/assets/logo.png").read_bytes()
    artwork = (template.replace("__WIDTH__", str(width))
               .replace("__SHIFT__", str(shift))
               .replace("__FALL__", fall).replace("__END__", end)
               .replace("__LEFT__", str(left))
               .replace("__LOGO__", b64encode(logo).decode("ascii")))
    ET.fromstring(artwork)
    return artwork
