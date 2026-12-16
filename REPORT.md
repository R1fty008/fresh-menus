# Fresh Menus: report

## Corrections to the facts in the brief

Most facts were right. These were not quite:

- **Letters do not all scale.** The plain font line of a button keeps its size at every screen size. Only named text styles ("header templates") grow with the screen, so every text now uses one.
- **Hiding a button takes two changes.** The menu animations in `WindowTransitions.ini` show every button they name. A hidden button must also be taken out of that file, or it comes back.
- **`ButtonCustomMission` is dead.** The source code never mentions it, and its label does not exist. It is now hidden.
- **`MapSelectMenu.wnd` is not used in the normal game.** Only test versions of the program open it.
- **The words on buttons are always centred by the game.** The column is on the left, but the words inside each button cannot be.
- **Menus run at 30 frames a second, but a skirmish ran at 60** in my test, because its speed setting was 60. That is not from this mod.

Confirmed: `WindowZH.big` holds 80 layouts, `PatchWindow.big` holds two newer ones, and a layout made for a 16:9 screen scales evenly.

## 1. What is in the finished version, and how to play it

Start `Zero Hour Mod Menu.exe` and choose **Fresh Menus**. The mod is one file:
`Documents\Command and Conquer Generals Zero Hour Data\Mods\Fresh Menus\FreshMenus.big`.

Redone screens:

- Main menu, with Solo Play, Multiplayer, Load and the difficulty choice
- The exit question and all other message windows
- Options
- Skirmish setup and its map selection
- Local network lobby, direct connect, game setup and map selection
- Score screen
- Save and load (from the main menu and during play), replays, saving a replay
- The quit menu during play
- Credits
- Generals Challenge: choosing a general
- Loading pages: main menu, skirmish and network battles, campaign, Generals Challenge, sending a map

The look is a command post briefing: dark olive panels, off-white words, khaki headings. Amber only marks what is chosen, what you point at, or the main button. Red only marks quitting, deleting and overwriting. Pages without a battle behind them lie on a map sheet with height lines, drawn by code.

Pictures of every screen are in `previews/`, at both sizes. The two main menu designs are in `previews/designs/`.

## 2. What was left out or could not work, and why

- **Online screens** (login, online lobby, ladder, buddies, online loading page) keep their old look. They were not in the list, and I cannot test them without an account.
- **Mission choice for test versions** (`MapSelectMenu`, `SinglePlayerMenu`) and the old difficulty window (`DifficultySelect`) are unchanged. The normal game never opens them.
- **The control bar during play** is unchanged, as you asked.
- **Campaign and Challenge loading pages are 4:3 with black sides.** Their films and pictures were made that way. Before, they were stretched wide.
- **Some blue remains**, because it is fixed in the program or is original art I may not redraw: the thin frame around map previews, the start circles on maps, the campaign pictures, the medals and the frames in the Challenge film.
- **Medals of the generals stay 40 dots wide at every screen size.** The program sets that. They look small at 2560 x 1440, so each now has the general's name and tactics beside it. Only the medal can be pressed, not the name.
- **The chosen medal only changes colour.** The program does that too. The biography below shows the choice in words.
- **Credits use the original letter shapes**, which the program chooses. Only the colour changed.

## 3. Choices I made for you

- Main menu: the full left column beat the floating panel, because words stay readable on any battle scene.
- Letters: Bahnschrift SemiBold Condensed for titles and buttons, Segoe UI for the rest. Both come with Windows.
- "Solo Play" is the amber main button of the main menu.
- The old flash animation of buttons became a simpler one that suits the new button shapes.
- Army lists show 15 rows before they scroll. Today they hold 13 (Random and 12 armies), so Russia fits with one row to spare.
- Headings are khaki, not amber. An earlier version used amber there too, which weakened it as a sign for "chosen".
- The score screen covers the old blue picture with the map sheet.
- The credits colours changed from blue to off-white. This is a copy of `Credits.ini` with three colour lines changed; every name is still there.
- The general's choice is a list by army instead of medals on a world map.
- Extra generals, if another mod adds them, would appear in the headings of that list without a name.
- I did not copy this mod into `Mods\Russia`, since you only asked for the option. To do so, run `python tools/build.py --install-with Russia` in this folder. Right now the two mods share no files.

## 4. What was checked

**Every build** was compared with the original menu files: no control was lost, every picture, text and sound it names exists, nothing lies off the screen and fixed words fit. I also broke a build in 13 different ways, and the check noticed each one.

**The start test** passed with no mod, and then for each phase and after each group of screens was added (the loading pages were tested together with everything else). It ran at 2560 x 1440 in a window, for 90 seconds each time. It only proves that the game opens and stays open.

**Seen in the real game**, with a program pressing the buttons and taking pictures:

| What | 2560 x 1440 | 1920 x 1080 |
| --- | --- | --- |
| Main menu, Solo Play, difficulty, Multiplayer and Load | yes | yes |
| Skirmish setup, open army list, map selection | yes | yes |
| Local network lobby and game setup, alone | yes | yes |
| Save and load, replays, Options, opened from the main menu | yes | yes |
| Skirmish from setup to loading page, battle, quit menu, exit question, score screen, save replay window and back | yes | yes |
| Choosing a general, Challenge loading page, battle opening | yes | no |
| Campaign loading page with its film, mission opening | yes | no |
| Credits | yes | no |

The frame counter in those pictures showed about 30 in the menus. It dipped for moments while something was loading.

These runs found faults that I then fixed: missing arrows on drop-down lists, a cut-off label in Options, old blue art around the score screen, and Challenge texts that did not line up with the film.

**Only seen as drawn previews, not in the game:** direct connect, sending a map, the advanced part of Options, the delete and overwrite questions, the network version of the quit menu, and the score screen after a Challenge or network game.

**The option to copy into another mod** was tried on pretend folders inside this project. It copied, warned about a shared file, and refused ShockWave.

Your settings, replays and saved games were backed up before each run and put back afterwards.

### What you still need to check in the game

- Every button goes to the right place.
- Options saves your changes after pressing Accept.
- A skirmish starts, plays and ends normally, also after winning.
- Menus still run at 30 frames a second in full screen. Press Exit there too: the exit question should appear. In a window the game closes at once, with or without this mod.
- Saving, loading and deleting a game, and saving and playing a replay.
- The page after winning or losing a Generals Challenge battle.
- A network game with a second computer: lobby, chat, joining, sending a map.
- The "Advanced" part of Options, opened by choosing Custom detail.

## 5. Going back to an earlier build

Tested builds are in this project under `builds/`:

| Folder | Contents |
| --- | --- |
| `builds/phase-1` | Main menu in 16:9 with the old art |
| `builds/phase-2` | New look: main menu and message windows |
| `builds/phase-3` | The above, plus Options, skirmish, network and score screens |
| `builds/phase-4` | Everything (this is the installed one) |
| `builds/screens/...` | One build after each screen |

Close the game, then copy `FreshMenus.big` from one of these folders over the one in `Mods\Fresh Menus`. To play without the mod, start the game normally. The game's own files were never changed.
