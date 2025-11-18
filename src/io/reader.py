
import ray
import logging
import os

# Initialize Logger
logger = logging.getLogger(__name__)

def read_data(input_path: str) -> ray.data.Dataset:
    """
    Reads JSONL data into a Ray Dataset.
    Logs file verification and ingestion status.
    """
    logger.info(f"Initiating data ingestion sequence. Source: {input_path}")

    # 1. Verify Existence
    if not os.path.exists(input_path):
        error_msg = f"Input file verification failed. File not found at: {input_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    logger.info("Input file verified locally.")

    # 2. Read Data
    try:
        logger.info("Delegating file reading to Ray Data engine...")
        ds = ray.data.read_json(input_path)
        logger.info("Ray Dataset initialized successfully (Lazy Load).")
        return ds
        
    except Exception as e:
        logger.error(f"Failed to ingest JSONL data: {e}")
        raise e