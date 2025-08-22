import os

# Instagram login credentials
USERNAME = "ho3yn.golchin"
PASSWORD = "h09167750275"

# Target Instagram post URL
POST_URL = "https://www.instagram.com/p/DMusRt4AklD/"

# Scrolling and wait settings
SCROLL_COUNT = 200         # Used when SCROLL_UNTIL_END is False
SCROLL_DELAY = 0.7         # Delay between scrolls in seconds (restored)
WAIT_TIME = 1              # General wait time for elements (restored)

# Filtering options
HIDE_REPLIES = True        # Hide reply threads (only top-level comments)
DROP_UNKNOWN_USERS = True  # Exclude comments where username cannot be determined
FILTER_TIME_TOKENS = True  # Exclude stray time tokens like "3w", "2d" misread as comments

# Adaptive scrolling settings
SCROLL_UNTIL_END = True    # If True, scroll until no further progress is detected
MAX_SCROLL_LOOPS = 800     # Safety cap to prevent infinite loops
NO_PROGRESS_LIMIT = 5      # Stop after this many consecutive loops with no progress

# YouTube API settings (no secrets in code)
YT_API_KEY = os.getenv("YT_API_KEY", "")
# Default sample video URL can be overridden in env via YT_VIDEO_URL if needed
YT_VIDEO_URL = os.getenv("YT_VIDEO_URL", "https://www.youtube.com/watch?v=pe_ejTiIcSs&ab_channel=MrBeast")
YT_INCLUDE_REPLIES = True  # Collect both top-level comments and replies
YT_PAGE_SIZE = 100         # Max page size for YouTube API (up to 100)