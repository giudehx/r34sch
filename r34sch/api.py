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

from r34sch import ui, download
from r34sch import config
from r34sch.ui import fill_print
import requests, json, os, random
from r34sch import utils, constants
from datetime import datetime
import xml.etree.ElementTree as ET
import xmltodict, sys, time
from r34sch import translators, rename

def vb_print(msg, *args, **kwargs): utils.vb_print(msg=msg, *args, **kwargs)

from r34sch.ui import c_ui
RED    = c_ui.RED
YELLOW = c_ui.YELLOW
GREEN  = c_ui.GREEN
BLUE   = c_ui.BLUE
END    = c_ui.END
RED_BG = c_ui.RED_BG

def getApiUid():
    try:
        both = config.extractcfg()
        api  = both['rule34']['api_key']
        user = both['rule34']['user_id']
        return api, user
    except Exception as e:
        print(f"r34sch: {RED}error:{END} could not load api_key: {e}")
        exit(1)

def searchTag(tag):
    url = f"{constants.API_URL}/index.php?page=dapi&s=tag&q=index&name={tag}"
    api, user = getApiUid()
    resp = requests.get(url, params={"api_key": api, "user_id": user})
    resp.raise_for_status()
    root    = ET.fromstring(resp.text)
    tag     = root.find('tag')
    if tag is None: return {}
    t_type  = tag.get('type')
    t_count = tag.get('count')
    t_id    = tag.get('id')
    t_ambig = tag.get('ambiguous')
    return {"type": t_type, "count": t_count, "id": t_id, "ambiguous": t_ambig}

def searchapi(tag):
    url  = f"{constants.API_URL}/autocomplete.php?q={tag}"
    api,user=getApiUid()
    resp = requests.get(url, params={"api_key":api,"user_id":user})
    resp.raise_for_status()
    res = resp.json()
    if not res: print(F"r34sch: {RED}error:{END} nothing found for {tag}")
    for r in res: print(f"--> {GREEN}{r["label"]}{END}")

#       ^  :3
#  \____ \/W/\
#     /\\/./  \__
#   _/  \\/  |****|

def getFromId(ids: str):
    all_ids = []
    ids     = ids.replace(' ', '').split(',')
    for i in ids:
        url=f"{constants.API_URL}/index.php?page=dapi&s=post&q=index&id={i}&json=1"
        api,user=getApiUid()
        resp = requests.get(url, params={"api_key":api,"user_id":user})
        resp.raise_for_status()
        res = resp.json()
        if not res:
            print(f"r34sch: {RED}error:{END} nothing found for '{i}'")
            exit(1)
        res = [translators.parse_rule34(p) for p in res]
        res = rename.rename(constants.RENAME_PROMPT, res)
        all_ids.append(res[0])
    return all_ids

def getPostsFromApi(limit,tags,rating,pid=None):
    if limit > 1000:
        print(f"r34sch: {RED}error:{END} cannot get more than 1000 posts via api")
        exit(1)
    # separate tags with a space
    post_url = constants.API_URL+"/index.php?page=dapi&s=post&q=index"
    api,user_id = getApiUid()
    count = 1000
    try:
        params = {"limit":count,"pid":pid,"tags":tags,"json":1,"api_key":api,"user_id":user_id} \
                    if pid is not None else \
                    {"limit":count,"tags":tags,"json":1,"api_key": api,"user_id":user_id}
        resp = download.getsafe(post_url, params=params)
        vb_print(f"Sent {resp.url} with status code of {resp.status_code}")
        resp.raise_for_status()
        try: posts = resp.json()
        except:
            print(f"r34sch: {RED}error:{END} nothing found for '{tags}'.")
            exit(1)
        # -- filters --
        if constants.RANDOM:     random.shuffle(posts)
        if constants.ONLY_IMAGE: posts = utils.api_only_image(posts)
        if constants.ONLY_VIDEO: posts = utils.api_only_video(posts)
        if constants.EXCLUDE_AI: posts = utils.filter_ai(posts)
        posts = utils.filter_rating(posts, rating=rating) # uhhhhh
        posts = utils.filter_extension(posts, constants.EXTENSION)
        # if not constants.API_KEEP_IMAGE:
        #     for post in posts: post['image'] = f"{post['id']}.{str(post['image']).split('.')[1]}"
        # important
        posts = posts[:limit]
        vb_print("[ * done ]")
        posts = [translators.parse_rule34(p) for p in posts]
        posts = rename.rename(constants.RENAME_PROMPT, posts)
        return posts
    except Exception as e:
        print(f"r34sch: {RED}error:{END} {e}")
        exit(1)
        
def recursePosts(
        limit: int, 
        tags: str, 
        pid: int = 0, 
        empty_threshold: int = 3,
        no_progress: bool = False
    ) -> list[dict]:
    """Recursively obtain posts using Rule 34 API

    Args:
        limit (int): Number of posts to retrieve.
        tags (str): Search from tag/tags.
        pid (int, optional): Page id offset. Defaults to 0.
        empty_threshold (int, optional): Threshold of which the function doesn't retrieve anything on a page. Defaults to 3.

    Returns:
        list[dict]: Posts in JSON format.
    """
    url      = constants.API_URL+"/index.php?page=dapi&s=post&q=index"
    api, uid = getApiUid()
    count    = 1000
    empty_th = empty_threshold
    posts    = []
    start    = time.time()
    # sometimes when recursePosts' limit is small, it wont even get the full data...
    if limit <= 50: return getPostsFromApi(1000, tags, constants.RATING)[:limit]
    while len(posts) <= limit:
        try:
            if empty_th <= 0: break
            resp = download.getsafe(url, params={
                "limit": count,
                "pid": pid,
                "tags": tags,
                "json": 1,
                "api_key": api,
                "user_id": uid
            })
            resp.raise_for_status()
            vb_print(f"Sent {resp.url} with status code of {resp.status_code}")
            try: ack_posts = resp.json()
            except:
                print(f"r34sch: {RED}error:{END} nothing found for {tags}")
                exit(1)
            if ack_posts == []: empty_th -= 1
            else:  empty_th = empty_threshold
            # filters
            if constants.RANDOM:     random.shuffle(ack_posts)
            if constants.ONLY_IMAGE: ack_posts = utils.api_only_image(ack_posts)
            if constants.ONLY_VIDEO: ack_posts = utils.api_only_video(ack_posts)
            if constants.EXCLUDE_AI: ack_posts = utils.filter_ai(ack_posts)
            ack_posts = utils.filter_rating(ack_posts, rating=constants.RATING)
            ack_posts = utils.filter_extension(ack_posts, constants.EXTENSION)
            for a in ack_posts: posts.append(a)
            vb_print(f"posts: {posts}")
            # delete duplicates
            id_seen = set()
            clean   = []
            for post in posts:
                if post["id"] not in id_seen:
                    id_seen.add(post["id"])
                    clean.append(post)
            posts = clean
            del clean, id_seen
            # calculate eta & ui
            if not len(posts) < 1 and not no_progress:
                eta        = (limit - len(posts)) * ((time.time() - start) / len(posts))
                mins, secs = divmod(int(eta), 60)
                hrs, mins  = divmod(mins, 60)
                percentage = utils.percent(len(posts), limit)
                message = f"\r\033[K[{percentage:6.2f}%] {len(posts)}/{limit} posts | {pid+1} requests | eta {hrs:02d}:{mins:02d}:{secs:02d}"
                sys.stdout.write(message)
                sys.stdout.flush()
            pid += 1
        except Exception as e:
            print(f"r34sch: {RED}error:{END} error when obtaining posts: {e}")
            exit(1)
    if not no_progress:
        sys.stdout.write('\n')
        sys.stdout.flush()
    if posts == []:
        print(f"r34sch: {RED}error:{END} nothing found for '{tags}'.")
        exit(1)
    if empty_th <= 0 and len(posts) < limit:
        print(f"r34sch: {BLUE}info:{END} found only {len(posts)} posts instead of {limit}")
        print(f"{YELLOW}hint:{END} if this is wrong: delete some filters or change --empty-threshold to a higher value")
    posts = posts[:limit]
    posts = [translators.parse_rule34(p) for p in posts]
    posts = rename.rename(constants.RENAME_PROMPT, posts)
    return posts

def getInfo(posts: list[dict], ext: str = "all") -> None:
    ext = ext.replace(' ', '').split(',')
    for post in posts:
        post["change"] = f"{post["change"]} ({datetime.fromtimestamp(int(post["change"]))})"
        values = {} #p: post[p] for p in post if p in ext
        all_keys = [p for p in post]
        for e in ext:
            vb_print(f"checking: {e}")
            if e in all_keys:
                vb_print(f"appending {post[e]} to values[{e}]")
                values[e] = post[e]
            else: print(f"r34sch: {YELLOW}warn:{END} '{e}' is not a valid parameter")
        vl_form = ""
        for v in values:
            vb_print(f"appending {values[v]} to str")
            vl_form += f"{values[v]}, "
        if len(ext) == 1 and ext[0] == "all": 
            print("\n---\n")
            for p in post:
                pform = p.replace("_", " ")
                print(f"{pform.capitalize()}:\t{post[p]}")
        else:
            if len(ext) == 1:
                for p in post:
                    for e in ext:
                        if e == p: print(f"{post[p]}; ", end="")
            else: print(f"{vl_form[:-2]}; ", end="")

def getComments(post_id):
    url       = f"{constants.API_URL}/index.php?page=dapi&s=comment&q=index&post_id={post_id}"
    api, user = getApiUid()
    resp      = requests.get(url, params={"api_key":api,"user_id":user})
    resp.raise_for_status()
    vb_print(f"Sent {resp.url} with status of {resp.status_code}")
    res       = resp.text
    xml_data  = xmltodict.parse(res)
    try: comments = xml_data["comments"]["comment"]
    except KeyError:
        print(f"r34sch: {RED}error:{END} comments for {post_id} do not exist.")
        exit(1)
    return comments

def parseComments(comments):
    for comment in comments:
        print(f"{GREEN}{comment["@creator"]}{END}({comment["@creator_id"]}) {BLUE}{comment["@created_at"]}{END} (ID {comment["@id"]}):")
        print(f"> {comment["@body"]}")
        print(fill_print(symbol="-"))
