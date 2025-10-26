"""Anomaly detection for fraud and unusual patterns"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Detect anomalies in e-commerce events"""
    
    def __init__(self, threshold: float = 3.0):
        self.threshold = threshold  # Standard deviations
        self.purchase_history = []
        self.user_behavior = defaultdict(list)
        
    def detect_purchase_anomaly(self, purchase: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect anomalies in purchase transactions"""
        anomalies = []
        
        # Check if marked as anomaly by generator
        if purchase.get("is_anomaly"):
            anomalies.append({
                "type": "injected_anomaly",
                "score": 1.0,
                "reason": "Marked as anomaly by generator"
            })
        
        # Check for unusually high purchase amount
        total_amount = purchase.get("total_amount", 0)
        if self.purchase_history:
            amounts = [p.get("total_amount", 0) for p in self.purchase_history]
            mean_amount = np.mean(amounts)
            std_amount = np.std(amounts)
            
            if std_amount > 0:
                z_score = (total_amount - mean_amount) / std_amount
                if abs(z_score) > self.threshold:
                    anomalies.append({
                        "type": "high_value_transaction",
                        "score": abs(z_score),
                        "reason": f"Amount ${total_amount} is {z_score:.2f} std devs from mean ${mean_amount:.2f}"
                    })
        
        # Check for rapid repeat purchases from same user
        user_id = purchase.get("user_id")
        if user_id:
            user_purchases = self.user_behavior[user_id]
            recent_purchases = [
                p for p in user_purchases
                if (datetime.now() - datetime.fromisoformat(p.get("timestamp", ""))).seconds < 60
            ]
            
            if len(recent_purchases) > 3:
                anomalies.append({
                    "type": "rapid_purchases",
                    "score": len(recent_purchases) / 3.0,
                    "reason": f"User made {len(recent_purchases)} purchases in last minute"
                })
            
            # Add to history
            self.user_behavior[user_id].append(purchase)
        
        # Store purchase history (keep last 1000)
        self.purchase_history.append(purchase)
        if len(self.purchase_history) > 1000:
            self.purchase_history = self.purchase_history[-1000:]
        
        # Return anomaly report if detected
        if anomalies:
            return {
                "event_id": purchase.get("event_id"),
                "transaction_id": purchase.get("transaction_id"),
                "timestamp": purchase.get("timestamp"),
                "user_id": user_id,
                "anomaly_type": ", ".join([a["type"] for a in anomalies]),
                "anomaly_score": max([a["score"] for a in anomalies]),
                "details": {
                    "purchase_amount": total_amount,
                    "anomalies": anomalies
                }
            }
        
        return None
    
    def detect_session_anomaly(self, session_events: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Detect anomalies in user session behavior"""
        if len(session_events) < 2:
            return None
        
        anomalies = []
        
        # Check for bot-like behavior (too fast)
        timestamps = [datetime.fromisoformat(e.get("timestamp", "")) for e in session_events]
        time_diffs = [
            (timestamps[i+1] - timestamps[i]).total_seconds()
            for i in range(len(timestamps) - 1)
        ]
        
        avg_time_between_events = np.mean(time_diffs) if time_diffs else 0
        
        if avg_time_between_events < 0.5:  # Less than 0.5 seconds between events
            anomalies.append({
                "type": "bot_like_behavior",
                "score": 2.0,
                "reason": f"Average time between events: {avg_time_between_events:.2f}s"
            })
        
        # Check for unusual patterns (all purchases, no browsing)
        event_types = [e.get("event_type") for e in session_events]
        if event_types.count("purchase") > len(event_types) * 0.5:
            anomalies.append({
                "type": "high_purchase_ratio",
                "score": 1.5,
                "reason": "More than 50% of events are purchases"
            })
        
        if anomalies:
            return {
                "session_id": session_events[0].get("session_id"),
                "timestamp": datetime.now().isoformat(),
                "anomaly_type": ", ".join([a["type"] for a in anomalies]),
                "anomaly_score": max([a["score"] for a in anomalies]),
                "details": {
                    "events_count": len(session_events),
                    "avg_time_between_events": avg_time_between_events,
                    "anomalies": anomalies
                }
            }
        
        return None
    
    def get_anomaly_statistics(self) -> Dict[str, Any]:
        """Get statistics about detected anomalies"""
        return {
            "total_purchases_analyzed": len(self.purchase_history),
            "users_tracked": len(self.user_behavior),
            "threshold": self.threshold
        }
