# Updated Project Structure:
etf_dashboard/
├── app.py                    # Main Flask application (streamlined)
├── config.py                 # Configuration settings
├── requirements.txt          # Dependencies
├── database/
│   ├── __init__.py
│   ├── db_manager.py         # DuckDB operations & data management
│   └── models.py             # Data models & validation
├── services/
│   ├── __init__.py
│   ├── etf_service.py        # ETF business logic & orchestration
│   └── data_service.py       # External data fetching (yfinance)
├── utils/
│   ├── __init__.py
│   ├── indicators.py         # Technical indicators (RSI, MACD, etc.)
│   └── charts.py             # Interactive chart generation (Altair)
├── templates/
│   ├── dashboard.html        # Main dashboard
│   └── etf_detail.html       # Individual ETF details
├── data/
│   └── etf_data.db          # DuckDB database file (auto-created)
├── ETF_list_ETFdb_2025.csv  # Your existing ETF list (optional)
└── 100ETFS_info.pkl         # Your existing ETF info (optional)

# Setup Instructions:

## 1. Install dependencies:
```bash
pip install -r requirements.txt
```

## 2. Create the project structure:
```bash
mkdir -p etf_dashboard/{database,services,utils,templates,data}
touch etf_dashboard/{database,services,utils}/__init__.py
```

## 3. Copy your existing files (optional):
- Place your `ETF_list_ETFdb_2025.csv` in the root directory
- Place your `100ETFS_info.pkl` in the root directory

## 4. Run the application:
```bash
python app.py
```

## 5. First-time setup:
- The app will automatically create the DuckDB database
- ETF info will be populated from your CSV/pickle files if available
- If files are missing, it will use a default list of popular ETFs

## Key Features:

### 🚀 **Smart Data Management:**
- **Local DuckDB Storage**: Each ETF gets its own table for efficient queries
- **Intelligent Fetching**: Only fetches missing data, not full refreshes
- **Data Quality Validation**: Ensures data integrity and completeness
- **Automatic Gap Detection**: Identifies and fills missing trading days

### 📊 **Interactive Dashboards:**
- **Overview Dashboard**: Shows all ETFs with color-coded RSI levels
- **Individual ETF Pages**: Detailed analysis with multiple chart types
- **Real-time Filtering**: Customizable RSI thresholds and time periods
- **Responsive Design**: Works on desktop and mobile

### 📈 **Advanced Charting:**
- **Price Charts**: With moving averages and trend lines
- **RSI Charts**: With overbought/oversold highlighting
- **Volume Analysis**: Volume patterns and RSI correlation
- **MACD Indicators**: For trend analysis
- **Candlestick Charts**: Full OHLC visualization

### ⚡ **Performance Optimized:**
- **Modular Architecture**: Clean separation of concerns
- **Database Caching**: Fast local data access
- **Rate Limiting**: Respects API limits
- **Error Handling**: Graceful fallbacks and recovery

### 🛠 **Developer Features:**
- **Comprehensive Logging**: Track all operations
- **Health Check API**: Monitor system status
- **Force Refresh**: Manual data updates when needed
- **Data Quality Reports**: Validate data integrity

## API Endpoints:
- `GET /` - Main dashboard
- `GET /etf/<ticker>` - Individual ETF page
- `GET /api/overview` - Overview data (JSON)
- `GET /api/etf/<ticker>` - ETF details (JSON)
- `GET /api/refresh/<ticker>` - Force refresh ETF data
- `GET /api/health` - System health check

## Customization Options:
- **RSI Periods**: Modify in `config.py`
- **Chart Themes**: Change Altair themes
- **Database Location**: Set via environment variable
- **ETF Lists**: Add/remove tickers easily
- **Refresh Intervals**: Configurable data update frequency

## Database Schema:
- **ETF Data Tables**: `etf_{ticker}_data` (OHLCV + indicators)
- **ETF Info Table**: `etf_info` (metadata, AUM, descriptions)
- **Refresh Log**: `data_refresh_log` (audit trail)

This modular architecture makes it easy to:
- Add new technical indicators
- Integrate additional data sources
- Create custom alerts and notifications
- Scale to handle more ETFs
- Deploy to production environments