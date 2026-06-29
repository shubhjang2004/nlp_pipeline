from celery_worker import celery
from model_loader import get_ner
from config import Config
import logging

logger = logging.getLogger(__name__)


@celery.task(bind=True, name="tasks.ner")
def ner_task(self, text):
    try:
        logger.info(f"Starting NER for text of length {len(text)}")

        text = text[:Config.MAX_INPUT_LENGTH]

        ner = get_ner()

        raw_output = ner(text)

        entities = _group_entities(raw_output)

        result = {
            "status": "success",
            "entities": entities,
            "entity_count": len(entities),
        }

        logger.info(f"NER complete. Found {len(entities)} entities.")
        return result

    except Exception as exc:
        logger.error(f"NER failed: {exc}")
        raise self.retry(exc=exc, countdown=10, max_retries=3)


def _group_entities(raw_output):
    grouped = {}

    for entity in raw_output:
        label = entity["entity_group"]   # "PER", "ORG", "LOC", "MISC"
        word  = entity["word"]
        score = round(entity["score"], 4)

        if label not in grouped:
            grouped[label] = []

        grouped[label].append({
            "text": word,
            "score": score,
        })

    return grouped