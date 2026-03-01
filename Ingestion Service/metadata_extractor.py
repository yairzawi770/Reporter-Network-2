import hashlib
import os
from PIL import Image
import logging


class MetadataExtractor:
    def __init__(self, logger):
        self.logger = logger

    def metadata_extract(self, image_path):
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                fmt = img.format

            metadata = {
                "width": width,
                "height": height,
                "format": fmt,
            }
            self.logger.info("Metadata extracted")
            return metadata

        except Exception as e:
            self.logger.error(f"Metadata extraction failed {e}")
            raise

    def generate_id_from_file(self, image_path):
        image_ids = {}
        for filename in os.listdir(image_path):
            if filename.lower().endswith(".png"):
                file_path = os.path.join(image_path, filename)

            try:
                with open(file_path, "rb") as f:
                    file_id = hashlib.md5(f.read()).hexdigest()
                    image_ids[file_path] = file_id
                    self.logger.info(f"Generated image_id")
            except Exception as e:
                print(f"Error processing {filename}: {e}")
        return image_ids
