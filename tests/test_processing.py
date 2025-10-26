"""Tests for processing engine"""
import pytest
from src.processing.analytics import RealTimeAnalytics
from src.processing.anomaly_detector import AnomalyDetector
from src.processing.aggregator import TimeWindowAggregator
from datetime import datetime


def test_analytics_init():
    """Test RealTimeAnalytics initialization"""
    analytics = RealTimeAnalytics()
    assert analytics is not None
    assert analytics.metrics["total_events"] == 0


def test_process_event():
    """Test event processing"""
    analytics = RealTimeAnalytics()
    event = {
        "event_id": "test-123",
        "event_type": "page_view",
        "timestamp": datetime.now().isoformat(),
        "user_id": "user-1"
    }
    
    analytics.process_event(event)
    assert analytics.metrics["total_events"] == 1
    assert "user-1" in analytics.metrics["unique_users"]


def test_anomaly_detector():
    """Test anomaly detection"""
    detector = AnomalyDetector()
    
    purchase = {
        "event_id": "test-456",
        "transaction_id": "txn-789",
        "timestamp": datetime.now().isoformat(),
        "user_id": "user-2",
        "total_amount": 100.0,
        "is_anomaly": False
    }
    
    result = detector.detect_purchase_anomaly(purchase)
    # First purchase shouldn't be anomaly
    assert result is None


def test_time_aggregator():
    """Test time window aggregator"""
    aggregator = TimeWindowAggregator()
    
    event = {
        "event_id": "test-789",
        "event_type": "page_view",
        "timestamp": datetime.now().isoformat(),
        "user_id": "user-3"
    }
    
    aggregator.add_event(event)
    metrics = aggregator.get_current_window_metrics()
    
    assert metrics["total_events"] == 1
    assert metrics["unique_users"] == 1
