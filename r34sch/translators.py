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

from datetime import datetime, timezone
from r34sch import constants

JSON_KEYS = [
    'software', 
    'json_version', 
    'site', 
    'file_url', 
    'width', 
    'height', 
    'image', 
    'ext', 
    'size', 
    'hash', 
    'preview_url',
    'preview_ext',
    'preview_width', 
    'preview_height', 
    'tags', 
    'rating', 
    'score', 
    'change', 
    'created_at', 
    'owner', 
    'id', 
    'parent_id', 
    'artist', 
    'source', 
    'comment_count'
]

def parse_rule34(raw: dict) -> dict:
    return {
        "software": f"r34sch-{constants.VERSION}",
        "json_version": constants.JSON_VERSION,
        "site": "rule34",

        "file_url": raw["file_url"],
        "width": raw["width"],
        "height": raw["height"],
        "image": raw["image"],
        "ext": raw["image"].split('.')[1],
        "size": "",
        "hash": raw["hash"],

        "preview_url": raw["preview_url"],
        "preview_ext": raw["preview_url"].split('.')[-1],
        "preview_width": "",
        "preview_height": "",

        "tags": raw["tags"],
        "rating": raw["rating"],
        "score": raw["score"],
        "change": raw["change"],
        "created_at": datetime.fromtimestamp(raw["change"], tz=timezone.utc).isoformat(),
        "owner": raw["owner"],
        "id": raw["id"],
        "parent_id": raw["parent_id"],
        "artist": raw["owner"],
        "source": raw["source"],
        "comment_count": raw["comment_count"]
    }

def parse_e621(raw: dict) -> dict: ...
def parse_danbooru(raw: dict) -> dict: ...
def parse_gelbooru(raw: dict) -> dict: ...
def parse_safebooru(raw: dict) -> dict: ...
def parse_e926(raw: dict) -> dict: ...