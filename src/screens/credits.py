"""Credits. The game itself writes and moves the names."""
import re

import style as s
from kit import Screen


def credits(layout):
    m = Screen(layout)
    m.panel("ParentCreditsWindow", (0, 0, *s.GRID), s.BACK, s.NONE)
    m.sheet("BackgroundWindow")
    m.place("WinTextDraw", 0, 0, *s.GRID)


def colours(text):
    """Only the three colours of the text; every name stays."""
    for key, c in (("TitleColor", s.TEXT), ("MinorTitleColor", s.HEAD), ("NormalColor", s.TEXT)):
        text, n = re.subn(r"(?m)^(\s*%s\s*=\s*)R:\d+ G:\d+ B:\d+ A:\d+" % key,
                          r"\g<1>R:%d G:%d B:%d A:%d" % c, text)
        assert n == 1, key
    return text


FILES = {"data/ini/credits.ini": colours}
SCREENS = {"menus/creditsmenu": credits}
