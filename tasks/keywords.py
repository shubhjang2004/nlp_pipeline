from celery_worker import celery
from model_loader import get_keyword_model
from config import Config
import logging

logger = logging.getLogger(__name__)


@celery.task(bind=True, name="tasks.keywords")
def keywords_task(self, text):
    try:
        logger.info(f"Starting keyword extraction for text of length {len(text)}")

        text = text[:Config.MAX_INPUT_LENGTH]

        kw_model = get_keyword_model()

        raw_output = kw_model.extract_keywords(
            text,
            top_n=Config.KEYWORD_TOP_N,
            stop_words="english",
            use_mmr=True,
            diversity=0.5,
        )

        keywords = _format_keywords(raw_output)

        result = {
            "status": "success",
            "keywords": keywords,
            "keyword_count": len(keywords),
        }

        logger.info(f"Keyword extraction complete. Found {len(keywords)} keywords.")
        return result

    except Exception as exc:
        logger.error(f"Keyword extraction failed: {exc}")
        raise self.retry(exc=exc, countdown=10, max_retries=3)


def _format_keywords(raw_output):
    keywords = []

    for word, score in raw_output:
        keywords.append({
            "keyword": word,
            "score": round(score, 4),
            "relevance": _score_to_relevance(score),
        })

    keywords.sort(key=lambda x: x["score"], reverse=True)

    return keywords


def _score_to_relevance(score):
    if score >= 0.70:
        return "high"
    elif score >= 0.40:
        return "medium"
    else:
        return "low"