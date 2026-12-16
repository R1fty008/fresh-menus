"""Compare a build with the original menus and stop it if anything is unsafe.

  python tools/check.py [build folder]     exit code 0 when everything is fine
"""
import glob
import os
import re
import sys

import wnd
from assets import FONTS, Assets
from paths import ORIGINAL, SOURCE, WORK

CALLS = ("SYSTEMCALLBACK", "INPUTCALLBACK", "TOOLTIPCALLBACK", "DRAWCALLBACK")
SIZES = ((2560, 1440), (1920, 1080))
CONTROLS = ("PUSHBUTTON", "CHECKBOX", "RADIOBUTTON", "COMBOBOX", "ENTRYFIELD",
            "SCROLLLISTBOX", "HORZSLIDER")


def exclusive():
    """Groups of controls the game never shows together, from src/style.py."""
    sys.path.insert(0, SOURCE)
    try:
        import style
        return getattr(style, "NEVER_TOGETHER", {})
    except ImportError:
        return {}


def box(w, size):
    (l, t, r, b), (cw, ch) = w.rect, w.creation
    return (l * size[0] // cw, t * size[1] // ch, r * size[0] // cw, b * size[1] // ch)


def overlap(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 0 and min(a[3], b[3]) - max(a[1], b[1]) > 0


def line(w):
    out = [w]
    while out[-1].parent:
        out.append(out[-1].parent)
    return out


def shown(w):
    return not any(p.hidden for p in line(w))


def check_layout(name, new, old, art, faults):
    say = lambda s: faults.append("%s: %s" % (name, s))
    news, olds = {w.full_name: w for w in new.walk()}, {w.full_name: w for w in old.walk()}
    if len(news) != sum(1 for _ in new.walk()) and len(olds) == sum(1 for _ in old.walk()):
        say("two controls share one name")
    if new.callbacks() != old.callbacks():
        say("the LAYOUTINIT, LAYOUTUPDATE or LAYOUTSHUTDOWN line changed")
    for n, o in olds.items():
        w = news.get(n)
        if not w:
            say("control %s is missing or renamed" % n)
            continue
        if w.type != o.type or w.get("STYLE") != o.get("STYLE"):
            say("control %s is now another kind of control" % n)
        for c in CALLS:
            if w.get(c) != o.get(c):
                say("%s of %s changed" % (c, n))
        if [p.full_name for p in line(w)[1:]] != [p.full_name for p in line(o)[1:]]:
            say("control %s moved to another parent" % n)
    for w in new.walk():
        n = w.name or w.type
        for f in w.parts:
            if isinstance(f, wnd.Field):
                for i in re.findall(r"IMAGE:\s*([^\s,]+)", f.value):
                    if i == "NoImage" or (w.full_name in olds and
                                          i in (olds[w.full_name].get(f.key) or "")):
                        continue
                    if i.lower() not in art.images:
                        say("%s uses picture %s, which does not exist" % (n, i))
                    elif not art.texture_exists(art.images[i.lower()]["texture"]):
                        say("picture %s has no texture file" % i)
        # In picture mode the game draws a typing box from four pictures and stops if
        # one is missing; without picture mode a drop-down list has no arrow.
        parts = {"COMBOBOX": "COMBOBOXEDITBOX%sDRAWDATA", "ENTRYFIELD": "%sDRAWDATA"}.get(w.type)
        if parts and "IMAGE" in w.status:
            for state in ("ENABLED", "DISABLED", "HILITE"):
                d = wnd.parse_draw(w.get(parts % state))
                if not all(x[0] for x in d[:4]):
                    say("%s misses a picture of its typing box (%s)" % (n, state))
        elif w.type == "COMBOBOX":
            say("%s is a drop-down list without its arrow" % n)
        m = re.search(r'NAME:\s*"([^"]+)"', w.get("FONT", ""))
        o = olds.get(w.full_name)
        if m and m[1].lower() not in FONTS and not (o and m[1] in o.get("FONT", "")):
            say("%s uses font %s, which is not known" % (n, m[1]))
        t = wnd.unquote(w.get("HEADERTEMPLATE", '""'))
        if t.lower() not in ("", "[none]") and t not in art.templates:
            if not (o and t in o.get("HEADERTEMPLATE", "")):
                say("%s uses text style %s, which does not exist" % (n, t))
        label = wnd.unquote(w.get("TEXT", '""'))
        if label and label.lower() not in art.text and not (o and label in o.get("TEXT", "")):
            say("%s uses text %s, which does not exist" % (n, label))
    for size in SIZES:
        seen = []
        for w in new.walk():
            b = box(w, size)
            if b[0] < 0 or b[1] < 0 or b[2] > size[0] or b[3] > size[1]:
                say("%s goes off the screen at %dx%d" % (w.name or w.type, *size))
            if b[2] < b[0] or b[3] < b[1]:
                say("%s has its corners the wrong way round" % w.name)
            if w.type in CONTROLS and shown(w):
                seen.append((w, b))
        groups = exclusive().get(name, [])
        group = lambda w: next((i for i, g in enumerate(groups)
                                if any(p.name in g for p in line(w))), None)
        for i, (a, ab) in enumerate(seen):
            for b, bb in seen[i + 1:]:
                if overlap(ab, bb) and (group(a) is None or group(b) is None or group(a) == group(b)):
                    say("%s and %s overlap at %dx%d" % (a.name, b.name, *size))


def check_text(art, faults, layouts):
    """Fixed words must fit on their button, or on the one line they have."""
    for name, layout in layouts.items():
        for w in layout.walk():
            s = wnd.unquote(w.get("TEXT", '""'))
            if not s or s.lower() not in art.text or w.type not in ("PUSHBUTTON", "STATICTEXT") or not shown(w):
                continue
            if w.type == "STATICTEXT" and (w.rect[3] - w.rect[1]) * 720 / w.creation[1] > 40:
                continue        # room for a second line
            for size in SIZES:
                b = box(w, size)
                font, squeeze = art.window_font(w, size[0])
                if font.getlength(art.words(s).replace("&", "")) * squeeze > b[2] - b[0] - 8:
                    faults.append("%s: the words on %s do not fit at %dx%d" % (name, w.name, *size))


def check_art(art, build, faults):
    for i in art.images.values():
        if i["file"].startswith(build):
            if not art.texture_exists(i["texture"]):
                faults.append("picture %s has no texture file" % i["name"])
                continue
            t, (l, u, r, d) = art.texture(i["texture"]), i["box"]
            if i["size"] != t.size or l < 0 or u < 0 or r > t.width or d > t.height:
                faults.append("picture %s does not fit its texture" % i["name"])
    for n, (font, _, _) in art.templates.items():
        if font.lower() not in FONTS:
            faults.append("text style %s uses font %s, which is not known" % (n, font))


def check_transitions(art, build, faults):
    text = open(art.path("data/ini/windowtransitions.ini"), encoding="latin-1").read()
    old = open(os.path.join(ORIGINAL, "data/ini/windowtransitions.ini"), encoding="latin-1").read()
    groups = lambda s: re.findall(r"^WindowTransition\s+(\S+)", s, re.M)
    if groups(text) != groups(old):
        faults.append("WindowTransitions.ini: an animation group is missing or renamed")
    if len(re.findall(r"^\s*Window\s*$", text, re.M)) + len(groups(text)) != \
            len(re.findall(r"^\s*End\s*$", text, re.M | re.I)):
        faults.append("WindowTransitions.ini: a block is not closed")
    before = set(re.findall(r"WinName\s*=\s*(\S+)", old))
    for full in sorted(set(re.findall(r"WinName\s*=\s*(\S+)", text))):
        screen, _, control = full.partition(":")
        p = art.path("window/menus/" + screen.lower()) or art.path("window/" + screen.lower())
        mine = p and p.startswith(build)
        w = p and next((w for w in wnd.load(p).walk() if w.full_name.lower() == full.lower()), None)
        if not w:
            if mine or full not in before:
                faults.append("WindowTransitions.ini: %s does not exist" % full)


def check(build):
    art, faults, layouts = Assets(build), [], {}
    for p in sorted(glob.glob(os.path.join(build, "window", "**", "*.wnd"), recursive=True)):
        name = os.path.relpath(p, os.path.join(build, "window")).replace("\\", "/")[:-4]
        old = os.path.join(ORIGINAL, "window", name + ".wnd")
        if not os.path.exists(old):
            faults.append(name + ": there is no original with this name")
            continue
        with open(p, "rb") as f:
            raw = f.read()
        layouts[name] = new = wnd.parse(raw.decode("latin-1"))
        if wnd.dump(new).encode("latin-1") != raw:
            faults.append(name + ": does not survive being read and written")
        check_layout(name, new, wnd.load(old), art, faults)
    if not layouts:
        faults.append("there are no menu layouts in " + build)
    check_text(art, faults, layouts)
    check_art(art, build, faults)
    check_transitions(art, build, faults)
    return faults


if __name__ == "__main__":
    found = check(os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(WORK, "build"))
    print("FAIL" if found else "PASS", *found, sep="\n  ")
    sys.exit(bool(found))
