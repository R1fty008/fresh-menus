# Fresh Menus

New widescreen menus for Command & Conquer Generals: Zero Hour. Only the look
and the layout of the menus change. `REPORT.md` says what is in it and what was
checked.

You need Windows, the game, Python 3, Pillow and numpy (`pip install pillow numpy`). Folder
locations are in `tools/paths.py`.

| Command | What it does |
| --- | --- |
| `python tools/extract.py` | Copies the original menus out of the game into `reference/`. Run this first. |
| `python tools/build.py` | Builds the mod into `test/build/FreshMenus.big`. |
| `python tools/check.py` | Compares the build with the originals and fails if anything is unsafe. |
| `python tools/previews.py` | Draws every screen into `previews/`. |
| `python tools/start_test.py test/build` | Opens the game with the build for 90 seconds and looks for crashes. |
| `python tools/tour.py name test/build` | Walks through the real menus and takes pictures. |
| `python tools/battle.py skirmish test/build` | Plays into a skirmish and out again, taking pictures. Also takes `challenge`, `campaign` or `credits`. |
| `python tools/test_check.py` | Breaks the build on purpose to prove that `check.py` notices. |
| `python tools/build.py --install` | Checks and tests the build, then copies it to `Mods\Fresh Menus`. |
| `python tools/build.py --install-with Russia` | The same, then copies it into `Mods\Russia` too. |

Colours, letters and spacing are all in `src/style.py`. Each screen has a file
in `src/screens/`.

`reference/` holds files that belong to Electronic Arts, and `builds/` holds
layouts made from them. Both stay out of git and must not be published.

The pictures in `previews/` show the game's own logo, battle and portraits, which
also belong to Electronic Arts.
