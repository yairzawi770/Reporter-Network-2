import logging
from storage import *


class MongoLoaderOrchestrator:
    def __init__(self, storage, logger: logging.logger):
        self.storage = storage
        self.logger = logger

    def handle_upload(self, file_stream, image_id: str) -> str:
        self.logger.info(f"Handling upload for image_id={image_id}")
        return self.storage.save(file_stream, image_id)
