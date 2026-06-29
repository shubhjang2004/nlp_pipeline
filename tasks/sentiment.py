from celery_worker import celery
from model_loader import get_sentiment
from config import Config
import logging

logger = logging.getLogger(__name__)

LABEL_MAP = {
    "LABEL_0": "negative",
    "LABEL_1": "neutral",
    "LABEL_2": "positive",
}


@celery.task(bind=True, name="tasks.sentiment")
def sentiment_task(self, text):
    try:
        logger.info(f"Starting sentiment analysis for text of length {len(text)}")

        text = text[:Config.MAX_INPUT_LENGTH]

        sentiment_model = get_sentiment()

        raw_output = sentiment_model(
            text,
            top_k=Config.SENTIMENT_TOP_K,
            truncation=True,
        )

        raw_label = raw_output[0]["label"]
        score     = round(raw_output[0]["score"], 4)
        label     = LABEL_MAP.get(raw_label, raw_label)
        confidence = _score_to_confidence(score)

        result = {
            "status": "success",
            "sentiment": label,
            "score": score,
            "confidence": confidence,
        }

        logger.info(f"Sentiment complete: {label} ({confidence})")
        return result

    except Exception as exc:
        logger.error(f"Sentiment analysis failed: {exc}")
        raise self.retry(exc=exc, countdown=10, max_retries=3)


def _score_to_confidence(score):
    if score >= 0.90:
        return "high"
    elif score >= 0.70:
        return "medium"
    else:
        return "low"