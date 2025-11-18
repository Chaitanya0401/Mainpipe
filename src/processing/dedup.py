import pandas as pd
import logging

# Initialize Logger
logger = logging.getLogger(__name__)

def dedup_batch(batch: pd.DataFrame) -> pd.DataFrame:
    """
    Pandas-based deduplication for map_batches.
    Logs the volume of data entering and leaving the deduplication step.
    """
    initial_count = len(batch)
    
    # Perform the deduplication
    deduped_batch = batch.drop_duplicates(subset=["text"])
    
    final_count = len(deduped_batch)
    dropped_count = initial_count - final_count

    # Only log if duplicates were actually found to keep logs cleaner,
    # or log every batch if you need strict audit trails. 
    # Here we log if duplicates are found or if it's a large batch.
    if dropped_count > 0:
        logger.info(f"Dedup Batch: Input={initial_count}, Output={final_count}, Removed {dropped_count} duplicates.")
    
    return deduped_batch