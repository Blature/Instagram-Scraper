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
            time.sleep(WAIT_TIME)
            
            # پیدا کردن فیلدهای لاگین
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "username"))
            )
            password_field = self.driver.find_element(By.NAME, "password")
            
            # وارد کردن اطلاعات لاگین
            username_field.clear()
            username_field.send_keys(USERNAME)
            time.sleep(1)
            
            password_field.clear()
            password_field.send_keys(PASSWORD)
            time.sleep(1)
            
            # کلیک روی دکمه لاگین
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            # انتظار برای لاگین
            time.sleep(5)
            
            # بررسی موفقیت لاگین
            if "instagram.com/accounts/login" not in self.driver.current_url:
                print("✅ لاگین موفقیت‌آمیز بود")
                
                # رد کردن پیام‌های اضافی (اگر وجود داشته باشد)
                try:
                    # "Save Your Login Info" را رد کن
                    not_now_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
                    )
                    not_now_button.click()
                    time.sleep(2)
                except:
                    pass
                
                try:
                    # "Turn on Notifications" را رد کن
                    not_now_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
                    )
                    not_now_button.click()
                    time.sleep(2)
                except:
                    pass
                
                return True
            else:
                print("❌ لاگین ناموفق - ممکن است نیاز به تأیید دو مرحله‌ای باشد")
                return False
                
        except Exception as e:
            print(f"❌ خطا در فرآیند لاگین: {str(e)}")
            return False
    
    def load_post(self, post_url):
        """لود کردن پست اینستاگرام"""
        print(f"📄 لود کردن پست: {post_url}")
        
        try:
            self.driver.get(post_url)
            time.sleep(WAIT_TIME)
            
            # بررسی لود شدن پست با چندین روش
            selectors_to_try = [
                (By.TAG_NAME, "article"),
                (By.CSS_SELECTOR, "main"),
                (By.CSS_SELECTOR, "section"),
                (By.XPATH, "//div[@role='main']"),
                (By.XPATH, "//main")
            ]
            
            element_found = False
            for by, selector in selectors_to_try:
                try:
                    WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((by, selector))
                    )
                    element_found = True
                    print(f"✅ پست با selector {selector} لود شد")
                    break
                except:
                    continue
            
            if not element_found:
                print("⚠️ عنصر مشخصی پیدا نشد، ولی ادامه می‌دهیم")
            
            # انتظار اضافی برای لود کامل
            time.sleep(3)
            
            # بررسی اینکه آیا صفحه خطا نیست
            if "Sorry, this page isn't available" in self.driver.page_source:
                print("❌ صفحه در دسترس نیست")
                return False
            
            print("✅ پست با موفقیت لود شد")
            return True
            
        except Exception as e:
            print(f"❌ خطا در لود پست: {str(e)}")
            return False
    
    def scroll_comments(self):
        """اسکرول کردن بخش کامنت‌ها برای لود کامنت‌های بیشتر"""
        print(f"🔄 شروع اسکرول کامنت‌ها ({SCROLL_COUNT} بار)...")
        
        try:
            # چندین selector مختلف برای پیدا کردن بخش کامنت‌ها
            comment_selectors = [
                # CSS Selectors
                "#mount_0_0_CW > div > div > div.x9f619.x1n2onr6.x1ja2u2z > div > div > div.x78zum5.xdt5ytf.x1t2pt76.x1n2onr6.x1ja2u2z.x10cihs4 > div.html-div.xdj266r.x14z9mp.xat24cr.x1lziwak.xexx8yu.xyri2b.x18d9i69.x1c1uobl.x9f619.x1f5funs.xvbhtw8.x78zum5.x15mokao.x1ga7v0g.x16uus16.xbiv7yw.x1uhb9sk.x1plvlek.xryxfnj.x1c4vz4f.x2lah0s.x1q0g3np.xqjyukv.x1qjc9v5.x1oa3qoh.x1qughib > div.xvc5jky.xh8yej3.x10o80wk.x14k21rp.x17snn68.x6osk4m.x1porb0y.x8vgawa > section > main > div > div.x6s0dn4.x78zum5.xdt5ytf.xdj266r.x11t971q.xat24cr.xvc5jky.x1n2onr6.xh8yej3 > div > div.x4h1yfo > div > div.x5yr21d.xw2csxc.x1odjw0f.x1n2onr6",
                "article div[style*='overflow']",
                "section main article",
                "div[data-testid='comments']",
                "div[role='button'] span"
            ]
            
            # XPath Selectors
            xpath_selectors = [
                "//*[@id='mount_0_0_CW']/div/div/div[2]/div/div/div[1]/div[1]/div[1]/section/main/div/div[1]/div/div[2]/div/div[2]",
                "//div[contains(@class, 'comments')]",
                "//section//main//article",
                "//div[@role='button']//span"
            ]
            
            comments_section = None
            
            # تلاش با CSS Selectors
            for selector in comment_selectors:
                try:
                    comments_section = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"✅ بخش کامنت‌ها با CSS selector پیدا شد")
                    break
                except:
                    continue
            
            # اگر با CSS پیدا نشد، تلاش با XPath
            if not comments_section:
                for xpath in xpath_selectors:
                    try:
                        comments_section = self.driver.find_element(By.XPATH, xpath)
                        print(f"✅ بخش کامنت‌ها با XPath پیدا شد")
                        break
                    except:
                        continue
            
            if not comments_section:
                print("⚠️ بخش کامنت‌ها پیدا نشد، از اسکرول عمومی استفاده می‌شود")
            
            # اسکرول کردن
            for i in range(SCROLL_COUNT):
                try:
                    if comments_section:
                        # اسکرول در بخش کامنت‌ها
                        self.driver.execute_script(
                            "arguments[0].scrollTop = arguments[0].scrollHeight;", 
                            comments_section
                        )
                        print(f"🔄 اسکرول کانتینر {i+1}/{SCROLL_COUNT}")
                    else:
                        # اسکرول عمومی صفحه
                        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                        print(f"🔄 اسکرول عمومی {i+1}/{SCROLL_COUNT}")
                    
                    time.sleep(SCROLL_DELAY)
                    
                    # تلاش برای کلیک روی دکمه "Load more comments"
                    try:
                        load_more_selectors = [
                            "//button[contains(@aria-label, 'Load more')]",
                            "//button[contains(text(), 'Load more')]",
                            "//button[contains(@aria-label, 'more comment')]",
                            "//span[contains(text(), 'Load more')]",
                            "//div[@role='button' and contains(text(), 'more')]"
                        ]
                        
                        for selector in load_more_selectors:
                            buttons = self.driver.find_elements(By.XPATH, selector)
                            for button in buttons:
                                if button.is_displayed() and button.is_enabled():
                                    self.driver.execute_script("arguments[0].click();", button)
                                    print("🔄 دکمه Load More کلیک شد")
                                    time.sleep(2)
                                    break
                    except:
                        pass
                    
                except Exception as e:
                    print(f"⚠️ خطا در اسکرول {i+1}: {str(e)}")
                    continue
            
            print("✅ اسکرول کامنت‌ها تکمیل شد")
            return True
            
        except Exception as e:
            print(f"❌ خطا در اسکرول کامنت‌ها: {str(e)}")
            return False
    
    def extract_comments(self):
        """استخراج کامنت‌ها از صفحه"""
        print("📝 استخراج کامنت‌ها...")
        
        try:
            # انتظار برای لود شدن کامنت‌ها
            print("Waiting for comments to load...")
            
            # انتظار برای عناصر کامنت با WebDriverWait
            wait = WebDriverWait(self.driver, 10)
            
            # سلکتورهای مختلف برای کامنت‌ها
            comment_selectors = [
                "//div[@role='button']//span[contains(text(), ' ')]",
                "//article//span[@dir='auto']",
                "//ul//li//span[string-length(text()) > 5]",
                "//div[contains(@class, 'comment')]//span",
                "//span[contains(text(), ' ') and string-length(text()) > 5]"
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
                                    
                                    # جستجو برای زمان
                                    comment_time = "Unknown"
                                    try:
                                        time_elem = element.find_element(By.XPATH, "./ancestor::div[1]//time")
                                        comment_time = time_elem.get_attribute('datetime') or time_elem.text
                                    except:
                                        pass
                                    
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
            df.to_excel(filename, index=False, encoding='utf-8')
            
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
        if not scraper.setup_driver():
            return False
        
        # لاگین
        if not scraper.login():
            print("❌ لاگین ناموفق - ادامه بدون لاگین")
            # ادامه بدون لاگین برای پست‌های عمومی
        
        # لود پست
        if not scraper.load_post(POST_URL):
            return False
        
        # اسکرول کامنت‌ها
        if not scraper.scroll_comments():
            print("⚠️ اسکرول ناموفق - ادامه با کامنت‌های موجود")
        
        # ذخیره HTML برای بررسی
        scraper.save_html()
        
        # استخراج کامنت‌ها
        if not scraper.extract_comments():
            print("❌ استخراج کامنت‌ها ناموفق")
            return False
        
        # ذخیره در Excel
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
        
    except Exception as e:
        print(f"❌ خطای کلی: {str(e)}")
        return False
        
    finally:
        scraper.close()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)