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

from config import USERNAME, PASSWORD, POST_URL, SCROLL_COUNT, SCROLL_DELAY, WAIT_TIME

class InstagramScraper:
    def __init__(self):
        self.driver = None
        self.comments_data = []
        
    def setup_driver(self):
        """تنظیم و راه‌اندازی Chrome WebDriver"""
        print("🔧 راه‌اندازی Chrome WebDriver...")
        
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("✅ Chrome WebDriver راه‌اندازی شد")
            return True
        except Exception as e:
            print(f"❌ خطا در راه‌اندازی WebDriver: {str(e)}")
            return False
    
    def login(self):
        """لاگین به اینستاگرام"""
        print("🔐 شروع فرآیند لاگین...")
        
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
                    print(f"✅ فیلد نام کاربری پیدا شد با: {selector_value}")
                    break
                except:
                    continue
            
            if not username_field:
                print("❌ فیلد نام کاربری پیدا نشد")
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
                    print(f"✅ فیلد رمز عبور پیدا شد با: {selector_value}")
                    break
                except:
                    continue
            
            if not password_field:
                print("❌ فیلد رمز عبور پیدا نشد")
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
                    print(f"✅ دکمه ورود پیدا شد با: {selector_value}")
                    break
                except:
                    continue
            
            if not login_button:
                print("❌ دکمه ورود پیدا نشد")
                return False
            
            # کلیک روی دکمه ورود با روش‌های مختلف
            try:
                # ابتدا تلاش با کلیک JavaScript
                WebDriverWait(self.driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
                )
                self.driver.execute_script("arguments[0].click();", login_button)
                print("🔄 در حال ورود... (کلیک JavaScript)")
            except Exception as e1:
                try:
                    # اگر کلیک معمولی کار نکرد، از JavaScript استفاده می‌کنیم
                    self.driver.execute_script("arguments[0].click();", login_button)
                    print("🔄 در حال ورود... (کلیک JavaScript)")
                except Exception as e2:
                    try:
                        # تلاش با اسکرول به element و سپس کلیک
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", login_button)
                        time.sleep(0.3)
                        login_button.click()
                        print("🔄 در حال ورود... (اسکرول + کلیک)")
                    except Exception as e3:
                        try:
                            # تلاش با فشردن Enter روی فیلد رمز عبور
                            password_field.send_keys(Keys.RETURN)
                            print("🔄 در حال ورود... (Enter key)")
                        except Exception as e4:
                            print(f"❌ همه روش‌های کلیک ناموفق: {e4}")
                            return False
            
            # انتظار برای ورود و بررسی موفقیت
            time.sleep(6)
            
            # بررسی‌های مختلف برای تأیید ورود موفق
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            print(f"🔍 URL فعلی: {current_url}")
            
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
                print("❌ ورود ناموفق - اطلاعات ورود اشتباه است یا حساب مسدود شده")
                print("💡 ممکن است نیاز به تأیید دو مرحله‌ای یا حل کپچا باشد")
                return False
            
            if any(success_indicators):
                print("✅ ورود موفقیت‌آمیز بود")
                
                # اگر صفحه challenge است، منتظر می‌مانیم
                if "challenge" in current_url or "two_factor" in current_url:
                    print("⚠️ نیاز به تأیید دو مرحله‌ای - لطفاً دستی تأیید کنید")
                    time.sleep(8)  # زمان بیشتر برای تأیید دستی
                    
                    # بررسی مجدد URL پس از تأیید
                    current_url = self.driver.current_url
                    if "challenge" in current_url or "two_factor" in current_url:
                        print("⚠️ هنوز در صفحه تأیید هستید - ادامه می‌دهیم")
                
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
                print(f"⚠️ وضعیت نامشخص - URL فعلی: {current_url}")
                # اگر در صفحه لاگین نیستیم، احتمالاً ورود موفق بوده
                if "accounts/login" not in current_url:
                    print("✅ ورود احتمالاً موفقیت‌آمیز (خارج از صفحه لاگین)")
                    return True
                    
                # انتظار اضافی برای موارد خاص
                print("⏳ انتظار اضافی برای بررسی وضعیت...")
                time.sleep(2)
                current_url = self.driver.current_url
                if "accounts/login" not in current_url:
                    print("✅ ورود موفقیت‌آمیز (پس از انتظار اضافی)")
                    return True
                    
                return False
                
        except Exception as e:
            print(f"❌ خطا در فرآیند لاگین: {str(e)}")
            return False
    
    def load_post(self, post_url):
        """لود کردن پست اینستاگرام"""
        print(f"📄 لود کردن پست: {post_url}")
        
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
                        print("❌ صفحه در دسترس نیست یا پست وجود ندارد")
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
                        print(f"✅ پست لود شد با سلکتور: {selector_value}")
                        post_loaded = True
                        break
                except:
                    continue
            
            if not post_loaded:
                print("❌ پست لود نشد - تلاش مجدد...")
                # تلاش مجدد با رفرش صفحه
                self.driver.refresh()
                time.sleep(5)
                
                for selector_type, selector_value in post_selectors:
                    try:
                        element = wait.until(EC.presence_of_element_located((selector_type, selector_value)))
                        if element:
                            print(f"✅ پست در تلاش دوم لود شد با سلکتور: {selector_value}")
                            post_loaded = True
                            break
                    except:
                        continue
            
            if not post_loaded:
                print("❌ پست پس از تلاش مجدد نیز لود نشد")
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
                            print(f"✅ بخش کامنت‌ها شناسایی شد")
                            comments_section_found = True
                            break
                    except:
                        continue
                
                if not comments_section_found:
                    print("⚠️ بخش کامنت‌ها شناسایی نشد - ممکن است پست کامنتی نداشته باشد")
                
            except Exception as e:
                print(f"⚠️ خطا در بررسی بخش کامنت‌ها: {e}")
            
            print("✅ پست با موفقیت لود شد")
            return True
            
        except Exception as e:
            print(f"❌ خطا در لود پست: {str(e)}")
            return False
    
    def scroll_comments(self):
        """اسکرول کردن برای لود کامنت‌ها"""
        print(f"📜 شروع اسکرول کامنت‌ها ({SCROLL_COUNT} بار)...")
        
        try:
            # ابتدا کمی منتظر می‌مانیم تا صفحه کاملاً لود شود
            time.sleep(1)
            
            # پیدا کردن بخش کامنت‌ها با سلکتورهای مختلف
            comment_section_selectors = [
                # سلکتورهای CSS بهبود یافته
                "div[role='dialog'] section",
                "article section",
                "main section", 
                "section[style*='overflow']",
                "div[style*='overflow'] section",
                "div[style*='height'] section",
                "section div[style*='overflow']",
                "section",
                # سلکتورهای XPath بهبود یافته
                "//div[@role='dialog']//section",
                "//article//section[last()]",  # آخرین section در article
                "//main//section[last()]",
                "//section[contains(@style, 'overflow')]",
                "//div[contains(@style, 'overflow')]//section",
                "//section[.//div[contains(@aria-label, 'Comment')]]",  # section که شامل کامنت است
                "//section[.//span[contains(text(), 'View all')]]",  # section که شامل "View all" است
                "//div[contains(@style, 'overflow-y')]//section",
                "//div[contains(@style, 'max-height')]//section",
                "//section//div[contains(@style, 'overflow')]",
                "//div[@role='dialog']//div[contains(@style, 'overflow')]",
                "//article//div[contains(@style, 'overflow')]",
                "//div[contains(@style, 'overflow') and .//span[contains(text(), ' ')]]"  # div با overflow که شامل کامنت است
            ]
            
            comment_section = None
            successful_selector = None
            
            for selector in comment_section_selectors:
                try:
                    if selector.startswith('//'):
                        # XPath selector
                        elements = self.driver.find_elements(By.XPATH, selector)
                    else:
                        # CSS selector
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    if elements:
                        # انتخاب آخرین element که معمولاً بخش کامنت‌هاست
                        comment_section = elements[-1]
                        successful_selector = selector
                        print(f"✅ بخش کامنت‌ها پیدا شد با selector: {selector}")
                        break
                except Exception as e:
                    continue
            
            # بررسی اینکه آیا بخش کامنت‌ها قابل اسکرول است
            scrollable_section = None
            if comment_section:
                try:
                    # بررسی اینکه آیا این section قابل اسکرول است
                    scroll_height = self.driver.execute_script("return arguments[0].scrollHeight;", comment_section)
                    client_height = self.driver.execute_script("return arguments[0].clientHeight;", comment_section)
                    
                    if scroll_height > client_height:
                        scrollable_section = comment_section
                        print(f"✅ بخش کامنت‌ها قابل اسکرول است (ارتفاع: {scroll_height}, نمایش: {client_height})")
                    else:
                        print(f"⚠️ بخش کامنت‌ها قابل اسکرول نیست، جستجوی والد...")
                        # جستجو در والدین برای پیدا کردن بخش قابل اسکرول
                        parent = comment_section
                        for _ in range(3):  # بررسی 3 سطح والد
                            try:
                                parent = parent.find_element(By.XPATH, "..")
                                parent_scroll_height = self.driver.execute_script("return arguments[0].scrollHeight;", parent)
                                parent_client_height = self.driver.execute_script("return arguments[0].clientHeight;", parent)
                                
                                if parent_scroll_height > parent_client_height:
                                    scrollable_section = parent
                                    print(f"✅ والد قابل اسکرول پیدا شد (ارتفاع: {parent_scroll_height}, نمایش: {parent_client_height})")
                                    break
                            except:
                                break
                except Exception as e:
                    print(f"⚠️ خطا در بررسی قابلیت اسکرول: {e}")
            
            # اگر بخش قابل اسکرول پیدا نشد، اسکرول عمومی انجام می‌دهیم
            if not scrollable_section:
                print("⚠️ بخش کامنت‌های قابل اسکرول پیدا نشد، اسکرول عمومی انجام می‌شود")
                for i in range(SCROLL_COUNT):
                    # اسکرول عمومی صفحه
                    self.driver.execute_script("window.scrollBy(0, 400);")
                    time.sleep(SCROLL_DELAY)
                    
                    # تلاش برای کلیک روی دکمه‌های "Load more"
                    self._try_click_load_more()
                    
                    print(f"📜 اسکرول عمومی {i+1}/{SCROLL_COUNT}")
                return
            
            # اسکرول در بخش کامنت‌ها
            print(f"🎯 شروع اسکرول در بخش کامنت‌ها...")
            
            for i in range(SCROLL_COUNT):
                try:
                    # اسکرول در بخش کامنت‌ها
                    current_scroll_top = self.driver.execute_script("return arguments[0].scrollTop;", scrollable_section)
                    self.driver.execute_script("arguments[0].scrollTop += 400;", scrollable_section)
                    new_scroll_top = self.driver.execute_script("return arguments[0].scrollTop;", scrollable_section)
                    
                    # بررسی اینکه آیا اسکرول انجام شده
                    if new_scroll_top == current_scroll_top:
                        print(f"⚠️ اسکرول {i+1}: به انتهای محتوا رسیدیم")
                        # تلاش برای کلیک روی دکمه‌های "Load more"
                        if self._try_click_load_more():
                            time.sleep(0.5)  # انتظار برای لود محتوای جدید
                        else:
                            # اگر دکمه‌ای پیدا نشد، اسکرول عمومی انجام می‌دهیم
                            self.driver.execute_script("window.scrollBy(0, 300);")
                    else:
                        print(f"✅ اسکرول {i+1}: از {current_scroll_top} به {new_scroll_top}")
                    
                    # تلاش برای کلیک روی دکمه‌های "Load more"
                    self._try_click_load_more()
                    
                    time.sleep(SCROLL_DELAY)
                    print(f"📜 اسکرول کامنت‌ها {i+1}/{SCROLL_COUNT}")
                    
                except Exception as e:
                    print(f"⚠️ خطا در اسکرول {i+1}: {e}")
                    # در صورت خطا، اسکرول عمومی انجام می‌دهیم
                    self.driver.execute_script("window.scrollBy(0, 300);")
                    time.sleep(SCROLL_DELAY)
            
            print("✅ اسکرول کامنت‌ها تمام شد")
            
        except Exception as e:
            print(f"❌ خطا در اسکرول کامنت‌ها: {e}")
            # در صورت خطای کلی، اسکرول عمومی انجام می‌دهیم
            print("🔄 انجام اسکرول عمومی به دلیل خطا...")
            for i in range(SCROLL_COUNT):
                self.driver.execute_script("window.scrollBy(0, 400);")
                time.sleep(SCROLL_DELAY)
                print(f"📜 اسکرول عمومی (خطا) {i+1}/{SCROLL_COUNT}")
    
    def _try_click_load_more(self):
        """تلاش برای کلیک روی دکمه‌های Load more"""
        load_more_selectors = [
            "//button[contains(text(), 'Load more comments')]",
            "//button[contains(text(), 'View more comments')]", 
            "//button[contains(text(), 'Show more comments')]",
            "//span[contains(text(), 'Load more comments')]",
            "//span[contains(text(), 'View more comments')]",
            "//div[contains(text(), 'Load more comments')]",
            "//button[contains(@aria-label, 'Load more comments')]",
            "//div[@role='button'][contains(text(), 'Load more')]",
            "//button[contains(text(), 'View all')]",
            "//span[contains(text(), 'View all')]"
        ]
        
        for selector in load_more_selectors:
            try:
                load_more_buttons = self.driver.find_elements(By.XPATH, selector)
                for button in load_more_buttons:
                    if button.is_displayed() and button.is_enabled():
                        # اسکرول به element قبل از کلیک
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
                        time.sleep(0.2)
                        button.click()
                        print(f"🔄 کلیک روی دکمه: {selector}")
                        return True
            except Exception as e:
                continue
        
        return False
    
    def extract_comments(self):
        """استخراج کامنت‌ها از صفحه"""
        print("📝 استخراج کامنت‌ها...")
        
        try:
            # انتظار برای لود شدن کامنت‌ها
            print("Waiting for comments to load...")
            
            # انتظار برای عناصر کامنت با WebDriverWait
            wait = WebDriverWait(self.driver, 5)
            
            # سلکتورهای مختلف برای کامنت‌ها - بهبود یافته
            comment_selectors = [
                "//div[@role='button']//span[contains(text(), ' ')]",
                "//article//span[@dir='auto']",
                "//ul//li//span[string-length(text()) > 5]",
                "//div[contains(@class, 'comment')]//span",
                "//span[contains(text(), ' ') and string-length(text()) > 5]",
                "//div//span[string-length(text()) > 10 and contains(text(), ' ')]",
                "//li//div//span[string-length(text()) > 5]",
                "//section//span[string-length(text()) > 10]",
                "//div[@role='dialog']//span[contains(text(), ' ')]",
                "//article//div//span[string-length(text()) > 8]",
                "//span[@dir='auto' and string-length(text()) > 5]",
                "//div[contains(@style, 'overflow')]//span[contains(text(), ' ')]"
            ]
            
            comments = []
            
            for selector in comment_selectors:
                try:
                    print(f"Trying selector: {selector}")
                    comment_elements = self.driver.find_elements(By.XPATH, selector)
                    print(f"Found {len(comment_elements)} elements")
                    
                    if len(comment_elements) > 10:  # اگر کامنت‌های زیادی پیدا شد
                        for element in comment_elements[:100]:  # محدود کردن به 100 کامنت اول
                            try:
                                comment_text = element.text.strip()
                                
                                # فیلتر کامنت‌های مناسب
                                if (comment_text and 
                                    len(comment_text) > 5 and 
                                    not comment_text.startswith('http') and
                                    ' ' in comment_text):
                                    
                                    # جستجو برای نام کاربری
                                    username = "Unknown"
                                    try:
                                        # جستجو در parent elements برای username
                                        parent = element.find_element(By.XPATH, "./ancestor::div[1]")
                                        username_elem = parent.find_element(By.XPATH, ".//a[contains(@href, '/')]")
                                        username = username_elem.text.strip()
                                    except:
                                        try:
                                            # روش دیگر برای پیدا کردن username
                                            username_elem = element.find_element(By.XPATH, "./preceding::a[contains(@href, '/')][1]")
                                            username = username_elem.text.strip()
                                        except:
                                            pass
                                    
                                    # جستجو برای زمان با سلکتورهای مختلف
                                    comment_time = "Unknown"
                                    time_selectors = [
                                        "./ancestor::div[1]//time",
                                        "./ancestor::div[2]//time", 
                                        "./ancestor::div[3]//time",
                                        "./ancestor::li[1]//time",
                                        "./ancestor::article[1]//time",
                                        "./following::time[1]",
                                        "./preceding::time[1]",
                                        "./ancestor::*[1]//time",
                                        ".//time",
                                        "./parent::*//time"
                                    ]
                                    
                                    for time_selector in time_selectors:
                                        try:
                                            time_elem = element.find_element(By.XPATH, time_selector)
                                            comment_time = time_elem.get_attribute('datetime') or time_elem.get_attribute('title') or time_elem.text
                                            if comment_time and comment_time != "Unknown":
                                                break
                                        except:
                                            continue
                                    
                                    comments.append({
                                        'username': username,
                                        'comment': comment_text,
                                        'time': comment_time
                                    })
                                    
                            except Exception as e:
                                continue
                        
                        if comments:
                            break  # اگر کامنت پیدا شد، از حلقه خارج شو
                            
                except Exception as e:
                    print(f"Error with selector {selector}: {e}")
                    continue
            
            # حذف کامنت‌های تکراری
            unique_comments = []
            seen_comments = set()
            
            for comment in comments:
                comment_key = f"{comment['username']}_{comment['comment'][:50]}"
                if comment_key not in seen_comments:
                    seen_comments.add(comment_key)
                    unique_comments.append(comment)
            
            self.comments_data = unique_comments
            print(f"✅ {len(unique_comments)} کامنت استخراج شد")
            
            return len(unique_comments) > 0
            
        except Exception as e:
            print(f"❌ خطا در استخراج کامنت‌ها: {str(e)}")
            return False
    
    def save_to_excel(self, filename=None):
        """ذخیره کامنت‌ها در فایل Excel"""
        if not self.comments_data:
            print("❌ هیچ کامنتی برای ذخیره وجود ندارد")
            return False
        
        try:
            # ایجاد پوشه output اگر وجود ندارد
            os.makedirs('output', exist_ok=True)
            
            # تولید نام فایل
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"output/instagram_comments_{timestamp}.xlsx"
            
            # تبدیل به DataFrame
            df = pd.DataFrame(self.comments_data)
            
            # ذخیره در Excel
            df.to_excel(filename, index=False)
            
            print(f"✅ کامنت‌ها در فایل {filename} ذخیره شدند")
            print(f"📊 تعداد کامنت‌های ذخیره شده: {len(self.comments_data)}")
            
            return True
            
        except Exception as e:
            print(f"❌ خطا در ذخیره فایل Excel: {str(e)}")
            return False
    
    def save_html(self, filename=None):
        """ذخیره HTML صفحه برای بررسی بیشتر"""
        try:
            os.makedirs('output', exist_ok=True)
            
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"output/instagram_post_{timestamp}.html"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            
            print(f"✅ HTML صفحه در {filename} ذخیره شد")
            return True
            
        except Exception as e:
            print(f"❌ خطا در ذخیره HTML: {str(e)}")
            return False
    
    def close(self):
        """بستن WebDriver"""
        if self.driver:
            self.driver.quit()
            print("🔒 WebDriver بسته شد")

def main():
    """تابع اصلی برنامه"""
    print("🚀 شروع استخراج کامنت‌های اینستاگرام")
    print("="*50)
    
    scraper = InstagramScraper()
    
    try:
        # راه‌اندازی WebDriver
        print("🔧 راه‌اندازی درایور...")
        if not scraper.setup_driver():
            print("❌ راه‌اندازی درایور ناموفق")
            return False
        
        # لاگین
        print("🔐 شروع فرآیند لاگین...")
        login_success = scraper.login()
        if not login_success:
            print("❌ لاگین ناموفق - اسکریپت متوقف می‌شود")
            print("💡 لطفاً اطلاعات لاگین را در config.py بررسی کنید")
            return False
        
        print("✅ لاگین موفقیت‌آمیز بود")
        
        # انتظار اضافی پس از لاگین
        print("⏳ انتظار پس از لاگین...")
        time.sleep(3)
        
        # لود پست
        print("📱 شروع لود پست...")
        if not scraper.load_post(POST_URL):
            print("❌ لود پست ناموفق")
            print("💡 لطفاً URL پست را در config.py بررسی کنید")
            return False
        
        print("✅ پست با موفقیت لود شد")
        
        # ذخیره HTML قبل از اسکرول برای بررسی
        print("💾 ذخیره HTML صفحه...")
        scraper.save_html()
        
        # اسکرول کامنت‌ها
        print("📜 شروع اسکرول برای لود کامنت‌ها...")
        scraper.scroll_comments()
        
        # انتظار اضافی پس از اسکرول
        print("⏳ انتظار پس از اسکرول...")
        time.sleep(3)
        
        # استخراج کامنت‌ها
        print("🔍 شروع استخراج کامنت‌ها...")
        if not scraper.extract_comments():
            print("❌ استخراج کامنت‌ها ناموفق")
            print("💡 ممکن است:")
            print("   - پست کامنتی نداشته باشد")
            print("   - کامنت‌ها محدود شده باشند")
            print("   - نیاز به تنظیم بیشتر سلکتورها باشد")
            return False
        
        # ذخیره در Excel
        print("💾 ذخیره کامنت‌ها در فایل اکسل...")
        if not scraper.save_to_excel():
            return False
        
        print("="*50)
        print("✅ فرآیند استخراج کامنت‌ها با موفقیت تکمیل شد")
        
        # نمایش نمونه کامنت‌ها
        if scraper.comments_data:
            print("\n📝 نمونه کامنت‌های استخراج شده:")
            for i, comment in enumerate(scraper.comments_data[:5]):
                print(f"{i+1}. {comment['username']}: {comment['comment'][:50]}...")
                if comment['time']:
                    print(f"   زمان: {comment['time']}")
                print()
        
        return True
        
    except KeyboardInterrupt:
        print("\n⚠️ عملیات توسط کاربر متوقف شد")
        return False
    except Exception as e:
        print(f"❌ خطای کلی: {str(e)}")
        import traceback
        print("📋 جزئیات خطا:")
        traceback.print_exc()
        return False
        
    finally:
        print("🔚 بستن درایور...")
        scraper.close()
        print("✅ عملیات تمام شد")

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)