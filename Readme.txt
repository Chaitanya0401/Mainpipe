Readme file

Mainpipe: Senior Data Engineer Take-Home Pipeline

This repository contains the mainpipe project, a containerized, modular data preparation pipeline built using Ray Data. Its purpose is to ingest raw, noisy JSONL data, apply strict quality and integrity filters, perform deduplication, and export the result as highly efficient, training-ready Parquet shards.

The pipeline is engineered for scalability and observability, demonstrated by its modular structure, external configuration via config.yaml, and robust logging system.

1. Prerequisites

To run this project, you need the following tools installed and operational on your system:

Git: For cloning the repository.

Docker Engine: Docker Desktop (or equivalent, like OrbStack/Podman) must be installed and configured.

PowerShell / Git Bash: Used to execute the native run scripts (run_pipeline.ps1 or run_pipeline.sh).

2. Installation and Configuration

A. Install Docker Desktop

Download: Download and install the application for your operating system (Windows or macOS).

Verify: Open your terminal and run docker info. If successful, the engine is running.

B. Configure Resources (Crucial for Ray)

Ray Data requires significant memory for object storage, which the Docker VM limits by default. If the memory is too low, the pipeline will fail with OOM (Out-of-Memory) errors, as seen during development.

Open Docker Desktop Settings (the gear icon).

Navigate to Resources (or Settings > Resources).

Memory: Allocate at least 6GB of physical memory to the Docker VM. (The pipeline uses 4GB for the Ray Object Store, requiring a buffer).

Click Apply & Restart.

C. Clone the Repository

git clone [YOUR_REPOSITORY_URL]
cd mainpipe


3. Setup and Execution

A. Review Configuration

The pipeline parameters are externalized in config.yaml. The memory settings are configured for stability:

Ray Object Store: object_store_memory_mb: 4096 (4 GB)

Workers: num_workers: 2 (Configured for stability in a low-resource environment).

B. Run the Pipeline

The project includes native scripts to handle the necessary Docker commands (build, volume mounting, memory allocation) automatically.

Choose the command appropriate for your operating system's shell and ensure you are in the project root directory:

Option 1: Windows (PowerShell)

.\run_pipeline.ps1


Option 2: Linux / macOS / Git Bash

./run_pipeline.sh


4. Verification and Artifacts

Upon successful completion, the pipeline generates the following artifacts in your local project folder:

Artifact

Location

Purpose

Training Data (Shards)

data/output/training_ready/*.parquet

The final, clean, tokenized dataset ready for consumption by LLM training frameworks.

Data Passport (Metrics)

data/output/stats.json

Provides the Inspectability required for evaluation. Contains the aggregate counts for every row drop reason (language filtering, noise, length, etc.).

Audit Log

logs/pipeline_YYYYMMDD_HHMMSS.txt

Detailed, timestamped history of the entire process, including memory initialization, volume of rows at each stage, and error tracking.