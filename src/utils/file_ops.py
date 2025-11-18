import os
import shutil
import logging
import requests

logger = logging.getLogger(__name__)

def clean_directory(path: str):
    """
    Safely cleans directory contents.
    Logs the actions taken and warns on specific file deletion failures.
    """
    if not os.path.exists(path):
        logger.info(f"Directory does not exist. Creating new directory at: {path}")
        os.makedirs(path)
        return
    
    logger.info(f"Cleaning contents of existing directory: {path}")
    
    try:
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            try:
                if os.path.isfile(item_path) or os.path.islink(item_path):
                    os.unlink(item_path)
                elif os.path.isdir(item_path):
                    shutil.rmtree(item_path)
            except Exception as e:
                # Log warning but allow cleanup to continue for other files
                logger.warning(f"Failed to delete item: {item_path}. Error: {e}")
                
        logger.info(f"Directory cleaned successfully: {path}")

    except Exception as e:
        logger.error(f"Critical error accessing directory {path}: {e}")

def download_file(url: str, dest_path: str):
    """
    Downloads a file from a URL to a local path using stream=True.
    Skips download if file already exists (caching).
    """
    logger.info(f"Initiating download check for: {dest_path}")

    if os.path.exists(dest_path):
        logger.info(f"Cache Hit: File already exists at {dest_path}. Skipping download.")
        return

    # Ensure parent dir exists
    parent_dir = os.path.dirname(dest_path)
    if not os.path.exists(parent_dir):
        logger.info(f"Creating parent directory for download: {parent_dir}")
        os.makedirs(parent_dir, exist_ok=True)

    logger.info(f"Cache Miss: Starting download from {url}...")
    
    try:
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            
            # Optional: Log content length if provided by server
            total_size = r.headers.get('content-length')
            if total_size:
                logger.info(f"File size reported by server: {int(total_size)/1024/1024:.2f} MB")

            with open(dest_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192): 
                    f.write(chunk)
                    
        logger.info(f"Download completed successfully: {dest_path}")
        
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP Error during download (Status {e.response.status_code}): {e}")
        raise e
    except Exception as e:
        logger.error(f"Download failed: {e}")
        raise e