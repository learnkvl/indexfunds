# config.py - Configuration Settings
import os
from datetime import timedelta

class Config:
    # Database settings
    DATABASE_PATH = os.environ.get('DATABASE_PATH', 'data/etf_data.db')
    
    # Data refresh settings
    DATA_REFRESH_INTERVAL = timedelta(hours=1)  # Refresh data every hour
    FORCE_REFRESH_THRESHOLD = timedelta(minutes=15)  # Allow force refresh every 15 minutes
    
    # ETF data settings
    DEFAULT_ETF_LIST = [
        'SPY', 'QQQ', 'VTI', 'IWM', 'EFA', 'EEM', 'VEA', 'IEFA', 'AGG', 'BND',
        'VNQ', 'VTEB', 'VWO', 'SCHX', 'VXUS', 'ITOT', 'IXUS', 'IEMG', 'XLK', 'XLF'
    ]
    
    # Technical indicator settings
    RSI_PERIOD = 14
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30
    
    # Chart settings
    CHART_THEME = 'quartz'
    DEFAULT_PERIOD = '6mo'
    AVAILABLE_PERIODS = ['1mo', '3mo', '6mo', '1y', '2y', '5y']
    
    # API settings
    MAX_ETFS_OVERVIEW = 20  # Limit number of ETFs in overview for performance
    REQUEST_TIMEOUT = 30  # Timeout for external API calls
    MAX_ETFS_FILTER = 100  # Limit ETFs processed per filter request
    
    # File paths
    ETF_LIST_CSV = 'static/ETF_list_ETFdb_2025.csv'
    ETF_INFO_PICKLE = '100ETFS_info.pkl'
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    
    # === SUGGESTED ADDITIONS ===
    
    # Flask settings (for production deployment)
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Rate limiting (to prevent API abuse)
    RATE_LIMIT_DELAY = 0.1  # Seconds between Yahoo Finance requests
    
    # Additional technical indicators
    SMA_SHORT_PERIOD = 20
    SMA_LONG_PERIOD = 50
    MACD_FAST_PERIOD = 12
    MACD_SLOW_PERIOD = 26
    MACD_SIGNAL_PERIOD = 9
    
    # Data quality settings
    MIN_DATA_POINTS = 10  # Minimum data points required for analysis
    MAX_DATA_AGE_DAYS = 7  # Consider data stale after this many days
    
    # Error handling
    MAX_RETRIES = 3  # For failed API calls
    RETRY_DELAY = 1.0  # Seconds to wait between retries
    
    @classmethod
    def get_etf_table_name(cls, ticker):
        """Generate table name for ETF data"""
        return f"etf_{ticker.lower()}_data"
    
    @classmethod
    def get_etf_info_table_name(cls):
        """Get table name for ETF metadata"""
        return "etf_info"