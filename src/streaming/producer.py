"""Kafka producer for streaming events"""
import json
import logging
from typing import Dict, Any
from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic

from config.kafka_config import PRODUCER_CONFIG, TOPIC_CONFIG
from config.settings import KAFKA_TOPICS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EventProducer:
    """Kafka producer for e-commerce events"""
    
    def __init__(self):
        try:
            self.producer = Producer(PRODUCER_CONFIG)
            self.topics = KAFKA_TOPICS
            self._create_topics()
        except Exception as e:
            logger.error(f"Failed to initialize producer: {e}")
            raise
    
    def _create_topics(self):
        """Create Kafka topics if they don't exist"""
        try:
            admin_client = AdminClient({'bootstrap.servers': PRODUCER_CONFIG['bootstrap.servers']})
            
            # Get existing topics
            existing_topics = admin_client.list_topics(timeout=10).topics
            
            # Create new topics
            new_topics = []
            for topic_name in self.topics.values():
                if topic_name not in existing_topics:
                    new_topics.append(
                        NewTopic(
                            topic_name,
                            num_partitions=TOPIC_CONFIG['num_partitions'],
                            replication_factor=TOPIC_CONFIG['replication_factor'],
                            config=TOPIC_CONFIG['config']
                        )
                    )
            
            if new_topics:
                fs = admin_client.create_topics(new_topics)
                for topic, f in fs.items():
                    try:
                        f.result()
                        logger.info(f"Topic {topic} created successfully")
                    except Exception as e:
                        logger.warning(f"Failed to create topic {topic}: {e}")
        except Exception as e:
            logger.error(f"Error creating topics: {e}")
            # Continue anyway, topics might already exist
    
    def delivery_callback(self, err, msg):
        """Callback for message delivery reports"""
        if err:
            logger.error(f"Message delivery failed: {err}")
        else:
            logger.debug(f"Message delivered to {msg.topic()} [{msg.partition()}]")
    
    def send_event(self, event: Dict[str, Any]):
        """Send event to appropriate Kafka topic"""
        try:
            event_type = event.get('event_type')
            
            # Route to appropriate topic
            if event_type == 'purchase':
                topic = self.topics['purchases']
            elif event.get('is_anomaly'):
                topic = self.topics['anomalies']
            else:
                topic = self.topics['user_events']
            
            # Serialize event
            message = json.dumps(event).encode('utf-8')
            key = event.get('user_id', '').encode('utf-8')
            
            # Send to Kafka
            self.producer.produce(
                topic=topic,
                key=key,
                value=message,
                callback=self.delivery_callback
            )
            self.producer.poll(0)  # Trigger callbacks
        except Exception as e:
            logger.error(f"Failed to send event: {e}")
            # Don't raise, just log the error
    
    def flush(self):
        """Wait for all messages to be delivered"""
        self.producer.flush()
    
    def close(self):
        """Close the producer"""
        self.producer.flush()
        logger.info("Producer closed")
