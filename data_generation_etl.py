import sqlite3
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# Create mock data directory
os.makedirs("mock_s3_raw_data", exist_ok=True)

def generate_mock_data():
    print("Generating raw claims and provider data (mocking S3 extraction)...")
    np.random.seed(42)
    random.seed(42)
    
    # Providers
    providers = []
    specialties = ['Cardiology', 'Orthopedics', 'Internal Medicine', 'Surgery', 'Family Practice']
    for i in range(1, 101):
        providers.append({
            'provider_id': f'PRV{i:04d}',
            'specialty': random.choice(specialties),
            'region': random.choice(['North', 'South', 'East', 'West']),
            'quality_score': np.random.normal(85, 10)
        })
    df_providers = pd.DataFrame(providers)
    df_providers.to_csv("mock_s3_raw_data/providers.csv", index=False)

    # Claims
    claims = []
    procedures = ['P01', 'P02', 'P03', 'P04', 'P05']
    diagnoses = ['D01', 'D02', 'D03', 'D04', 'D05']
    
    start_date = datetime.now() - timedelta(days=365)
    
    for i in range(1, 20001):
        provider = random.choice(providers)
        procedure = random.choice(procedures)
        diagnosis = random.choice(diagnoses)
        
        # Base cost logic dependent on procedure
        base_costs = {'P01': 150, 'P02': 500, 'P03': 1200, 'P04': 3500, 'P05': 8000}
        billed_amount = base_costs[procedure] * np.random.normal(1.0, 0.1)
        
        # Introduce some anomalies (fraudulent/irregular billing)
        is_anomalous = random.random() < 0.03 # 3% anomaly rate
        if is_anomalous:
            billed_amount *= random.uniform(3.0, 8.0) # Significantly overbilled
            
        service_date = start_date + timedelta(days=random.randint(0, 365))
        
        claims.append({
            'claim_id': f'CLM{i:06d}',
            'provider_id': provider['provider_id'],
            'patient_id': f'PAT{random.randint(1, 5000):04d}',
            'service_date': service_date.strftime('%Y-%m-%d'),
            'procedure_code': procedure,
            'diagnosis_code': diagnosis,
            'billed_amount': round(billed_amount, 2),
            'is_synthetic_anomaly': int(is_anomalous) # true labels for our evaluation
        })
    
    df_claims = pd.DataFrame(claims)
    df_claims.to_csv("mock_s3_raw_data/claims.csv", index=False)
    print("Raw data generated successfully.\n")

def run_etl_pipeline(db_path="snowflake_mock.db"):
    print("Starting ETL Pipeline...")
    print("1. Extracting data from Mock S3...")
    df_claims = pd.read_csv("mock_s3_raw_data/claims.csv")
    df_providers = pd.read_csv("mock_s3_raw_data/providers.csv")
    
    print("2. Transforming Data (Joining, Cleaning, Feature Engineering)...")
    # Join claims with providers
    df_merged = df_claims.merge(df_providers, on='provider_id', how='left')
    
    # Feature Engineering for Anomaly detection
    # Calculate provider average billing for this procedure
    provider_proc_avg = df_merged.groupby(['provider_id', 'procedure_code'])['billed_amount'].transform('mean')
    df_merged['provider_avg_proc_cost'] = provider_proc_avg
    df_merged['cost_ratio_to_avg'] = df_merged['billed_amount'] / df_merged['provider_avg_proc_cost']
    
    print("3. Loading Data into Mock Data Warehouse (SQLite representing Snowflake)...")
    conn = sqlite3.connect(db_path)
    df_merged.to_sql('transformed_claims_data', conn, if_exists='replace', index=False)
    conn.close()
    
    # Also save as CSV for easy access by other scripts
    df_merged.to_csv('transformed_claims_data.csv', index=False)
    print("ETL Pipeline completed. Data loaded successfully.\n")

if __name__ == "__main__":
    generate_mock_data()
    run_etl_pipeline()
