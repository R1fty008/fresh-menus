"""Draws every picture of the mod with code and lists them for the game.

Pictures are drawn at twice the grid, which is one to one at 2560 x 1440.
"""
import io

import numpy as np
from PIL import Image, ImageDraw

import style as s

SHEET = "FreshMenusArt"
PAGE = "FreshMenusPage"
END, MIDDLE = 28, 128        # width of a button's ends and of its repeated middle


class Sheet:
    """Packs small pictures on one texture, each with its edge repeated around
    it so that stretching never mixes in a neighbour."""

    def __init__(self, name, size):
        self.name, self.im = name, Image.new("RGBA", size, (0, 0, 0, 0))
        self.x = self.y = self.deep = 0
        self.list = []

    def add(self, name, im, size=None):
        pad = 2
        if self.x + im.width + 2 * pad > self.im.width:
            self.x, self.y, self.deep = 0, self.y + self.deep, 0
        x, y = self.x + pad, self.y + pad
        assert y + im.height + pad <= self.im.height, "the art sheet is full"
        for n in range(pad, 0, -1):
            for dx, dy in ((-n, 0), (n, 0), (0, -n), (0, n)):
                self.im.paste(im, (x + dx, y + dy))
        self.im.paste(im, (x, y))
        self.list.append((name, (x, y, x + im.width, y + im.height)))
        self.x += im.width + 2 * pad
        self.deep = max(self.deep, im.height + 2 * pad)

    def ini(self):
        return "".join(
            "MappedImage %s\r\n  Texture = %s.tga\r\n  TextureWidth = %d\r\n  TextureHeight = %d\r\n"
            "  Coords = Left:%d Top:%d Right:%d Bottom:%d\r\n  Status = NONE\r\nEnd\r\n\r\n"
            % (n, self.name, *self.im.size, *c) for n, c in self.list)

    def tga(self):
        f = io.BytesIO()
        self.im.save(f, "TGA")
        return f.getvalue()


def mix(a, b, part):
    return tuple(round(x + (y - x) * part) for x, y in zip(a, b))


# kind: colour of the mark, and of the line around it when nothing happens
KINDS = {"Plain": ((122, 120, 94, 255), s.LINE), "Main": (s.AMBER, s.AMBER), "Red": (s.RED, s.LINE)}


def button(kind, state, high):
    """One whole button. Each state has its own shape as well as its own colour:
    normal has a thin mark, hover a thick one with an arrow, pressed a double
    frame, and switched off has slanted stripes."""
    mark, line = KINDS[kind]
    wide = END * 2 + MIDDLE
    im = Image.new("RGBA", (wide, high))
    d = ImageDraw.Draw(im)
    hot = s.RED if kind == "Red" else s.AMBER
    frame = lambda n, c, w=2: d.rectangle((n, n, wide - 1 - n, high - 1 - n), outline=c, width=w)
    if state == "Normal":
        d.rectangle((0, 0, wide, high), fill=(50, 40, 20, 240) if kind == "Main" else (27, 29, 20, 240))
        frame(0, line)
        d.rectangle((0, 0, 5, high), fill=mark)
    elif state == "Hover":
        d.rectangle((0, 0, wide, high), fill=mix(hot, s.INK, .68)[:3] + (250,))
        frame(0, hot)
        d.rectangle((0, 0, 9, high), fill=hot)
        mid = high // 2
        d.polygon([(10, mid - 9), (19, mid), (10, mid + 9)], fill=hot)
    elif state == "Pressed":
        d.rectangle((0, 0, wide, high), fill=mix(hot, s.INK, .84)[:3] + (255,))
        frame(0, hot)
        frame(5, hot)
        d.rectangle((0, 0, 9, high), fill=hot)
    else:
        d.rectangle((0, 0, wide, high), fill=(15, 16, 12, 225))
        for x in range(-high, END, 9):
            d.line((x, high, x + high, 0), fill=(60, 60, 48, 255), width=2)
        d.rectangle((END - 8, 0, wide, high), fill=(15, 16, 12, 225))
        frame(0, (48, 49, 38, 255))
    return im


def tick(state, on):
    im = Image.new("RGBA", (40, 40))
    d = ImageDraw.Draw(im)
    line = {"Normal": s.LINE, "Hover": s.AMBER, "Off": s.FAINT}[state]
    d.rectangle((0, 0, 39, 39), fill=s.WELL, outline=line, width=3)
    if on:
        c = s.OFF if state == "Off" else s.AMBER
        d.line((9, 20, 17, 29, 31, 10), fill=c, width=6)
    return im


def arrow(size, way, colour, back=(27, 29, 20, 255), line=s.LINE, reach=None):
    big = 4
    w, h = size[0] * big, size[1] * big
    im = Image.new("RGBA", (w, h), back)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=line, width=big)
    r = (reach or size[0] * .24) * big
    cx, cy, k = w / 2, h / 2, -1 if way == "up" else 1
    d.polygon([(cx - r, cy - k * r / 2), (cx + r, cy - k * r / 2), (cx, cy + k * r * .7)], fill=colour)
    return im.resize(size, Image.LANCZOS)


def contours(im, seed, line=(36, 39, 27, 255), strong=(50, 53, 37, 255), step=2 / 2.2):
    """Draws the height lines of an invented piece of land. Every fifth is stronger."""
    w, h = im.size
    pick = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype("f4") / 1440
    land = np.zeros((h, w), "f4")
    for n in range(26):
        cx, cy = pick.uniform(-.2, w / 1440 + .2), pick.uniform(-.2, 1.2)
        wide, deep, turn = pick.uniform(.12, .5), pick.uniform(.1, .3), pick.uniform(0, np.pi)
        u = (x - cx) * np.cos(turn) + (y - cy) * np.sin(turn)
        v = (y - cy) * np.cos(turn) - (x - cx) * np.sin(turn)
        land += pick.choice([-.7, 1, 1]) * pick.uniform(3, 9) * np.exp(-(u / wide) ** 2 - (v / deep) ** 2)
    land /= step
    gy, gx = np.gradient(land)
    slope = np.hypot(gx, gy) + 1e-5
    out = np.asarray(im).astype("f4")
    for every, colour, thick in ((1, line, 1.6), (5, strong, 2.2)):
        away = np.abs(land / every - np.round(land / every)) * every / slope
        part = np.clip(thick / 2 + .5 - away, 0, 1)[..., None] * (slope > 2e-4)[..., None]
        out = out * (1 - part) + np.array(colour, "f4") * part
    out[..., 3] = np.asarray(im)[..., 3]
    return Image.fromarray(out.round().astype("u1"), "RGBA")


def left_page(size):
    """The strip behind the main menu: a field map's edge, with its scale marks."""
    w, h = size
    im = contours(Image.new("RGBA", size, (14, 16, 11, 232)), 7, (27, 29, 20, 255), (35, 38, 27, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((w - 40, 0, w, h), fill=(10, 11, 8, 240))
    d.line((w - 41, 0, w - 41, h), fill=s.FAINT, width=2)
    for n, y in enumerate(range(0, h, 18)):
        long = 24 if n % 4 == 0 else 10
        d.line((w - 3 - long, y, w - 3, y), fill=s.LINE if n % 4 == 0 else s.FAINT, width=2)
    d.rectangle((w - 3, 0, w, h), fill=s.LINE)
    return im


def map_sheet(seed, boxes=()):
    """A whole screen drawn as a map sheet: height lines inside a margin with
    scale marks. `boxes` are in grid units."""
    w, h = s.GRID[0] * 2, s.GRID[1] * 2
    im = contours(Image.new("RGBA", (w, h), (14, 16, 11, 255)), seed)
    d = ImageDraw.Draw(im)
    m = 40
    for box in ((0, 0, w, m), (0, h - m, w, h), (0, 0, m, h), (w - m, 0, w, h)):
        d.rectangle(box, fill=s.BACK)
    for n, x in enumerate(range(m, w - m + 1, 20)):
        long, c = (16, s.LINE) if n % 4 == 0 else (8, s.FAINT)
        d.line((x, m - long, x, m), fill=c, width=2)
        d.line((x, h - m, x, h - m + long), fill=c, width=2)
    for n, y in enumerate(range(m, h - m + 1, 20)):
        long, c = (16, s.LINE) if n % 4 == 0 else (8, s.FAINT)
        d.line((m - long, y, m, y), fill=c, width=2)
        d.line((w - m, y, w - m + long, y), fill=c, width=2)
    d.rectangle((m, m, w - m, h - m), outline=s.LINE, width=2)
    for l, t, r, b in boxes:
        d.rectangle((l * 2, t * 2, r * 2, b * 2), fill=s.WELL[:3] + (255,), outline=s.LINE, width=2)
    return im.resize((1820, 1024), Image.LANCZOS)


def art_sheet():
    a = Sheet(SHEET, (1024, 1024))
    for size, high in (("Tall", s.TALL * 2), ("Short", s.SHORT * 2)):
        for kind in KINDS:
            for state in ("Normal", "Hover", "Pressed", "Off"):
                if state == "Off" and kind != "Plain":
                    continue
                im, n = button(kind, state, high), "Fresh%s%s%s" % (size, kind, state)
                a.add(n + "L", im.crop((0, 0, END, high)))
                a.add(n + "M", im.crop((END, 0, END + MIDDLE, high)))
                a.add(n + "R", im.crop((END + MIDDLE, 0, END * 2 + MIDDLE, high)))
    for state in ("Normal", "Hover", "Off"):
        a.add("FreshTick%sNo" % state, tick(state, False))
        a.add("FreshTick%sYes" % state, tick(state, True))
    for way in ("up", "down"):
        n = way.capitalize()
        a.add("FreshScroll" + n, arrow((21, 22), way, s.TEXT))
        a.add("FreshScroll%sHover" % n, arrow((21, 22), way, s.AMBER, (62, 48, 22, 255), s.AMBER))
        a.add("FreshScroll%sOff" % n, arrow((21, 22), way, s.FAINT, (15, 16, 12, 255), s.FAINT))
    for n, c, b, l in (("", s.TEXT, (27, 29, 20, 255), s.LINE), ("Hover", s.AMBER, (62, 48, 22, 255), s.AMBER),
                       ("Off", s.FAINT, (15, 16, 12, 255), s.FAINT)):
        a.add("FreshDrop" + n, arrow((21, 44), "down", c, b, l))
        thumb = Image.new("RGBA", (21, 22), b)
        d = ImageDraw.Draw(thumb)
        d.rectangle((0, 0, 20, 21), outline=l)
        for y in (7, 10, 13):
            d.line((6, y, 14, y), fill=c)
        a.add("FreshThumb" + n, thumb)
        # The typing part of a drop-down list. Without these four the game would stop.
        well = {"": s.WELL, "Hover": s.WELL, "Off": (15, 16, 12, 225)}[n]
        field = Image.new("RGBA", (40, 48), well)
        ImageDraw.Draw(field).rectangle((0, 0, 39, 47), outline=l)
        for part, x, w in (("L", 0, 4), ("M", 4, 32), ("R", 36, 4), ("S", 10, 4)):
            a.add("FreshField%s%s" % (n, part), field.crop((x, 0, x + w, 48)))
    # The button that sends a chat line: a return arrow.
    for state in ("Normal", "Hover", "Pressed"):
        im = button("Plain", state, 56)
        im = Image.alpha_composite(im.crop((0, 0, 72, 56)), Image.new("RGBA", (72, 56)))
        d = ImageDraw.Draw(im)
        c = s.TEXT if state == "Normal" else s.AMBER
        d.line((52, 16, 52, 32, 30, 32), fill=c, width=4)
        d.polygon([(34, 23), (34, 41), (22, 32)], fill=c)
        d.line((70, 0, 70, 55), fill=s.LINE if state == "Normal" else s.AMBER, width=2)
        a.add("FreshSend" + state, im)
    # The chosen row of a list: a solid mark on the left, and a frame.
    row = Image.new("RGBA", (12 + 64 + 12, 32), (74, 56, 24, 255))
    d = ImageDraw.Draw(row)
    d.rectangle((0, 0, row.width - 1, 31), outline=s.AMBER)
    d.rectangle((0, 0, 3, 31), fill=s.AMBER)
    for n, x, w in (("L", 0, 12), ("M", 12, 64), ("R", 76, 12), ("S", 20, 4)):
        a.add("FreshRow" + n, row.crop((x, 0, x + w, 32)))
    # Sliders: full steps are tall, empty steps are a low line.
    for n, c, top in (("Full", s.AMBER, 0), ("FullHover", (255, 200, 110, 255), 0), ("Empty", s.LINE, 6)):
        im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
        ImageDraw.Draw(im).rectangle((0, top, 7, 7), fill=c)
        a.add("FreshStep" + n, im)
    for n, c in (("Bar", s.AMBER), ("Clear", s.NONE), ("Shade", s.SHADE)):
        a.add("Fresh" + n, Image.new("RGBA", (8, 16), c))
    return a


def make(write):
    sheets = [art_sheet()]
    page = Sheet(PAGE, (1024, 2048))
    page.add("FreshLeftPage", left_page((800, 1440)))
    sheets.append(page)
    for sheet, name, seed, boxes in (
            ("FreshMenusSheet", "FreshSheet", 3, ()),
            # The game asks for this one by name after a Generals Challenge battle.
            ("FreshMenusWhole", "GeneralsChallengeWinLoss", 3, [(478, 138, 801, 461), (240, 478, 1040, 582)])):
        whole = Sheet(sheet, (2048, 1024))
        whole.im.paste(map_sheet(seed, boxes), (0, 0))
        whole.list.append((name, (0, 0, 1820, 1024)))
        sheets.append(whole)
    write("data/ini/mappedimages/handcreated/zzfreshmenus.ini", "".join(x.ini() for x in sheets))
    for x in sheets:
        write("art/textures/%s.tga" % x.name, x.tga())
    write("data/english/headertemplate/freshmenus.ini", "".join(
        'HeaderTemplate %s\r\n  Font = "%s"\r\n  Point = %d\r\n  Bold = %s\r\nEnd\r\n\r\n'
        % (n, f, p, "Yes" if b else "No") for n, (f, p, b) in s.LETTERS.items()))
