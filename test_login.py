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
        print("🌐 Going to Instagram page...")
        driver.get("https://www.instagram.com/accounts/login/")
        
        print("⏳ Waiting 30 seconds for manual login...")
        print(f"📝 Username: {USERNAME}")
        print(f"🔐 Password: {PASSWORD}")
        print("\n🔴 Please log in manually and then press Enter...")
        
        input("\nپس از لاگین موفق، Enter را فشار دهید...")
        
        # بررسی URL فعلی
        current_url = driver.current_url
        print(f"\n🔍 Current URL: {current_url}")
        
        if "accounts/login" not in current_url:
            print("✅ Login successful!")
            
            # تست رفتن به پست
            print("\n🔗 Testing navigation to post...")
            test_url = "https://www.instagram.com/p/DMusRt4AklD/"
            driver.get(test_url)
            time.sleep(5)
            
            print(f"🔍 Post URL: {driver.current_url}")
            
            # بررسی وجود کامنت‌ها
            try:
                comments = driver.find_elements(By.XPATH, "//span[contains(text(), ' ') and string-length(text()) > 5]")
                print(f"📝 Number of comments found: {len(comments)}")
                
                if len(comments) > 0:
                    print("\n📋 Sample comments:")
                    for i, comment in enumerate(comments[:5]):
                        try:
                            text = comment.text.strip()
                            if text and len(text) > 5:
                                print(f"{i+1}. {text[:50]}...")
                        except:
                            continue
                else:
                    print("⚠️ No comments found")
                    
            except Exception as e:
                print(f"❌ Error finding comments: {e}")
                
        else:
            print("❌ Login unsuccessful")
            
        print("\n⏳ Waiting 10 seconds before closing...")
        time.sleep(10)
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        driver.quit()
        print("🔒 Browser closed")

if __name__ == "__main__":
    test_manual_login()