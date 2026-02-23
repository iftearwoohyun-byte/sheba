import os
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

def scrape_hospital_data():
    # এখানে আপনার টার্গেট হাসপাতালের লিঙ্ক
    target_url = "https://www.evercarebd.com/en/chattogram/doctors/all"
    
    # GitHub-এ চালানোর জন্য প্রয়োজনীয় Chrome অপশন
    chrome_options = Options()
    chrome_options.add_argument("--headless") # ব্রাউজার দেখা যাবে না
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")

    # ড্রাইভার সেটআপ
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    
    doctor_data = []

    try:
        print("লিঙ্ক ওপেন করা হচ্ছে...")
        driver.get(target_url)
        time.sleep(20) # পেজ পুরোপুরি লোড হওয়ার জন্য সময়

        # ডাক্তারদের কার্ডগুলো খুঁজে বের করা
        cards = driver.find_elements(By.CLASS_NAME, "doctor-card")
        print(f"মোট {len(cards)} টি কার্ড পাওয়া গেছে।")

        for card in cards:
            try:
                # নাম এবং ডিগ্রি আলাদা করার লজিক
                full_header = card.find_element(By.TAG_NAME, "h3").text.strip()
                
                # যদি কমা (,) থাকে তবে কমার আগের টুকু নাম, পরের টুকু ডিগ্রি
                if ',' in full_header:
                    name = full_header.split(',')[0].strip()
                    degree = full_header.split(',', 1)[1].strip()
                else:
                    name = full_header
                    degree = "N/A"

                # স্পেশালিটি (বিভাগ)
                specialty = card.find_element(By.CLASS_NAME, "designation").text.strip()
                
                # ছবির লিঙ্ক
                try:
                    img_src = card.find_element(By.TAG_NAME, "img").get_attribute("src")
                except:
                    img_src = "https://via.placeholder.com/150"

                doctor_data.append({
                    "Hospital": "Evercare Chattogram",
                    "Name": name,
                    "Degree": degree,
                    "Specialty": specialty,
                    "Image_URL": img_src,
                    "Phone": "10663",
                    "Last_Updated": time.strftime("%Y-%m-%d")
                })
            except Exception as e:
                continue

    except Exception as e:
        print(f"কোড রান করতে সমস্যা হয়েছে: {e}")
    finally:
        driver.quit()

    return doctor_data

# ডাটা সেভ করা
if __name__ == "__main__":
    final_data = scrape_hospital_data()
    if final_data:
        df = pd.DataFrame(final_data)
        # ডাটা ক্লিনআপ: ডুপ্লিকেট নাম বাদ দেওয়া
        df.drop_duplicates(subset=['Name'], keep='first', inplace=True)
        df.to_csv("daily_doctors_list.csv", index=False, encoding='utf-8-sig')
        print(f"সফল! {len(df)} জন ডাক্তারের ডাটা daily_doctors_list.csv ফাইলে সেভ হয়েছে।")
    else:
        print("দুঃখিত, কোনো ডাটা সংগ্রহ করা সম্ভব হয়নি।")
