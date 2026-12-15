"""Check that the game still opens with a build of the mod.

  python tools/start_test.py                  no mod, to prove the test is fair
  python tools/start_test.py test\\build      the folder holding FreshMenus.big
"""
import argparse
import os
import sys

import game
from paths import PROJECT


def run(mod, name, size=None, seconds=90):
    """Return (passed or None when skipped, [problems])."""
    try:
        with game.Game(os.path.abspath(mod) if mod else None, size) as g:
            g.wait(seconds)
            problems = g.problems()
            if g.alive():
                g.picture(os.path.join(PROJECT, "work", "shots", name + ".png"))
            return not problems, problems
    except game.Busy as e:
        return None, [str(e)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mod", nargs="?")
    ap.add_argument("--name", default="start")
    ap.add_argument("--size", help="for example 1920x1080")
    a = ap.parse_args()
    ok, why = run(a.mod, a.name, a.size and tuple(int(n) for n in a.size.split("x")))
    print({True: "PASS", False: "FAIL", None: "SKIPPED"}[ok], *why, sep="\n  ")
    sys.exit(0 if ok else 2 if ok is None else 1)
