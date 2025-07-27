import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('data/anz_cleaned.csv')
df['date'] = pd.to_datetime(df['date'])

app = dash.Dash(__name__, title="ANZ Consumer Spending Dashboard")

app.layout = html.Div([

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
                        [{'label': state, 'value': state} for state in sorted(df['merchant_state'].unique())],
                value='All',
                style={'width': '100%'}
            )
        ], style={'width': '30%', 'margin': '10px'}),
        
        html.Div([
            html.Label("Filter by Age Group:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='age-filter',
                options=[{'label': 'All Age Groups', 'value': 'All'}] + 
                        [{'label': age, 'value': age} for age in sorted(df['age_group'].unique())],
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
    ]),

    html.Div([
        html.Div([
            dcc.Graph(id='daily-pattern')
        ], style={'width': '50%', 'display': 'inline-block'}),

        html.Div([
            dcc.Graph(id='avg-transaction-state')
        ], style={'width': '50%', 'display': 'inline-block'})
    ]),

    html.Div([
        html.Hr(),
        html.P("Dashboard created with Dash and Plotly | ANZ Transaction Data Analysis", 
               style={'textAlign': 'center', 'color': '#666', 'marginTop': '20px'})
    ])
    ], style={'backgroundColor': '#ffffff', 'padding': '20px'})

@callback(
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

    monthly_data = filtered_df.groupby(['year', 'month'])['amount'].sum().reset_index()
    monthly_data['date'] = pd.to_datetime(monthly_data[['year', 'month']].assign(day=1))
    
    fig = px.line(monthly_data, x='date', y='amount', 
                  title='Monthly Spending Trends',
                  labels={'amount': 'Total Amount (AUD)', 'date': 'Month'})
    fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
    fig.update_traces(line_color='#2E86AB', line_width=3)
    
    return fig

@callback(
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

    state_data = filtered_df.groupby('merchant_state')['amount'].sum().sort_values(ascending=False)
    
    fig = px.bar(x=state_data.index, y=state_data.values,
                 title='Total Spending by State',
                 labels={'x': 'State', 'y': 'Total Amount (AUD)'})
    fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
    fig.update_traces(marker_color='#A23B72')
    
    return fig

@callback(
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

    age_data = filtered_df.groupby('age_group')['amount'].sum()
    
    fig = px.pie(values=age_data.values, names=age_data.index,
                 title='Spending Distribution by Age Group')
    fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
    
    return fig

@callback(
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

    txn_data = filtered_df.groupby('txn_description')['amount'].sum().sort_values(ascending=False).head(10)
    
    fig = px.bar(x=txn_data.values, y=txn_data.index, orientation='h',
                 title='Top 10 Transaction Types by Spending',
                 labels={'x': 'Total Amount (AUD)', 'y': 'Transaction Type'})
    fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
    fig.update_traces(marker_color='#F18F01')
    
    return fig

@callback(
    Output('daily-pattern', 'figure'),
    [Input('state-filter', 'value'),
     Input('age-filter', 'value'),
     Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date')]
)
def update_daily_pattern(state_filter, age_filter, start_date, end_date):
    filtered_df = df.copy()
    
    if state_filter != 'All':
        filtered_df = filtered_df[filtered_df['merchant_state'] == state_filter]
    
    if age_filter != 'All':
        filtered_df = filtered_df[filtered_df['age_group'] == age_filter]
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['date'] >= start_date) & (filtered_df['date'] <= end_date)]

    daily_data = filtered_df.groupby('day_of_week')['amount'].sum()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    daily_data = daily_data.reindex(day_order)
    
    fig = px.line(x=daily_data.index, y=daily_data.values,
                  title='Daily Spending Pattern',
                  labels={'x': 'Day of Week', 'y': 'Total Amount (AUD)'})
    fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
    fig.update_traces(line_color='#C73E1D', line_width=3)
    
    return fig

@callback(
    Output('avg-transaction-state', 'figure'),
    [Input('age-filter', 'value'),
     Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date')]
)
def update_avg_transaction_state(age_filter, start_date, end_date):

    filtered_df = df.copy()
    
    if age_filter != 'All':
        filtered_df = filtered_df[filtered_df['age_group'] == age_filter]
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['date'] >= start_date) & (filtered_df['date'] <= end_date)]

    avg_data = filtered_df.groupby('merchant_state')['amount'].mean().sort_values(ascending=False)
    
    fig = px.bar(x=avg_data.index, y=avg_data.values,
                 title='Average Transaction Amount by State',
                 labels={'x': 'State', 'y': 'Average Amount (AUD)'})
    fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
    fig.update_traces(marker_color='#2E86AB')
    
    return fig

if __name__ == '__main__':
    print("Starting Interactive Dashboard...")
    print("Open your browser and go to: http://127.0.0.1:8050")
    app.run_server(debug=True, host='127.0.0.1', port=8050) 