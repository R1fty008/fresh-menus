"""Saved games and recorded battles, from the main menu and during play."""
import style as s
from kit import Screen

WHOLE, POPUP = (40, 36, 1200, 648), (280, 80, 720, 560)


def foot(m, rect, buttons, wide):
    x, y, w, h = rect
    for n, b in enumerate(reversed(buttons)):
        m.button(b, (x + w - s.PAD - wide - n * (wide + s.GAP), y + h - s.PAD - s.TALL, wide, s.TALL),
                 "Main" if n == 0 else "Plain")


def saves(m, rect, wide):
    x, y, w, h = rect
    m.window("SaveLoadMenu", rect, m.words("GUI:SelectAGame"))
    m.drop("line")
    m.place("MenuButtonFrame", x + s.PAD, y + h - s.PAD - s.TALL, w - 2 * s.PAD, s.TALL)
    m.clear("MenuButtonFrame")
    m.list("ListboxGames", (x + s.PAD, y + 60, w - 2 * s.PAD, h - 60 - s.TALL - 2 * s.PAD - 4))
    foot(m, rect, ["ButtonBack", "ButtonDelete", "ButtonSave", "ButtonLoad"], wide)
    m.question("LoadConfirmParent", m.words("GUI:LoadGameConfirmation"), "ButtonLoadConfirm", "ButtonLoadCancel")
    m.question("OverwriteConfirmParent", m.words("GUI:OverwriteSaveConfirmation"), "ButtonOverwriteConfirm",
               "ButtonOverwriteCancel", "Red")
    m.question("SaveDescParent", m.words("GUI:EnterSaveDesc"), "ButtonSaveDescConfirm", "ButtonSaveDescCancel",
               entry="EntryDesc")
    m.question("DeleteConfirmParent", m.words("GUI:ConfirmDelete"), "ButtonDeleteConfirm", "ButtonDeleteCancel", "Red")


def saveload(layout):
    m = Screen(layout)
    m.panel("SaveLoadParent", fill=s.SHADE, line=s.NONE)
    saves(m, WHOLE, 200)


def popup(layout):
    m = Screen(layout)
    saves(m, POPUP, 160)
    m.panel("SaveLoadMenu", fill=s.SOLID)


def replay(layout):
    m = Screen(layout)
    x, y, w, h = WHOLE
    m.panel("ParentReplayMenu", fill=s.SHADE, line=s.NONE)
    title = [c for c in m["GadgetParent"].children if c.type == "STATICTEXT"][0]
    inner = [c for c in m["GadgetParent"].children if c.type == "USER"][0]
    m.window("GadgetParent", WHOLE, title)
    m.place(inner, x + 1, y + 50, w - 2, h - 52)
    m.clear(inner)
    m.drop("Line")
    m.list("ListboxReplayFiles", (x + s.PAD, y + 60, w - 2 * s.PAD, h - 60 - s.TALL - 2 * s.PAD - 4))
    foot(m, WHOLE, ["ButtonBack", "ButtonDeleteReplay", "ButtonCopyReplay", "ButtonLoadReplay"], 200)


def savereplay(layout):
    m = Screen(layout)
    x, y, w, h = POPUP
    m.panel("PopupReplayMenu", fill=s.SHADE, line=s.NONE)
    m.window("PopupReplaySubMenu", POPUP, "StaticTextTitle")
    m.panel("PopupReplaySubMenu", fill=s.SOLID)
    m.drop("Line")
    m.place("MenuButtonFrame", x + s.PAD, y + h - s.PAD - s.TALL, w - 2 * s.PAD, s.TALL)
    m.clear("MenuButtonFrame")
    m.list("ListboxGames", (x + s.PAD, y + 60, w - 2 * s.PAD, 396))
    m.entry("TextEntryReplayName", (x + s.PAD, y + 464, w - 2 * s.PAD, s.ROW + 2))
    foot(m, POPUP, ["ButtonBack", "ButtonSave"], 160)
    box = (x + (w - 440) // 2, y + 180, 440, 140)
    m.panel("PopupReplaySaved", box, s.SOLID, s.LINE)
    m.text("StaticReplaySaved", box, "FreshTitle", centre=1)


SCREENS = {"menus/saveload": saveload, "menus/popupsaveload": popup, "menus/replaymenu": replay,
           "menus/popupreplay": savereplay}
