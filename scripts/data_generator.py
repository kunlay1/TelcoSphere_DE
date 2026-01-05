import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
import os

# Initialize Faker
fake = Faker()
Faker.seed(42)  # Ensures reproducibility (same data every time we run)

# --- Configuration ---
NUM_CUSTOMERS = 5000  # Adjust scale here. 5k customers can generate 100k+ usage logs.
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2024, 12, 31)

def generate_plans():
    """
    Generates a static list of telecom plans (Voice/Data).
    Why: Plans are usually reference data, not random.
    """
    plans = [
        {'plan_id': 'P001', 'plan_name': 'Basic Voice', 'plan_type': 'Voice', 'price': 10, 'limit': 200}, # 200 mins
        {'plan_id': 'P002', 'plan_name': 'Unlimited Voice', 'plan_type': 'Voice', 'price': 25, 'limit': 9999},
        {'plan_id': 'P003', 'plan_name': 'Data Starter', 'plan_type': 'Data', 'price': 15, 'limit': 5},   # 5 GB
        {'plan_id': 'P004', 'plan_name': 'Data Pro', 'plan_type': 'Data', 'price': 40, 'limit': 50},     # 50 GB
    ]
    return pd.DataFrame(plans)

def generate_customers(n):
    """
    Generates customer profiles.
    """
    print(f"Generating {n} customers...")
    customers = []
    for _ in range(n):
        customers.append({
            'customer_id': fake.uuid4(),
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'country': random.choice(['USA', 'Canada', 'UK', 'Nigeria', 'Germany']),
            'signup_date': fake.date_between(start_date=START_DATE, end_date=END_DATE)
        })
    return pd.DataFrame(customers)

def generate_subscriptions(customers_df, plans_df):
    """
    Links Customers to Plans.
    Logic: A customer picks a plan. 
    """
    print("Generating subscriptions...")
    subscriptions = []
    plan_ids = plans_df['plan_id'].tolist()
    
    for _, customer in customers_df.iterrows():
        # Randomly assign 1 or 2 subscriptions per customer
        num_subs = random.choice([1, 1, 1, 2]) 
        
        for _ in range(num_subs):
            start_date = customer['signup_date']
            # Subscription duration is random (1 to 12 months)
            duration_days = random.randint(30, 365)
            end_date = start_date + timedelta(days=duration_days)
            
            # Status logic: If end_date is past today (simulated), it's active.
            status = 'Active' if end_date > END_DATE.date() else 'Inactive'
            
            subscriptions.append({
                'subscription_id': fake.uuid4(),
                'customer_id': customer['customer_id'],
                'plan_id': random.choice(plan_ids),
                'start_date': start_date,
                'end_date': end_date,
                'status': status
            })
    return pd.DataFrame(subscriptions)

def generate_usage(subscriptions_df, plans_df):
    """
    Generates daily usage logs. This is the 'Fact' table source.
    Logic: Iterate through subscriptions and generate daily activity.
    """
    print("Generating usage logs (this may take a moment)...")
    usage_logs = []
    
    # Create a dictionary for fast plan lookup
    plan_lookup = plans_df.set_index('plan_id').to_dict('index')
    
    # We will sample to keep file size manageable for local dev, 
    # but strictly iterating creates the most realistic data.
    # Let's generate usage for a subset of active days to hit 100k+ rows easily.
    
    for _, sub in subscriptions_df.iterrows():
        plan = plan_lookup[sub['plan_id']]
        
        # Determine number of usage days (randomly active 40% of the time)
        curr_date = sub['start_date']
        end_date = min(sub['end_date'], END_DATE.date())
        
        days_active = (end_date - curr_date).days
        
        # Skip if dates are weird
        if days_active <= 0: continue

        for _ in range(min(days_active, 20)): # Limit logs per sub to keep speed up for this script
            log_date = fake.date_between(start_date=curr_date, end_date=end_date)
            
            # Usage varies based on plan type
            data_mb = 0
            voice_min = 0
            sms = 0
            
            if plan['plan_type'] == 'Data':
                data_mb = round(random.uniform(10.0, 500.0), 2) # 10MB to 500MB daily
            else:
                voice_min = random.randint(1, 60)
                sms = random.randint(0, 20)
                
            usage_logs.append({
                'subscription_id': sub['subscription_id'],
                'usage_date': log_date,
                'data_used_mb': data_mb,
                'voice_minutes_used': voice_min,
                'sms_sent': sms,
                'network_type': random.choice(['3G', '4G', '5G'])
            })
            
    return pd.DataFrame(usage_logs)

# --- Execution ---
if __name__ == "__main__":
    # Ensure directories exist
    os.makedirs('data/bronze', exist_ok=True)
    
    # 1. Generate Plans
    df_plans = generate_plans()
    df_plans.to_csv('data/bronze/plans.csv', index=False)
    
    # 2. Generate Customers
    df_customers = generate_customers(NUM_CUSTOMERS)
    df_customers.to_csv('data/bronze/customers.csv', index=False)
    
    # 3. Generate Subscriptions
    df_subs = generate_subscriptions(df_customers, df_plans)
    df_subs.to_csv('data/bronze/subscriptions.csv', index=False)
    
    # 4. Generate Usage
    df_usage = generate_usage(df_subs, df_plans)
    df_usage.to_csv('data/bronze/usage_logs.csv', index=False)
    
    print(f"\nData Generation Complete!")
    print(f"Usage Logs Generated: {len(df_usage)}")
    print(f"Files saved to data/bronze/")