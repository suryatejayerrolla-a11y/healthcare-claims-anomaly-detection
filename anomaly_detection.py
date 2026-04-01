import pandas as pd
from sklearn.ensemble import IsolationForest
import sqlite3

def detect_anomalies(db_path="snowflake_mock.db"):
    print("Connecting to Data Warehouse to fetch transformed claims...")
    conn = sqlite3.connect(db_path)
    df = pd.read_sql('SELECT * FROM transformed_claims_data', conn)
    conn.close()
    
    print("Data loaded. Initializing Anomaly Detection Model (Isolation Forest)...")
    
    # Features to use for anomaly detection
    features = ['billed_amount', 'cost_ratio_to_avg']
    
    # Using Isolation Forest to find outliers representing processing errors/fraud
    model = IsolationForest(contamination=0.04, random_state=42) # Expecting ~4% anomalies
    
    df['anomaly_score'] = model.fit_predict(df[features])
    
    # IsolationForest outputs -1 for anomalies and 1 for normal
    df['is_flagged_anomaly'] = df['anomaly_score'].apply(lambda x: 1 if x == -1 else 0)
    
    # Let's see how well we did against the synthetic labels
    from sklearn.metrics import classification_report
    print("\nAnomaly Detection Results (against known synthetic fraud labels):")
    print(classification_report(df['is_synthetic_anomaly'], df['is_flagged_anomaly']))
    
    # Save the flagged data for the dashboard
    output_file = 'flagged_claims_dashboard.csv'
    df.to_csv(output_file, index=False)
    print(f"\nAnomaly detection complete. Flagged claims exported to '{output_file}'.")
    
if __name__ == "__main__":
    detect_anomalies()
