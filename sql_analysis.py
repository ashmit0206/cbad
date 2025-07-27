import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sql_database import SQLDatabase
import os

class SQLAnalysis:
    def __init__(self):
        """Initialize SQL analysis with database connection"""
        self.db = SQLDatabase()
        
    def run_advanced_sql_queries(self):
        """Run advanced SQL queries for comprehensive analysis"""
        print("🔍 Running Advanced SQL Analysis")
        print("=" * 50)
        
        # 1. Complex JOIN query - Customer spending with demographics
        print("\n1. Customer Spending Analysis with Demographics:")
        customer_analysis_query = '''
            SELECT 
                cd.age_group,
                cd.gender,
                cd.state,
                COUNT(DISTINCT t.customer_id) as customer_count,
                SUM(t.amount) as total_spending,
                AVG(t.amount) as avg_transaction,
                COUNT(t.id) as transaction_count
            FROM customer_demographics cd
            JOIN transactions t ON cd.customer_id = t.customer_id
            GROUP BY cd.age_group, cd.gender, cd.state
            ORDER BY total_spending DESC
            LIMIT 10
        '''
        customer_analysis = self.db.execute_sql_query(customer_analysis_query)
        if customer_analysis is not None:
            print(customer_analysis.to_string(index=False))
        
        # 2. Window functions - Rank spending by category and state
        print("\n2. Top Spending Categories by State (Ranked):")
        ranked_spending_query = '''
            SELECT 
                state,
                category,
                total_spending,
                RANK() OVER (PARTITION BY state ORDER BY total_spending DESC) as rank_in_state
            FROM (
                SELECT 
                    state,
                    category,
                    SUM(amount) as total_spending
                FROM transactions
                GROUP BY state, category
            )
            WHERE rank_in_state <= 3
            ORDER BY state, rank_in_state
        '''
        ranked_spending = self.db.execute_sql_query(ranked_spending_query)
        if ranked_spending is not None:
            print(ranked_spending.to_string(index=False))
        
        # 3. Subquery - High-value customers
        print("\n3. High-Value Customers (Above Average Spending):")
        high_value_customers_query = '''
            SELECT 
                customer_id,
                age_group,
                gender,
                state,
                total_spending,
                transaction_count,
                avg_transaction
            FROM (
                SELECT 
                    customer_id,
                    SUM(amount) as total_spending,
                    COUNT(*) as transaction_count,
                    AVG(amount) as avg_transaction
                FROM transactions
                GROUP BY customer_id
            ) customer_summary
            JOIN customer_demographics cd ON customer_summary.customer_id = cd.customer_id
            WHERE total_spending > (
                SELECT AVG(total_spending) 
                FROM (
                    SELECT customer_id, SUM(amount) as total_spending
                    FROM transactions
                    GROUP BY customer_id
                )
            )
            ORDER BY total_spending DESC
            LIMIT 10
        '''
        high_value_customers = self.db.execute_sql_query(high_value_customers_query)
        if high_value_customers is not None:
            print(high_value_customers.to_string(index=False))
        
        # 4. CASE statements - Spending categories analysis
        print("\n4. Spending Category Analysis with CASE Statements:")
        category_analysis_query = '''
            SELECT 
                category,
                COUNT(*) as transaction_count,
                SUM(amount) as total_spending,
                AVG(amount) as avg_transaction,
                CASE 
                    WHEN AVG(amount) > 100 THEN 'High-Value'
                    WHEN AVG(amount) > 50 THEN 'Medium-Value'
                    ELSE 'Low-Value'
                END as value_category,
                CASE 
                    WHEN COUNT(*) > 1000 THEN 'High-Volume'
                    WHEN COUNT(*) > 500 THEN 'Medium-Volume'
                    ELSE 'Low-Volume'
                END as volume_category
            FROM transactions
            GROUP BY category
            ORDER BY total_spending DESC
        '''
        category_analysis = self.db.execute_sql_query(category_analysis_query)
        if category_analysis is not None:
            print(category_analysis.to_string(index=False))
        
        # 5. Date functions - Monthly trends with year-over-year comparison
        print("\n5. Monthly Spending Trends:")
        monthly_trends_query = '''
            SELECT 
                strftime('%Y-%m', date) as month,
                SUM(amount) as total_spending,
                COUNT(*) as transaction_count,
                AVG(amount) as avg_transaction,
                LAG(SUM(amount)) OVER (ORDER BY strftime('%Y-%m', date)) as prev_month_spending,
                (SUM(amount) - LAG(SUM(amount)) OVER (ORDER BY strftime('%Y-%m', date))) as month_over_month_change
            FROM transactions
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month
        '''
        monthly_trends = self.db.execute_sql_query(monthly_trends_query)
        if monthly_trends is not None:
            print(monthly_trends.to_string(index=False))
        
        # 6. Aggregation with HAVING - Top performing states
        print("\n6. Top Performing States (Above Average):")
        top_states_query = '''
            SELECT 
                state,
                SUM(amount) as total_spending,
                COUNT(*) as transaction_count,
                AVG(amount) as avg_transaction,
                COUNT(DISTINCT customer_id) as unique_customers
            FROM transactions
            GROUP BY state
            HAVING total_spending > (
                SELECT AVG(total_spending) 
                FROM (
                    SELECT state, SUM(amount) as total_spending
                    FROM transactions
                    GROUP BY state
                )
            )
            ORDER BY total_spending DESC
        '''
        top_states = self.db.execute_sql_query(top_states_query)
        if top_states is not None:
            print(top_states.to_string(index=False))
        
        # 7. Complex analysis - Customer lifetime value
        print("\n7. Customer Lifetime Value Analysis:")
        customer_lifetime_query = '''
            SELECT 
                age_group,
                gender,
                card_type,
                COUNT(DISTINCT customer_id) as customer_count,
                AVG(total_spending) as avg_lifetime_value,
                SUM(total_spending) as total_lifetime_value,
                AVG(transaction_count) as avg_transactions_per_customer
            FROM (
                SELECT 
                    customer_id,
                    SUM(amount) as total_spending,
                    COUNT(*) as transaction_count
                FROM transactions
                GROUP BY customer_id
            ) customer_metrics
            JOIN customer_demographics cd ON customer_metrics.customer_id = cd.customer_id
            GROUP BY age_group, gender, card_type
            ORDER BY avg_lifetime_value DESC
        '''
        customer_lifetime = self.db.execute_sql_query(customer_lifetime_query)
        if customer_lifetime is not None:
            print(customer_lifetime.to_string(index=False))
    
    def create_sql_visualizations(self):
        """Create visualizations from SQL query results"""
        print("\n📊 Creating SQL-Based Visualizations")
        print("=" * 40)
        
        # Set up the plot style
        plt.style.use('default')
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('SQL-Based Consumer Spending Analysis', fontsize=16, fontweight='bold')
        
        # 1. Top spending categories
        top_categories = self.db.get_top_spending_categories(8)
        if top_categories is not None:
            axes[0, 0].barh(top_categories['category'], top_categories['total_spending'])
            axes[0, 0].set_title('Top Spending Categories')
            axes[0, 0].set_xlabel('Total Spending ($)')
            axes[0, 0].invert_yaxis()
        
        # 2. State comparison
        state_comparison = self.db.get_state_comparison()
        if state_comparison is not None:
            axes[0, 1].bar(state_comparison['state'], state_comparison['total_spending'])
            axes[0, 1].set_title('Total Spending by State')
            axes[0, 1].set_xlabel('State')
            axes[0, 1].set_ylabel('Total Spending ($)')
            axes[0, 1].tick_params(axis='x', rotation=45)
        
        # 3. Monthly trends
        monthly_trends = self.db.get_monthly_trends()
        if monthly_trends is not None:
            axes[1, 0].plot(monthly_trends['month'], monthly_trends['total_spending'], marker='o')
            axes[1, 0].set_title('Monthly Spending Trends')
            axes[1, 0].set_xlabel('Month')
            axes[1, 0].set_ylabel('Total Spending ($)')
            axes[1, 0].tick_params(axis='x', rotation=45)
        
        # 4. Customer segments
        customer_segments = self.db.get_customer_segments()
        if customer_segments is not None:
            # Group by age_group for visualization
            age_group_spending = customer_segments.groupby('age_group')['total_spending'].sum()
            axes[1, 1].pie(age_group_spending.values, labels=age_group_spending.index, autopct='%1.1f%%')
            axes[1, 1].set_title('Spending Distribution by Age Group')
        
        plt.tight_layout()
        plt.savefig('sql_analysis_visualizations.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("✅ SQL analysis visualizations saved as 'sql_analysis_visualizations.png'")
    
    def generate_sql_report(self):
        """Generate a comprehensive SQL analysis report"""
        print("\n📋 Generating SQL Analysis Report")
        print("=" * 40)
        
        report = []
        report.append("# SQL-Based Consumer Spending Analysis Report")
        report.append("=" * 50)
        report.append("")
        
        # Database statistics
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM transactions")
        total_transactions = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT customer_id) FROM transactions")
        unique_customers = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(amount) FROM transactions")
        total_spending = cursor.fetchone()[0]
        
        report.append(f"## Database Overview")
        report.append(f"- Total Transactions: {total_transactions:,}")
        report.append(f"- Unique Customers: {unique_customers:,}")
        report.append(f"- Total Spending: ${total_spending:,.2f}")
        report.append("")
        
        # Top categories
        top_categories = self.db.get_top_spending_categories(5)
        if top_categories is not None:
            report.append("## Top Spending Categories")
            for _, row in top_categories.iterrows():
                report.append(f"- {row['category']}: ${row['total_spending']:,.2f} ({row['transaction_count']} transactions)")
            report.append("")
        
        # State analysis
        state_comparison = self.db.get_state_comparison()
        if state_comparison is not None:
            report.append("## State-wise Spending Analysis")
            for _, row in state_comparison.head(5).iterrows():
                report.append(f"- {row['state']}: ${row['total_spending']:,.2f} ({row['unique_customers']} customers)")
            report.append("")
        
        # Customer segments
        customer_segments = self.db.get_customer_segments()
        if customer_segments is not None:
            report.append("## Customer Segment Analysis")
            for _, row in customer_segments.head(5).iterrows():
                report.append(f"- {row['age_group']} {row['gender']} ({row['card_type']}): ${row['total_spending']:,.2f}")
            report.append("")
        
        # Save report
        with open('sql_analysis_report.md', 'w') as f:
            f.write('\n'.join(report))
        
        print("✅ SQL analysis report saved as 'sql_analysis_report.md'")
    
    def close(self):
        """Close database connection"""
        self.db.close_connection()

def main():
    """Main function to run SQL analysis"""
    print("🚀 Starting SQL-Based Consumer Spending Analysis")
    print("=" * 60)
    
    # Initialize analysis
    analysis = SQLAnalysis()
    
    # Run advanced SQL queries
    analysis.run_advanced_sql_queries()
    
    # Create visualizations
    analysis.create_sql_visualizations()
    
    # Generate report
    analysis.generate_sql_report()
    
    # Close connection
    analysis.close()
    
    print("\n✅ SQL Analysis Complete!")
    print("📁 Generated files:")
    print("   - sql_analysis_visualizations.png")
    print("   - sql_analysis_report.md")
    print("   - anz_consumer_data.db (SQLite database)")

if __name__ == "__main__":
    main() 