from flask import Flask, render_template_string
import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime
import warnings
import sqlite3
import threading
warnings.filterwarnings('ignore')

# Initialize Flask app
server = Flask(__name__)

# Create Dash apps
app1 = dash.Dash(__name__, server=server, url_base_pathname='/anz-dashboard/')
app2 = dash.Dash(__name__, server=server, url_base_pathname='/sql-dashboard/')

# Load data for ANZ dashboard
df = pd.read_csv('data/anz_cleaned.csv')
df['date'] = pd.to_datetime(df['date'])

# ANZ Dashboard Layout
app1.layout = html.Div([
    html.Div([
        html.H1("ANZ Consumer Spending Analysis Dashboard", 
                style={'textAlign': 'center', 'color': '#2E86AB', 'marginBottom': 20}),
        html.H3("Interactive Analysis of 12,043 Credit Card Transactions", 
                style={'textAlign': 'center', 'color': '#666', 'marginBottom': 30})
    ]),

    html.Div([
        html.Div([
            html.H4("Total Transactions", style={'textAlign': 'center', 'color': '#2E86AB'}),
            html.H2(f"{len(df):,}", style={'textAlign': 'center', 'color': '#333'})
        ], style={'backgroundColor': '#f8f9fa', 'padding': '20px', 'borderRadius': '10px', 'margin': '10px'}),
        
        html.Div([
            html.H4("Total Amount", style={'textAlign': 'center', 'color': '#2E86AB'}),
            html.H2(f"${df['amount'].sum():,.0f}", style={'textAlign': 'center', 'color': '#333'})
        ], style={'backgroundColor': '#f8f9fa', 'padding': '20px', 'borderRadius': '10px', 'margin': '10px'}),
        
        html.Div([
            html.H4("Avg Transaction", style={'textAlign': 'center', 'color': '#2E86AB'}),
            html.H2(f"${df['amount'].mean():.0f}", style={'textAlign': 'center', 'color': '#333'})
        ], style={'backgroundColor': '#f8f9fa', 'padding': '20px', 'borderRadius': '10px', 'margin': '10px'}),
        
        html.Div([
            html.H4("Unique Customers", style={'textAlign': 'center', 'color': '#2E86AB'}),
            html.H2(f"{df['customer_id'].nunique():,}", style={'textAlign': 'center', 'color': '#333'})
        ], style={'backgroundColor': '#f8f9fa', 'padding': '20px', 'borderRadius': '10px', 'margin': '10px'})
    ], style={'display': 'flex', 'justifyContent': 'space-around', 'marginBottom': '30px'}),
 
    html.Div([
        html.Div([
            html.Label("Filter by State:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='state-filter',
                options=[{'label': 'All States', 'value': 'All'}] + 
                        [{'label': str(state), 'value': str(state)} for state in sorted(df['merchant_state'].dropna().unique())],
                value='All',
                style={'width': '100%'}
            )
        ], style={'width': '30%', 'margin': '10px'}),
        
        html.Div([
            html.Label("Filter by Age Group:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='age-filter',
                options=[{'label': 'All Age Groups', 'value': 'All'}] + 
                        [{'label': str(age), 'value': str(age)} for age in sorted(df['age_group'].dropna().unique())],
                value='All',
                style={'width': '100%'}
            )
        ], style={'width': '30%', 'margin': '10px'}),
        
        html.Div([
            html.Label("Date Range:", style={'fontWeight': 'bold'}),
            dcc.DatePickerRange(
                id='date-filter',
                start_date=df['date'].min(),
                end_date=df['date'].max(),
                style={'width': '100%'}
            )
        ], style={'width': '30%', 'margin': '10px'})
    ], style={'display': 'flex', 'justifyContent': 'space-around', 'marginBottom': '30px', 'backgroundColor': '#f8f9fa', 'padding': '20px', 'borderRadius': '10px'}),

    html.Div([
        html.Div([
            dcc.Graph(id='monthly-trends')
        ], style={'width': '50%', 'display': 'inline-block'}),

        html.Div([
            dcc.Graph(id='state-spending')
        ], style={'width': '50%', 'display': 'inline-block'})
    ]),

    html.Div([
        html.Div([
            dcc.Graph(id='age-analysis')
        ], style={'width': '50%', 'display': 'inline-block'}),
        html.Div([
            dcc.Graph(id='transaction-types')
        ], style={'width': '50%', 'display': 'inline-block'})
    ])
])

# SQL Dashboard Layout
app2.layout = html.Div([
    # Header with improved styling
    html.Div([
        html.H1("🔍 SQL-Based Consumer Spending Analysis Dashboard", 
                 style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': 10, 'fontSize': '2.5rem', 'fontWeight': 'bold'}),
        html.P("Interactive SQL Analysis Dashboard for Consumer Spending Data", 
               style={'textAlign': 'center', 'color': '#7f8c8d', 'marginBottom': 30, 'fontSize': '1.1rem'})
    ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '15px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'marginBottom': 30}),
    
    # SQL Query Section
    html.Div([
        html.H3("📝 Custom SQL Queries", style={'color': '#2c3e50', 'marginBottom': 15, 'fontSize': '1.5rem'}),
        html.P("Write your own SQL queries to analyze the data:", style={'color': '#7f8c8d', 'marginBottom': 15}),
        dcc.Textarea(
            id='sql-query-input',
            placeholder='SELECT category, SUM(amount) as total_spending FROM transactions GROUP BY category ORDER BY total_spending DESC LIMIT 10',
            style={'width': '100%', 'height': 120, 'fontFamily': 'monospace', 'fontSize': '14px', 'border': '2px solid #e0e0e0', 'borderRadius': '8px', 'padding': '12px', 'backgroundColor': 'white'},
            value='SELECT category, SUM(amount) as total_spending FROM transactions GROUP BY category ORDER BY total_spending DESC LIMIT 10'
        ),
        html.Button('Execute Query', id='execute-query-btn', n_clicks=0,
                   style={'marginTop': 15, 'backgroundColor': '#3498db', 'color': 'white', 'border': 'none', 'padding': '12px 25px', 'borderRadius': '8px', 'fontSize': '16px', 'fontWeight': 'bold', 'cursor': 'pointer', 'boxShadow': '0 2px 4px rgba(0,0,0,0.2)'}),
        html.Div(id='query-results')
    ], style={'marginBottom': 30, 'padding': 25, 'backgroundColor': 'white', 'borderRadius': 15, 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'border': '1px solid #f0f0f0'}),
    
    # Database Statistics
    html.Div([
        html.H3("📈 Database Statistics", style={'color': '#2c3e50', 'marginBottom': 15, 'fontSize': '1.5rem'}),
        html.Div(id='db-stats')
    ], style={'marginBottom': 30, 'padding': 25, 'backgroundColor': 'white', 'borderRadius': 15, 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'border': '1px solid #f0f0f0'})
])

# Thread-safe database connection
def get_db_connection():
    return sqlite3.connect('anz_consumer_data.db')

# ANZ Dashboard Callbacks
@app1.callback(
    Output('monthly-trends', 'figure'),
    [Input('state-filter', 'value'),
     Input('age-filter', 'value'),
     Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date')]
)
def update_monthly_trends(state_filter, age_filter, start_date, end_date):
    filtered_df = df.copy()
    
    if state_filter != 'All':
        filtered_df = filtered_df[filtered_df['merchant_state'] == state_filter]
    
    if age_filter != 'All':
        filtered_df = filtered_df[filtered_df['age_group'] == age_filter]
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['date'] >= start_date) & (filtered_df['date'] <= end_date)]
    
    monthly_data = filtered_df.groupby(filtered_df['date'].dt.to_period('M')).agg({
        'amount': 'sum',
        'customer_id': 'nunique'
    }).reset_index()
    
    monthly_data['date'] = monthly_data['date'].astype(str)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly_data['date'], y=monthly_data['amount'], 
                             mode='lines+markers', name='Total Spending'))
    fig.update_layout(title='Monthly Spending Trends', xaxis_title='Month', yaxis_title='Amount ($)')
    
    return fig

@app1.callback(
    Output('state-spending', 'figure'),
    [Input('age-filter', 'value'),
     Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date')]
)
def update_state_spending(age_filter, start_date, end_date):
    filtered_df = df.copy()
    
    if age_filter != 'All':
        filtered_df = filtered_df[filtered_df['age_group'] == age_filter]
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['date'] >= start_date) & (filtered_df['date'] <= end_date)]
    
    state_data = filtered_df.groupby('merchant_state').agg({
        'amount': 'sum',
        'customer_id': 'nunique'
    }).reset_index()
    
    fig = px.bar(state_data, x='merchant_state', y='amount', 
                 title='Spending by State', labels={'amount': 'Total Amount ($)', 'merchant_state': 'State'})
    
    return fig

@app1.callback(
    Output('age-analysis', 'figure'),
    [Input('state-filter', 'value'),
     Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date')]
)
def update_age_analysis(state_filter, start_date, end_date):
    filtered_df = df.copy()
    
    if state_filter != 'All':
        filtered_df = filtered_df[filtered_df['merchant_state'] == state_filter]
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['date'] >= start_date) & (filtered_df['date'] <= end_date)]
    
    age_data = filtered_df.groupby('age_group').agg({
        'amount': ['sum', 'mean'],
        'customer_id': 'nunique'
    }).reset_index()
    
    age_data.columns = ['age_group', 'total_amount', 'avg_amount', 'customer_count']
    
    fig = px.bar(age_data, x='age_group', y='total_amount', 
                 title='Spending by Age Group', labels={'total_amount': 'Total Amount ($)', 'age_group': 'Age Group'})
    
    return fig

@app1.callback(
    Output('transaction-types', 'figure'),
    [Input('state-filter', 'value'),
     Input('age-filter', 'value'),
     Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date')]
)
def update_transaction_types(state_filter, age_filter, start_date, end_date):
    filtered_df = df.copy()
    
    if state_filter != 'All':
        filtered_df = filtered_df[filtered_df['merchant_state'] == state_filter]
    
    if age_filter != 'All':
        filtered_df = filtered_df[filtered_df['age_group'] == age_filter]
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['date'] >= start_date) & (filtered_df['date'] <= end_date)]
    
    transaction_data = filtered_df.groupby('movement').agg({
        'amount': 'sum',
        'customer_id': 'nunique'
    }).reset_index()
    
    fig = px.pie(transaction_data, values='amount', names='movement', 
                 title='Transaction Types Distribution')
    
    return fig

# SQL Dashboard Callbacks
@app2.callback(
    Output('query-results', 'children'),
    Input('execute-query-btn', 'n_clicks'),
    Input('sql-query-input', 'value')
)
def execute_custom_query(n_clicks, query):
    if n_clicks == 0:
        return ""
    
    if not query or query.strip() == '':
        return html.Div("❌ Please enter a SQL query", style={'color': 'red'})
    
    try:
        # Execute the query with thread-safe connection
        conn = get_db_connection()
        result_df = pd.read_sql_query(query, conn)
        conn.close()
        
        if result_df is None or result_df.empty:
            return html.Div("📭 No results found for this query", style={'color': 'orange'})
        
        # Create a table with improved styling
        table = html.Table([
            html.Thead(html.Tr([html.Th(col, style={'backgroundColor': '#f8f9fa', 'padding': '12px', 'border': '1px solid #dee2e6', 'fontWeight': 'bold'}) for col in result_df.columns])),
            html.Tbody([
                html.Tr([html.Td(result_df.iloc[i][col], style={'padding': '8px', 'border': '1px solid #dee2e6'}) for col in result_df.columns])
                for i in range(min(len(result_df), 50))  # Limit to 50 rows for display
            ])
        ], style={'width': '100%', 'border': '1px solid #dee2e6', 'borderCollapse': 'collapse', 'backgroundColor': 'white', 'borderRadius': '8px', 'overflow': 'hidden'})
        
        # Create a chart if possible
        chart = None
        if len(result_df) > 0 and len(result_df.columns) >= 2:
            try:
                # Try to create a bar chart for the first two columns
                x_col = result_df.columns[0]
                y_col = result_df.columns[1]
                
                if result_df[y_col].dtype in ['int64', 'float64']:
                    fig = px.bar(result_df.head(20), x=x_col, y=y_col, 
                                title=f'{y_col} by {x_col}')
                    chart = dcc.Graph(figure=fig)
            except:
                pass
        
        return html.Div([
            html.H4(f"✅ Query Results ({len(result_df)} rows)", style={'color': '#27ae60', 'marginBottom': 15}),
            html.P(f"Showing first {min(len(result_df), 50)} rows:", style={'color': '#7f8c8d', 'marginBottom': 15}),
            table,
            chart if chart else ""
        ])
        
    except Exception as e:
        return html.Div(f"❌ SQL Error: {str(e)}", style={'color': 'red'})

@app2.callback(
    Output('db-stats', 'children'),
    Input('execute-query-btn', 'n_clicks')
)
def update_db_stats(n_clicks):
    try:
        # Use thread-safe connection
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get basic statistics
        cursor.execute("SELECT COUNT(*) FROM transactions")
        total_transactions = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT customer_id) FROM transactions")
        unique_customers = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(amount) FROM transactions")
        total_spending = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT category) FROM transactions")
        unique_categories = cursor.fetchone()[0]
        
        conn.close()
        
        # Create KPI cards with improved styling
        return html.Div([
            html.Div([
                html.Div([
                    html.H4(f"{total_transactions:,}", style={'color': '#3498db', 'margin': 0, 'fontSize': '2rem', 'fontWeight': 'bold'}),
                    html.P("Total Transactions", style={'margin': 0, 'color': '#7f8c8d', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': 25, 'backgroundColor': 'white', 'borderRadius': 15, 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'border': '1px solid #f0f0f0', 'margin': '5px'}),
                
                html.Div([
                    html.H4(f"{unique_customers:,}", style={'color': '#e74c3c', 'margin': 0, 'fontSize': '2rem', 'fontWeight': 'bold'}),
                    html.P("Unique Customers", style={'margin': 0, 'color': '#7f8c8d', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': 25, 'backgroundColor': 'white', 'borderRadius': 15, 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'border': '1px solid #f0f0f0', 'margin': '5px'}),
                
                html.Div([
                    html.H4(f"${total_spending:,.0f}", style={'color': '#27ae60', 'margin': 0, 'fontSize': '2rem', 'fontWeight': 'bold'}),
                    html.P("Total Spending", style={'margin': 0, 'color': '#7f8c8d', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': 25, 'backgroundColor': 'white', 'borderRadius': 15, 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'border': '1px solid #f0f0f0', 'margin': '5px'}),
                
                html.Div([
                    html.H4(f"{unique_categories}", style={'color': '#f39c12', 'margin': 0, 'fontSize': '2rem', 'fontWeight': 'bold'}),
                    html.P("Categories", style={'margin': 0, 'color': '#7f8c8d', 'fontSize': '0.9rem'})
                ], style={'textAlign': 'center', 'padding': 25, 'backgroundColor': 'white', 'borderRadius': 15, 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'border': '1px solid #f0f0f0', 'margin': '5px'})
            ], style={'display': 'grid', 'gridTemplateColumns': 'repeat(4, 1fr)', 'gap': 15, 'marginBottom': 20})
        ])
        
    except Exception as e:
        return html.Div(f"❌ Error loading database statistics: {str(e)}", style={'color': 'red'})

# Main Flask routes
@server.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>ANZ Consumer Spending Analysis - Multi Dashboard</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f8f9fa;
                margin: 0;
                padding: 20px;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                text-align: center;
            }
            .header {
                background-color: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                margin-bottom: 30px;
            }
            .dashboard-links {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-top: 30px;
            }
            .dashboard-card {
                background-color: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                text-decoration: none;
                color: inherit;
                transition: transform 0.2s;
            }
            .dashboard-card:hover {
                transform: translateY(-5px);
            }
            .dashboard-card h2 {
                color: #2c3e50;
                margin-bottom: 15px;
            }
            .dashboard-card p {
                color: #7f8c8d;
                margin-bottom: 20px;
            }
            .btn {
                background-color: #3498db;
                color: white;
                padding: 12px 25px;
                border-radius: 8px;
                text-decoration: none;
                font-weight: bold;
                display: inline-block;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔍 ANZ Consumer Spending Analysis</h1>
                <p>Multi-Dashboard Platform for Data Analysis</p>
            </div>
            
            <div class="dashboard-links">
                <a href="/anz-dashboard/" class="dashboard-card">
                    <h2>📊 ANZ Consumer Spending Dashboard</h2>
                    <p>Interactive analysis of 12,043 credit card transactions with filtering capabilities</p>
                    <span class="btn">Open Dashboard</span>
                </a>
                
                <a href="/sql-dashboard/" class="dashboard-card">
                    <h2>🔍 SQL Analysis Dashboard</h2>
                    <p>Custom SQL queries and database analysis with real-time results</p>
                    <span class="btn">Open Dashboard</span>
                </a>
            </div>
        </div>
    </body>
    </html>
    ''')

if __name__ == '__main__':
    print("🚀 Starting Multi-Dashboard Application...")
    print("📊 ANZ Dashboard: http://127.0.0.1:8050/anz-dashboard/")
    print("🔍 SQL Dashboard: http://127.0.0.1:8050/sql-dashboard/")
    print("🏠 Home Page: http://127.0.0.1:8050/")
    server.run(debug=True, host='127.0.0.1', port=8050) 