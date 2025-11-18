FROM python:3.10-slim

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y \
    build-essential \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Download models (Persisted in image)
RUN mkdir -p /app/models && \
    wget -O /app/models/lid.176.bin https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.bin

# Python Deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- NEW: Download NLTK Data during build ---
RUN python -m nltk.downloader stopwords

# Copy Config and Source Code
COPY config.yaml .
COPY src/ src/

# Add src to path
ENV PYTHONPATH="/app"

# Entrypoint
ENTRYPOINT ["python", "src/pipeline.py"]