"""Put several pictures on one sheet, so they can be looked over quickly."""
import os
import sys

from PIL import Image, ImageDraw


def sheet(paths, out, cols=3, width=640):
    tiles = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        im = im.resize((width, width * im.height // im.width), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, im.height - 14), os.path.basename(p), fill="yellow",
                                stroke_width=2, stroke_fill="black")
        tiles.append(im)
    h = max(t.height for t in tiles)
    rows = -(-len(tiles) // cols)
    page = Image.new("RGB", (cols * width, rows * h))
    for i, t in enumerate(tiles):
        page.paste(t, (i % cols * width, i // cols * h))
    page.save(out)


if __name__ == "__main__":
    sheet(sys.argv[2:], sys.argv[1])
