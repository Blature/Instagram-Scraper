#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import os

def check_latest_excel():
    """بررسی آخرین فایل اکسل تولید شده"""
    
    output_dir = "output"
    if not os.path.exists(output_dir):
        print("❌ پوشه output وجود ندارد")
        return
    
    # پیدا کردن آخرین فایل اکسل
    excel_files = [f for f in os.listdir(output_dir) if f.endswith('.xlsx')]
    if not excel_files:
        print("❌ هیچ فایل اکسلی پیدا نشد")
        return
    
    # مرتب کردن بر اساس زمان تولید
    excel_files.sort(reverse=True)
    latest_file = excel_files[0]
    file_path = os.path.join(output_dir, latest_file)
    
    print(f"📁 بررسی فایل: {latest_file}")
    print(f"📍 مسیر: {file_path}")
    
    try:
        # خواندن فایل اکسل
        df = pd.read_excel(file_path)
        
        print(f"\n📊 اطلاعات کلی:")
        print(f"   تعداد ردیف‌ها: {len(df)}")
        print(f"   تعداد ستون‌ها: {len(df.columns)}")
        print(f"   نام ستون‌ها: {list(df.columns)}")
        
        print(f"\n📋 نمونه داده‌ها (5 ردیف اول):")
        print(df.head().to_string(index=False))
        
        print(f"\n🔍 بررسی ستون زمان:")
        if 'timestamp' in df.columns:
            print(f"   تعداد زمان‌های معتبر: {df['timestamp'].notna().sum()}")
            print(f"   تعداد زمان‌های نامعلوم: {df['timestamp'].isna().sum()}")
            
            # نمونه زمان‌های معتبر
            valid_times = df[df['timestamp'].notna()]['timestamp'].head(3)
            if len(valid_times) > 0:
                print(f"   نمونه زمان‌های معتبر:")
                for i, time in enumerate(valid_times, 1):
                    print(f"     {i}. {time}")
        
        print(f"\n📝 بررسی ستون کامنت:")
        if 'comment' in df.columns:
            print(f"   تعداد کامنت‌های معتبر: {df['comment'].notna().sum()}")
            print(f"   تعداد کامنت‌های خالی: {df['comment'].isna().sum()}")
            
            # نمونه کامنت‌ها
            valid_comments = df[df['comment'].notna()]['comment'].head(3)
            if len(valid_comments) > 0:
                print(f"   نمونه کامنت‌ها:")
                for i, comment in enumerate(valid_comments, 1):
                    comment_text = str(comment)[:100] + "..." if len(str(comment)) > 100 else str(comment)
                    print(f"     {i}. {comment_text}")
        
        print(f"\n✅ بررسی فایل اکسل تکمیل شد")
        
    except Exception as e:
        print(f"❌ خطا در خواندن فایل: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_latest_excel()