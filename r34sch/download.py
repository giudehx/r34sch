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

import os,uuid,shutil
from curl_cffi import requests as c_requests
import random,time,threading
from r34sch import utils, rename
from r34sch import ui, config
from r34sch import constants

from r34sch.ui import c_ui
RED    = c_ui.RED
YELLOW = c_ui.YELLOW
GREEN  = c_ui.GREEN
BLUE   = c_ui.BLUE
END    = c_ui.END
RED_BG = c_ui.RED_BG

def getsafe(url, *args,**kwargs):
    IMPERSONATE_OPTIONS = ["chrome", "edge", "safari", "chrome110", "chrome120"]
    USER_AGENT = {"User-Agent": f"R34Sch/{constants.VERSION}"}
    retries, delay = 5, 2
    with c_requests.Session() as s:
        while retries > 1:
            c_imp = kwargs.get("impersonate", random.choice(IMPERSONATE_OPTIONS))
            kwargs["impersonate"] = c_imp
            current_headers = kwargs.get("headers", {})
            if isinstance(current_headers, dict): current_headers.update(USER_AGENT)
            else: current_headers = USER_AGENT
            kwargs["headers"] = current_headers
            try:
                resp = s.get(url, *args, **kwargs)
                if resp.status_code == 200: return resp
                elif resp.status_code == 429: raise c_requests.errors.RequestsError("429: too many requests")
                else: raise c_requests.err.RequestsError(f"Unexpected status {resp.status_code}")
            except (c_requests.errors.RequestsError, Exception) as e:
                retries-=1
                print(f"r34sch: {YELLOW}warn:{END} {e}, sleeping for {delay} seconds (retries: {retries})")
                time.sleep(delay)
                delay*=2
                kwargs["impersonate"]=random.choice([b for b in IMPERSONATE_OPTIONS if b != c_imp])

def download(urlf, out="r34out"):
    print(f"--> {BLUE}downloading:{END} {urlf}",end="",flush=True)
    headers = {
        'Referer': urlf,
        'Origin': urlf.split("/")[0]+"//"+urlf.split("/")[2]
    }
    unique=uuid.uuid4().hex[:8]
    fname=os.path.abspath(os.path.join(out,f"r34sch_{unique}_{urlf.split('/')[-1]}"))
    r = getsafe(urlf, stream=True, headers=headers, impersonate="chrome")
    print(f" [{r.status_code}]",end="")
    url_fs = int(r.headers.get("Content-Length"))
    with open(fname,'wb') as f:
        for c in r.iter_content(chunk_size=8192):
            f.write(c)
            print(".",end="")
    # checking if file exists
    if not os.path.exists(fname): raise Exception(f"( OnO )=p File {fname} does not exist!")
    print(f" {GREEN}[ok]{END} ({os.path.getsize(fname)} bytes @ {fname})",flush=True)
    time.sleep(0.25)

def downloadApi(
    ret_arr,
    tag,
    out="r34_out",
    gen_archive=True,
    check_failure=True,
    _report_type: str = None,
    _successful_posts: list = None,
    _downloaded_files: list = None,
):
    if _report_type is None: _report_type = constants.REPORT_TYPE
    from r34sch.utils import vb_print
    if _successful_posts is None: _successful_posts = []
    if _downloaded_files is None: _downloaded_files = []
    if not os.path.exists(constants.TEMP_FOLDER): os.makedirs(constants.TEMP_FOLDER)
    dw_before = os.path.join(constants.R34SCH_FOLDER, 'dw_before.tmp')
    if os.path.exists(dw_before) and tag != '':
        try:
            with open(dw_before, 'r') as f: lines = [l.strip() for l in f if l.strip()]
            vb_print(f"old lines > {lines}")
            if lines and lines[0] == tag:
                lines.pop(0) # remove tag
                vb_print(f"new lines > {lines}")
                ret_arr = [
                    i for i in ret_arr if i["image"] not in \
                    {os.path.basename(l) for l in lines if os.path.exists(l)}
                ] # filter arleady downloaded stuff
                os.remove(dw_before) # cleanup
                with open(dw_before, 'w') as f: f.write(f"{tag}\n")
            else:
                with open(dw_before, 'w') as f: f.write(f"{tag}\n")
        except Exception as e: print(f"r34sch: {RED}error:{END} failed to recover files: {e}")
    else:
        with open(dw_before, 'w') as f: f.write(f"{tag}\n")
    dw_files, og_hash = [], []
    post_ids  = {}
    failed    = []
    start     = time.time()
    current   = len(ret_arr)
    retries   = 5
    ui.setup_terminal_scroll()
    ui.download_progress(0, current, start)
    ui.progress(0)
    for link in ret_arr:
        try:
            post_out = os.path.abspath(rename.rename_str(out, link))
            if not os.path.exists(post_out): os.makedirs(post_out)
            if constants.API_THUMB_DOWNLOAD: urlf = link["preview_url"]
            else: urlf = link["file_url"]
            headers = {
                'Referer': urlf,
                'Origin': urlf.split("/")[0]+"//"+urlf.split("/")[2]
            }
            # print(f"[{ret_arr.index(link)+1}/{current}] {BLUE}downloading:{END} {YELLOW}{urlf}{END}",flush=True)
            # --
            vb_print(link["image"])
            if constants.API_THUMB_DOWNLOAD:
                ogname, _  = os.path.splitext(link["image"])
                ext       = link["preview_ext"]
                pre_fname = f"{ogname}.{ext}"
            else: pre_fname = link["image"]
            fname=os.path.abspath(os.path.join(constants.TEMP_FOLDER,pre_fname))
            r = getsafe(urlf, stream=True, headers=headers, impersonate="chrome")
            vb_print(f"[dw] Server returned {r.status_code}")
            url_fs = int(r.headers.get("Content-Length"))
            vb_print(f"[dw] Size of image is {url_fs} bytes")
            with open(fname,'wb') as f:
                c_wri =  0
                l_val = -1
                for c in r.iter_content(chunk_size=8192):
                    f.write(c)
                    c_wri += len(c)
                    c_val  = utils.percent(c_wri,url_fs)
                    if c_val != l_val:
                        ui.progress_file_download(c_val, pre_fname)
                        ui.download_progress(len(dw_files), current, start)
                        l_val = c_val
            if not os.path.exists(fname): raise Exception(f"( OnO )=p File {fname} does not exist!")
            # print(f"{GREEN}[ok]{END} ({os.path.getsize(fname)} bytes) ({utils.percent(os.path.getsize(fname), url_fs):6.2f}%)",flush=True)
            # start new thread here
            dest_p = os.path.abspath(os.path.join(post_out, pre_fname))
            shutil.copy2(fname, dest_p)
            dw_files.append(dest_p)
            ui.download_progress(len(dw_files), current, start) # called again so when finished it updates ...
            og_hash.append(link["hash"])
            post_ids[dest_p] = link["id"]
            vb_print(f"[dw] Downloaded {len(dw_files)} files.")
            os.remove(fname)
            with open(dw_before, 'a') as f: f.write(f'{dest_p}\n')
            _downloaded_files.append(dest_p)
            _successful_posts.append(link)
        except Exception as e:
            print(f"r34sch: {RED}error:{END} download failed: {e}") # call again in -- errors -----
            current -= 1
            failed.append(link)
        except KeyboardInterrupt:
            ui.reset_terminal_scroll()
            print("Aborted.")
            shutil.rmtree(constants.TEMP_FOLDER, ignore_errors=True)
            exit(1)
    ui.reset_terminal_scroll()
    if failed != []:
        print(f"{RED}errors occured while downloading:{END}")
        for f in failed: print(f)
        print()
    os.remove(dw_before)
    if check_failure:
        while len(failed) != 0:
            if retries > 0:
                print(f"{YELLOW}-->{END} redownloading {len(failed)} posts (retries: {retries})\n\n")
                failed = downloadApi(
                    failed,
                    tag,
                    out,
                    gen_archive=False,
                    check_failure=False,
                    _report_type="none",
                    _successful_posts=_successful_posts,
                    _downloaded_files=_downloaded_files,
                )
                retries -= 1
            else:
                c_fail = [fl['id'] for fl in failed]
                print(f"r34sch: {RED}error:{END} failed to download: ", end="")
                for c in c_fail:
                    if c == c_fail[-1]: print(f"{c}")
                    else: print(f"{c}, ", end="")
                print()
                break
    vb_print(f"Report type is {constants.REPORT_TYPE}")
    if _successful_posts and gen_archive and tag != '': utils.create_cached_archive(_downloaded_files, tag, meta=_successful_posts)
    # if constants.REPORT_TYPE != "none" and _report_type != "none":
    #     ui.run_spinner("-> generating report file ...")
    #     post_ids = utils.gen_post_ids(posts, args.output if args.output else "r34sch_output")
    #     vb_print(f"Post Ids: {post_ids}; rp Type: {constants.REPORT_TYPE}")
    #     rp_out = utils.write_report(args.output if args.output else "r34sch_output", post_ids, rp_type=constants.REPORT_TYPE)
    #     ui.stop_spinner()
    # print(f"{GREEN}Successfully downloaded {len(c_posts)} posts{END}")
    return failed
