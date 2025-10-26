"""Kafka consumer for processing events"""
import json
import logging
from typing import Dict, Any, Callable, List
from confluent_kafka import Consumer, KafkaError, KafkaException

from config.kafka_config import CONSUMER_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EventConsumer:
    """Kafka consumer for e-commerce events"""
    
    def __init__(self, topics: List[str], callback: Callable[[Dict[str, Any]], None]):
        try:
            self.consumer = Consumer(CONSUMER_CONFIG)
            self.topics = topics
            self.callback = callback
            self.running = False
            
            # Subscribe to topics
            self.consumer.subscribe(self.topics)
            logger.info(f"Subscribed to topics: {', '.join(self.topics)}")
        except Exception as e:
            logger.error(f"Failed to initialize consumer: {e}")
            raise
    
    def start(self):
        """Start consuming messages"""
        self.running = True
        logger.info("Consumer started")
        
        try:
            while self.running:
                try:
                    msg = self.consumer.poll(timeout=1.0)
                    
                    if msg is None:
                        continue
                    
                    if msg.error():
                        if msg.error().code() == KafkaError._PARTITION_EOF:
                            logger.debug(f"Reached end of partition {msg.partition()}")
                        else:
                            logger.error(f"Kafka error: {msg.error()}")
                            # Don't raise, just log and continue
                    else:
                        self._process_message(msg)
                        
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
                    # Continue processing other messages
                    continue
                    
        except KeyboardInterrupt:
            logger.info("Consumer interrupted by user")
        except Exception as e:
            logger.error(f"Consumer error: {e}")
        finally:
            self.close()
    
    def _process_message(self, msg):
        """Process a single message"""
        try:
            # Deserialize message
            event = json.loads(msg.value().decode('utf-8'))
            
            # Call callback function
            self.callback(event)
            
            logger.debug(f"Processed event: {event.get('event_type')} from {msg.topic()}")
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode message: {e}")
        except Exception as e:
            logger.error(f"Failed to process message: {e}")
    
    def stop(self):
        """Stop consuming messages"""
        self.running = False
        logger.info("Consumer stopping...")
    
    def close(self):
        """Close the consumer"""
        self.consumer.close()
        logger.info("Consumer closed")


class MultiTopicConsumer:
    """Consume from multiple topics with different callbacks"""
    
    def __init__(self):
        self.consumers = []
    
    def add_consumer(self, topics: List[str], callback: Callable[[Dict[str, Any]], None]):
        """Add a consumer for specific topics"""
        consumer = EventConsumer(topics, callback)
        self.consumers.append(consumer)
    
    def start_all(self):
        """Start all consumers (blocking)"""
        import threading
        
        threads = []
        for consumer in self.consumers:
            thread = threading.Thread(target=consumer.start)
            thread.daemon = True
            thread.start()
            threads.append(thread)
        
        # Wait for all threads
        try:
            for thread in threads:
                thread.join()
        except KeyboardInterrupt:
            logger.info("Stopping all consumers...")
            for consumer in self.consumers:
                consumer.stop()
    
    def stop_all(self):
        """Stop all consumers"""
        for consumer in self.consumers:
            consumer.stop()
