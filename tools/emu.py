#!/usr/bin/env python3
"""Run either executable of the kiosk disc (or a Nintendo 64 ROM) in an emulator without a screen.

    python3 tools/emu.py image orig/GSAJ01_E3/disc.iso debug.iso
    python3 tools/emu.py gc orig/GSAJ01_E3/disc.iso --out run1 --frames 1800 --every 300
    python3 tools/emu.py gc debug.iso --out run2 --input script.txt
    python3 tools/emu.py n64 rom.z64 --out run3 --frames 1800 --every 600

See docs/debugging.md. Only the standard library is used; Xvfb, Dolphin (dolphin-emu-nogui) and
mupen64plus must be installed. Nothing from the disc is written outside --out and the image you name.
"""

import argparse
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib

DOL_OFFSET_FIELD = 0x420  # disc header: offset of the main executable
SHIPPED_DOL_OFFSET = 0x111F80  # its value on the original disc, where sys/main.dol is
FST_FIELD = 0x424  # disc header: offset, then size, of the file table
WIDTH, HEIGHT = 640, 480

# The shipped executable's OSReport is an empty function, but it is still called with its arguments.
# Naming it in a symbol map makes Dolphin print them. The debug executable prints by itself.
OSREPORT_STUB = 0x8007CE08
OSREPORT_STUB_CODE = b"\x94\x21"  # stwu r1, ... : what a function with a stack frame starts with

GC_BUTTONS = {"A", "B", "X", "Y", "Z", "START", "L", "R", "D_UP", "D_DOWN", "D_LEFT", "D_RIGHT"}

GC_PAD = """[GCPad1]
Device = Pipe/0/pad
Buttons/A = `Button A`
Buttons/B = `Button B`
Buttons/X = `Button X`
Buttons/Y = `Button Y`
Buttons/Z = `Button Z`
Buttons/Start = `Button START`
Main Stick/Up = `Axis MAIN Y +`
Main Stick/Down = `Axis MAIN Y -`
Main Stick/Left = `Axis MAIN X -`
Main Stick/Right = `Axis MAIN X +`
C-Stick/Up = `Axis C Y +`
C-Stick/Down = `Axis C Y -`
C-Stick/Left = `Axis C X -`
C-Stick/Right = `Axis C X +`
Triggers/L = `Button L`
Triggers/R = `Button R`
Triggers/L-Analog = `Axis L +`
Triggers/R-Analog = `Axis R +`
D-Pad/Up = `Button D_UP`
D-Pad/Down = `Button D_DOWN`
D-Pad/Left = `Button D_LEFT`
D-Pad/Right = `Button D_RIGHT`
"""

# The keyboard layout mupen64plus sets up when it finds no gamepad.
N64_KEYS = {
    "A": "Shift_L", "B": "Control_L", "Z": "z", "START": "Return", "L": "x", "R": "c",
    "D_UP": "w", "D_DOWN": "s", "D_LEFT": "a", "D_RIGHT": "d",
    "C_UP": "i", "C_DOWN": "k", "C_LEFT": "j", "C_RIGHT": "l",
}


def die(message):
    sys.exit(f"emu.py: {message}")


def find_program(name, variable, extra=()):
    for candidate in (os.environ.get(variable), shutil.which(name), *extra):
        if candidate and os.path.exists(candidate):
            return candidate
    die(f"{name} not found: install it, put it in PATH or set {variable}")


# ---------------------------------------------------------------------------------- disc images


def disc_files(image):
    """Yield (path, offset, size) for every file of a GameCube disc image."""
    image.seek(FST_FIELD)
    offset, size = struct.unpack(">2I", image.read(8))
    image.seek(offset)
    table = image.read(size)
    count = struct.unpack_from(">I", table, 8)[0]
    names = count * 12
    folders = [("", count)]
    for index in range(1, count):
        while len(folders) > 1 and index >= folders[-1][1]:
            folders.pop()
        word, value, length = struct.unpack_from(">3I", table, index * 12)
        start = names + (word & 0xFFFFFF)
        name = table[start:table.index(b"\0", start)].decode("latin1")
        path = folders[-1][0] + name
        if word >> 24:
            folders.append((path + "/", length))
        else:
            yield path, value, length


def make_image(source, target, wanted):
    """Copy a plain disc image so that it boots `wanted`, one of the files on the disc."""
    with open(source, "rb") as image:
        image.seek(0x1C)
        if image.read(4) != b"\xC2\x33\x9F\x3D":
            die(f"{source} is not a plain GameCube image (.iso/.gcm)")
        match = [entry for entry in disc_files(image) if entry[0].lower() == wanted.lower()]
        if not match:
            die(f"{wanted} is not on the disc")
        image.seek(match[0][1])
        executable = image.read(match[0][2])
    if os.path.exists(target) and os.path.samefile(source, target):
        die("the new image must not overwrite the original")
    shutil.copyfile(source, target)
    with open(target, "r+b") as image:
        end = image.seek(0, os.SEEK_END)
        start = (end + 0x7FFF) & ~0x7FFF
        image.write(bytes(start - end) + executable + bytes(-len(executable) & 0x7FFF))
        image.seek(DOL_OFFSET_FIELD)
        image.write(struct.pack(">I", start))
    print(f"{target}: boots {match[0][0]} ({len(executable)} bytes, now at 0x{start:X})")


def boot_word(path, address, length):
    """Read bytes of the executable an image boots, by memory address."""
    with open(path, "rb") as image:
        image.seek(DOL_OFFSET_FIELD)
        base = struct.unpack(">I", image.read(4))[0]
        image.seek(base)
        header = struct.unpack(">54I", image.read(216))
        for index in range(18):
            offset, start, size = header[index], header[18 + index], header[36 + index]
            if size and start <= address < start + size:
                image.seek(base + offset + address - start)
                return image.read(length)
    return b""


# --------------------------------------------------------------------------------- input scripts


def parse_script(path):
    """Read an input script into a sorted list of (frame, action, arguments)."""
    events = []
    with open(path) as lines:
        for number, line in enumerate(lines, 1):
            words = line.split("#")[0].split()
            if not words:
                continue
            try:
                frame, action, args = int(words[0]), words[1].lower(), words[2:]
                if action == "press":  # press BUTTON [frames]
                    length = int(args[1]) if len(args) > 1 else 6
                    events += [(frame, "hold", [args[0].upper()]),
                               (frame + length, "release", [args[0].upper()])]
                elif action in ("hold", "release"):
                    events.append((frame, action, [args[0].upper()]))
                elif action in ("stick", "cstick"):  # stick X Y [frames], -1..1, up and right positive
                    events.append((frame, action, [float(args[0]), float(args[1])]))
                    if len(args) > 2:
                        events.append((frame + int(args[2]), action, [0.0, 0.0]))
                elif action == "trigger":  # trigger L|R 0..1
                    events.append((frame, action, [args[0].upper(), float(args[1])]))
                elif action == "shot":  # shot [name]
                    events.append((frame, action, args[:1]))
                elif action == "quit":
                    events.append((frame, action, []))
                else:
                    raise ValueError(action)
            except (IndexError, ValueError):
                die(f"{path}:{number}: cannot read '{line.strip()}'")
    return sorted(events, key=lambda event: event[0])


# ---------------------------------------------------------------------------------- the display


class Display:
    """A virtual X screen whose picture can be saved as a PNG file."""

    def __init__(self, folder):
        program = find_program("Xvfb", "XVFB")
        self.folder = tempfile.mkdtemp(prefix="fb", dir=folder)
        reader, writer = os.pipe()
        self.process = subprocess.Popen(
            [program, "-displayfd", str(writer), "-screen", "0", f"{WIDTH}x{HEIGHT}x24",
             "-fbdir", self.folder, "-nolisten", "tcp"],
            pass_fds=[writer], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(writer)
        with os.fdopen(reader) as pipe:
            number = pipe.readline().strip()
        if not number:
            die("Xvfb did not start")
        self.name = ":" + number

    def save(self, path):
        with open(os.path.join(self.folder, "Xvfb_screen0"), "rb") as file:
            data = file.read()
        header = struct.unpack(">25I", data[:100])  # XWD version 7
        size, width, height, order, stride, colors = (header[i] for i in (0, 4, 5, 7, 12, 19))
        start = size + colors * 12
        rows = bytearray()
        for y in range(height):
            row = data[start + y * stride:start + y * stride + width * 4]
            red, green, blue = (row[1::4], row[2::4], row[3::4]) if order else (
                row[2::4], row[1::4], row[0::4])
            line = bytearray(width * 3)
            line[0::3], line[1::3], line[2::3] = red, green, blue
            rows += b"\0" + line

        def chunk(kind, body):
            return (struct.pack(">I", len(body)) + kind + body
                    + struct.pack(">I", zlib.crc32(kind + body)))

        with open(path, "wb") as file:
            file.write(b"\x89PNG\r\n\x1a\n"
                       + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0))
                       + chunk(b"IDAT", zlib.compress(bytes(rows), 6)) + chunk(b"IEND", b""))

    def close(self):
        stop(self.process)


def stop(process, wait=15):
    if process.poll() is None:
        process.send_signal(signal.SIGTERM)
        try:
            process.wait(wait)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


class Runner:
    """Plays a script against a frame counter. The subclasses know the emulator."""

    def __init__(self, options, program_name):
        self.options = options
        self.out = os.path.abspath(options.out)
        os.makedirs(self.out, exist_ok=True)
        self.events = parse_script(options.input) if options.input else []
        if options.every:
            self.events += [(frame, "shot", []) for frame in
                            range(options.every, options.frames + 1, options.every)]
            self.events.sort(key=lambda event: event[0])
        self.work = tempfile.mkdtemp(prefix="sfa")  # short path: a socket name has a 108 byte limit
        self.program_name = program_name
        self.process = None
        self.display = Display(self.work)

    def play(self, frame):
        """Carry out everything due at `frame`. False ends the run."""
        while self.events and self.events[0][0] <= frame:
            due, action, args = self.events.pop(0)
            if action == "quit":
                return False
            if action == "shot":
                name = args[0] if args else f"frame{due:06d}"
                self.display.save(os.path.join(self.out, name + ".png"))
            else:
                self.send(action, args)
        return frame < self.options.frames

    def close(self):
        if self.process:
            stop(self.process)
        self.display.close()
        shutil.rmtree(self.work, ignore_errors=True)

    def run(self):
        started = time.monotonic()
        try:
            frames = self.loop(started + self.options.timeout)
        finally:
            self.finish()
            self.close()
        seconds = time.monotonic() - started
        print(f"{self.program_name}: {frames} frames in {seconds:.0f} s; output in {self.out}")

    def finish(self):
        pass


# ---------------------------------------------------------------------------------- GameCube


class Dolphin(Runner):
    def __init__(self, options):
        super().__init__(options, "Dolphin")
        self.user = os.path.join(self.work, "u")
        for folder in ("Config", "Pipes", "MemoryWatcher", "Maps", "Logs"):
            os.makedirs(os.path.join(self.user, folder))
        self.write("Config/GCPadNew.ini", GC_PAD)
        logs = ["OSREPORT", "OSREPORT_HLE", "BOOT", "MASTER_LOG"]
        if options.files:
            logs.append("FileMon")
        self.write("Config/Logger.ini",
                   "[Options]\nVerbosity = 4\nWriteToFile = True\nWriteToConsole = False\n"
                   "WriteToWindow = False\n[Logs]\n" + "".join(f"{log} = True\n" for log in logs))
        self.watched = [f"{int(address, 16):08x}" for address in options.watch]
        self.write("MemoryWatcher/Locations.txt", "\n".join(["80000020"] + self.watched) + "\n")

        hooks = dict(hook.split("=", 1) for hook in options.hook)
        if not options.no_hook and boot_word(options.image, OSREPORT_STUB, 2) == OSREPORT_STUB_CODE \
                and self.is_shipped(options.image):
            hooks.setdefault("OSReport", f"{OSREPORT_STUB:08x}")
        if hooks:
            lines = [f"{int(a, 16):08x} 00000050 {int(a, 16):08x} 0 {n}" for n, a in hooks.items()]
            self.write(f"Maps/{self.game_id(options.image)}.map",
                       ".text section layout\n" + "\n".join(lines) + "\n")

        pipe = os.path.join(self.user, "Pipes", "pad")
        os.mkfifo(pipe)
        self.pipe = os.open(pipe, os.O_RDWR | os.O_NONBLOCK)
        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        self.socket.bind(os.path.join(self.user, "MemoryWatcher", "MemoryWatcher"))
        self.socket.settimeout(1)
        self.watch_log = open(os.path.join(self.out, "watch.txt"), "w") if self.watched else None

    @staticmethod
    def game_id(path):
        with open(path, "rb") as image:
            return image.read(6).decode("latin1")

    @staticmethod
    def is_shipped(path):
        with open(path, "rb") as image:
            image.seek(DOL_OFFSET_FIELD)
            return struct.unpack(">I", image.read(4))[0] == SHIPPED_DOL_OFFSET

    def write(self, name, text):
        with open(os.path.join(self.user, name), "w") as file:
            file.write(text)

    def send(self, action, args):
        if action in ("hold", "release"):
            if args[0] not in GC_BUTTONS:
                die(f"unknown GameCube button {args[0]}")
            line = f"{'PRESS' if action == 'hold' else 'RELEASE'} {args[0]}"
        elif action == "trigger":
            line = f"SET {args[0]} {args[1]}"
        else:
            axis = "MAIN" if action == "stick" else "C"
            line = f"SET {axis} {(args[0] + 1) / 2} {(args[1] + 1) / 2}"
        os.write(self.pipe, line.encode() + b"\n")

    def loop(self, deadline):
        program = find_program("dolphin-emu-nogui", "DOLPHIN")
        settings = {
            "Dolphin.Core.GFXBackend": "OGL", "Dolphin.Core.EmulationSpeed": self.options.speed,
            "Dolphin.Core.CPUThread": "False",  # one thread: repeatable, and no stuck sequences
            "Dolphin.Core.FastDiscSpeed": "False", "Dolphin.Core.SIDevice0": 6,
            "Dolphin.DSP.Backend": "No Audio Output", "Dolphin.Input.BackgroundInput": "True",
            "Dolphin.Interface.UsePanicHandlers": "False",
            "Dolphin.Interface.OnScreenDisplayMessages": "False",
            "Dolphin.Interface.DebugModeEnabled": "True",  # without it OSReport is not hooked
            "Dolphin.Display.RenderWindowXPos": 0, "Dolphin.Display.RenderWindowYPos": 0,
            "Dolphin.Display.RenderWindowWidth": WIDTH, "Dolphin.Display.RenderWindowHeight": HEIGHT,
            "Graphics.Settings.ShaderCache": "False",
        }
        command = [program, "-p", "x11", "-u", self.user]
        for key, value in settings.items():
            command += ["-C", f"{key}={value}"]
        for item in self.options.config:
            command += ["-C", item]
        command += ["-e", os.path.abspath(self.options.image)]
        with open(os.path.join(self.out, "dolphin.txt"), "w") as log:
            self.process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                            env={**os.environ, "DISPLAY": self.display.name})
        frame = 0
        while time.monotonic() < deadline:
            try:
                message = self.socket.recv(65536)  # one message for each video frame
            except socket.timeout:
                if self.process.poll() is not None:
                    print(f"Dolphin ended by itself, exit code {self.process.returncode}")
                    break
                continue
            frame += 1
            if self.watch_log:
                words = message.rstrip(b"\0").decode().split("\n")
                for address, value in zip(words[0::2], words[1::2]):
                    if address in self.watched:
                        self.watch_log.write(f"{frame} {address} {int(value, 16):08x}\n")
            if not self.play(frame):
                break
        else:
            print("time limit reached")
        return frame

    def finish(self):
        # Dolphin waits when nobody reads the frame messages, so read on until it has gone.
        done = threading.Event()

        def drain():
            self.socket.settimeout(0.2)
            while not done.is_set():
                try:
                    self.socket.recv(65536)
                except socket.timeout:
                    pass

        thread = threading.Thread(target=drain)
        thread.start()
        if self.process:
            stop(self.process)
        done.set()
        thread.join()
        source = os.path.join(self.user, "Logs", "dolphin.log")
        if os.path.exists(source):
            shutil.copyfile(source, os.path.join(self.out, "log.txt"))
            with open(source, errors="replace") as log, \
                    open(os.path.join(self.out, "osreport.txt"), "w") as report:
                keep = False
                for line in log:
                    match = re.match(r"(\S+) \S+ \w\[(\w+)\]: (.*)", line)
                    if not match:
                        if keep:
                            report.write(line)  # the rest of a message of several lines
                        continue
                    keep = match[2].startswith("OSREPORT")
                    if keep:
                        # Hooked messages carry return address -> address; the second is unreliable.
                        text = re.sub(r"^([0-9a-f]{8})->[0-9a-f]{8}\|", r"[\1]", match[3])
                        report.write(f"{match[1]} {text}\n")
        if self.watch_log:
            self.watch_log.close()
        os.close(self.pipe)
        self.socket.close()


# ---------------------------------------------------------------------------------- Nintendo 64


class Mupen(Runner):
    """mupen64plus has no frame messages: script times are 1/60 s of real time after the start."""

    def __init__(self, options):
        super().__init__(options, "mupen64plus")

    def send(self, action, args):
        xdotool = find_program("xdotool", "XDOTOOL")
        environment = {**os.environ, "DISPLAY": self.display.name}
        if action in ("hold", "release"):
            if args[0] not in N64_KEYS:
                die(f"unknown Nintendo 64 button {args[0]}")
            words = ["keydown" if action == "hold" else "keyup", N64_KEYS[args[0]]]
        elif action == "stick":
            x, y = args
            words = []
            for key, down in (("Left", x < -0.5), ("Right", x > 0.5), ("Down", y < -0.5), ("Up", y > 0.5)):
                words += ["keydown" if down else "keyup", key]
        else:
            die(f"'{action}' does not exist on the Nintendo 64")
        subprocess.run([xdotool, *words], env=environment, check=False)

    def loop(self, deadline):
        program = find_program("mupen64plus", "MUPEN64PLUS", ["/usr/games/mupen64plus"])
        command = [program, "--noosd", "--windowed", "--resolution", f"{WIDTH}x{HEIGHT}",
                   "--configdir", self.work, "--audio", "dummy", "--gfx", self.options.video,
                   os.path.abspath(self.options.image)]
        with open(os.path.join(self.out, "mupen64plus.txt"), "w") as log:
            self.process = subprocess.Popen(
                command, stdout=log, stderr=subprocess.STDOUT,
                env={**os.environ, "DISPLAY": self.display.name, "HOME": self.work,
                     "SDL_VIDEO_WINDOW_POS": "0,0"})
        start = time.monotonic()
        frame = 0
        while time.monotonic() < deadline and self.process.poll() is None:
            frame = int((time.monotonic() - start) * 60)
            if not self.play(frame):
                break
            time.sleep(1 / 120)
        return frame


# ------------------------------------------------------------------------------------- command line


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    image = commands.add_parser("image", help="make a disc image that boots another executable of the disc")
    image.add_argument("source")
    image.add_argument("target")
    image.add_argument("--boot", default="default.dol", help="path on the disc (default: %(default)s)")

    def common(name, text):
        command = commands.add_parser(name, help=text)
        command.add_argument("image")
        command.add_argument("--out", required=True, help="folder for screenshots and logs")
        command.add_argument("--frames", type=int, default=3600, help="stop after this many frames")
        command.add_argument("--every", type=int, default=0, help="take a screenshot every N frames")
        command.add_argument("--input", help="input script")
        command.add_argument("--timeout", type=float, default=600, help="stop after this many real seconds")
        return command

    gc = common("gc", "run a GameCube image in Dolphin")
    gc.add_argument("--speed", type=float, default=0, help="1 = real speed, 0 = as fast as possible")
    gc.add_argument("--watch", action="append", default=[], metavar="ADDRESS",
                    help="log changes of this 32-bit word")
    gc.add_argument("--hook", action="append", default=[], metavar="NAME=ADDRESS",
                    help="name a function for Dolphin, for example OSReport=8007CE08")
    gc.add_argument("--no-hook", action="store_true", help="do not log the shipped executable's OSReport stub")
    gc.add_argument("--files", action="store_true", help="also log which disc files are read")
    gc.add_argument("--config", action="append", default=[], metavar="FILE.SECTION.KEY=VALUE",
                    help="extra Dolphin setting")

    n64 = common("n64", "run a Nintendo 64 ROM in mupen64plus")
    n64.add_argument("--video", default="mupen64plus-video-rice.so", help="video plugin (default: %(default)s)")

    options = parser.parse_args()
    if options.command == "image":
        make_image(options.source, options.target, options.boot)
    else:
        (Dolphin if options.command == "gc" else Mupen)(options).run()


if __name__ == "__main__":
    main()
