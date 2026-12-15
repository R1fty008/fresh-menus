"""Every folder the tools use, in one place."""
import os

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = r"E:\SteamLibrary\steamapps\common\Command & Conquer Generals - Zero Hour"
USER_DATA = os.path.join(os.path.expanduser("~"), "Documents",
                         "Command and Conquer Generals Zero Hour Data")
MODS = os.path.join(USER_DATA, "Mods")
MOD = os.path.join(MODS, "Fresh Menus")
REFERENCE = os.path.join(PROJECT, "reference")
ORIGINAL = os.path.join(REFERENCE, "game")
SOURCE = os.path.join(PROJECT, "src")
WORK = os.path.join(PROJECT, "work")
TEST = os.path.join(PROJECT, "test")
BUILDS = os.path.join(PROJECT, "builds")
PREVIEWS = os.path.join(PROJECT, "previews")
