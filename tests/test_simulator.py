"""Tests for event simulator"""
import pytest
from src.simulator.event_generator import EventGenerator
from src.simulator.user_behavior import UserBehaviorSimulator


def test_event_generator_init():
    """Test EventGenerator initialization"""
    generator = EventGenerator()
    assert generator is not None
    assert isinstance(generator.active_sessions, dict)
    assert isinstance(generator.user_carts, dict)


def test_generate_page_view():
    """Test page view event generation"""
    generator = EventGenerator()
    event = generator.generate_page_view_event()
    
    assert event["event_type"] == "page_view"
    assert "event_id" in event
    assert "timestamp" in event
    assert "user_id" in event
    assert "product_id" in event


def test_generate_purchase():
    """Test purchase event generation"""
    generator = EventGenerator()
    event = generator.generate_purchase_event()
    
    assert event["event_type"] == "purchase"
    assert "transaction_id" in event
    assert "total_amount" in event
    assert event["total_amount"] > 0


def test_user_behavior_traffic_multiplier():
    """Test traffic multiplier calculation"""
    behavior = UserBehaviorSimulator()
    multiplier = behavior.get_current_traffic_multiplier()
    
    assert multiplier > 0
    assert isinstance(multiplier, float)


def test_user_journey_probabilities():
    """Test user journey probabilities"""
    behavior = UserBehaviorSimulator()
    probs = behavior.get_user_journey_probabilities("page_view")
    
    assert isinstance(probs, dict)
    assert sum(probs.values()) <= 1.0
