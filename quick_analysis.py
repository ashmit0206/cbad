import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

plt.style.use('default')
sns.set_palette("husl")

def main():
    print("=== ANZ Transaction Data Analysis ===\n")

    print("Loading data...")
    df = pd.read_csv('data/anz.csv')
    
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")

    print("\n=== Basic Information ===")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Total transactions: {len(df):,}")
    print(f"Total amount: ${df['amount'].sum():,.2f} AUD")
    print(f"Average transaction: ${df['amount'].mean():.2f} AUD")

    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.month
    df['year'] = df['date'].dt.year
    df['day_of_week'] = df['date'].dt.day_name()

    print("\n=== State-wise Spending ===")
    state_spend = df.groupby('merchant_state')['amount'].agg(['sum', 'count', 'mean']).round(2)
    state_spend.columns = ['Total_Spend', 'Transaction_Count', 'Avg_Transaction']
    state_spend = state_spend.sort_values('Total_Spend', ascending=False)
    print(state_spend)

    print("\n=== Age Group Analysis ===")
    df['age_group'] = pd.cut(df['age'], bins=[0, 25, 35, 45, 55, 100], 
                             labels=['18-25', '26-35', '36-45', '46-55', '55+'])
    age_spend = df.groupby('age_group')['amount'].agg(['sum', 'count', 'mean']).round(2)
    age_spend.columns = ['Total_Spend', 'Transaction_Count', 'Avg_Transaction']
    print(age_spend)

    print("\n=== Customer Segmentation ===")
    customer_spend = df.groupby('customer_id')['amount'].agg(['sum', 'count', 'mean']).round(2)
    customer_spend.columns = ['Total_Spend', 'Transaction_Count', 'Avg_Transaction']

    customer_spend['segment'] = pd.cut(customer_spend['Total_Spend'], 
                                      bins=[0, 1000, 5000, 10000, float('inf')],
                                      labels=['Low', 'Medium', 'High', 'Premium'])
    
    segment_summary = customer_spend.groupby('segment').agg({
        'Total_Spend': ['count', 'mean'],
        'Transaction_Count': 'mean',
        'Avg_Transaction': 'mean'
    }).round(2)
    
    print("Customer segments by spending:")
    print(segment_summary)
 
    print("\n=== Saving Cleaned Data ===")
    df.to_csv('data/anz_cleaned.csv', index=False)
    print("Cleaned data saved to 'data/anz_cleaned.csv'")

    print("\n=== Dashboard Summary ===")
    print("Key KPIs for Dashboard:")
    print(f"1. Total Transactions: {len(df):,}")
    print(f"2. Total Amount: ${df['amount'].sum():,.2f} AUD")
    print(f"3. Average Transaction: ${df['amount'].mean():.2f} AUD")
    print(f"4. Unique Customers: {df['customer_id'].nunique():,}")
    print(f"5. States Covered: {df['merchant_state'].nunique()}")
    print(f"6. Date Range: {df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}")
    
    print("\n=== Ready for Dashboard Creation ===")
    print("Use 'data/anz_cleaned.csv' for Tableau/Power BI dashboard")
    print("Key visualizations to create:")
    print("- Monthly spending trends")
    print("- State-wise spending distribution")
    print("- Age group analysis")
    print("- Customer segment distribution")
    print("- Transaction type analysis")

if __name__ == "__main__":
    main() 