#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
import random
import pandas as pd
import re
from datetime import datetime
from bs4 import BeautifulSoup
import json

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from config import USERNAME, PASSWORD, POST_URL, SCROLL_COUNT, SCROLL_DELAY, WAIT_TIME, HIDE_REPLIES, DROP_UNKNOWN_USERS, FILTER_TIME_TOKENS, SCROLL_UNTIL_END, MAX_SCROLL_LOOPS, NO_PROGRESS_LIMIT

class InstagramScraper:
    def __init__(self):
        self.driver = None
        self.comments_data = []
        
    def setup_driver(self):
        print("Setting up Chrome WebDriver...")
        
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # First attempt: use Selenium Manager locally (more secure in Windows)
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("Chrome WebDriver initialized via Selenium Manager ✅")
            return True
        except Exception as e_primary:
            print(f"First attempt with Selenium Manager failed: {e_primary}")
        
        # Second attempt: use webdriver-manager for download of driver
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("Chrome WebDriver initialized via webdriver-manager ✅")
            return True
        except Exception as e_manager:
            print(f"Second attempt with webdriver-manager failed: {e_manager}")
        
        # Third (optional): use Edge as fallback for Chrome
        try:
            from selenium.webdriver.edge.options import Options as EdgeOptions
            from selenium.webdriver.edge.service import Service as EdgeService
            from webdriver_manager.microsoft import EdgeChromiumDriverManager
            edge_options = EdgeOptions()
            edge_options.add_argument("--no-sandbox")
            edge_options.add_argument("--disable-dev-shm-usage")
            edge_options.add_argument("--disable-blink-features=AutomationControlled")
            edge_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            edge_service = EdgeService(EdgeChromiumDriverManager().install())
            self.driver = webdriver.Edge(service=edge_service, options=edge_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("Edge WebDriver initialized as fallback ✅")
            return True
        except Exception as e:
            print(f"Failed to initialize WebDriver: {str(e)}")
            return False
    
    def login(self):
        print("🔐 Starting login process...")
        
        try:
            # رفتن به صفحه لاگین
            self.driver.get("https://www.instagram.com/accounts/login/")
            
            # انتظار برای لود شدن صفحه
            wait = WebDriverWait(self.driver, 8)
            time.sleep(2)
            
            # پیدا کردن فیلد نام کاربری با روش‌های مختلف
            username_field = None
            username_selectors = [
                (By.NAME, "username"),
                (By.XPATH, "//input[@name='username']"),
                (By.XPATH, "//input[@placeholder='Phone number, username, or email']"),
                (By.XPATH, "//input[@aria-label='Phone number, username, or email']"),
                (By.CSS_SELECTOR, "input[name='username']"),
                (By.CSS_SELECTOR, "input[type='text']")
            ]
            
            for selector_type, selector_value in username_selectors:
                try:
                    username_field = wait.until(
                        EC.element_to_be_clickable((selector_type, selector_value))
                    )
                    print(f"✅ Username field found via: {selector_value}")
                    break
                except:
                    continue
            
            if not username_field:
                print("❌ Username field not found")
                return False
            
            # پاک کردن فیلد و وارد کردن نام کاربری
            username_field.clear()
            time.sleep(0.3)
            username_field.send_keys(USERNAME)
            time.sleep(0.3)
            
            # پیدا کردن فیلد رمز عبور
            password_field = None
            password_selectors = [
                (By.NAME, "password"),
                (By.XPATH, "//input[@name='password']"),
                (By.XPATH, "//input[@type='password']"),
                (By.CSS_SELECTOR, "input[name='password']"),
                (By.CSS_SELECTOR, "input[type='password']")
            ]
            
            for selector_type, selector_value in password_selectors:
                try:
                    password_field = self.driver.find_element(selector_type, selector_value)
                    print(f"✅ Password field found via: {selector_value}")
                    break
                except:
                    continue
            
            if not password_field:
                print("❌ Password field not found")
                return False
            
            # پاک کردن فیلد و وارد کردن رمز عبور
            password_field.clear()
            time.sleep(0.3)
            password_field.send_keys(PASSWORD)
            time.sleep(0.3)
            
            # پیدا کردن و کلیک روی دکمه ورود
            login_button = None
            login_selectors = [
                (By.XPATH, "//button[@type='submit']"),
                (By.XPATH, "//button[contains(text(), 'Log in')]"),
                (By.XPATH, "//button[contains(text(), 'Log In')]"),
                (By.XPATH, "//div[@role='button'][contains(text(), 'Log in')]"),
                (By.CSS_SELECTOR, "button[type='submit']"),
                (By.XPATH, "//form//button")
            ]
            
            for selector_type, selector_value in login_selectors:
                try:
                    login_button = self.driver.find_element(selector_type, selector_value)
                    print(f"✅ Login button found via: {selector_value}")
                    break
                except:
                    continue
            
            if not login_button:
                print("❌ Login button not found")
                return False
            
            # کلیک روی دکمه ورود با روش‌های مختلف
            try:
                # ابتدا تلاش با کلیک JavaScript
                WebDriverWait(self.driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
                )
                self.driver.execute_script("arguments[0].click();", login_button)
                print("🔄 Logging in... (JavaScript click)")
            except Exception as e1:
                try:
                    # اگر کلیک معمولی کار نکرد، از JavaScript استفاده می‌کنیم
                    self.driver.execute_script("arguments[0].click();", login_button)
                    print("🔄 Logging in... (JavaScript click)")
                except Exception as e2:
                    try:
                        # تلاش با اسکرول به element و سپس کلیک
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", login_button)
                        time.sleep(0.3)
                        login_button.click()
                        print("🔄 Logging in... (scroll + click)")
                    except Exception as e3:
                        try:
                            # تلاش با فشردن Enter روی فیلد رمز عبور
                            password_field.send_keys(Keys.RETURN)
                            print("🔄 Logging in... (Enter key)")
                        except Exception as e4:
                            print(f"❌ All click methods failed: {e4}")
                            return False
            
            # انتظار برای ورود و بررسی موفقیت
            time.sleep(15)
            
            # بررسی‌های مختلف برای تأیید ورود موفق
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            print(f"🔍 Current URL: {current_url}")
            
            # علائم ورود موفق
            success_indicators = [
                "instagram.com" in current_url and "login" not in current_url,
                "instagram.com" in current_url and "accounts/login" not in current_url,
                "challenge" in current_url,  # صفحه تأیید دو مرحله‌ای
                "two_factor" in current_url,
                "home" in current_url,
                "feed" in current_url,
                current_url == "https://www.instagram.com/",
                "instagram.com/" == current_url.replace("https://", "").replace("http://", "")
            ]
            
            # علائم ورود ناموفق
            failure_indicators = [
                "sorry, your password was incorrect" in page_source,
                "the username you entered doesn't belong" in page_source,
                "incorrect" in page_source,
                "error" in page_source and "login" in current_url,
                "accounts/login" in current_url and ("error" in page_source or "incorrect" in page_source)
            ]
            
            # بررسی وجود پیام‌های خطا در صفحه
            error_messages = [
                "sorry, your password was incorrect",
                "the username you entered doesn't belong",
                "incorrect",
                "error"
            ]
            
            has_error = any(error_msg in page_source for error_msg in error_messages)
            
            if any(failure_indicators) or (has_error and "accounts/login" in current_url):
                print("❌ Login failed - incorrect credentials or account blocked")
                print("💡 Two-factor verification or CAPTCHA may be required")
                return False
            
            if any(success_indicators):
                print("✅ Login successful")
                
                # اگر صفحه challenge است، منتظر می‌مانیم
                if "challenge" in current_url or "two_factor" in current_url:
                    print("⚠️ Two-factor verification required - please verify manually")
                    time.sleep(8)  # زمان بیشتر برای تأیید دستی
                    
                    # بررسی مجدد URL پس از تأیید
                    current_url = self.driver.current_url
                    if "challenge" in current_url or "two_factor" in current_url:
                        print("⚠️ Still on verification page - continuing")
                
                # رد کردن پیام‌های اضافی (اگر وجود داشته باشد)
                try:
                    # "Save Your Login Info" را رد کن
                    not_now_button = WebDriverWait(self.driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
                    )
                    not_now_button.click()
                    time.sleep(0.5)
                except:
                    pass
                
                try:
                    # "Turn on Notifications" را رد کن
                    not_now_button = WebDriverWait(self.driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
                    )
                    not_now_button.click()
                    time.sleep(0.5)
                except:
                    pass
                
                # رفتن به صفحه اصلی اینستاگرام
                self.driver.get("https://www.instagram.com/")
                time.sleep(1)
                
                return True
            else:
                print(f"⚠️ Unknown status - Current URL: {current_url}")
                # اگر در صفحه لاگین نیستیم، احتمالاً ورود موفق بوده
                if "accounts/login" not in current_url:
                    print("✅ Login likely successful (left the login page)")
                    return True
                    
                # انتظار اضافی برای موارد خاص
                print("⏳ Extra wait to re-check status...")
                time.sleep(2)
                current_url = self.driver.current_url
                if "accounts/login" not in current_url:
                    print("✅ Login successful (after extra wait)")
                    return True
                    
                return False
                
        except Exception as e:
            print(f"❌ Error during login process: {str(e)}")
            return False
    
    def load_post(self, post_url):
        print(f"📄 Loading post: {post_url}")
        
        try:
            # رفتن به URL پست
            self.driver.get(post_url)
            
            # انتظار برای لود شدن صفحه
            time.sleep(2)
            
            # انتظار برای لود شدن پست با چندین سلکتور
            wait = WebDriverWait(self.driver, 8)
            
            # بررسی وجود پیام خطا ابتدا
            try:
                error_selectors = [
                    "//span[contains(text(), 'Sorry, this page')]",
                    "//h2[contains(text(), 'Sorry, this page')]",
                    "//div[contains(text(), 'Sorry, this page')]",
                    "//span[contains(text(), 'This page isn')]",
                    "//h2[contains(text(), 'This page isn')]"
                ]
                
                for error_selector in error_selectors:
                    error_elements = self.driver.find_elements(By.XPATH, error_selector)
                    if error_elements:
                        print("❌ Page not accessible or post does not exist")
                        return False
            except:
                pass
            
            # سلکتورهای مختلف برای تشخیص لود شدن پست
            post_selectors = [
                (By.TAG_NAME, "article"),
                (By.CSS_SELECTOR, "article[role='presentation']"),
                (By.CSS_SELECTOR, "div[role='dialog']"),
                (By.XPATH, "//article"),
                (By.XPATH, "//div[@role='dialog']"),
                (By.CSS_SELECTOR, "main[role='main']"),
                (By.XPATH, "//main[@role='main']")
            ]
            
            post_loaded = False
            for selector_type, selector_value in post_selectors:
                try:
                    element = wait.until(EC.presence_of_element_located((selector_type, selector_value)))
                    if element:
                        print(f"✅ Post loaded with selector: {selector_value}")
                        post_loaded = True
                        break
                except:
                    continue
            
            if not post_loaded:
                print("❌ Post not loaded - retrying...")
                # تلاش مجدد با رفرش صفحه
                self.driver.refresh()
                time.sleep(5)
                
                for selector_type, selector_value in post_selectors:
                    try:
                        element = wait.until(EC.presence_of_element_located((selector_type, selector_value)))
                        if element:
                            print(f"✅ Post loaded on second attempt with selector: {selector_value}")
                            post_loaded = True
                            break
                    except:
                        continue
            
            if not post_loaded:
                print("❌ Post failed to load after retry")
                return False
            
            # انتظار اضافی برای لود کامل محتوا
            time.sleep(5)
            
            # بررسی وجود بخش کامنت‌ها
            try:
                comment_indicators = [
                    "//section//div[contains(@aria-label, 'Comment')]",
                    "//section//span[contains(text(), 'View all')]",
                    "//section//button[contains(text(), 'View all')]",
                    "//div[contains(@aria-label, 'Comments')]",
                    "//section[contains(@class, 'comments')]"
                ]
                
                comments_section_found = False
                for indicator in comment_indicators:
                    try:
                        elements = self.driver.find_elements(By.XPATH, indicator)
                        if elements:
                            print(f"✅ Comments section detected")
                            comments_section_found = True
                            break
                    except:
                        continue
                
                if not comments_section_found:
                    print("⚠️ Comments section not detected — the post may have no comments")
                
            except Exception as e:
                print(f"⚠️ Error checking comments section: {e}")
            
            print("✅ Post loaded successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error loading post: {str(e)}")
            return False
    
    def scroll_comments(self):
        """Scroll to load comments inside the comments box only"""
        if SCROLL_UNTIL_END:
            print("📜 Starting comment scroll until end (adaptive)...")
        else:
            print(f"📜 Starting comment scroll ({SCROLL_COUNT} times)...")
        
        try:
            # Give the DOM a moment to settle
            time.sleep(1)

            # Try to locate elements that reliably live inside comment items
            marker_selectors = [
                "//span[text()='Reply']",
                "//span[text()='See translation']",
                "//time[@datetime]",
                "//a[contains(@href, '/liked_by/')]/span",
                "//ul//li//span[@dir='auto']",
            ]

            marker_elem = None
            for selector in marker_selectors:
                try:
                    elems = self.driver.find_elements(By.XPATH, selector)
                    if elems:
                        # Keep the first one as a reference into the comments tree
                        marker_elem = elems[0]
                        break
                except Exception:
                    continue

            scrollable_section = None
            if marker_elem:
                try:
                    # Find the nearest scrollable ancestor of the marker element (i.e., the comments box)
                    scrollable_section = self.driver.execute_script(
                        """
                        var el = arguments[0];
                        for (var i = 0; i < 15 && el; i++) {
                            var style = window.getComputedStyle(el);
                            var sh = el.scrollHeight || 0;
                            var ch = el.clientHeight || 0;
                            if ((sh > ch + 10) && (style.overflowY === 'auto' || style.overflowY === 'scroll' || style.overflowY === 'overlay')) {
                                return el;
                            }
                            el = el.parentElement;
                        }
                        return null;
                        """,
                        marker_elem,
                    )
                    if scrollable_section:
                        try:
                            scroll_dims = self.driver.execute_script(
                                "return [arguments[0].scrollHeight, arguments[0].clientHeight];",
                                scrollable_section,
                            )
                            print(
                                f"✅ Scrollable comments container found (height: {scroll_dims[0]}, client: {scroll_dims[1]})"
                            )
                        except Exception:
                            print("✅ Scrollable comments container found")
                    else:
                        print(
                            "⚠️ No dedicated scrollable comments container detected; using scrollIntoView on comment elements"
                        )
                except Exception as e:
                    print(f"⚠️ Error locating scrollable container: {e}")

            # Prepare incremental collection to avoid losing virtualized items
            if not hasattr(self, "_collected_from_scroll"):
                self._collected_from_scroll = []
                self._collected_keys = set()

            def _collect_visible_batch():
                added = 0
                try:
                    items = self.driver.find_elements(By.XPATH, "//ul//li[.//time]")
                    for item in items[-80:]:  # only last 80 to keep it fast
                        try:
                            # username
                            username = "Unknown"
                            try:
                                u_elems = item.find_elements(By.XPATH, ".//a[contains(@href, '/') and not(contains(@href, '/p/')) and not(contains(@href, '/explore')) and not(contains(@href, '/liked_by/'))]")
                                if u_elems:
                                    username = (u_elems[0].text or "").strip() or username
                            except Exception:
                                pass

                            # comment text
                            comment_text = ""
                            try:
                                spans = item.find_elements(By.XPATH, ".//span[@dir='auto']")
                                for sp in spans:
                                    t = (sp.text or "").strip()
                                    if not t:
                                        continue
                                    low = t.lower()
                                    if low in ("reply", "see translation"):
                                        continue
                                    if low.endswith(" like") or low.endswith(" likes"):
                                        continue
                                    if username and t == username:
                                        continue
                                    comment_text = t
                                    break
                            except Exception:
                                pass

                            # time
                            comment_time = ""
                            try:
                                time_el = item.find_element(By.XPATH, ".//time")
                                comment_time = time_el.get_attribute("datetime") or time_el.get_attribute("title") or (time_el.text or "")
                            except Exception:
                                pass

                            # reply detection (nested li)
                            is_reply = False
                            try:
                                if HIDE_REPLIES:
                                    parent_li_anc = item.find_elements(By.XPATH, "./ancestor::li[1]")
                                    is_reply = len(parent_li_anc) > 0
                            except Exception:
                                pass

                            if username and comment_text:
                                key = f"{username}|{comment_text}|{comment_time}"
                                if key not in self._collected_keys:
                                    self._collected_keys.add(key)
                                    self._collected_from_scroll.append({
                                        'username': username,
                                        'comment': comment_text,
                                        'time': comment_time,
                                        'is_reply': is_reply,
                                    })
                                    added += 1
                        except Exception:
                            continue
                except Exception:
                    pass
                return added

            # Click helpers: expand replies / load more comments
            def _click_expand_buttons(max_clicks=5):
                clicks = 0
                try:
                    xpath = (
                        "(//span[contains(., 'View replies')]"
                        " | //span[contains(., 'View more replies')]"
                        " | //span[contains(., 'View all') and contains(., 'repl')]"
                        " | //span[contains(., 'View more comments')]"
                        " | //span[contains(., 'See more comments')]"
                        " | //span[contains(., 'Load more comments')]"
                        " | //span[contains(., 'View previous comments')])"
                    )
                    spans = self.driver.find_elements(By.XPATH, xpath)
                    # Prefer the last ones (near the bottom)
                    for sp in spans[-max_clicks:]:
                        try:
                            label = (sp.text or "").strip().lower()
                            if not label or label.startswith("hide"):
                                continue
                            btn = None
                            try:
                                btn = sp.find_element(By.XPATH, "./ancestor::button[1]")
                            except Exception:
                                try:
                                    btn = sp.find_element(By.XPATH, "./ancestor-or-self::*[@role='button'][1]")
                                except Exception:
                                    try:
                                        btn = sp
                                    except Exception:
                                        pass
                            if btn is not None:
                                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                                try:
                                    btn.click()
                                except Exception:
                                    self.driver.execute_script("arguments[0].click();", btn)
                                time.sleep(0.1)
                                clicks += 1
                        except Exception:
                            continue
                except Exception:
                    pass
                return clicks

            print("🎯 Scrolling inside comments container...")
            # Adaptive loop control
            i = 0
            no_progress = 0
            max_loops = MAX_SCROLL_LOOPS if SCROLL_UNTIL_END else SCROLL_COUNT
            while True:
                try:
                    progress = False
                    # If we have a scrollable container, scroll it directly and check movement
                    prev_top = prev_height = None
                    if scrollable_section:
                        try:
                            prev_top, prev_height = self.driver.execute_script(
                                "return [arguments[0].scrollTop, arguments[0].scrollHeight];",
                                scrollable_section,
                            )
                            self.driver.execute_script(
                                "arguments[0].scrollTop = arguments[0].scrollTop + 600;",
                                scrollable_section,
                            )
                        except Exception:
                            prev_top = prev_height = None

                    # Always bring the last-known comment-ish element into view
                    last_candidates = []
                    for selector in marker_selectors:
                        try:
                            found = self.driver.find_elements(By.XPATH, selector)
                            if found:
                                last_candidates.extend(found[-5:])
                        except Exception:
                            pass
                    if last_candidates:
                        last_elem = last_candidates[-1]
                        try:
                            self.driver.execute_script(
                                "arguments[0].scrollIntoView({behavior: 'auto', block: 'end', inline: 'nearest'});",
                                last_elem,
                            )
                        except Exception:
                            pass

                    # Try clicking expand buttons to load hidden threads/comments
                    clicks = _click_expand_buttons(max_clicks=6)

                    # Collect currently visible batch to avoid virtualization loss
                    added = _collect_visible_batch()

                    # Check scroll metrics after actions
                    if scrollable_section and prev_top is not None:
                        try:
                            now_top, now_h = self.driver.execute_script(
                                "return [arguments[0].scrollTop, arguments[0].scrollHeight];",
                                scrollable_section,
                            )
                            if (now_top is not None and prev_top is not None and now_top > prev_top) or (now_h is not None and prev_height is not None and now_h > prev_height):
                                progress = True
                        except Exception:
                            pass

                    if clicks > 0 or added > 0:
                        progress = True

                    time.sleep(SCROLL_DELAY)
                    i += 1
                    if SCROLL_UNTIL_END:
                        if not progress:
                            no_progress += 1
                        else:
                            no_progress = 0
                        print(f"📜 Comments scroll {i} (progress: {'yes' if progress else 'no'}, np={no_progress}/{NO_PROGRESS_LIMIT})")
                        if no_progress >= NO_PROGRESS_LIMIT:
                            print("🛑 No further progress detected. Stopping scroll.")
                            break
                        if i >= max_loops:
                            print("⛔ Reached safety max loops. Stopping scroll.")
                            break
                    else:
                        print(f"📜 Comments scroll {i}/{SCROLL_COUNT}")
                        if i >= max_loops:
                            break
                except Exception as e:
                    print(f"⚠️ Error on scroll {i}: {e}")
                    time.sleep(SCROLL_DELAY)

            print("✅ Comments scrolling finished")
        except Exception as e:
            print(f"❌ Error scrolling comments: {e}")
            print("🔄 Performing general scroll due to error...")
            for i in range(SCROLL_COUNT):
                self.driver.execute_script("window.scrollBy(0, 400);")
                time.sleep(SCROLL_DELAY)
                print(f"📜 General scroll (fallback) {i+1}/{SCROLL_COUNT}")

        
    def extract_comments(self):
        """استخراج کامنت‌ها از صفحه"""
        print("📝 Extracting comments...")
        try:
            print("Waiting for comments to load...")
            wait = WebDriverWait(self.driver, 5)
            comment_selectors = [
                "//div[contains(@class, 'x9f619')]//span",
                "//ul//li//span[@dir='auto']",
                "//div[@role='button']//span[@dir='auto']",
                "//span[@dir='auto'][contains(text(), ' ')]",
                "//div[contains(@class, 'comment')]//span"
            ]
            # helper: detect time-like tokens mistakenly captured as comments (e.g., 3w, 2d, 5h)
            def _is_time_token(t: str) -> bool:
                try:
                    tt = (t or '').strip().lower()
                    if not tt:
                        return False
                    return bool(re.fullmatch(r"\d+\s*[smhdwy]", tt)) or bool(re.fullmatch(r"\d+\s*(seconds?|minutes?|hours?|days?|weeks?|years?)", tt))
                except Exception:
                    return False

            comments = []
            # Prefer comments accumulated during scrolling to avoid virtualization loss
            try:
                pre_collected = getattr(self, "_collected_from_scroll", None)
                if pre_collected:
                    print(f"📦 Using {len(pre_collected)} pre-collected comments from scrolling (pre-merge)")
                    for c in pre_collected:
                        try:
                            username = (c.get('username') or '').strip() or 'Unknown'
                            comment_text = (c.get('comment') or '').strip()
                            comment_time = (c.get('time') or '').strip()
                            is_reply = bool(c.get('is_reply'))
                            if DROP_UNKNOWN_USERS and username == 'Unknown':
                                continue
                            if FILTER_TIME_TOKENS and _is_time_token(comment_text):
                                continue
                            if HIDE_REPLIES and is_reply:
                                continue
                            if username and comment_text:
                                comments.append({'username': username, 'comment': comment_text, 'time': comment_time})
                        except Exception:
                            continue
            except Exception:
                pass
            for selector in comment_selectors:
                try:
                    comment_elements = self.driver.find_elements(By.XPATH, selector)
                    for element in comment_elements[:2000]:
                        try:
                            comment_text = (element.text or "").strip()
                            if not comment_text:
                                continue
                            low = comment_text.lower()
                            if low in ("reply", "see translation"):
                                continue
                            if low.endswith(' like') or low.endswith(' likes'):
                                continue
                            if low.startswith('http'):
                                continue
                            if FILTER_TIME_TOKENS and _is_time_token(comment_text):
                                continue

                            # Find username near this comment
                            username = "Unknown"
                            try:
                                username_elem = element.find_element(By.XPATH, "./ancestor::div[1]//a[contains(@href, '/') and not(contains(@href, '/p/'))]")
                                username = (username_elem.text or "").strip() or username
                            except Exception:
                                try:
                                    username_elem = element.find_element(By.XPATH, "./preceding::a[contains(@href, '/') and not(contains(@href, '/p/'))][1]")
                                    username = (username_elem.text or "").strip() or username
                                except Exception:
                                    pass

                            # Find time near this comment (optional)
                            comment_time = ""
                            for time_selector in ("./ancestor::div[1]//time", "./ancestor::li[1]//time", "./following::time[1]", "./preceding::time[1]"):
                                try:
                                    time_elem = element.find_element(By.XPATH, time_selector)
                                    comment_time = time_elem.get_attribute('datetime') or time_elem.get_attribute('title') or (time_elem.text or "")
                                    if comment_time:
                                        break
                                except Exception:
                                    continue

                            # Skip if text equals username (header labels)
                            if username and comment_text == username:
                                continue

                            # Drop Unknown users if configured
                            if DROP_UNKNOWN_USERS and username == 'Unknown':
                                continue

                            # Hide replies if configured (detect nested li)
                            if HIDE_REPLIES:
                                try:
                                    li_el = element.find_element(By.XPATH, "./ancestor::li[1]")
                                    if li_el and li_el.find_elements(By.XPATH, "./ancestor::li[1]"):
                                        # if the li has a li ancestor, it's a reply
                                        continue
                                except Exception:
                                    pass

                            comments.append({'username': username, 'comment': comment_text, 'time': comment_time})
                        except Exception:
                            continue
                    # Do NOT break; keep gathering across selectors to maximize coverage
                except Exception:
                    continue

            # Fallback to BeautifulSoup only if Selenium found nothing at all
            if not comments:
                print("🔁 Using fallback method (BeautifulSoup)")
                page_html = self.driver.page_source
                comments = self._parse_comments_from_html(page_html)

            # Deduplicate (allow missing time)
            unique_comments = []
            seen = set()
            for c in comments:
                key = f"{c.get('username','')}|{c.get('comment','')}|{c.get('time','')}"
                if key not in seen and c.get('username') and c.get('comment'):
                    seen.add(key)
                    unique_comments.append(c)

            # Final cleanup: drop rows where comment is 'Hide all replies' or similar
            try:
                filtered = []
                for c in unique_comments:
                    t = (c.get('comment') or '').strip().lower()
                    if not t:
                        continue
                    if t == 'hide all replies' or re.fullmatch(r'hide\s+.*\brepl(?:y|ies)\b', t):
                        continue
                    filtered.append(c)
                unique_comments = filtered
            except Exception:
                pass

            self.comments_data = unique_comments
            print(f"✅ Extracted {len(unique_comments)} comments")
            return len(unique_comments) > 0
        except Exception as e:
            print(f"❌ Error extracting comments: {e}")
            return False

    def _parse_comments_from_html(self, html):
        """Extract comments using BeautifulSoup (fallback)"""
        soup = BeautifulSoup(html, 'lxml')
        results = []
        # ناحیه دیالوگ/پست
        containers = soup.select('div[role="dialog"], article, main')
        scope = containers[0] if containers else soup
        # پیدا کردن همه نام‌کاربری‌ها
        for a in scope.select('a.notranslate, a._a6hd, a[href^="/"]'):
            href = a.get('href', '')
            if not href.startswith('/'):
                continue
            if href.startswith('/p/') or href.startswith('/explore'):
                continue
            username = a.get_text(strip=True)
            if not username or ' ' in username:
                continue
            # پیدا کردن بلوک والد
            block = a
            for _ in range(6):
                if block and block.name in ('div','li','section'):
                    break
                block = block.parent
            # زمان
            time_tag = None
            if block:
                time_tag = block.find('time') or a.find_next('time')
            comment_time = ''
            if time_tag:
                comment_time = time_tag.get('datetime') or time_tag.get('title') or time_tag.get_text(strip=True)
            # متن کامنت: نزدیک‌ترین span با dir="auto" بعد از نام‌کاربری
            comment_text = ''
            candidate = a.find_next('span')
            limit_steps = 0
            while candidate and limit_steps < 10:
                txt = candidate.get_text(" ", strip=True)
                if txt and txt.lower() not in ("reply","see translation") and not txt.endswith(' like') and not txt.endswith(' likes') and len(txt) > 1:
                    # از هشتگ‌ها صرف‌نظر نمی‌کنیم، فقط لینک‌های خالی را رد می‌کنیم
                    comment_text = txt
                    break
                candidate = candidate.find_next('span')
                limit_steps += 1
            if username and comment_text and comment_time:
                results.append({'username': username, 'comment': comment_text, 'time': comment_time})
        return results

    def save_to_excel(self, filename=None):
        """ذخیره کامنت‌ها در فایل Excel"""
        if not self.comments_data:
            print("❌ No comments to save")
            return False
        
        try:
            # ایجاد پوشه output اگر وجود ندارد
            # مسیر پوشه خروجی را نسبت به مسیر فایل اسکریپت تنظیم می‌کنیم
            base_dir = os.path.dirname(os.path.abspath(__file__))
            output_dir = os.path.join(base_dir, 'output')
            os.makedirs(output_dir, exist_ok=True)
            
            # تولید نام فایل
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = os.path.join(output_dir, f"instagram_comments_{timestamp}.xlsx")
            
            # تبدیل به DataFrame
            df = pd.DataFrame(self.comments_data)
            
            # ذخیره در Excel
            df.to_excel(filename, index=False)
            
            print(f"✅ Comments saved to file {filename}")
            print(f"📊 Number of comments saved: {len(self.comments_data)}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error saving Excel file: {str(e)}")
            return False
    
    def save_html(self, filename=None):
        """ذخیره HTML صفحه برای بررسی بیشتر"""
        try:
            # مسیر پوشه خروجی را نسبت به مسیر فایل اسکریپت تنظیم می‌کنیم
            base_dir = os.path.dirname(os.path.abspath(__file__))
            output_dir = os.path.join(base_dir, 'output')
            os.makedirs(output_dir, exist_ok=True)
            
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = os.path.join(output_dir, f"instagram_post_{timestamp}.html")
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            
            print(f"✅ Page HTML saved to {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving HTML: {str(e)}")
            return False
    
    def close(self):
        """بستن WebDriver"""
        if self.driver:
            self.driver.quit()
            print("🔒 WebDriver closed")


def main():
    print("🚀 Starting Instagram comments extraction")
    print("="*50)

    scraper = InstagramScraper()
    try:
        print("🔧 Setting up WebDriver...")
        if not scraper.setup_driver():
            print(" WebDriver setup failed")
            return

        print("🔐 Logging in...")
        if not scraper.login():
            print(" Login failed. If Instagram shows a security challenge, complete it and retry.")
            return

        print(" Loading post URL from config...")
        if not scraper.load_post(POST_URL):
            print(" Failed to load the post page")
            return

        print(f" Scrolling comments {SCROLL_COUNT} times...")
        scraper.scroll_comments()

        print(" Extracting comments...")
        if not scraper.extract_comments():
            print(" No comments extracted")
        else:
            if not scraper.save_to_excel():
                print(" Could not save Excel file")

    except Exception as e:
        print(f" Unexpected error in main: {e}")
    finally:
        print(" Closing WebDriver...")
        scraper.close()


if __name__ == "__main__":
    main()