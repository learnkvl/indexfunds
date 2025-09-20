# database/db_manager.py - Enhanced Database Manager for New Technical Indicators

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import os
import duckdb
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class Config:
    @staticmethod
    def get_etf_table_name(ticker: str) -> str:
        # Replace invalid characters for DuckDB table names
        return f"etf_{ticker.lower().replace('-', '_')}_data"

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.ensure_database_directory()
        self.init_database()
    
    def ensure_database_directory(self):
        """Create database directory if it doesn't exist"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    def init_database(self):
        """Initialize database and create tables"""
        try:
            with duckdb.connect(self.db_path) as conn:
                # Create ETF info table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS etf_info (
                        ticker VARCHAR PRIMARY KEY,
                        name VARCHAR,
                        aum BIGINT,
                        description TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Create data refresh log table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS data_refresh_log (
                        ticker VARCHAR,
                        refresh_type VARCHAR,
                        start_date DATE,
                        end_date DATE,
                        records_count INTEGER,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        PRIMARY KEY (ticker, refresh_type, start_date, end_date)
                    )
                """)
                
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def check_connection(self) -> bool:
        """Check if database connection is working"""
        try:
            with duckdb.connect(self.db_path) as conn:
                conn.execute("SELECT 1")
                return True
        except Exception as e:
            logger.error(f"Database connection check failed: {e}")
            return False
    
    def create_etf_table(self, ticker: str):
        """Create table for specific ETF data with enhanced technical indicators"""
        table_name = Config.get_etf_table_name(ticker)
        
        try:
            with duckdb.connect(self.db_path) as conn:
                conn.execute(f"""
                    CREATE TABLE IF NOT EXISTS {table_name} (
                        date DATE PRIMARY KEY,
                        open DOUBLE,
                        high DOUBLE,
                        low DOUBLE,
                        close DOUBLE,
                        volume BIGINT,
                        adj_close DOUBLE,
                        
                        -- Basic RSI indicators
                        rsi DOUBLE,
                        rsi_vol DOUBLE,
                        
                        -- Enhanced Moving averages for signal generation
                        sma_20 DOUBLE,
                        sma_50 DOUBLE,
                        ema_12 DOUBLE,
                        ema_26 DOUBLE,
                        ema_50 DOUBLE,           -- Critical for Golden Cross
                        ema_200 DOUBLE,          -- Critical for Death Cross
                        
                        -- MACD system (essential for momentum signals)
                        macd DOUBLE,
                        macd_signal DOUBLE,
                        macd_histogram DOUBLE,
                        
                        -- Trend indicators
                        supertrend DOUBLE,
                        parabolic_sar DOUBLE,
                        
                        -- Strength and momentum indicators
                        adx DOUBLE,              -- Trend strength
                        
                        -- Ichimoku components
                        tenkan_sen DOUBLE,
                        kijun_sen DOUBLE,
                        senkou_span_a DOUBLE,
                        senkou_span_b DOUBLE,
                        chikou_span DOUBLE,
                        
                        -- Additional indicators
                        linear_regression DOUBLE,
                        
                        -- Bollinger Bands
                        bb_upper DOUBLE,
                        bb_middle DOUBLE,
                        bb_lower DOUBLE,
                        
                        -- Volatility
                        atr DOUBLE,
                        
                        -- Stochastic
                        stoch_k DOUBLE,
                        stoch_d DOUBLE,
                        
                        -- Williams %R
                        williams_r DOUBLE,
                        
                        -- Rate of change and momentum
                        roc DOUBLE,
                        momentum DOUBLE,
                        
                        -- Volume indicators (critical for signal confirmation)
                        volume_sma DOUBLE,
                        
                        -- Enhanced trading signal
                        signal VARCHAR,
                        
                        -- Metadata
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                logger.info(f"Created/updated table for {ticker} with enhanced technical indicators")
                
        except Exception as e:
            logger.error(f"Error creating table for {ticker}: {e}")
            raise

    def insert_etf_data(self, ticker: str, df: pd.DataFrame) -> int:
        """Insert ETF data into database with enhanced technical indicators"""
        if df.empty:
            return 0

        table_name = Config.get_etf_table_name(ticker)
        self.create_etf_table(ticker)

        try:
            with duckdb.connect(self.db_path) as conn:
                # Normalize column names
                df_clean = df.copy()
                df_clean.columns = df_clean.columns.str.lower()

                # Ensure 'date' exists
                if 'date' not in df_clean.columns:
                    df_clean.reset_index(inplace=True)
                    if 'date' not in df_clean.columns and 'Date' in df_clean.columns:
                        df_clean.rename(columns={'Date': 'date'}, inplace=True)

                # Remove duplicate dates (keep last)
                df_clean = df_clean.drop_duplicates(subset=['date'], keep='last')

                # Define all expected columns that match our enhanced schema
                expected_cols = [
                    "date", "open", "high", "low", "close", "volume", "adj_close",
                    "rsi", "rsi_vol", 
                    "sma_20", "sma_50", "ema_12", "ema_26", "ema_50", "ema_200",
                    "macd", "macd_signal", "macd_histogram", 
                    "supertrend", "parabolic_sar", "adx",
                    "tenkan_sen", "kijun_sen", "senkou_span_a", "senkou_span_b", "chikou_span",
                    "linear_regression", "bb_upper", "bb_middle", "bb_lower", "atr",
                    "stoch_k", "stoch_d", "williams_r", "roc", "momentum", "volume_sma", "signal"
                ]
                
                # Keep only existing columns from expected columns
                df_clean = df_clean[[col for col in expected_cols if col in df_clean.columns]]

                # Add metadata
                df_clean['created_at'] = datetime.now()
                df_clean['updated_at'] = datetime.now()

                # Register temporary table
                temp_table = f"temp_{table_name}_{int(datetime.now().timestamp())}"
                conn.register(temp_table, df_clean)

                # Delete old records for overlapping dates
                conn.execute(f"""
                    DELETE FROM {table_name}
                    WHERE date IN (SELECT date FROM {temp_table})
                """)

                # Insert new records
                cols_str = ", ".join(df_clean.columns)
                conn.execute(f"""
                    INSERT INTO {table_name} ({cols_str})
                    SELECT {cols_str} FROM {temp_table}
                """)

                # Count inserted rows
                result = conn.execute(f"SELECT COUNT(*) FROM {temp_table}").fetchone()
                inserted_count = result[0] if result else 0

                logger.info(f"Inserted {inserted_count} records for {ticker} with enhanced indicators")
                return inserted_count

        except Exception as e:
            logger.error(f"Error inserting enhanced data for {ticker}: {e}")
            return 0
            
    def get_etf_data(self, ticker: str, start_date: Optional[datetime] = None, 
                     end_date: Optional[datetime] = None) -> pd.DataFrame:
        """Retrieve ETF data from database"""
        table_name = Config.get_etf_table_name(ticker)
        
        try:
            with duckdb.connect(self.db_path) as conn:
                # Build query
                query = f"SELECT * FROM {table_name}"
                params = []
                
                where_conditions = []
                if start_date:
                    where_conditions.append("date >= ?")
                    params.append(start_date.date())
                
                if end_date:
                    where_conditions.append("date <= ?")
                    params.append(end_date.date())
                
                if where_conditions:
                    query += " WHERE " + " AND ".join(where_conditions)
                
                query += " ORDER BY date"
                
                df = conn.execute(query, params).df()
                
                if not df.empty:
                    df['date'] = pd.to_datetime(df['date'])
                    df.set_index('date', inplace=True)
                
                return df
                
        except Exception as e:
            if "does not exist" in str(e).lower():
                logger.info(f"Table for {ticker} doesn't exist yet")
                return pd.DataFrame()
            else:
                logger.error(f"Error retrieving data for {ticker}: {e}")
                raise
    
    def get_latest_date(self, ticker: str) -> Optional[datetime]:
        """Get the latest date for which we have data for an ETF"""
        table_name = Config.get_etf_table_name(ticker)
        
        try:
            with duckdb.connect(self.db_path) as conn:
                result = conn.execute(f"""
                    SELECT MAX(date) FROM {table_name}
                """).fetchone()
                
                if result and result[0]:
                    return pd.to_datetime(result[0])
                return None
                
        except Exception as e:
            if "does not exist" in str(e).lower():
                return None
            else:
                logger.error(f"Error getting latest date for {ticker}: {e}")
                return None
    
    def get_missing_dates(self, ticker: str, start_date: datetime, 
                         end_date: datetime) -> List[datetime]:
        """Find dates missing in the database for a given period"""
        existing_data = self.get_etf_data(ticker, start_date, end_date)
        
        if existing_data.empty:
            # Generate all business days in the range
            all_dates = pd.bdate_range(start=start_date, end=end_date)
            return all_dates.tolist()
        
        # Find gaps in existing data
        all_dates = pd.bdate_range(start=start_date, end=end_date)
        existing_dates = set(existing_data.index.date)
        missing_dates = [d for d in all_dates if d.date() not in existing_dates]
        
        return missing_dates
    
    def upsert_etf_info(self, ticker: str, name: str = None, aum: int = None, 
                       description: str = None):
        """Insert or update ETF metadata"""
        
        def clean_aum(aum_value):
            if isinstance(aum_value, str):
                # Remove $ sign, commas, spaces, and decimal part
                cleaned = aum_value.replace('$', '').replace(',', '').replace(' ', '').strip()
                if '.' in cleaned:
                    cleaned = cleaned.split('.')[0]
                try:
                    return int(cleaned)
                except Exception as e:
                    logger.error(f"Could not clean AUM value '{aum_value}': {e}")
                    return None
            return aum_value

        try:
            with duckdb.connect(self.db_path) as conn:
                # Clean aum before using
                if aum is not None:
                    aum = clean_aum(aum)

                # Check if record exists
                result = conn.execute("""
                    SELECT COUNT(*) FROM etf_info WHERE ticker = ?
                """, [ticker]).fetchone()
                exists = result[0] > 0 if result else False

                if exists:
                    # Update existing record
                    updates = []
                    params = []
                    if name is not None:
                        updates.append("name = ?")
                        params.append(name)
                    if aum is not None:
                        updates.append("aum = ?")
                        params.append(aum)
                    if description is not None:
                        updates.append("description = ?")
                        params.append(description)
                    if updates:
                        updates.append("updated_at = CURRENT_TIMESTAMP")
                        params.append(ticker)
                        query = f"""
                            UPDATE etf_info 
                            SET {', '.join(updates)}
                            WHERE ticker = ?
                        """
                        conn.execute(query, params)
                else:
                    # Insert new record
                    conn.execute("""
                        INSERT INTO etf_info (ticker, name, aum, description)
                        VALUES (?, ?, ?, ?)
                    """, [ticker, name, aum, description])

                logger.info(f"Updated ETF info for {ticker}")

        except Exception as e:
            logger.error(f"Error updating ETF info for {ticker}: {e}")
            raise
    
    def get_etf_info(self, ticker: str = None) -> pd.DataFrame:
        """Get ETF metadata"""
        try:
            with duckdb.connect(self.db_path) as conn:
                if ticker:
                    query = "SELECT * FROM etf_info WHERE ticker = ?"
                    params = [ticker]
                else:
                    query = "SELECT * FROM etf_info ORDER BY ticker"
                    params = []
                
                df = conn.execute(query, params).df()
                return df
                
        except Exception as e:
            if "does not exist" in str(e).lower():
                return pd.DataFrame()
            else:
                logger.error(f"Error getting ETF info: {e}")
                raise
    
    def log_data_refresh(self, ticker: str, refresh_type: str, start_date: datetime,
                        end_date: datetime, records_count: int):
        """Log data refresh activity"""
        try:
            with duckdb.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO data_refresh_log 
                    (ticker, refresh_type, start_date, end_date, records_count)
                    VALUES (?, ?, ?, ?, ?)
                """, [ticker, refresh_type, start_date.date(), end_date.date(), records_count])
                
        except Exception as e:
            logger.error(f"Error logging data refresh: {e}")
    
    def cleanup_old_logs(self, days_to_keep: int = 30):
        """Clean up old refresh logs"""
        try:
            with duckdb.connect(self.db_path) as conn:
                cutoff_date = datetime.now() - timedelta(days=days_to_keep)
                conn.execute("""
                    DELETE FROM data_refresh_log 
                    WHERE created_at < ?
                """, [cutoff_date])
                
        except Exception as e:
            logger.error(f"Error cleaning up old logs: {e}")

if __name__ == "__main__":
    # Test the enhanced database manager
    db = DatabaseManager("data/etf_data.db")
    print("Enhanced Database manager initialized successfully!")
    print(f"Connection test: {db.check_connection()}")