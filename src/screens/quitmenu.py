"""The menu during play, with and without saving."""
import style as s
from kit import Screen


def menu(layout, logo, buttons):
    m = Screen(layout)
    w, top = 320, 112
    h = s.PAD + 96 + len(buttons) * (s.TALL + s.GAP) + s.GAP + s.PAD
    x, y = (s.GRID[0] - w) // 2, top
    m.panel("QuitMenuParent", (x, y, w, h))
    m.place(logo, x + 38, y + s.PAD, 244, 79)
    y += s.PAD + 96
    for b in buttons:
        kind = {"ButtonReturn": "Main", "ButtonExit": "Red"}.get(b, "Plain")
        y += s.GAP if b == "ButtonExit" else 0
        m.button(b, (x + s.PAD, y, w - 2 * s.PAD, s.TALL), kind)
        y += s.TALL + s.GAP


SCREENS = {
    "menus/quitmenu": lambda a: menu(a, "WinLoad", ["ButtonReturn", "ButtonSaveLoad", "ButtonOptions",
                                                    "ButtonRestart", "ButtonExit"]),
    "menus/quitnosave": lambda a: menu(a, "WinLogo", ["ButtonReturn", "ButtonOptions", "ButtonRestart",
                                                      "ButtonExit"])}
