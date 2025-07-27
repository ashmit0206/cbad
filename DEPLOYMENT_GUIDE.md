# 🚀 Multi-Dashboard Deployment Guide

This guide will help you deploy both the ANZ Consumer Spending Dashboard and SQL Dashboard to various hosting platforms.

## 📊 Dashboards Included

1. **ANZ Consumer Spending Dashboard** (`/anz-dashboard/`)
   - Interactive analysis of 12,043 credit card transactions
   - Filtering by state, age group, and date range
   - Multiple visualizations and charts

2. **SQL Analysis Dashboard** (`/sql-dashboard/`)
   - Custom SQL query execution
   - Real-time database analysis
   - Thread-safe database connections

## 🛠️ Local Development

### Prerequisites
- Python 3.8+
- Virtual environment
- Required data files

### Setup
```bash
# Clone the repository
git clone <your-repo-url>
cd consumer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python multi_dashboard_app.py
```

### Access URLs
- **Home Page**: http://127.0.0.1:8050/
- **ANZ Dashboard**: http://127.0.0.1:8050/anz-dashboard/
- **SQL Dashboard**: http://127.0.0.1:8050/sql-dashboard/

## 🌐 Deployment Options

### 1. Heroku Deployment

#### Prerequisites
- Heroku account
- Heroku CLI installed

#### Steps
```bash
# Login to Heroku
heroku login

# Create Heroku app
heroku create your-app-name

# Add database addon (if needed)
heroku addons:create heroku-postgresql:hobby-dev

# Deploy
git add .
git commit -m "Initial deployment"
git push heroku main

# Open the app
heroku open
```

### 2. Railway Deployment

#### Steps
1. Connect your GitHub repository to Railway
2. Railway will automatically detect the Python app
3. Set environment variables if needed
4. Deploy automatically

### 3. Render Deployment

#### Steps
1. Connect your GitHub repository to Render
2. Create a new Web Service
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `gunicorn multi_dashboard_app:server`
5. Deploy

### 4. PythonAnywhere

#### Steps
1. Upload your files to PythonAnywhere
2. Create a virtual environment
3. Install requirements: `pip install -r requirements.txt`
4. Configure WSGI file
5. Set up web app

### 5. Vercel Deployment

#### Steps
1. Install Vercel CLI: `npm i -g vercel`
2. Create `vercel.json`:
```json
{
  "version": 2,
  "builds": [
    {
      "src": "multi_dashboard_app.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "multi_dashboard_app.py"
    }
  ]
}
```
3. Deploy: `vercel`

## 🔧 Configuration

### Environment Variables
- `PORT`: Port number (default: 8050)
- `HOST`: Host address (default: 127.0.0.1)
- `DEBUG`: Debug mode (default: True)

### Database Configuration
- The SQL dashboard uses SQLite by default
- For production, consider using PostgreSQL or MySQL
- Update database connection in `multi_dashboard_app.py`

## 📁 File Structure
```
consumer/
├── multi_dashboard_app.py    # Main application
├── requirements.txt          # Python dependencies
├── Procfile                 # Heroku configuration
├── runtime.txt              # Python version
├── data/
│   └── anz_cleaned.csv     # Data file
├── anz_consumer_data.db     # SQLite database
└── README.md               # Project documentation
```

## 🚀 Quick Deploy Commands

### Heroku
```bash
heroku create your-dashboard-app
git push heroku main
heroku open
```

### Railway
```bash
railway login
railway init
railway up
```

### Render
```bash
# Connect via GitHub and deploy through web interface
```

## 🔍 Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   pkill -f "python.*dashboard"
   ```

2. **Database connection errors**
   - Ensure `anz_consumer_data.db` exists
   - Check file permissions

3. **Missing dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Threading issues**
   - The app uses thread-safe database connections
   - Each query creates a new connection

## 📈 Performance Optimization

1. **Database Optimization**
   - Add indexes to frequently queried columns
   - Use connection pooling for production

2. **Caching**
   - Implement Redis for session storage
   - Cache frequently accessed data

3. **CDN**
   - Use CDN for static assets
   - Optimize image sizes

## 🔒 Security Considerations

1. **Environment Variables**
   - Store sensitive data in environment variables
   - Never commit API keys or passwords

2. **Input Validation**
   - Validate SQL queries before execution
   - Sanitize user inputs

3. **HTTPS**
   - Use HTTPS in production
   - Configure SSL certificates

## 📞 Support

For deployment issues:
1. Check the logs: `heroku logs --tail`
2. Verify environment variables
3. Test locally before deploying
4. Check platform-specific documentation

## 🎯 Next Steps

1. **Add Authentication**
   - Implement user login system
   - Add role-based access control

2. **Enhanced Analytics**
   - Add more interactive charts
   - Implement real-time data updates

3. **Mobile Optimization**
   - Make dashboards mobile-responsive
   - Add touch-friendly controls

4. **API Development**
   - Create REST API endpoints
   - Enable third-party integrations 