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
        print("🚀 راه‌اندازی درایور...")
        driver = setup_driver()
        
        print("🌐 رفتن مستقیماً به صفحه لاگین...")
        driver.get("https://www.instagram.com/accounts/login/")
        
        print("⏳ انتظار برای لود صفحه...")
        time.sleep(2)
        
        print("🔍 پیدا کردن فیلدهای لاگین...")
        wait = WebDriverWait(driver, 8)
        
        # پیدا کردن فیلد نام کاربری
        username_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
        print("✅ فیلد نام کاربری پیدا شد")
        
        # پیدا کردن فیلد رمز عبور
        password_field = driver.find_element(By.NAME, "password")
        print("✅ فیلد رمز عبور پیدا شد")
        
        # تایپ اطلاعات
        print("⌨️ تایپ نام کاربری...")
        human_like_type(username_field, USERNAME)
        time.sleep(0.3)
        
        print("🔐 تایپ رمز عبور...")
        human_like_type(password_field, PASSWORD)
        time.sleep(0.3)
        
        # پیدا کردن و کلیک دکمه ورود
        print("🔍 پیدا کردن دکمه ورود...")
        submit_button = driver.find_element(By.XPATH, "//button[@type='submit']")
        print("✅ دکمه ورود پیدا شد")
        
        print("🔄 کلیک روی دکمه ورود...")
        # استفاده از JavaScript برای کلیک
        driver.execute_script("arguments[0].click();", submit_button)
        
        # انتظار برای پردازش
        print("⏳ انتظار برای پردازش لاگین...")
        time.sleep(3)
        
        # بررسی نتیجه
        current_url = driver.current_url
        print(f"🔍 URL فعلی: {current_url}")
        
        if "accounts/login" not in current_url:
            print("✅ لاگین موفقیت‌آمیز!")
            
            # بررسی صفحات تأیید
            if "challenge" in current_url or "two_factor" in current_url:
                print("⚠️ نیاز به تأیید دو مرحله‌ای")
                print("💡 لطفاً کد تأیید را وارد کنید...")
                time.sleep(10)  # انتظار برای تأیید دستی
                current_url = driver.current_url
                print(f"🔍 URL بعد از تأیید: {current_url}")
            
            # تست رفتن به پست
            print("\n🔗 تست رفتن به پست...")
            test_url = "https://www.instagram.com/p/DMusRt4AklD/"
            driver.get(test_url)
            time.sleep(3)
            
            print(f"🔍 URL پست: {driver.current_url}")
            
            # بررسی وجود کامنت‌ها
            try:
                print("🔍 جستجوی کامنت‌ها...")
                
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
                        print(f"🔍 تست سلکتور {i+1}: {selector[:50]}...")
                        comments = driver.find_elements(By.XPATH, selector)
                        print(f"   پیدا شد: {len(comments)} عنصر")
                        all_comments.extend(comments)
                    except Exception as e:
                        print(f"   خطا: {e}")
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
                
                print(f"\n📝 تعداد کامنت‌های معتبر: {len(valid_comments)}")
                
                if len(valid_comments) > 0:
                    print("\n📋 نمونه کامنت‌ها:")
                    for i, text in enumerate(valid_comments[:10]):
                        print(f"{i+1}. {text[:100]}...")
                    
                    print("\n✅ تست موفقیت‌آمیز! کامنت‌ها قابل دسترسی هستند.")
                    return True
                else:
                    print("⚠️ هیچ کامنت معتبری پیدا نشد")
                    
                    # تست اضافی: ذخیره HTML صفحه
                    with open('page_source.html', 'w', encoding='utf-8') as f:
                        f.write(driver.page_source)
                    print("💾 HTML صفحه در page_source.html ذخیره شد")
                    
            except Exception as e:
                print(f"❌ خطا در پیدا کردن کامنت‌ها: {e}")
                
        else:
            print("❌ لاگین ناموفق")
            
            # بررسی پیام‌های خطا
            try:
                error_elements = driver.find_elements(By.XPATH, "//div[contains(@class, 'error') or contains(text(), 'incorrect') or contains(text(), 'wrong')]")
                for error in error_elements:
                    print(f"⚠️ پیام خطا: {error.text}")
            except:
                pass
                
        print("\n⏳ انتظار 2 ثانیه قبل از بستن...")
        time.sleep(2)
        
    except Exception as e:
        print(f"❌ خطا: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if driver:
            driver.quit()
            print("🔒 مرورگر بسته شد")

if __name__ == "__main__":
    test_direct_login()