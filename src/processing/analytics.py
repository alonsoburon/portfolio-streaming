"""Real-time analytics processing"""
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from collections import defaultdict

from config.settings import MAX_EVENTS_IN_MEMORY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RealTimeAnalytics:
    """Process and compute real-time analytics"""
    
    def __init__(self):
        # In-memory metrics (last 5 minutes)
        self.recent_events = []
        self.recent_purchases = []
        self.user_sessions = {}
        
        # Aggregated metrics
        self.metrics = {
            "total_revenue": 0.0,
            "total_purchases": 0,
            "total_events": 0,
            "unique_users": set(),
            "events_by_type": defaultdict(int),
            "revenue_by_category": defaultdict(float),
            "purchases_by_payment_method": defaultdict(int)
        }
    
    def process_event(self, event: Dict[str, Any]):
        """Process an incoming event"""
        self.recent_events.append(event)
        self.metrics["total_events"] += 1
        
        # Track unique users
        user_id = event.get("user_id")
        if user_id:
            self.metrics["unique_users"].add(user_id)
        
        # Count events by type
        event_type = event.get("event_type")
        self.metrics["events_by_type"][event_type] += 1
        
        # Track sessions
        session_id = event.get("session_id")
        if session_id:
            if session_id not in self.user_sessions:
                self.user_sessions[session_id] = {
                    "start_time": event.get("timestamp"),
                    "events": [],
                    "user_id": user_id
                }
            self.user_sessions[session_id]["events"].append(event)
        
        # Clean old events (keep last 5 minutes)
        self._clean_old_events()
    
    def process_purchase(self, purchase: Dict[str, Any]):
        """Process a purchase event"""
        self.recent_purchases.append(purchase)
        
        # Update metrics
        total_amount = purchase.get("total_amount", 0)
        self.metrics["total_revenue"] += total_amount
        self.metrics["total_purchases"] += 1
        
        # Track by payment method
        payment_method = purchase.get("payment_method")
        if payment_method:
            self.metrics["purchases_by_payment_method"][payment_method] += 1
        
        # Track items and categories
        items = purchase.get("items", [])
        for item in items:
            # Note: In real scenario, we'd look up category from product catalog
            pass
    
    def _clean_old_events(self):
        """Remove events older than 5 minutes and limit memory usage"""
        cutoff_time = datetime.now() - timedelta(minutes=5)
        
        # Clean by time
        self.recent_events = [
            e for e in self.recent_events
            if datetime.fromisoformat(e.get("timestamp", "")) > cutoff_time
        ]
        
        self.recent_purchases = [
            p for p in self.recent_purchases
            if datetime.fromisoformat(p.get("timestamp", "")) > cutoff_time
        ]
        
        # Clean by memory limit
        if len(self.recent_events) > MAX_EVENTS_IN_MEMORY:
            # Keep only the most recent events
            self.recent_events = self.recent_events[-MAX_EVENTS_IN_MEMORY:]
            logger.info(f"Limited recent_events to {MAX_EVENTS_IN_MEMORY} items")
        
        if len(self.recent_purchases) > MAX_EVENTS_IN_MEMORY // 10:  # Purchases are less frequent
            self.recent_purchases = self.recent_purchases[-(MAX_EVENTS_IN_MEMORY // 10):]
            logger.info(f"Limited recent_purchases to {MAX_EVENTS_IN_MEMORY // 10} items")
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current metrics snapshot"""
        unique_users_count = len(self.metrics["unique_users"])
        total_purchases = self.metrics["total_purchases"]
        total_events = self.metrics["total_events"]
        
        # Calculate conversion rate
        conversion_rate = 0.0
        if total_events > 0:
            conversion_rate = (total_purchases / total_events) * 100
        
        # Calculate average order value
        avg_order_value = 0.0
        if total_purchases > 0:
            avg_order_value = self.metrics["total_revenue"] / total_purchases
        
        return {
            "timestamp": datetime.now().isoformat(),
            "total_revenue": round(self.metrics["total_revenue"], 2),
            "total_purchases": total_purchases,
            "total_events": total_events,
            "unique_users": unique_users_count,
            "avg_order_value": round(avg_order_value, 2),
            "conversion_rate": round(conversion_rate, 2),
            "events_by_type": dict(self.metrics["events_by_type"]),
            "purchases_by_payment_method": dict(self.metrics["purchases_by_payment_method"]),
            "recent_events_count": len(self.recent_events),
            "recent_purchases_count": len(self.recent_purchases)
        }
    
    def get_events_per_second(self) -> float:
        """Calculate events per second (last minute)"""
        if not self.recent_events:
            return 0.0
        
        cutoff_time = datetime.now() - timedelta(seconds=60)
        recent_count = sum(
            1 for e in self.recent_events
            if datetime.fromisoformat(e.get("timestamp", "")) > cutoff_time
        )
        
        return recent_count / 60.0
    
    def get_top_products(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get top products by views/purchases"""
        product_counts = defaultdict(int)
        
        for event in self.recent_events:
            product_id = event.get("product_id")
            if product_id:
                product_counts[product_id] += 1
        
        sorted_products = sorted(
            product_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:limit]
        
        return [
            {"product_id": pid, "count": count}
            for pid, count in sorted_products
        ]
    
    def get_funnel_metrics(self) -> Dict[str, Any]:
        """Calculate conversion funnel metrics"""
        funnel = {
            "page_views": self.metrics["events_by_type"].get("page_view", 0),
            "add_to_cart": self.metrics["events_by_type"].get("add_to_cart", 0),
            "purchases": self.metrics["events_by_type"].get("purchase", 0)
        }
        
        # Calculate drop-off rates
        if funnel["page_views"] > 0:
            funnel["cart_rate"] = (funnel["add_to_cart"] / funnel["page_views"]) * 100
            funnel["purchase_rate"] = (funnel["purchases"] / funnel["page_views"]) * 100
        else:
            funnel["cart_rate"] = 0.0
            funnel["purchase_rate"] = 0.0
        
        if funnel["add_to_cart"] > 0:
            funnel["checkout_rate"] = (funnel["purchases"] / funnel["add_to_cart"]) * 100
        else:
            funnel["checkout_rate"] = 0.0
        
        return funnel
