# Claims Anomaly & Cost Analysis Dashboard Guide

This guide explains how to present the data from the Healthcare Claims ETL pipeline in your BI tool (Tableau, Power BI, etc.).

## Prerequisites
Run the pipeline scripts in order:
1. `python data_generation_etl.py` (Generates raw data, runs ETL, outputs `transformed_claims_data.csv`)
2. `python anomaly_detection.py` (Runs the ML model and outputs `flagged_claims_dashboard.csv`)
3. `python cost_analysis_regression.py` (Outputs `cost_drivers_analysis.csv`)

## Importing Data into BI Tool
Import `flagged_claims_dashboard.csv` as your primary data source. 
Import `cost_drivers_analysis.csv` as a separate table for your "Cost Drivers Table" visual.

## Recommended Visuals

### 1. KPI Cards
* **Total Adjudicated Amount**: Sum of `billed_amount`
* **Total Anomalous/Flagged Amount**: Sum of `billed_amount` where `is_flagged_anomaly` = 1
* **Anomaly Rate**: Count of claims where `is_flagged_anomaly` = 1 divided by Total Count of claims.

### 2. Scatter Plot: Cost Outliers (The Anomaly Detection Results)
* **X-axis**: `provider_avg_proc_cost` (Average expected cost for this provider)
* **Y-axis**: `billed_amount` (Actual billed amount)
* **Color**: `is_flagged_anomaly` (0 for normal, 1 for anomaly)
* **Detail**: Hovering should show `provider_id` and `procedure_code`.
* *Insight*: This visually highlights where the Scikit-Learn Isolation Forest model flagged claims that deviated heavily from the expected norm.

### 3. Bar Chart: Risk Exposure by Region/Specialty
* **X-axis**: `region` or `specialty`
* **Y-axis**: Sum of `billed_amount`
* **Filter/Color**: Filter strictly for `is_flagged_anomaly` = 1.
* *Insight*: Identifies which geographical region or medical specialty is contributing the most fraudulent / anomalous billing risk.

### 4. Table: Primary Cost Drivers
* Using the `cost_drivers_analysis.csv`, create a table showing the `Feature` and `Coefficient`. 
* *Insight*: Based on the Linear Regression, this shows exactly how much (+ or - $) a specific procedure or region adds to the baseline cost trend.
