# Mainpipe: Senior Data Engineer Take-Home Report

---

## 1. Executive Summary and Architectural Intent

The **Mainpipe project** delivers a fully containerized, end-to-end data preparation pipeline built on **Ray Data**. The primary goal was to process raw, multi-domain web data into a tokenized, LLM-ready format, prioritizing:

- **Scalability**
- **Resilience**
- **Granular Observability**

### Core Design Philosophy: _Integration over Implementation_

Instead of implementing fundamental data structures from scratch (e.g., custom threading or deduplication logic), the solution leverages and customizes well-established open-source building blocks:

- Ray  
- FastText  
- Tiktoken  
- NLTK  

This approach minimizes maintenance burden, improves performance, and aligns the architecture with modern ML production ecosystems.

---

## 2. System Architecture and Tooling

### 2.1 Modular Pipeline Design

The pipeline was built around **Separation of Concerns (SoC)**:

| Component | Files | Responsibility |
|----------|-------|----------------|
| **Orchestration** | `orchestrator.py`, `pipeline.py` | Manages Ray cluster setup, memory configuration, and stage sequencing (Ingestion → Transform → Export). |
| **Configuration** | `config.yaml`, `settings.py` | Externalizes all tunable parameters (e.g., memory limits, quality thresholds). |
| **Processing Layer** | `text_processor.py` | Performs normalization, filtering, PII redaction, and tokenization via Ray Actors. |
| **IO Layer** | `reader.py`, `writer.py` | Handles S3 ingestion and Parquet export, keeping compute independent of storage. |

---

### 2.2 Alignment with Open-Source Best Practices

Dependencies were selected based on adoption and benchmarking across leading LLM datasets (Llama, RedPajama, StarCoder).

| Component | Technology | Industry Precedent |
|----------|------------|--------------------|
| Compute | **Ray Data** | Preferred over Spark for ML-centric distributed workloads. |
| Language Identification | **FastText (lid.176)** | Used in CCNet / Meta pipelines. |
| Tokenization | **Tiktoken** | High-speed Rust-backed tokenization, compatible with GPT models. |
| Storage | **Parquet / Arrow** | Optimized for columnar compression and GPU loader compatibility. |

---

## 3. Data Integrity and Observability

### 3.1 Filtering and Data Quality Strategy

Filtering was intentionally conservative to protect downstream model integrity.

| Metric Type | Implementation | Rationale |
|------------|----------------|-----------|
| Noise / Integrity Checks | Symbol ratio (<0.6), repetition ratio (<0.1), stopword presence | Lightweight heuristics act as proxies for high-cost deep quality scoring. |
| Linguistic Validation | FastText confidence threshold (≥0.6) and English-only filtering | Removes OCR noise and low-confidence ambiguous text. |
| Deduplication | Exact, partition-level sets via `map_batches` | Prevents Out-of-Memory failures that occur with global dataset shuffles. |
| PII Handling | Pattern-based redaction of emails and IPs (`<EMAIL>`, `<IP>`) | Preserves sentence structure while protecting privacy. |

---

### 3.2 Observability and Inspection

Two layers of observability ensure traceability and inspectability:

- **Structured Logging** → timestamped audit logs (`logs/pipeline_YYYYMMDD_HHMMSS.txt`)
- **Data Passport / Statistics Surface** → exported as `stats.json`

Tracked metadata includes:

| Metric | Captured As | Purpose |
|--------|-------------|---------|
| Drop reasons | `drop_reason` field | Supports histogram breakdown of content quality failures. |
| Deduplication Volume | Logged within orchestrator | Completes the data funnel audit trail. |

---

## 4. Performance and Scaling Plan

### 4.1 Production-Ready Output

The pipeline produces tokenized, shard-ready, columnar data:

- **Tokenized integer arrays** via Tiktoken
- **Compressed Parquet output**
- **Sharded with `min_rows_per_file=1000`** for parallel batch streaming into GPU workers

Schema consistency allows seamless mixture-dataset workflows (books, web, code datasets).

---

### 4.2 Path to Petabyte-Scale Evolution

Ray enables linear migration from single-node Docker execution to multi-node cloud clusters.

| Scaling Dimension | Challenge at PB-Scale | Strategy |
|------------------|----------------------|----------|
| Compute | Single-node OOM and slow throughput | Deploy Ray using **KubeRay** or managed services (AWS EMR / GKE). |
| Deduplication | Global shuffle becomes costly | Implement **MinHash LSH** for approximate near-duplicate detection. |
| Storage | Risk of corruption & version drift | Store shards in **Delta Lake / Iceberg** with ACID guarantees. |
| Latency | Actor initialization overhead | Persist FastText and tokenizer models in long-running **Ray Actors**. |

---

## ✔ Summary

The Mainpipe solution demonstrates a scalable, modular, and production-aligned approach to LLM-scale dataset preparation using **Ray and modern ML infrastructure patterns**. The architecture favors extensibility, operational clarity, and future-proof scaling pathways based on industry-proven designs.

---
