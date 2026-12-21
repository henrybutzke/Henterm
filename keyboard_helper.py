"""
WRITEN BY AI - GEMINI
"""


from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
import sys

__all__ = ["console_mode", "read_keys"]

if sys.platform == "win32":
    import msvcrt

    _WIN_SPECIAL_KEYS = {
        "H": "UP",
        "P": "DOWN",
        "K": "LEFT",
        "M": "RIGHT",
        "G": "HOME",
        "O": "END",
        "I": "PAGE_UP",
        "Q": "PAGE_DOWN",
        "R": "INSERT",
        "S": "DELETE",
        ";": "F1",
        "<": "F2",
        "=": "F3",
        ">": "F4",
    }

    @contextmanager
    def console_mode() -> Iterator[None]:
        """No-op context manager on Windows so callers stay cross-platform."""
        yield

    def read_keys() -> list[str]:
        """Return all keys currently waiting in the Windows console."""
        keys: list[str] = []
        while msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):
                code = msvcrt.getwch() if msvcrt.kbhit() else ""
                keys.append(_WIN_SPECIAL_KEYS.get(code, f"SPECIAL({code!r})"))
            elif ch == "\r":
                keys.append("ENTER")
            elif ch == "\x1b":
                keys.append("ESC")
            elif ch == "\x08":
                keys.append("BACKSPACE")
            elif ch == "\t":
                keys.append("TAB")
            elif ch == "\x03":
                raise KeyboardInterrupt
            else:
                keys.append(ch)
        return keys

else:
    import os
    import select
    import termios
    import tty

    _MAC_ESCAPE_SEQUENCES = {
        "\x1b[A": "UP",
        "\x1b[B": "DOWN",
        "\x1b[D": "LEFT",
        "\x1b[C": "RIGHT",
        "\x1b[H": "HOME",
        "\x1b[F": "END",
        "\x1b[5~": "PAGE_UP",
        "\x1b[6~": "PAGE_DOWN",
        "\x1b[3~": "DELETE",
        "\x1bOP": "F1",
        "\x1bOQ": "F2",
        "\x1bOR": "F3",
        "\x1bOS": "F4",
    }

    _cbreak_depth = 0

    @contextmanager
    def console_mode() -> Iterator[None]:
        """Keep macOS/Unix stdin in cbreak mode across a loop, restoring on exit."""
        global _cbreak_depth
        if not sys.stdin.isatty():
            yield
            return

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd) if _cbreak_depth == 0 else None
        if _cbreak_depth == 0:
            tty.setcbreak(fd)
        _cbreak_depth += 1
        try:
            yield
        finally:
            _cbreak_depth -= 1
            if _cbreak_depth == 0 and old_settings is not None:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def read_keys() -> list[str]:
        """Return all keys currently waiting in the macOS/Unix terminal."""
        if not sys.stdin.isatty():
            return []

        fd = sys.stdin.fileno()
        raw_bytes = bytearray()

        with console_mode():
            while select.select([fd], [], [], 0)[0]:
                chunk = os.read(fd, 64)
                if not chunk:
                    break
                raw_bytes.extend(chunk)

        text = raw_bytes.decode("utf-8", errors="ignore")
        keys: list[str] = []
        i = 0

        while i < len(text):
            if text[i] == "\x1b":
                matched = False
                for seq, name in _MAC_ESCAPE_SEQUENCES.items():
                    if text.startswith(seq, i):
                        keys.append(name)
                        i += len(seq)
                        matched = True
                        break
                if not matched:
                    keys.append("ESC")
                    i += 1
            elif text[i] in ("\r", "\n"):
                keys.append("ENTER")
                i += 1
            elif text[i] in ("\x7f", "\x08"):
                keys.append("BACKSPACE")
                i += 1
            elif text[i] == "\t":
                keys.append("TAB")
                i += 1
            elif text[i] == "\x03":
                raise KeyboardInterrupt
            else:
                keys.append(text[i])
                i += 1

        return keys
