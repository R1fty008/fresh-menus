"""Copy the menu files this mod needs out of the game's archives.

They go to reference/game, which is never committed. The game folder is only read.
"""
import glob
import json
import os

import bigfile
from paths import GAME, ORIGINAL

# Later archives win. This is the order the engine ends up using: the base game
# first, then Zero Hour, then the patches.
BASE = ["INI", "Textures", "Window", "English", "Patch"]
ZERO_HOUR = ["INIZH", "TexturesZH", "WindowZH", "EnglishZH", "PatchZH",
             "PatchINI", "PatchWindow", "PatchData"]


def archives():
    out = [os.path.join(GAME, "ZH_Generals", n + ".big") for n in BASE]
    return out + [os.path.join(GAME, n + ".big") for n in ZERO_HOUR]


def wanted(name):
    n = name.lower()
    return (n.endswith(".wnd") or n.endswith(".csf") or n.endswith(".str")
            or n.startswith("data\\ini\\mappedimages\\")
            or (n.endswith(".ini") and "\\object" not in n))


def main():
    found, textures = {}, {}
    for path in archives():
        for name, entry in bigfile.index(path).items():
            key = name.lower()
            if key.endswith((".tga", ".dds")):
                textures[os.path.basename(key.replace("\\", "/"))] = [path, name, *entry]
            if wanted(name):
                # The base game's menus are only a fallback.
                found[key] = (path, name, entry)
    origin = {}
    for key, (path, name, entry) in sorted(found.items()):
        out = os.path.join(ORIGINAL, *key.split("\\"))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(bigfile.read(path, entry))
        origin[key] = os.path.relpath(path, GAME)
    with open(os.path.join(ORIGINAL, "origin.json"), "w") as f:
        json.dump(origin, f, indent=1)
    with open(os.path.join(ORIGINAL, "textures.json"), "w") as f:
        json.dump(textures, f, indent=1)
    print("%d files extracted, %d textures indexed" % (len(origin), len(textures)))


if __name__ == "__main__":
    main()
