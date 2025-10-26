"""Main entry point for the streaming pipeline"""
import argparse
import logging
import time
import threading
import signal
import sys

from src.simulator.event_generator import EventGenerator
from src.simulator.user_behavior import UserBehaviorSimulator
from src.streaming.producer import EventProducer
from src.streaming.consumer import EventConsumer
from src.streaming.kafka_setup import setup_kafka
from src.processing.analytics import RealTimeAnalytics
from src.processing.anomaly_detector import AnomalyDetector
from src.processing.aggregator import TimeWindowAggregator
from src.storage.database import AnalyticsDatabase
from src.storage.parquet_writer import ParquetWriter
from src.storage.cleanup import DataCleanup
from config.settings import EVENT_RATE, KAFKA_TOPICS

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global flag for graceful shutdown
running = True


def signal_handler(sig, frame):
    """Handle shutdown signals"""
    global running
    logger.info("Shutdown signal received. Stopping pipeline...")
    running = False


def run_producer(event_rate: int = EVENT_RATE):
    """Run the event producer"""
    logger.info("Starting event producer...")
    
    try:
        generator = EventGenerator()
        behavior = UserBehaviorSimulator()
        producer = EventProducer()
        
        try:
            while running:
                # Generate event
                event = generator.generate_event()
                
                # Send to Kafka
                producer.send_event(event)
                
                # Log every 100 events
                if generator.metrics.get("total_events", 0) % 100 == 0:
                    logger.info(f"Generated {generator.metrics.get('total_events', 0)} events")
                
                # Wait based on event rate
                time.sleep(1.0 / event_rate)
        
        except KeyboardInterrupt:
            logger.info("Producer interrupted")
        finally:
            producer.close()
            logger.info("Producer closed")
            
    except Exception as e:
        logger.error(f"Failed to initialize producer components: {e}")
        raise


def run_consumer():
    """Run the event consumer and processing pipeline"""
    logger.info("Starting event consumer and processing pipeline...")
    
    try:
        # Initialize components
        analytics = RealTimeAnalytics()
        anomaly_detector = AnomalyDetector()
        aggregator = TimeWindowAggregator()
        database = AnalyticsDatabase()
        parquet_writer = ParquetWriter()
        cleanup = DataCleanup()
        
        def process_event(event: dict):
            """Process incoming events"""
            try:
                # Process with analytics
                analytics.process_event(event)
                aggregator.add_event(event)
                
                # Store in database
                database.insert_event(event)
                
                # Store in Parquet
                parquet_writer.add_event(event)
                
                # Check for anomalies in purchases
                if event.get('event_type') == 'purchase':
                    analytics.process_purchase(event)
                    aggregator.add_purchase(event)
                    database.insert_purchase(event)
                    parquet_writer.add_purchase(event)
                    
                    # Detect anomalies
                    anomaly = anomaly_detector.detect_purchase_anomaly(event)
                    if anomaly:
                        logger.warning(f"Anomaly detected: {anomaly}")
                        database.insert_anomaly(anomaly)
                
                # Run cleanup if needed (every 1000 events)
                if analytics.metrics.get("total_events", 0) % 1000 == 0:
                    cleanup.cleanup_if_needed()
                
            except Exception as e:
                logger.error(f"Error processing event: {e}")
        
        # Create consumer
        topics = list(KAFKA_TOPICS.values())
        consumer = EventConsumer(topics, process_event)
        
        try:
            consumer.start()
        except KeyboardInterrupt:
            logger.info("Consumer interrupted")
        finally:
            consumer.close()
            parquet_writer.flush_all()
            database.close()
            logger.info("Consumer closed")
            
    except Exception as e:
        logger.error(f"Failed to initialize consumer components: {e}")
        raise


def run_pipeline(mode: str = "both", event_rate: int = EVENT_RATE):
    """Run the complete pipeline"""
    logger.info(f"Starting pipeline in '{mode}' mode...")
    
    # Check Kafka
    if not setup_kafka():
        logger.error("Kafka is not running. Please start Kafka first.")
        logger.info("Run: docker compose up -d")
        return
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    threads = []
    
    try:
        if mode in ["producer", "both"]:
            try:
                producer_thread = threading.Thread(target=run_producer, args=(event_rate,))
                producer_thread.daemon = True
                producer_thread.start()
                threads.append(producer_thread)
                logger.info("Producer thread started")
            except Exception as e:
                logger.error(f"Failed to start producer thread: {e}")
                if mode == "producer":
                    return
        
        if mode in ["consumer", "both"]:
            try:
                consumer_thread = threading.Thread(target=run_consumer)
                consumer_thread.daemon = True
                consumer_thread.start()
                threads.append(consumer_thread)
                logger.info("Consumer thread started")
            except Exception as e:
                logger.error(f"Failed to start consumer thread: {e}")
                if mode == "consumer":
                    return
        
        # Keep main thread alive
        while running and any(t.is_alive() for t in threads):
            time.sleep(1)
    
    except KeyboardInterrupt:
        logger.info("Pipeline interrupted by user")
    finally:
        logger.info("Waiting for threads to finish...")
        for thread in threads:
            thread.join(timeout=5)
        logger.info("Pipeline stopped")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="E-commerce Streaming Analytics Pipeline")
    parser.add_argument(
        "--mode",
        choices=["producer", "consumer", "both"],
        default="both",
        help="Run mode: producer, consumer, or both"
    )
    parser.add_argument(
        "--event-rate",
        type=int,
        default=EVENT_RATE,
        help=f"Events per second (default: {EVENT_RATE})"
    )
    parser.add_argument(
        "--dashboard",
        action="store_true",
        help="Run Streamlit dashboard (separate command)"
    )
    
    args = parser.parse_args()
    
    if args.dashboard:
        logger.info("To run the dashboard, use: streamlit run src/dashboard/app.py")
        return
    
    logger.info("=" * 80)
    logger.info("E-commerce Real-time Analytics Pipeline")
    logger.info("=" * 80)
    logger.info(f"Mode: {args.mode}")
    logger.info(f"Event Rate: {args.event_rate} events/second")
    logger.info("=" * 80)
    
    try:
        run_pipeline(args.mode, args.event_rate)
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
