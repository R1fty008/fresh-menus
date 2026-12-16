"""Draw a menu layout to a picture without starting the game.

  python tools/preview.py menus/mainmenu out.png [--build work/build] [--size 1920x1080]

The drawing rules follow the game's source code (GameWindowManagerScript.cpp
and the W3D gadget files), including the sizes that the engine fixes in pixels.
"""
import argparse

from PIL import Image, ImageDraw

import wnd
from assets import Assets

SCROLL_W, SCROLL_H = 21, 22


class Painter:
    """`sample` is {control: {...}} with made-up contents:

    text, rows (list of rows of (text, colour)), selected, checked, value,
    state ("hover", "pressed"), open (drop-down list is showing), show, hide.
    """

    def __init__(self, assets, size, sample=None, background=None):
        self.a, self.size, self.sample = assets, size, sample or {}
        self.canvas = Image.new("RGBA", size, (70, 74, 62, 255))
        if background:
            self.canvas.paste(background.convert("RGB").resize(size), (0, 0))
        self.later = []
        self.count = 0

    # -- basic drawing --------------------------------------------------
    def rect(self, w):
        (l, t, r, b), (cw, ch) = w.rect, w.creation
        kx, ky = self.size[0] / cw, self.size[1] / ch
        return int(l * kx), int(t * ky), int(r * kx), int(b * ky)

    def blend(self, im, x, y, clip=None):
        self.count += 1
        if clip:
            l, t, r, b = max(x, clip[0]), max(y, clip[1]), min(x + im.width, clip[2]), min(y + im.height, clip[3])
            if r <= l or b <= t:
                return
            im, x, y = im.crop((l - x, t - y, r - x, b - y)), l, t
        l, t = max(0, -x), max(0, -y)
        if l or t:
            im, x, y = im.crop((l, t, im.width, im.height)), max(x, 0), max(y, 0)
        if im.width and im.height and x < self.size[0] and y < self.size[1]:
            self.canvas.alpha_composite(im, (x, y))

    def fill(self, box, c):
        l, t, r, b = box
        if r > l and b > t and c[3]:
            self.blend(Image.new("RGBA", (r - l, b - t), c), l, t)

    def frame(self, box, c):
        l, t, r, b = box
        if c[3]:
            self.fill((l, t, r, t + 1), c)
            self.fill((l, b - 1, r, b), c)
            self.fill((l, t + 1, l + 1, b - 1), c)
            self.fill((r - 1, t + 1, r, b - 1), c)
            self.count -= 3

    def box(self, box, slot):
        self.frame(box, slot[2])
        self.fill((box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1), slot[1])

    def image(self, name, box, clip=None):
        im = name and self.a.image(name, (box[2] - box[0], box[3] - box[1]))
        if im:
            self.blend(im, box[0], box[1], clip)

    def three(self, left, middle, right, box):
        """Left end, repeated middle, right end: ends keep their own pixel width."""
        l, t, r, b = box
        lw, rw, mw = (self.a.image_size(n)[0] for n in (left, right, middle))
        if r - rw <= l + lw:
            self.image(left, (l, t, (l + r) // 2, b))
            self.image(right, ((l + r) // 2, t, r, b))
            return
        x = l + lw
        while x < r - rw:
            self.image(middle, (x, t, x + mw, b), (l + lw, t, r - rw, b))
            x += mw
        self.image(left, (l, t, l + lw, b))
        self.image(right, (r - rw, t, r, b))

    # -- text -----------------------------------------------------------
    def measure(self, text, font):
        f, squeeze = font
        return int(f.getlength(text) * squeeze + .5), sum(f.getmetrics())

    def wrap(self, text, font, width):
        out = []
        for para in text.replace("\\n", "\n").split("\n"):
            line = ""
            for word in para.split(" "):
                new = (line + " " + word) if line else word
                if width and line and self.measure(new, font)[0] > width:
                    out.append(line)
                    line = word
                else:
                    line = new
            out.append(line)
        return out

    def text(self, text, x, y, font, colour, drop, clip=None):
        if not text:
            return
        tw, th = self.measure(text, font)
        f, squeeze = font
        for dx, c in ((1, drop), (0, colour)):
            if not c[3]:
                continue
            im = Image.new("RGBA", (int(f.getlength(text)) + 8, th + 4), c[:3] + (0,))
            ImageDraw.Draw(im).text((0, 0), text, font=f, fill=tuple(c))
            if squeeze != 1:
                im = im.resize((int(im.width * squeeze), im.height), Image.LANCZOS)
            self.blend(im, x + dx, y + dx, clip)

    # -- controls -------------------------------------------------------
    def content(self, w):
        return self.sample.get(w.name, {})

    def label(self, w):
        s = self.content(w).get("text")
        if s is None:
            t = wnd.unquote(w.get("TEXT", '""'))
            s = self.a.words(t) if t else ""
        return s.replace("&", "")

    def look(self, w):
        """(nine slots, text colour, its shadow) for the current state."""
        state = self.content(w).get("state")
        colours = wnd.parse_text_colors(w.get("TEXTCOLOR"))
        if "ENABLED" not in w.status:
            key, c = "DISABLED", colours[2:4]
        elif state:
            key, c = "HILITE", colours[4:6]
        else:
            key, c = "ENABLED", colours[0:2]
        return key, c[0], c[1]

    def slots(self, w, kind):
        v = w.get(kind)
        return wnd.parse_draw(v) if v else [(None, (0, 0, 0, 0), (0, 0, 0, 0))] * 9

    def draw(self, w, offscreen=False):
        s = self.content(w)
        if s.get("hide") or (w.hidden and not s.get("show")):
            return
        box = self.rect(w)
        if s.get("at"):         # the game moves this control to another one's place
            box = self.rect(next(c for c in w.parent.children if c.name == s["at"]))
        kind = w.type
        if wnd.unquote(w.get("DRAWCALLBACK", "")) not in ("W3DNoDraw", "W3DShellMenuSchemeDraw"):
            getattr(self, "draw_" + kind.lower(), self.draw_user)(w, box)
        # The engine draws them in file order: the last one ends up on top.
        for c in w.children:
            self.draw(c)

    def draw_user(self, w, box):
        if "SEE_THRU" in w.status:
            return
        key, _, _ = self.look(w)
        d = self.slots(w, key + "DRAWDATA")
        if "IMAGE" in w.status:
            self.image(self.content(w).get("image", d[0][0]), box)
        else:
            self.box(box, d[0])

    def draw_pushbutton(self, w, box):
        key, colour, drop = self.look(w)
        d = self.slots(w, key + "DRAWDATA")
        pressed = self.content(w).get("state") == "pressed"
        if "IMAGE" in w.status:
            if self.slots(w, "ENABLEDDRAWDATA")[5][0]:
                names = [d[i][0] for i in self.BUTTON_SLOTS[pressed]]
                if all(names):
                    self.three(*names, box)
            else:
                self.image(self.content(w).get("image", d[1 if pressed else 0][0]), box)
        else:
            self.box(box, d[1 if pressed else 0])
        self.middle_text(w, box, colour, drop)

    # GadgetPushButton.h: left, middle, right in the nine slots.
    BUTTON_SLOTS = {False: (0, 5, 6), True: (1, 3, 4)}

    def middle_text(self, w, box, colour, drop, margin=0):
        font = self.a.window_font(w, self.size[0])
        lines = self.wrap(self.label(w), font, box[2] - box[0] - margin)
        h = self.measure("", font)[1]
        y = (box[1] + box[3]) // 2 - h * len(lines) // 2
        block = max(self.measure(n, font)[0] for n in lines)
        for n in lines:
            tw = self.measure(n, font)[0] if "WRAP_CENTERED" in w.status else block
            self.text(n, (box[0] + box[2]) // 2 - tw // 2, y, font, colour, drop)
            y += h

    def draw_statictext(self, w, box):
        key, colour, drop = self.look(w)
        if key == "HILITE":
            key = "ENABLED"
        d = self.slots(w, key + "DRAWDATA")
        if "IMAGE" in w.status:
            self.image(self.content(w).get("image", d[0][0]), box)
        else:
            self.box(box, d[0])
        s = self.content(w)
        if "1" in w.get("STATICTEXTDATA", ""):
            self.middle_text(w, box, s.get("colour", colour), drop, 10)
            return
        font = self.a.window_font(w, self.size[0])
        lines = self.wrap(self.label(w), font, box[2] - box[0] - 10)
        h = self.measure("", font)[1]
        y = (box[1] + box[3]) // 2 - h * len(lines) // 2
        for n in lines:
            self.text(n, box[0] + 7, y, font, s.get("colour", colour), drop, box)
            y += h

    def draw_checkbox(self, w, box):
        key, colour, drop = self.look(w)
        d = self.slots(w, key + "DRAWDATA")
        h = box[3] - box[1]
        if "IMAGE" in w.status:
            n = d[2 if self.content(w).get("checked") else 1][0]
            self.image(n, (box[0], box[1] + 3, box[0] + h - 6, box[1] + h - 3))
        font = self.a.window_font(w, self.size[0])
        self.text(self.label(w), box[0] + h, box[1] + h // 2 - self.measure("", font)[1] // 2,
                  font, colour, drop)

    def draw_radiobutton(self, w, box):
        key, colour, drop = self.look(w)
        if self.content(w).get("checked"):
            d = self.slots(w, "HILITEDRAWDATA")
            names = (d[3][0], d[4][0], d[5][0])
        else:
            d = self.slots(w, key + "DRAWDATA")
            names = (d[0][0], d[1][0], d[2][0])
        if "IMAGE" in w.status:
            if all(names):
                self.three(*names, box)
        else:
            self.box(box, d[0])
        self.middle_text(w, box, colour, drop)

    def scrollbar(self, w, box):
        r = box[2] - 2
        up = self.slots(w, "LISTBOXENABLEDUPBUTTONDRAWDATA")[0][0]
        down = self.slots(w, "LISTBOXENABLEDDOWNBUTTONDRAWDATA")[0][0]
        self.image(up, (r - SCROLL_W, box[1] + 2, r, box[1] + 2 + SCROLL_H))
        self.image(down, (r - SCROLL_W, box[3] - 2 - SCROLL_H, r, box[3] - 2))
        track = (r - SCROLL_W, box[1] + SCROLL_H + 3, r, box[3] - SCROLL_H - 3)
        self.box(track, self.slots(w, "LISTBOXENABLEDSLIDERDRAWDATA")[0])
        thumb = self.slots(w, "SLIDERTHUMBENABLEDDRAWDATA")[0][0]
        self.image(thumb, (track[0], track[1], track[2], track[1] + SCROLL_W + 1))

    def rows(self, w, box, d, columns, scroll, default):
        s = self.content(w)
        right = box[2] - (SCROLL_W + 3 if scroll else 0)
        total = box[2] - box[0] - (SCROLL_W + 2 if scroll else 0)
        font = self.a.window_font(w, self.size[0])
        h = self.measure("", font)[1]
        y = box[1] + 4
        for n, row in enumerate(s.get("rows", [])):
            if y >= box[3]:
                break
            if n == s.get("selected"):
                names = [d[i][0] for i in (1, 3, 2)]
                if all(names):
                    self.three(*names, (box[0] + 1, y, right, min(y + h + 1, box[3] - 1)))
            x = box[0]
            for cell, part in zip(row if isinstance(row, (list, tuple)) else [row], columns):
                cw = total * part // 100
                text, c = cell if isinstance(cell, tuple) else (cell, default)
                if text.startswith("image:"):
                    self.image(text[6:], (x, y, x + cw, y + h))
                else:
                    self.text(text, x + 5, y, font, c, (0, 0, 0, 255),
                              (x, y, x + cw, min(y + h, box[3] - 1)))
                x += cw
            y += h + 1

    def draw_scrolllistbox(self, w, box):
        key, colour, drop = self.look(w)
        d = self.slots(w, key + "DRAWDATA")
        data = dict(zip(*[iter(w.get("LISTBOXDATA").replace(",", " ").replace(":", " ").split())] * 2))
        scroll = data.get("SCROLLBAR") == "1"
        import re
        widths = [int(x) for x in re.findall(r"COLUMNSWIDTH\w*:\s*(\d+)", w.get("LISTBOXDATA"))] or [100]
        if "IMAGE" in w.status:
            self.image(d[0][0], (box[0], box[1], box[2] - (SCROLL_W if scroll else 0), box[3]))
        else:
            self.box(box, d[0])
        self.rows(w, box, d, widths, scroll, colour)
        if scroll:
            self.scrollbar(w, box)

    def entry(self, w, box, d, colour, drop, text):
        self.box(box, d[0])
        font = self.a.window_font(w, self.size[0])
        self.text(text, box[0] + 10, box[1] + 5, font, colour, drop, box)

    def draw_entryfield(self, w, box):
        key, colour, drop = self.look(w)
        d = self.slots(w, key + "DRAWDATA")
        if "IMAGE" in w.status and d[0][0]:
            self.three(d[0][0], d[2][0] or d[0][0], d[1][0] or d[0][0], box)
        self.entry(w, box, d, colour, drop, self.content(w).get("text", ""))

    def draw_combobox(self, w, box):
        key, colour, drop = self.look(w)
        s = self.content(w)
        self.box(box, self.slots(w, key + "DRAWDATA")[0])
        d = self.slots(w, "COMBOBOXEDITBOX%sDRAWDATA" % key)
        left = (box[0], box[1], box[2] - SCROLL_W, box[3])
        if "IMAGE" in w.status and d[0][0]:
            self.three(d[0][0], d[2][0] or d[0][0], d[1][0] or d[0][0], left)
        self.entry(w, left, d, s.get("colour", colour), drop, s.get("text", ""))
        b = self.slots(w, "COMBOBOXDROPDOWNBUTTON%sDRAWDATA" % key)[0]
        button = (box[2] - SCROLL_W, box[1], box[2], box[3])
        self.image(b[0], button) if b[0] and "IMAGE" in w.status else self.box(button, b)
        if s.get("open"):
            self.later.append(w)

    def draw_open_list(self, w):
        s, box = self.content(w), self.rect(w)
        _, colour, _ = self.look(w)
        data = w.get("COMBOBOXDATA").replace(",", " ").split()
        most = int(data[data.index("MAXDISPLAY:") + 1])
        h = self.measure("", self.a.window_font(w, self.size[0]))[1] + 1
        n = min(most, len(s["rows"]))
        area = (box[0], box[3], box[2], box[3] + n * h + 6)
        d = self.slots(w, "COMBOBOXLISTBOXENABLEDDRAWDATA")
        self.box(area, d[0])
        scroll = len(s["rows"]) > most
        self.rows(w, area, d, [100], scroll, colour)
        if scroll:
            self.scrollbar(w, area)

    def draw_horzslider(self, w, box):
        key, _, _ = self.look(w)
        value = self.content(w).get("value", .5)
        if "IMAGE" not in w.status:
            self.box(box, self.slots(w, key + "DRAWDATA")[0])
            x = box[0] + int((box[2] - box[0] - 13) * value)
            self.box((x, box[1], x + 13, box[1] + 16), self.slots(w, "SLIDERTHUMBENABLEDDRAWDATA")[0])
            return
        d = self.slots(w, "DISABLEDDRAWDATA")
        full, empty = d[0][0], d[1][0]
        bw = int(self.a.image_size(full)[0] * self.size[0] / 800)
        n = len(range(box[0] + bw, box[2], bw + 2))
        x = box[0] + (box[2] - box[0] - n * (bw + 2)) // 2
        for i in range(n):
            on = value > 0 and i * (bw + 2) <= value * (box[2] - box[0])
            self.image(full if on else empty, (x, box[1], x + bw, box[1] + bw))
            x += bw + 2

    def draw_progressbar(self, w, box):
        key, _, _ = self.look(w)
        d = self.slots(w, key + "DRAWDATA")
        value = self.content(w).get("value", .6)
        if "IMAGE" in w.status:
            if d[0][0] and d[1][0] and d[2][0]:
                self.three(d[0][0], d[2][0], d[1][0], box)
            bar = d[6][0]
            if bar:
                bw = self.a.image_size(bar)[0]
                for i in range(int((box[2] - box[0] - 20) * value) // bw):
                    x = box[0] + 10 + i * bw
                    self.image(bar, (x, box[1] + 5, x + bw, box[3] - 5))
        else:
            self.box(box, d[0])
            self.fill((box[0] + 1, box[1] + 1, box[0] + int((box[2] - box[0]) * value), box[3] - 1), d[4][1])

    def draw_tabcontrol(self, w, box):
        self.draw_user(w, box)

    draw_tabpane = draw_vertslider = draw_user

    def finish(self):
        for w in self.later:
            self.draw_open_list(w)
        return self.canvas.convert("RGB")


def render(assets, layouts, size, sample=None, background=None):
    """Draw one layout, or several on top of each other, back to front."""
    p = Painter(assets, size, sample, background)
    for layout in layouts if isinstance(layouts, (list, tuple)) else [layouts]:
        for win in layout.windows:
            p.draw(win)
    return p.finish()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("layout")
    ap.add_argument("out")
    ap.add_argument("--build")
    ap.add_argument("--size", default="2560x1440")
    a = ap.parse_args()
    art = Assets(a.build)
    render(art, art.layout(a.layout), tuple(int(n) for n in a.size.split("x"))).save(a.out)
