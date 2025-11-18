import yaml
import os
import logging

# Initialize logger for this module
logger = logging.getLogger(__name__)

def load_config(config_path: str = "config.yaml") -> dict:
    """
    Loads configuration from YAML file.
    Logs the loading process and any errors encountered.
    """
    logger.info(f"Attempting to load configuration from: {config_path}")

    if not os.path.exists(config_path):
        error_msg = f"Config file not found at {config_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        
        logger.info("YAML configuration parsed successfully.")
        return config

    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML content: {e}")
        raise e
    except Exception as e:
        logger.error(f"Unexpected error loading config: {e}")
        raise e