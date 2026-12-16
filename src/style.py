"""The one place for colours, sizes, letters and spacing of every screen."""
GRID = (1280, 720)      # every screen is laid out on this grid and scales evenly

# -- colours (red, green, blue, opacity up to 255) --------------------------
NONE = (0, 0, 0, 0)
BACK = (10, 11, 8, 255)         # behind a whole screen
SHADE = (6, 7, 5, 150)          # darkens the battle behind a window
PANEL = (17, 19, 13, 238)       # panels
SOLID = (17, 19, 13, 255)       # windows that lie on top of other windows
WELL = (9, 10, 7, 235)          # lists and boxes to type in, set into a panel
LINE = (86, 88, 66, 255)        # thin lines
FAINT = (54, 56, 42, 255)       # lines that should stay in the background
TEXT = (232, 226, 210, 255)
DIM = (168, 163, 144, 255)      # small labels
HEAD = (201, 193, 158, 255)     # names of panels: khaki, so that amber only means "chosen" or "main"
OFF = (112, 110, 96, 255)       # switched off
AMBER = (232, 163, 61, 255)
RED = (205, 74, 54, 255)
INK = (18, 15, 8, 255)          # letters on solid amber
SHADOW = (0, 0, 0, 170)

# -- spacing, in grid units -------------------------------------------------
EDGE = 40       # from the edge of the screen
PAD = 16        # inside a panel
GAP = 8         # between things that belong together
TALL = 36       # main buttons
SHORT = 28      # smaller buttons
ROW = 24        # drop-down lists, typing boxes and tick boxes
BAR = 28        # the name strip on top of a panel

# -- letters: name: (Windows font, size, bold) ------------------------------
HEAVY = "Bahnschrift SemiBold Condensed"
BODY = "Segoe UI"
LETTERS = {
    "FreshTitle": (HEAVY, 19, False),       # name of the screen
    "FreshMenu": (HEAVY, 14, False),        # main buttons
    "FreshButton": (HEAVY, 11, False),      # smaller buttons
    "FreshHeading": (HEAVY, 11, False),     # name of a panel
    "FreshBig": (HEAVY, 26, False),
    "FreshText": (BODY, 9, False),          # everything else
    "FreshSmall": (BODY, 7, False),
}

# Controls that the game never shows at the same time (MainMenu.cpp).
NEVER_TOGETHER = {"menus/mainmenu": [
    ["MapBorder"], ["MapBorder1"], ["MapBorder2"], ["MapBorder3"], ["MapBorder4"],
    # Left over from an earlier menu. The game hides all six as soon as it starts.
    ["ButtonUSARecentSave"], ["ButtonUSALoadGame"], ["ButtonGLARecentSave"],
    ["ButtonGLALoadGame"], ["ButtonChinaRecentSave"], ["ButtonChinaLoadGame"]]}
# Ok and Yes share the first place, and the game shows only one of them (GameWindowManager.cpp).
for _name in ("menus/messagebox", "menus/quitmessagebox"):
    NEVER_TOGETHER[_name] = [["ButtonOk"], ["ButtonYes"]]
# The score screen shows either the chat or the advice (ScoreScreen.cpp).
NEVER_TOGETHER["menus/scorescreen"] = [["ListboxWarschoolAdvice"], ["ListboxChatWindowScoreScreen",
                                       "TextEntryChat", "ButtonEmote"]]
