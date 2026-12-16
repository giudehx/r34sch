# R34Sch - CLI Rule 34 Scraper and downloader
# Copyright (C) 2026 GiudeHX <errno.giudetest@gmail.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

from r34sch import constants

# R34Sch UI
class Colors:
    _COLORS = {
        "RED":    "\033[0;31m",
        "GREEN":  "\033[0;32m",
        "BLUE":   "\033[0;34m",
        "YELLOW": "\033[1;33m",
        "END":    "\033[0m",
        "RED_BG": "\x1b[41m",
    }

    def __getattr__(self, name: str) -> str:
        if name in self._COLORS: return "" if constants.NO_COLOR else self._COLORS[name]
        raise AttributeError(f"nO color '{name}'")

c_ui = Colors()

RED    = c_ui.RED
YELLOW = c_ui.YELLOW
GREEN  = c_ui.GREEN
BLUE   = c_ui.BLUE
END    = c_ui.END
RED_BG = c_ui.RED_BG

import time, threading, sys
import os

sp_flag = threading.Event()

def Spinner(msg:str,stopflag):
    anim = "- \\ | /"
    while not stopflag.is_set():
        m_len = len(msg)+2
        for a in anim.split():
            print(f"\033[K{msg} {a}", end="\r")
            sp_flag.wait(0.125)
    print(" "*m_len,end="\r")
    print(msg+f" {c_ui.GREEN}[ok]{c_ui.END}")
def run_spinner(msg:str):
    if sp_flag.is_set(): sp_flag.clear()
    x=threading.Thread(target=Spinner,args=(msg,sp_flag,))
    x.start()
def stop_spinner():
    sp_flag.set()
    time.sleep(0.125)

_dw_mode = False # old

def progress(value, symbol=chr(9608)):
    cl   = os.get_terminal_size().columns
    clp  = cl - 12 # [ &&& ] [  1.00%], where & is pbar
    pbar = "["+(" "*(clp))+f"] [{value:6.2f}%]"
    sys.stdout.write(f"{pbar}\r")
    if not value >= 100:
        am   = int((value/100)*clp)
        pbar = "[ "+(symbol*am)
        sys.stdout.write(f"{pbar}\r")
        sys.stdout.flush()
    else:
        sys.stdout.write(f"{" "*cl}\r")
        sys.stdout.flush()

def progress_file_download(value, filename: str, symbol=chr(9608)):
    ts     = os.get_terminal_size()
    rw, cl = ts.lines, ts.columns
    clp    = cl - (13 + len(filename)) # [ &&& ] <file> [  1.00%], where & is pbar
    SMALL_TERMINAL = False
    if clp <= 0:
        SMALL_TERMINAL = True
        clp = cl - 15
    # sys.stdout.write("\033[s")
    # sys.stdout.write(f"\033[{rw-1};1H")
    sys.stdout.write("\033[?25l")
    sys.stdout.write(f"\033[{rw-1};1H\033[K")
    if value < 100:
        am   = int((value / 100)*clp)
        bar  = symbol * am
        if not SMALL_TERMINAL: pbar = f"[{bar:<{clp}}] {YELLOW}{filename}{END} [{value:6.2f}%]"
        else: pbar = f"[{bar:<{clp}}] [{value:6.2f}%]"
        sys.stdout.write(pbar)
    else:
        sys.stdout.write(" "*cl)
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()

def setup_terminal_scroll():
    global _dw_mode
    _dw_mode = True
    _, rows = os.get_terminal_size()
    if rows >= 8:
        sys.stdout.write(f"\033[1;{rows-4}r")
        sys.stdout.flush()

def reset_terminal_scroll():
    global _dw_mode
    _dw_mode = False
    sys.stdout.write("\033[r")
    _, rows = os.get_terminal_size()
    sys.stdout.write(f"\033[{rows};1H\n")
    sys.stdout.flush()

def download_progress(min_v, max_v, start: float, symbol = chr(9608)):
    ts     = os.get_terminal_size()
    rw, cl = ts.lines, ts.columns
    clp    = cl - 25 # [&&&] --1.00% | eta --:--:--, where & is pbar
    try: value = (min_v/max_v)*100
    except ZeroDivisionError: value = 0.0
    sys.stdout.write("\033[?25l")
    sys.stdout.write(f"\033[{rw};1H\033[K")
    if not value >= 100.00:
        am         = int((value/100)*clp)
        bar        = symbol*am
        eta        = (max_v - min_v) * ((time.time() - start) / min_v) if min_v != 0 else 0
        mins, secs = divmod(int(eta), 60)
        hrs, mins  = divmod(mins, 60)
        pbar       = f"[{bar:<{clp}}] {GREEN}{value:6.2f}%{END} | {BLUE}eta {hrs:02d}:{mins:02d}:{secs:02d}{END}"
        sys.stdout.write(pbar)
    else:
        sys.stdout.write(f"{" "*cl}")
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()

def printBottom(msg:str):
    sys.stdout.write(f"\033[s\033[999H\033[J{msg}\033[u")
    sys.stdout.flush()

def fill_print(msg:str="",symbol=' ')->str:
    cl = os.get_terminal_size().columns
    ch = int(cl-(len(msg)+1))
    return f"{msg} {symbol*ch}"
