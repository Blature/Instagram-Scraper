#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import os

def check_latest_excel():
    """بررسی آخرین فایل اکسل تولید شده"""
    
    output_dir = "output"
    if not os.path.exists(output_dir):
        print("❌ Output folder does not exist")
        return
    
    # پیدا کردن آخرین فایل اکسل
    excel_files = [f for f in os.listdir(output_dir) if f.endswith('.xlsx')]
    if not excel_files:
        print("❌ No Excel files found")
        return
    
    # مرتب کردن بر اساس زمان تولید
    excel_files.sort(reverse=True)
    latest_file = excel_files[0]
    file_path = os.path.join(output_dir, latest_file)
    
    print(f"📁 Checking file: {latest_file}")
    print(f"📍 Path: {file_path}")
    
    try:
        # خواندن فایل اکسل
        df = pd.read_excel(file_path)
        
        print(f"\n📊 General information:")
        print(f"   Number of rows: {len(df)}")
        print(f"   Number of columns: {len(df.columns)}")
        print(f"   Column names: {list(df.columns)}")
        
        print(f"\n📋 Sample data (first 5 rows):")
        print(df.head().to_string(index=False))
        
        print(f"\n🔍 Timestamp column check:")
        if 'timestamp' in df.columns:
            print(f"   Valid timestamps count: {df['timestamp'].notna().sum()}")
            print(f"   Unknown timestamps count: {df['timestamp'].isna().sum()}")
            
            # نمونه زمان‌های معتبر
            valid_times = df[df['timestamp'].notna()]['timestamp'].head(3)
            if len(valid_times) > 0:
                print(f"   Sample valid timestamps:")
                for i, time in enumerate(valid_times, 1):
                    print(f"     {i}. {time}")
        
        print(f"\n📝 Comment column check:")
        if 'comment' in df.columns:
            print(f"   Valid comments count: {df['comment'].notna().sum()}")
            print(f"   Empty comments count: {df['comment'].isna().sum()}")
            
            # نمونه کامنت‌ها
            valid_comments = df[df['comment'].notna()]['comment'].head(3)
            if len(valid_comments) > 0:
                print(f"   Sample comments:")
                for i, comment in enumerate(valid_comments, 1):
                    comment_text = str(comment)[:100] + "..." if len(str(comment)) > 100 else str(comment)
                    print(f"     {i}. {comment_text}")
        
        print(f"\n✅ Excel file check completed")
        
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_latest_excel()