# Instagram Login Configuration
USERNAME = "ho3yn.golchin"
PASSWORD = "h09167750275"

# Post URL to scrape
POST_URL = "https://www.instagram.com/p/DMusRt4AklD/"

# Scraping Settings
SCROLL_COUNT = 200  # تعداد اسکرول‌ها
SCROLL_DELAY = 0.7   # فاصله زمانی بین اسکرول‌ها (ثانیه)
WAIT_TIME = 1      # زمان انتظار برای لود صفحه
HIDE_REPLIES = True            # عدم نمایش ریپلای‌ها
DROP_UNKNOWN_USERS = True      # حذف پیام‌هایی با نام‌کاربری Unknown
FILTER_TIME_TOKENS = True      # حذف توکن‌های زمانی که اشتباهاً به عنوان پیام ثبت می‌شوند (مثل 3w/2d/5h)