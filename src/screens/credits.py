"""Credits. The game itself writes and moves the names."""
import style as s
from kit import Screen


def credits(layout):
    m = Screen(layout)
    m.panel("ParentCreditsWindow", (0, 0, *s.GRID), s.BACK, s.NONE)
    m.sheet("BackgroundWindow")
    m.place("WinTextDraw", 0, 0, *s.GRID)


SCREENS = {"menus/creditsmenu": credits}
