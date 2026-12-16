"""Turns the controls of an original layout into the new style.

Controls keep their name, kind, callbacks and parent. Only their place, colours,
pictures and letters change.
"""
import re

import style as s
import wnd

STRIP = (30, 32, 22, 255)      # the name strip on top of a panel
CLEAR = (None, s.NONE, s.NONE)


def slots(*given):
    return wnd.format_draw([g if isinstance(g, tuple) else (g, s.NONE, s.NONE) for g in given]
                           + [CLEAR] * (9 - len(given)))


def flat(fill, line=s.NONE):
    return slots((None, fill, line))


def three(name):
    """Left, middle and right go in slots 0, 5 and 6; pressed in 1, 3 and 4."""
    return lambda p: [name + "L", p + "L", CLEAR, p + "M", p + "R", name + "M", name + "R"]


class Screen:
    def __init__(self, layout, prefix=None):
        self.layout = layout
        self.prefix = prefix or layout.windows[0].full_name.split(":")[0]
        for w in layout.walk():             # same shape on the new grid, until placed
            (l, t, r, b), (cw, ch) = w.rect, w.creation
            k = s.GRID[1] / ch
            x = (s.GRID[0] - cw * k) / 2
            if l <= 0 and r >= cw - 2:
                w.set_rect((0, round(max(t, 0) * k), s.GRID[0], s.GRID[1] if b >= ch - 2 else round(b * k)), s.GRID)
            else:
                w.set_rect((round(l * k + x), round(t * k), round(r * k + x), round(b * k)), s.GRID)

    def __getitem__(self, name):
        return name if isinstance(name, wnd.Window) else self.layout.find(name)

    def place(self, name, x, y, w, h):
        c = self[name]
        c.set_rect((int(x), int(y), int(x + w), int(y + h)), s.GRID)
        return c

    def letters(self, c, style, colour=s.TEXT, hover=None, off=s.OFF):
        font, points, bold = s.LETTERS[style]
        c.set("FONT", 'NAME: "%s", SIZE: %d, BOLD: %d' % (font, points * 2, bold))
        c.set("HEADERTEMPLATE", '"%s"' % style)
        c.set("TEXTCOLOR", wnd.format_text_colors(
            [colour, s.SHADOW, off, s.SHADOW, hover or colour, s.SHADOW]))

    def draw(self, c, enabled, off=None, hover=None):
        c.set("ENABLEDDRAWDATA", enabled)
        c.set("DISABLEDDRAWDATA", off or enabled)
        c.set("HILITEDRAWDATA", hover or enabled)

    # -- kinds of control ----------------------------------------------
    def button(self, name, rect=None, kind="Plain", style=None, label=None):
        c = self.place(name, *rect) if rect else self[name]
        tall = c.rect[3] - c.rect[1] > 31
        n = "Fresh" + ("Tall" if tall else "Short")
        c.flag("IMAGE", True)
        normal, hover, pressed = (n + kind + x for x in ("Normal", "Hover", "Pressed"))
        off = n + "PlainOff"
        self.draw(c, slots(*three(normal)(pressed)), slots(*three(off)(off)), slots(*three(hover)(pressed)))
        self.letters(c, style or ("FreshMenu" if tall else "FreshButton"), hover=(255, 236, 200, 255))
        if label:
            c.set("TEXT", '"%s"' % label)
        return c

    def send(self, name, x, y):
        """The small button that sends a chat line."""
        c = self.place(name, x, y, 36, s.SHORT)
        c.flag("IMAGE", True)
        self.draw(c, slots("FreshSendNormal", "FreshSendPressed"), None, slots("FreshSendHover", "FreshSendPressed"))
        return c

    def panel(self, name, rect=None, fill=s.PANEL, line=s.LINE):
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", False)
        self.draw(c, flat(fill, line))
        return c

    def clear(self, *names):
        for n in names:
            self.panel(n, fill=s.NONE, line=s.NONE)

    def text(self, name, rect=None, style="FreshText", colour=s.TEXT, centre=None, label=None):
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", False)
        self.draw(c, flat(s.NONE))
        self.letters(c, style, colour)
        if centre is not None:
            c.set("STATICTEXTDATA", "CENTERED: %d" % centre)
        if label:
            c.set("TEXT", '"%s"' % label)
        return c

    def tick(self, name, rect=None, style="FreshText"):
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", True)
        box = lambda state: slots(CLEAR, "FreshTick%sNo" % state, "FreshTick%sYes" % state)
        self.draw(c, box("Normal"), box("Off"), box("Hover"))
        self.letters(c, style, hover=s.AMBER)
        return c

    def entry(self, name, rect=None, style="FreshText"):
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", False)
        self.draw(c, flat(s.WELL, s.LINE), flat((15, 16, 12, 225), s.FAINT), flat(s.WELL, s.AMBER))
        self.letters(c, style)
        return c

    def radio(self, name, rect=None, style="FreshText"):
        """One of several choices. The chosen one has a double frame."""
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", True)
        ends = lambda n: [n + "L", n + "M", n + "R"]
        on = ends("FreshShortPlainPressed")
        self.draw(c, *(slots(*ends("FreshShortPlain" + x), *on) for x in ("Normal", "Off", "Hover")))
        self.letters(c, style, hover=(255, 236, 200, 255))
        return c

    def spots(self, window):
        """The numbered start places on a map picture. The game moves them."""
        for n, c in enumerate(self[window].children):
            x, y = self[window].rect[:2]
            self.place(c, x + 2 + n * 20, y + 2, 18, 18)
            self.letters(c, "FreshSmall")

    def scroll(self, c, box=""):
        """The scroll bar of a list, or of a drop-down list when box is COMBOBOX."""
        for state, n in (("ENABLED", ""), ("DISABLED", "Off"), ("HILITE", "Hover")):
            for key, v in (
                    ("LISTBOX%sUPBUTTONDRAWDATA", slots("FreshScrollUp" + n, "FreshScrollUpHover")),
                    ("LISTBOX%sDOWNBUTTONDRAWDATA", slots("FreshScrollDown" + n, "FreshScrollDownHover")),
                    ("LISTBOX%sSLIDERDRAWDATA", flat(s.WELL, s.FAINT)),
                    ("SLIDERTHUMB%sDRAWDATA", slots("FreshThumb" + n, "FreshThumbHover"))):
                for k in (box + key % state, key % state):
                    if c.field(k):
                        c.set(k, v)

    def rows(self, fill, line):
        """A list's background, and the pictures of its chosen row."""
        f, l = fill, line
        return wnd.format_draw([(None, f, l), ("FreshRowL", s.AMBER, s.AMBER), ("FreshRowR", s.AMBER, s.AMBER),
                                ("FreshRowM", s.AMBER, s.AMBER), ("FreshRowS", s.AMBER, s.AMBER)])

    def list(self, name, rect=None, style="FreshText", columns=None, fill=s.WELL, line=s.LINE):
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", False)
        self.draw(c, self.rows(fill, line))
        self.letters(c, style, off=s.DIM)
        self.scroll(c)
        if columns:
            v = iter(columns)
            c.set("LISTBOXDATA", re.sub(r"(COLUMNSWIDTH\w*:\s*)\d+",
                                        lambda m: m[1] + str(next(v)), c.get("LISTBOXDATA")))
        return c

    def combo(self, name, rect=None, rows=None, style="FreshText"):
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", True)       # or the game leaves out the arrow
        c.flag("ONE_LINE", False)
        self.draw(c, flat(s.NONE))
        self.letters(c, style, hover=(255, 236, 200, 255))
        for state, n in (("ENABLED", ""), ("DISABLED", "Off"), ("HILITE", "Hover")):
            c.set("COMBOBOXDROPDOWNBUTTON%sDRAWDATA" % state, slots("FreshDrop" + n, "FreshDropHover"))
            c.set("COMBOBOXEDITBOX%sDRAWDATA" % state, slots(*("FreshField" + n + p for p in "LRMS")))
            c.set("COMBOBOXLISTBOX%sDRAWDATA" % state, self.rows((14, 15, 11, 255), s.AMBER))
        self.scroll(c, "COMBOBOX")
        if rows:
            c.set("COMBOBOXDATA", re.sub(r"(MAXDISPLAY:\s*)\d+", r"\g<1>%d" % rows, c.get("COMBOBOXDATA")))
        return c

    def slider(self, name, rect=None):
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", True)
        steps = slots("FreshStepFull", "FreshStepEmpty")
        self.draw(c, steps, steps, slots("FreshStepFullHover", "FreshStepEmpty"))
        return c

    def words(self, label, nth=0):
        """A control without a name, found by the text it shows."""
        return [w for w in self.layout.walk() if wnd.unquote(w.get("TEXT", '""')) == label][nth]

    def section(self, name, rect, heading=None):
        """A panel with a name strip. `heading` is the text control it already has."""
        x, y, w, h = rect
        c = self.panel(name, rect)
        if heading is not None:
            strip = c.name or "Section"
            self.add_panel(c, "Fresh%sBar" % strip, (x + 1, y + 1, w - 2, s.BAR - 2), STRIP, s.NONE)
            self.text(heading, (x + 6, y + 1, w - 12, s.BAR - 2), "FreshHeading", s.HEAD, 0)
            self[heading].flag("WRAP_CENTERED", False)
        return c

    def window(self, name, rect, heading, style="FreshTitle"):
        """The frame of a whole screen, with the screen's name on top."""
        x, y, w, h = rect
        c = self.panel(name, rect)
        self.add_panel(c, "FreshWindowBar", (x + 1, y + 1, w - 2, 46), STRIP, s.NONE)
        self.text(heading, (x + s.PAD - 3, y + 4, w - 64, 40), style, centre=0)
        return c

    def drop(self, *names):
        """Old decoration: hidden, and tucked into its parent's corner."""
        for n in names:
            c = self[n]
            self.hide(c)
            l, t = c.parent.rect[:2]
            c.set_rect((l, t, l + 2, t + 2), s.GRID)

    # -- adding and hiding ---------------------------------------------
    def hide(self, *names):
        for n in names:
            self[n].flag("HIDDEN", True)

    def new(self, parent, name, like, first=False):
        """A new control that the game's code does not know about. It never takes
        mouse presses. `first` puts it behind everything else in its parent."""
        parent = self[parent]
        c = clone(like)
        c.parent = parent
        c.set("NAME", '"%s:%s"' % (self.prefix, name))
        c.status = ["ENABLED", "NOINPUT"]
        for k in ("SYSTEMCALLBACK", "INPUTCALLBACK", "TOOLTIPCALLBACK", "DRAWCALLBACK"):
            c.set(k, '"[None]"')
        for k in ("TOOLTIPTEXT", "TOOLTIP"):
            if c.field(k):
                c.set(k, '""')
        kids = [i for i, p in enumerate(parent.parts) if isinstance(p, wnd.Window)]
        piece = ["\r\n  CHILD", "\r\n  WINDOW", c]
        if not kids:
            parent.parts[-1:-1] = piece + ["\r\n  ENDALLCHILDREN"]
        elif first:
            at = next(i for i, p in enumerate(parent.parts) if isinstance(p, str) and p.strip() == "CHILD")
            parent.parts[at:at] = piece
        else:
            parent.parts[kids[-1] + 1:kids[-1] + 1] = piece
        return c

    def add_text(self, parent, name, label, rect, style="FreshText", colour=s.TEXT, centre=0):
        c = self.new(parent, name, _spare("STATICTEXT"))
        self.text(c, rect, style, colour, centre, label)
        return c

    def add_panel(self, parent, name, rect, fill=s.PANEL, line=s.LINE, first=True):
        c = self.new(parent, name, _spare("USER"), first)
        return self.panel(c, rect, fill, line)

    def picture(self, parent, name, image, rect, first=False):
        c = self.new(parent, name, _spare("USER"), first)
        self.place(c, *rect)
        c.flag("IMAGE", True)
        self.draw(c, slots(image))
        return c

    def sheet(self, name):
        """The map sheet that fills the screen where no battle is shown."""
        c = self.place(name, 0, 0, *s.GRID)
        c.flag("IMAGE", True)
        self.draw(c, slots("FreshSheet"))
        return c

    def progress(self, name, rect=None):
        c = self.place(name, *rect) if rect else self[name]
        c.flag("IMAGE", False)      # plain colours stay sharp at every size
        self.draw(c, slots((None, s.WELL, s.LINE), CLEAR, CLEAR, CLEAR, (None, s.AMBER, s.NONE)))
        return c

    def question(self, parent, words, yes, no, kind="Main", entry=None):
        """A small window that asks something before going on."""
        w, h = 440, 200
        x, y = (s.GRID[0] - w) // 2, (s.GRID[1] - h) // 2
        self.panel(parent, (x, y, w, h), (17, 19, 13, 255), s.RED if kind == "Red" else s.LINE)
        self.text(words, (x + s.PAD, y + s.PAD, w - 2 * s.PAD, 64 if entry else 108), "FreshText", centre=1)
        if entry:
            self.entry(entry, (x + s.PAD, y + 92, w - 2 * s.PAD, s.ROW + 2))
        foot = y + h - s.PAD - s.TALL
        self.button(no, (x + w - s.PAD - 2 * 160 - s.GAP, foot, 160, s.TALL))
        self.button(yes, (x + w - s.PAD - 160, foot, 160, s.TALL), kind)

    def title(self, parent, name, label, x, y, w, style="FreshTitle"):
        """The name of a screen."""
        h = 40 if style == "FreshTitle" else s.BAR
        return self.add_text(parent, name, label, (x - 3, y, w, h), style)


def clone(w):
    c = wnd.Window()
    c.parts = [wnd.Field(p.key, p.value, p.raw) if isinstance(p, wnd.Field) else p
               for p in w.parts if not isinstance(p, wnd.Window)
               and not (isinstance(p, str) and p.strip() in ("CHILD", "WINDOW", "ENDALLCHILDREN"))]
    return c


_spares = {}


def _spare(kind):
    if not _spares:
        import os
        from paths import ORIGINAL
        menu = wnd.load(os.path.join(ORIGINAL, "window", "menus", "mainmenu.wnd"))
        _spares["STATICTEXT"] = menu.find("StaticTextSelectDifficulty")
        _spares["USER"] = menu.find("WinFactionUSSmall")
    return _spares[kind]
