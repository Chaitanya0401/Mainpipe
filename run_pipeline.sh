#!/bin/bash

set -e  # Exit immediately if a command exits with a non-zero status

IMAGE_NAME="mainpipe"

echo "===== Creating directories ====="
mkdir -p data/output
mkdir -p logs

echo "===== Building Docker image ====="
docker build -t $IMAGE_NAME .

echo "===== Running pipeline ====="
docker run --rm \
    --shm-size=5g \
    -v "$(pwd)/data:/app/data" \
    -v "$(pwd)/logs:/app/logs" \
    $IMAGE_NAME

echo "===== Done! Output stored in data/output/ ====="
