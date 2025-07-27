import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

plt.style.use('default')
sns.set_palette("husl")

def create_visualizations(df):
    """Create key visualizations for the dashboard"""

    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('ANZ Consumer Spending Analysis - Key Insights', fontsize=16, fontweight='bold')

    monthly_spend = df.groupby(['year', 'month'])['amount'].sum().reset_index()
    monthly_spend['date'] = pd.to_datetime(monthly_spend[['year', 'month']].assign(day=1))
    
    axes[0, 0].plot(monthly_spend['date'], monthly_spend['amount'], marker='o', linewidth=2, color='#2E86AB')
    axes[0, 0].set_title('Monthly Spending Trends', fontweight='bold')
    axes[0, 0].set_xlabel('Date')
    axes[0, 0].set_ylabel('Total Amount (AUD)')
    axes[0, 0].grid(True, alpha=0.3)
    axes[0, 0].tick_params(axis='x', rotation=45)

    state_spend = df.groupby('merchant_state')['amount'].sum().sort_values(ascending=False)
    colors = plt.cm.Set3(np.linspace(0, 1, len(state_spend)))
    axes[0, 1].bar(state_spend.index, state_spend.values, color=colors)
    axes[0, 1].set_title('Total Spending by State', fontweight='bold')
    axes[0, 1].set_xlabel('State')
    axes[0, 1].set_ylabel('Total Amount (AUD)')
    axes[0, 1].tick_params(axis='x', rotation=45)

    age_spend = df.groupby('age_group')['amount'].sum()
    axes[0, 2].pie(age_spend.values, labels=age_spend.index, autopct='%1.1f%%', startangle=90)
    axes[0, 2].set_title('Spending Distribution by Age Group', fontweight='bold')

    txn_spend = df.groupby('txn_description')['amount'].sum().sort_values(ascending=False).head(10)
    axes[1, 0].barh(range(len(txn_spend)), txn_spend.values, color='#A23B72')
    axes[1, 0].set_yticks(range(len(txn_spend)))
    axes[1, 0].set_yticklabels(txn_spend.index)
    axes[1, 0].set_title('Top 10 Transaction Types by Spending', fontweight='bold')
    axes[1, 0].set_xlabel('Total Amount (AUD)')

    avg_by_state = df.groupby('merchant_state')['amount'].mean().sort_values(ascending=False)
    axes[1, 1].bar(avg_by_state.index, avg_by_state.values, color='#F18F01')
    axes[1, 1].set_title('Average Transaction Amount by State', fontweight='bold')
    axes[1, 1].set_xlabel('State')
    axes[1, 1].set_ylabel('Average Amount (AUD)')
    axes[1, 1].tick_params(axis='x', rotation=45)

    daily_spend = df.groupby('day_of_week')['amount'].sum()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    daily_spend = daily_spend.reindex(day_order)
    axes[1, 2].plot(daily_spend.index, daily_spend.values, marker='o', linewidth=2, color='#C73E1D')
    axes[1, 2].set_title('Daily Spending Pattern', fontweight='bold')
    axes[1, 2].set_xlabel('Day of Week')
    axes[1, 2].set_ylabel('Total Amount (AUD)')
    axes[1, 2].tick_params(axis='x', rotation=45)
    axes[1, 2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('dashboard/anz_analysis_insights.png', dpi=300, bbox_inches='tight')
    plt.close() 
    
    print("✓ Visualizations saved to 'dashboard/anz_analysis_insights.png'")

def prepare_dashboard_data(df):
    """Prepare aggregated data for dashboard"""

    monthly_data = df.groupby(['year', 'month']).agg({
        'amount': ['sum', 'count', 'mean'],
        'customer_id': 'nunique'
    }).round(2)
    monthly_data.columns = ['Total_Spend', 'Transaction_Count', 'Avg_Transaction', 'Unique_Customers']
    monthly_data.reset_index(inplace=True)
    monthly_data['date'] = pd.to_datetime(monthly_data[['year', 'month']].assign(day=1))
    monthly_data.to_csv('dashboard/monthly_spending.csv', index=False)

    state_data = df.groupby('merchant_state').agg({
        'amount': ['sum', 'count', 'mean'],
        'customer_id': 'nunique'
    }).round(2)
    state_data.columns = ['Total_Spend', 'Transaction_Count', 'Avg_Transaction', 'Unique_Customers']
    state_data.reset_index(inplace=True)
    state_data.to_csv('dashboard/state_spending.csv', index=False)

    age_data = df.groupby('age_group').agg({
        'amount': ['sum', 'count', 'mean'],
        'customer_id': 'nunique'
    }).round(2)
    age_data.columns = ['Total_Spend', 'Transaction_Count', 'Avg_Transaction', 'Unique_Customers']
    age_data.reset_index(inplace=True)
    age_data.to_csv('dashboard/age_group_spending.csv', index=False)
 
    txn_data = df.groupby('txn_description').agg({
        'amount': ['sum', 'count', 'mean']
    }).round(2)
    txn_data.columns = ['Total_Spend', 'Transaction_Count', 'Avg_Transaction']
    txn_data.reset_index(inplace=True)
    txn_data = txn_data.sort_values('Total_Spend', ascending=False)
    txn_data.to_csv('dashboard/transaction_types.csv', index=False)
 
    customer_spend = df.groupby('customer_id')['amount'].agg(['sum', 'count', 'mean']).round(2)
    customer_spend.columns = ['Total_Spend', 'Transaction_Count', 'Avg_Transaction']

    customer_spend['segment'] = pd.cut(customer_spend['Total_Spend'], 
                                      bins=[0, 1000, 5000, 10000, float('inf')],
                                      labels=['Low', 'Medium', 'High', 'Premium'])
    
    segment_data = customer_spend.groupby('segment').agg({
        'Total_Spend': ['count', 'mean'],
        'Transaction_Count': 'mean',
        'Avg_Transaction': 'mean'
    }).round(2)
    segment_data.columns = ['Customer_Count', 'Avg_Total_Spend', 'Avg_Transaction_Count', 'Avg_Transaction_Amount']
    segment_data.reset_index(inplace=True)
    segment_data.to_csv('dashboard/customer_segments.csv', index=False)
    
    print("✓ Dashboard data files created in 'dashboard/' folder")

def generate_kpis(df):
    """Generate key performance indicators"""
    
    kpis = {
        'Total_Transactions': len(df),
        'Total_Amount': df['amount'].sum(),
        'Average_Transaction': df['amount'].mean(),
        'Unique_Customers': df['customer_id'].nunique(),
        'States_Covered': df['merchant_state'].nunique(),
        'Date_Range_Start': df['date'].min().strftime('%Y-%m-%d'),
        'Date_Range_End': df['date'].max().strftime('%Y-%m-%d'),
        'Top_State': df.groupby('merchant_state')['amount'].sum().idxmax(),
        'Top_State_Amount': df.groupby('merchant_state')['amount'].sum().max(),
        'Most_Common_Age_Group': df['age_group'].mode().iloc[0],
        'Most_Common_Transaction_Type': df['txn_description'].mode().iloc[0]
    }

    kpi_df = pd.DataFrame(list(kpis.items()), columns=['KPI', 'Value'])
    kpi_df.to_csv('dashboard/key_performance_indicators.csv', index=False)
    
    print("\n=== Key Performance Indicators ===")
    for kpi, value in kpis.items():
        if isinstance(value, float):
            print(f"{kpi}: ${value:,.2f}")
        else:
            print(f"{kpi}: {value}")
    
    return kpis

def main():
    print("=== Dashboard Preparation ===\n")

    df = pd.read_csv('data/anz_cleaned.csv')
    df['date'] = pd.to_datetime(df['date'])
    
    import os
    os.makedirs('dashboard', exist_ok=True)

    print("Creating visualizations...")
    create_visualizations(df)

    print("\nPreparing dashboard data...")
    prepare_dashboard_data(df)

    print("\nGenerating KPIs...")
    kpis = generate_kpis(df)
    
    print("\n=== Dashboard Ready! ===")
    print("Files created in 'dashboard/' folder:")
    print("- anz_analysis_insights.png (visualizations)")
    print("- monthly_spending.csv")
    print("- state_spending.csv")
    print("- age_group_spending.csv")
    print("- transaction_types.csv")
    print("- customer_segments.csv")
    print("- key_performance_indicators.csv")
    print("\nUse these files to create your Tableau/Power BI dashboard!")

if __name__ == "__main__":
    main() 