import ray
import logging

# Initialize Logger
logger = logging.getLogger(__name__)

def write_parquet(ds: ray.data.Dataset, path: str):
    """
    Writes the dataset to Parquet format with logging for state and errors.
    Attempts an optimized write first, falling back to defaults on failure.
    """
    logger.info(f"Initiating Parquet export to target: {path}")
    
    # Log the configuration we are attempting to use
    logger.info("Write Configuration: Compression='snappy', Min Rows per File=1000")

    try:
        ds.write_parquet(
            path,
            min_rows_per_file=1000,
            compression="snappy"
        )
        logger.info(f"Successfully wrote dataset to {path}")

    except Exception as e:
        logger.warning(f"Optimized write failed. Error: {e}")
        logger.info("Retrying export with default Ray settings...")
        
        try:
            ds.write_parquet(path)
            logger.info(f"Fallback export completed successfully to {path}")
        except Exception as fatal_e:
            logger.error(f"Critical Failure: Unable to write Parquet file to {path}. Error: {fatal_e}")
            raise fatal_e