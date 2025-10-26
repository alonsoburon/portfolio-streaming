"""Aggregator for time-window analytics"""
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TimeWindowAggregator:
    """Aggregate metrics over time windows"""
    
    def __init__(self, window_seconds: int = 60):
        self.window_seconds = window_seconds
        self.hourly_buckets = defaultdict(lambda: {
            "total_revenue": 0.0,
            "total_purchases": 0,
            "total_events": 0,
            "unique_users": set(),
            "events_by_type": defaultdict(int)
        })
    
    def add_event(self, event: Dict[str, Any]):
        """Add event to appropriate time bucket"""
        timestamp = datetime.fromisoformat(event.get("timestamp", ""))
        hour_key = timestamp.strftime("%Y-%m-%d %H:00:00")
        
        bucket = self.hourly_buckets[hour_key]
        bucket["total_events"] += 1
        
        user_id = event.get("user_id")
        if user_id:
            bucket["unique_users"].add(user_id)
        
        event_type = event.get("event_type")
        bucket["events_by_type"][event_type] += 1
    
    def add_purchase(self, purchase: Dict[str, Any]):
        """Add purchase to appropriate time bucket"""
        timestamp = datetime.fromisoformat(purchase.get("timestamp", ""))
        hour_key = timestamp.strftime("%Y-%m-%d %H:00:00")
        
        bucket = self.hourly_buckets[hour_key]
        bucket["total_purchases"] += 1
        bucket["total_revenue"] += purchase.get("total_amount", 0)
        
        user_id = purchase.get("user_id")
        if user_id:
            bucket["unique_users"].add(user_id)
    
    def get_hourly_aggregates(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get aggregated metrics for the last N hours"""
        results = []
        
        for hour_key, bucket in sorted(self.hourly_buckets.items(), reverse=True)[:hours]:
            total_purchases = bucket["total_purchases"]
            total_events = bucket["total_events"]
            
            # Calculate metrics
            conversion_rate = 0.0
            if total_events > 0:
                conversion_rate = (total_purchases / total_events) * 100
            
            avg_order_value = 0.0
            if total_purchases > 0:
                avg_order_value = bucket["total_revenue"] / total_purchases
            
            results.append({
                "hour_timestamp": hour_key,
                "total_revenue": round(bucket["total_revenue"], 2),
                "total_purchases": total_purchases,
                "total_events": total_events,
                "unique_users": len(bucket["unique_users"]),
                "avg_order_value": round(avg_order_value, 2),
                "conversion_rate": round(conversion_rate, 2),
                "events_by_type": dict(bucket["events_by_type"])
            })
        
        return results
    
    def get_current_window_metrics(self) -> Dict[str, Any]:
        """Get metrics for the current time window"""
        now = datetime.now()
        hour_key = now.strftime("%Y-%m-%d %H:00:00")
        
        if hour_key not in self.hourly_buckets:
            return {
                "hour_timestamp": hour_key,
                "total_revenue": 0.0,
                "total_purchases": 0,
                "total_events": 0,
                "unique_users": 0
            }
        
        bucket = self.hourly_buckets[hour_key]
        
        return {
            "hour_timestamp": hour_key,
            "total_revenue": round(bucket["total_revenue"], 2),
            "total_purchases": bucket["total_purchases"],
            "total_events": bucket["total_events"],
            "unique_users": len(bucket["unique_users"])
        }
    
    def clean_old_buckets(self, keep_hours: int = 48):
        """Remove old time buckets to free memory"""
        cutoff_time = datetime.now() - timedelta(hours=keep_hours)
        cutoff_key = cutoff_time.strftime("%Y-%m-%d %H:00:00")
        
        keys_to_remove = [
            key for key in self.hourly_buckets.keys()
            if key < cutoff_key
        ]
        
        for key in keys_to_remove:
            del self.hourly_buckets[key]
        
        if keys_to_remove:
            logger.info(f"Cleaned {len(keys_to_remove)} old time buckets")
