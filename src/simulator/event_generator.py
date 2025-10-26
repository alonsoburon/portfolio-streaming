"""Generate realistic e-commerce events"""
import random
import uuid
from datetime import datetime
from typing import Dict, Any
from faker import Faker

from config.settings import PRODUCTS, PRODUCT_CATEGORIES, ANOMALY_RATE

fake = Faker()


class EventGenerator:
    """Generate realistic e-commerce events"""
    
    EVENT_TYPES = ["page_view", "add_to_cart", "purchase", "remove_from_cart"]
    
    def __init__(self):
        self.active_sessions = {}
        self.user_carts = {}
        self.metrics = {"total_events": 0}
        
    def generate_user_id(self) -> str:
        """Generate or reuse a user ID (70% chance of returning user)"""
        if random.random() < 0.7 and self.active_sessions:
            return random.choice(list(self.active_sessions.keys()))
        return str(uuid.uuid4())
    
    def get_random_product(self) -> Dict[str, Any]:
        """Get a random product from catalog"""
        category = random.choice(list(PRODUCTS.keys()))
        product = random.choice(PRODUCTS[category])
        return {
            **product,
            "category": category
        }
    
    def generate_page_view_event(self) -> Dict[str, Any]:
        """Generate a page view event"""
        user_id = self.generate_user_id()
        product = self.get_random_product()
        
        if user_id not in self.active_sessions:
            self.active_sessions[user_id] = {
                "session_id": str(uuid.uuid4()),
                "start_time": datetime.now().isoformat(),
                "user_agent": fake.user_agent(),
                "ip_address": fake.ipv4()
            }
        
        session = self.active_sessions[user_id]
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "page_view",
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "session_id": session["session_id"],
            "product_id": product["id"],
            "product_name": product["name"],
            "product_price": product["price"],
            "category": product["category"],
            "user_agent": session["user_agent"],
            "ip_address": session["ip_address"],
            "page_url": f"/product/{product['id']}"
        }
    
    def generate_add_to_cart_event(self) -> Dict[str, Any]:
        """Generate an add to cart event"""
        user_id = self.generate_user_id()
        product = self.get_random_product()
        quantity = random.randint(1, 3)
        
        if user_id not in self.user_carts:
            self.user_carts[user_id] = []
        
        self.user_carts[user_id].append({
            "product_id": product["id"],
            "quantity": quantity,
            "price": product["price"]
        })
        
        session = self.active_sessions.get(user_id, {
            "session_id": str(uuid.uuid4()),
            "user_agent": fake.user_agent(),
            "ip_address": fake.ipv4()
        })
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "add_to_cart",
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "session_id": session["session_id"],
            "product_id": product["id"],
            "product_name": product["name"],
            "product_price": product["price"],
            "category": product["category"],
            "quantity": quantity,
            "cart_total": sum(item["price"] * item["quantity"] for item in self.user_carts[user_id])
        }
    
    def generate_purchase_event(self) -> Dict[str, Any]:
        """Generate a purchase event"""
        user_id = self.generate_user_id()
        
        # Get items from cart or create new ones
        if user_id in self.user_carts and self.user_carts[user_id]:
            items = self.user_carts[user_id]
            self.user_carts[user_id] = []  # Clear cart after purchase
        else:
            # Create a quick purchase
            product = self.get_random_product()
            items = [{
                "product_id": product["id"],
                "quantity": 1,
                "price": product["price"]
            }]
        
        session = self.active_sessions.get(user_id, {
            "session_id": str(uuid.uuid4()),
            "user_agent": fake.user_agent(),
            "ip_address": fake.ipv4()
        })
        
        total_amount = sum(item["price"] * item["quantity"] for item in items)
        
        # Inject anomaly
        is_anomaly = random.random() < ANOMALY_RATE
        if is_anomaly:
            total_amount *= random.uniform(5, 20)  # Unusually high purchase
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "purchase",
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "session_id": session["session_id"],
            "transaction_id": str(uuid.uuid4()),
            "items": items,
            "total_amount": round(total_amount, 2),
            "payment_method": random.choice(["credit_card", "paypal", "apple_pay", "google_pay"]),
            "shipping_country": fake.country_code(),
            "is_anomaly": is_anomaly,
            "ip_address": session["ip_address"]
        }
    
    def generate_remove_from_cart_event(self) -> Dict[str, Any]:
        """Generate a remove from cart event"""
        user_id = self.generate_user_id()
        
        if user_id in self.user_carts and self.user_carts[user_id]:
            item = self.user_carts[user_id].pop()
            product_id = item["product_id"]
        else:
            product = self.get_random_product()
            product_id = product["id"]
        
        session = self.active_sessions.get(user_id, {
            "session_id": str(uuid.uuid4()),
            "user_agent": fake.user_agent(),
            "ip_address": fake.ipv4()
        })
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "remove_from_cart",
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "session_id": session["session_id"],
            "product_id": product_id
        }
    
    def generate_event(self, event_type: str = None) -> Dict[str, Any]:
        """Generate a random event or specific type"""
        if event_type is None:
            # Weighted random selection (more page views, fewer purchases)
            event_type = random.choices(
                self.EVENT_TYPES,
                weights=[50, 25, 10, 15],  # page_view > add_to_cart > purchase > remove
                k=1
            )[0]
        
        generators = {
            "page_view": self.generate_page_view_event,
            "add_to_cart": self.generate_add_to_cart_event,
            "purchase": self.generate_purchase_event,
            "remove_from_cart": self.generate_remove_from_cart_event
        }
        
        event = generators[event_type]()
        self.metrics["total_events"] += 1
        return event
