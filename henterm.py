import time
import os
import shutil
import threading
import sys
from keyboard_helper import console_mode, read_keys
import signal
from datetime import datetime
import re

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
TOKEN_RE = re.compile(r"(\x1b\[[0-9;]*m|\n|.)")

RESET = "\033[0m"


TL_CORNER  = "┏"
L_CONNECT  = "┣" # |-
R_CONNECT  = "┫" # -|
TR_CORNER  = "┓"
BL_CORNER  = "┗"
BR_CORNER  = "┛"
HORIZONTAL = "━"
VERTICAL   = "┃"

ALT_SCREEN_ON  = "\033[?1049h"
ALT_SCREEN_OFF = "\033[?1049l"
HIDE_CURSOR    = "\033[?25l"
SHOW_CURSOR    = "\033[?25h"
CURSOR_HOME    = "\033[H"
CLEAR_LINE_END = "\033[K"
CLEAR_TO_END   = "\033[J"

# ANSI Styles
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"
UNDERLINE = "\033[4m"
REVERSE = "\033[7m"
STRIKETHROUGH = "\033[9m"
BLACK = "\033[30m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"
BRIGHT_BLACK = "\033[90m"
BRIGHT_RED = "\033[91m"
BRIGHT_GREEN = "\033[92m"
BRIGHT_YELLOW = "\033[93m"
BRIGHT_BLUE = "\033[94m"
BRIGHT_MAGENTA = "\033[95m"
BRIGHT_CYAN = "\033[96m"
BRIGHT_WHITE = "\033[97m"
BG_BLACK = "\033[40m"
BG_RED = "\033[41m"
BG_GREEN = "\033[42m"
BG_YELLOW = "\033[43m"
BG_BLUE = "\033[44m"
BG_MAGENTA = "\033[45m"
BG_CYAN = "\033[46m"
BG_WHITE = "\033[47m"
BG_BRIGHT_BLACK = "\033[100m"
BG_BRIGHT_RED = "\033[101m"
BG_BRIGHT_GREEN = "\033[102m"
BG_BRIGHT_YELLOW = "\033[103m"
BG_BRIGHT_BLUE = "\033[104m"
BG_BRIGHT_MAGENTA = "\033[105m"
BG_BRIGHT_CYAN = "\033[106m"
BG_BRIGHT_WHITE = "\033[107m"

def clear_console():
    command = "cls" if os.name == "nt" else "clear"
    os.system(command)

def visible_len(text: str):
    return len(ANSI_RE.sub("", text))



def centered(text: str = " ", fill=" ", pad=1, width=None):
    cols = width or shutil.get_terminal_size(fallback=(80, 24)).columns
    fill_char = fill[0] if fill else " "
    spacer = " " * pad

    for line in text.splitlines() or [""]:
        inner = f"{spacer}{line}{spacer}" if line and fill_char != " " else line
        return inner.center(cols, fill_char)

def indented(text: str = " ", width=None, indent: int = 1, char: str = VERTICAL, inner_pad: int = 1):
    cols = width or shutil.get_terminal_size(fallback=(80, 24)).columns
    inner_width = max(1, cols - 2 * indent - 2 * inner_pad)

    wrapped_lines = []
    current = []
    active_ansi = []
    visible_count = 0

    for token in TOKEN_RE.findall(text):
        if ANSI_RE.fullmatch(token):
            current.append(token)
            if token == RESET:
                active_ansi.clear()
            else:
                active_ansi.append(token)
        elif token == "\n":
            if active_ansi:
                current.append(RESET)
            wrapped_lines.append("".join(current))
            current = list(active_ansi)
            visible_count = 0
        else:
            if visible_count >= inner_width:
                if active_ansi:
                    current.append(RESET)
                wrapped_lines.append("".join(current))
                current = list(active_ansi)
                visible_count = 0
            current.append(token)
            visible_count += 1

    if active_ansi:
        current.append(RESET)
    wrapped_lines.append("".join(current))

    border = char * indent
    spacer = " " * inner_pad
    rows = []
    for line in wrapped_lines:
        pad = max(0, inner_width - visible_len(line))
        rows.append(f"{border}{spacer}{line}{' ' * pad}{spacer}{border}")

    return "\n".join(rows)


class progressBar:
    def __init__(self, name: str):
        self.name = name
        self.last_update_time = time.time()
        self.percentage = 0.00
        self.eta = 0
        self.finnished_time = 0

    def update(self, new_percentage: float):
        if new_percentage <= self.percentage:
            return
        elif new_percentage >= 100:
            self.percentage = 100
            self.eta = "00:00"
            if self.finnished_time == 0:
                self.finnished_time = time.time()
        else:
            current_time = time.time()
            since_last_update = current_time - self.last_update_time
            percentage_change = new_percentage - self.percentage
            if percentage_change > 0:
                remaining_seconds = (since_last_update / percentage_change) * (100 - new_percentage)
                mins, secs = divmod(max(0, round(remaining_seconds)), 60)
                self.eta = f"{mins:02d}:{secs:02d}"
            else:
                self.eta = "--:--"

            self.percentage = new_percentage
            self.last_update_time = current_time

    """
    --- name ~ ETA 23:01 ---
    ⤷ 100.00% [xxxx......] 
    """

    def get_percentage_bar_display(self, line_width: int = 80) -> list:
        percentage_write_space = line_width - (5 + len(f"{self.percentage:.2f}%"))
        amount_filled = round(self.percentage / (100 / percentage_write_space))
        bar_colour = GREEN if self.percentage >= 100 else YELLOW if self.percentage >= 50 else RED
        filled_part = f"{bar_colour}{'x' * amount_filled}{RESET}"
        empty_part = f"{DIM}{'.' * (percentage_write_space - amount_filled)}{RESET}"
        line1 = f"{self.name} {DIM}~ ETA {YELLOW}{self.eta}{RESET}{' ' * (line_width - len(f'{self.name} ~ ETA {self.eta}'))}"
        line2 = f"{DIM}⤷{RESET} {BOLD}{bar_colour}{self.percentage:.2f}%{RESET} [{filled_part}{empty_part}]"
        return [line1, line2]

class Terminal:
    def __init__(self, name: str = "Terminal", fps: int = 24):
        if os.name == "nt":
            os.system("")
        self.logs = []
        self.progress_bars = []
        self.name = name
        self._interval = 1.0 / fps
        self._stop_event = threading.Event()
        sys.stdout.write(ALT_SCREEN_ON + HIDE_CURSOR)
        sys.stdout.flush()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self.key_binds = [{"key": "q", "function": self.terminate}]

    def _run(self):
        next_tick = time.perf_counter()
        while not self._stop_event.is_set():
            self.update()
            self._check_keybinds()

            
            next_tick += self._interval
            sleep_time = next_tick - time.perf_counter()

            if sleep_time > 0:
                self._stop_event.wait(sleep_time)

    def _check_keybinds(self):
        with console_mode():
            pressed = read_keys()
            for key in self.key_binds:
                if key["key"] in pressed:
                    key["function"]()


    def update(self):
        size = shutil.get_terminal_size(fallback=(80, 24))
        cols = size.columns
        lines = size.lines

        frame = [
            f"{TL_CORNER}{HORIZONTAL * (cols - 2)}{TR_CORNER}",
            f"{VERTICAL}{centered(self.name, width=cols-2)}{VERTICAL}",
            f"{L_CONNECT}{HORIZONTAL * (cols - 2)}{R_CONNECT}"
        ]

        self.progress_bars.sort(key=lambda bar: bar.percentage, reverse=True)

        if self.progress_bars:
            frame.append(f"{VERTICAL}{TL_CORNER}{HORIZONTAL * (cols - 4)}{TR_CORNER}{VERTICAL}")
            for bar in self.progress_bars:
                if bar.finnished_time == 0 or (time.time() - bar.finnished_time) < 1:
                    bar_lines = bar.get_percentage_bar_display(line_width=cols-4)
                    # print(f"{VERTICAL*2}{bar_lines[0]}{VERTICAL*2}\n{VERTICAL*2}{bar_lines[1]}{VERTICAL*2}")
                    frame.append(indented(bar_lines[0], width=cols, indent=2, inner_pad=0))
                    frame.append(indented(bar_lines[1], width=cols, indent=2, inner_pad=0))
                else:
                    if bar.finnished_time != 0:
                        self.log(f"Progress {bar.name} Finnished")
                    self.progress_bars.remove(bar)
            frame.append(f"{VERTICAL}{BL_CORNER}{HORIZONTAL * (cols - 4)}{BR_CORNER}{VERTICAL}")

        
        frame.append(f"{VERTICAL}{TL_CORNER}{HORIZONTAL * (cols - 4)}{TR_CORNER}{VERTICAL}")
        for log in self.logs:
            if log["type"] == "error":
                frame.append(indented(f"{RED}[{log['type']}] {log['time']} : {log['message']}{RESET}", width=cols, indent=2))
            else:
                frame.append(indented(f"[{log['type']}] {log['time']} : {log['message']}", width=cols, indent=2))


        frame.append(f"{VERTICAL}{BL_CORNER}{HORIZONTAL * (cols - 4)}{BR_CORNER}{VERTICAL}")
    
        frame.append(f"{L_CONNECT}{HORIZONTAL * (cols - 2)}{R_CONNECT}")
        frame.append(indented("Q - quit"))
        frame.append(f"{BL_CORNER}{HORIZONTAL * (cols -2)}{BR_CORNER}")

        output = CURSOR_HOME + "\n".join(line + CLEAR_LINE_END for line in frame) + CLEAR_TO_END
        sys.stdout.write(output)
        sys.stdout.flush()
        
    def terminate(self):
        self._stop_event.set()
        if threading.current_thread() is not self._thread and self._thread.is_alive():
            self._thread.join()
        if not getattr(self, "_restored", False):
            self._restored = True
            sys.stdout.write(SHOW_CURSOR + ALT_SCREEN_OFF)
            sys.stdout.flush()
            
        if threading.current_thread() is self._thread:
            os.kill(os.getpid(), signal.SIGINT)


    def append_bar(self, progress_bar: progressBar):
        self.progress_bars.append(progress_bar)

    def log(self, text: str = ""):
        self.logs.append({"type":"log", "message":text, "time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')})

    def error(self, error: str = "", exception: Exception = RuntimeError):
        self.logs.append({"type":"error", "message":error, "exception": exception, "time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')})

