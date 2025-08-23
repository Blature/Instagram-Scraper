# Instagram & YouTube Comment Scraper

A simple, end-to-end tool to collect comments from:
- Instagram posts (via Selenium)
- YouTube videos (via YouTube Data API v3)

The project supports configuration via a .env file and includes an interactive launcher script to choose which scraper to run.

## Features
- Instagram: login, load post, smart scrolling for more comments, extract username/comment/time, save to Excel, save page HTML
- YouTube: fetch top-level comments and replies via API, de-duplicate, save to Excel
- Output folder is created relative to the script (project/output)

## Requirements
- Python 3.10+ (recommended)
- Google API key (for YouTube flow only)
- Google Chrome installed (for Instagram Selenium)

## Installation
1) Clone or download this repository
2) Install dependencies:
```bash
pip install -r requirements.txt
```

## Configuration (.env)
Create a file named `.env` in the project root (same folder as app_main.py) with your settings. Example:

```ini
# Instagram
USERNAME=
PASSWORD=
POST_URL=
SCROLL_COUNT=200
SCROLL_DELAY=0.7
WAIT_TIME=1
HIDE_REPLIES=true
DROP_UNKNOWN_USERS=true
FILTER_TIME_TOKENS=true
SCROLL_UNTIL_END=true
MAX_SCROLL_LOOPS=800
NO_PROGRESS_LIMIT=5

# YouTube
YT_API_KEY=
YT_VIDEO_URL=
YT_INCLUDE_REPLIES=true
YT_PAGE_SIZE=100
```
Notes:
- USERNAME/PASSWORD/POST_URL can be left blank in .env and provided at runtime for Instagram
- YT_API_KEY is required for YouTube; if missing, the launcher will prompt for it
- Boolean values: true/false, yes/no, 1/0 are accepted

## How to Run (Launcher)
Use the interactive launcher to pick Instagram or YouTube:
```bash
python app_main.py
```
You will see a menu:
- 1) Instagram
- 2) YouTube
- 0) Exit

## Instagram Flow
1) Enter Instagram username, password, and the post URL when prompted
2) The scraper opens Chrome, logs in, loads the post, scrolls comments, and extracts data
3) Results are saved under output/ in the project folder

Sample Inputs:
- Username: your_ig_username
- Password: your_ig_password
- Post URL: https://www.instagram.com/p/POST_ID/

Outputs:
- output/instagram_comments_YYYYMMDD_HHMMSS.xlsx
- output/instagram_post_YYYYMMDD_HHMMSS.html (saved page HTML)

## YouTube Flow
You can provide either:
- A video URL/ID (directly target that video), e.g. https://www.youtube.com/watch?v=VIDEO_ID
- A channel URL/ID/handle (the tool resolves the channel and targets its latest video)

If YT_API_KEY is not set in .env, you will be prompted to enter it once.

Sample Inputs:
- API key: your_google_api_key
- Video URL/ID: https://www.youtube.com/watch?v=dQw4w9WgXcQ
  or Channel URL/handle: https://www.youtube.com/@ChannelHandle

Outputs:
- output/youtube_comments_YYYYMMDD_HHMMSS.xlsx

## Where outputs go
All outputs are written to the output folder inside the project directory:
- Windows example: f:\insta_private_scrap\output\...

## Tips & Troubleshooting
- Instagram 2FA/challenges: if Instagram shows verification, complete it in the opened browser window
- If you get few Instagram comments, increase SCROLL_COUNT or SCROLL_UNTIL_END=true
- YouTube API errors often mean: invalid API key, quota exceeded, or malformed video/channel input
- Never commit your .env file if it contains secrets

## Running modules directly
Advanced users can run modules directly:
- Instagram: `python main.py` (uses .env values)
- YouTube: `python youtube_comments.py <video_url>` (uses .env or environment for YT_API_KEY)