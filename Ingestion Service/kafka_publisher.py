import logging
from kafka import KafkaProducer
import json

class KafkaPublisher:
    def __init__(self, bootstrap_servers, topic_name, logger: logging.Logger):
        self.topic_name = topic_name
        self.logger = logger
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        )

    def publish(self, event):
        try:
            self.producer.send(self.topic_name, value=event)
            self.logger.info(f"Event published to topic {self.topic_name}: {event}")
            self.producer.flush()
            self.logger.info("Published event")
        except Exception as e:
            self.logger.error("Failed to publish event", e)
            raise
