import argparse
import logging
import sys
from src.settings import load_config
from src.utils.logging_config import setup_logging
from src.orchestrator import run_pipeline

def main():
    parser = argparse.ArgumentParser(description="Mainpipe ETL")
    parser.add_argument("--config", type=str, default="config.yaml")
    args = parser.parse_args()

    # 1. Setup Logging (passing the logs directory)
    logger = setup_logging(log_dir="logs")
    
    logger.info("============================================================")
    logger.info("MAINPIPE ETL PROCESS STARTED")
    logger.info("============================================================")
    logger.info(f"Loading configuration from: {args.config}")

    # 2. Load Config
    try:
        config = load_config(args.config)
        logger.info("Configuration loaded successfully.")
    except Exception as e:
        logger.critical(f"Failed to load configuration: {e}")
        sys.exit(1)

    # 3. Delegate to Orchestrator
    try:
        logger.info("Delegating execution to Orchestrator...")
        run_pipeline(config)
        
        logger.info("============================================================")
        logger.info("PIPELINE EXECUTION COMPLETED SUCCESSFULLY")
        logger.info("============================================================")
        
    except Exception as e:
        logger.exception("CRITICAL FAILURE: The pipeline crashed.")
        logger.info("============================================================")
        sys.exit(1)

if __name__ == "__main__":
    main()