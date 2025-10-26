"""Kafka configuration"""
from config.settings import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPICS

# Producer configuration
PRODUCER_CONFIG = {
    'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
    'client.id': 'ecommerce-producer',
    'compression.type': 'snappy',
    'linger.ms': 10,
    'batch.size': 16384,
}

# Consumer configuration
CONSUMER_CONFIG = {
    'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
    'group.id': 'ecommerce-analytics-group',
    'auto.offset.reset': 'earliest',
    'enable.auto.commit': True,
    'auto.commit.interval.ms': 5000,
    'session.timeout.ms': 30000,
    'heartbeat.interval.ms': 10000,
    'max.poll.interval.ms': 300000,
    'fetch.wait.max.ms': 500,
}

# Topic configurations
TOPIC_CONFIG = {
    'num_partitions': 3,
    'replication_factor': 1,
    'config': {
        'retention.ms': 86400000,  # 24 hours
        'compression.type': 'snappy'
    }
}
