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

import os, shutil, sys
from r34sch.constants import CONFIG_FILE, R34SCH_FOLDER, CONFIG_PATH, CACHE_FOLDER, TEMP_FOLDER
from r34sch import ui, utils
import configparser
from r34sch.ui import c_ui
RED = c_ui.RED
END = c_ui.END

def loadcfg():
    if CONFIG_FILE in os.listdir(os.getcwd()):
        shutil.copyfile(CONFIG_FILE, CONFIG_PATH)
        utils.secure(CONFIG_PATH)
    else:
        print(f"r34sch: {RED}error:{END} no config file found, is the config named {CONFIG_FILE}?")
        exit(1)

def add_blacklist(tag: str, config = CONFIG_PATH) -> None:
    if not os.path.exists(config):
        print(f"r34sch: {RED}error:{END} no config file found")
        exit(1)
    with open(config, 'r') as i: lines = i.readlines()
    BLACKLIST_EXISTS = False
    nlines = []
    for line in lines:
        if line.startswith("blacklist="):
            BLACKLIST_EXISTS = True
            newl =  line.strip()[:-1]
            newl += f" {tag}\"\n"
            nlines.append(newl)
        else: nlines.append(line)
    if not BLACKLIST_EXISTS: nlines.append(f"blacklist=\"{tag}\"\n")
    with open(config, 'w') as o: o.writelines(nlines)
    utils.secure(CONFIG_PATH)

def extractcfg():
    if not os.path.exists(CONFIG_PATH): return False
    creds  = {"blacklist": ""}
    config = configparser.ConfigParser()
    config.read(CONFIG_PATH)
    for c in config:
        if c == "rule34": # rule34 parser
            if all(k in config[c] for k in ['api_key', 'user_id']):
                creds["rule34"] = {
                    "api_key": config[c]["api_key"],
                    "user_id": config[c]["user_id"]
                }
                if 'blacklist' in list(config[c]):
                    ex_tags = [f"-{t}" for t in str(config[c]["blacklist"]).replace("\"", '').split()]
                    creds["blacklist"] = " ".join(ex_tags).strip()
            else:
                print(f"r34sch: {RED}error:{END} invalid {c} config syntax")
                exit(1)
    return creds
