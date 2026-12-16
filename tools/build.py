"""Build the mod.

  python tools/build.py                        make work/build and test/build/FreshMenus.big
  python tools/build.py --keep phase-2         also keep it as builds/phase-2
  python tools/build.py --install              also copy it to Mods\\Fresh Menus
  python tools/build.py --install-with Russia  also copy it into Mods\\Russia

--install and --install-with run check.py and the start test first, and copy
nothing if either of them does not pass.
"""
import argparse
import importlib
import json
import os
import shutil
import sys

import bigfile
import wnd
from paths import BUILDS, MOD, MODS, ORIGINAL, PROJECT, SOURCE, TEST, WORK

sys.path.insert(0, SOURCE)
NAME = "FreshMenus.big"
# FRESH_OUT gives a build its own folder, so that a long test is not disturbed by newer builds.
OUT = os.environ.get("FRESH_OUT", "build")
LOOSE = os.path.join(WORK, OUT)
PACKED = os.path.join(TEST, OUT)
PASSED = os.path.join(WORK, "passed.json")
BIG_MODS = ("shockwave", "rise of the reds", "rotr", "contra")


def write(inner, data):
    """Put one file in the build folder. Names there are lower case."""
    p = os.path.join(LOOSE, *inner.lower().split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("latin-1"))


def build(only=None):
    """Run the style file and every screen, then pack the result."""
    shutil.rmtree(LOOSE, ignore_errors=True)
    os.makedirs(LOOSE)
    changes = []
    style = os.path.join(SOURCE, "art.py")
    if os.path.exists(style):
        importlib.import_module("art").make(write)
    for n in sorted(os.listdir(os.path.join(SOURCE, "screens"))):
        if n.endswith(".py") and (not only or n[:-3] in only):
            mod = importlib.import_module("screens." + n[:-3])
            for name, make in mod.SCREENS.items():
                layout = wnd.load(os.path.join(ORIGINAL, "window", *name.split("/")) + ".wnd")
                make(layout)
                write("window/%s.wnd" % name, wnd.dump(layout))
            for name, change in getattr(mod, "FILES", {}).items():
                with open(os.path.join(ORIGINAL, *name.split("/")), "rb") as f:
                    write(name, change(f.read().decode("latin-1")))
            changes += getattr(mod, "TRANSITIONS", [])
    if changes:
        import transitions
        write("data/ini/windowtransitions.ini", transitions.edit(changes))
    files = {}
    for folder, _, names in os.walk(LOOSE):
        for n in names:
            p = os.path.join(folder, n)
            with open(p, "rb") as f:
                files[os.path.relpath(p, LOOSE).replace("/", "\\")] = f.read()
    os.makedirs(PACKED, exist_ok=True)
    out = os.path.join(PACKED, NAME)
    bigfile.write(out, files)
    back = bigfile.index(out)
    assert all(bigfile.read(out, back[n]) == d for n, d in files.items()), "packing went wrong"
    return out, sorted(files)


def fingerprint(path):
    import hashlib
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def tested(path):
    """True when this exact file has passed check.py and the start test."""
    import check
    import start_test
    mark = fingerprint(path)
    if os.path.exists(PASSED) and mark in json.load(open(PASSED)):
        return True
    faults = check.check(LOOSE)
    if faults:
        print("check.py: FAIL", *faults, sep="\n  ")
        return False
    print("check.py: PASS")
    ok, why = start_test.run(PACKED, "start" if OUT == "build" else "start-" + OUT)
    print("start test:", {True: "PASS", False: "FAIL", None: "SKIPPED"}[ok], *why)
    if not ok:
        return False
    marks = json.load(open(PASSED)) if os.path.exists(PASSED) else []
    json.dump(marks + [mark], open(PASSED, "w"))
    return True


def clashes(folder, files):
    """Files that another mod in the same folder also holds."""
    mine, out = {f.lower() for f in files}, []
    for n in sorted(os.listdir(folder)):
        if n.lower().endswith(".big") and n.lower() != NAME.lower():
            out += ["%s: %s" % (n, f) for f in bigfile.index(os.path.join(folder, n))
                    if f.lower().replace("/", "\\") in mine]
    return out


def install_with(name, path, files):
    folder = os.path.join(MODS, name)
    if not os.path.isdir(folder):
        sys.exit("There is no mod folder called %s. Nothing was copied." % name)
    if any(b in name.lower() for b in BIG_MODS):
        sys.exit("%s has its own menus and must not be mixed with this one. Nothing was copied." % name)
    both = clashes(folder, files)
    if both:
        print("WARNING: these files are in both mods, and only one copy of each can be used:",
              *both, sep="\n  ")
    shutil.copy2(path, os.path.join(folder, NAME))
    print("Copied to", folder)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep")
    ap.add_argument("--only", help="build just these files of src/screens, for hunting a fault: a,b,c")
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--install-with", metavar="MOD")
    a = ap.parse_args()
    path, files = build(a.only and a.only.split(","))
    print("Built %s: %d files, %d KB" % (os.path.relpath(path, PROJECT), len(files),
                                         os.path.getsize(path) // 1024))
    if a.keep or a.install or a.install_with:
        if not tested(path):
            sys.exit("Nothing was copied.")
        if a.keep:
            d = os.path.join(BUILDS, a.keep)
            os.makedirs(d, exist_ok=True)
            shutil.copy2(path, os.path.join(d, NAME))
            print("Kept in", os.path.relpath(d, PROJECT))
        if a.install:
            os.makedirs(MOD, exist_ok=True)
            shutil.copy2(path, os.path.join(MOD, NAME))
            print("Installed in", MOD)
        if a.install_with:
            install_with(a.install_with, path, files)
