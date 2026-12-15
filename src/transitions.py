"""Changes to WindowTransitions.ini, the list of menu animations.

The game looks these groups up by name, so a group is never removed. Only the
lines that name a control are taken out or given another animation.
"""
import os
import re

from paths import ORIGINAL

ENTRY = re.compile(r"^[ \t]*Window[ \t]*\r?\n(?:(?!^[ \t]*End\b).*\n)*?^[ \t]*End[^\n]*\n", re.M | re.I)


def edit(changes):
    """`changes` holds ("remove", control) and ("style", old style, new style)."""
    with open(os.path.join(ORIGINAL, "data", "ini", "windowtransitions.ini"), "rb") as f:
        text = f.read().decode("latin-1")
    gone = {c[1].lower() for c in changes if c[0] == "remove"}
    styles = {c[1]: c[2] for c in changes if c[0] == "style"}

    def entry(m):
        s = m[0]
        name = re.search(r"WinName\s*=\s*(\S+)", s)
        if name and name[1].lower() in gone:
            return ""
        for old, new in styles.items():
            s = re.sub(r"(Style\s*=\s*)%s\b" % old, r"\g<1>" + new, s)
        return s

    return ENTRY.sub(entry, text)
