"""Simulate realistic user behavior patterns"""
import random
from datetime import datetime, time
from typing import Dict, Any


class UserBehaviorSimulator:
    """Simulate realistic user behavior patterns"""
    
    def __init__(self):
        self.peak_hours = [9, 10, 11, 12, 13, 18, 19, 20, 21]  # Business hours + evening
        self.weekend_multiplier = 1.3
        
    def get_current_traffic_multiplier(self) -> float:
        """Get traffic multiplier based on time of day and day of week"""
        now = datetime.now()
        current_hour = now.hour
        is_weekend = now.weekday() >= 5  # Saturday = 5, Sunday = 6
        
        # Base multiplier
        multiplier = 1.0
        
        # Peak hours boost
        if current_hour in self.peak_hours:
            multiplier *= 2.0
        
        # Night time reduction
        if 0 <= current_hour < 6:
            multiplier *= 0.3
        
        # Weekend boost
        if is_weekend:
            multiplier *= self.weekend_multiplier
        
        return multiplier
    
    def should_generate_event(self, base_rate: int) -> bool:
        """Determine if an event should be generated based on current traffic"""
        multiplier = self.get_current_traffic_multiplier()
        adjusted_rate = base_rate * multiplier
        
        # Convert rate to probability (events per second to probability per check)
        probability = adjusted_rate / 100.0
        
        return random.random() < probability
    
    def get_user_journey_probabilities(self, event_type: str) -> Dict[str, float]:
        """Get probabilities for next event in user journey"""
        # Define state transitions in the user journey
        transitions = {
            "page_view": {
                "page_view": 0.4,      # Continue browsing
                "add_to_cart": 0.3,    # Add to cart
                "purchase": 0.05,      # Direct purchase (rare)
                "exit": 0.25           # Leave site
            },
            "add_to_cart": {
                "page_view": 0.2,      # Continue browsing
                "add_to_cart": 0.1,    # Add more items
                "purchase": 0.5,       # Proceed to checkout
                "remove_from_cart": 0.1,  # Change mind
                "exit": 0.1            # Abandon cart
            },
            "purchase": {
                "page_view": 0.3,      # Browse more
                "exit": 0.7            # Leave after purchase
            },
            "remove_from_cart": {
                "page_view": 0.4,      # Continue browsing
                "add_to_cart": 0.2,    # Add different item
                "exit": 0.4            # Leave site
            }
        }
        
        return transitions.get(event_type, {"exit": 1.0})
    
    def simulate_session_duration(self) -> int:
        """Generate realistic session duration in seconds"""
        # Most sessions are short (1-5 minutes)
        # Some are longer (5-30 minutes)
        if random.random() < 0.7:
            return random.randint(60, 300)  # 1-5 minutes
        else:
            return random.randint(300, 1800)  # 5-30 minutes
    
    def simulate_think_time(self, event_type: str) -> float:
        """Generate realistic think time between events"""
        think_times = {
            "page_view": (2, 10),       # 2-10 seconds to view a page
            "add_to_cart": (1, 5),      # 1-5 seconds to add to cart
            "purchase": (5, 30),        # 5-30 seconds to complete purchase
            "remove_from_cart": (1, 3)  # 1-3 seconds to remove item
        }
        
        min_time, max_time = think_times.get(event_type, (1, 5))
        return random.uniform(min_time, max_time)
