"""Start the game, take pictures of its window, press its buttons, and close it.

Only ever touches the copy of the game that this script started. Mouse presses
are sent straight to that window, so they can never land in another program.
"""
import ctypes
import glob
import os
import shutil
import subprocess
import time
from ctypes import wintypes as w

from PIL import ImageGrab

from paths import GAME, TEST, USER_DATA, WORK

u = ctypes.windll.user32
u.SetProcessDPIAware()
EXE = "generalszh.exe"
KEEP = ["*.ini", "Replays/*", "Save/*"]     # put back exactly as they were after every run


class Busy(Exception):
    """The game stayed open for half an hour, so it was left alone."""


def running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq " + EXE, "/FO", "CSV", "/NH"],
                         capture_output=True, text=True).stdout
    return [int(line.split('","')[1]) for line in out.splitlines() if EXE in line.lower()]


def wait_until_free(minutes=30):
    end = time.time() + minutes * 60
    if running():
        print("The game is already open. Waiting for it to be closed.", flush=True)
    while running():
        if time.time() > end:
            raise Busy("The game was already open for %d minutes." % minutes)
        time.sleep(2)


def windows_of(pid):
    """[(handle, class name, title)] of this program's visible windows."""
    out = []

    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def each(h, _):
        owner = w.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(owner))
        if owner.value == pid and u.IsWindowVisible(h):
            cls, title = ctypes.create_unicode_buffer(200), ctypes.create_unicode_buffer(300)
            u.GetClassNameW(h, cls, 200)
            u.GetWindowTextW(h, title, 300)
            out.append((h, cls.value, title.value))
        return True

    u.EnumWindows(each, 0)
    return out


def crash_files():
    """Modification times of everything the game leaves behind after a crash."""
    files = glob.glob(os.path.join(USER_DATA, "ReleaseCrashInfo*.txt"))
    files += glob.glob(os.path.join(USER_DATA, "CrashDumps", "**", "*"), recursive=True)
    return {f: os.path.getmtime(f) for f in files}


def settings():
    return [os.path.relpath(p, USER_DATA) for k in KEEP for p in glob.glob(os.path.join(USER_DATA, k))
            if os.path.isfile(p)]


class Game:
    def __init__(self, mod=None, size=None, extra=()):
        if mod:         # a copy, so that a new build can be made during the test
            copy = os.path.join(TEST, "run-%d" % os.getpid())
            shutil.rmtree(copy, ignore_errors=True)
            mod = shutil.copytree(mod, copy)
        self.mod = mod
        wait_until_free()
        self.keep = os.path.join(WORK, "settings")
        os.makedirs(self.keep, exist_ok=True)
        self.had = []
        for n in settings():
            p = os.path.join(self.keep, n)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            shutil.copy2(os.path.join(USER_DATA, n), p)
            self.had.append(n)
        self.crashes = crash_files()
        cmd = [os.path.join(GAME, EXE), "-win", "-nologo", *extra]
        if mod:
            cmd += ["-mod", mod]
        if size:
            cmd += ["-xres", str(size[0]), "-yres", str(size[1])]
        if running():
            raise Busy("The game was opened by someone else.")
        self.proc = subprocess.Popen(cmd, cwd=GAME)
        self.started = time.time()

    def alive(self):
        return self.proc.poll() is None

    def main_window(self):
        best, area = None, 0
        for h, cls, _ in windows_of(self.proc.pid):
            r = w.RECT()
            u.GetClientRect(h, ctypes.byref(r))
            if cls != "#32770" and r.right * r.bottom > area:
                best, area = h, r.right * r.bottom
        return best

    def problems(self):
        out = []
        if not self.alive():
            out.append("the game closed by itself (code %s)" % self.proc.returncode)
        for h, cls, title in windows_of(self.proc.pid):
            if cls == "#32770":
                out.append("an error window is open: %r" % title)
        for f, t in crash_files().items():
            if self.crashes.get(f) != t:
                out.append("new crash file: " + os.path.basename(f))
        return out

    def wait(self, seconds):
        """Wait until this many seconds after the start, or until it closes."""
        while time.time() < self.started + seconds and self.alive():
            time.sleep(1)

    def picture(self, path):
        h = self.main_window()
        if not h:
            return None
        u.SetWindowPos(h, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010 | 0x0040)
        time.sleep(0.4)
        r, p = w.RECT(), w.POINT(0, 0)
        u.GetClientRect(h, ctypes.byref(r))
        u.ClientToScreen(h, ctypes.byref(p))
        img = ImageGrab.grab((p.x, p.y, p.x + r.right, p.y + r.bottom), all_screens=True)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.save(path)
        return img

    def _mouse(self, msg, x, y, keys=0):
        u.PostMessageW(self.main_window(), msg, keys, (int(y) << 16) | (int(x) & 0xFFFF))

    def move(self, x, y):
        self._mouse(0x0200, x, y)
        time.sleep(0.3)

    def click(self, x, y, pause=2.0):
        self.move(x, y)
        self._mouse(0x0201, x, y, 1)
        time.sleep(0.15)
        self._mouse(0x0202, x, y)
        time.sleep(pause)

    def key(self, vk, pause=1.0):
        h = self.main_window()
        u.PostMessageW(h, 0x0100, vk, 1)
        time.sleep(0.1)
        u.PostMessageW(h, 0x0101, vk, 0xC0000001)
        time.sleep(pause)

    def close(self):
        if self.alive():
            self.proc.terminate()
            self.proc.wait(30)
        time.sleep(1)
        for n in self.had:
            shutil.copy2(os.path.join(self.keep, n), os.path.join(USER_DATA, n))
        for n in settings():
            if n not in self.had:       # made by this run
                os.remove(os.path.join(USER_DATA, n))
        if self.mod:
            shutil.rmtree(self.mod, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
