"""Main menu, with Solo Play, Multiplayer, Load and the difficulty choice."""
import style as s
from kit import Screen

# Each menu: its border, its inner area, its title, and its buttons from top to bottom.
MENUS = [
    ("MapBorder2", "EarthMap2", None, ["ButtonSinglePlayer", "ButtonMultiplayer", "ButtonLoadReplay",
                                       "ButtonOptions", "ButtonCredits", "ButtonExit"]),
    ("MapBorder", "EarthMap", "GUI:SinglePlayer", ["ButtonUSA", "ButtonGLA", "ButtonChina", "ButtonChallenge",
                                                   "ButtonSkirmish", "ButtonSingleBack"]),
    ("MapBorder1", "EarthMap1", "GUI:Multiplayer", ["ButtonOnline", "ButtonNetwork", "ButtonMultiBack"]),
    ("MapBorder3", "EarthMap3", "GUI:ReplayMenu", ["ButtonLoadGame", "ButtonReplay", "ButtonLoadReplayBack"]),
    ("MapBorder4", "EarthMap4", "GUI:SelectDifficulty", ["ButtonEasy", "ButtonMedium", "ButtonHard",
                                                         "ButtonDiffBack"]),
]
# In the same order as the buttons. "Training" is the Generals Challenge emblem.
EMBLEMS = ["US", "GLA", "China", "Training", "Skirmish"]
WIDE, STEP, LAST = 312, s.TALL + s.GAP, 12


def menus(m, x, top, panel):
    for border, inner, title, buttons in MENUS:
        high = STEP * len(buttons) + LAST - s.GAP
        if panel:
            box = (x - s.PAD, top - 48, WIDE + 2 * s.PAD, high + 48 + s.PAD)
            m.panel(border, box)
            m.panel(inner, (box[0] + 1, box[1] + 1, box[2] - 2, 34), (30, 32, 22, 255), s.NONE)
        else:
            m.panel(border, (x, top - 44, WIDE, high + 44), s.NONE, s.NONE)
            m.panel(inner, (x, top - 44, WIDE, high + 44), s.NONE, s.NONE)
        for n, b in enumerate(buttons):
            end = n == len(buttons) - 1
            kind = "Red" if b == "ButtonExit" else "Main" if b == "ButtonSinglePlayer" else "Plain"
            m.button(b, (x, top + n * STEP + (LAST if end else 0), WIDE, s.TALL), kind)
        if title:
            m.title(inner, "Fresh" + border, title, x, top - (50 if panel else 44), WIDE - 12)


def rest(m):
    m.hide("ButtonCustomMission")
    m["ButtonCustomMission"].set_rect(m["ButtonSingleBack"].rect, s.GRID)
    m.hide("StaticTextSelectDifficulty")
    for n in ("ButtonUSARecentSave", "ButtonUSALoadGame", "ButtonGLARecentSave", "ButtonGLALoadGame",
              "ButtonChinaRecentSave", "ButtonChinaLoadGame"):
        m.button(n, (420, 200, 140, s.SHORT))
    m.button("ButtonGetMapPack", (420, 240, 200, s.SHORT))
    m.button("ButtonGetUpdate", (420, 280, 200, s.SHORT))


def column(layout):
    """One full strip on the left, drawn like the edge of a field map."""
    m = Screen(layout)
    page = m.place("MainMenuRuler", 0, 0, 400, 720)
    m.draw(page, _picture("FreshLeftPage"))
    m.place("Logo", s.EDGE, 32, WIDE, 101)
    menus(m, s.EDGE, 200, False)
    for n, e in enumerate(EMBLEMS):
        x, y, size = s.EDGE + n * 64, 560, 56
        m.place("WinFaction" + e, x, y, size, size)
        m.place("WinFaction%sSmall" % e, x, y, size, size)
        m.place("WinFaction%sMedium" % e, x - 8, y - 8, size + 16, size + 16)
    m.place("WinGrowMarker", s.EDGE + 56, 440, 200, 200)
    rest(m)


def floating(layout):
    """Separate windows on top of the battle."""
    m = Screen(layout)
    m.draw(m["MainMenuRuler"], _picture("FreshClear"))
    m.place("Logo", s.EDGE, 32, WIDE + 32, 112)
    menus(m, s.EDGE + s.PAD, 208, True)
    for n, e in enumerate(EMBLEMS):
        x, y, size = s.EDGE + n * 69, 560, 68
        m.place("WinFaction" + e, x, y, size, size)
        m.place("WinFaction%sSmall" % e, x, y, size, size)
        m.place("WinFaction%sMedium" % e, x - 8, y - 8, size + 16, size + 16)
    m.place("WinGrowMarker", s.EDGE + 72, 440, 200, 200)
    rest(m)


def _picture(name):
    import kit
    return kit.slots(name)


SCREENS = {"menus/mainmenu": column}
TRANSITIONS = [("remove", "MainMenu.wnd:ButtonCustomMission"),
               ("remove", "MainMenu.wnd:StaticTextSelectDifficulty"),
               ("style", "BUTTONFLASH", "FLASH")]
