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

import os, time, sys, json, platform
from r34sch import ui, config, constants, translators, rename
from r34sch.download import downloadApi
from r34sch.utils import vb_print

from r34sch.ui import c_ui
RED    = c_ui.RED
YELLOW = c_ui.YELLOW
GREEN  = c_ui.GREEN
BLUE   = c_ui.BLUE
END    = c_ui.END
RED_BG = c_ui.RED_BG

def quiet():
    devnull=open(os.devnull,'w')
    os.dup2(devnull.fileno(),sys.stdout.fileno())
    os.dup2(devnull.fileno(),sys.stderr.fileno())

import argparse
from r34sch.constants import CONFIG_PATH

def check_if_long_path_windows(output):
    if len(output) >= 260 and platform.system().lower() == "windows":
        if not rename.check_long_paths_windows():
            print(f"r34sch: {YELLOW}warn:{END} output is larger than 260 bytes (long paths not enabled). ")
            print(ui.fill_print("-", "-"))
            ch = input("Enable long paths now? (requires administrator privileges) (y/N): ")
            if ch.lower() == 'n' or ch == '':
                print(f"r34sch: {RED}error:{END} aborted.")
                exit(1)
            elif ch.lower() == 'y':
                rename.enable_long_paths_windows()
                print(f"{GREEN}Done.{END} Reboot your computer for changes to take effect.")
                exit(0)
            else:
                print(f"r34sch: {RED}error:{END} invalid option.")
                exit(1)

def main():
    try:

        parser = argparse.ArgumentParser(prog="r34sch")
        parser.add_argument("prompt", help="The prompt (or tag, or id if -I is passed) for searching content", type=str, nargs="?", default=None)
        parser.add_argument("-n", "--number", help="The number of images to download.", type=int, default=10)
        parser.add_argument("-i", "--info", help="Get the information of a post (if -I is passed) or posts instead of downloading", type=str, default=None)
        parser.add_argument("-v", "--verbose", help="Enable verbosity, basically more output when executing", action="store_true")
        parser.add_argument("-p", "--page", help="What page to search", type=int, default=0)
        parser.add_argument("-c", "--comments", help="View a post's comments from an ID", action="store_true")
        parser.add_argument("-t", "--thumbnail", help="Only download the thumbnail instead of the post image, helps speed the program", action="store_true")
        parser.add_argument("-o", "--output", help="Directory of where the images will be downloaded, supports file renaming syntax", type=str)
        parser.add_argument("-oJ", "--output-json", help="Downloads the metadata (in JSON format)", type=str)
        parser.add_argument("-m", "--metadata", help="Download content from a custom metadata (obtained using -oJ)", type=str)
        parser.add_argument("-T", "-ts", "--tag-search", help="Search the type, count (n. posts) and id of a tag", action="store_true")
        parser.add_argument("-q", "--quiet", help="Disables output when running R34Sch.", action="store_true")
        parser.add_argument("-I", "--id", help="Download from an ID/IDs.", type=str, default=None)
        parser.add_argument("-P", "--report-type", help="Change report file type, default is csv, options are: csv; txt; none.", type=str, default="csv")
        parser.add_argument("-r", "--rating", help="Filter posts by rating, options are: safe, questionable and explicit, can also be combined but have to be separated by commas. (safe,questionable; explicit,safe ...)", type=str, default="all")
        parser.add_argument("-e", "--extension", help="Filter posts by extension, options are: png, jpg, jpeg, gif & mp4, can also be combined but have to be separated by commas. (mp4,gif; png,jpeg,jpg; gif,png ...)", type=str, default="all")
        parser.add_argument("-a", "--autocomplete", help="Autocomplete tags instead of downloading.", action="store_true")
        parser.add_argument("--no-write", help="Disable writing an archive after downloading", action="store_true")
        parser.add_argument("--load-config", help="(<1.3) Load the configuration file: r34sch.cfg, basically required, for more information read the README.md file", action="store_true")
        parser.add_argument("--exclude-ai", help="Filter AI posts. Rejects a post from downloading if in one of its tags contains \'ai_\'.", action="store_true")
        parser.add_argument("-R", "--random", help="Randomize posts.", action="store_true")
        parser.add_argument("--only-image", help="Retrieve only images", action="store_true")
        parser.add_argument("--only-video", help="Retrieve only videos", action="store_true")
        parser.add_argument("-C","--clear-cache", help="Clear the cache folder.", action="store_true")
        parser.add_argument("-l","--list-cache", help="View the currently cached/archived downloads.", action="store_true")
        parser.add_argument("-d","--delete",help="Delete a specific cache/archive, please do -l or --list-cache first", type=str)
        parser.add_argument("--no-color", help="Disable colored output when execution.", action="store_true")
        parser.add_argument("--login", help="Login directly using the api_key string on boorus (& other sites by changing -s)", type=str, default=None)
        parser.add_argument("--empty-threshold", help="Advanced, modify threshold of empty lists while scraping pages", type=int, default=3)
        parser.add_argument("-b", "--blacklist", help="Blacklist tags, add stuff that you don't want to download (-b saves in ~/.r34sch/r34sch.cfg)", type=str, default=None)
        parser.add_argument("-f", "--filename", help="Filename renaming tool, see RENAME.md for more info.", type=str, default="{id}.{ext}")
        args=parser.parse_args()

        os.makedirs(constants.R34SCH_FOLDER, exist_ok=True)
        os.makedirs(constants.CACHE_FOLDER, exist_ok=True)
        os.makedirs(constants.TEMP_FOLDER, exist_ok=True)

        # do some cleaning
        import shutil
        from r34sch import api, utils

        constants.API_THUMB_DOWNLOAD = bool(args.thumbnail)
        constants.EXCLUDE_AI         = bool(args.exclude_ai)
        constants.RANDOM             = bool(args.random)
        constants.ONLY_IMAGE         = bool(args.only_image)
        constants.ONLY_VIDEO         = bool(args.only_video)
        constants.VERBOSE            = bool(args.verbose)
        constants.NO_COLOR           = bool(args.no_color)
        constants.RATING             = args.rating
        constants.EXTENSION          = args.extension
        constants.REPORT_TYPE        = args.report_type
        constants.RENAME_PROMPT      = args.filename

        shutil.rmtree(constants.TEMP_FOLDER, ignore_errors=True)
        os.makedirs(constants.TEMP_FOLDER)

        if args.load_config:
            config.loadcfg()
            exit(0)

        if args.login:
            utils.login_cli(args.login)
            exit(0)

        if not args.output: args.output = "r34sch_output"

        if args.no_color:
            import sys, re
            class ColorStripper:
                ANSI_REGEX = re.compile(r'\x1b\[[0-9;]*[mGKB]')
                def __init__(self, stream): self.stream = stream
                def write(self, text): self.stream.write(self.ANSI_REGEX.sub('', text))
                def flush(self): self.stream.flush()
            sys.stdout = ColorStripper(sys.stdout)

        if args.quiet:         quiet()
        if args.clear_cache:   utils.clear_cache()
        if args.list_cache:    utils.list_archives()

        if args.delete:
            utils.delete_archive(args.delete)
            exit(0)

        if args.blacklist:
            config.add_blacklist(args.blacklist)
            exit(0)

        if not os.path.exists(constants.CONFIG_PATH): parser.error(f"no config file found in {constants.CONFIG_PATH}; create one or login with --login <API_KEY>")
        try: cfg = config.extractcfg()
        except Exception as e: parser.error(f"could not read configuration from {constants.CONFIG_PATH}: {e}")

        rename.get_prompt_from_main(args.prompt, args.output)

        if args.number <= 0: parser.error("-n cannot be zero or a negative")
        
        if args.comments:
            alas = api.getComments(args.prompt)
            api.parseComments(alas)
            exit(0)

        if args.tag_search:
            lol1 = api.searchTag(args.prompt)
            print(f"--> {BLUE}search results for:{END} {YELLOW}{args.prompt}{END}:")
            type_name = ""
            if   int(lol1["type"]) == 0: type_name = "Generic"
            elif int(lol1["type"]) == 1: type_name = "Artist"
            elif int(lol1["type"]) == 2: type_name = "Character"
            elif int(lol1["type"]) == 3: type_name = "Copyright"
            elif int(lol1["type"]) == 4: type_name = "Generic"
            print(f"Type:\t{lol1["type"]} ({type_name}) (Ambiguous: {lol1["ambiguous"]})\nCount:\t{lol1["count"]}\nID:\t{lol1["id"]}")
            exit(0)

        if args.only_image and args.only_video:
            print(f"r34sch: {RED}error:{END} you cannot pass both --only-image and --only-video")
            exit(1)

        if args.autocomplete:
            api.searchapi(args.prompt)
            exit(0)

        if args.info:
            if args.id: posts = api.getFromId(args.id)
            else: posts = api.recursePosts(args.number, args.prompt, args.page, args.empty_threshold, no_progress=True)
            api.getInfo(posts, ext=args.info)
            exit(0)

        if args.output_json:
            if not args.id: posts = api.recursePosts(limit=args.number, tags=args.prompt, empty_threshold=args.empty_threshold) 
            else: api.getFromId(args.id)
            with open(args.output_json, 'w', encoding='utf-8') as f:
                json.dump(posts, f, ensure_ascii=False, indent=4)
            exit(0)

        if args.id:
            print(f"{BLUE}-->{END} Verifying hashes...")
            utils.verify_hashes(os.path.join(constants.CACHE_FOLDER, "hashes"), constants.CACHE_FOLDER)
            ui.run_spinner("--> obtaining post...")
            posts = api.getFromId(args.id)
            ui.stop_spinner()
            time.sleep(0.125)
            check_if_long_path_windows(os.path.abspath(args.output))
            downloadApi(posts, args.id, args.output if args.output else "r34sch_output", gen_archive=False)
            if constants.REPORT_TYPE != "none":
                ui.run_spinner("--> Generating report...")
                post_ids = utils.gen_post_ids(posts, args.output)
                vb_print(f"Post Ids: {post_ids}; rp Type: {constants.REPORT_TYPE}")
                rp_out = utils.write_report(utils.report_directory(post_ids, args.output), post_ids, rp_type=constants.REPORT_TYPE)
                ui.stop_spinner()
            print(f"{GREEN}Successfully downloaded {len(posts)} posts{END}")
            exit(0)

        if args.metadata:
            try:
                ui.run_spinner(f"{BLUE}-->{END} Checking '{args.metadata}'...")
                with open(args.metadata, 'r') as f: posts = json.load(f)
                for i in posts:
                    for j in translators.JSON_KEYS: vb_print(posts[posts.index(i)][j])
            except KeyError:
                print(f"r34sch: {RED}error:{END} invalid metadata, please redownload using -oJ")
                ui.stop_spinner()
                exit(1)
            except Exception as e:
                print(f"r34sch: {RED}error:{END} error when decoding json: {e}")
                ui.stop_spinner()
                exit(1)
            finally: ui.stop_spinner()
            if constants.EXCLUDE_AI: posts = utils.filter_ai(posts)
            if constants.ONLY_IMAGE: posts = utils.api_only_image(posts)
            if constants.ONLY_VIDEO: posts = utils.api_only_video(posts)
            posts = utils.filter_rating(posts, constants.RATING)
            posts = utils.filter_extension(posts, constants.EXTENSION)
            posts = rename.rename(constants.RENAME_PROMPT, posts)
            vb_print("Preparing to download ...")
            print(f"{BLUE}-->{END} Verifying hashes...")
            check_if_long_path_windows(os.path.abspath(args.output))
            utils.verify_hashes(os.path.join(constants.CACHE_FOLDER, "hashes"), constants.CACHE_FOLDER)
            downloadApi(posts, args.prompt, args.output if args.output else "r34sch_output", gen_archive=False)
            if constants.REPORT_TYPE != "none":
                ui.run_spinner("--> Generating report...")
                post_ids = utils.gen_post_ids(posts, args.output)
                vb_print(f"Post Ids: {post_ids}; rp Type: {constants.REPORT_TYPE}")
                rp_out = utils.write_report(utils.report_directory(post_ids, args.output), post_ids, rp_type=constants.REPORT_TYPE)
                ui.stop_spinner()
            print(f"{GREEN}Successfully downloaded {len(posts)} posts{END}")
            exit(0)

        if args.prompt is None or not args.prompt.strip(): parser.error("a prompt is required for this command")
        args.prompt = f"{args.prompt} {cfg['blacklist']}".strip()
        
        if os.path.exists(CONFIG_PATH):
            vb_print("Preparing to download ...")
            print(f"{BLUE}-->{END} Verifying hashes...")
            utils.verify_hashes(os.path.join(constants.CACHE_FOLDER, "hashes"), constants.CACHE_FOLDER)
            if args.page: posts = api.getPostsFromApi(args.number, args.prompt, args.rating, args.page)
            else:         posts = api.recursePosts(limit=args.number, tags=args.prompt, empty_threshold=args.empty_threshold)
            print(f"{BLUE}[i]{END} retrieved {YELLOW}{len(posts)}{END} posts")
            if not args.prompt == '': c_posts = utils.read_cached_archive(args.prompt, args.output if args.output else "r34sch_output", posts)
            else: c_posts = posts
            check_if_long_path_windows(os.path.abspath(args.output))
            downloadApi(c_posts, args.prompt, args.output if args.output else "r34sch_output", gen_archive=False if args.no_write else True)
            if constants.REPORT_TYPE != "none":
                ui.run_spinner("--> Generating report...")
                post_ids = utils.gen_post_ids(posts, args.output)
                vb_print(f"Post Ids: {post_ids}; rp Type: {constants.REPORT_TYPE}")
                rp_out = utils.write_report(utils.report_directory(post_ids, args.output), post_ids, rp_type=constants.REPORT_TYPE)
                ui.stop_spinner()
            print(f"{GREEN}Successfully downloaded {len(c_posts)} posts{END}")

            exit(0)
    except Exception as e:
        print(f"r34sch: {RED}error:{END} {e}")
        exit(1)
if __name__ == "__main__": main()
