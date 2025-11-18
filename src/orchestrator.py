

import ray
import time
import logging
import os
import fasttext # Keep fasttext import for the file existence check
import pandas as pd 

from src.utils.file_ops import clean_directory, download_file
from src.io.reader import read_data
from src.io.writer import write_parquet
from src.processing.text_processor import TextProcessor
from src.processing.dedup import dedup_batch
from src.utils.observability import save_stats

logger = logging.getLogger(__name__)

def run_pipeline(config: dict):
    # ---------------------------------------------------------
    # STEP 1: INITIALIZATION
    # ---------------------------------------------------------
    memory_mb = config['ray']['object_store_memory_mb']
    num_workers = config['ray']['num_workers']
    
    logger.info("STEP 1: INITIALIZATION")
    logger.info(f"Initializing Ray Cluster with {memory_mb}MB Object Store and {num_workers} Workers.")
    
    ray.init(
        ignore_reinit_error=True,
        object_store_memory=memory_mb * 1024 * 1024
    )
    
    start_time = time.time()
    logger.info("Ray initialized successfully.")
    
    # ---------------------------------------------------------
    # STEP 2: ASSET CHECK & PREPARATION (NO CACHING)
    # ---------------------------------------------------------
    logger.info("STEP 2: ASSET CHECK")
    models_dir = config['pipeline']['models_dir']
    model_path = os.path.join(models_dir, "lid.176.bin")
    
    if not os.path.exists(model_path):
        logger.critical(f"FastText model not found at {model_path}. Exiting.")
        raise FileNotFoundError(model_path)
    
    logger.info("FastText model verified on disk. Will be loaded once per worker (Actor).")

    # ---------------------------------------------------------
    # STEP 3: ENVIRONMENT PREPARATION & INGESTION
    # ---------------------------------------------------------
    logger.info("STEP 3: ENVIRONMENT PREPARATION & INGESTION")
    output_dir = config['pipeline']['output_dir']
    logger.info(f"Cleaning output directory: {output_dir}")
    clean_directory(output_dir)
    
    # Download file to local cache
    input_url = config['pipeline']['input_url']
    local_input_path = "/app/data/input/raw_data.jsonl"
    download_file(input_url, local_input_path)

    # Read from local cache
    logger.info("Reading dataset into Ray...")
    ds = read_data(local_input_path)
    raw_count = ds.count()
    logger.info(f"Raw rows ingested: {raw_count}")

    # ---------------------------------------------------------
    # STEP 4: TRANSFORMATION (Map)
    # ---------------------------------------------------------
    logger.info("STEP 4: TRANSFORMATION & QUALITY CHECKS")
    logger.info("Applying TextProcessor (Normalization, Language ID, PII Redaction)...")
    
    # Pass the models directory path to the worker
    processed_ds = ds.map(
        TextProcessor,
        compute=ray.data.ActorPoolStrategy(size=num_workers),
        fn_constructor_kwargs={"models_dir": models_dir} # <--- Back to passing directory
    )

    # ---------------------------------------------------------
    # STEP 5: OBSERVABILITY & FILTERING
    # ---------------------------------------------------------
    logger.info("STEP 5: FILTERING AND OBSERVABILITY")
    
    final_ds = processed_ds.filter(lambda row: row["keep"]) # Filtering
    
    filtered_count = final_ds.count()
    dropped_count = raw_count - filtered_count
    logger.info(f"Rows remaining after initial filtering: {filtered_count}")
    logger.info(f"Total rows dropped by quality filters: {dropped_count}")

    # ---------------------------------------------------------
    # STEP 6: DEDUPLICATION
    # ---------------------------------------------------------
    logger.info("STEP 6: DEDUPLICATION")
    batch_size = config['processing']['batch_size_dedup']
    logger.info(f"Running partition-level deduplication (Batch Size: {batch_size})...")
    
    deduped_ds = final_ds.map_batches(
        dedup_batch,
        batch_format="pandas",
        batch_size=batch_size
    )

    # Calculate Dedup Stats
    deduped_count = deduped_ds.count()
    duplicates_removed = filtered_count - deduped_count
    
    logger.info(f"Rows remaining after deduplication: {deduped_count}")
    logger.info(f"Exact duplicates removed: {duplicates_removed}")

    # ---------------------------------------------------------
    # STEP 7: EXPORT
    # ---------------------------------------------------------
    logger.info("STEP 7: EXPORTING DATA")
    export_path = f"{output_dir}/training_ready"
    logger.info(f"Selecting columns and writing Parquet to: {export_path}")
    
    export_ds = deduped_ds.select_columns(["text", "lang", "lang_score", "tokens", "token_count"])
    write_parquet(export_ds, export_path)

    # ---------------------------------------------------------
    # FINAL SUMMARY (For log and JSON export)
    # ---------------------------------------------------------
    duration = time.time() - start_time
    
    final_summary = {
        "report_type": "PIPELINE_SUMMARY_AND_DROPS",
        "total_execution_time_s": round(duration, 2),
        "input_rows_raw": raw_count,
        "rows_filtered_quality": dropped_count,
        "rows_removed_dedup": duplicates_removed,
        "final_training_rows": deduped_count,
        "overall_retention_percent": round((deduped_count / raw_count) * 100, 2),
    }

    # Pass the final summary to be appended to stats.json
    save_stats(processed_ds, output_dir, final_summary)
    
    logger.info("------------------------------------------------------------")
    logger.info("PIPELINE SUMMARY REPORT")
    logger.info("------------------------------------------------------------")
    logger.info(f"Total Execution Time : {duration:.2f} seconds")
    logger.info(f"Input Rows           : {raw_count}")
    logger.info(f"Rows Filtered (Drop) : {dropped_count}")
    logger.info(f"Duplicates Removed   : {duplicates_removed}")
    logger.info(f"Final Training Rows  : {deduped_count}")
    logger.info(f"Overall Retention    : {final_summary['overall_retention_percent']:.2f}%")
    logger.info("------------------------------------------------------------")