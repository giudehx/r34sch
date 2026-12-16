# R34Sch - Rule 34 Search

`r34sch` is a cli utility for downloading rule 34 content (rule34.xxx) to your device. (Windows, Linux and Android (Termux))

## Installation

### PIP

R34Sch is available through the `pip` package manager, simply type:

```
pip install r34sch==1.4.1
```

### Building from source

1. Clone the repository:
```
git clone https://github.com/giudehx/r34sch
```
2. Go to the r34sch directory:
```
cd r34sch
```
3. Install dependencies:
```
python -m pip install --upgrade build
```
4. Build:
```
python -m build
```
5. Install:
```
pip install -e .
```

## Getting the API Key

To use R34Sch, you need to have the Rule34.xxx API Key and User ID for your account. To get the API Key, follow these steps (skip 1 and 2 if you are already logged in):

1. Go to https://rule34.xxx and click on `My Account`
2. Click `Sign Up` and create an account, or click `Login` if you have an account
3. Once logged in, click `Options`, scroll down until you see `API Access Credentials`
4. Check the box that says `Generate New Key?`, then click `Save` at the bottom of the page.
5. Now scroll to `API Access Credentials` again, and you'll see the API Key in plain text. **Do not close the browser.**

It should look like this: *this is just an example*

```
&api_key=abc123...&user_id=xxxxxx
```

## Login

### Login using `--login`

To login using the program itself, type this:
```
r34sch --login "<API_KEY>"
```
Where <API_KEY> is your Rule34 API Key.
This will automatically create the `r34sch.cfg` file.

### Login using `r34sch.cfg` (`--load-config`)

The format of the config file is this:

```
[rule34]
api_key=<YOUR_API_KEY>
user_id=<YOUR_USER_ID>
```

Now how to configure R34Sch?
1. Create a new file, it has to be exactly named `r34sch.cfg`
2. At the settings page of rule 34 copy the value after `&api_key=`. **Do not copy `&user_id=` and the value that comes after it, stop at the ampersand (&)**
3. At the `r34sch.cfg` file, type: `api_key=` as the first thing, then after the equal sign paste the api key. Do not save the file yet.
4. Go to the settings page of rule 34 copy the value after `&user_id=`.
5. At the config file again type: `user_id=`, then after the equal sign paste the user id.
The .cfg file now should look like this:
```
api_key=<YOUR_API_KEY>
user_id=<YOUR_USER_ID>
```
6. Save the file.
7. Type:
```
r34sch --load-config
```

If it errors because it couldn't find `r34sch.cfg`, make sure that the file you just saved should be exactly named (both filename and extension): `r34sch.cfg`. Then try again, make sure to run it exactly the same directory as the config file.

## Using R34Sch

To run R34Sch, type: 

```
r34sch --help
```

Then you insert a prompt between quotes:

```r34sch "example"```

Or options:

```r34sch "example" <options>```

Here's the available options:
```
  -h, --help            show this help message and exit
  -n, --number NUMBER   The number of images to download.
  -i, --info INFO       Get the information of a post (if -I is passed) or posts instead of downloading
  -v, --verbose         Enable verbosity, basically more output when executing
  -p, --page PAGE       What page to search
  -c, --comments        View a post's comments from an ID
  -t, --thumbnail       Only download the thumbnail instead of the post image, helps speed the program
  -o, --output OUTPUT   Directory of where the images will be downloaded, supports file renaming syntax
  -oJ, --output-json OUTPUT_JSON
                        Downloads the metadata (in JSON format)
  -m, --metadata METADATA
                        Download content from a custom metadata (obtained using -oJ)
  -T, -ts, --tag-search
                        Search the type, count (n. posts) and id of a tag
  -q, --quiet           Disables output when running R34Sch.
  -I, --id ID           Download from an ID/IDs.
  -P, --report-type REPORT_TYPE
                        Change report file type, default is csv, options are: csv; txt; none.
  -r, --rating RATING   Filter posts by rating, options are: safe, questionable and explicit, can also be combined but have to be separated by commas. (safe,questionable;
                        explicit,safe ...)
  -e, --extension EXTENSION
                        Filter posts by extension, options are: png, jpg, jpeg, gif & mp4, can also be combined but have to be separated by commas. (mp4,gif; png,jpeg,jpg;
                        gif,png ...)
  -a, --autocomplete    Autocomplete tags instead of downloading.
  --no-write            Disable writing an archive after downloading
  --load-config         (<1.3) Load the configuration file: r34sch.cfg, basically required, for more information read the README.md file
  --exclude-ai          Filter AI posts. Rejects a post from downloading if in one of its tags contains 'ai_'.
  -R, --random          Randomize posts.
  --only-image          Retrieve only images
  --only-video          Retrieve only videos
  -C, --clear-cache     Clear the cache folder.
  -l, --list-cache      View the currently cached/archived downloads.
  -d, --delete DELETE   Delete a specific cache/archive, please do -l or --list-cache first
  --no-color            Disable colored output when execution.
  --login LOGIN         Login directly using the api_key string on boorus (& other sites by changing -s)
  --empty-threshold EMPTY_THRESHOLD
                        Advanced, modify threshold of empty lists while scraping pages
  -b, --blacklist BLACKLIST
                        Blacklist tags, add stuff that you don't want to download (-b saves in ~/.r34sch/r34sch.cfg)
  -f, --filename FILENAME
                        Filename renaming tool, see RENAME.md for more info.
```

## Options

### Metadata values
```
    'software',     = r34sch-1.4; returns the used software
    'json_version', = returns the json version (1)
    'site',         = returns the site (rule34)
    'file_url',     = url of the post, downloadable
    'width',        = width of file_url
    'height',       = height of file_url
    'image',        = filename
    'ext',          = extension (format) of file_url
    'size',         = size of file_url (currently unused/unavailable in rule 34 api)
    'hash',         = hash of file_url
    'preview_url',  = url for thumbnail used in a post, downloadable
    'preview_ext',  = extension (format) of preview_url
    'preview_width', = unavailable
    'preview_height',= unavailable
    'tags',         = tags of post
    'rating',       = rating of post 
    'score',        = score of post
    'change',       = date of post, in unix timestamp format
    'created_at',   = date of post, in iso format
    'owner',        = publisher of post
    'id',           = id of post
    'parent_id',    = parent id of post
    'artist',       = artist of post (rule 34 returns owner)
    'source',       = source of post
    'comment_count' = comment count of post
```

### Renaming tools `-o <output> and -f <filename>`

R34Sch has a built-in file (-f)/directory (-o) renaming tool, useful for organization and other stuff.

The tool uses curly brackets (`{ }`) as delimiters to define dynamic placeholders (tokens), any text enclosed in `{ }` is replaced by the corresponding value. And text outside the curly brackets is treated as a regular string.

Valid tokens include every Metadata key (see [Metadata values](#metadata-values)), and other parameters:

- total (`{total}`): returns the total number of posts
- inc (`{inc}`): auto-incrementing number, supports python f-string formatting (e.g. for filling 4 zeroes: `{inc:04}`) (see https://docs.python.org/3/library/string.html#format-specification-mini-language)
- dec (`{dec}`): auto-decrementing number, supports python f-string formatting
- random (`{random}`): randomly generate sequence of numbers, default width is 6, but you can change it by specifying `@` and the desired width (e.g. `{random@4}`)
- hour (`{hour}`): current hour, you can change it in 24 hour format `{hour@24}`, or 12 hour `{hour@12}` (if using 12 hour, add also the current meridiem (am/pm) `{meridiem}` (`{hour@12} {meridiem}` returns `xx AM/PM`, where xx is the current hour, and AM/PM is current meridiem))
- datetime formats: `{yyyy}`, `{yy}`, `{month}`, `{day}`, `{minute}`, `{sec}`, `{meridiem}`

**Output renaming `-o` removes: total, inc, dec**

### Number `-n <limit>`

Returns the number of posts to get, based on <limit>

### Info `-i <parameters>`

The info `-i` parameter prints to the terminal information of a post (if -I is used), or posts.

The parameters passed are metadata parameters (`-i tags` returns `tag1 tag2; tag1 tag3; ...`), or `all` if you want to return every value.

`<parameters>` can also be separated, with commas (`-i id,owner ` returns ` 12345, owner; ...`)

### Verbose `-v`

Enables verbose output, used for debugging

### Page `-p <page>`

Returns the page to search, in some cases, <page> is used as an offset

### Comments `-cI <id>`

Prints the comments of a post

### Thumbnail `-t`

Downloads the thumbnail `preview_url` instead of the normal `file_url`, useful for weak internet connections.

### Output `-o <output>`

Directory of where the images will be downloaded, supports file renaming syntax (see [Renaming syntax](#renaming-tools--o-output-and--f-filename))

### Metadata output `-oJ <filename>`

Downloads the metadata, in JSON format.

### Metadata `-m <metadata>`

Download from metadata (obtained using -oJ)

### Quiet `-q`

Disables terminal output

### ID/IDs `-I <id>`

Download from an id, or from ids (e.g. `-I 123,456,789...`)

### Report Type `-P [csv, txt, none]`

Change report format, default is csv.

### Rating `-r [safe, questionable, explicit]`

Filter posts by rating, options are: safe, questionable and explicit, can also be combined but have to be separated by commas. (safe,questionable; explicit,safe ...)

### Extension `-e [png, jpg, jpeg, gif, mp4]`

Filter posts by extension, options are: png, jpg, jpeg, gif & mp4, can also be combined but have to be separated by commas. (mp4,gif; png,jpeg,jpg; gif,png ...)

### Autocomplete `-a <tag>`

Autocomplete (previously search) for a tag

### `--no-write`

Disable archive creation after download

### `--load-config`

Load `r34sch.cfg` to `~/.r34sch/r34sch.cfg`

### Exclude AI `--exclude-ai`

Exclude ai generated posts

### Random `-R`

Get posts randomly

### `--only-image`

Retrieve only images (png, jpg, jpeg, gif)

### `--only-video`

Retrieve only videos (mp4)

### Clear archives `-C`

Wipe all archives 

### List archives `-l`

View the currently cached/archived downloads

### Delete archive `-d <archive>`

Delete specific archive, do -l first

### `--no-color`

Disable colors

### Login `--login <api_key>`

Login using api_key, click [here](#login-using---login) on how to use it, and click [here](#getting-the-api-key) on how to get the api keys

### `--empty-threshold <int>`

Advanced, modify threshold of empty lists while scraping pages

### Blacklist `-b <tag/tags>`

Blacklist tags, saves in `~/.r34sch/r34sch.cfg`. To blacklist tags manually, go to the `~/.r34sch/r34sch.cfg` config file and add `blacklist="<tags>"` where tags are the tags you want to blacklist

### Filename `-f <prompt>`

Filename renaming tool, see [here](#renaming-tools--o-output-and--f-filename) for more info.

## Examples (outdated)

To download something, type:
```
r34sch "<someone>" -n <number of posts to download> -o <output folder>
```

Or from an ID:
```
r34sch -I "<id>" -o <output folder>
```

Autocomplete for a name (and posts):
```
r34sch -a "<someone>"
```

To exclude AI posts/~~slopwork~~ artwork:
```
r34sch --exclude-ai "<someone>" <other arguments...>
```

But if you want to get the Information of a post/posts:
```
r34sch -i "<someone>" -n <number of posts> # NO ID

r34sch -I -i "<id>" # WITH ID
```

If your network is bad (this downloads the thumbnails):
```
r34sch -t "<someone>" -n <number of posts to download> -o <output folder>
```

If you want to filter only SAFE posts:
```
r34sch -r safe "<someone>" -n <number of posts to download> -o <output folder>
```

... or other ratings:
```
r34sch -r questionable,explicit "<someone>" -n <number of posts to download> -o <output folder>
```

To filter for specific file extensions (available png, jpg & jpeg, gif, mp4):
```
r34sch -e <extensions> "<someone>" -n <number of posts to download> -o <output folder>
```

For filtering only images or videos, pass `--only-image` or `--only-video`, don't pass them toghether :'D

*Note: if using termux, and you didnt specify -o to be ``` -o /sdcard/...```, to view the content type `termux-setup-storage` it should be available on the default android file browser by clicking the top-left corner and scrolling down until you spot 'termux'*

## Notes
This is still a work in progress, later we'll add improvements such as different sites, multitasking as well. You are welcome to report bugs.
