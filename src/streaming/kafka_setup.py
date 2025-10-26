"""Kafka setup and utilities"""
import logging
import subprocess
import sys
import time
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KafkaSetup:
    """Setup and manage Kafka (for embedded/local usage)"""
    
    def __init__(self):
        self.kafka_dir = Path.home() / ".kafka"
        self.kafka_dir.mkdir(exist_ok=True)
    
    def check_kafka_running(self, host: str = "localhost", port: int = 9092) -> bool:
        """Check if Kafka is running"""
        import socket
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except Exception as e:
            logger.error(f"Error checking Kafka: {e}")
            return False
    
    def install_kafka_python(self):
        """Install required Python packages"""
        packages = ["confluent-kafka", "kafka-python"]
        
        for package in packages:
            try:
                __import__(package.replace("-", "_"))
                logger.info(f"{package} already installed")
            except ImportError:
                logger.info(f"Installing {package}...")
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    
    def print_docker_instructions(self):
        """Print instructions for running Kafka with Docker"""
        instructions = """
        ╔════════════════════════════════════════════════════════════════╗
        ║              Kafka Setup Instructions                          ║
        ╚════════════════════════════════════════════════════════════════╝
        
        To run Kafka locally, use Docker Compose:
        
        1. Make sure Docker is installed and running
        
        2. Run the following command from the project root:
           
           docker compose up -d
        
        3. Wait for Kafka to start (about 30 seconds)
        
        4. Verify Kafka is running:
           
           docker compose ps
        
        Alternatively, use the provided docker commands in compose.yml
        
        ════════════════════════════════════════════════════════════════
        """
        print(instructions)
    
    def wait_for_kafka(self, max_retries: int = 30, retry_interval: int = 2):
        """Wait for Kafka to be ready"""
        logger.info("Waiting for Kafka to be ready...")
        
        for i in range(max_retries):
            if self.check_kafka_running():
                logger.info("Kafka is ready!")
                return True
            
            logger.info(f"Kafka not ready yet, retrying ({i+1}/{max_retries})...")
            time.sleep(retry_interval)
        
        logger.error("Kafka failed to start within the expected time")
        return False


def setup_kafka():
    """Main setup function"""
    setup = KafkaSetup()
    
    # Check if Kafka is running
    if setup.check_kafka_running():
        logger.info("Kafka is already running")
        return True
    
    # Print instructions
    logger.warning("Kafka is not running")
    setup.print_docker_instructions()
    
    return False
