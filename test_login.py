#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from config import USERNAME, PASSWORD

def test_manual_login():
    """تست لاگین دستی برای بررسی مشکل"""
    
    # تنظیمات Chrome
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # راه‌اندازی درایور
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        print("🌐 رفتن به صفحه اینستاگرام...")
        driver.get("https://www.instagram.com/accounts/login/")
        
        print("⏳ انتظار 30 ثانیه برای لاگین دستی...")
        print(f"📝 نام کاربری: {USERNAME}")
        print(f"🔐 رمز عبور: {PASSWORD}")
        print("\n🔴 لطفاً به صورت دستی لاگین کنید و سپس Enter را فشار دهید...")
        
        input("\nپس از لاگین موفق، Enter را فشار دهید...")
        
        # بررسی URL فعلی
        current_url = driver.current_url
        print(f"\n🔍 URL فعلی: {current_url}")
        
        if "accounts/login" not in current_url:
            print("✅ لاگین موفقیت‌آمیز!")
            
            # تست رفتن به پست
            print("\n🔗 تست رفتن به پست...")
            test_url = "https://www.instagram.com/p/DMusRt4AklD/"
            driver.get(test_url)
            time.sleep(5)
            
            print(f"🔍 URL پست: {driver.current_url}")
            
            # بررسی وجود کامنت‌ها
            try:
                comments = driver.find_elements(By.XPATH, "//span[contains(text(), ' ') and string-length(text()) > 5]")
                print(f"📝 تعداد کامنت‌های پیدا شده: {len(comments)}")
                
                if len(comments) > 0:
                    print("\n📋 نمونه کامنت‌ها:")
                    for i, comment in enumerate(comments[:5]):
                        try:
                            text = comment.text.strip()
                            if text and len(text) > 5:
                                print(f"{i+1}. {text[:50]}...")
                        except:
                            continue
                else:
                    print("⚠️ هیچ کامنتی پیدا نشد")
                    
            except Exception as e:
                print(f"❌ خطا در پیدا کردن کامنت‌ها: {e}")
                
        else:
            print("❌ لاگین ناموفق")
            
        print("\n⏳ انتظار 10 ثانیه قبل از بستن...")
        time.sleep(10)
        
    except Exception as e:
        print(f"❌ خطا: {e}")
    finally:
        driver.quit()
        print("🔒 مرورگر بسته شد")

if __name__ == "__main__":
    test_manual_login()