import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import root_mean_squared_error, r2_score

def run_regression_analysis():
    print("Loading data for Cost Trend Regression Analysis...")
    df = pd.read_csv('transformed_claims_data.csv')
    
    # Convert dates to numerical formats for regression
    df['service_date'] = pd.to_datetime(df['service_date'])
    df['month'] = df['service_date'].dt.month
    df['day_of_year'] = df['service_date'].dt.dayofyear
    
    # Prepare features for predicting cost risk exposure
    # We will use one-hot encoding for categorical variables
    df_encoded = pd.get_dummies(df, columns=['procedure_code', 'diagnosis_code', 'specialty', 'region'], drop_first=True)
    
    # Target variable: billed_amount
    # Exclude anomalous claims from baseline trend calculation to avoid heavy skew
    df_clean = df_encoded[df_encoded['is_synthetic_anomaly'] == 0]
    
    features = [col for col in df_clean.columns if col.startswith(('procedure_code_', 'diagnosis_code_', 'specialty_', 'region_'))] + ['day_of_year', 'quality_score']
    
    X = df_clean[features]
    y = df_clean['billed_amount']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Regression Model to evaluate cost trends by procedure, diagnosis, and region...")
    model = LinearRegression()
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    
    rmse = root_mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print("\nRegression Model Performance Baseline:")
    print(f"RMSE: ${rmse:.2f}")
    print(f"R-squared: {r2:.4f}")
    
    # Analyze the most significant cost drivers (Coefficients)
    coefficients = pd.DataFrame({'Feature': X.columns, 'Coefficient': model.coef_})
    coefficients['Absolute_Coef'] = coefficients['Coefficient'].abs()
    coefficients = coefficients.sort_values(by='Absolute_Coef', ascending=False)
    
    print("\nTop 5 Cost Drivers (Regression Coefficients):")
    print(coefficients.head(5)[['Feature', 'Coefficient']])
    
    # Save the coefficients for reporting
    coefficients.to_csv('cost_drivers_analysis.csv', index=False)
    print("\nCost driver regression analysis saved to 'cost_drivers_analysis.csv'")

if __name__ == "__main__":
    run_regression_analysis()
