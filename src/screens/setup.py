"""Skirmish setup and local network game setup, and the map lists of both."""
import style as s
from kit import Screen

X, Y, W, H = 40, 36, 1200, 648
LEFT, RIGHT = X + s.PAD, X + W - s.PAD
WIDE = 776                          # the players section; the map section takes the rest
TOP = Y + 60
MAP = 248
ARMIES = 15                         # rows an army list shows before it scrolls


def players(m, parent, host):
    """Names, colours, armies and teams of the eight players, and the map."""
    m.add_panel(parent, "FreshPlayers", (LEFT, TOP, WIDE, s.BAR + 8 * 32 + 12))
    columns = [("StaticTextPlayers", "ComboBoxPlayer", 204), ("StaticTextColor", "ComboBoxColor", 128),
               ("StaticTextFaction", "ComboBoxPlayerTemplate", 300), ("StaticTextTeam", "ComboBoxTeam", 80)]
    x = LEFT + (34 if host else 14)
    for title, box, wide in columns:
        m.text(title, (x - 6, TOP + 2, wide, s.BAR - 2), "FreshHeading", s.AMBER, 0)
        for n in range(8):
            y = TOP + s.BAR + 10 + n * 32
            if box == "ComboBoxPlayer" and n == 0 and not host:
                m.entry("TextEntryPlayerName", (x, y, wide, s.ROW))
                continue
            rows = {"ComboBoxPlayerTemplate": ARMIES, "ComboBoxPlayer": 8, "ComboBoxColor": 12,
                    "ComboBoxTeam": 6}[box]
            m.combo(box + str(n), (x, y, wide, s.ROW), rows)
            if box == "ComboBoxPlayer" and host:
                m.place("ButtonAccept%d" % n, LEFT + 10, y + 4, 16, 16)
        x += wide + 12 - (4 if host else 0)

    x, wide = LEFT + WIDE + s.PAD, RIGHT - LEFT - WIDE - s.PAD
    m.add_panel(parent, "FreshMap", (x, TOP, wide, s.BAR + MAP + 88))
    m.text("StaticTextMapPreview", (x + 8, TOP + 2, wide - 16, s.BAR - 2), "FreshHeading", s.AMBER, 0)
    m.place("MapWindow", x + (wide - MAP) // 2, TOP + s.BAR + 10, MAP, MAP)
    m.spots("MapWindow")
    m.text("TextEntryMapDisplay", (x + 8, TOP + s.BAR + MAP + 14, wide - 16, s.ROW), centre=1)
    m.button("ButtonSelectMap", (x + s.PAD, TOP + s.BAR + MAP + 46, wide - 2 * s.PAD, s.SHORT))


def rules(m, parent, y):
    m.add_panel(parent, "FreshRules", (LEFT, y, WIDE, 52))
    m.text(m.words("GUI:StartingMoney"), (LEFT + 7, y + 14, 110, s.ROW), centre=0)
    m.combo("ComboBoxStartingCash", (LEFT + 118, y + 14, 130, s.ROW), 8)
    m.tick("CheckboxLimitSuperweapons", (LEFT + 272, y + 14, 180, s.ROW))


def frame(m, parent, title):
    m.panel(m.layout.windows[0], fill=s.SHADE, line=s.NONE)
    m.window(parent, (X, Y, W, H), title)


def buttons(m, *names):
    """Bottom right, with the main one last."""
    x = RIGHT
    for n, b in enumerate(reversed(names)):
        x -= 200
        m.button(b, (x, Y + H - s.PAD - s.TALL, 200, s.TALL), "Plain" if n else "Main")
        x -= s.GAP


def skirmish(layout):
    m = Screen(layout)
    frame(m, "SubParent", "StaticTextTitle")
    m.drop("Line")
    players(m, "SubParent", False)
    y = TOP + s.BAR + 8 * 32 + 12 + 12
    rules(m, "SubParent", y)
    m.text("StaticTextBattleHonors1", (LEFT + 470, y + 14, 110, s.ROW), centre=0)
    m.slider("SliderGameSpeed", (LEFT + 580, y + 20, 140, 13))
    m.text("StaticTextGameSpeed", (LEFT + 722, y + 14, 48, s.ROW), centre=1)

    y = TOP + s.BAR + MAP + 88 + 12
    high = Y + H - s.PAD - s.TALL - 12 - y
    old = [c for c in m["SubParent"].children if c.type == "USER" and not c.name]
    honours, stats = old if not old[0].children else old[::-1]
    m.panel(stats, (LEFT, y, 300, high))
    step = (high - 8) / 4
    for n, t in enumerate(("BestStreak", "Streak", "Wins", "Losses")):
        m.text("StaticText" + t, (LEFT + 9, y + 4 + n * step, 200, step), centre=0)
        m.text("StaticText%sValue" % t, (LEFT + 220, y + 4 + n * step, 64, step), "FreshButton", s.AMBER, 1)
    x = LEFT + 300 + s.PAD
    m.panel(honours, (x, y, RIGHT - x, high))
    m.list("ListboxInfo", (x + 4, y + 2, RIGHT - x - 8, high - 4), fill=s.NONE, line=s.NONE)
    buttons(m, "ButtonBack", "ButtonStart")
    m.button("ButtonReset", (LEFT + 216, Y + H - s.PAD - s.TALL + 4, 200, s.SHORT))
    m.button("ButtonResetFPS", (LEFT, Y + H - s.PAD - s.TALL + 4, 120, s.SHORT))


def network(layout):
    m = Screen(layout)
    frame(m, "GadgetParent", "StaticTextTitle")
    m.drop("LINE")
    players(m, "GadgetParent", True)
    rules(m, "GadgetParent", TOP + s.BAR + 8 * 32 + 12 + 12)
    y = TOP + s.BAR + MAP + 88 + 12
    end = Y + H - s.PAD - s.TALL - 12
    m.list("ListboxChatWindowLanGame", (LEFT, y, RIGHT - LEFT, end - y - s.SHORT - 6))
    m.entry("TextEntryChat", (LEFT, end - s.SHORT + 2, RIGHT - LEFT - 44, s.ROW + 2))
    m.send("ButtonEmote", RIGHT - 36, end - s.SHORT + 1)
    buttons(m, "ButtonBack", "ButtonStart")


def maps(layout):
    """Covers the whole setup window while a map is being chosen."""
    m = Screen(layout)
    parent = m.place(layout.windows[0], X, Y, W, H)
    m.panel(parent, fill=(17, 19, 13, 255))
    back = m.panel("WinGadgetBorder", (X, Y, W, H), (17, 19, 13, 255))
    m.add_panel(back, "FreshWindowBar", (X + 1, Y + 1, W - 2, 46), (30, 32, 22, 255), s.NONE)
    m.add_panel(back, "FreshWindowMark", (X + s.PAD, Y + 12, 4, 24), s.AMBER, s.AMBER, first=False)
    m.text(m.words("GUI:SelectAMapLowerCase"), (X + s.PAD + 6, Y + 4, 500, 40), "FreshTitle", centre=0)
    end = Y + H - s.PAD - s.TALL
    m.radio("RadioButtonSystemMaps", (LEFT, TOP, 240, s.SHORT))
    m.radio("RadioButtonUserMaps", (LEFT + 248, TOP, 240, s.SHORT))
    m.list("ListboxMap", (LEFT, TOP + s.SHORT + 8, 656, end - TOP - s.SHORT - 20))
    size = end - TOP - 12
    m.place("WinMapPreview", RIGHT - 496, TOP, 496, size)
    m.spots("WinMapPreview")
    buttons(m, "ButtonBack", "ButtonOK")


SCREENS = {"menus/skirmishgameoptionsmenu": skirmish, "menus/skirmishmapselectmenu": maps,
           "menus/langameoptionsmenu": network, "menus/lanmapselectmenu": maps}
