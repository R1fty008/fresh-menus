"""Options, with the advanced display window that opens from "Custom"."""
import style as s
from kit import Screen

X, Y, W, H = 200, 70, 880, 580
IN = X + s.PAD                      # left edge of the sections
HALF = (W - 3 * s.PAD) // 2
FULL = W - 2 * s.PAD


def options(layout):
    m = Screen(layout)
    m.panel(layout.windows[0], fill=s.SHADE, line=s.NONE)
    m.panel("OptionsMenuParent", (X, Y, W, H), s.NONE, s.NONE)
    m.window("OptionsMenuParentOld", (X, Y, W, H), m.words("GUI:Options"))
    m.drop("Line", "Line1", "Line2", "Line3", "Line4", "AdvanceOptionsLine", "ToggleOnOffLine",
           "LowResLine", "ParticleCapLine")

    def row(label, control, x, y, wide, split):
        m.text(label, (x, y, split, s.ROW), centre=0)
        c = m[control]
        if c.type == "HORZSLIDER":
            m.slider(c, (x + split, y + 5, wide - split, 13))
        elif c.type == "COMBOBOX":
            m.combo(c, (x + split, y, wide - split, s.ROW), 12)
        else:
            m.entry(c, (x + split, y, wide - split, s.ROW))

    top, inner, right = Y + 64, HALF - 2 * s.PAD, IN + HALF + s.PAD
    m.section("VideoParent", (IN, top, HALF, 148), m.words("GUI:DisplayOptions"))
    m.section("AudioParent", (right, top, HALF, 148), m.words("GUI:AudioOptions"))
    for n, (a, b, c, d) in enumerate([
            ("ResolutionLabel", "ComboBoxResolution", "MusicVolumeLabel", "SliderMusicVolume"),
            ("DetailLabel", "ComboBoxDetail", "SFXVolumeLabel", "SliderSFXVolume"),
            ("GammaLabel", "SliderGamma", "VoiceVolumeLabel", "SliderVoiceVolume")]):
        y = top + s.BAR + 12 + n * 34
        row(a, b, IN + s.PAD - 7, y, inner + 7, 150)
        row(c, d, right + s.PAD - 7, y, inner + 7, 150)
    # These two are switched off in the original and stay hidden here.
    m.combo("ComboBoxAntiAliasing", (IN + 160, top + 124, 200, s.ROW))
    m.text(m.words("GUI:AntiAliasing"), (IN + 10, top + 124, 150, s.ROW))

    y = top + 148 + s.PAD
    m.section("ScrollParent", (IN, y, FULL, 106), m.words("GUI:ControlOptions"))
    m.tick("CheckAlternateMouse", (IN + s.PAD, y + 38, HALF - 24, 24))
    m.tick("Retaliation", (IN + s.PAD, y + 70, HALF - 24, 24))
    m.tick("CheckDoubleClickAttackMove", (right + s.PAD, y + 38, HALF - 24, 24))
    row("ScrollSpeedLabel", "SliderScrollSpeed", right + s.PAD - 7, y + 71, inner + 7, 150)

    y += 106 + s.PAD
    m.section("NetworkParent", (IN, y, FULL, 106), m.words("GUI:NetworkOptions"))
    row("StaticTextOnlineIpAddresses", "ComboBoxOnlineIP", IN + s.PAD - 7, y + 38, inner + 7, 150)
    row("StaticTextFirewallPortOverride", "TextEntryFirewallPortOverride", IN + s.PAD - 7, y + 70, inner + 7, 150)
    row("StaticTextHTTPProxy", "TextEntryHTTPProxy", IN + s.PAD - 7, y + 70, inner + 7, 150)
    # This build of the game always hides these three (OptionsMenu.cpp, ENABLE_GUI_HACKS).
    m.hide("StaticTextHTTPProxy", "TextEntryHTTPProxy", "CheckSendDelay")
    row("StaticTextLANIpAddresses", "ComboBoxIP", right + s.PAD - 7, y + 38, inner + 7, 150)
    m.tick("CheckSendDelay", (right + s.PAD, y + 70, 200, 24))
    m.button("ButtonFirewallRefresh", (right + HALF - s.PAD - 176, y + 68, 176, s.SHORT))

    y = Y + H - s.PAD - s.TALL
    m.button("ButtonDefaults", (IN, y, 176, s.TALL))
    m.button("ButtonBack", (X + W - s.PAD - 2 * 176 - s.GAP, y, 176, s.TALL))
    m.button("ButtonAccept", (X + W - s.PAD - 176, y, 176, s.TALL), "Main")
    m.text("LabelVersion", (IN + 180, y + 7, 300, s.ROW), "FreshSmall", s.DIM, 1)

    for n in ("RadioMedium", "RadioHigh", "RadioLow"):
        m.hide(n)
    for n in ("CheckLanguageFilter", "CheckBoxSaveCamera", "CheckBoxUseCamera", "CheckBoxDrawAnchor",
              "CheckBoxMoveAnchor"):
        m.tick(n, (IN, Y + 70, 300, 24))
    for n in ("ButtonKeyboardOptions", "RadioMedium", "RadioHigh", "RadioLow"):
        m.place(n, IN, Y + 70, 140, 24)
    m.place(m.words("GUI:MouseType"), IN, Y + 70, 140, 24)
    advanced(m)


def advanced(m):
    """Covers the sections of the options window while it is open."""
    y0 = Y + 48
    win = m.panel("WinAdvancedDisplayOptions", (X + 1, y0, W - 2, H - 49), (17, 19, 13, 255), s.NONE)
    m.text(m.words("GUI:AdvanceDisplayOptions"), (IN, y0 + 8, 500, 30), "FreshHeading", s.AMBER, 0)
    boxes = [c for c in win.children if c.type == "USER" and not c.name and c.children][0]
    y = y0 + 44
    m.section(boxes, (IN, y, FULL, 206), m.words("GUI:AdvancedOptionsToggleOnOff"))
    left = ["Check3DShadows", "Check2DShadows", "CheckCloudShadows", "CheckGroundLighting", "CheckSmoothWater"]
    right = ["CheckBehindBuilding", "CheckShowProps", "CheckExtraAnimations", "CheckNoDynamicLOD",
             "CheckHeatEffects"]
    for names, x in ((left, IN + s.PAD), (right, IN + HALF + 2 * s.PAD)):
        for n, c in enumerate(names):
            m.tick(c, (x, y + 38 + n * 32, HALF - 24, 24))
    m.tick("CheckUnlockFPS", (IN + HALF + 2 * s.PAD, y + 8, 200, 18))
    y += 206 + s.PAD
    for win, title, low, high, slider in (
            ("LowResWin", "GUI:LowResSlider", "GUI:LowResFaster", "GUI:HighResSlower", "LowResSlider"),
            ("ParticleCapWin", "GUI:ParticleCap", "GUI:LessParticlesFaster", "GUI:MoreParticlesSlower",
             "ParticleCapSlider")):
        m.section(win, (IN, y, FULL, 88), m.words(title))
        m.slider(slider, (IN + s.PAD, y + 40, FULL - 2 * s.PAD, 13))
        m.text(m.words(low), (IN + s.PAD - 7, y + 58, 300, s.ROW), "FreshSmall", s.DIM)
        m.text(m.words(high), (IN + FULL - s.PAD - 200, y + 58, 200, s.ROW), "FreshSmall", s.DIM)
        y += 88 + s.PAD
    y = Y + H - s.PAD - s.TALL
    m.button("ButtonAdvanceBack", (X + W - s.PAD - 2 * 176 - s.GAP, y, 176, s.TALL))
    m.button("ButtonAdvanceAccept", (X + W - s.PAD - 176, y, 176, s.TALL), "Main")


SCREENS = {"menus/optionsmenu": options}
