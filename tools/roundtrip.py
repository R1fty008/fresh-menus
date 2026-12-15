"""Prove every .wnd file can be read and written back without losing anything."""
import glob
import os
import sys

import wnd
from paths import ORIGINAL


def main():
    files = glob.glob(os.path.join(ORIGINAL, "window", "**", "*.wnd"), recursive=True)
    bad = controls = 0
    for path in files:
        with open(path, "rb") as f:
            before = f.read()
        layout = wnd.parse(before.decode("latin-1"))
        names = before.count(b"WINDOWTYPE")
        found = sum(1 for _ in layout.walk())
        controls += found
        if wnd.dump(layout).encode("latin-1") != before or names != found:
            bad += 1
            print("DIFFERENT", path, names, found)
    print("%d files, %d controls, %d files changed by reading and writing" % (len(files), controls, bad))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
