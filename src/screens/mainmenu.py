"""Main menu. First step: the old art on an even 16:9 grid."""
from style import GRID


def make(layout):
    """Scale everything by 1.2 and keep it at the same distance from the right edge."""
    for w in layout.walk():
        l, t, r, b = w.rect
        if (l, r) == (0, 800):
            w.set_rect((0, 0, *GRID), GRID)
            continue
        k, shift = 1.2, GRID[0] - 800 * 1.2
        w.set_rect((round(l * k + shift), round(t * k), round(r * k + shift), round(b * k)), GRID)


SCREENS = {"menus/mainmenu": make}
