from celery_worker import celery
from model_loader import detect_language 
from config import Config
import logging 

logger = logging.getLogger(__name__)

@celery.task(bind = True, name= "tasks.detect_language")
def detect_language_task(self, text):
    try:
        logger.info(f"detecting language of text of length :{len(text)}")
        text = text[:Config.MAX_INPUT_LENGTH]
        language = detect_language(text)

        result = {
            "status":"success",
            "language": language
        }
        
        logger.info(f"Language detected: {language}")
        return result
    
    except Exception as exc:
        logger.error(f"Language detection failed: {exc}")
        raise self.retry(exc=exc, countdown=5, max_retries=3)