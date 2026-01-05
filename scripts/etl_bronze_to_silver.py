import pandas as pd
import os
from datetime import datetime

# --- Configuration ---
# Paths are relative to the Airflow container structure
BASE_PATH = "/opt/airflow/data"
BRONZE_PATH = os.path.join(BASE_PATH, "bronze")
SILVER_PATH = os.path.join(BASE_PATH, "silver")

def process_plans():
    """
    Ingest Plans CSV -> Clean -> Save as Parquet
    """
    print("Processing Plans...")
    try:
        df = pd.read_csv(f"{BRONZE_PATH}/plans.csv")
        
        # Transformation: Ensure types
        df['price'] = df['price'].astype(float)
        df['limit'] = df['limit'].astype(int)
        
        # Deduplication (just in case)
        df.drop_duplicates(subset=['plan_id'], inplace=True)
        
        # Save to Silver
        save_path = f"{SILVER_PATH}/plans.parquet"
        df.to_parquet(save_path, index=False)
        print(f"Saved Plans to {save_path}")
    except FileNotFoundError:
        print("Plans CSV not found. Skipping.")

def process_customers():
    """
    Ingest Customers CSV -> Clean -> Save as Parquet
    """
    print("Processing Customers...")
    try:
        df = pd.read_csv(f"{BRONZE_PATH}/customers.csv")
        
        # Transformation: Convert string dates to datetime objects
        df['signup_date'] = pd.to_datetime(df['signup_date'])
        
        # Standardize Country names (Example: 'USA' -> 'United States' if needed)
        # For now, we just ensure no nulls in critical IDs
        df.dropna(subset=['customer_id'], inplace=True)
        
        save_path = f"{SILVER_PATH}/customers.parquet"
        df.to_parquet(save_path, index=False)
        print(f"Saved Customers to {save_path}")
    except FileNotFoundError:
        print("Customers CSV not found. Skipping.")

def process_subscriptions():
    """
    Ingest Subscriptions CSV -> Clean -> Save as Parquet
    """
    print("Processing Subscriptions...")
    try:
        df = pd.read_csv(f"{BRONZE_PATH}/subscriptions.csv")
        
        # Date conversions
        df['start_date'] = pd.to_datetime(df['start_date'])
        df['end_date'] = pd.to_datetime(df['end_date'])
        
        # Logic Check: Ensure Start Date <= End Date
        # If invalid, we filter them out.
        df = df[df['start_date'] <= df['end_date']]
        
        save_path = f"{SILVER_PATH}/subscriptions.parquet"
        df.to_parquet(save_path, index=False)
        print(f"Saved Subscriptions to {save_path}")
    except FileNotFoundError:
        print("Subscriptions CSV not found. Skipping.")

def process_usage():
    """
    Ingest Usage Logs -> Clean -> Save as Parquet
    This is our biggest table (Fact).
    """
    print("Processing Usage Logs...")
    try:
        df = pd.read_csv(f"{BRONZE_PATH}/usage_logs.csv")
        
        # Date conversion
        df['usage_date'] = pd.to_datetime(df['usage_date'])
        
        # Handling Nulls: usage metrics should be 0 if null
        df.fillna({
            'data_used_mb': 0.0,
            'voice_minutes_used': 0,
            'sms_sent': 0
        }, inplace=True)
        
        # Optimization: Sort by date for faster downstream querying
        df.sort_values(by='usage_date', inplace=True)
        
        save_path = f"{SILVER_PATH}/usage_logs.parquet"
        df.to_parquet(save_path, index=False)
        print(f"Saved Usage Logs to {save_path}")
    except FileNotFoundError:
        print("Usage Logs CSV not found. Skipping.")

def main():
    # Ensure Silver directory exists
    os.makedirs(SILVER_PATH, exist_ok=True)
    
    process_plans()
    process_customers()
    process_subscriptions()
    process_usage()

if __name__ == "__main__":
    main()