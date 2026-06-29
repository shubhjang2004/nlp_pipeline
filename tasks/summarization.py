from celery_worker import celery
from model_loader import get_summarizer
from config import Config
import logging

logger = logging.getLogger(__name__)


@celery.task(bind=True, name="tasks.summarize")
def summarize_task(self, text):
    try:
        logger.info(f"Starting summarization for text of length {len(text)}")

        # truncate input
        text = text[:Config.MAX_INPUT_LENGTH]

        summarizer = get_summarizer()

        output = summarizer(
            text,
            max_length=Config.SUMMARIZATION_MAX_LENGTH,
            min_length=Config.SUMMARIZATION_MIN_LENGTH,
            do_sample=False,
        )

        summary = output[0]["summary_text"]

        result = {
            "status": "success",
            "summary": summary,
            "original_length": len(text),
            "summary_length": len(summary),
        }

        logger.info("Summarization complete.")
        return result

    except Exception as exc:
        logger.error(f"Summarization failed: {exc}")
        raise self.retry(exc=exc, countdown=10, max_retries=3)