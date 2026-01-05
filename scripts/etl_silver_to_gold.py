import pandas as pd
import os
from sqlalchemy import create_engine, text
from datetime import datetime, timedelta

# --- Configuration ---
# Internal Docker path for Airflow
BASE_PATH = "/opt/airflow/data/silver"

# Database Connection String (Internal Docker Network)
# Format: postgresql+psycopg2://user:password@host:port/dbname
DB_URI = "postgresql+psycopg2://airflow:airflow@postgres:5432/airflow"

def get_db_engine():
    return create_engine(DB_URI)

def truncate_table(engine, table_name):
    """
    Safely clears a table instead of dropping it.
    Uses engine.begin() for automatic transaction management.
    """
    print(f"Truncating {table_name}...")
    # usage of engine.begin() automatically commits on success
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE gold.{table_name} CASCADE;"))

def load_dim_date(engine):
    """
    Generates and loads the Date Dimension.
    """
    print("Generating & Loading Dim Date...")
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)
    
    dates = []
    curr = start_date
    while curr <= end_date:
        dates.append({
            'date_key': curr.date(),
            'year': curr.year,
            'month': curr.month,
            'day': curr.day,
            'quarter': (curr.month - 1) // 3 + 1,
            'week_of_year': curr.isocalendar()[1],
            'is_weekend': curr.weekday() >= 5
        })
        curr += timedelta(days=1)
        
    df = pd.DataFrame(dates)
    
    # Load to Postgres
    df.to_sql('dim_date', engine, schema='gold', if_exists='append', index=False)
    print("Dim Date Loaded.")

def load_dim_plans(engine):
    print("Loading Dim Plans...")
    df = pd.read_parquet(f"{BASE_PATH}/plans.parquet")
    
    df = df.rename(columns={
        'price': 'plan_monthly_price',
        'limit': 'plan_limit'
    })
    
    df.to_sql('dim_plans', engine, schema='gold', if_exists='append', index=False)
    print("Dim Plans Loaded.")

def load_dim_customers(engine):
    print("Loading Dim Customers...")
    df = pd.read_parquet(f"{BASE_PATH}/customers.parquet")
    df.to_sql('dim_customers', engine, schema='gold', if_exists='append', index=False)
    print("Dim Customers Loaded.")

def load_dim_subscriptions(engine):
    print("Loading Dim Subscriptions...")
    df = pd.read_parquet(f"{BASE_PATH}/subscriptions.parquet")
    df.to_sql('dim_subscriptions', engine, schema='gold', if_exists='append', index=False)
    print("Dim Subscriptions Loaded.")

def load_fact_usage(engine):
    """
    Enrich and Load Fact Table.
    """
    print("Loading Fact Daily Usage...")
    
    df_usage = pd.read_parquet(f"{BASE_PATH}/usage_logs.parquet")
    df_subs = pd.read_parquet(f"{BASE_PATH}/subscriptions.parquet")
    df_plans = pd.read_parquet(f"{BASE_PATH}/plans.parquet")
    
    # 1. Join Usage -> Subscriptions
    df_merged = df_usage.merge(
        df_subs[['subscription_id', 'customer_id', 'plan_id']], 
        on='subscription_id', 
        how='left'
    )
    
    # 2. Join -> Plans to get Price
    df_merged = df_merged.merge(
        df_plans[['plan_id', 'price']], 
        on='plan_id', 
        how='left'
    )
    
    # 3. Rename columns
    df_merged.rename(columns={'usage_date': 'date_key'}, inplace=True)
    
    # 4. Calculate Daily Revenue
    df_merged['revenue_cost'] = round(df_merged['price'] / 30, 2)
    
    # 5. Select target columns
    target_cols = [
        'subscription_id', 'customer_id', 'plan_id', 'date_key',
        'data_used_mb', 'voice_minutes_used', 'sms_sent', 'revenue_cost'
    ]
    
    # Ensure no NaN values in Foreign Keys (integrity check)
    df_final = df_merged[target_cols].dropna(subset=['subscription_id', 'customer_id', 'plan_id'])
    
    df_final.to_sql('fact_daily_usage', engine, schema='gold', if_exists='append', index=False, chunksize=1000)
    print("Fact Usage Loaded.")

def main():
    engine = get_db_engine()
    
    # TRUNCATE ORDER MATTERS due to Foreign Keys!
    truncate_table(engine, 'fact_daily_usage')
    truncate_table(engine, 'dim_subscriptions')
    truncate_table(engine, 'dim_customers')
    truncate_table(engine, 'dim_plans')
    truncate_table(engine, 'dim_date')
    
    # Load Dimensions
    load_dim_date(engine)
    load_dim_plans(engine)
    load_dim_customers(engine)
    load_dim_subscriptions(engine)
    
    # Load Facts
    load_fact_usage(engine)

if __name__ == "__main__":
    main()