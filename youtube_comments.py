import os
import re
import sys
import json
import time
import html
from datetime import datetime
from urllib.parse import urlparse, parse_qs

import requests
import pandas as pd

from config import (
    YT_API_KEY as CFG_YT_API_KEY,
    YT_VIDEO_URL as CFG_YT_VIDEO_URL,
    YT_PAGE_SIZE as CFG_YT_PAGE_SIZE,
    YT_INCLUDE_REPLIES as CFG_YT_INCLUDE_REPLIES,
)


API_ENDPOINT_THREADS = "https://www.googleapis.com/youtube/v3/commentThreads"
API_ENDPOINT_COMMENTS = "https://www.googleapis.com/youtube/v3/comments"


def extract_video_id(url: str) -> str:
    if not url:
        return ""
    try:
        p = urlparse(url)
        if p.hostname in ("youtu.be",):
            vid = p.path.lstrip("/")
            return vid
        qs = parse_qs(p.query)
        if "v" in qs:
            return qs["v"][0]
        # Fallback: try to match common patterns
        m = re.search(r"v=([A-Za-z0-9_-]{6,})", url)
        if m:
            return m.group(1)
    except Exception:
        pass
    return ""


def clean_text(text: str) -> str:
    if not text:
        return ""
    try:
        # textDisplay may include HTML; remove tags and unescape entities
        t = html.unescape(text)
        t = re.sub(r"<br\s*/?>", "\n", t, flags=re.IGNORECASE)
        t = re.sub(r"<[^>]+>", "", t)
        return t.strip()
    except Exception:
        return text


def fetch_all_replies(api_key: str, parent_comment_id: str, page_size: int = 100):
    """Fetch ALL replies for a given top-level comment by paginating comments.list."""
    replies_rows = []
    seen = set()
    params = {
        "part": "snippet",
        "parentId": parent_comment_id,
        "maxResults": max(1, min(100, int(page_size or 100))),
        "textFormat": "plainText",
        "key": api_key,
    }
    next_page_token = None

    while True:
        if next_page_token:
            params["pageToken"] = next_page_token
        elif "pageToken" in params:
            params.pop("pageToken")
        resp = requests.get(API_ENDPOINT_COMMENTS, params=params, timeout=30)
        if resp.status_code != 200:
            raise RuntimeError(f"YouTube API error (comments.list): {resp.status_code} {resp.text}")
        data = resp.json()
        for r in data.get("items", []):
            rs = r.get("snippet", {})
            r_user = rs.get("authorDisplayName") or "Unknown"
            r_txt = rs.get("textOriginal") or rs.get("textDisplay") or ""
            r_txt = clean_text(r_txt)
            r_time = rs.get("publishedAt") or rs.get("updatedAt") or ""
            r_key = f"{r_user}|{r_txt}|{r_time}"
            if r_user and r_txt and r_key not in seen:
                seen.add(r_key)
                replies_rows.append({"username": r_user, "comment": r_txt, "time": r_time})
        next_page_token = data.get("nextPageToken")
        if not next_page_token:
            break
        time.sleep(0.1)
    return replies_rows


def fetch_youtube_comments(api_key: str, video_id: str, include_replies: bool = True, page_size: int = 100):
    if not api_key:
        raise ValueError("YouTube API key (YT_API_KEY) is required")
    if not video_id:
        raise ValueError("video_id is required")

    params = {
        "part": "snippet,replies",
        "videoId": video_id,
        "maxResults": max(1, min(100, int(page_size or 100))),
        "textFormat": "plainText",
        "key": api_key,
        # "order": "time",  # optionally sort by time; default is relevance
    }

    all_rows = []
    seen = set()
    page = 0
    next_page_token = None

    while True:
        if next_page_token:
            params["pageToken"] = next_page_token
        elif "pageToken" in params:
            params.pop("pageToken")

        resp = requests.get(API_ENDPOINT_THREADS, params=params, timeout=30)
        if resp.status_code != 200:
            raise RuntimeError(f"YouTube API error (commentThreads.list): {resp.status_code} {resp.text}")
        data = resp.json()

        items = data.get("items", [])
        for it in items:
            try:
                sn = it.get("snippet", {})
                tl = sn.get("topLevelComment", {})
                tl_id = tl.get("id")
                tlc = tl.get("snippet", {})
                user = tlc.get("authorDisplayName") or "Unknown"
                txt = tlc.get("textOriginal") or tlc.get("textDisplay") or ""
                txt = clean_text(txt)
                tme = tlc.get("publishedAt") or tlc.get("updatedAt") or ""

                key = f"{user}|{txt}|{tme}"
                if user and txt and key not in seen:
                    seen.add(key)
                    all_rows.append({"username": user, "comment": txt, "time": tme})

                if include_replies and tl_id:
                    # Use comments.list to fetch ALL replies for this thread
                    try:
                        replies_rows = fetch_all_replies(api_key, tl_id, page_size)
                        for rr in replies_rows:
                            r_key = f"{rr['username']}|{rr['comment']}|{rr['time']}"
                            if r_key not in seen:
                                seen.add(r_key)
                                all_rows.append(rr)
                    except Exception:
                        # Fallback to embedded replies (may be partial)
                        embedded = it.get("replies", {}).get("comments", [])
                        for r in embedded:
                            try:
                                rs = r.get("snippet", {})
                                r_user = rs.get("authorDisplayName") or "Unknown"
                                r_txt = rs.get("textOriginal") or rs.get("textDisplay") or ""
                                r_txt = clean_text(r_txt)
                                r_time = rs.get("publishedAt") or rs.get("updatedAt") or ""
                                r_key = f"{r_user}|{r_txt}|{r_time}"
                                if r_user and r_txt and r_key not in seen:
                                    seen.add(r_key)
                                    all_rows.append({"username": r_user, "comment": r_txt, "time": r_time})
                            except Exception:
                                continue
            except Exception:
                continue

        page += 1
        next_page_token = data.get("nextPageToken")
        if not next_page_token:
            break
        # small polite pause to avoid hitting quotas too aggressively
        time.sleep(0.1)

    return all_rows


def save_to_excel(rows, filename=None):
    if not rows:
        print("No comments to save.")
        return None
    # Use output directory relative to this script file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    if not filename:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(output_dir, f"youtube_comments_{ts}.xlsx")
    df = pd.DataFrame(rows)
    # Ensure column order: user comment time
    df = df[["username", "comment", "time"]]
    df.to_excel(filename, index=False)
    return filename


def main():
    # Resolve API key precedence: env > config
    api_key = os.getenv("YT_API_KEY") or CFG_YT_API_KEY
    video_url = CFG_YT_VIDEO_URL
    if len(sys.argv) > 1 and sys.argv[1]:
        video_url = sys.argv[1]

    video_id = extract_video_id(video_url)

    if not api_key:
        print("❌ Missing YouTube API key. Set environment variable YT_API_KEY before running.")
        print("Example (PowerShell): $env:YT_API_KEY='YOUR_KEY_HERE'")
        sys.exit(1)
    if not video_id:
        print(f"❌ Could not extract video id from URL: {video_url}")
        sys.exit(1)

    print(f"🎬 Video ID: {video_id}")
    print("⬇️  Fetching comments via YouTube Data API…")

    try:
        rows = fetch_youtube_comments(
            api_key=api_key,
            video_id=video_id,
            include_replies=bool(CFG_YT_INCLUDE_REPLIES),
            page_size=int(CFG_YT_PAGE_SIZE or 100),
        )
        print(f"✅ Retrieved {len(rows)} comments (including replies: {CFG_YT_INCLUDE_REPLIES})")
        out_path = save_to_excel(rows)
        if out_path:
            print(f"📄 Saved to: {out_path}")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()