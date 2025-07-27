# Consumer Spending Analysis & Dashboard

## 📊 Project Overview

This project analyzes consumer spending data to identify key trends, seasonal behaviors, and spending patterns across demographics. The analysis includes both Python/Pandas operations and **SQL database operations** for comprehensive data exploration.

## 🎯 Key Features

- **Data Processing**: Advanced SQL-like operations with Pandas + **Actual SQL database operations**
- **Interactive Dashboards**: Multiple dashboard options (Dash, HTML, SQL Dashboard)
- **Data Visualization**: Static and interactive charts using Matplotlib, Seaborn, and Plotly
- **SQL Database**: **SQLite database with complex queries, JOINs, window functions, and subqueries**
- **Business Insights**: Customer segmentation, spending patterns, and regional analysis

## 📁 Project Structure

```
consumer/
├── data/
│   ├── anz.csv                 # Raw dataset (12,044 rows, 23 columns)
│   └── anz_cleaned.csv         # Cleaned dataset
├── notebooks/                  # Jupyter notebooks for analysis
├── dashboard/                  # Dashboard files
│   └── anz_interactive_dashboard.html
├── sql_database.py            # SQL database operations
├── sql_analysis.py            # Advanced SQL queries and analysis
├── sql_dashboard.py           # Interactive SQL dashboard
├── quick_analysis.py          # Initial data exploration
├── dashboard_prep.py          # Static visualizations
├── interactive_dashboard.py   # Dash interactive dashboard
├── create_html_dashboard.py   # Standalone HTML dashboard
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## Tech Stack

- **Python**: Pandas, NumPy, Matplotlib, Seaborn
- **SQL**: **SQLite database with SQLAlchemy ORM**
- **Visualization**: Plotly, Dash
- **BI Tools**: Tableau/Power BI (data prepared for export)
- **Development**: Jupyter Notebook, Virtual Environment

## Setup Instructions

### 1. Environment Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Data Setup
```bash
# Ensure your anz.csv file is in the data/ directory
# The script will automatically load it into the SQL database
```

### 3. Run Analysis

#### Option A: SQL Database Setup
```bash
# Set up SQL database and run analysis
python sql_database.py
```

#### Option B: Advanced SQL Analysis
```bash
# Run comprehensive SQL analysis with complex queries
python sql_analysis.py
```

#### Option C: Interactive SQL Dashboard
```bash
# Launch interactive SQL dashboard
python sql_dashboard.py
# Access at: http://127.0.0.1:8050
```

#### Option D: Original Python Analysis
```bash
# Quick data exploration
python quick_analysis.py

# Generate static visualizations
python dashboard_prep.py

# Launch interactive dashboard
python interactive_dashboard.py
# Access at: http://127.0.0.1:8050
```

##  SQL Database Features

### Database Schema
- **transactions**: Main transaction data with all spending records
- **customer_demographics**: Customer demographic information
- **spending_summary**: Aggregated spending data for quick analysis

### SQL Query Examples
```sql
-- Top spending categories
SELECT category, SUM(amount) as total_spending 
FROM transactions 
GROUP BY category 
ORDER BY total_spending DESC 
LIMIT 10

-- Customer segments with demographics
SELECT cd.age_group, cd.gender, COUNT(DISTINCT t.customer_id) as customers
FROM customer_demographics cd
JOIN transactions t ON cd.customer_id = t.customer_id
GROUP BY cd.age_group, cd.gender
ORDER BY customers DESC

-- High-value customers (above average spending)
SELECT customer_id, SUM(amount) as total_spending
FROM transactions 
GROUP BY customer_id 
HAVING total_spending > (SELECT AVG(total_spending) FROM (
    SELECT customer_id, SUM(amount) as total_spending 
    FROM transactions GROUP BY customer_id
))
```

### Advanced SQL Features
- **JOINs**: Customer demographics with transaction data
- **Window Functions**: Ranking and partitioning
- **Subqueries**: Complex filtering and calculations
- **CASE Statements**: Conditional logic and categorization
- **Aggregation**: GROUP BY with HAVING clauses
- **Date Functions**: Time-based analysis

## Dashboard Options

### 1. SQL Dashboard (`sql_dashboard.py`)
- **Custom SQL Query Interface**: Write and execute your own SQL queries
- **Pre-built Analysis**: Dropdown with common analysis types
- **Real-time Results**: Instant query execution and visualization
- **Database Statistics**: Live KPI cards showing database metrics

### 2. Interactive Dashboard (`interactive_dashboard.py`)
- **Filter Controls**: Date range, state, category filters
- **Multiple Visualizations**: Charts, graphs, and KPI cards
- **Real-time Updates**: Dynamic filtering and chart updates

### 3. HTML Dashboard (`create_html_dashboard.py`)
- **Standalone File**: No server required, open in any browser
- **Interactive Charts**: Plotly visualizations embedded in HTML
- **Portable**: Can be shared or deployed anywhere

## Dataset Information

- **Source**: ANZ Consumer Spending Data
- **Records**: 12,044 transactions
- **Columns**: 23 features including amount, category, state, customer demographics
- **Time Period**: Multi-month transaction data
- **Geography**: Australian states and territories

## Key Insights

### Business Impact
- **Customer Segmentation**: Identified high-value customer segments
- **Regional Analysis**: State-wise spending patterns and opportunities
- **Category Performance**: Top-performing spending categories
- **Seasonal Trends**: Monthly spending patterns and seasonality

### Technical Achievements
- **SQL Database**: Implemented full SQL database with complex queries
- **Data Pipeline**: End-to-end data processing from CSV to SQL to dashboard
- **Interactive Analysis**: Multiple dashboard options for different use cases
- **Scalable Architecture**: Modular design for easy extension

## Generated Files

After running the analysis, you'll have:
- `anz_consumer_data.db` - SQLite database with all data
- `sql_analysis_visualizations.png` - SQL analysis charts
- `sql_analysis_report.md` - Comprehensive SQL analysis report
- `anz_interactive_dashboard.html` - Standalone HTML dashboard
- Various PNG charts and CSV exports for Tableau/Power BI


## Contributing

Feel free to extend the analysis with additional SQL queries, new visualizations, or enhanced dashboard features!

---

**Note**: This project demonstrates both Python/Pandas data manipulation and **actual SQL database operations**, providing comprehensive experience with modern data analysis workflows. 