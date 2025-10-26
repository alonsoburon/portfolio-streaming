"""Parquet file writer for data export"""
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd

from config.settings import PARQUET_DATA_DIR, MAX_EVENTS_IN_MEMORY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ParquetWriter:
    """Write events to Parquet files for efficient storage"""
    
    def __init__(self, output_dir: Path = PARQUET_DATA_DIR):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.event_buffer = []
        self.purchase_buffer = []
        self.buffer_size = min(1000, MAX_EVENTS_IN_MEMORY // 10)  # Adaptive buffer size
    
    def add_event(self, event: Dict[str, Any]):
        """Add event to buffer"""
        self.event_buffer.append(event)
        
        if len(self.event_buffer) >= self.buffer_size:
            self.flush_events()
    
    def add_purchase(self, purchase: Dict[str, Any]):
        """Add purchase to buffer"""
        self.purchase_buffer.append(purchase)
        
        if len(self.purchase_buffer) >= self.buffer_size:
            self.flush_purchases()
    
    def flush_events(self):
        """Write buffered events to Parquet file"""
        if not self.event_buffer:
            return
        
        try:
            df = pd.DataFrame(self.event_buffer)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = self.output_dir / f"events_{timestamp}.parquet"
            
            # Write to Parquet
            df.to_parquet(
                filename,
                engine='pyarrow',
                compression='snappy',
                index=False
            )
            
            logger.info(f"Wrote {len(self.event_buffer)} events to {filename}")
            self.event_buffer = []
            
        except Exception as e:
            logger.error(f"Error writing events to Parquet: {e}")
    
    def flush_purchases(self):
        """Write buffered purchases to Parquet file"""
        if not self.purchase_buffer:
            return
        
        try:
            df = pd.DataFrame(self.purchase_buffer)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = self.output_dir / f"purchases_{timestamp}.parquet"
            
            # Write to Parquet
            df.to_parquet(
                filename,
                engine='pyarrow',
                compression='snappy',
                index=False
            )
            
            logger.info(f"Wrote {len(self.purchase_buffer)} purchases to {filename}")
            self.purchase_buffer = []
            
        except Exception as e:
            logger.error(f"Error writing purchases to Parquet: {e}")
    
    def flush_all(self):
        """Flush all buffers"""
        self.flush_events()
        self.flush_purchases()
    
    def read_events(self, date: str = None) -> pd.DataFrame:
        """Read events from Parquet files"""
        pattern = f"events_{date}*.parquet" if date else "events_*.parquet"
        files = list(self.output_dir.glob(pattern))
        
        if not files:
            return pd.DataFrame()
        
        dfs = [pd.read_parquet(f) for f in files]
        return pd.concat(dfs, ignore_index=True)
    
    def read_purchases(self, date: str = None) -> pd.DataFrame:
        """Read purchases from Parquet files"""
        pattern = f"purchases_{date}*.parquet" if date else "purchases_*.parquet"
        files = list(self.output_dir.glob(pattern))
        
        if not files:
            return pd.DataFrame()
        
        dfs = [pd.read_parquet(f) for f in files]
        return pd.concat(dfs, ignore_index=True)
