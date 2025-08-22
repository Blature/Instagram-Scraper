#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
from config import USERNAME, PASSWORD

def setup_driver():
    """راه‌اندازی درایور"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # حذف خصوصیت webdriver
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def human_like_type(element, text):
    """تایپ کردن مانند انسان"""
    element.clear()
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(0.01, 0.03))

def test_direct_login():
    """تست لاگین مستقیم"""
    driver = None
    
    try:
        print("🚀 Setting up driver...")
        driver = setup_driver()
        
        print("🌐 Going directly to login page...")
        driver.get("https://www.instagram.com/accounts/login/")
        
        print("⏳ Waiting for page to load...")
        time.sleep(2)
        
        print("🔍 Finding login fields...")
        wait = WebDriverWait(driver, 8)
        
        # پیدا کردن فیلد نام کاربری
        username_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
        print("✅ Username field found")
        
        # پیدا کردن فیلد رمز عبور
        password_field = driver.find_element(By.NAME, "password")
        print("✅ Password field found")
        
        # تایپ اطلاعات
        print("⌨️ Typing username...")
        human_like_type(username_field, USERNAME)
        time.sleep(0.3)
        
        print("🔐 Typing password...")
        human_like_type(password_field, PASSWORD)
        time.sleep(0.3)
        
        # پیدا کردن و کلیک دکمه ورود
        print("🔍 Finding login button...")
        submit_button = driver.find_element(By.XPATH, "//button[@type='submit']")
        print("✅ Login button found")
        
        print("🔄 Clicking login button...")
        # استفاده از JavaScript برای کلیک
        driver.execute_script("arguments[0].click();", submit_button)
        
        # انتظار برای پردازش
        print("⏳ Waiting for login processing...")
        time.sleep(3)
        
        # بررسی نتیجه
        current_url = driver.current_url
        print(f"🔍 Current URL: {current_url}")
        
        if "accounts/login" not in current_url:
            print("✅ Login successful!")
            
            # بررسی صفحات تأیید
            if "challenge" in current_url or "two_factor" in current_url:
                print("⚠️ Two-factor authentication required")
                print("💡 Please enter the verification code...")
                time.sleep(10)  # انتظار برای تأیید دستی
                current_url = driver.current_url
                print(f"🔍 URL after verification: {current_url}")
            
            # تست رفتن به پست
            print("\n🔗 Testing navigation to post...")
            test_url = "https://www.instagram.com/p/DMusRt4AklD/"
            driver.get(test_url)
            time.sleep(3)
            
            print(f"🔍 Post URL: {driver.current_url}")
            
            # بررسی وجود کامنت‌ها
            try:
                print("🔍 Searching for comments...")
                
                # اسکرول کمی پایین برای لود کامنت‌ها
                driver.execute_script("window.scrollTo(0, 800);")
                time.sleep(1)
                
                # چندین سلکتور مختلف برای کامنت‌ها
                comment_selectors = [
                    "//span[contains(@class, '_ap3a')]",
                    "//div[contains(@class, '_a9zs')]//span",
                    "//span[string-length(text()) > 10]",
                    "//div[@role='button']//span",
                    "//article//span[contains(text(), ' ')]"
                ]
                
                all_comments = []
                for i, selector in enumerate(comment_selectors):
                    try:
                        print(f"🔍 Testing selector {i+1}: {selector[:50]}...")
                        comments = driver.find_elements(By.XPATH, selector)
                        print(f"   Found: {len(comments)} elements")
                        all_comments.extend(comments)
                    except Exception as e:
                        print(f"   Error: {e}")
                        continue
                
                # فیلتر کردن کامنت‌های معتبر
                valid_comments = []
                seen_texts = set()
                
                for comment in all_comments:
                    try:
                        text = comment.text.strip()
                        if text and len(text) > 5 and len(text) < 500 and text not in seen_texts:
                            # فیلتر کردن متن‌های غیرمرتبط
                            if not any(word in text.lower() for word in ['follow', 'like', 'share', 'subscribe', 'instagram']):
                                valid_comments.append(text)
                                seen_texts.add(text)
                    except:
                        continue
                
                print(f"\n📝 Valid comments count: {len(valid_comments)}")
                
                if len(valid_comments) > 0:
                    print("\n📋 Sample comments:")
                    for i, text in enumerate(valid_comments[:10]):
                        print(f"{i+1}. {text[:100]}...")
                    
                    print("\n✅ Test successful! Comments are accessible.")
                    return True
                else:
                    print("⚠️ No valid comments found")
                    
                    # تست اضافی: ذخیره HTML صفحه
                    with open('page_source.html', 'w', encoding='utf-8') as f:
                        f.write(driver.page_source)
                    print("💾 Page HTML saved in page_source.html")
                    
            except Exception as e:
                print(f"❌ Error finding comments: {e}")
                
        else:
            print("❌ Login unsuccessful")
            
            # بررسی پیام‌های خطا
            try:
                error_elements = driver.find_elements(By.XPATH, "//div[contains(@class, 'error') or contains(text(), 'incorrect') or contains(text(), 'wrong')]")
                for error in error_elements:
                    print(f"⚠️ Error message: {error.text}")
            except:
                pass
                
        print("\n⏳ Waiting 2 seconds before closing...")
        time.sleep(2)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if driver:
            driver.quit()
            print("🔒 Browser closed")

if __name__ == "__main__":
    test_direct_login()