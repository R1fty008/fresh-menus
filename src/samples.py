"""Made-up contents, so that previews look like the screens do during play."""
BORDERS = ["MapBorder", "MapBorder1", "MapBorder2", "MapBorder3", "MapBorder4"]
OLD = ["Button%s%s" % (f, b) for f in ("USA", "GLA", "China") for b in ("RecentSave", "LoadGame")]
EMBLEMS = ["US", "GLA", "China", "Training", "Skirmish"]


def menu(shown, **more):
    out = {n: {"hide": True} for n in BORDERS if n != shown}
    out.update({n: {"hide": True} for n in OLD})
    out.update(more)
    return out


ROW = {"WinFaction" + e: {"show": True} for e in EMBLEMS}
MAIN = ["menus/mainmenu"]

# name: (layouts from back to front, contents, whether the battle is behind it)
SCENES = {
    "main_menu": (MAIN, menu("MapBorder2", ButtonMultiplayer={"state": "hover"}), True),
    "main_solo": (MAIN, menu("MapBorder", ButtonChina={"state": "hover"}, **{
        **ROW, "WinFactionChina": {}, "WinFactionChinaMedium": {"show": True}}), True),
    "main_multiplayer": (MAIN, menu("MapBorder1", ButtonNetwork={"state": "pressed"}), True),
    "main_load": (MAIN, menu("MapBorder3"), True),
    "main_difficulty": (MAIN, menu("MapBorder4", ButtonMedium={"state": "hover"}, WinGrowMarker={
        "show": True, "image": "SAFactionLogo144_US"}), True),
    "exit_message": (MAIN + ["menus/quitmessagebox"], menu("MapBorder2", **{
        "StaticTextTitle": {"text": "EXIT?"}, "StaticTextMessage": {"text": "Are you sure you want to exit?"},
        "ButtonYes": {"show": True}, "ButtonNo": {"show": True, "at": "ButtonCancel", "state": "hover"}}), True),
}

OPTIONS = {
    "ComboBoxResolution": {"text": "2560 x 1440"}, "ComboBoxDetail": {"text": "High"},
    "ComboBoxIP": {"text": "192.168.1.20"}, "ComboBoxOnlineIP": {"text": "192.168.1.20"},
    "SliderMusicVolume": {"value": .4}, "SliderSFXVolume": {"value": .8, "state": "hover"},
    "SliderVoiceVolume": {"value": .7}, "SliderScrollSpeed": {"value": .5}, "SliderGamma": {"value": .5},
    "Retaliation": {"checked": True}, "CheckDoubleClickAttackMove": {"state": "hover"},
    "ButtonDefaults": {"state": "pressed"}, "LabelVersion": {"text": "Version 1.04"},
    "Check3DShadows": {"checked": True}, "CheckShowProps": {"checked": True}}
SCENES["options"] = (MAIN + ["menus/optionsmenu"], menu("MapBorder2", **OPTIONS), True)
SCENES["options_list"] = (MAIN + ["menus/optionsmenu"], menu("MapBorder2", **{**OPTIONS, "ComboBoxResolution": {
    "text": "2560 x 1440", "open": True, "selected": 3,
    "rows": ["1600 x 900", "1680 x 1050", "1920 x 1080", "2560 x 1440"]}}), True)
SCENES["options_advanced"] = (MAIN + ["menus/optionsmenu"], menu("MapBorder2", **{
    **OPTIONS, "WinAdvancedDisplayOptions": {"show": True}}), True)

ARMIES = ["Random", "USA", "USA Superweapon General", "USA Laser General", "USA Air Force General", "China",
          "China Tank General", "China Infantry General", "China Nuke General", "GLA", "GLA Toxin General",
          "GLA Demolition General", "GLA Stealth General", "Russia"]
SLOTS = {"TextEntryPlayerName": {"text": "Commander"}, "TextEntryMapDisplay": {"text": "Tournament Desert (2)"},
         "ComboBoxStartingCash": {"text": "$10000"}, "SliderGameSpeed": {"value": .35},
         "StaticTextGameSpeed": {"text": "30"}, "ComboBoxPlayer0": {"text": "Commander"}}
for n in range(8):
    if n:
        SLOTS["ComboBoxPlayer%d" % n] = {"text": "Medium Army" if n < 4 else "Open"}
    SLOTS["ComboBoxColor%d" % n] = {"text": ["Gold", "Red", "Blue", "Green"][n] if n < 4 else "???"}
    SLOTS["ComboBoxPlayerTemplate%d" % n] = {"text": ARMIES[n * 2 + 2] if n < 4 else "Random"}
    SLOTS["ComboBoxTeam%d" % n] = {"text": str(n // 2 + 1) if n < 4 else "None"}
SETUP = ["menus/skirmishgameoptionsmenu"]
SCENES["skirmish"] = (SETUP, SLOTS, True)
SCENES["skirmish_armies"] = (SETUP, {**SLOTS, "ComboBoxPlayerTemplate0": {
    "text": "USA Superweapon General", "open": True, "rows": ARMIES, "selected": 2}}, True)
MAPS = {"rows": [("", n) for n in ("Alpine Assault (2)", "Armored Fury (8)", "Barren Badlands (2)",
        "Bitter Winter (2)", "Bombardment Beach (2)", "Dark Mountain (4)", "Dark Night (4)", "Death Valley (2)",
        "Desert Fury (2)", "Dust Devil (2)", "El Scorcho (6)", "Fallen Empire (4)", "Final Crusade (2)",
        "Flash Fire (2)", "Fortress Avalanche (6)", "Golden Oasis (6)")], "selected": 5}
SCENES["skirmish_map"] = (SETUP + ["menus/skirmishmapselectmenu"], {
    **SLOTS, "ListboxMap": MAPS, "RadioButtonSystemMaps": {"checked": True}}, True)
TALK = {"rows": ["Commander has joined the game.", "Marshal: ready when you are"]}
SCENES["network_game"] = (["menus/langameoptionsmenu"], {**SLOTS, "ListboxChatWindowLanGame": TALK}, True)
SCENES["network_map"] = (["menus/langameoptionsmenu", "menus/lanmapselectmenu"], {
    **SLOTS, "ListboxMap": {**MAPS, "rows": [r[1] for r in MAPS["rows"]]},
    "RadioButtonSystemMaps": {"checked": True}}, True)
SCENES["network_lobby"] = (["menus/lanlobbymenu"], {
    "TextEntryPlayerName": {"text": "Commander"}, "ListboxPlayers": {"rows": ["Commander", "Marshal"]},
    "ListboxGames": {"rows": ["Marshal's game"], "selected": 0}, "ListboxChatWindowLanLobby": TALK,
    "StaticTextGameInfo": {"text": "Tournament Desert (2)"}}, True)
SCENES["network_direct"] = (["menus/networkdirectconnect"], {
    "EditPlayerName": {"text": "Commander"}, "StaticLocalIP": {"text": "192.168.1.20"}}, True)
SCORE = {"StaticTextPlayer%d" % n: {"text": t, "colour": c} for n, (t, c) in enumerate([
    ("Commander", (233, 226, 43, 255)), ("Medium Army", (233, 60, 50, 255)), ("Hard Army", (90, 150, 240, 255)),
    ("Easy Army", (100, 220, 90, 255))])}
for p in range(8):
    SCORE["StaticTextObserver%d" % p] = {"hide": True}
    for c in ("UnitsBuilt", "UnitsLost", "UnitsDestroyed", "BuildingsBuilt", "BuildingsLost", "BuildingsDestroyed",
              "Resources"):
        SCORE["StaticText%s%d" % (c, p)] = {"text": str((p + 3) * len(c) * 7)} if p < 4 else {"hide": True}
    if p > 3:
        SCORE["StaticTextPlayer%d" % p] = {"hide": True}
ADVICE = {"ListboxChatWindowScoreScreen": {"hide": True}, "TextEntryChat": {"hide": True},
          "ButtonEmote": {"hide": True}, "ButtonBuddy": {"hide": True},
          "ListboxWarschoolAdvice": {"rows": ["", "Try building more supply centres early in the battle."]}}
SCENES["score"] = (["menus/scorescreen"], {**SCORE, **ADVICE}, True)
SCENES["score_network"] = (["menus/scorescreen"], {
    **SCORE, "ListboxWarschoolAdvice": {"hide": True}, "StaticTextWarSchool": {"hide": True},
    "ListboxChatWindowScoreScreen": TALK}, True)
SCENES["score_challenge"] = (["menus/scorescreen"], {
    "ParentScoreScreen": {"image": "GeneralsChallengeWinLoss"}, "MainBackdrop": {"hide": True},
    "GadgetParent": {"hide": True}, "BigPortrait": {"show": True, "image": "SAFactionLogo144_US"},
    "ChallengeWinLossText": {"show": True, "text": "General Townes has been defeated"},
    "GeneralRemarks": {"show": True, "text": "You have not heard the last of me, General."}}, True)
