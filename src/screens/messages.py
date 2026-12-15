"""The exit question and every other message window."""
import style as s
from kit import Screen

WIDE, HIGH = 440, 264


def box(layout, yes):
    m = Screen(layout)
    back = layout.windows[0]
    m.prefix = m["MessageBoxParent"].full_name.split(":")[0]
    m.panel(back, fill=s.SHADE, line=s.NONE)
    x, y = (s.GRID[0] - WIDE) // 2, (s.GRID[1] - HIGH) // 2
    parent = m.panel("MessageBoxParent", (x, y, WIDE, HIGH), line=yes[1])
    for w in parent.children:
        if w.type == "USER":        # old lines and the logo
            m.clear(w)
            m.hide(w)
            w.set_rect((x + 1, y + 1, x + 2, y + 2), s.GRID)
    m.add_panel(parent, "FreshBar", (x + 1, y + 1, WIDE - 2, 44), (30, 32, 22, 255), s.NONE)
    m.add_panel(parent, "FreshMark", (x + s.PAD, y + 11, 4, 24), yes[1], yes[1], first=False)
    m.text("StaticTextTitle", (x + s.PAD + 6, y + 3, WIDE - 48, 40), "FreshTitle")
    m.text("StaticTextMessage", (x + s.PAD, y + 56, WIDE - 2 * s.PAD, 144), "FreshText")
    slot = lambda n: (x + s.PAD + n * 140, y + HIGH - s.PAD - s.TALL, 128, s.TALL)
    for n, b, kind in ((0, "ButtonOk", "Main"), (0, "ButtonYes", yes[0]), (1, "ButtonNo", "Plain"),
                       (2, "ButtonCancel", "Plain")):
        m.button(b, slot(n), kind)


SCREENS = {"menus/messagebox": lambda a: box(a, ("Main", s.AMBER)),
           "menus/quitmessagebox": lambda a: box(a, ("Red", s.RED))}
