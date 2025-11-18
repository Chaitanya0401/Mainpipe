import logging
import os
import datetime
import sys

def setup_logging(log_dir: str = "/app/logs", name: str = "Mainpipe"):
    """
    Sets up logging to file and console.
    Creates a new log file with a timestamp for every run.
    """
    # 1. Create logs directory if it doesn't exist
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # 2. Generate timestamped filename (e.g., logs/pipeline_20231115_143000.txt)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"pipeline_{timestamp}.txt"
    log_path = os.path.join(log_dir, log_filename)

    # 3. Configure Logging
    # We capture everything from INFO level and up
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Prevent adding duplicate handlers if function is called multiple times
    if logger.hasHandlers():
        logger.handlers.clear()

    # --- Handler 1: File Handler (Saves to logs/log.txt) ---
    file_handler = logging.FileHandler(log_path, mode='w', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s', 
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)

    # --- Handler 2: Console Handler (Prints to screen) ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)

    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # Log the file creation immediately so we know where to look
    logger.info(f"Log file created at: {log_path}")

    return logger