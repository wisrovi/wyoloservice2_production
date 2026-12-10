<p align="center">
  <a href="https://linkedin.com/in/wisrovi-rodriguez"><img src="https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="https://wisrovi.dev"><img src="https://img.shields.io/badge/Author-wisrovi.dev-111827?style=for-the-badge&logo=google-chrome&logoColor=white" alt="Portal" /></a>
  <a href="https://orcid.org/0009-0005-0710-1861"><img src="https://img.shields.io/badge/ORCID-0009--0005--0710--1861-A6CE39?style=for-the-badge&logo=orcid&logoColor=white" alt="ORCID" /></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge" alt="License" /></a>
</p>

# 🧠 NeuralForgeAI & WDarwin Ops - User & Production Deployment Guide

![Version](https://img.shields.io/badge/version-2.2.14-blue.svg)
![Status](https://img.shields.io/badge/status-production-success.svg)
![Docker](https://img.shields.io/badge/docker-ready-2496ED.svg?logo=docker)

| Metadata | Details |
| :--- | :--- |
| **Document Version** | `2.2.14` (Active Release) |
| **Last Reviewed** | `2026-12-10` |
| **Target Audience** | Machine Learning Engineers, MLOps Architects, DevOps Admins |
| **Cluster Scope** | Distributed GPU Training, Genetic Sweeps & Optuna Orchestration |
| **Primary Maintainer** | William Steve Rodriguez Villamizar (wisrovi) |

---

**NeuralForgeAI** (and its control panel **WDarwin Ops**) is an enterprise-grade platform designed for **distributed orchestration, scalable training, and evolutionary hyperparameter optimization (Genetic Algorithms)** targeting advanced computer vision architectures, specifically **YOLOv8**, **YOLOv11**, and **YOLO26**.

The core objective of this system is to decouple the user interface layer from the heavy-compute layer. This entire orchestration and its underlying capabilities are achieved using the **wisrovi-suit** (https://github.com/wisrovi/w-cli). It enables researchers and developers to submit simple YAML configurations to a centralized cluster. The cluster autonomously handles load balancing, priority assignment, model evolution (mutations through genetic algorithms), and structured metric logging.

---

## 📌 Table of Contents
*   [🛠️ Tech Stack](#️-tech-stack)
*   [⚖️ Train Service 1 vs. Train Service 2 Comparison](#️-train-service-1-vs-train-service-2-comparison)
*   [🔗 Sibling Repositories Portfolio](#-sibling-repositories-portfolio)
*   [🗺️ System Architecture](#️-system-architecture)
*   [📦 MinIO S3 Bucket & Artifacts Structure](#-minio-s3-bucket--artifacts-structure)
*   [⛓️ Celery Priority Queues & Task Routing](#️-celery-priority-queues--task-routing)
*   [🚀 Installation & Deployment Guide](#-installation--deployment-guide)
*   [📖 User Guide & Operations](#-user-guide--operations)
*   [⚙️ Config Template (base_config.yaml)](#️-config-template-base_configyaml)
*   [🎛️ Advanced Optuna Sweeper Tuning Guide](#️-advanced-optuna-sweeper-tuning-guide)
*   [🤖 Model Context Protocol (MCP) Integration](#-model-context-protocol-mcp-integration-wyoloservice-mcp)
*   [📂 Repository Directory Tree](#-repository-directory-tree)
*   [🔌 Services & Ports Quick Reference](#-services--ports-quick-reference)
*   [📊 Logs & Telemetry Commands](#-logs--telemetry-commands)
*   [🔍 Troubleshooting & Maintenance](#-troubleshooting--maintenance)
*   [🔒 Security & Samba Network Hardening](#-security--samba-network-hardening)
*   [📊 Hardware Benchmarks & Performance Profiles](#-hardware-benchmarks--performance-profiles)
*   [👥 Developer & Contribution Guidelines](#-developer--contribution-guidelines)
*   [👨‍💻 Author & Open Source Creator](#-author--open-source-creator)

---

## 🛠️ Tech Stack (Key Technologies and Libraries)

The project is built upon a robust, high-performance infrastructure:

### Frontend (UI)
*   **Core:** React 19, TypeScript
*   **Build System:** Vite, Node.js (18-alpine)
*   **Styling:** Tailwind CSS (v3.4, Native PostCSS)
*   **Icons:** Lucide React (Flame, Activity, Rocket, etc.)

### Backend (API & Orchestration)
*   **API Gateway:** FastAPI, Python 3.10, Uvicorn (RESTful Endpoints)
*   **Task Queue:** Celery
*   **Hyperparameter Optimization:** Optuna (evolutionary algorithms, TPESampler)
*   **System Telemetry:** `psutil` (real-time hardware monitoring)

### Infrastructure & Data
*   **Message Broker / State:** Redis
*   **Relational Database:** PostgreSQL (to house Optuna studies on port `23436`)
*   **Artifacts Storage:** MinIO (S3-Compatible API on port `23439`, Console on `23440`, Filebrowser on `23448`)
*   **Experiment Tracking:** MLflow (port `23435`)
*   **Deployment & Resilience:** Docker Compose, Systemd (Watchdog services), Watchtower (auto-updates)
*   **Kubernetes Orchestration:** Kubernetes DaemonSets (Invoker & Dozzle), Downward API dynamic node IP injection, Ephemeral GPU Jobs/Pods, and Dozzle real-time log streaming UI.

---

## ⚖️ Train Service 1 vs. Train Service 2 Comparison

NeuralForgeAI (Train Service 2) represents a complete architectural paradigm shift. The table below highlights how the system evolved from the legacy [Train Service 1](file:///home/william.rodriguez/Documents/w_libraries/train_service_1/wyoloservice) (a fragile, single-node script) into an enterprise-ready, resilient, and distributed MLOps powerhouse.

| ID | Feature / Dimension | Train Service 1 (Legacy / "Teenager Guard") | Train Service 2 (Modern / "The Terminator") |
| :---: | :--- | :--- | :--- |
| **01** | **Resource Isolation & Allocation** | **Monopolistic:** The worker process hogged all host RAM, CPU, and GPU resources across all trials, locking the machine completely. | **Single-Trial Concurrency:** Only occupies the host for a single trial (`--concurrency=1`), auto-releasing GPU/RAM and clean reaping zombie processes after each round. |
| **02** | **Hyperparameter Search Strategy** | **Basic & Random:** Parameter exploration was purely random and confined exclusively to the static bounds of the trials. | **Genetic HPO Engine:** Driven by genetic algorithms trained on vast historical YOLO runs, selecting optimal parameters based on model history (not just current trials). |
| **03** | **Historical Optimization Context** | **Memoryless:** No memory of past runs. Failed to leverage historical days or previous trial results to guide new searches. | **History-Aware:** Relies on a persistent PostgreSQL backend tracking all studies and trials. Uses historical data to continuously guide and optimize new parameter sweeps. |
| **04** | **Framework & Model Support** | **Rigid:** Lacked native updates or integration for newer architectures, causing immediate failures with newer versions. | **Universal Framework Support:** Fully and natively supports all YOLO updates, including advanced vision models like YOLO26 out-of-the-box. |
| **05** | **Storage & Datastore Stability** | **Volatile Local Storage:** Disk space filled up continuously due to unbounded MLflow metrics and datasets, causing catastrophic OS lockups. | **Smart Decoupled Storage:** Centralized MinIO S3 and PostgreSQL integration with autonomous rules defining what artifacts to keep or automatically purge. |
| **06** | **Resource Scaling Limits** | **Hard-Capped:** Strictly restricted to whatever hardware was shared locally; incapable of distributed scaling. | **Virtual Resource Pooling:** Pools resources across nodes. If 10 nodes share 1GB GPU/RAM each, a user can train a single large 9GB GPU model dynamically. |
| **07** | **Documentation & Telemetry Summaries** | **Manual:** Documentation (EDA and post-training analysis) was written entirely by the user. | **Automated Insights:** Automatically generates and streams EDA graphs, confusion matrices, F1 curves, and metrics directly to MLflow and MinIO. |
| **08** | **Configuration Safety** | **Brittle & Silent Failures:** A single syntax error (like an extra space in the YAML file) resulted in immediate silent training failures. | **Pre-flight Compilation & Verification:** Integrated Model Context Protocol (MCP) and schemas validate the config structure and report clear diagnostics. |
| **09** | **GPU Driver Connections** | **Unstable:** High risk of losing connection to the GPU after execution, requiring physical machine reboots. | **Resilient Driver Hooking:** Automatically mounts and hooks the GPU cleanly every time, assuming the driver itself is without fatal errors. |
| **10** | **System Stability & Zombie Cleanup** | **Fragile Host State:** Resources routinely hung. Zombie processes and GPU/RAM leaks forced physical machine reboots. | **Indestructible Watchdogs:** Systemd Watchdog services monitor invokers, containerizing runtime processes to prevent system-wide memory or thread leaks. |
| **11** | **Samba Multi-OS Sharing** | **Brittle & Fragile:** Sharing Samba paths between different operating systems (Linux/Windows) was highly unstable and prone to crash mid-trial. | **Hardened Mount Controls:** Automated scripts mounting CIFS shares via secure, restricted credential files (`chmod 600`) with high cross-OS resilience. |
| **12** | **AI Agentic Integration (MCP)** | `--` | **Native FastMCP Server:** Exposes custom tools allowing AI agents (like Antigravity) to monitor status, validate datasets, and launch sweeps using natural language. |
| **13** | **User Interface (UI)** | `--` | **WDarwin Ops SPA:** Modern React UI dashboard showing real-time host telemetry, remote file exploration, and visual study histories. |
| **14** | **Auto-Updates (CI/CD)** | `--` | **Watchtower Integration:** Autonomous hot-reloading checks Docker Hub every 10 minutes and updates active worker nodes with zero downtime. |
| **15** | **Study Resiliency & Recovery** | `--` | **State Persistence:** PostgreSQL-backed state machine. Studies can be paused, resumed, or recovered seamlessly after system blackouts or master crashes. |
| **16** | **Remote Integration Gateway** | `--` | **FastAPI Gateway:** Exposes REST API endpoints allowing any remote service to submit, monitor, and cancel training runs. |
| **17** | **Task Priority Routing** | `--` | **Multi-Priority Routing:** Celery-driven task queue with dynamic priority levels (`gpus_high`, `gpus_medium`, `gpus_low`) and concurrent execution load-balancing. |
| **18** | **Integrated Smoke Tests Suite** | `--` | **1-Click Smoke Test Runner:** GUI-triggered dry-runs or advanced E2E YOLO26 multi-task pipelines (Classify, Detect, Segment) for immediate validation. |
| **19** | **Pre-flight Dataset Verification** | `--` | **Dataset Auto-Repair Engine:** Runs pre-flight checks on datasets and automatically triggers repairs/auto-reparation before initiating YOLO sweeps. |
| **20** | **Dynamic Auto-Batching Adaptation** | `--` | **Dynamic Auto-Batching:** Utilizing `batch: -1` leverages YOLO’s internal hardware-capacity engine to auto-scale batches up to 90% VRAM safety. |
| **21** | **Automated Installation Wrapper** | `--` | **1-Click Setup Script:** Executable installation package wraps all services, configurations, watchdogs, and mount structures in one command. |
| **22** | **Container Shared Memory Tuning** | `--` | **Automatic SHM Allocation:** Automatically claims and configures shared memory boundaries (e.g. `--shm 24G`) preventing PyTorch dataloader crashes. |
| **23** | **Optuna Dashboard Integration** | `--` | **Direct PG Database Visualizer:** Exposes study database tables to Optuna Dashboard in real-time, allowing advanced analytical parameter plotting. |
| **24** | **Centralized Study Management** | `--` | **Celery Study Manager:** A dedicated background daemon orchestrating genetic study mutations and task routing, decoupling state from compute. |
| **25** | **Real-time Host Telemetry** | `--` | **Dynamic Telemetry Daemon:** Ingests live hardware status (CPU, RAM, Disk Space) on active GPU workers and streams it to the UI. |
| **26** | **Samba Credentials Hardening** | `--` | **Encapsulated Security:** Encrypted credential files (`chmod 600`) restricted exclusively to root ownership, hiding passwords from configurations. |
| **27** | **Centralized S3 Artifact Mapping** | `--` | **MinIO S3 Integration:** Streams all weights (`best.pt`/`last.pt`), csv logs, and curves directly to a secure, persistent S3 storage container. |
| **28** | **Isolated Docker Network Boundary** | `--` | **Control Network Isolation:** Control plane components isolated inside `control_network`, safeguarding databases from external intrusion. |
| **29** | **YOLO Native Augmentation Sweeps** | `--` | **Data Augmentations Optimization:** Directly tunes spatial and color changes (`flipud`, `fliplr`, `mosaic`, `mixup`, `copy_paste`) via Optuna YAML settings. |
| **30** | **Unified Orchestration Commands** | `--` | **Makefile Interface:** Centralized Makefile to start/stop the API, celery queues, databases, and environments (`make start_all`, `make stop_all`). |
| **31** | **Decoupled Architecture Profiles** | `--` | **Multi-Compose Setup:** Decoupled YAML configuration layers separating API Gateway, datastores, and celery task queues. |
| **32** | **Centralized Environment Loaders** | `--` | **Unified .env Loader:** Direct ingestion of `control_host.env` variables across all docker services, preventing hardcoded connection credentials. |
| **33** | **Multi-task Verification Baselines** | `--` | **Standardized Tasks Examples:** Built-in template configurations for Classification, Object Detection, and Instance Segmentation tasks. |
| **34** | **Pre-flight Write Mount Validation** | `--` | **Samba Touch Verification:** Automatically tests write capability by writing a `.mount_test` file on Samba CIFS share before accepting study tasks. |
| **35** | **Isolated Multi-GPU Cluster Routing** | `--` | **Dynamic GPU ID Binding:** Supports isolated routing to explicit GPUs via `extras.gpu.id` configuration, preventing parallel jobs collision. |
| **36** | **Persistent Datastore Bind Mounts** | `--` | **Host Volume Mapping:** Binds container data (PostgreSQL, Redis, MinIO) directly to the host filesystem, preventing data loss on updates. |
| **37** | **Optimized Production UI Builds** | `--` | **Vite Production Bundler:** Dedicated compilation stages using Node-alpine to build highly optimized React assets. |
| **38** | **Study DB Parallel Analysis** | `--` | **PostgreSQL Port Exposure:** Allows external Optuna analysis tools to query study progress without locking main databases. |
| **39** | **Programmatic S3 Data Exporter** | `--` | **Boto3 API Integration:** Scripted S3 clients allow programmatic downloads of weight checkpoints directly from MinIO using python codes. |
| **40** | **Dynamic Sweep Metrics Direction** | `--` | **Bi-Directional Optimization:** Supports defining `direction: minimize` or `direction: maximize` inside YAML config sweeps. |
| **41** | **Categorized Artifact File Hierarchy** | `--` | **MLflow Experiment Prefix Trees:** Organizes artifacts in MinIO under structured directories mapping `<experiment_id>/<run_uuid>`. |
| **42** | **Onion-Layer Architecture Extensibility** | `--` | **Extensible Execution Layers:** Allows attaching custom execution steps before, during, or after training sweeps (e.g. running stats, notifications). |
| **43** | **Automated EDA Document Layer** | `--` | **Onion Layer EDA:** Automatic execution layer that builds and generates a comprehensive Exploratory Data Analysis report. |
| **44** | **vLM-based Dataset Auto-Descriptions** | `--` | **Onion Layer vLM:** Evaluates dataset samples with Vision-Language Models to automatically generate self-descriptive reports. |
| **45** | **Explainable AI Activations (Grad-CAM)** | `--` | **Grad-CAM Activation Layer:** Runs post-training analysis visualizing exact features the model pays attention to (e.g. orejas instead of head), prompting dataset augmentation. |
| **46** | **Urgent Queue Bypass** | `--` | **Priority Queue Escalation:** Allows urgent runs to bypass queues of 100+ tasks, seizing the first available computing node. |
| **47** | **Cloud Native Elastic Execution** | `--` | **Docker & Kubernetes (K8s):** Fully supports deployment under Kubernetes node clusters with horizontal auto-scaling capability. |



---

## 🧩 Project Components (Ecosystem Repositories)

The NeuralForgeAI ecosystem is composed of 7 sibling repositories, orchestrating different layers of the distributed workflow:

| Repository / Component | Local Directory | GitHub Link | Description & Purpose |
| :--- | :--- | :--- | :--- |
| **Production Hub** | `wyoloservice2_production` | [wisrovi/wyoloservice2_production](https://github.com/wisrovi/wyoloservice2_production) | **(This repository)** Master deployment files, unified Makefiles, Samba credentials, and node setup scripts. |
| **Control Server** | `wyoloservice2_control_server` | [wisrovi/wyoloservice2_control_server](https://github.com/wisrovi/wyoloservice2_control_server) | Master data foundation stack, housing Redis, PostgreSQL (Optuna DB), MinIO (S3 storage), and MLflow. |
| **API Gateway & UI** | `NeuralForgeAI` | [wisrovi/NeuralForgeAI](https://github.com/wisrovi/NeuralForgeAI) | Houses the REST API Gateway (FastAPI on port `23442`) and the WDarwin Ops Single Page App dashboard (React on port `23432`). |
| **Study Manager** | `wyoloservice2_manager` | [wisrovi/wyoloservice2_manager](https://github.com/wisrovi/wyoloservice2_manager) | Celery study manager executing the Optuna genetic hyperparameter optimization trials loop. |
| **Worker Invoker** | `wyoloservice2_invoker` | [wisrovi/wyoloservice2_invoker](https://github.com/wisrovi/wyoloservice2_invoker) | GPU-node background daemon consuming Redis tasks queue and launching executor containers. |
| **YOLO Training Worker** | `wyoloservice2_worker` | [wisrovi/wyoloservice2_worker](https://github.com/wisrovi/wyoloservice2_worker) | Ephemeral YOLO container codebase (`wtrain`) performing real dataset validation and model training on GPUs. |
| **Model Context Protocol** | `wyoloservice2_mcp` | [wisrovi/wyoloservice2_mcp](https://github.com/wisrovi/wyoloservice2_mcp) | FastMCP server exposing tools to LLMs (Claude, Antigravity) for automated, natural-language cluster control. |
| **Research & Papers** | `wyoloservice2_paper` | [wisrovi/wyoloservice2_paper](https://github.com/wisrovi/wyoloservice2_paper) | Research papers, LaTeX drafts, methodological definitions, and the ecosystem's global publication Roadmap. |

---

## 🗺️ System Architecture

```mermaid
graph TD
    Client((Researcher / Browser)) -->|HTTP/REST| UI[WDarwin Ops React UI :23432]
    Client -->|HTTP/REST| API[FastAPI Gateway :23442]
    UI -->|Dynamic Sync| API
    
    subgraph "Control Plane (Master Node)"
        API -->|YAML Queue| Redis[(Redis Broker :23438)]
        API -->|Telemetry| Redis
        Redis <--> Manager[Celery Manager Optuna]
        Manager <--> PostgreSQL[(PostgreSQL :23436)]
        MLflow[MLflow Server :23435] <--> PostgreSQL
        MinIO[(MinIO S3 :23448)]
    end

    subgraph "Compute Fleet (GPU Nodes)"
        Worker1[Invoker GPU 01]
        Worker2[Invoker GPU 02]
        WorkerN[Invoker GPU N]
    end

    Manager -->|Dispatches Trials| Redis
    Redis -->|Consumes Queue| Worker1
    Redis -->|Consumes Queue| Worker2
    Redis -->|Consumes Queue| WorkerN
    
    Worker1 -->|Logs Epochs/Loss| MLflow
    Worker1 -->|Uploads best.pt / results.json| MinIO
```

---

## 📦 MinIO S3 Bucket & Artifacts Structure

All training runs automatically stream weights, metrics, and configurations to the MinIO object storage. The files are organized within the `mlflow-artifacts` bucket under the following prefix tree:

```
mlflow-artifacts/
└── <experiment_id>/              # Optuna study database ID (e.g. 2, 3, 4)
    └── <run_uuid>/               # Unique MLflow Run ID
        ├── artifacts/            # Output assets folder
        │   ├── results.json      # Final accuracy metric file, e.g. {"accuracy": 0.7059}
        │   ├── model_weights/    # Contains PyTorch trained weights
        │   │   ├── best.pt       # Best epoch weights checkpoint
        │   │   └── last.pt       # Last epoch weights checkpoint
        │   ├── evaluation_metrics/ # Performance graphs
        │   │   ├── F1_curve.png
        │   │   ├── PR_curve.png
        │   │   ├── confusion_matrix.png
        │   │   └── results.csv
        │   ├── extras/           # Deep Research & Forensic analysis
        │   │   ├── GLOBAL_RESEARCH_EXPLANATION.md # Cross-module AI scientific analysis
        │   │   ├── llm/          # Consolidated reports (Markdown/DOCX)
        │   │   ├── model_focus/  # Eigen-CAM & Grad-CAM visual heatmaps with DESCRIPTION.md
        │   │   ├── quantitative_xai/ # Quantitative explainability metrics with DESCRIPTION.md
        │   │   └── [adversarial, bootstrap, robustness, etc.]/ # Forensic modules with their DESCRIPTION.md
        │   └── training_artifacts/ # Run config copies
        │       ├── base_config.yaml
        │       └── data.yaml
        ├── meta.yaml             # MLflow run metadata
        └── metrics/              # Live streamed metrics history
```

---

## ⛓️ Celery Priority Queues & Task Routing

The clúster balances manager studies and GPU task executions dynamically across multiple queues in Redis. When submitting a study via the API/UI, Celery routes tasks based on priority flags:

### 1. Management Queue (`managers`)
All initial configuration parsing and Optuna genetic loops run in the `managers` queue. The **Celery Study Manager** consumes this queue to schedule trial runs.

### 2. GPU Task Queues (`gpus_high`, `gpus_medium`, `gpus_low`)
When the Celery Manager generates a trial mutation, it routes the execution payload to the workers based on the study priority:
* **`priority: high`:** Routed to the `gpus_high` queue. Consumed first by available worker-invokers.
* **`priority: medium`:** Routed to the `gpus_medium` queue. Consumed when the high-priority queue is empty.
* **`priority: low`:** Routed to the `gpus_low` queue. Ideal for background or overnight sweeps (e.g. Smoke Tests run on `low`).

### 3. Node-Targeted & Debug Task Routing (`sweeper.debug`)
The Celery Study Manager parses the `debug` setting inside the `sweeper` block (`sweeper.debug`):
* **Direct Worker IP Routing (`sweeper.debug: "<WORKER_IP>"`):** When configured with a specific IP (e.g., `debug: "192.168.1.68"`), Celery bypasses generic priority pools and routes the task directly to the dedicated queue for that physical machine (`queue: "<WORKER_IP>"`). This guarantees that the trial executes on that exact GPU node.
* **Global Debug Queue (`sweeper.debug: true`):** When set to boolean `true`, tasks route to the `gpus_debug` queue, consumed only by workers specifically configured to process debug jobs.
* **Standard Priority Queuing (`sweeper.debug: false` or omitted):** Tasks route to standard priority queues based on `sweeper.priority` (`gpus_high`, `gpus_medium`, `gpus_low`).

> [!WARNING]
> **YAML Structure Requirement:** The `debug` parameter MUST be nested inside the `sweeper:` dictionary (`sweeper.debug`), NOT at the root level of the YAML. If placed at the root, the Manager's orchestrator ignores it and routes the job to the default `gpus_low` queue.

### 4. Worker Concurrency Settings
Worker-invoker nodes pull tasks using a concurrency cap to prevent out-of-memory errors on shared GPUs. Each worker daemon is configured by default with `--concurrency=1` to ensure strict single-GPU allocation per trial, though this can be scaled up on multi-GPU machines.

### 5. Optuna Study Lifecycle State Machine
Below is the status transition logic during the lifecycle of an optimization sweep:

```mermaid
stateDiagram-v2
    [*] --> PENDING : Submit YAML config
    PENDING --> RUNNING : Celery Manager pulls task
    state RUNNING {
        [*] --> MutateParams : Optuna suggests next trial parameters
        MutateParams --> DispatchWorker : Queue trial task (e.g. gpus_medium)
        DispatchWorker --> TrainYOLO : Run epoch loops on GPU Worker
        TrainYOLO --> LogMetrics : Write metrics to MLflow & MinIO
        LogMetrics --> MutateParams : Check if trials_count < n_trials
        LogMetrics --> [*] : trials_count == n_trials reached
    }
    RUNNING --> COMPLETED : All trials finish successfully
    RUNNING --> CANCELLED : POST /study/UUID/cancel (triggers study.stop)
    COMPLETED --> [*]
    CANCELLED --> [*]
```

---

## 🚀 Installation & Deployment Guide

### Prerequisites
*   Docker and Docker Compose v2.
*   NVIDIA Drivers and `nvidia-container-toolkit` installed on GPU nodes.
*   Network access between GPU Workers and the Master Host (exposed ports for PostgreSQL, Redis, FastAPI, MLflow, and MinIO).

### Step 1: Master Node Installation (Control Plane)
1. Navigate to the control server production directory:
   ```bash
   cd wyoloservice2_production/control_server
   ```
2. Configure the environment variables in `control_host.env` (assign the master's IP, database credentials, and S3 access keys).
3. Start all services using the unified Makefile:
   ```bash
   make start_all
   ```
   *This command creates the `control_network`, starts Redis/Postgres/MinIO/MLflow (`make start_env`), compiles and runs the FastAPI API & Frontend (`make start_api`), and boots the Celery Optuna manager (`make start_manager`).*

### Step 2: Compute Nodes Installation (GPU Workers)
On every machine equipped with an NVIDIA GPU, execute the automated Invoker installation:
```bash
curl -o download.sh https://raw.githubusercontent.com/wisrovi/wyoloservice2_production/refs/heads/main/02%20workers/download.sh && sh download.sh && cd wyolo_worker_setup && sudo ./install.sh
```
**What does this script do?**
1. Sets up the `wyolo_worker.service` daemon (an indestructible Systemd Watchdog that restarts the worker immediately upon failures).
2. Configures **Watchtower**, which runs in the background and checks every 10 minutes for newly built images on Docker Hub to update them without cluster interruption.
3. Sets up CIFS (Samba) mounts at `/wyolo/control_server` and `/wyolo/worker` to allow fast read/write access to configurations and datasets.

### Step 3: Quick Local Validation (Micro Train Tests)

Once a worker node is installed, you can perform quick, direct training validation checks on the GPU using the 3 example datasets. The purpose of these tests is to verify the correct local execution of the pipeline (verifying GPU driver compatibility, dataset path accessibility over Samba CIFS mount, S3 MinIO storage uploads, and MLflow logging) without submitting Celery tasks.

Upon successful completion of the tests:
- The trained models, S3 artifacts (`best.pt`, confusion matrices, evaluation curves), and a raw metrics results file `results.json` are written to the master MinIO storage.
- Real-time quantitative training statistics can be observed in the **MLflow Dashboard** (`http://<MASTER_IP>:23435`).

Download the validation script and run the respective test commands:

```bash
# Download and prepare the micro train script
wget https://raw.githubusercontent.com/wisrovi/wyoloservice2_production/refs/heads/main/02%20workers/micro_train.sh
chmod +x micro_train.sh

# Test 1: Color Ball Image Classification
# Purpose: Validates classification pipeline. Results are logged in MLflow under study name "color_ball_classification" (Experiment 2).
./micro_train.sh --config /examples/colorball.v8i.multiclass/base_config.yaml --gpu 80 --cpu 12 --ram 40 --shm 24

# Test 2: Electronics Component Object Detection
# Purpose: Validates bounding box detection pipeline. Results are logged in MLflow under study name "component_detection" (Experiment 3).
./micro_train.sh --config /examples/Deteksi_komponen_elektronik.v1i/base_config.yaml --gpu 80 --cpu 12 --ram 40 --shm 24

# Test 3: Architectural Floor Plan Instance Segmentation
# Purpose: Validates polygon instance segmentation pipeline. Results are logged in MLflow under study name "architecture_segmentation" (Experiment 4).
./micro_train.sh --config /examples/ArchitecturePlan/base_config.yaml --gpu 80 --cpu 12 --ram 40 --shm 24
```

---

## 📖 User Guide & Operations

### 1. Interacting via the Web UI (WDarwin Ops)
*   Access the UI via your browser: `http://<MASTER_IP>:23432`.
*   **Core Panels:**
    *   **Cluster Telemetry:** Live monitoring of CPU/GPU load, RAM usage, and disk space on active nodes.
    *   **Training Launcher:** Drag-and-drop YAML config uploader.
    *   **Study History:** Search, filter, and drill down into active/completed trials.
    *   **File Browser:** Remote explorer to navigate, inspect, and download generated trial model weights and metrics files directly from Samba CIFS storage mounts.
*   **Integrated Smoke Tests (Admin Only):**
    *   **Basic Smoke Test (⚡ Activity Icon):** Launches a dry-run study (`dry_run: true`) with 5 trials to verify complete Celery, Redis, API, and Invoker connectivity.
    *   **Advanced E2E Smoke Test (🔥 Flame Icon):** Launches three concurrent real GPU training runs (Classification, Detection, and Segmentation) using `yolo26` configurations to validate S3 artifact writes and MLflow tracking.

### 2. Interacting via the REST API

#### Submit a Training Study:
Send a `POST` request to the `/train` endpoint with your YAML configuration:
```bash
curl -X POST "http://<MASTER_IP>:23442/train" \
  -F "config_file=@my_experiment.yaml" \
  -F "mode=public" \
  -F "priority=medium"
```
*Response:* `{"status": "success", "study_id": "STUDY-UUID", "routing": "managers"}`

#### Retrieve Study Progress:
```bash
curl -X GET "http://<MASTER_IP>:23442/study/STUDY-UUID"
```
*Response:*
```json
{
  "study_id": "STUDY-UUID",
  "status": "COMPLETED",
  "fitness_metric": "metrics/mAP50",
  "direction": "maximize",
  "best_value": 0.7059,
  "best_params": {
    "lr0": 0.005,
    "momentum": 0.9
  },
  "trials_count": 10
}
```

#### Gracefully Cancel an Active Study:
```bash
curl -X POST "http://<MASTER_IP>:23442/study/STUDY-UUID/cancel"
```

#### Gateway HTTP Status Codes:
The API Gateway follows standard REST HTTP status reporting:

| Status Code | Description | Diagnostic Solution |
| :---: | :--- | :--- |
| **`200 OK`** | Request processed successfully (returned metrics data or successfully canceled running study). | No action required. |
| **`201 Created`** | Configuration validated and study successfully enqueued in Redis broker. | No action required. |
| **`400 Bad Request`** | Configuration YAML is missing, corrupt, or contains invalid syntax. | Verify YAML indentation and required fields (`model`, `train`, `sweeper`). |
| **`404 Not Found`** | Specified `study_id` UUID does not exist. | Verify study UUID spelling in PostgreSQL database records. |
| **`503 Service Unavailable`** | Control server core backend datastores are offline or unresponsive. | Inspect PostgreSQL (`:23436`) or Redis Broker (`:23438`) connection health. |

### 3. Visualizing Studies with Optuna Dashboard

Optuna stores hyperparameter trials data inside the PostgreSQL database. Researchers can start the visual **Optuna Dashboard** to analyze optimization graphs, parameters importance, and trials history:

```bash
# Install the Optuna Dashboard package
pip install optuna-dashboard

# Start the dashboard pointing to the PostgreSQL container port 23436
optuna-dashboard postgresql://postgres:postgres@<MASTER_IP>:23436/wyoloservice --port 23437
```
Once started, navigate to `http://<MASTER_IP>:23437` to interact with optimization plots.

### 4. Exporting & Deploying Trained Models

Once a trial completes, you can retrieve the trained weights (`best.pt`) to deploy them into production applications:

*   **Via WDarwin Ops (UI):** Open the studies logs explorer and download the weights directly from the browser.
*   **Via MinIO Console (S3 Browser):** Navigate to `http://<MASTER_IP>:23448` (Username: `minioadmin`, Password: `minioadmin`). Select the `mlflow-artifacts` bucket, drill down into your `<experiment_id>/<run_uuid>/artifacts/model_weights/`, and download `best.pt`.
*   **Programmatically (Python Boto3):**
    ```python
    import boto3

    s3 = boto3.client(
        's3',
        endpoint_url='http://<MASTER_IP>:23449',
        aws_access_key_id='minioadmin',
        aws_secret_access_key='minioadmin'
    )
    # Download the best weights to your local machine
    s3.download_file(
        'mlflow-artifacts',
        '<experiment_id>/<run_uuid>/artifacts/model_weights/best.pt',
        'best.pt'
    )
    ```

### 5. See logs in local

To monitor the entire orchestration lifecycle (Invoker daemon):
```bash
docker logs -f --tail 100 wyolo_invoker_$(hostname -I | awk '{print $1}')
```

To view the raw output of the ephemeral training container (Executor):
```bash
docker logs -f $(docker ps -a --filter "name=executor" --format "{{.ID}}")
```

---

## ⚙️ Config Template (`base_config.yaml`)

```yaml
model: "yolo26n.pt"         # Base architecture (yolo26n.pt, yolo26n-cls.pt, yolo26n-seg.pt)
type: "yolo"                # Framework type
train:
  batch: -1                 # Autotune batch size
  data: "/examples/Deteksi komponen elektronik.v1i.yolov8/data.yaml" # Absolute dataset path
  epochs: 5                 # Epoch count
  imgsz: 640                # Image resolution
  plots: true               # Generate curves and confusion matrix
sweeper:
  version: 1
  algorithm: optuna
  direction: maximize       # Optimize direction for target metric
  study_name: "example_experiment"
  fitness: "metrics/mAP50"  # Target metric to optimize
  tune: false               # Enable parameter tuning search
  sampler: "TPESampler"
  n_trials: 10              # Number of trials (mutations)
  priority: "low"           # Priority: "high", "medium", "low"
  debug: false              # Direct to node IP (e.g. "192.168.1.68"), true ("gpus_debug"), or false (standard queue)
  search_space:
    train:
      lr0: [ "loguniform", 1e-5, 1e-2 ]
      momentum: [ "uniform", 0.8, 0.99 ]
extras:
  gpu:
    id: 0
    limit: 0.95             # GPU load limit allocation
metadata:
  content: "Distributed optimization test"
  author: "William Rodriguez"
  documentation: "Evaluating YOLO26 detection performance."
```

---

## 🎛️ Advanced Optuna Sweeper Tuning Guide

The clúster's Optuna Manager parses the `sweeper` block in the YAML file to build dynamic search spaces for Genetic Algorithms and hyperparameter mutation loops. Below is the configuration syntax for customizing tuning strategies.

### 1. Optimization Directions
* **`direction: maximize`** (Default): Use for metrics where higher values are better, such as `metrics/accuracy_top1` or `metrics/mAP50`.
* **`direction: minimize`**: Use for loss values, such as `val/box_loss` or `val/cls_loss`.

### 2. Available Samplers (`sweeper.sampler`)
* **`TPESampler`** (Recommended): Tree-structured Parzen Estimator. Fits a probability model to history and selects parameters likely to maximize fitness.
* **`RandomSampler`**: Selects random hyperparameter combinations. Good for uniform initial sweeps.
* **`GridSampler`**: Exclusively sweeps discrete choices defined in the search space.

### 3. Hyperparameter Bounds & Types (`search_space`)
Define bounds inside `sweeper.search_space.train` or `sweeper.search_space.model` to control parameter sampling types:

* **Categorical / Choices (Discrete)**
  Samples from a defined list of values.
  ```yaml
  model: ["choice", "yolov8n.pt", "yolov8s.pt", "yolov8m.pt"]
  train:
    imgsz: ["choice", 416, 512, 640]
  ```
* **Uniform Float (Continuous)**
  Samples float values uniformly between a minimum and maximum bound.
  ```yaml
  train:
    momentum: ["uniform", 0.8, 0.99]
  ```
* **Log-Uniform Float (Continuous Exponential)**
  Samples float values exponentially. Essential for learning rates (`lr0`, `lrf`) and weight decays.
  ```yaml
  train:
    lr0: ["loguniform", 1e-5, 1e-2]
  ```
* **Uniform Integer (Discrete Range)**
  Samples integer numbers between bounds.
  ```yaml
  train:
    epochs: ["int", 50, 200]
  ```

### 4. Objective Fitness Metrics (`sweeper.fitness`)
Set the fitness key to optimize specific performance values. The worker translates generic keys to task-specific ones:

* **Image Classification:**
  * `metrics/accuracy_top1` (Default): Top-1 accuracy rate.
  * `metrics/accuracy_top5`: Top-5 accuracy rate.
  * `val/loss`: Overall validation loss (use `direction: minimize`).

* **Object Detection:**
  * `metrics/mAP50` (Default): Mean Average Precision at IoU=0.5.
  * `metrics/mAP50-95`: Mean Average Precision across IoU thresholds 0.5 to 0.95.
  * `val/box_loss`: Bounding box regression loss (use `direction: minimize`).
  * `val/cls_loss`: Classification loss (use `direction: minimize`).

* **Instance Segmentation:**
  * `metrics/mAP50` (Default): Mask Mean Average Precision at IoU=0.5.
  * `metrics/mAP50-95`: Mask Mean Average Precision across IoU thresholds 0.5 to 0.95.
  * `val/seg_loss`: Mask segmentation loss (use `direction: minimize`).

### 5. Recommended Tuning Hyperparameters (YOLO Settings)

When building your search space, you can customize and optimize these core training and data augmentation parameters directly from the official [Ultralytics YOLO Training Settings](https://docs.ultralytics.com/es/modes/train#train-settings) specifications:

#### Training Optimization Parameters
*   **`lr0`** (Float, default `0.01`): Initial learning rate (e.g. tune between `[ "loguniform", 1e-5, 1e-1 ]`).
*   **`lrf`** (Float, default `0.01`): Final learning rate multiplier = `lr0 * lrf`.
*   **`momentum`** (Float, default `0.937`): Optimizer momentum factor.
*   **`weight_decay`** (Float, default `0.0005`): L2 regularization weight decay.
*   **`optimizer`** (Categorical, default `'auto'`): Choice of optimizer algorithms (choices: `SGD`, `Adam`, `AdamW`, `RMSProp`).
*   **`dropout`** (Float, default `0.0`): Dropout rate for classification layers to prevent overfitting.

#### Image Augmentation Parameters (Spatial & Color)
*   **`hsv_h`** (Float, default `0.015`): HSV Hue color adjustment fraction (range: `0.0` - `1.0`).
*   **`hsv_s`** (Float, default `0.7`): HSV Saturation color adjustment fraction.
*   **`hsv_v`** (Float, default `0.4`): HSV Value (brightness) adjustment fraction.
*   **`degrees`** (Float, default `0.0`): Rotation angle degrees range (range: `0.0` - `180.0`).
*   **`translate`** (Float, default `0.1`): Spatial translation fraction.
*   **`scale`** (Float, default `0.5`): Image scale gain ratio.
*   **`shear`** (Float, default `0.0`): Shear distortion angle degrees.
*   **`perspective`** (Float, default `0.0`): Perspective distortion fraction (range: `0.0` - `0.001`).
*   **`flipud`** (Float, default `0.0`): Vertical flip probability (range: `0.0` - `1.0`).
*   **`fliplr`** (Float, default `0.5`): Horizontal flip probability (range: `0.0` - `1.0`).
*   **`mosaic`** (Float, default `1.0`): 4-image mosaic composition probability.
*   **`mixup`** (Float, default `0.0`): Mixup image composition overlay probability.
*   **`copy_paste`** (Float, default `0.0`): Segment instance copy-paste probability (only for instance segmentation).

### 6. Debug Mode & Direct Node Targeting (`sweeper.debug`)

To bypass the general priority worker queues and target a specific worker node or debug queue during testing or diagnosis, define `debug` inside the `sweeper:` block:

```yaml
sweeper:
  version: 1
  algorithm: optuna
  study_name: "debug_node_test"
  fitness: "metrics/accuracy_top1"
  priority: "high"
  
  # Target a specific worker node by physical IP:
  debug: "192.168.1.68"
  
  # Or send to the shared debug queue:
  # debug: true
```

| Value of `sweeper.debug` | Destination Celery Queue | Operational Behavior |
| :--- | :--- | :--- |
| `"192.168.1.XX"` (String IP) | `<WORKER_IP>` | Directs trial tasks **exclusively** to the worker node matching this IP address. |
| `true` (Boolean) | `gpus_debug` | Directs tasks to the dedicated `gpus_debug` queue, handled only by nodes configured for debug workloads. |
| `false` / omitted | `gpus_{priority}` | Automatically load-balanced across the cluster in `gpus_high`, `gpus_medium`, or `gpus_low`. |

> [!CAUTION]
> **Correct Nesting Location:** Always place `debug:` inside `sweeper:`. Placing `debug:` at the YAML root level will be ignored by the manager's task scheduler, falling back to standard priority routing.

---

## 🤖 Model Context Protocol (MCP) Integration (`wyoloservice-mcp`)

The ecosystem provides a native Model Context Protocol (MCP) server named `wyoloservice-mcp` (repository: `wyoloservice2_mcp`). This server enables LLM agents (like Claude Desktop, Antigravity, or Cursor) to act as autonomous operators on your cluster—validating remote paths, compiling configs, launching studies, and tracking metrics.

### MCP Integration Architecture

```
┌────────────────┐           ┌──────────────┐           ┌───────────────────┐
│   LLM Agent    │ ────────> │  MCP Client  │ ────────> │  wyoloservice-mcp  │
│ (AI Assistant) │           │ (Claude/agy) │           │ (FastMCP Server)  │
└────────────────┘           └──────────────┘           └───────────────────┘
                                                                  │
                                      ┌───────────────────────────┴───────────────────────────┐
                                      ▼                                                       ▼
                            ┌───────────────────┐                                   ┌───────────────────┐
                            │ REST API Gateway  │                                   │ Docker Exec (GPU) │
                            │ (POST /train etc) │                                   │ (Mounts CIFS E2E) │
                            └───────────────────┘                                   └───────────────────┘
```

### Agentic MCP Tool Invocation Sequence
Below is the communication sequence when an LLM agent uses the `wyoloservice-mcp` toolset:

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Researcher
    participant Agent as LLM Agent (Claude/Antigravity)
    participant MCP as wyoloservice-mcp Server
    participant API as FastAPI REST Gateway
    participant Redis as Redis Queue

    User->>Agent: "Launch training with my config"
    Agent->>MCP: Call validate_dataset_advanced(path)
    MCP-->>Agent: Dataset verified successfully
    Agent->>MCP: Call launch_training(yaml_path)
    MCP->>API: POST /train (YAML payload)
    API->>Redis: Enqueue study job
    API-->>MCP: Return {"status": "success", "study_id": "STUDY-UUID"}
    MCP-->>Agent: Config generated & Study launched: STUDY-UUID
    Agent-->>User: "Your sweep is running under STUDY-UUID! I'll monitor it."
```

### Installation

The MCP package is published on PyPI and can be installed globally:

```bash
# Install from PyPI
pip install wyoloservice-mcp

# Or install from local source
cd /home/wisrovi/Documents/train_service_2/wyoloservice2_mcp
pip install -e .
```
This registers the command `wyolo-mcp` in the shell environment.

### Registering the MCP Server in LLM Clients

To connect the server, configure the `wyolo-mcp` command in your client settings.

#### For Antigravity (Gemini CLI)
Add the server under `~/.gemini/config/mcp.json`:
```json
{
  "mcpServers": {
    "neuralforge-mcp": {
      "command": "wyolo-mcp"
    }
  }
}
```

#### For Claude Desktop
Add the server under `~/.config/Claude/claude_desktop_config.json` (Linux):
```json
{
  "mcpServers": {
    "neuralforge-mcp": {
      "command": "wyolo-mcp"
    }
  }
}
```

#### For Cursor IDE
Add it in `Settings > Features > MCP` as an `stdio` server using the command `wyolo-mcp`.

---

### Expose Tools (Agentic Capabilities)

Once active, the agent gains access to the following programmatic tools:

| MCP Tool | Description |
| :--- | :--- |
| `set_cluster_credentials(ip, cifs_user, cifs_pass)` | Configures host connection details and stores them in `~/.wyolo_mcp_config.json`. |
| `get_cluster_status()` | Fetches API Gateway health, Celery workers status, and Celery queues telemetry in parallel. |
| `check_dataset_path(dataset_path)` | Spawns a dockerized check to confirm the existence of a dataset path on the Samba CIFS share. |
| `validate_dataset_advanced(dataset_path, task)` | Spawns a validation container to parse YAML contents, check paths, and inspect dataset folder integrity. |
| `generate_training_yaml(config, output_dir)` | Compiles and saves a standardized "Sweeper v2" configuration YAML. |
| `launch_training(yaml_path)` | Uploads the YAML config file to the REST API and automatically updates the local YAML with the study ID. |
| `get_study_details(study_id)` | Polls trial statistics, active metrics (e.g. accuracy), and GPU worker details. |
| `cancel_study(study_id)` | Sends a cancellation query to Celery to terminate active training. |

### Smart Agentic Workflows
The MCP tools contain built-in system instructions embedded in their docstrings to enforce agentic practices:
* **Automatic credential recovery:** Once configured, the agent retrieves keys from the configuration store without prompting the user.
* **Intelligent study tracing:** When asked "how is my training going?", the agent will inspect the current directory, locate generated `.yaml` files, extract the `study_id`, and pull metrics from the cluster automatically.

## 📂 Repository Directory Tree

The directory layout of `wyoloservice2_production` is structured as follows:

```
wyoloservice2_production/
├── 01 control_server/           # Master Node Infrastructure
│   ├── docker-compose.api.yml   # Gateway API (FastAPI) compose file
│   ├── docker-compose.env.yml   # Core Datastore (Postgres, Redis, MinIO, MLflow)
│   ├── docker-compose.manager.yml # Optuna Sweeper Manager Celery worker
│   ├── control_host.env         # Master variables environment template
│   └── Makefile                 # Master stack startup automation commands
├── 02 workers/                  # GPU Compute Node Scripts (Docker / Systemd)
│   ├── download.sh              # 1-click Worker package downloader
│   ├── install.sh               # Watchdog systemd & Watchtower setup script
│   └── micro_train.sh           # Ephemeral docker image validation check
├── 03 workers k8s/              # Kubernetes GPU Compute Node Stack
│   ├── manifests/               # DaemonSets (Invoker, Dozzle), RBAC, ConfigMaps
│   ├── deploy.sh                # 1-click Kubernetes deployment script
│   ├── Makefile                 # K8s operational management commands
│   ├── test_gpu_node.yaml       # GPU smoke test verification pod
│   └── README.md                # Comprehensive K8s architecture guide
├── 04 server k8s/               # Kubernetes Control Plane Stack (API, Manager, UI)
│   ├── manifests/               # ConfigMap and Deployments for API, Manager, UI
│   ├── deploy.sh                # 1-click Control Plane rollout script
│   └── README.md                # Architecture and operations documentation
└── docs/                        # Sphinx documentation builds
```

---

## 🔌 Services & Ports Quick Reference

Below is a quick reference mapping of the cluster ports exposed on the Master Node (`<MASTER_IP>`):

| Service | Port | Protocol / API | Access Method |
| :--- | :---: | :--- | :--- |
| **WDarwin Ops (UI)** | `23432` | HTTP / React SPA | `http://<MASTER_IP>:23432` |
| **FastAPI Gateway (API)** | `23442` | HTTP / REST API | `http://<MASTER_IP>:23442/health` or `/docs` (Swagger) |
| **MLflow Server** | `23435` | HTTP / Experiments | `http://<MASTER_IP>:23435` |
| **PostgreSQL Database** | `23436` | TCP / Optuna Backend | `postgresql://postgres:postgres@<MASTER_IP>:23436/wyoloservice` |
| **Optuna Dashboard** | `23437` | HTTP / Optimization UI | `http://<MASTER_IP>:23437` |
| **Redis Broker** | `23438` | TCP / Celery Queues | `redis://<MASTER_IP>:23438/0` |
| **MinIO Console** | `23448` | HTTP / Storage UI | `http://<MASTER_IP>:23448` |
| **MinIO S3 Endpoint** | `23449` | HTTP / S3 API | `http://<MASTER_IP>:23449` |
| **Gradio Invoker (por nodo)** | `23430` | HTTP / Gradio UI | `http://<WORKER_IP>:23430` |

---

## 📊 Logs & Telemetry Commands

To inspect the system's live behavior, execute the following commands on the Master Node:

### 1. Inspect Master Services Logs (VDarwin Ops & API Gateway)
```bash
cd wyoloservice2_production/control_server

# View live FastAPI backend logs
docker compose -f docker-compose.api.yml --env-file control_host.env logs -f api

# View live React Frontend logs
docker compose -f docker-compose.api.yml --env-file control_host.env logs -f ui
```

### 2. Inspect Optuna Celery Manager Logs
```bash
docker compose -f docker-compose.manager.yml --env-file control_host.env logs -f manager
```

### 3. Check GPU Workers Logs (On Worker Nodes)
```bash
# View watchdog systemd logs
journalctl -u wyolo_worker.service -f -n 100
```

### 4. GPU Worker Daemon Maintenance Commands (On Worker Nodes)
Manage the watchdog and auto-update processes:

* **Restart Worker Daemon:**
  ```bash
  sudo systemctl restart wyolo_worker.service
  ```
* **Verify Systemd Watchdog Status:**
  ```bash
  sudo systemctl status wyolo_worker.service
  ```
* **Force Watchtower Update Check (Immediate Docker Pull):**
  ```bash
  docker run --rm -v /var/run/docker.sock:/var/run/docker.sock containrrr/watchtower --run-once
  ```

---

## 🔍 Troubleshooting & Maintenance

### 1. Postgres DB Connection Failures
* **Symptom:** API logs show `psycopg2.OperationalError: connection to server at "<MASTER_IP>", port 23436 failed: Connection refused`.
* **Fix:** Ensure PostgreSQL is running by calling `docker ps`. Verify that the database connection port `23436` is mapped on the host. If necessary, restart the master environment: `make stop_env && make start_env`.

### 2. Samba CIFS Write Permissions Check
* **Symptom:** Worker initialization fails with `CIFS mount touch test: Failed. Write permissions denied.`.
* **Fix:** The worker tests permissions by writing a temporary `.mount_test` file. Make sure the credentials in `/etc/cifs-credentials` are correct and that the Samba share owner has active write permissions (`chmod -R 775`).

### 3. Celery Task Jam / Redis Timeout
* **Symptom:** Submitted studies are stuck in `PENDING` state and Celery workers do not consume jobs.
* **Fix:** Restart Redis and clear stuck Celery queues:
  ```bash
  # Prune Redis keys & restart Celery queue
  redis-cli -p 23438 FLUSHALL
  docker restart control_server-fastapi-1 control_server-manager-1
  ```

### 4. Database Backup & Study Migrations
To migrate Optuna study databases between servers or back up metadata before system upgrades, run the following commands on the Master Node:

* **Export Study Database (Backup):**
  ```bash
  # Dump PostgreSQL data to local SQL file
  docker exec -t control_server-postgres-1 pg_dump -U postgres wyoloservice > wyoloservice_backup.sql
  ```

* **Import Study Database (Restore):**
  ```bash
  # Restore SQL backup file to active PostgreSQL container
  cat wyoloservice_backup.sql | docker exec -i control_server-postgres-1 psql -U postgres -d wyoloservice
  ```

---

## 🔒 Security & Samba Network Hardening

To protect credentials, dataset integrity, and container boundaries inside the cluster, enforce the following security best practices.

### 1. Samba CIFS Credentials Hardening
Never hardcode plain text passwords in fstab or mount scripts. Instead, use a credentials file restricted to root:

```bash
# Create the secure credentials file
sudo nano /etc/cifs-credentials

# Add the following properties:
username=wisrovi
password=wyoloservice

# Restrict permissions so only root can read or write
sudo chmod 600 /etc/cifs-credentials
sudo chown root:root /etc/cifs-credentials
```

### 2. Docker Container Security Constraints
When workers spin up training docker instances (`worker_executor`), limit container privileges to prevent escaping:
* **Privileged Flag Mitigation:** Avoid running worker containers with `--privileged` unless required for specific CIFS kernel mounts. Instead, mount files on the host and share directories via read-only volumes (`:ro`):
  ```bash
  # Example read-only dataset mount
  docker run -v /wyolo/control_server/datasets:/datasets:ro ...
  ```
* **User Isolation:** Run the training python processes inside the container under a non-root group and user (UID 1000) whenever possible to prevent host directory ownership hijacking.

### 3. PostgreSQL Database Access Control
Do not expose database port `23436` to the public internet. Restrict access using the host firewall (`iptables` or `ufw`) to only accept connections from your trusted cluster master and celery worker IPs:
```bash
# Allow Master Node local loopback and API Gateway
sudo ufw allow from 127.0.0.1 to any port 23436 proto tcp

# Allow worker nodes to sync Optuna studies
sudo ufw allow from 192.168.10.0/24 to any port 23436 proto tcp
sudo ufw deny 23436/tcp
```

---

## 📊 Hardware Benchmarks & Performance Profiles

To assist researchers in resource planning, below is a performance baseline reference measured on typical cluster configurations (measured on an NVIDIA GTX 1650 Ti / RTX 3060 baseline):

### 1. Resource Footprint by Task Type (Base Image `YOLO26`)

| Task Type | Expected Peak RAM | Avg GPU VRAM | Image Resolution | Training Speed (Approx) |
| :--- | :---: | :---: | :---: | :---: |
| **Classification (`colorball`)** | ~8.1 GB | ~1.6 GB | `640x640` | ~1.0 ms preprocess, ~2.7 ms inference |
| **Object Detection (`Deteksi`)** | ~2.7 GB | ~1.6 GB | `640x640` | ~0.5 ms preprocess, ~10.9 ms inference |
| **Segmentation (`Architecture`)** | ~2.6 GB | ~0.7 GB | `640x640` | ~0.5 ms preprocess, ~32.1 ms inference |

### 2. Recommendations for Scalability
* **Shared Memory (`--shm`):** Always allocate at least `24GB` of shared memory for high-concurrency parameter sweeps. Standard docker containers defaults (`64MB`) will cause PyTorch multi-processing dataloaders to crash under heavy load.
* **Auto-Batch Size (`batch: -1`):** Using `-1` triggers YOLO's internal hardware-capacity estimation, auto-scaling the batch size to utilize up to 90% of available GPU VRAM without risking Out-Of-Memory (OOM) errors.

---

## 👥 Developer & Contribution Guidelines

We welcome contributions to extend the NeuralForgeAI cluster capabilities. To contribute new features, follow this workflow:

### 1. Development Commit Rules
To maintain clean and granular pull requests, all repository changes must follow the **Single-File Commit Rule**:
* Every modified or added file must be committed and pushed in a **separate, independent commit** (one unique commit per file).

### 2. Pushing New Container Images (Executor & Invoker)
If you update any core containerized component of the cluster, rebuild and push the images to Docker Hub so that worker nodes auto-pull the updates via Watchtower:

#### A. YOLO Training Worker (Executor)
If you update the worker training scripts (`wtrain` under `wyoloservice2_worker`):
```bash
# Tag and push the final worker image
docker build -t wisrovi/train_service:worker_executor_v1.0.0 -f Dockerfile .
docker push wisrovi/train_service:worker_executor_v1.0.0
```

#### B. Worker Invoker
If you update the background queue listener (`wyoloservice2_invoker`):
1. Bump the software version inside `app/worker_gpu.py` (e.g. `VERSION = "v1.3.3"`).
2. Compile and push the image using the Makefile. The physical tag must strictly remain `worker_invoker_v1.0.0` for Watchtower compatibility:
```bash
make publish
# This builds and pushes the image under wisrovi/train_service:worker_invoker_v1.0.0
```

*Note: GPU compute nodes running Watchtower will automatically detect the new image digest and hot-reload active workers within 10 minutes.*

### 3. Exposing New FastMCP Tools
To add new functionalities for AI Agents, edit the MCP server source code under `wyoloservice2_mcp/src/wyolo_mcp/server.py`. Define your tool using the `@mcp.tool()` decorator:
```python
@mcp.tool()
def my_custom_agent_tool(arg1: str) -> dict:
    """
    Detailed docstring describing what the tool does. Enforce strict prompts
    instructing the LLM when and how to call this tool.
    """
    return {"status": "success", "data": arg1}
```

### 4. Running Unit Tests & Coverage (Docker)
All Kubernetes manifest and production configuration unit tests run inside an isolated Docker container using `pytest`:
```bash
# Run unit tests inside Docker
bash run_tests.sh

# Calculate code coverage inside Docker
bash coverage.sh
```

---

## 👨‍💻 Author & Open Source Creator

**William Steve Rodriguez Villamizar (wisrovi)**  
*Senior Systems & Software Architect | MLOps Specialist & AI Leader*

William is a Senior Systems and Software Architect and AI Leader specializing in designing high-concurrency cloud-native topologies, distributed machine learning compute grids, and robust MLOps orchestration pipelines. Guided by a development philosophy centered on **simplicity, extreme performance, zero dependency bloat, and hardened security**, he is the creator and maintainer of the professional **Wisrovi Python Suite**—a set of specialized libraries designed to solve complex backend and datastore challenges:

*   **[wpipe](https://github.com/wisrovi/wpipe)**: A lightweight, high-performance orchestration and workflow engine powering the execution container steps and life-cycle validations in this cluster.
*   **[wsqlite](https://github.com/wisrovi/wsqlite)**: A fast, thread-safe, and highly optimized wrapper for SQLite client engines.
*   **[wfabricsecurity](https://github.com/wisrovi/wfabricsecurity)**: Decoupled encryption, verification, and signature hashing utilities for secure data transit.
*   **[wkafka](https://github.com/wisrovi/wkafka)**: Robust message-driven broker wrapper facilitating easy publisher/subscriber implementations.
*   **[wpostgresql](https://github.com/wisrovi/wpostgresql)**: An enterprise-grade PostgreSQL connection pooling and transaction manager.

### 🌐 Technical Presence:
*   **Official Website:** [wisrovi.dev](https://wisrovi.dev)
*   **GitHub Profile:** [github.com/wisrovi](https://github.com/wisrovi)
*   **LinkedIn Professional:** [linkedin.com/in/wisrovi-rodriguez](https://www.linkedin.com/in/wisrovi-rodriguez/)

> *"Decoupling complex AI research and transforming it into distributed, scalable industrial applications."*

## Licensing and Usage

This project uses a **PolyForm Noncommercial License** model:
- **Community/Research**: Licensed under the PolyForm Noncommercial. See [LICENSE](LICENSE).
- **Commercial**: Requires a commercial license. See [COMMERCIAL.md](COMMERCIAL.md) for details.

### Academic Research
If you use this project in academic research, you are required to cite this repository using the provided `CITATION.cff` and notify the author with a link to your publication.


## Changelog
- **v2.2.13 (2026-12-02)**: Hardened Docker Compose and Kubernetes deployment stacks by replacing hardcoded credentials and API keys with safe `<your_username>` / `<your_password>` / `<your_gemini_api_key>` environment interpolations, aligning `CONTROL_HOST` (`192.168.10.252`), MinIO (`23439`), MLflow (`23435`), Filebrowser (`23448`), and CIFS (`23449` / `datasets`) endpoints across `deploy.sh` and `control_host.env`, adding Watchtower labels to `ui` and `api`, fixing Docker worker Celery queues (`wyolo_gpu_queue`, heartbeats enabled, `/home/wyolo/events` mount), removing `type: Socket` on `docker-socket` for containerd-only K8s nodes, adding namespace/secret preflight checks in `04 server k8s/deploy.sh`, and recognizing `REVOKED` / `CANCELLED` terminal states in `smoke_test.py`.
- **v2.2.12 (2026-12-01)**: Aligned Kubernetes ConfigMaps (`02-configmap.yaml` and `01-configmap.yaml`) with live cluster MinIO S3 (`23439`), MLflow (`23435`), and Samba CIFS (`23449` / `//192.168.10.252/datasets`) endpoints. Hardened `wyolo-invoker` DaemonSet `hardware-detector` initContainer by replacing `nvidia.com/gpu: 1` lock with `NVIDIA_VISIBLE_DEVICES: "all"` and adding `/proc/net/route` fallback when `iproute2` is unavailable.
- **v2.2.11 (2026-11-11)**: Introduced `04 server k8s/` orchestrating the full control plane inside Kubernetes (`neuralforge-api`, `neuralforge-manager`, and `neuralforge-ui` under namespace `train-service`). Decoupled frontend and management services from NAS storage, establishing universal reverse proxying via Vite and NodePort exposure on ports 32442 (API) and 32432 (UI).
- **v2.2.10 (2026-10-29)**: Added `wyolo_gpu_queue` to the startup Celery command `-Q` argument in the GPU worker invoker DaemonSet (`03 workers k8s/manifests/04-invoker-daemonset.yaml`), enabling all cluster GPU nodes to consume and execute public workloads concurrently in parallel.
- **v2.2.9 (2026-10-29)**: Added export of true physical RAM (`WORKER_PHYSICAL_RAM_TOTAL`) and SWAP (`WORKER_SWAP_TOTAL`) in the GPU worker invoker DaemonSet hardware detector initContainer, allowing precise node hardware capacity telemetry and unconstrained SHM allocation backed by swap.
- **v2.2.8 (2026-10-28)**: Updated worker DaemonSet hardware detector to reserve developer desktop headroom and prevent thrashing.
- **v2.2.5 (2026-10-06)**: Added automatic pod self-labeling in invoker DaemonSet (`node`, `hostname`, `ip`, `worker-ip`, `gpu`) and environment quoting to enable instant intuitive filtering in Dozzle UI and kubectl.
- Bumped version due to License update to PolyForm Noncommercial and Dual Licensing model.

---

## 👤 Author & Official Affiliation

* **William Steve Rodriguez Villamizar (Wisrovi)**
* **Role:** Principal AI Engineer & Applied AI Solutions Architect | Scientific Researcher
* 📧 **Email:** [wisrovi.rodriguez@gmail.com](mailto:wisrovi.rodriguez@gmail.com)
* 🌐 **Official Portal:** [wisrovi.dev](https://wisrovi.dev)
* 💼 **LinkedIn:** [wisrovi-rodriguez](https://www.linkedin.com/in/wisrovi-rodriguez/)
* 🆔 **ORCID:** [0009-0005-0710-1861](https://orcid.org/0009-0005-0710-1861)
* 📦 **PyPI:** [pypi.org/user/wisrovi/](https://pypi.org/user/wisrovi/)
* 🐙 **GitHub:** [@wisrovi](https://github.com/wisrovi)
