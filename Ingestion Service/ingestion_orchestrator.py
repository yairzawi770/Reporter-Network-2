import logging
import os
from config import *
from ocr_engine import *
from metadata_extractor import *
from mongoloaderclient import *
from kafka_publisher import *

class IngestionOrchestrator:
    def __init__(
        self,
        config: IngestionConfig,
        ocr_engine: OcrEngine,
        metadata_extractor: MetadataExtractor,
        mongo_client: MongoLoaderClient,
        publisher: KafkaProducer,
        logger: logging.Logger,
    ):
        self.config = config
        self.ocr_engine = ocr_engine
        self.metadata_extractor = metadata_extractor
        self.mongo_client = mongo_client
        self.publisher = publisher
        self.logger = logger

    def image_process(self, image_path: str):
        """מעבד תמונה בודדת: מפיק מזהה, מטא-דאטה וטקסט, ושומר בבסיס הנתונים."""
        # 1. הפקת מזהה ייחודי (הורדנו את הפסיק המיותר כדי שזה יהיה טקסט פשוט)
        image_id = self.metadata_extractor.generate_id_from_file(image_path)
        
        # 2. חילוץ מידע טכני וטקסט מהתמונה
        metadata = self.metadata_extractor.metadata_extract(image_path)
        raw_text = self.ocr_engine.extract_text(image_path)
        
        # 3. שמירה ב-MongoDB
        self.mongo_client.send(image_path, image_id)
        
        # 4. פרסום אירוע ל-Kafka כדי לעדכן מערכות אחרות
        event = {
            "image_id": image_id, 
            "metadata": metadata, 
            "raw_text": raw_text
        }
        self.publisher.publish(event)
        
        self.logger.info(f"Finished processing: {image_path}")

    def _scan_images(self) -> list[str]:
        """סורק את התיקייה ומחזיר רשימה של נתיבים לקבצי PNG."""
        directory = self.config.IMAGE_DIRECTORY
        found_images = []

        with os.scandir(directory) as folder_contents:
            for item in folder_contents:
                if not item.is_file():
                    continue

                # בדיקה אם הסיומת היא png (בצורה בטוחה)
                file_extension = os.path.splitext(item.name)[1].lower()
                if file_extension == ".png":
                    found_images.append(item.path)

        return found_images

    def run(self):
        """מנוע ההרצה הראשי של המערכת."""
        # קודם כל, סורקים ומוצאים תמונות
        images_to_process = self._scan_images()
        self.logger.info(f"Found {len(images_to_process)} images to process")

        for full_path in images_to_process:
            try:
                # מעבדים תמונה אחת וממשיכים לבאה בתור
                self.image_process(full_path)
            except Exception as e:
                # אם יש תקלה בתמונה אחת, אנחנו לא עוצרים את כל המפעל
                self.logger.error(f"Failed to process {full_path}: {e}")
        
        self.logger.info("Ingestion run complete")
