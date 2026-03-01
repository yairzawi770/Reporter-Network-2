import logging
import requests

from metadata_extractor import MetadataExtractor
class MongoLoaderClient:
    def __init__(self, mongo_loader_url, logger: logging.Logger):
        self.logger = logger
        self.mongo_loader_url = mongo_loader_url
        
    def send(self, file_path, image_id):
        try:
            with open(file_path, "rb") as f:
                files = {"file": f}
                data = {"image_id": image_id}
                #  POST שולח
                response = requests.post(
                    f"{self.mongo_loader_url}/upload", files=files, data=data, timeout=30
                )
                # מקבל אישור שמירה
                response.raise_for_status()
                self.logger.info(f"Uploaded")
                return True
        except Exception as e:
            self.logger.error("failed to uploud.", e)
            raise
    