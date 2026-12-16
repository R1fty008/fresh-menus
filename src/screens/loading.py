"""Loading pages."""
import style as s
from kit import Screen
from screens.challenge import bar

X, Y, W, H = 40, 36, 1200, 648
LEFT, RIGHT = X + s.PAD, X + W - s.PAD


def first(layout):
    """While the main menu loads. The game puts an old 4:3 picture on the page
    itself, so the page shows plain colour and the map sheet lies on top."""
    m = Screen(layout)
    page = m.panel("ParentShellGameLoadScreen", (0, 0, *s.GRID), s.BACK, s.NONE)
    m.picture(page, "FreshSheet", "FreshSheet", (0, 0, *s.GRID), first=True)
    m.picture(page, "FreshLogo", "GeneralsLogo", (410, 250, 460, 149))
    m.progress("ProgressLoad", (410, 440, 460, 10))
    m.text("StaticTextLegal", (240, 620, 800, 44), "FreshSmall", s.DIM, 1)


def battle(layout):
    """Skirmish and local network."""
    m = Screen(layout)
    page = m.panel("ParentMultiplayerLoadScreen", (0, 0, *s.GRID), s.BACK, s.NONE)
    m.picture(page, "FreshSheet", "FreshSheet", (0, 0, *s.GRID), first=True)
    inner = [c for c in page.children if c.type == "USER" and not c.name][0]
    inner.flag("SEE_THRU", False)
    m.panel(inner, (X, Y, W, H))
    m.drop([c for c in inner.children if c.type == "USER" and not c.name][0])
    m.add_panel(inner, "FreshWindowBar", (X + 1, Y + 1, W - 2, 46), (30, 32, 22, 255), s.NONE)
    m.text("LocalGeneralName", (LEFT - 3, Y + 4, 800, 40), "FreshTitle", centre=0)
    top, size = Y + 62, 256
    m.add_panel(inner, "FreshPortrait", (LEFT, top, size, size), s.WELL)
    m.place("LocalGeneralPortrait", LEFT + 1, top + 1, size - 2, size - 2)
    m.add_panel(inner, "FreshFeatures", (LEFT + size + s.PAD, top, W - 4 * s.PAD - 2 * size, size), s.WELL)
    m.text("LocalGeneralFeatures", (LEFT + size + 2 * s.PAD, top + s.GAP, W - 6 * s.PAD - 2 * size, size - 2 * s.GAP),
           centre=1)
    m.place("WinMapPreview", RIGHT - size, top, size, size)
    m.spots("WinMapPreview")
    y = top + size + s.PAD
    cols = [("Player", 0, 300), ("Side", 308, 380), ("Team", 696, 80), ("Progress", 800, RIGHT - LEFT - 800 - s.GAP)]
    m.add_panel(inner, "FreshTable", (LEFT, y, RIGHT - LEFT, s.BAR + 8 * 28 + 4), s.WELL)
    for n, x, w in cols:
        m.text("StaticText%sTitle" % n, (LEFT + x, y + 1, w, s.BAR - 2), "FreshHeading", s.HEAD, 0)
        for p in range(8):
            yy = y + s.BAR + p * 28
            if n == "Progress":
                m.progress("ProgressLoad%d" % p, (LEFT + x + 8, yy + 8, w - 8, 12))
            else:
                m.text("StaticText%s%d" % (n, p), (LEFT + x, yy, w, 28), centre=0)


def mission(layout):
    """Campaign: the film and the picture behind it are 4:3, so they are shown
    at their own proportions in the middle, with plain sides."""
    m = Screen(layout)
    page = m.place("ParentSinglePlayerLoadScreen", 160, 0, 960, 720)
    for n, x in enumerate((0, 1120)):
        m.add_panel(page, "FreshSide%d" % n, (x, 0, 160, 720), (0, 0, 0, 255), s.NONE)
    m.panel("ObjectivesWin", fill=(17, 19, 13, 225), line=s.LINE)
    x, y, r, b = m["ObjectivesWin"].rect
    for n in range(5):
        m.text("StaticTextLine%d" % n, (x + s.GAP, y + 4 + n * 33, r - x - 2 * s.GAP, 32), "FreshMenu", centre=0)
    for n in range(4):
        m.text("StaticTextCameoText%d" % n, style="FreshText", centre=1)
    bar(m)
    for c in (m["ParentLoadingBar"], m["ProgressLoad"]):
        m.place(c, 200, 676, 880, 14)


def transfer(layout):
    """Sending a map to the other players."""
    m = Screen(layout)
    m.sheet("ParentMapTransferScreen")
    page = m["ParentMapTransferScreen"]
    x, y, w, h = 200, 120, 880, 448
    inner = [c for c in page.children if c.type == "USER"][0]
    m.panel(inner, (x, y, w, h))
    m.add_panel(inner, "FreshWindowBar", (x + 1, y + 1, w - 2, 46), (30, 32, 22, 255), s.NONE)
    m.text(m.words("GUI:Loading"), (x + s.PAD - 3, y + 4, 500, 40), "FreshTitle", centre=0)
    m.drop("Line")
    m.text("StaticTextCurrentFile", (x + s.PAD, y + 56, w - 2 * s.PAD, 32), centre=1)
    top = y + 96
    for parent, title, row, xx, ww in (
            ("ParentPlayerNameColumn", "StaticTextPlayerTitle", "StaticTextPlayer", 0, 280),
            ("ParentProgressColumn", "StaticTextProgressTitle", "ProgressLoad", 288, 272),
            ("ParentProgressStatusColumn", "StaticTextProgressTextTitle", "StaticTextProgress", 576, 272)):
        m.place(parent, x + s.PAD + xx, top, ww, 28 + 8 * 30)
        m.text(title, (x + s.PAD + xx, top, ww, 28), "FreshHeading", s.HEAD, 0)
        for p in range(8):
            yy = top + 28 + p * 30
            if row == "ProgressLoad":
                m.progress(row + str(p), (x + s.PAD + xx + 7, yy + 9, ww - 16, 12))
            else:
                m.text(row + str(p), (x + s.PAD + xx, yy, ww, 30), centre=0)
    m.text("StaticTextTimeout", (x + w - s.PAD - 320, y + h - 44, 320, 32), colour=s.DIM, centre=1)


SCREENS = {"menus/shellgameloadscreen": first, "menus/multiplayerloadscreen": battle,
           "menus/singleplayerloadscreen": mission, "menus/maptransferscreen": transfer}
