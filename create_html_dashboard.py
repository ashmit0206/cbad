import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

def create_html_dashboard():
    df = pd.read_csv('data/anz_cleaned.csv')
    df['date'] = pd.to_datetime(df['date'])

    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=('Monthly Spending Trends', 'State-wise Spending', 
                       'Age Group Distribution', 'Top Transaction Types',
                       'Daily Spending Pattern', 'Average Transaction by State'),
        specs=[[{"type": "scatter"}, {"type": "bar"}],
               [{"type": "pie"}, {"type": "bar"}],
               [{"type": "scatter"}, {"type": "bar"}]]
    )

    monthly_data = df.groupby(['year', 'month'])['amount'].sum().reset_index()
    monthly_data['date'] = pd.to_datetime(monthly_data[['year', 'month']].assign(day=1))
    
    fig.add_trace(
        go.Scatter(x=monthly_data['date'], y=monthly_data['amount'], 
                   mode='lines+markers', name='Monthly Trends', line=dict(color='#2E86AB')),
        row=1, col=1
    )

    state_data = df.groupby('merchant_state')['amount'].sum().sort_values(ascending=False)
    
    fig.add_trace(
        go.Bar(x=state_data.index, y=state_data.values, name='State Spending', marker_color='#A23B72'),
        row=1, col=2
    )

    age_data = df.groupby('age_group')['amount'].sum()
    
    fig.add_trace(
        go.Pie(values=age_data.values, labels=age_data.index, name='Age Distribution'),
        row=2, col=1
    )

    txn_data = df.groupby('txn_description')['amount'].sum().sort_values(ascending=False).head(10)
    
    fig.add_trace(
        go.Bar(x=txn_data.values, y=txn_data.index, orientation='h', 
               name='Transaction Types', marker_color='#F18F01'),
        row=2, col=2
    )

    daily_data = df.groupby('day_of_week')['amount'].sum()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    daily_data = daily_data.reindex(day_order)
    
    fig.add_trace(
        go.Scatter(x=daily_data.index, y=daily_data.values, 
                   mode='lines+markers', name='Daily Pattern', line=dict(color='#C73E1D')),
        row=3, col=1
    )

    avg_data = df.groupby('merchant_state')['amount'].mean().sort_values(ascending=False)
    
    fig.add_trace(
        go.Bar(x=avg_data.index, y=avg_data.values, name='Avg Transaction', marker_color='#2E86AB'),
        row=3, col=2
    )
    
    fig.update_layout(
        height=1200,
        title_text="ANZ Consumer Spending Analysis Dashboard",
        title_x=0.5,
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>ANZ Consumer Spending Dashboard</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 0;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .header {{
                text-align: center;
                background-color: white;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 20px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            .kpi-container {{
                display: flex;
                justify-content: space-around;
                margin-bottom: 20px;
            }}
            .kpi-card {{
                background-color: white;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                flex: 1;
                margin: 0 10px;
            }}
            .kpi-value {{
                font-size: 24px;
                font-weight: bold;
                color: #2E86AB;
            }}
            .kpi-label {{
                color: #666;
                margin-top: 5px;
            }}
            .dashboard-container {{
                background-color: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1 style="color: #2E86AB; margin-bottom: 10px;">ANZ Consumer Spending Analysis Dashboard</h1>
            <p style="color: #666; margin: 0;">Interactive Analysis of 12,043 Credit Card Transactions</p>
        </div>
        
        <div class="kpi-container">
            <div class="kpi-card">
                <div class="kpi-value">{len(df):,}</div>
                <div class="kpi-label">Total Transactions</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value">${df['amount'].sum():,.0f}</div>
                <div class="kpi-label">Total Amount (AUD)</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value">${df['amount'].mean():.0f}</div>
                <div class="kpi-label">Avg Transaction</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value">{df['customer_id'].nunique():,}</div>
                <div class="kpi-label">Unique Customers</div>
            </div>
        </div>
        
        <div class="dashboard-container">
            {fig.to_html(full_html=False, include_plotlyjs=True)}
        </div>
        
        <div style="text-align: center; margin-top: 20px; color: #666;">
            <p>Dashboard created with Plotly | ANZ Transaction Data Analysis</p>
            <p>Date Range: {df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}</p>
        </div>
    </body>
    </html>
    """

    with open('dashboard/anz_interactive_dashboard.html', 'w') as f:
        f.write(html_content)
    
    print("✓ HTML Dashboard created: dashboard/anz_interactive_dashboard.html")
    print("Open this file in your browser to view the interactive dashboard!")

if __name__ == "__main__":
    create_html_dashboard() 