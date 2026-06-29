from tasks.language import detect_language_task
from tasks.summarization import summarize_task
from tasks.ner import ner_task
from tasks.sentiment import sentiment_task
from tasks.keywords import keywords_task

__all__ = [
    "detect_language_task",
    "summarize_task",
    "ner_task",
    "sentiment_task",
    "keywords_task",
]