import re
import fasttext
import tiktoken
import os
import nltk
import logging
import ray 
from nltk.corpus import stopwords
from typing import Dict, Any
from text_unidecode import unidecode
from src.processing.preprocess import normalize_text

logger = logging.getLogger(__name__)

# -----------------------------------
# Constants + Precompiled Regex
# -----------------------------------

EMAIL_REGEX = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
IP_REGEX = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
URL_REGEX = re.compile(r'https?://\S+|www\.\S+')

MIN_LEN = 50
MAX_LEN = 100_000
MIN_ALNUM_RATIO = 0.6
MIN_REPETITION_RATIO = 0.1
MIN_LANG_CONFIDENCE = 0.6

# Ensure stopwords are present
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    logger.info("NLTK stopwords not found locally. Downloading...")
    nltk.download('stopwords', quiet=True)

# Load NLTK Stopwords into a set for O(1) lookups
STOPWORDS = set(stopwords.words('english'))

class TextProcessor:
    # Adding a generic **kwargs capture in the constructor to ignore any unexpected 
    # arguments Ray might pass internally, while ensuring 'models_dir' is used.
    def __init__(self, models_dir: str, **kwargs): 
        """
        Initializes the TextProcessor. Loads the FastText model from disk.
        """
        logger.info(f"Initializing TextProcessor worker. Loading models from disk: {models_dir}")
        
        model_path = os.path.join(models_dir, "lid.176.bin")

        try:
            self.ft_model = fasttext.load_model(model_path) 
            logger.info("FastText model loaded successfully from disk.")
            
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
            logger.info("Tiktoken encoder initialized.")
            
        except Exception as e:
            logger.critical(f"Failed to initialize models in TextProcessor: {e}")
            raise e

    def get_repetition_ratio(self, text: str) -> float:
        """Detects 'flywheel' failure modes."""
        words = text.split()
        if not words: return 0.0
        return len(set(words)) / len(words)

    def language_check(self, text: str):
        lang, conf = self.ft_model.predict(text.replace("\n", " "))
        return lang[0].replace("__label__", ""), float(conf[0])

    def redact_sensitive(self, text: str) -> str:
        text = EMAIL_REGEX.sub("<EMAIL>", text)
        text = IP_REGEX.sub("<IP>", text)
        return text

    def __call__(self, row: Dict[str, Any]) -> Dict[str, Any]:
        text = row.get("text", "")

        # Default metadata
        row.update({
            "keep": True,
            "drop_reason": "None",
            "token_count": 0,
            "tokens": []
        })

        # 1. Normalize
        text = normalize_text(text)
        if not text:
            row["keep"], row["drop_reason"] = False, "empty_text"
            return row

        # 2. Structural filters
        if len(text) < MIN_LEN:
            row["keep"], row["drop_reason"] = False, "too_short"
            return row
        if len(text) > MAX_LEN:
            row["keep"], row["drop_reason"] = False, "too_long"
            return row

        # 3. Noise heuristics
        alnum_ratio = sum(c.isalnum() for c in text) / len(text)
        if alnum_ratio < MIN_ALNUM_RATIO:
            row["keep"], row["drop_reason"] = False, "high_symbol_noise"
            return row

        repetition_ratio = self.get_repetition_ratio(text)
        if repetition_ratio < MIN_REPETITION_RATIO:
            row["keep"], row["drop_reason"] = False, "high_repetition"
            return row

        if not any(w in text.lower() for w in STOPWORDS):
             row["keep"], row["drop_reason"] = False, "gibberish_no_stopwords"
             return row

        # 4. Language filter
        lang, confidence = self.language_check(text)
        row["lang"], row["lang_score"] = lang, confidence

        if lang != "en" or confidence < MIN_LANG_CONFIDENCE:
            row["keep"], row["drop_reason"] = False, f"lang_filter_{lang}"
            return row

        # 5. Sensitive data redaction
        text = self.redact_sensitive(text)

        # 6. Tokenization
        try:
            row["text"] = text
            tokens = self.tokenizer.encode(text)
            row["tokens"] = tokens
            row["token_count"] = len(tokens)
        except Exception as e:
            logger.debug(f"Tokenization failed: {e}")
            row["keep"], row["drop_reason"] = False, "tokenization_error"

        return row