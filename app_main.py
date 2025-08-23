import os
import sys
import time
import json
import re
from urllib.parse import urlparse
from typing import Optional

import requests
from dotenv import load_dotenv

# Load .env next to this file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

# Import configs (types and defaults come from config.py)
from config import (
    YT_API_KEY as CFG_YT_API_KEY,
    YT_INCLUDE_REPLIES as CFG_YT_INCLUDE_REPLIES,
    YT_PAGE_SIZE as CFG_YT_PAGE_SIZE,
)

# Reuse YouTube comment utilities
from youtube_comments import fetch_youtube_comments, save_to_excel, extract_video_id


YOUTUBE_SEARCH_ENDPOINT = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_CHANNELS_ENDPOINT = "https://www.googleapis.com/youtube/v3/channels"


def prompt(msg: str) -> str:
    try:
        return input(msg).strip()
    except KeyboardInterrupt:
        print("\nAborted by user.")
        sys.exit(1)


def resolve_channel_id(channel_input: str, api_key: str) -> Optional[str]:
    """Resolve a YouTube channel input (ID or URL or handle) to a channelId (UC...)."""
    s = channel_input.strip()

    # If already a channel ID
    if re.match(r"^UC[0-9A-Za-z_-]{20,}$", s):
        return s

    # If it's a URL
    if s.startswith("http://") or s.startswith("https://"):
        try:
            p = urlparse(s)
            parts = [x for x in p.path.split('/') if x]
            if len(parts) >= 2 and parts[0].lower() == 'channel':
                return parts[1]
            # Handle @handle or /c/<name> or /user/<name>
            handle = None
            if parts and parts[0].startswith('@'):
                handle = parts[0]
            elif len(parts) >= 2 and parts[0].lower() in {"c", "user"}:
                handle = parts[1]
            if handle:
                # Use search to find the channel by handle/username
                params = {
                    "part": "snippet",
                    "q": handle,
                    "type": "channel",
                    "maxResults": 1,
                    "key": api_key,
                }
                resp = requests.get(YOUTUBE_SEARCH_ENDPOINT, params=params, timeout=20)
                if resp.status_code == 200:
                    data = resp.json()
                    items = data.get("items", [])
                    if items:
                        item0 = items[0]
                        ch = item0.get("id", {}).get("channelId") or item0.get("snippet", {}).get("channelId")
                        if ch:
                            return ch
                else:
                    raise RuntimeError(f"YouTube API error (search): {resp.status_code} {resp.text}")
        except Exception:
            pass

    # Otherwise, try search with the given token
    params = {
        "part": "snippet",
        "q": s,
        "type": "channel",
        "maxResults": 1,
        "key": api_key,
    }
    resp = requests.get(YOUTUBE_SEARCH_ENDPOINT, params=params, timeout=20)
    if resp.status_code == 200:
        data = resp.json()
        items = data.get("items", [])
        if items:
            item0 = items[0]
            ch = item0.get("id", {}).get("channelId") or item0.get("snippet", {}).get("channelId")
            if ch:
                return ch
    else:
        raise RuntimeError(f"YouTube API error (search): {resp.status_code} {resp.text}")
    return None


def get_latest_video_id(channel_id: str, api_key: str) -> Optional[str]:
    """Return the most recent videoId from a channel using search.list order=date."""
    params = {
        "part": "snippet",
        "channelId": channel_id,
        "type": "video",
        "order": "date",
        "maxResults": 1,
        "key": api_key,
    }
    resp = requests.get(YOUTUBE_SEARCH_ENDPOINT, params=params, timeout=20)
    if resp.status_code != 200:
        raise RuntimeError(f"YouTube API error (search latest video): {resp.status_code} {resp.text}")
    data = resp.json()
    items = data.get("items", [])
    if not items:
        return None
    return items[0]["id"]["videoId"]


def run_youtube_flow():
    print("\n=== YouTube Comments Scraper ===")
    api_key = os.getenv("YT_API_KEY") or CFG_YT_API_KEY
    if not api_key:
        api_key = prompt("Enter YouTube API key (YT_API_KEY): ")
        if not api_key:
            print("Missing API key. Exiting.")
            return
        os.environ["YT_API_KEY"] = api_key

    user_input = prompt("Enter YouTube channel URL/ID/handle OR video URL/ID: ")
    if not user_input:
        print("Input is required.")
        return

    try:
        # 1) Try to treat input as a VIDEO first
        video_id = extract_video_id(user_input)
        if not video_id and re.match(r"^[A-Za-z0-9_-]{11}$", user_input):
            video_id = user_input  # looks like a bare videoId

        if video_id:
            print(f"Targeting video: {video_id}")
        else:
            # 2) Otherwise resolve as CHANNEL and pick latest video
            channel_id = resolve_channel_id(user_input, api_key)
            if not channel_id:
                print("Could not resolve channel. Please provide a channel URL/handle/ID or a specific video URL/ID.")
                return
            print(f"Resolved Channel ID: {channel_id}")
            video_id = get_latest_video_id(channel_id, api_key)
            if not video_id:
                print("No videos found on this channel.")
                return
            print(f"Targeting latest video: {video_id}")

        rows = fetch_youtube_comments(
            api_key=api_key,
            video_id=video_id,
            include_replies=bool(CFG_YT_INCLUDE_REPLIES),
            page_size=int(CFG_YT_PAGE_SIZE or 100),
        )
        print(f"Retrieved {len(rows)} comments.")
        out_path = save_to_excel(rows)
        if out_path:
            print(f"Saved to: {out_path}")
    except Exception as e:
        print(f"Error: {e}")


def run_instagram_flow():
    print("\n=== Instagram Comments Scraper ===")
    username = prompt("Enter Instagram username: ")
    password = prompt("Enter Instagram password: ")
    post_url = prompt("Enter Instagram post URL: ")
    if not (username and password and post_url):
        print("All fields are required.")
        return

    # Run the existing Instagram scraper as a subprocess with env overrides
    env = os.environ.copy()
    env.update({
        "USERNAME": username,
        "PASSWORD": password,
        "POST_URL": post_url,
    })

    print("Launching Instagram scraper...\n")
    try:
        # Use -u for unbuffered output, helpful for real-time logs
        cmd = [sys.executable, "main.py"]
        import subprocess
        proc = subprocess.Popen(cmd, env=env, cwd=os.path.dirname(os.path.abspath(__file__)))
        proc.wait()
        if proc.returncode != 0:
            print(f"Instagram scraper exited with code {proc.returncode}")
    except KeyboardInterrupt:
        print("\nStopped by user.")
    except Exception as e:
        print(f"Failed to run Instagram scraper: {e}")


def main():
    print("Select which scraper to run:\n1) Instagram\n2) YouTube\n0) Exit")
    choice = prompt("Enter choice [1/2/0]: ")
    if choice == "1":
        run_instagram_flow()
    elif choice == "2":
        run_youtube_flow()
    elif choice == "0":
        print("Goodbye!")
    else:
        print("Invalid choice.")


if __name__ == "__main__":
    main()