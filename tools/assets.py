"""Finds layouts, pictures, textures, fonts and text the way the game does.

A build folder (with loose files laid out as in the .big) goes on top of the
original game files.
"""
import io
import json
import os
import re
import struct

from PIL import Image, ImageFont

import bigfile
import wnd
from paths import ORIGINAL

FONT_DIR = r"C:\Windows\Fonts"
# Windows font name: (file, bold file, variation axes as weight and width)
FONTS = {
    "arial": ("arial.ttf", "arialbd.ttf", None),
    "generals": ("arial.ttf", "arialbd.ttf", None),
    "segoe ui": ("segoeui.ttf", "segoeuib.ttf", None),
    "segoe ui semibold": ("seguisb.ttf", "segoeuib.ttf", None),
    "courier new": ("cour.ttf", "courbd.ttf", None),
    "courier": ("cour.ttf", "courbd.ttf", None),
    "times new roman": ("times.ttf", "timesbd.ttf", None),
    "arial unicode ms": ("arial.ttf", "arialbd.ttf", None),
    "bahnschrift": ("bahnschrift.ttf", "bahnschrift.ttf", (400, 100)),
    "bahnschrift condensed": ("bahnschrift.ttf", "bahnschrift.ttf", (400, 75)),
    "bahnschrift semibold condensed": ("bahnschrift.ttf", "bahnschrift.ttf", (600, 75)),
}
# Language.ini sets this; Options.ini may override it.
FONT_ADJUST = 0.7


def font_scale(screen_width):
    """GlobalLanguage::getResolutionFontSizeScale, "ClassicNoCeiling"."""
    return max(1.0, 1 + (screen_width / 800 - 1) * FONT_ADJUST)


class Assets:
    def __init__(self, build=None):
        self.build = build
        with open(os.path.join(ORIGINAL, "textures.json")) as f:
            self.archived = json.load(f)
        self.images = {}
        self._textures, self._cut, self._fonts = {}, {}, {}
        self.load_images()
        self.templates = {}
        for p in self.files("data/english/headertemplate.ini", "data/english/headertemplate"):
            text = open(p, encoding="latin-1").read()
            for m in re.finditer(r'^HeaderTemplate\s+(\S+)\s*\n\s*Font\s*=\s*"([^"]+)".*?'
                                 r'Point\s*=\s*(\d+).*?Bold\s*=\s*(\w+)', text, re.M | re.S):
                self.templates[m[1]] = (m[2], int(m[3]), m[4].lower() == "yes")
        self.text = load_csf(os.path.join(ORIGINAL, "data", "english", "generals.csf"))

    # -- files ----------------------------------------------------------
    def roots(self):
        return [ORIGINAL] + ([self.build] if self.build else [])

    def path(self, inner):
        for root in reversed(self.roots()):
            p = os.path.join(root, *inner.replace("\\", "/").split("/"))
            if os.path.exists(p):
                return p
        return None

    def files(self, single, folder):
        out = [p for p in [self.path(single)] if p]
        names = {}
        for root in self.roots():
            d = os.path.join(root, *folder.split("/"))
            if os.path.isdir(d):
                names.update({n.lower(): os.path.join(d, n) for n in os.listdir(d)
                              if n.lower().endswith(".ini")})
        return out + [names[n] for n in sorted(names)]

    def layout(self, name):
        return wnd.load(self.path("window/%s.wnd" % name))

    # -- pictures -------------------------------------------------------
    def load_images(self):
        base = "data/ini/mappedimages/"
        files = (self.files(base + "-", base + "texturesize_512")
                 + self.files(base + "-", base + "handcreated"))
        for p in files:
            text = re.sub(r";.*", "", open(p, encoding="latin-1").read())
            for m in re.finditer(r"^\s*MappedImage\s+(\S+)(.*?)^\s*End\b", text, re.M | re.S | re.I):
                body = m[2]
                get = lambda k: re.search(k + r"\s*=\s*(\S+)", body, re.I)
                c = re.search(r"Coords\s*=\s*Left:(-?\d+)\s+Top:(-?\d+)\s+Right:(-?\d+)\s+Bottom:(-?\d+)",
                              body, re.I)
                if not (get("Texture") and c and get("TextureWidth")):
                    continue
                self.images[m[1].lower()] = {
                    "name": m[1], "texture": get("Texture")[1],
                    "size": (int(get("TextureWidth")[1]), int(get("TextureHeight")[1])),
                    "box": tuple(int(x) for x in c.groups()),
                    "rotated": "ROTATED" in body.upper(), "file": p}

    def texture_exists(self, name):
        n = os.path.splitext(name.lower())[0]
        if self.build and os.path.exists(os.path.join(self.build, "art", "textures", n + ".tga")):
            return True
        return n + ".dds" in self.archived or n + ".tga" in self.archived

    def texture(self, name):
        n = os.path.splitext(name.lower())[0]
        if n not in self._textures:
            own = self.build and os.path.join(self.build, "art", "textures", n + ".tga")
            if own and os.path.exists(own):
                im = Image.open(own)
            else:
                e = self.archived.get(n + ".dds") or self.archived.get(n + ".tga")
                if not e:
                    raise KeyError("texture " + name)
                im = Image.open(io.BytesIO(bigfile.read(e[0], (e[2], e[3]))))
            self._textures[n] = im.convert("RGBA")
        return self._textures[n]

    def image_size(self, name):
        i = self.images.get(name.lower())
        if not i:
            return (1, 1)
        l, t, r, b = i["box"]
        return (b - t, r - l) if i["rotated"] else (r - l, b - t)

    def image(self, name, size):
        """The picture stretched to this many pixels, or None if unknown."""
        key = (name.lower(), size)
        if key not in self._cut:
            i = self.images.get(name.lower())
            if not i or size[0] < 1 or size[1] < 1:
                return None
            tex = self.texture(i["texture"])
            kx, ky = tex.width / i["size"][0], tex.height / i["size"][1]
            l, t, r, b = i["box"]
            box = (l * kx, t * ky, r * kx, b * ky)
            want = (size[1], size[0]) if i["rotated"] else size
            im = tex.resize(want, Image.BILINEAR, box=box)
            self._cut[key] = im.transpose(Image.ROTATE_90) if i["rotated"] else im
        return self._cut[key]

    # -- text -----------------------------------------------------------
    def font(self, name, points, bold):
        key = (name.lower(), points, bool(bold))
        if key not in self._fonts:
            regular, heavy, axes = FONTS[name.lower()]
            f = ImageFont.truetype(os.path.join(FONT_DIR, heavy if bold else regular),
                                   max(1, points * 96 // 72))
            if axes:
                f.set_variation_by_axes([700 if bold else axes[0], axes[1]])
            self._fonts[key] = f
        return self._fonts[key]

    def window_font(self, w, screen_width):
        """(font, squeeze) of a control, with the same scaling as the engine."""
        t = self.templates.get(wnd.unquote(w.get("HEADERTEMPLATE", "")))
        if t:
            name, points, bold = t[0], int(t[1] * font_scale(screen_width)), t[2]
        else:
            m = re.search(r'NAME:\s*"([^"]+)".*?SIZE:\s*(\d+).*?BOLD:\s*(\d)', w.get("FONT"), re.S)
            name, points, bold = m[1], int(m[2]), m[3] == "1"
        if name.lower() not in FONTS:
            name = "Arial"
        return self.font(name, points, bold), 0.906 if name == "Generals" else 1.0

    def words(self, label):
        s = self.text.get(label.lower())
        return "MISSING: '%s'" % label if s is None else s


def load_csf(path):
    """Read the game's text file into {label in lower case: text}."""
    data = open(path, "rb").read()
    labels = struct.unpack("<I", data[8:12])[0]
    out, p = {}, 24
    for _ in range(labels):
        if data[p:p + 4] != b" LBL":
            break
        pairs, n = struct.unpack("<II", data[p + 4:p + 12])
        label = data[p + 12:p + 12 + n].decode("latin-1").lower()
        p += 12 + n
        for i in range(pairs):
            kind = data[p:p + 4]
            n = struct.unpack("<I", data[p + 4:p + 8])[0]
            raw = bytes(b ^ 0xFF for b in data[p + 8:p + 8 + 2 * n])
            p += 8 + 2 * n
            if i == 0:
                out[label] = raw.decode("utf-16-le")
            if kind == b"WRTS":
                p += 4 + struct.unpack("<I", data[p:p + 4])[0]
    return out
