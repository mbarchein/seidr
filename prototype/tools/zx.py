"""Test harness: drives ZEsarUX (Spectrum 128K) through ZRCP.

Addresses are always sent in hex with an H suffix, because ZRCP reads numbers
without a suffix as decimal.
"""
import os
import re
import socket
import struct
import subprocess
import sys
import time
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
ZRCP_PORT = 10000
PROMPT_RE = re.compile(rb"command(@cpu-step)?> $")


class Spectrum:
    timeout = float(os.environ.get("ZRCP_TIMEOUT", "10"))   # seconds a command may take

    def __init__(self, snapshot, port=ZRCP_PORT):
        self.port = port
        self.proc = subprocess.Popen(
            ["zesarux", "--noconfigfile", "--machine", "128k",
             "--vo", "null", "--ao", "null", "--nowelcomemessage",
             "--enable-remoteprotocol", "--remoteprotocol-port", str(port)]
            + ([snapshot] if snapshot else []),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.sock = self._connect()
        self._read()

    def _connect(self):
        deadline = time.time() + 15
        while True:
            try:
                return socket.create_connection(("127.0.0.1", self.port))
            except OSError:
                if time.time() > deadline:
                    raise
                time.sleep(0.2)

    def _read(self):
        buf = b""
        self.sock.settimeout(self.timeout)
        while True:
            m = PROMPT_RE.search(buf)
            if m:
                return buf[:m.start()].decode(errors="replace").strip()
            chunk = self.sock.recv(65536)
            if not chunk:
                return buf.decode(errors="replace").strip()
            buf += chunk

    def cmd(self, line):
        self.sock.sendall(line.encode() + b"\n")
        return self._read()

    def close(self):
        try:
            self.sock.sendall(b"quit\n")
            self.sock.close()
        finally:
            self.proc.terminate()
            self.proc.wait(timeout=5)

    # --- helpers ---------------------------------------------------------
    def peek(self, addr, length=1):
        out = self.cmd(f"read-memory {addr:X}H {length}")
        return bytes.fromhex(out.strip())

    def poke(self, addr, data):
        """Writes bytes at addr (CPU address space)."""
        self.cmd(f"write-memory {addr:X}H " + " ".join(str(b) for b in data))

    def peek_word(self, addr):
        return struct.unpack("<H", self.peek(addr, 2))[0]

    def registers(self):
        out = self.cmd("get-registers")
        return {k: v for k, v in re.findall(r"(\w+'?)=([0-9a-f]+)", out)}

    def wait_frames(self, frames):
        """Let the emulation run for the real time of N frames."""
        time.sleep(frames / 50)

    def screen(self):
        return self.peek(0x4000, 6912)

    def pause(self):
        self.cmd("enter-cpu-step")

    def resume(self):
        self.cmd("exit-cpu-step")

    def peek_bank(self, bank, offset, length):
        """Read physical RAM bank memory regardless of the current paging."""
        self.cmd("set-memory-zone 0")
        try:
            out = self.cmd(f"read-memory {bank * 16384 + offset:X}H {length}")
        finally:
            self.cmd("set-memory-zone -1")
        return bytes.fromhex(out.strip())

    def poke_bank(self, bank, offset, data):
        """Write physical RAM bank memory regardless of the current paging."""
        self.cmd("set-memory-zone 0")
        try:
            self.cmd(f"write-memory {bank * 16384 + offset:X}H " + " ".join(str(b) for b in data))
        finally:
            self.cmd("set-memory-zone -1")

    def visible_screen(self, bank_shadow_addr):
        """Screen currently on display (bank 5 or the shadow screen in bank 7)."""
        shown7 = self.peek(bank_shadow_addr)[0] & 0x08
        return self.peek_bank(7 if shown7 else 5, 0, 6912)

    def keys(self, rows=None, joystick=0):
        """Set the keyboard state. rows: dict port_high_byte -> pressed bit mask."""
        values = []
        for port in (0xFE, 0xFD, 0xFB, 0xF7, 0xEF, 0xDF, 0xBF, 0x7F):
            pressed = (rows or {}).get(port, 0)
            values.append(0x1F & ~pressed)
        values.append(joystick)
        self.cmd("set-ui-io-ports " + "".join(f"{v:02X}" for v in values))


class Recorder:
    """Captures the visible screen at a fixed rate into an animated PNG."""

    def __init__(self, zx, bank_shadow_addr):
        self.zx = zx
        self.addr = bank_shadow_addr
        self.frames = []

    def capture(self):
        self.zx.pause()
        try:
            self.frames.append(self.zx.visible_screen(self.addr))
        finally:
            self.zx.resume()

    def record(self, seconds, fps=10, between=None):
        for i in range(int(seconds * fps)):
            t0 = time.time()
            if between:
                between(i)
            self.capture()
            time.sleep(max(0, 1 / fps - (time.time() - t0)))

    def save(self, path, fps=10):
        save_apng(self.frames, path, delay_ms=int(1000 / fps))


# --- screen dump to PNG (no external dependencies) ------------------
PALETTE = [(0, 0, 0), (0, 0, 205), (205, 0, 0), (205, 0, 205),
           (0, 205, 0), (0, 205, 205), (205, 205, 0), (205, 205, 205),
           (0, 0, 0), (0, 0, 255), (255, 0, 0), (255, 0, 255),
           (0, 255, 0), (0, 255, 255), (255, 255, 0), (255, 255, 255)]


def pixel_offset(x, y):
    return ((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2) | (x >> 3)


def screen_indices(scr):
    """Palette index (0-15) of every pixel of a Spectrum screen, row-major."""
    out = bytearray(256 * 192)
    for y in range(192):
        base = y * 256
        arow = 6144 + (y >> 3) * 32
        for xb in range(32):
            byte = scr[pixel_offset(xb * 8, y)]
            attr = scr[arow + xb]
            bright = 8 if attr & 0x40 else 0
            ink, paper = (attr & 7) + bright, ((attr >> 3) & 7) + bright
            for i in range(8):
                out[base + xb * 8 + i] = ink if byte & (0x80 >> i) else paper
    return out


def _chunk(tag, data):
    c = tag + data
    return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c))


def save_apng(screens, path, delay_ms=100):
    """Animated PNG (palette based) from a list of Spectrum screens."""
    w, h = 256, 192
    plte = b"".join(bytes(c) for c in PALETTE)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0))
    png += _chunk(b"acTL", struct.pack(">II", len(screens), 0))
    png += _chunk(b"PLTE", plte)
    seq = 0
    for n, scr in enumerate(screens):
        idx = screen_indices(scr)
        raw = b"".join(b"\x00" + bytes(idx[y * w:(y + 1) * w]) for y in range(h))
        data = zlib.compress(raw, 9)
        png += _chunk(b"fcTL", struct.pack(">IIIIIHHBB", seq, w, h, 0, 0,
                                            delay_ms, 1000, 0, 0))
        seq += 1
        if n == 0:
            png += _chunk(b"IDAT", data)
        else:
            png += _chunk(b"fdAT", struct.pack(">I", seq) + data)
            seq += 1
    png += _chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def publish(kind, path, title, desc=""):
    """Add a file to the gallery unless it is identical to the last item with
    the same title. Returns the reference (or None when skipped). Nothing is
    published without a note of what changed (environment variable CHANGES).
    """
    import hashlib
    if not os.environ.get("CHANGES", "").strip():
        return None
    import json
    manifest = os.path.join(ROOT, "gallery", "manifest.json")
    digest = hashlib.sha1(open(path, "rb").read()).hexdigest()
    if os.path.exists(manifest):
        with open(manifest) as f:
            items = [it for it in json.load(f)["items"] if it["title"] == title]
        if items:
            last = os.path.join(ROOT, "gallery", items[-1]["file"])
            if os.path.exists(last) and \
                    hashlib.sha1(open(last, "rb").read()).hexdigest() == digest:
                return None
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gallery.py"),
                          "add", kind, path, title, desc],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()


def screen_to_png(scr, path, scale=2):
    rows = []
    for y in range(192):
        row = bytearray([0])
        for x in range(256):
            byte = scr[pixel_offset(x, y)]
            attr = scr[6144 + (y >> 3) * 32 + (x >> 3)]
            bright = 8 if attr & 0x40 else 0
            on = byte & (0x80 >> (x & 7))
            colour = PALETTE[((attr & 7) if on else (attr >> 3) & 7) + bright]
            row += bytes(colour) * scale
        rows += [bytes(row)] * scale
    w, h = 256 * scale, 192 * scale

    def chunk(tag, data):
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c))

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def symbols(path=os.path.join(BUILD, "jadeidol.sym")):
    """Read the sjasmplus symbol table (format NAME: EQU 0xNNNN)."""
    table = {}
    with open(path) as f:
        for line in f:
            m = re.match(r"(\S+):\s+EQU\s+0x([0-9A-Fa-f]+)", line)
            if m:
                table[m.group(1)] = int(m.group(2), 16)
    return table
