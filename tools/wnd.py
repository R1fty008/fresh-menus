"""Read and write the game's .wnd menu layout files without losing anything.

A file is kept as a tree. Every statement ("KEY = value;") keeps its exact
original text, so a file that is read and written back is identical byte for
byte. Only statements that are changed on purpose are written out fresh.
"""
import re


class Field:
    __slots__ = ("key", "value", "raw")

    def __init__(self, key, value, raw=None):
        self.key, self.value, self.raw = key, value, raw


class Window:
    """One control. `parts` holds fields, raw text and child windows in order."""

    def __init__(self):
        self.parts = []
        self.parent = None

    # -- fields ---------------------------------------------------------
    def field(self, key):
        for p in self.parts:
            if isinstance(p, Field) and p.key == key:
                return p
        return None

    def get(self, key, default=None):
        f = self.field(key)
        return f.value if f else default

    def set(self, key, value):
        f = self.field(key)
        if f:
            if f.value != value:
                f.value, f.raw = value, None
            return
        at = max(i for i, p in enumerate(self.parts) if isinstance(p, Field)) + 1
        self.parts.insert(at, Field(key, value))

    # -- shortcuts ------------------------------------------------------
    @property
    def type(self):
        return self.get("WINDOWTYPE", "").strip()

    @property
    def full_name(self):
        return unquote(self.get("NAME", '""'))

    @property
    def name(self):
        return self.full_name.split(":", 1)[-1]

    @property
    def status(self):
        s = self.get("STATUS", "").strip()
        return [] if s in ("", "NULL") else s.split("+")

    @status.setter
    def status(self, flags):
        self.set("STATUS", "+".join(flags) if flags else "NULL")

    def flag(self, name, on):
        flags = [f for f in self.status if f != name]
        self.status = flags + [name] if on else flags

    @property
    def hidden(self):
        return "HIDDEN" in self.status

    @property
    def rect(self):
        n = [int(x) for x in re.findall(r"-?\d+", self.get("SCREENRECT"))]
        return tuple(n[:4])

    @property
    def creation(self):
        n = [int(x) for x in re.findall(r"-?\d+", self.get("SCREENRECT"))]
        return tuple(n[4:6])

    def set_rect(self, rect, creation):
        self.set("SCREENRECT",
                 "UPPERLEFT: %d %d, BOTTOMRIGHT: %d %d, CREATIONRESOLUTION: %d %d"
                 % (*rect, *creation))

    @property
    def children(self):
        return [p for p in self.parts if isinstance(p, Window)]

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()


class Layout:
    def __init__(self):
        self.parts = []

    @property
    def windows(self):
        return [p for p in self.parts if isinstance(p, Window)]

    def walk(self):
        for w in self.windows:
            yield from w.walk()

    def find(self, name):
        for w in self.walk():
            if w.name == name:
                return w
        raise KeyError(name)

    def callbacks(self):
        """The LAYOUTINIT, LAYOUTUPDATE and LAYOUTSHUTDOWN lines."""
        text = "".join(p for p in self.parts if isinstance(p, str))
        return dict(re.findall(r"(LAYOUT(?:INIT|UPDATE|SHUTDOWN))\s*=\s*([^;]+);", text))


def unquote(v):
    v = v.strip()
    return v[1:-1] if v.startswith('"') and v.endswith('"') else v


_WORD = re.compile(r"\s*([A-Z_a-z0-9]+)")
_BLOCK_END = re.compile(r"\s*ENDLAYOUTBLOCK")


def parse(text):
    layout = Layout()
    m = _BLOCK_END.search(text)
    pos = m.end() if m else text.index(";") + 1
    layout.parts.append(text[:pos])

    def read_window(pos):
        """Read one window. `pos` is just after the word WINDOW."""
        w = Window()
        while True:
            m = _WORD.match(text, pos)
            if not m:
                raise ValueError("unexpected text at %d: %r" % (pos, text[pos:pos + 40]))
            word = m.group(1)
            if word == "END":
                w.parts.append(text[pos:m.end()])
                return w, m.end()
            if word in ("CHILD", "ENDALLCHILDREN"):
                w.parts.append(text[pos:m.end()])
                pos = m.end()
                continue
            if word == "WINDOW":
                w.parts.append(text[pos:m.end()])
                child, pos = read_window(m.end())
                child.parent = w
                w.parts.append(child)
                continue
            end = text.index(";", m.end()) + 1
            raw = text[pos:end]
            value = raw[raw.index("=") + 1:-1].strip()
            w.parts.append(Field(word, value, raw))
            pos = end

    while True:
        m = _WORD.match(text, pos)
        if not m:
            layout.parts.append(text[pos:])
            return layout
        if m.group(1) == "WINDOW":
            layout.parts.append(text[pos:m.end()])
            w, pos = read_window(m.end())
            layout.parts.append(w)
        else:
            end = text.index(";", m.end()) + 1
            layout.parts.append(text[pos:end])
            pos = end


def dump(layout):
    out = []

    def emit(parts):
        for p in parts:
            if isinstance(p, str):
                out.append(p)
            elif isinstance(p, Window):
                emit(p.parts)
            else:
                out.append(p.raw if p.raw is not None else "\r\n  %s = %s;" % (p.key, p.value))

    emit(layout.parts)
    return "".join(out)


def load(path):
    with open(path, "rb") as f:
        return parse(f.read().decode("latin-1"))


def save(layout, path):
    with open(path, "wb") as f:
        f.write(dump(layout).encode("latin-1"))


# -- draw data (pictures and colours of each state) ------------------------
def parse_draw(value):
    """[(image or None, (r,g,b,a), (r,g,b,a) border)] for the nine slots."""
    out = []
    for img, c, b in re.findall(
            r"IMAGE:\s*(\S+?)\s*,\s*COLOR:\s*([\d\s-]+),\s*BORDERCOLOR:\s*([\d\s-]+)", value):
        out.append((None if img == "NoImage" else img,
                    tuple(int(x) for x in c.split()), tuple(int(x) for x in b.split())))
    return out


def format_draw(slots):
    slots = list(slots) + [(None, (255, 255, 255, 0), (255, 255, 255, 0))] * (9 - len(slots))
    return ",\r\n    ".join(
        "IMAGE: %s, COLOR: %d %d %d %d, BORDERCOLOR: %d %d %d %d" % (i or "NoImage", *c, *b)
        for i, c, b in slots)


def parse_text_colors(value):
    """Six colours: enabled, its border, disabled, its border, hover, its border."""
    n = [int(x) for x in re.findall(r"-?\d+", value)]
    return [tuple(n[i:i + 4]) for i in range(0, 24, 4)]


def format_text_colors(c):
    names = ["ENABLED", "ENABLEDBORDER", "DISABLED", "DISABLEDBORDER", "HILITE", "HILITEBORDER"]
    return ", ".join("%s: %d %d %d %d" % (n, *x) for n, x in zip(names, c))
