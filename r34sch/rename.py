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

from r34sch import ui, translators, utils
from datetime import datetime
import random, platform
import subprocess, os
from slugify import slugify
from r34sch.ui import c_ui
RED    = c_ui.RED
YELLOW = c_ui.YELLOW
GREEN  = c_ui.GREEN
BLUE   = c_ui.BLUE
END    = c_ui.END
RED_BG = c_ui.RED_BG

FORMAT_DATETIME = {
    'yyyy':   '%Y',
    'yy':     '%y',
    'month':  '%m',
    'day':    '%d',
    'minute': '%M',
    'sec':    '%S',
    'meridiem':   '%p',
}
RENAME_VALUES = {}

def get_prompt_from_main(prompt: str, output: str):
    """Called inside __main__, gets the prompt & output 
    for automatic string truncation and more."""
    global RENAME_VALUES
    RENAME_VALUES = {"prompt": prompt, "output": output}

def check_long_paths_windows() -> bool:
    import winreg
    val = winreg.QueryValueEx(winreg.OpenKey(
        winreg.HKEY_LOCAL_MACHINE,
        r"SYSTEM\CurrentControlSet\Control\FileSystem"
    ), "LongPathsEnabled")[0]
    if val == 1: return True
    else: return False

def enable_long_paths_windows() -> None:
    import ctypes
    reg_en = r'reg add "HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem" /v LongPathsEnabled /t REG_DWORD /d 1 /f'
    if ctypes.windll.shell32.IsUserAnAdmin(): subprocess.run(reg_en, shell=True, check=True)
    else: ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f"/c {reg_en}", None, 1)

def truncate_tags(tags: str, prompt: str = None, m_len: int = 100) -> str:
    if prompt is None:
        try: prompt = RENAME_VALUES.get("prompt", "")
        except: prompt = ""
    p_list    = prompt.split()
    t_list    = tags.split()
    ADDS_SUBS = [[], []] # [0]: adds; [1]: subs
    for tag in t_list:
        for val in p_list:
            if tag != val: continue
            ADDS_SUBS[0].append(val)
            ADDS_SUBS[1].append(tag.lower())
    t_list     = [t for t in t_list if t not in ADDS_SUBS[1]]
    t_list[:0] = ADDS_SUBS[0]
    tags = " ".join(t_list).strip().replace(')', '').replace('_(', '-')
    tags = list(tags[:m_len][::-1])
    for char in tags:
        if char == ' ': break
        tags[tags.index(char)] = ' '
    tags = "".join(tags)[::-1].strip()
    return slugify(tags.replace(' ', '.'))

def _random_value(param: str) -> str:
    parts = param.split('@')
    width_text = '6' if len(parts) == 1 else parts[1] if len(parts) == 2 else ''
    if parts[0] != 'random' or not width_text.isascii() or not width_text.isdecimal():
        print(f"r34sch: {RED}error:{END} random width must be a positive integer")
        exit(1)
    try: width = int(width_text)
    except ValueError:
        print(f"r34sch: {RED}error:{END} random width is too large")
        exit(1)
    if width < 1 or width > 1000:
        print(f"r34sch: {RED}error:{END} random width must be between 1 and 1000")
        exit(1)
    try: return str(random.randint(10**(width - 1), (10**width) - 1))
    except (ValueError, OverflowError):
        print(f"r34sch: {RED}error:{END} random width is too large")
        exit(1)

def rename(prompt: str, metadata: list[dict], check_ext: bool = True) -> list[dict]:
    # check for .{ext} at end
    if check_ext:
        if not prompt.endswith(r".{ext}"): prompt += r".{ext}"
    indexes = [i for i, v in enumerate(list(prompt)) if v in ['{', '}']]
    if (len(indexes) % 2) != 0: # check 1: amount of brackets must be even
        print(f"r34sch: {RED}error:{END} invalid syntax: brackets are not even")
        exit(1)
    n_idxs = [(indexes[i], indexes[i+1]) for i in range(0, len(indexes), 2)]
    for n in n_idxs:
        if prompt[n[0]] != '{' or prompt[n[1]] != '}':
            print(f"r34sch: {RED}error:{END} invalid syntax: brackets not closed properly (chars {n[0]} & {n[1]}): '{prompt[n[0]]}{prompt[n[1]]}'")
            exit(1)
    # options
    now = datetime.now()
    INCREMENT  = 0 # inc
    DECREMENT  = len(metadata) # dec
    for meta in metadata:
        params  = {}
        utils.vb_print(f"rename_file({meta['id']}): mapping {n_idxs} ...")
        utils.vb_print(f"{meta}")
        for idx in n_idxs:
            param = prompt[idx[0]+1:idx[1]]
            if param in FORMAT_DATETIME:
                params[param] = now.strftime(FORMAT_DATETIME[param])
                continue
            elif param in translators.JSON_KEYS:
                if param == "tags": params[param] = truncate_tags(meta[param])
                else: params[param] = str(meta[param])
                continue
            elif param == 'total':
                params["total"] = len(metadata)
                continue
            elif param.startswith('inc') and len(param.split(':')[0]) == 3:
                INCREMENT += 1
                params['inc'] = INCREMENT
                continue
            elif param.startswith('dec') and len(param.split(':')[0]) == 3:
                params['dec'] = DECREMENT
                DECREMENT -= 1
                continue
            elif param.startswith('hour') and len(param.split('@')[0]) == 4:
                hour = param.split('@')
                if len(hour) == 1: hour.append('24')
                else:
                    if hour[1] == '':
                        print(f"r34sch: {RED}error:{END} '@' with no value is not allowed")
                        exit(1)
                if   hour[1] == '24': params[param] = now.strftime("%H")
                elif hour[1] == '12': params[param] = now.strftime("%I")
                else:
                    print(f"r34sch: {RED}error:{END} valid hour settings are @24 & @12")
                    exit(1)
                continue
            elif param.startswith('random') and len(param.split('@')[0]) == 6:
                params[param] = _random_value(param)
                continue
            else:
                print(f"r34sch: {RED}error:{END} {param} is not a valid parameter")
                exit(1)
        utils.vb_print(f"rename_file({meta['id']}): {params}")
        try: meta["image"] = prompt.format(**params)
        except Exception as e:
            print(f"r34sch: {RED}error:{END} {e}")
            exit(1)
    return metadata

def rename_str(prompt: str, metadata: dict) -> str:
    meta = metadata
    """
    Rename output, or a string. Based on the metadata...
    **lolz :3c**
    """
    output = ""
    indexes = [i for i, v in enumerate(list(prompt)) if v in ['{', '}']]
    if (len(indexes) % 2) != 0: # check 1: amount of brackets must be even
        print(f"r34sch: {RED}error:{END} invalid syntax: brackets are not even")
        exit(1)
    n_idxs = [(indexes[i], indexes[i+1]) for i in range(0, len(indexes), 2)]
    for n in n_idxs:
        if prompt[n[0]] != '{' or prompt[n[1]] != '}':
            print(f"r34sch: {RED}error:{END} invalid syntax: brackets not closed properly (chars {n[0]} & {n[1]}): '{prompt[n[0]]}{prompt[n[1]]}'")
            exit(1)
    # options
    now = datetime.now()
    params = {}
    for idx in n_idxs:
        param = prompt[idx[0]+1:idx[1]]
        if param in FORMAT_DATETIME:
            params[param] = now.strftime(FORMAT_DATETIME[param])
            continue
        elif param in translators.JSON_KEYS:
            if param == "tags": params[param] = truncate_tags(meta[param])
            else: params[param] = str(meta[param])
            continue
        elif param.startswith('hour') and len(param.split('@')[0]) == 4:
            hour = param.split('@')
            if len(hour) == 1: hour.append('24')
            else:
                if hour[1] == '':
                    print(f"r34sch: {RED}error:{END} '@' with no value is not allowed")
                    exit(1)
            if   hour[1] == '24': params[param] = now.strftime("%H")
            elif hour[1] == '12': params[param] = now.strftime("%I")
            else:
                print(f"r34sch: {RED}error:{END} valid hour settings are @24 & @12")
                exit(1)
            continue
        elif param.startswith('random') and len(param.split('@')[0]) == 6:
            params[param] = _random_value(param)
            continue
        else:
            print(f"r34sch: {RED}error:{END} {param} is not a valid parameter")
            exit(1)
    try: new = prompt.format(**params)
    except Exception as e:
        print(f"r34sch: {RED}error:{END} {e}")
        exit(1)
    utils.vb_print(f"rename_file({output}): {params}")
    return new
