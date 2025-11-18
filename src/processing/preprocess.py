import logging
from text_unidecode import unidecode

# Initialize Logger
logger = logging.getLogger(__name__)

def normalize_text(text: str) -> str:
    """
    Normalizes text to ASCII and strips whitespace.
    
    Note: Logging is restricted to errors only to prevent 
    generating millions of log lines during high-volume processing.
    """
    if not text:
        return ""
    
    try:
        return unidecode(text).strip()
    except Exception as e:
        # We catch and log specific failures, but return empty string 
        # to allow the pipeline to continue gracefully.
        logger.warning(f"Failed to normalize text snippet: {str(text)[:50]}... Error: {e}")
        return ""