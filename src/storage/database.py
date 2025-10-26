"""SQLite database for analytics storage"""
import sqlite3
import logging
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path

from config.settings import DATABASE_PATH

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnalyticsDatabase:
    """SQLite database for storing analytics data"""
    
    def __init__(self, db_path: Path = DATABASE_PATH):
        self.db_path = db_path
        self.conn = None
        self._init_database()
    
    def _init_database(self):
        """Initialize database and create tables"""
        self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        
        cursor = self.conn.cursor()
        
        # Events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                user_id TEXT,
                session_id TEXT,
                product_id TEXT,
                product_name TEXT,
                product_price REAL,
                category TEXT,
                quantity INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Purchases table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                transaction_id TEXT PRIMARY KEY,
                event_id TEXT,
                timestamp TEXT NOT NULL,
                user_id TEXT,
                session_id TEXT,
                total_amount REAL NOT NULL,
                payment_method TEXT,
                shipping_country TEXT,
                is_anomaly BOOLEAN DEFAULT 0,
                items TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Analytics aggregations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analytics_hourly (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hour_timestamp TEXT NOT NULL,
                total_revenue REAL DEFAULT 0,
                total_purchases INTEGER DEFAULT 0,
                total_events INTEGER DEFAULT 0,
                unique_users INTEGER DEFAULT 0,
                avg_order_value REAL DEFAULT 0,
                conversion_rate REAL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(hour_timestamp)
            )
        """)
        
        # Anomalies table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS anomalies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT,
                transaction_id TEXT,
                timestamp TEXT NOT NULL,
                anomaly_type TEXT,
                anomaly_score REAL,
                details TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_user_id ON events(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_purchases_timestamp ON purchases(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_anomalies_timestamp ON anomalies(timestamp)")
        
        self.conn.commit()
        logger.info("Database initialized successfully")
    
    def insert_event(self, event: Dict[str, Any]):
        """Insert an event into the database"""
        cursor = self.conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO events 
                (event_id, event_type, timestamp, user_id, session_id, 
                 product_id, product_name, product_price, category, quantity)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event.get('event_id'),
                event.get('event_type'),
                event.get('timestamp'),
                event.get('user_id'),
                event.get('session_id'),
                event.get('product_id'),
                event.get('product_name'),
                event.get('product_price'),
                event.get('category'),
                event.get('quantity')
            ))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Error inserting event: {e}")
            self.conn.rollback()
    
    def insert_purchase(self, purchase: Dict[str, Any]):
        """Insert a purchase into the database"""
        import json
        cursor = self.conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO purchases 
                (transaction_id, event_id, timestamp, user_id, session_id,
                 total_amount, payment_method, shipping_country, is_anomaly, items)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                purchase.get('transaction_id'),
                purchase.get('event_id'),
                purchase.get('timestamp'),
                purchase.get('user_id'),
                purchase.get('session_id'),
                purchase.get('total_amount'),
                purchase.get('payment_method'),
                purchase.get('shipping_country'),
                purchase.get('is_anomaly', False),
                json.dumps(purchase.get('items', []))
            ))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Error inserting purchase: {e}")
            self.conn.rollback()
    
    def insert_anomaly(self, anomaly: Dict[str, Any]):
        """Insert an anomaly record"""
        import json
        cursor = self.conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO anomalies 
                (event_id, transaction_id, timestamp, anomaly_type, anomaly_score, details)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                anomaly.get('event_id'),
                anomaly.get('transaction_id'),
                anomaly.get('timestamp'),
                anomaly.get('anomaly_type'),
                anomaly.get('anomaly_score'),
                json.dumps(anomaly.get('details', {}))
            ))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Error inserting anomaly: {e}")
            self.conn.rollback()
    
    def get_recent_events(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent events"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM events 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_hourly_analytics(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get hourly analytics from purchases table"""
        cursor = self.conn.cursor()
        
        # Get hourly revenue from purchases table
        cursor.execute("""
            SELECT 
                strftime('%Y-%m-%d %H:00:00', timestamp) as hour_timestamp,
                SUM(total_amount) as total_revenue,
                COUNT(*) as total_purchases,
                COUNT(DISTINCT user_id) as unique_users
            FROM purchases 
            WHERE timestamp >= datetime('now', '-{} hours')
            GROUP BY strftime('%Y-%m-%d %H:00:00', timestamp)
            ORDER BY hour_timestamp DESC
        """.format(hours))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'hour_timestamp': row[0],
                'total_revenue': row[1] or 0.0,
                'total_purchases': row[2] or 0,
                'unique_users': row[3] or 0,
                'avg_order_value': (row[1] / row[2]) if row[2] > 0 else 0.0
            })
        
        return results
    
    def get_recent_purchases_by_minute(self, minutes: int = 30) -> List[Dict[str, Any]]:
        """Get purchases grouped by minute for recent activity"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                strftime('%Y-%m-%d %H:%M:00', timestamp) as minute_timestamp,
                SUM(total_amount) as revenue,
                COUNT(*) as purchases
            FROM purchases 
            WHERE timestamp >= datetime('now', '-{} minutes')
            GROUP BY strftime('%Y-%m-%d %H:%M:00', timestamp)
            ORDER BY minute_timestamp DESC
        """.format(minutes))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'minute_timestamp': row[0],
                'revenue': row[1] or 0.0,
                'purchases': row[2] or 0
            })
        
        return results
    
    def get_total_revenue(self) -> float:
        """Get total revenue"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT SUM(total_amount) as total FROM purchases")
        result = cursor.fetchone()
        return result['total'] if result['total'] else 0.0
    
    def get_total_purchases(self) -> int:
        """Get total number of purchases"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM purchases")
        result = cursor.fetchone()
        return result['count']
    
    def get_unique_users_count(self) -> int:
        """Get count of unique users"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(DISTINCT user_id) as count FROM events")
        result = cursor.fetchone()
        return result['count']
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
