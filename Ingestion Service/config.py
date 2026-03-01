import os


class IngestionConfig:
    def __init__(self):
        self.bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        self.IMAGE_DIRECTORY = os.getenv("IMAGE_DIRECTORY", "/images")
        self.MONGO_LOADER_URL = os.getenv(
            "MONGO_LOADER_URL", "http://gridfs_service:8001"
        )
        self.validate()

    def validate(self):
        missing = []
        if not self.bootstrap_servers:
            missing.append("KAFKA_BOOTSTRAP_SERVERS")
        if not self.IMAGE_DIRECTORY:
            missing.append("IMAGE_DIRECTORY")
        if not self.MONGO_LOADER_URL:
            missing.append("MONGO_LOADER_URL")

        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}"
            )

        if not os.path.exists(self.IMAGE_DIRECTORY):
            raise ValueError(f"IMAGE_DIRECTORY does not exist: {self.IMAGE_DIRECTORY}")
