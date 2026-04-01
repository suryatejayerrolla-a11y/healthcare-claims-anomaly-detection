# Healthcare Claims Anomaly Detection and Cost Analysis Pipeline

This project implements an end-to-end Python pipeline to ingest healthcare claims, run ETL transforms mimicking a Data Warehouse methodology, detect anomalous billing patterns utilizing unsupervised machine learning, and execute linear regression to isolate significant cost drivers. 

## Pipeline Architecture
1. **Mock S3 / Data Ingestion**: Synthesizes 20,000 highly realistic medical claims and providers, saving them as CSV objects in an S3-like structure. 
2. **ETL Process (`data_generation_etl.py`)**: Joins and cleans the raw data, engineers baseline statistical features, and loads it into a Data Warehouse (simulated here with SQLite `snowflake_mock.db`).
3. **Anomaly Detection (`anomaly_detection.py`)**: Connects to the warehouse and utilizes an `IsolationForest` (Scikit-Learn) to autonomously flag irregular adjudication patterns (potential processing errors or fraud) based on multivariable deviation.
4. **Cost Driven Regression (`cost_analysis_regression.py`)**: Utilizes `LinearRegression` on standard baseline claims to isolate explicit risk exposure levels and identify the primary cost drivers.
5. **Dashboard Reporting**: Outputs `.csv` extracts to power BI dashboards tracking financial anomalies.

## Setup and Execution

### 1. Install Requirements
```bash
pip install -r requirements.txt
```

### 2. Run Data Engineering ETL
This script mocks the AWS/Snowflake infrastructure by generating the data and conducting the ETL into `snowflake_mock.db`.
```bash
python data_generation_etl.py
```

### 3. Run Advanced Anomaly Detection
Detect irregular claims utilizing Unsupervised Machine Learning.
```bash
python anomaly_detection.py
```

### 4. Run Risk Exposure Regression
Perform regression analysis to evaluate cost trends.
```bash
python cost_analysis_regression.py
```

### 5. Present Results
Follow `Dashboard_Guide.md` instructions to implement the visual reporting layer.
