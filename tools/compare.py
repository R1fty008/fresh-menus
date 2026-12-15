"""Compare a preview with a real picture of the game, control by control.

For each visible control, the real picture is searched a few pixels around the
place where the preview put it. A perfect preview has every offset at 0, 0.
"""
import numpy as np
from PIL import Image, ImageFilter


def edges(im):
    return np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float32)


def offsets(preview, real, boxes, reach=6):
    a, b, out = edges(preview), edges(real), {}
    for name, (l, t, r, bt) in boxes.items():
        l, t = max(l, reach), max(t, reach)
        r, bt = min(r, a.shape[1] - reach), min(bt, a.shape[0] - reach)
        p = a[t:bt, l:r]
        p = p - p.mean()
        best = (-2, 0, 0)
        for dy in range(-reach, reach + 1):
            for dx in range(-reach, reach + 1):
                q = b[t + dy:bt + dy, l + dx:r + dx]
                q = q - q.mean()
                score = float((p * q).sum() / (np.sqrt((p * p).sum() * (q * q).sum()) + 1e-6))
                best = max(best, (score, dx, dy))
        out[name] = (round(best[0], 2), best[1], best[2])
    return out


def side_by_side(preview, real, box, out):
    w, h = box[2] - box[0], box[3] - box[1]
    page = Image.new("RGB", (w * 2 + 10, h), "red")
    page.paste(preview.crop(box), (0, 0))
    page.paste(real.crop(box), (w + 10, 0))
    page.save(out)
