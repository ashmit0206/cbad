from dash import Dash, html, dcc, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from sql_database import SQLDatabase
import sqlite3

# Initialize the Dash app
app = Dash(__name__)

# Add custom CSS for better styling
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>SQL Dashboard</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                background-color: #f8f9fa !important;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 20px;
            }
            .dash-container {
                max-width: 1200px;
                margin: 0 auto;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Initialize database - we'll create connections per thread
def get_db_connection():
    """Create a new database connection for thread safety"""
    return sqlite3.connect('anz_consumer_data.db')

# Define the layout
app.layout = html.Div([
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
    
    # Pre-built Analysis Section
    html.Div([
        html.H3("📊 Pre-built SQL Analysis", style={'color': '#2c3e50', 'marginBottom': 15, 'fontSize': '1.5rem'}),
        dcc.Dropdown(
            id='analysis-dropdown',
            options=[
                {'label': 'Top Spending Categories', 'value': 'top_categories'},
                {'label': 'Monthly Spending Trends', 'value': 'monthly_trends'},
                {'label': 'State-wise Comparison', 'value': 'state_comparison'},
                {'label': 'Customer Segments', 'value': 'customer_segments'},
                {'label': 'High-Value Customers', 'value': 'high_value_customers'},
                {'label': 'Merchant Analysis', 'value': 'merchant_analysis'},
                {'label': 'Category Performance', 'value': 'category_performance'},
                {'label': 'Customer Lifetime Value', 'value': 'customer_lifetime'}
            ],
            value='top_categories',
            style={'marginBottom': 20, 'border': '2px solid #e0e0e0', 'borderRadius': '8px', 'backgroundColor': 'white'}
        ),
        html.Div(id='analysis-results')
    ], style={'marginBottom': 30, 'padding': 25, 'backgroundColor': 'white', 'borderRadius': 15, 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'border': '1px solid #f0f0f0'}),
    
    # Database Statistics
    html.Div([
        html.H3("📈 Database Statistics", style={'color': '#2c3e50', 'marginBottom': 15, 'fontSize': '1.5rem'}),
        html.Div(id='db-stats')
    ], style={'marginBottom': 30, 'padding': 25, 'backgroundColor': 'white', 'borderRadius': 15, 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'border': '1px solid #f0f0f0'}),
    
    # SQL Query Examples
    html.Div([
        html.H3("💡 SQL Query Examples", style={'color': '#2c3e50', 'marginBottom': 15, 'fontSize': '1.5rem'}),
        html.Div([
            html.H5("Basic Queries:", style={'color': '#34495e', 'marginBottom': 10}),
            html.Pre("""
-- Top 10 spending categories
SELECT category, SUM(amount) as total_spending 
FROM transactions 
GROUP BY category 
ORDER BY total_spending DESC 
LIMIT 10

-- Monthly spending trends
SELECT strftime('%Y-%m', date) as month, SUM(amount) as total_spending
FROM transactions 
GROUP BY strftime('%Y-%m', date) 
ORDER BY month

-- State-wise customer count and spending
SELECT state, COUNT(DISTINCT customer_id) as customers, SUM(amount) as total_spending
FROM transactions 
GROUP BY state 
ORDER BY total_spending DESC
            """, style={'backgroundColor': '#f8f9fa', 'color': '#2c3e50', 'padding': 20, 'borderRadius': 8, 'border': '1px solid #e0e0e0', 'fontSize': '13px', 'overflow': 'auto'}),
            
            html.H5("Advanced Queries:", style={'color': '#34495e', 'marginTop': 20, 'marginBottom': 10}),
            html.Pre("""
-- High-value customers (above average spending)
SELECT customer_id, SUM(amount) as total_spending
FROM transactions 
GROUP BY customer_id 
HAVING total_spending > (SELECT AVG(total_spending) FROM (
    SELECT customer_id, SUM(amount) as total_spending 
    FROM transactions GROUP BY customer_id
))

-- Customer segments with demographics
SELECT cd.age_group, cd.gender, COUNT(DISTINCT t.customer_id) as customers
FROM customer_demographics cd
JOIN transactions t ON cd.customer_id = t.customer_id
GROUP BY cd.age_group, cd.gender
ORDER BY customers DESC

-- Category performance with CASE statements
SELECT category,
    CASE 
        WHEN AVG(amount) > 100 THEN 'High-Value'
        WHEN AVG(amount) > 50 THEN 'Medium-Value'
        ELSE 'Low-Value'
    END as value_category,
    SUM(amount) as total_spending
FROM transactions 
GROUP BY category
ORDER BY total_spending DESC
            """, style={'backgroundColor': '#2c3e50', 'color': '#ecf0f1', 'padding': 15, 'borderRadius': 5})
        ])
    ], style={'marginBottom': 30, 'padding': 20, 'backgroundColor': '#f8f9fa', 'borderRadius': 10})
])

@callback(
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

@callback(
    Output('analysis-results', 'children'),
    Input('analysis-dropdown', 'value')
)
def update_analysis(selected_analysis):
    if not selected_analysis:
        return ""
    
    try:
        if selected_analysis == 'top_categories':
            df = db.get_top_spending_categories(15)
            title = "Top Spending Categories"
            fig = px.bar(df, x='category', y='total_spending', title=title)
            
        elif selected_analysis == 'monthly_trends':
            df = db.get_monthly_trends()
            title = "Monthly Spending Trends"
            fig = px.line(df, x='month', y='total_spending', title=title)
            
        elif selected_analysis == 'state_comparison':
            df = db.get_state_comparison()
            title = "State-wise Spending Comparison"
            fig = px.bar(df, x='state', y='total_spending', title=title)
            
        elif selected_analysis == 'customer_segments':
            df = db.get_customer_segments()
            title = "Customer Segment Analysis"
            fig = px.scatter(df, x='customer_count', y='total_spending', 
                           color='age_group', size='avg_transaction', title=title)
            
        elif selected_analysis == 'high_value_customers':
            query = '''
                SELECT customer_id, SUM(amount) as total_spending
                FROM transactions 
                GROUP BY customer_id 
                HAVING total_spending > (SELECT AVG(total_spending) FROM (
                    SELECT customer_id, SUM(amount) as total_spending 
                    FROM transactions GROUP BY customer_id
                ))
                ORDER BY total_spending DESC
                LIMIT 20
            '''
            df = db.execute_sql_query(query)
            title = "High-Value Customers"
            fig = px.bar(df, x='customer_id', y='total_spending', title=title)
            
        elif selected_analysis == 'merchant_analysis':
            df = db.get_merchant_analysis(15)
            title = "Top Merchants by Spending"
            fig = px.bar(df, x='merchant', y='total_spending', title=title)
            
        elif selected_analysis == 'category_performance':
            query = '''
                SELECT category,
                    COUNT(*) as transaction_count,
                    SUM(amount) as total_spending,
                    AVG(amount) as avg_transaction,
                    CASE 
                        WHEN AVG(amount) > 100 THEN 'High-Value'
                        WHEN AVG(amount) > 50 THEN 'Medium-Value'
                        ELSE 'Low-Value'
                    END as value_category
                FROM transactions
                GROUP BY category
                ORDER BY total_spending DESC
            '''
            df = db.execute_sql_query(query)
            title = "Category Performance Analysis"
            fig = px.scatter(df, x='transaction_count', y='total_spending', 
                           color='value_category', size='avg_transaction', title=title)
            
        elif selected_analysis == 'customer_lifetime':
            query = '''
                SELECT 
                    age_group,
                    gender,
                    AVG(total_spending) as avg_lifetime_value,
                    COUNT(DISTINCT customer_id) as customer_count
                FROM (
                    SELECT customer_id, SUM(amount) as total_spending
                    FROM transactions
                    GROUP BY customer_id
                ) customer_metrics
                JOIN customer_demographics cd ON customer_metrics.customer_id = cd.customer_id
                GROUP BY age_group, gender
                ORDER BY avg_lifetime_value DESC
            '''
            df = db.execute_sql_query(query)
            title = "Customer Lifetime Value by Demographics"
            fig = px.bar(df, x='age_group', y='avg_lifetime_value', 
                        color='gender', title=title, barmode='group')
        
        else:
            return html.Div("❌ Analysis not found", style={'color': 'red'})
        
        return html.Div([
            html.H4(title),
            dcc.Graph(figure=fig),
            html.Div([
                html.H5("Data Table:"),
                html.Table([
                    html.Thead(html.Tr([html.Th(col) for col in df.columns])),
                    html.Tbody([
                        html.Tr([html.Td(df.iloc[i][col]) for col in df.columns])
                        for i in range(min(len(df), 20))
                    ])
                ], style={'width': '100%', 'border': '1px solid #ddd', 'borderCollapse': 'collapse'})
            ])
        ])
        
    except Exception as e:
        return html.Div(f"❌ Error: {str(e)}", style={'color': 'red'})

@callback(
    Output('db-stats', 'children'),
    Input('analysis-dropdown', 'value')
)
def update_db_stats(selected_analysis):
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
        
        cursor.execute("SELECT COUNT(DISTINCT state) FROM transactions")
        unique_states = cursor.fetchone()[0]
        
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

if __name__ == '__main__':
    print("🚀 Starting SQL Dashboard...")
    print("📊 Access the dashboard at: http://127.0.0.1:8050")
    app.run(debug=True, host='127.0.0.1', port=8050) 