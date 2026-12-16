"""Score screen: the table after a battle, and the result of a Generals Challenge."""
import style as s
from kit import Screen, slots

X, Y, W, H = 40, 36, 1200, 648
LEFT, RIGHT = X + s.PAD, X + W - s.PAD
NAME, COL, ROW = 272, 128, 31
HEAD = ["UnitsBuilt", "UnitsLost", "UnitsDestroyed", "BuildingsConstructed", "BuildingsLost",
        "BuildingsDestroyed", "SuppliesCollected"]
CAMEO = ["UnitsCreated", "UnitsLost", "UnitsDestroyed", "BuildingCreated", "BuildingLost",
         "BuildingDestroyed", "SuppliesCollected"]
CELL = ["UnitsBuilt", "UnitsLost", "UnitsDestroyed", "BuildingsBuilt", "BuildingsLost",
        "BuildingsDestroyed", "Resources"]


def score(layout):
    m = Screen(layout)
    # Stays a picture: the game swaps it after a Generals Challenge battle.
    m.draw(m["ParentScoreScreen"], slots("FreshSheet"))
    m.panel("MainBackdrop", (X, Y, W, H))
    m.drop("Line")
    m.drop([c for c in m["MainBackdrop"].children if c.type == "USER" and not c.name][0])
    m.add_panel("MainBackdrop", "FreshScoreBar", (X + 1, Y + 1, W - 2, 96), (30, 32, 22, 255), s.NONE)
    # The game puts an old blue picture behind this page. The map sheet covers it, and
    # goes away together with the table after a Challenge battle.
    m.add_panel("MainBackdrop", "FreshScorePanel", (X, Y, W, H))
    m.picture("MainBackdrop", "FreshSheet", "FreshSheet", (0, 0, *s.GRID), first=True)
    top = Y + 102
    for n in range(0, 8, 2):
        m.add_panel("MainBackdrop", "FreshStripe%d" % n, (LEFT, top + n * ROW, RIGHT - LEFT, ROW),
                    (26, 28, 20, 238), s.NONE, first=False)
    m.text("StaticTextPlayerName", (LEFT + 38, Y + 62, NAME - 40, 28), "FreshHeading", s.HEAD, 0)
    for n in range(7):
        x = LEFT + NAME + n * COL
        m.place("Cameo" + CAMEO[n], x + (COL - 60) // 2, Y + 8, 60, 48)
        m.text("StaticText" + HEAD[n], (x, Y + 60, COL, 34), "FreshSmall", s.HEAD, 1)
    m.place("GadgetParent", LEFT, top, RIGHT - LEFT, 8 * ROW)
    for p in range(8):
        y = top + p * ROW
        m.place("GameWindowWinner%d" % p, LEFT + 6, y + 4, 24, 22)
        m.text("StaticTextPlayer%d" % p, (LEFT + 38, y, NAME - 40, ROW), centre=0)
        m.text("StaticTextObserver%d" % p, (LEFT + NAME, y, 7 * COL, ROW), centre=1)
        for n in range(7):
            m.text("StaticText%s%d" % (CELL[n], p), (LEFT + NAME + n * COL, y, COL, ROW), centre=1)

    y, foot = top + 8 * ROW + 12, Y + H - s.PAD - s.TALL
    end = foot - 12
    m.list("ListboxChatWindowScoreScreen", (LEFT, y, RIGHT - LEFT, end - y - 34))
    m.entry("TextEntryChat", (LEFT, end - 26, RIGHT - LEFT - 44, 26))
    m.send("ButtonEmote", RIGHT - 36, end - 27)
    m.text("StaticTextWarSchool", (LEFT + 8, y + 4, RIGHT - LEFT - 16, 28), "FreshHeading", s.HEAD, 1)
    m.list("ListboxWarschoolAdvice", (LEFT, y, RIGHT - LEFT, end - y))
    for n, b in enumerate(["ButtonSaveReplay", "ButtonBuddy", "ButtonContinue", "ButtonOk"]):
        m.button(b, (RIGHT - (4 - n) * 208 + s.GAP, foot, 200, s.TALL), "Main" if n == 3 else "Plain")
    m.text("StaticTextGameSaveComplete", (LEFT, foot + 6, 320, s.ROW), colour=s.AMBER, centre=0)

    m.place("BigPortrait", 480, 140, 320, 320)
    m.text("ChallengeWinLossText", (200, 52, 880, 70), "FreshTitle", centre=1)
    m.text("GeneralRemarks", (248, 482, 784, 96), "FreshText", centre=1)


SCREENS = {"menus/scorescreen": score}
