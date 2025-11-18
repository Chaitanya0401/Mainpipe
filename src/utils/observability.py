import ray
import json
import os
import logging

logger = logging.getLogger(__name__)

def save_stats(ds: ray.data.Dataset, output_dir: str, final_summary: dict):
    """
    Calculates drop statistics and appends pipeline summary to stats.json.
    """
    logger.info("Starting observability metrics aggregation...")

    stats_path = os.path.join(output_dir, "stats.json")
    
    try:
        # -------------------- Drop Reason Breakdown --------------------
        logger.info("Grouping dataset by 'drop_reason' to calculate distribution...")
        stats_ds = ds.groupby("drop_reason").count()
        
        logger.info("Materializing drop metrics...")
        stats_rows = stats_ds.take_all()
        drop_stats = {row["drop_reason"]: row["count()"] for row in stats_rows}

        logger.info(f"Captured Drop Statistics: {drop_stats}")
        
        # -------------------- Write JSON (Merge existing if exists) --------------------
        full_stats = {
            "drop_reason_stats": drop_stats,
            "pipeline_summary": final_summary
        }

        if os.path.exists(stats_path):
            logger.info("Existing stats.json found. Merging...")
            try:
                with open(stats_path, "r") as f:
                    existing = json.load(f)

                # Combine dictionaries
                full_stats = {**existing, **full_stats}
            except Exception as read_error:
                logger.error(f"Failed reading existing stats file, overwriting. Reason: {read_error}")

        with open(stats_path, "w") as f:
            json.dump(full_stats, f, indent=2)

        logger.info(f"Saved updated statistics to: {stats_path}")

    except Exception as e:
        logger.error(f"Failed while saving observability metrics: {e}")