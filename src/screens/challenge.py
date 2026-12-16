"""Generals Challenge: choosing a general, and the page before each battle."""
import style as s
from kit import Screen

X, Y, W, H = 40, 36, 1200, 648
LEFT, RIGHT = X + s.PAD, X + W - s.PAD
# ChallengeMode.ini: which place in the list belongs to which army.
ARMIES = [("GUI:USA", (0, 3, 5)), ("GUI:China", (2, 4, 7)), ("GUI:GLA", (1, 6, 8))]
MEDAL = 27      # the game makes the medals 40 dots wide at every screen size


def choose(layout):
    m = Screen(layout)
    for n in ("ParentChallengeMenu", "GadgetParent"):
        m.place(n, 0, 0, *s.GRID)
    m.clear("ParentChallengeMenu", "GadgetParent")
    m.sheet("BackgroundWindow")
    title = m.words("GUI:GeneralsChallenge")
    m.window("Frame", (X, Y, W, H), title)
    m["Frame"].flag("BORDER", False)
    m.place("MainBackdrop", X + 1, Y + 50, W - 2, H - 52)
    m.clear("MainBackdrop")
    m.drop("Line1")
    top, gap, row = Y + 60, s.PAD, 76
    wide = (RIGHT - LEFT - 2 * gap) // 3
    for c, (army, places) in enumerate(ARMIES):
        x = LEFT + c * (wide + gap)
        m.add_panel("Frame", "FreshArmy%d" % c, (x, top, wide, s.BAR + 3 * row))
        m.add_text("MainBackdrop", "FreshArmyName%d" % c, army, (x + 6, top + 1, wide - 60, s.BAR - 2),
                   "FreshHeading", s.HEAD)
        for n, p in enumerate(places):
            y = top + s.BAR + n * row
            if n:
                m.add_panel("MainBackdrop", "FreshRule%d" % p, (x + 1, y, wide - 2, 1), s.FAINT, s.NONE)
            m.place("GeneralPosition%d" % p, x + 18, y + (row - MEDAL) // 2, MEDAL, MEDAL)
            m.add_text("MainBackdrop", "FreshName%d" % p, "GUI:BioNameEntry_Pos%d" % p,
                       (x + 56, y + 14, wide - 64, 26), "FreshMenu")
            m.add_text("MainBackdrop", "FreshTactics%d" % p, "GUI:BioStrategyEntry_Pos%d" % p,
                       (x + 56, y + 40, wide - 64, 22), colour=s.DIM)
        # Not used by the game as it comes. Another mod could switch these on.
        m.place("GeneralPosition%d" % (9 + c), x + wide - 32, top, MEDAL, MEDAL)

    y = top + s.BAR + 3 * row + gap
    heading = m.words("GUI:Biography")
    m.section("GeneralsBioParent", (LEFT, y, RIGHT - LEFT, 204), heading)
    m.place("BioPortrait", LEFT + s.PAD, y + s.BAR + s.PAD, 144, 144)
    for n, (label, value) in enumerate([("GUI:BioName", "BioNameEntry"), ("GUI:BioRank", "BioDOBEntry"),
                                        ("GUI:BioBranch", "BioBirthplaceEntry"),
                                        ("GUI:BioStrategy", "BioStrategyEntry")]):
        yy = y + s.BAR + s.PAD + 4 + n * 34
        m.text(m.words(label), (LEFT + 184, yy, 120, 30), colour=s.DIM, centre=0)
        m.text(value, (LEFT + 304, yy, 640, 30), centre=0)
    foot = Y + H - s.PAD - s.TALL
    m.button("ButtonBack", (RIGHT - 408, foot, 200, s.TALL))
    m.button("ButtonPlay", (RIGHT - 200, foot, 200, s.TALL), "Main")


def versus(layout):
    """A film runs behind this page and draws its own frames for the portraits,
    so every part keeps its old place and the page keeps its old proportions."""
    m = Screen(layout)
    page = m.place("ParentChallengeLoadScreen", 160, 0, 960, 720)
    m.drop("Border")
    for n, x in enumerate((0, 1120)):
        m.add_panel(page, "FreshSide%d" % n, (x, 0, 160, 720), (0, 0, 0, 255), s.NONE)
    for way in ("Left", "Right"):
        m.text("BigNameEntry" + way, style="FreshTitle", centre=1)
        for f in ("Name", "Birthplace", "Strategy"):
            m.text("Bio%s%s" % (f, way), colour=s.DIM, centre=0)
            m.text("Bio%sEntry%s" % (f, way), centre=0)
    bar(m, 200, 676, 880)


def bar(m, x, y, w):
    m.place("ParentLoadingBar", x, y, w, 14)
    for c in m["ParentLoadingBar"].children:
        if not c.name:
            m.place(c, x, y, 4, 4)
    m.progress("ProgressLoad", (x, y, w, 14))


SCREENS = {"menus/challengemenu": choose, "menus/challengeloadscreen": versus}
