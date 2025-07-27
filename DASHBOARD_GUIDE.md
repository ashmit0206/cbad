# Interactive Dashboard Guide - ANZ Consumer Spending Analysis

## 🎯 Dashboard Overview

We've created **multiple interactive dashboard options** for your ANZ Consumer Spending Analysis project:

### 1. **Dash Interactive Dashboard** (Real-time)
- **File**: `interactive_dashboard.py`
- **Features**: Live filtering, real-time updates, professional UI
- **Access**: Run the script and open `http://127.0.0.1:8050`

### 2. **HTML Standalone Dashboard** (Shareable)
- **File**: `dashboard/anz_interactive_dashboard.html`
- **Features**: Self-contained, no server needed, easy to share
- **Access**: Open in any web browser

### 3. **Jupyter Notebook Dashboard** (Development)
- **File**: `jupyter_dashboard.ipynb`
- **Features**: Interactive widgets, code exploration, development-friendly
- **Access**: Run in Jupyter Notebook

## 🚀 How to Use Each Dashboard

### Option 1: Dash Interactive Dashboard

```bash
source venv/bin/activate
python interactive_dashboard.py
```

**Features:**
- ✅ **Real-time filtering** by state, age group, and date range
- ✅ **Interactive charts** that update based on filters
- ✅ **Professional UI** with KPI cards
- ✅ **6 different visualizations** in one dashboard
- ✅ **Responsive design** for different screen sizes

**Access:** Open your browser and go to `http://127.0.0.1:8050`

### Option 2: HTML Standalone Dashboard

```bash

open dashboard/anz_interactive_dashboard.html
```

**Features:**
- ✅ **No server required** - just open in browser
- ✅ **Easy to share** - send the HTML file to anyone
- ✅ **Professional styling** with CSS
- ✅ **All 6 visualizations** included
- ✅ **KPI summary cards** at the top

**Access:** Double-click the HTML file or drag it into your browser

### Option 3: Jupyter Notebook Dashboard

```bash

jupyter notebook jupyter_dashboard.ipynb
```

**Features:**
- ✅ **Interactive widgets** for filtering
- ✅ **Code exploration** - see how everything works
- ✅ **Development-friendly** - easy to modify and experiment
- ✅ **Step-by-step visualizations** with explanations

## 📊 Dashboard Components

### Key Performance Indicators (KPIs)
- **Total Transactions**: 12,043
- **Total Amount**: $2,263,284.20 AUD
- **Average Transaction**: $187.93 AUD
- **Unique Customers**: 100

### Interactive Visualizations

1. **Monthly Spending Trends**
   - Line chart showing spending over time
   - Filterable by state, age group, and date range

2. **State-wise Spending Distribution**
   - Bar chart of total spending by Australian state
   - NSW leads with $102,021.77

3. **Age Group Analysis**
   - Pie chart showing spending distribution by age
   - 18-25 age group dominates with highest volume

4. **Transaction Types**
   - Horizontal bar chart of top transaction types
   - SALES-POS is the most common type

5. **Daily Spending Pattern**
   - Line chart showing spending by day of week
   - Reveals weekly spending patterns

6. **Average Transaction by State**
   - Bar chart of average transaction amounts
   - Shows which states have higher-value transactions

## 🎨 Interactive Features

### Filters Available:
- **State Filter**: Filter by specific Australian states
- **Age Group Filter**: Filter by customer age groups
- **Date Range Filter**: Select specific time periods

### Chart Interactions:
- **Hover Effects**: See detailed information on hover
- **Zoom & Pan**: Interactive zooming and panning
- **Legend Toggle**: Show/hide specific data series
- **Download**: Save charts as PNG images

## 📈 Business Insights from Dashboard

### Geographic Insights:
- **NSW and VIC** dominate spending (45% of total)
- **ACT** has highest average transaction ($66.80)
- **Regional targeting** opportunities identified

### Demographic Insights:
- **18-25 age group** shows highest transaction volume
- **36-45 age group** has highest average transaction ($204.53)
- **Age-based marketing** strategies can be developed

### Transaction Insights:
- **SALES-POS** transactions are most common
- **Daily patterns** show consistent spending throughout week
- **Seasonal trends** visible in monthly data

## 🔧 Technical Implementation

### Technologies Used:
- **Dash**: Web framework for interactive dashboards
- **Plotly**: Interactive visualization library
- **Pandas**: Data processing and manipulation
- **HTML/CSS**: Professional styling and layout

### Data Processing:
- **12,043 transactions** processed and cleaned
- **23 columns** of rich transaction data
- **Feature engineering** for age groups and segments
- **Time-series analysis** for trends

## 📋 Portfolio Integration

### For Resume:
- **"Built interactive dashboard with real-time filtering capabilities"**
- **"Created professional visualizations using Dash and Plotly"**
- **"Developed shareable HTML dashboard for stakeholder presentation"**

### For Interviews:
- **"Demonstrated end-to-end data pipeline from raw data to interactive dashboard"**
- **"Implemented user-friendly filtering and visualization features"**
- **"Created multiple dashboard formats for different use cases"**

## 🚀 Next Steps

### Enhancements:
1. **Add more filters** (transaction type, customer segments)
2. **Implement drill-down** capabilities
3. **Add predictive analytics** features
4. **Create automated reporting** functionality

### Deployment:
1. **Deploy to cloud** (Heroku, AWS, etc.)
2. **Add user authentication**
3. **Implement real-time data updates**
4. **Create mobile-responsive design**

## 📁 File Structure

```
consumer/
├── interactive_dashboard.py          # Dash interactive dashboard
├── create_html_dashboard.py         # HTML dashboard generator
├── jupyter_dashboard.ipynb         # Jupyter notebook version
├── dashboard/
│   ├── anz_interactive_dashboard.html  # Standalone HTML dashboard
│   ├── monthly_spending.csv        # Data for Tableau/Power BI
│   ├── state_spending.csv          # Regional data
│   ├── age_group_spending.csv      # Demographic data
│   ├── transaction_types.csv       # Transaction analysis
│   ├── customer_segments.csv       # Customer segmentation
│   └── key_performance_indicators.csv  # KPI data
└── data/
    ├── anz.csv                     # Original dataset
    └── anz_cleaned.csv            # Processed data
```

## ✅ Success Metrics

- **✅ Interactive Dashboard**: Real-time filtering and updates
- **✅ Professional UI**: Clean, modern design
- **✅ Multiple Formats**: Dash, HTML, and Jupyter versions
- **✅ Business Insights**: Actionable data visualizations
- **✅ Portfolio Ready**: Professional-grade implementation
- **✅ Shareable**: Easy to share with stakeholders

---

**Your interactive dashboard is ready! Choose the format that best suits your needs and start exploring the data!** 🎯 