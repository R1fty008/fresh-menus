"""The one place for colours, sizes, letters and spacing."""
GRID = (1280, 720)      # every screen is laid out on this grid and scales evenly

# Controls that the game never shows at the same time (MainMenu.cpp).
NEVER_TOGETHER = {"menus/mainmenu": [
    ["MapBorder"], ["MapBorder1"], ["MapBorder2"], ["MapBorder3"], ["MapBorder4"],
    # Left over from an earlier menu. The game hides all six as soon as it starts.
    ["ButtonUSARecentSave"], ["ButtonUSALoadGame"], ["ButtonGLARecentSave"],
    ["ButtonGLALoadGame"], ["ButtonChinaRecentSave"], ["ButtonChinaLoadGame"]]}
