"""Walk through the menus in the real game and take a picture of each screen.

  python tools/tour.py out_name [mod folder] [--size 1920x1080] [--stops main,solo,...]

Buttons are found by name in the layout files the game is using, so the same
walk works with and without the mod. Nothing is saved: the settings files are
put back afterwards.
"""
import argparse
import os

import bigfile
import game
import wnd
from paths import ORIGINAL, PROJECT


class Layouts:
    """Finds a control's middle on screen, from the mod or the original game."""

    def __init__(self, mod, size):
        self.size, self.files = size, {}
        if mod:
            for n in os.listdir(mod):
                if n.lower().endswith(".big"):
                    p = os.path.join(mod, n)
                    for name, entry in bigfile.index(p).items():
                        self.files[name.lower()] = (p, entry)

    def load(self, screen):
        key = "window\\menus\\%s.wnd" % screen.lower()
        if key in self.files:
            return wnd.parse(bigfile.read(*self.files[key]).decode("latin-1"))
        p = os.path.join(ORIGINAL, *key.split("\\"))
        return wnd.load(p if os.path.exists(p) else os.path.join(ORIGINAL, "window", screen.lower() + ".wnd"))

    def middle(self, screen, control):
        w = self.load(screen).find(control)
        (l, t, r, b), (cw, ch) = w.rect, w.creation
        return (l + r) / 2 * self.size[0] / cw, (t + b) / 2 * self.size[1] / ch


# name: (how to get there from the stop before, as (screen, control) presses)
WALK = [
    ("main", []),
    ("solo", [("MainMenu", "ButtonSinglePlayer")]),
    ("difficulty", [("MainMenu", "ButtonUSA")]),
    ("solo2", [("MainMenu", "ButtonDiffBack")]),
    ("skirmish", [("MainMenu", "ButtonSkirmish")]),
    ("army", [("SkirmishGameOptionsMenu", "ComboBoxPlayerTemplate0")]),
    ("mapselect", [("SkirmishGameOptionsMenu", "ComboBoxPlayerTemplate0"),
                   ("SkirmishGameOptionsMenu", "ButtonSelectMap")]),
    ("skirmish2", [("SkirmishMapSelectMenu", "ButtonBack")]),
    ("main2", [("SkirmishGameOptionsMenu", "ButtonBack")]),
    ("multiplayer", [("MainMenu", "ButtonMultiplayer")]),
    ("lanlobby", [("MainMenu", "ButtonNetwork")]),
    ("langame", [("LanLobbyMenu", "ButtonHost")]),
    ("lanlobby2", [("LanGameOptionsMenu", "ButtonBack")]),
    ("main3", [("LanLobbyMenu", "ButtonBack")]),
    ("loadmenu", [("MainMenu", "ButtonLoadReplay")]),
    ("saveload", [("MainMenu", "ButtonLoadGame")]),
    ("replay", [("SaveLoad", "ButtonBack"), ("MainMenu", "ButtonLoadReplay"), ("MainMenu", "ButtonReplay")]),
    ("main4", [("ReplayMenu", "ButtonBack")]),
    ("options", [("MainMenu", "ButtonOptions")]),
    ("main5", [("OptionsMenu", "ButtonBack")]),
    ("exit", [("MainMenu", "ButtonExit")]),
]


def tour(out, mod=None, size=(2560, 1440), stops=None, pause=3.5):
    folder = os.path.join(PROJECT, "work", "shots", out)
    seen = []
    with game.Game(mod and os.path.abspath(mod), size) as g:
        at = Layouts(g.mod, size)
        g.wait(35)
        for n in range(12):
            g.move(size[0] * .5 + n * 9, size[1] * .8)
        game.time.sleep(4)
        for name, presses in WALK:
            for screen, control in presses:
                x, y = at.middle(screen, control)
                if control.startswith("ComboBox"):
                    x += 0
                g.click(x, y, pause)
            g.move(size[0] * .995, size[1] * .995)
            game.time.sleep(0.5)
            if g.problems():
                break
            if not stops or name in stops:
                g.picture(os.path.join(folder, name + ".png"))
                seen.append(name)
            if stops and name == stops[-1]:
                break
        return seen, g.problems()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("mod", nargs="?")
    ap.add_argument("--size", default="2560x1440")
    ap.add_argument("--stops")
    a = ap.parse_args()
    print(*tour(a.out, a.mod, tuple(int(n) for n in a.size.split("x")),
                a.stops and a.stops.split(",")), sep="\n")
