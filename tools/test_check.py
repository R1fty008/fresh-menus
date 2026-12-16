"""Break a build on purpose in every way check.py must notice."""
import os
import shutil

import check
import wnd
from paths import WORK

GOOD, BAD = os.path.join(WORK, "build"), os.path.join(WORK, "broken")


def attempt(change, expect, screen="mainmenu"):
    shutil.rmtree(BAD, ignore_errors=True)
    shutil.copytree(GOOD, BAD)
    p = os.path.join(BAD, "window", "menus", screen + ".wnd")
    layout = wnd.load(p)
    change(layout)
    wnd.save(layout, p)
    found = check.check(BAD)
    ok = any(expect in f for f in found)
    print("caught " if ok else "MISSED ", expect)
    return ok


def rename(a):
    a.find("ButtonExit").set("NAME", '"MainMenu.wnd:ButtonLeave"')


def callback(a):
    a.find("MainMenuParent").set("SYSTEMCALLBACK", '"[None]"')


def layout_callback(a):
    a.parts[0] = a.parts[0].replace("MainMenuUpdate", "[None]")


def picture(a):
    w = a.find("ButtonExit")
    d = wnd.parse_draw(w.get("ENABLEDDRAWDATA"))
    w.set("ENABLEDDRAWDATA", wnd.format_draw([("NoSuchPicture", *d[0][1:])] + d[1:]))


def font(a):
    a.find("ButtonExit").set("FONT", 'NAME: "No Such Font", SIZE: 14, BOLD: 0')


def template(a):
    a.find("ButtonExit").set("HEADERTEMPLATE", '"NoSuchStyle"')


def arrow(a):
    a.find("ComboBoxDetail").flag("IMAGE", False)


def typing(a):
    w = a.find("ComboBoxDetail")
    d = wnd.parse_draw(w.get("COMBOBOXEDITBOXENABLEDDRAWDATA"))
    w.set("COMBOBOXEDITBOXENABLEDDRAWDATA", wnd.format_draw([(None, *d[0][1:])] + d[1:]))


def wrapped(a):
    w = a.find("StaticTextFirewallPortOverride")
    l, t, r, b = w.rect
    w.set_rect((l, t, l + 120, b), w.creation)


def off(a):
    w = a.find("ButtonExit")
    w.set_rect((1200, 600, 1300, 640), w.creation)


def over(a):
    a.find("ButtonExit").set_rect(a.find("ButtonOptions").rect, a.find("ButtonOptions").creation)


def text(a):
    a.find("ButtonExit").set("TEXT", '"GUI:NoSuchWords"')


def transition(_):
    p = os.path.join(BAD, "data", "ini", "windowtransitions.ini")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s = open(os.path.join(check.ORIGINAL, "data", "ini", "windowtransitions.ini"), encoding="latin-1").read()
    open(p, "w", encoding="latin-1").write(s.replace("MainMenu.wnd:ButtonExit", "MainMenu.wnd:ButtonNone"))


if __name__ == "__main__":
    tests = [(rename, "missing or renamed"), (callback, "SYSTEMCALLBACK"), (layout_callback, "LAYOUTUPDATE"),
             (picture, "does not exist"), (font, "No Such Font"), (template, "text style"),
             (arrow, "without its arrow", "optionsmenu"), (typing, "typing box", "optionsmenu"),
             (wrapped, "words on StaticTextFirewall", "optionsmenu"),
             (off, "off the screen"), (over, "overlap"), (text, "uses text"), (transition, "ButtonNone does not")]
    good = check.check(GOOD) == []
    print("good build passes:", good)
    raise SystemExit(not (all([attempt(*t) for t in tests]) and good))
