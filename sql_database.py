import sqlite3
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import os

class SQLDatabase:
    def __init__(self, db_path='anz_consumer_data.db'):
        """Initialize SQL database connection"""
        self.db_path = db_path
        self.engine = create_engine(f'sqlite:///{db_path}')
        self.conn = sqlite3.connect(db_path)
        
    def create_tables(self):
        """Create SQL tables for the consumer spending data"""
        cursor = self.conn.cursor()
        
        # Create main transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                amount REAL,
                merchant_id TEXT,
                merchant_code TEXT,
                txn_description TEXT,
                category TEXT,
                state TEXT,
                customer_id TEXT,
                age_group TEXT,
                gender TEXT,
                card_type TEXT,
                transaction_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create customer demographics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customer_demographics (
                customer_id TEXT PRIMARY KEY,
                age_group TEXT,
                gender TEXT,
                state TEXT,
                card_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create spending_summary table for aggregated data
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS spending_summary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                period TEXT,
                category TEXT,
                state TEXT,
                age_group TEXT,
                total_amount REAL,
                transaction_count INTEGER,
                avg_amount REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
        print("✅ SQL tables created successfully")
        
    def load_data_to_sql(self, csv_file='data/anz.csv'):
        """Load CSV data into SQL database"""
        if not os.path.exists(csv_file):
            print(f"❌ File {csv_file} not found")
            return
            
        # Read CSV data
        df = pd.read_csv(csv_file)
        print(f"📊 Loaded {len(df)} rows from CSV")
        
        # Clean and prepare data for SQL
        df_clean = df.copy()
        
        # Create derived columns
        df_clean['category'] = df_clean['txn_description'].fillna('Other')
        df_clean['state'] = df_clean['merchant_state'].fillna('Unknown')
        df_clean['card_type'] = 'Credit'  # Default value since not in original data
        df_clean['transaction_type'] = df_clean['movement'].fillna('debit')
        
        # Create age groups
        df_clean['age_group'] = pd.cut(df_clean['age'], 
                                      bins=[0, 25, 35, 45, 55, 65, 100], 
                                      labels=['18-25', '26-35', '36-45', '46-55', '56-65', '65+'],
                                      include_lowest=True)
        df_clean['age_group'] = df_clean['age_group'].astype(str)
        
        # Handle missing values
        df_clean = df_clean.fillna({
            'amount': 0,
            'merchant_id': 'Unknown',
            'merchant_code': 'Unknown',
            'txn_description': 'Other',
            'category': 'Other',
            'state': 'Unknown',
            'customer_id': 'Unknown',
            'age_group': 'Unknown',
            'gender': 'Unknown',
            'card_type': 'Unknown',
            'transaction_type': 'debit'
        })
        
        # Select columns for transactions table
        transaction_columns = ['date', 'amount', 'merchant_id', 'merchant_code', 'txn_description', 
                             'category', 'state', 'customer_id', 'age_group', 'gender', 'card_type', 'transaction_type']
        
        # Insert into transactions table
        df_transactions = df_clean[transaction_columns]
        df_transactions.to_sql('transactions', self.engine, if_exists='replace', index=False)
        print(f"✅ Inserted {len(df_transactions)} rows into transactions table")
        
        # Create customer demographics table
        customer_demographics = df_clean[['customer_id', 'age_group', 'gender', 'state', 'card_type']].drop_duplicates()
        customer_demographics.to_sql('customer_demographics', self.engine, if_exists='replace', index=False)
        print(f"✅ Inserted {len(customer_demographics)} unique customers into demographics table")
        
        # Create spending summary
        self.create_spending_summary()
        
    def create_spending_summary(self):
        """Create aggregated spending summary using SQL"""
        # Monthly spending by category
        monthly_category_query = '''
            INSERT INTO spending_summary (period, category, total_amount, transaction_count, avg_amount)
            SELECT 
                strftime('%Y-%m', date) as period,
                category,
                SUM(amount) as total_amount,
                COUNT(*) as transaction_count,
                AVG(amount) as avg_amount
            FROM transactions
            GROUP BY strftime('%Y-%m', date), category
        '''
        
        # State-wise spending
        state_spending_query = '''
            INSERT INTO spending_summary (period, state, total_amount, transaction_count, avg_amount)
            SELECT 
                'All Time' as period,
                state,
                SUM(amount) as total_amount,
                COUNT(*) as transaction_count,
                AVG(amount) as avg_amount
            FROM transactions
            GROUP BY state
        '''
        
        # Age group spending
        age_group_query = '''
            INSERT INTO spending_summary (period, age_group, total_amount, transaction_count, avg_amount)
            SELECT 
                'All Time' as period,
                age_group,
                SUM(amount) as total_amount,
                COUNT(*) as transaction_count,
                AVG(amount) as avg_amount
            FROM transactions
            GROUP BY age_group
        '''
        
        cursor = self.conn.cursor()
        
        # Clear existing summary data
        cursor.execute('DELETE FROM spending_summary')
        
        # Execute queries
        cursor.execute(monthly_category_query)
        cursor.execute(state_spending_query)
        cursor.execute(age_group_query)
        
        self.conn.commit()
        print("✅ Spending summary created using SQL aggregations")
        
    def execute_sql_query(self, query, params=None):
        """Execute a custom SQL query and return results as DataFrame"""
        try:
            if params:
                df = pd.read_sql_query(query, self.conn, params=params)
            else:
                df = pd.read_sql_query(query, self.conn)
            return df
        except Exception as e:
            print(f"❌ SQL Query Error: {e}")
            return None
            
    def get_top_spending_categories(self, limit=10):
        """Get top spending categories using SQL"""
        query = '''
            SELECT 
                category,
                SUM(amount) as total_spending,
                COUNT(*) as transaction_count,
                AVG(amount) as avg_transaction
            FROM transactions
            GROUP BY category
            ORDER BY total_spending DESC
            LIMIT ?
        '''
        return self.execute_sql_query(query, params=(limit,))
        
    def get_monthly_trends(self):
        """Get monthly spending trends using SQL"""
        query = '''
            SELECT 
                strftime('%Y-%m', date) as month,
                SUM(amount) as total_spending,
                COUNT(*) as transaction_count,
                AVG(amount) as avg_transaction
            FROM transactions
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month
        '''
        return self.execute_sql_query(query)
        
    def get_state_comparison(self):
        """Compare spending across states using SQL"""
        query = '''
            SELECT 
                state,
                SUM(amount) as total_spending,
                COUNT(*) as transaction_count,
                AVG(amount) as avg_transaction,
                COUNT(DISTINCT customer_id) as unique_customers
            FROM transactions
            GROUP BY state
            ORDER BY total_spending DESC
        '''
        return self.execute_sql_query(query)
        
    def get_customer_segments(self):
        """Analyze customer segments using SQL"""
        query = '''
            SELECT 
                age_group,
                gender,
                card_type,
                COUNT(DISTINCT customer_id) as customer_count,
                SUM(amount) as total_spending,
                AVG(amount) as avg_transaction
            FROM transactions
            GROUP BY age_group, gender, card_type
            ORDER BY total_spending DESC
        '''
        return self.execute_sql_query(query)
        
    def get_merchant_analysis(self, limit=15):
        """Analyze top merchants using SQL"""
        query = '''
            SELECT 
                merchant_id,
                COUNT(*) as transaction_count,
                SUM(amount) as total_spending,
                AVG(amount) as avg_transaction
            FROM transactions
            GROUP BY merchant_id
            ORDER BY total_spending DESC
            LIMIT ?
        '''
        return self.execute_sql_query(query, params=(limit,))
        
    def close_connection(self):
        """Close database connection"""
        self.conn.close()
        print("✅ Database connection closed")

def main():
    """Main function to demonstrate SQL functionality"""
    print("🚀 Setting up SQL Database for Consumer Spending Analysis")
    print("=" * 60)
    
    # Initialize database
    db = SQLDatabase()
    
    # Create tables
    db.create_tables()
    
    # Load data
    db.load_data_to_sql()
    
    print("\n📊 SQL Analysis Results:")
    print("=" * 40)
    
    # Top spending categories
    print("\n1. Top Spending Categories:")
    top_categories = db.get_top_spending_categories(5)
    if top_categories is not None:
        print(top_categories.to_string(index=False))
    
    # Monthly trends
    print("\n2. Monthly Spending Trends:")
    monthly_trends = db.get_monthly_trends()
    if monthly_trends is not None:
        print(monthly_trends.to_string(index=False))
    
    # State comparison
    print("\n3. State-wise Spending Comparison:")
    state_comparison = db.get_state_comparison()
    if state_comparison is not None:
        print(state_comparison.to_string(index=False))
    
    # Customer segments
    print("\n4. Customer Segment Analysis:")
    customer_segments = db.get_customer_segments()
    if customer_segments is not None:
        print(customer_segments.to_string(index=False))
    
    # Close connection
    db.close_connection()
    
    print("\n✅ SQL Database setup and analysis complete!")

if __name__ == "__main__":
    main() 