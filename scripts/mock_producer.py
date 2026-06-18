import sys
import unittest.mock

# Create a mock KafkaProducer class
class MockKafkaProducer:
    def __init__(self, bootstrap_servers, value_serializer=None):
        print(f"[MOCK KAFKA] Connecting to broker at {bootstrap_servers}...")
        print("[MOCK KAFKA] Connection established successfully!")

    def send(self, topic, value):
        # Silence internal sends to keep console clean
        pass

    def flush(self):
        pass

# Inject the mock KafkaProducer into the kafka module before importing producer
import kafka
kafka.KafkaProducer = MockKafkaProducer

# Run the original producer main
sys.path.append("/home/ambsh/BigDataProject/scripts")
import producer

if __name__ == "__main__":
    producer.main()
