import os
import pandas as pd
from supabase import create_client, Client
from dotenv import load_dotenv, find_dotenv

# 1. LOAD CONFIGURATION
# find_dotenv() searches up the folder tree to find the .env file.
# This ensures the script works even if run from inside the 'scripts' folder.
load_dotenv(find_dotenv())

url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")

# Check if keys are missing before starting
if not url or not key:
    raise ValueError("Error: SUPABASE_URL or SUPABASE_KEY not found in .env file.")

# Initialize the Supabase Client
supabase: Client = create_client(url, key)

def upload_silver_data():
    # 2. DATA EXTRACTION (Bronze Layer)
    # Using a relative path that works if you run from the project root
    file_path = os.path.join('data', 'raw', 'BTC_USDT_raw.csv')
    
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}. Please run ingest_data.py first!")
        return

    print("--- Reading raw data from CSV ---")
    df = pd.read_csv(file_path)
    
    # 3. DATA TRANSFORMATION (Silver Layer Logic)
    # Industry Practice: Standardizing timestamps and column names
    print("--- Transforming data for the Cloud Warehouse ---")
    
    # Convert Unix timestamp (milliseconds) to ISO format for PostgreSQL
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms').dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    
    # Add metadata
    df['symbol'] = 'BTC/USDT'
    
    # Rename columns to match our SQL Schema in Supabase
    df = df.rename(columns={
        'open': 'open_price',
        'high': 'high_price',
        'low': 'low_price',
        'close': 'close_price'
    })

    # 4. DATA LOADING (Upsert)
    # Convert DataFrame to a list of dictionaries (JSON format)
    data_to_insert = df.to_dict(orient='records')
    
    print(f"--- Uploading {len(data_to_insert)} rows to Supabase ---")
    try:
        # .upsert() is used to avoid duplicate rows if the script is run twice
        response = supabase.table("hft_ticks").upsert(data_to_insert).execute()
        print("Successfully uploaded data to the 'hft_ticks' table!")
    except Exception as e:
        print(f"An error occurred during upload: {e}")

if __name__ == "__main__":
    upload_silver_data()