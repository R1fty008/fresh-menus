"""Local network lobby, and joining a game by its address."""
import style as s
from kit import Screen

X, Y, W, H = 40, 36, 1200, 648
LEFT, RIGHT = X + s.PAD, X + W - s.PAD


def lobby(layout):
    m = Screen(layout)
    m.panel(layout.windows[0], fill=s.SHADE, line=s.NONE)
    m.window("GadgetParent", (X, Y, W, H), m.words("GUI:LANLobby"))
    m.drop("Line")
    y = Y + 10
    m.text(m.words("GUI:PlayerName"), (RIGHT - 460, y + 2, 120, s.ROW), centre=0)
    m.entry("TextEntryPlayerName", (RIGHT - 336, y + 2, 224, s.ROW + 1))
    m.button("ButtonClear", (RIGHT - 104, y, 104, s.SHORT))

    top, high, gap = Y + 60, 268, s.PAD
    wide = (RIGHT - LEFT - 2 * gap) // 3
    lists = [("GUI:Players", "ListboxPlayers"), ("GUI:Games", "ListboxGames"), ("GUI:GameInfo", "StaticTextGameInfo")]
    for n, (title, box) in enumerate(lists):
        x = LEFT + n * (wide + gap)
        m.add_panel("GadgetParent", "FreshList%d" % n, (x, top, wide, high))
        m.text(m.words(title), (x + 6, top + 1, wide - 12, s.BAR - 2), "FreshHeading", s.AMBER, 0)
        rect = (x + 1, top + s.BAR, wide - 2, high - s.BAR - 1)
        if box.startswith("List"):
            m.list(box, rect, line=s.NONE)
        else:
            m.text(box, rect, centre=1)
    y, foot = top + high + gap, Y + H - s.PAD - s.TALL
    end = foot - 12
    m.list("ListboxChatWindowLanLobby", (LEFT, y, RIGHT - LEFT, end - y - 34))
    m.entry("TextEntryChat", (LEFT, end - 26, RIGHT - LEFT - 44, 26))
    m.send("ButtonEmote", RIGHT - 36, end - 27)
    for n, b in enumerate(["ButtonBack", "ButtonDirectConnect", "ButtonJoin", "ButtonHost"]):
        m.button(b, (RIGHT - (4 - n) * 208 + s.GAP, foot, 200, s.TALL), "Main" if n == 3 else "Plain")


def direct(layout):
    m = Screen(layout)
    m.panel(layout.windows[0], fill=s.SHADE, line=s.NONE)
    x, y, w, h = 360, 180, 560, 320
    parent = m.panel("GadgetParent", (x, y, w, h), s.NONE, s.NONE)
    inner = [c for c in parent.children if c.type == "USER"][0]
    m.panel(inner, (x, y, w, h))
    m.add_panel(inner, "FreshWindowBar", (x + 1, y + 1, w - 2, 46), (30, 32, 22, 255), s.NONE)
    m.drop("Line")
    m.text("StaticWindowLabel", (x + s.PAD + 6, y + 4, w - 64, 40), "FreshTitle", centre=0)
    m.add_panel(inner, "FreshWindowMark", (x + s.PAD, y + 12, 4, 24), s.AMBER, s.AMBER, first=False)
    left = x + s.PAD
    for n, (title, box) in enumerate([("StaticPlayerNameDescription", "EditPlayerName"),
                                      ("StaticLocalIPDescription", "StaticLocalIP"),
                                      ("StaticRemoteIPDescription", "ComboboxRemoteIP")]):
        yy = y + 64 + n * 64
        m.text(title, (left - 7, yy, 280, s.ROW), colour=s.DIM, centre=0)
        c, rect = m[box], (left, yy + 24, 280, s.ROW + 1)
        if c.type == "COMBOBOX":
            m.combo(box, rect, 10)
        elif c.type == "ENTRYFIELD":
            m.entry(box, rect)
        else:
            m.text(box, (left - 7, yy + 24, 280, s.ROW), centre=0)
    bx = x + w - s.PAD - 208
    m.button("ButtonJoin", (bx, y + 64, 208, s.TALL), "Main")
    m.button("ButtonHost", (bx, y + 108, 208, s.TALL))
    m.button("ButtonBack", (bx, y + h - s.PAD - s.TALL, 208, s.TALL))


SCREENS = {"menus/lanlobbymenu": lobby, "menus/networkdirectconnect": direct}
