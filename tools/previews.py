"""Draw every finished screen into previews/, at both screen sizes.

  python tools/previews.py [name ...]
"""
import os
import sys

from PIL import Image

import preview
from assets import Assets
from paths import PREVIEWS, SOURCE, WORK

sys.path.insert(0, SOURCE)
import samples  # noqa: E402

SIZES = ((2560, 1440), (1920, 1080))


def battle(size):
    p = os.path.join(WORK, "shots", "start.png")
    return Image.open(p).convert("RGB") if os.path.exists(p) else None


def main(only):
    art = Assets(os.path.join(WORK, "build"))
    os.makedirs(PREVIEWS, exist_ok=True)
    for name, (layouts, sample, behind) in samples.SCENES.items():
        if only and not any(name.startswith(o) for o in only):
            continue
        for size in SIZES:
            p = preview.Painter(art, size, sample, battle(size) if behind else Image.new("RGB", size))
            for n in layouts:
                for w in art.layout(n).windows:
                    p.draw(w)
            p.finish().save(os.path.join(PREVIEWS, "%s_%d.png" % (name, size[1])))
            if size == SIZES[0]:
                print("%-24s %4d drawing steps" % (name, p.count))


if __name__ == "__main__":
    main(sys.argv[1:])
