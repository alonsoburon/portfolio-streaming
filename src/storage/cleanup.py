"""Data cleanup and retention management"""
import logging
import os
import glob
from datetime import datetime, timedelta
from pathlib import Path
from typing import List

from config.settings import (
    DATABASE_PATH, PARQUET_DATA_DIR, MAX_DATABASE_SIZE_MB, 
    MAX_PARQUET_FILES, DATA_RETENTION_DAYS, CLEANUP_INTERVAL_HOURS
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataCleanup:
    """Manage data cleanup and retention policies"""
    
    def __init__(self):
        self.last_cleanup = datetime.now()
    
    def should_run_cleanup(self) -> bool:
        """Check if cleanup should run based on interval"""
        now = datetime.now()
        time_since_cleanup = now - self.last_cleanup
        return time_since_cleanup.total_seconds() >= (CLEANUP_INTERVAL_HOURS * 3600)
    
    def get_database_size_mb(self) -> float:
        """Get database size in MB"""
        if DATABASE_PATH.exists():
            size_bytes = DATABASE_PATH.stat().st_size
            return size_bytes / (1024 * 1024)  # Convert to MB
        return 0.0
    
    def cleanup_database(self):
        """Clean up old database records"""
        try:
            import sqlite3
            
            conn = sqlite3.connect(str(DATABASE_PATH))
            cursor = conn.cursor()
            
            # Calculate cutoff date
            cutoff_date = datetime.now() - timedelta(days=DATA_RETENTION_DAYS)
            cutoff_str = cutoff_date.isoformat()
            
            # Clean up old events
            cursor.execute("""
                DELETE FROM events 
                WHERE timestamp < ?
            """, (cutoff_str,))
            events_deleted = cursor.rowcount
            
            # Clean up old purchases
            cursor.execute("""
                DELETE FROM purchases 
                WHERE timestamp < ?
            """, (cutoff_str,))
            purchases_deleted = cursor.rowcount
            
            # Clean up old anomalies
            cursor.execute("""
                DELETE FROM anomalies 
                WHERE timestamp < ?
            """, (cutoff_str,))
            anomalies_deleted = cursor.rowcount
            
            # Clean up old analytics
            cursor.execute("""
                DELETE FROM analytics_hourly 
                WHERE hour_timestamp < ?
            """, (cutoff_str,))
            analytics_deleted = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            logger.info(f"Database cleanup: {events_deleted} events, {purchases_deleted} purchases, "
                       f"{anomalies_deleted} anomalies, {analytics_deleted} analytics deleted")
            
        except Exception as e:
            logger.error(f"Error cleaning database: {e}")
    
    def cleanup_parquet_files(self):
        """Clean up old parquet files"""
        try:
            if not PARQUET_DATA_DIR.exists():
                return
            
            # Get all parquet files sorted by modification time
            parquet_files = list(PARQUET_DATA_DIR.glob("*.parquet"))
            parquet_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Keep only the most recent files
            if len(parquet_files) > MAX_PARQUET_FILES:
                files_to_delete = parquet_files[MAX_PARQUET_FILES:]
                
                for file_path in files_to_delete:
                    try:
                        file_path.unlink()
                        logger.info(f"Deleted old parquet file: {file_path.name}")
                    except Exception as e:
                        logger.error(f"Error deleting {file_path}: {e}")
            
            # Also delete files older than retention period
            cutoff_time = datetime.now() - timedelta(days=DATA_RETENTION_DAYS)
            
            for file_path in parquet_files:
                file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                if file_time < cutoff_time:
                    try:
                        file_path.unlink()
                        logger.info(f"Deleted old parquet file: {file_path.name}")
                    except Exception as e:
                        logger.error(f"Error deleting {file_path}: {e}")
                        
        except Exception as e:
            logger.error(f"Error cleaning parquet files: {e}")
    
    def cleanup_if_needed(self):
        """Run cleanup if conditions are met"""
        if not self.should_run_cleanup():
            return
        
        logger.info("Starting data cleanup...")
        
        # Check database size
        db_size = self.get_database_size_mb()
        if db_size > MAX_DATABASE_SIZE_MB:
            logger.warning(f"Database size ({db_size:.1f}MB) exceeds limit ({MAX_DATABASE_SIZE_MB}MB)")
            self.cleanup_database()
        
        # Clean up parquet files
        self.cleanup_parquet_files()
        
        # Update last cleanup time
        self.last_cleanup = datetime.now()
        logger.info("Data cleanup completed")
    
    def get_storage_stats(self) -> dict:
        """Get current storage statistics"""
        db_size = self.get_database_size_mb()
        
        parquet_count = 0
        parquet_size = 0.0
        if PARQUET_DATA_DIR.exists():
            parquet_files = list(PARQUET_DATA_DIR.glob("*.parquet"))
            parquet_count = len(parquet_files)
            parquet_size = sum(f.stat().st_size for f in parquet_files) / (1024 * 1024)
        
        return {
            "database_size_mb": round(db_size, 2),
            "parquet_files_count": parquet_count,
            "parquet_size_mb": round(parquet_size, 2),
            "total_size_mb": round(db_size + parquet_size, 2),
            "last_cleanup": self.last_cleanup.isoformat()
        }
