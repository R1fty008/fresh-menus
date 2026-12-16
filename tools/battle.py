"""Play a few real seconds and take pictures of the pages that need a battle.

  python tools/battle.py skirmish|challenge|campaign|credits  mod folder  [--size 1920x1080]

Pictures go to work/shots/<name>-<width>. Saved games, replays and settings are
put back exactly as they were.
"""
import argparse
import os

import game
from paths import PROJECT
from tour import Layouts

MAIN = "MainMenu"


def play(what, mod, size):
    folder = os.path.join(PROJECT, "work", "shots", "%s-%d" % (what, size[0]))
    with game.Game(os.path.abspath(mod), size) as g:
        at = Layouts(g.mod, size)

        def press(screen, control, pause=3.5):
            g.click(*at.middle(screen, control), pause)

        def shot(name):
            bad = g.problems()
            print(name, *bad, flush=True)
            if not bad:
                g.picture(os.path.join(folder, name + ".png"))
            return bad

        def away():
            g.move(size[0] * .6, size[1] * .4)

        def loading(seconds, every=2):
            end = game.time.time() + seconds
            n = 0
            while game.time.time() < end:
                if shot("load%02d" % n):
                    return
                n += 1
                game.time.sleep(every)

        for n in (3, 5, 7, 9):
            g.wait(n)
            shot("start%d" % n)
        g.wait(35)
        for n in range(12):
            g.move(size[0] * .5 + n * 9, size[1] * .8)
        game.time.sleep(4)
        if what == "credits":
            press(MAIN, "ButtonCredits", 14)
            shot("credits")
            return g.problems()
        press(MAIN, "ButtonSinglePlayer")
        if what == "skirmish":
            press(MAIN, "ButtonSkirmish")
            press("SkirmishGameOptionsMenu", "ButtonStart", .3)
            away()
            loading(24)
            press("ControlBar", "ButtonOptions")
            shot("quitmenu")
            press("QuitMenu", "ButtonOptions")
            shot("options")
            press("OptionsMenu", "ButtonBack")
            press("QuitMenu", "ButtonSaveLoad")
            shot("saveload")
            press("PopupSaveLoad", "ButtonBack")
            shot("quitmenu2")
            press("QuitMenu", "ButtonExit")
            shot("exit")
            press("QuitMessageBox", "ButtonYes", 8)
            shot("after_yes")
            game.time.sleep(8)
            shot("score")
            press("ScoreScreen", "ButtonSaveReplay")
            shot("savereplay")
            press("PopupReplay", "ButtonBack")
            press("ScoreScreen", "ButtonOk", 10)
            shot("back")
        elif what == "challenge":
            press(MAIN, "ButtonChallenge")
            shot("difficulty")
            press(MAIN, "ButtonEasy", 6)
            shot("choose")
            press("ChallengeMenu", "GeneralPosition0", 5)
            away()
            shot("chosen")
            press("ChallengeMenu", "ButtonPlay", .3)
            loading(16, .3)
        elif what == "campaign":
            press(MAIN, "ButtonUSA")
            press(MAIN, "ButtonEasy", .3)
            loading(80, 4)
        return g.problems()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what")
    ap.add_argument("mod")
    ap.add_argument("--size", default="2560x1440")
    a = ap.parse_args()
    print(a.what, play(a.what, a.mod, tuple(int(n) for n in a.size.split("x"))))
