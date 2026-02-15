import os
import pandas as pd
from supabase import create_client, Client
from dotenv import load_dotenv, find_dotenv

# 1. SETUP: Find and load the .env file automatically
load_dotenv(find_dotenv())

url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")

if not url or not key:
    print("Error: Could not find SUPABASE_URL or SUPABASE_KEY in .env")
    exit()

supabase: Client = create_client(url, key)

def upload_data():
    # 2. PATH: Locate your local BTC data
    # This assumes your file is named 'BTC_USDT_raw.csv' inside 'data/raw'
    file_path = os.path.join('data', 'raw', 'BTC_USDT_raw.csv')
    
    if not os.path.exists(file_path):
        print(f"File not found at: {file_path}")
        return

    print("--- Reading local Bronze data ---")
    df = pd.read_csv(file_path)
    
    # 3. TRANSFORM: Format for Supabase (Silver Layer)
    # Convert Unix timestamp to ISO format
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms').dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    df['symbol'] = 'BTC/USDT'
    
    # Rename columns to match the Supabase table we created earlier
    df = df.rename(columns={
        'open': 'open_price',
        'high': 'high_price',
        'low': 'low_price',
        'close': 'close_price'
    })

    # 4. UPLOAD: Push to Cloud
    data_dict = df.to_dict(orient='records')
    print(f"--- Uploading {len(data_dict)} rows to Supabase ---")
    
    try:
        # .upsert prevents duplicate rows if you run this twice
        supabase.table("hft_ticks").upsert(data_dict).execute()
        print("Done! Check your Supabase Table Editor now.")
    except Exception as e:
        print(f"Upload failed: {e}")

if __name__ == "__main__":
    upload_data()