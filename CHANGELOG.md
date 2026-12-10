# Changelog - WDarwin Ops Production

## [2.2.14] - 2026-12-10
### Added & Fixed
- **Executor Prepull DaemonSet Manifest (`03 workers k8s/manifests/07-executor-prepull-daemonset.yaml`):**
  - Added the declarative `wyolo-executor-prepull` DaemonSet manifest matching the live `train-service` cluster, including `NVIDIA_VISIBLE_DEVICES: "void"` to prevent containerd CDI NVML driver/library mismatch crashes on idle GPU image-cache pods.
  - Updated `03 workers k8s/deploy.sh` (`[7/7]`) to apply `07-executor-prepull-daemonset.yaml` automatically during cluster worker deployments.
- **Secrets Template Alignment (`03 workers k8s/manifests/03-secrets.template.yaml`):**
  - Clarified that `MINIO_ROOT_USER` / `AWS_ACCESS_KEY_ID` and `MINIO_ROOT_PASSWORD` / `AWS_SECRET_ACCESS_KEY` must match active MinIO S3 / CIFS credentials on the control host (using safe `<your_username>` / `<your_password>` placeholders).

## [2.2.13] - 2026-12-02
### Security & Fixed
- **Control Server & Environment Docker Compose Hardening (`01 control_server/api/docker-compose.yaml`, `01 control_server/environment/docker-compose.env.yml`):**
  - Replaced hardcoded `GEMINI_API_KEY`, Samba admin credentials, and datastore passwords with `${VAR:-<your_password>}` / `${VAR:-<your_username>}` placeholders.
  - Updated stale `192.168.1.137` references to `${CONTROL_HOST:-192.168.10.252}`, fixed malformed `VITE_FILEBROWSER_URL`, and added Watchtower auto-update labels (`com.centurylinklabs.watchtower.enable=true`) to both `ui` and `api`.
- **Docker Worker Queue & Event Volume Alignment (`02 workers/docker/docker-compose.yaml`):**
  - Updated Celery consumer queues to `-Q ${WORKER_HOST:-default},gpus_high,gpus_medium,gpus_low,wyolo_gpu_queue`, removed `--without-heartbeat`, and mounted `/home/wyolo/events:/wyolo/worker/events`.
- **Kubernetes Worker & Control Stack Alignment (`03 workers k8s/*`, `04 server k8s/*`):**
  - Aligned `MINIO_PORT=23439`, `MLFLOW_PORT=23435`, `MLFLOW_TRACKING_URI=http://192.168.10.252:23435`, `CIFS_PORT=23449`, `CIFS_SHARE_NAME=datasets`, and `CIFS_SHARE_PATH=//192.168.10.252/datasets` in `deploy.sh` and `control_host.env`, using safe credential placeholders in `control_host.env`, `03-secrets.template.yaml`, and `01-configmap.yaml`.
  - Removed strict `type: Socket` from `docker-socket` `hostPath` in `04-invoker-daemonset.yaml` to prevent kubelet volume mount failures on K3s/RKE2 containerd-only GPU nodes.
  - Updated `04 server k8s/deploy.sh` to create `namespace/train-service` idempotently and verify `secret/train-service-secrets` before applying deployments.
- **Smoke Test Cancellation Handling (`smoke_test.py`, `test/smoke_test.py`):**
  - Treated `REVOKED` and `CANCELLED` states as successful completion once graceful cancellation has been requested.

## [2.2.12] - 2026-12-01
### Fixed
- **Kubernetes ConfigMap Port & CIFS Share Alignment (`03 workers k8s/manifests/02-configmap.yaml`, `04 server k8s/manifests/01-configmap.yaml`):**
  - Updated `MINIO_PORT` to `23439` (was `9000`) and `MINIO_URL` to `http://192.168.10.252:23439` (was `23438`, Redis Commander UI).
  - Updated `MLFLOW_PORT` to `23435` and `MLFLOW_TRACKING_URI` to `http://192.168.10.252:23435` (was `5000`, Synology DSM).
  - Aligned `CIFS_PORT: "23449"`, `CIFS_SHARE_NAME: "datasets"`, and `CIFS_SHARE_PATH: "//192.168.10.252/datasets"`.
- **Invoker DaemonSet `hardware-detector` InitContainer Hardening (`03 workers k8s/manifests/04-invoker-daemonset.yaml`):**
  - Removed `resources.limits.nvidia.com/gpu: 1` from `hardware-detector` while setting `NVIDIA_VISIBLE_DEVICES: "all"` under `privileged: true`, preventing GPU device quota contention during pod startup while keeping `nvidia-smi` detection active.
  - Added `/proc/net/route` fallback when `iproute2` (`ip`) is absent in minimal CUDA base images, eliminating `ip: command not found` errors and accurately populating `WORKER_GATEWAY` and `WORKER_NETWORK_INTERFACE`.

## [2.2.10] - 2026-10-29
### Fixed
- **Global Cluster Celery Queue (`wyolo_gpu_queue`) Consumer in Invoker DaemonSet:**
  - Added `wyolo_gpu_queue` to the startup Celery command `-Q` argument in `03 workers k8s/manifests/04-invoker-daemonset.yaml`.
  - Ensures all GPU worker nodes consume tasks from the global public queue in parallel upon startup, eliminating single-worker bottlenecks.

## [2.2.9] - 2026-10-29
### Added
- **Host Physical RAM and SWAP Total Export in Invoker DaemonSet:**
  - Updated `03 workers k8s/manifests/04-invoker-daemonset.yaml` hardware detector initContainer to calculate and export `WORKER_PHYSICAL_RAM_TOTAL` and `WORKER_SWAP_TOTAL` directly into the worker environment file.
  - Allows invokers and the cluster control interface to distinguish between true hardware capacities and default conservative safe allocations (60% RAM baseline).

## [2.2.8] - 2026-10-28
### Fixed
- **Worker Node Resource Guard & Freeze Prevention in DaemonSet:**
  - Updated `03 workers k8s/manifests/04-invoker-daemonset.yaml` hardware detector initContainer:
    * Removed unnecessary `resources.limits.nvidia.com/gpu: 1` from `hardware-detector` initContainer so it does not block scheduling or lock GPU devices.
    * Changed `WORKER_RAM_MEMORY` auto-configuration from 80% to max 60% of total host RAM, reserving at least 40% (minimum 4-6GB) strictly for the developer desktop and operating system to prevent swap thrashing.
    * Changed `WORKER_CPU_CORES_AVAILABLE` to reserve 2 to 4 cores strictly for developer desktop and interactive applications.

## [2.2.7] - 2026-10-28
### Changed
- Updated API service image tag to `wisrovi/train_service:api_server_v1.2.1` in `01 control_server/api/docker-compose.yaml` (supports private mode queue override and scheduled training via `start_at`).
- Updated Manager service image tag to `wisrovi/train_service:manager_orchestrator_v1.2.1` in `01 control_server/manager/docker-compose.manager.yml` (supports multi-source target queue resolution: `sweeper.debug`, root `debug`, `target_worker_queue`).

## [2.2.6] - 2026-10-26
### Added
- Documented `sweeper.debug` configuration parameter for direct worker IP node targeting (`debug: "<WORKER_IP>"`) and shared debug queue routing (`debug: true`) in `README.md`.
- Clarified that `debug` must be nested under the `sweeper:` dictionary, not at the root YAML level.
- Updated `test/config_train.yaml` template with correct `sweeper.debug` placement.

## [2.2.5] - 2026-10-06
### Added
- Production Kubernetes GPU Worker daemonset deployment guides and timeout cascades.

## [2.2.4] - 2026-08-06
### Changed
- Remapped the `gradio_invoker` service host port from `7860` to `23430` (`23430:7860`) to avoid conflicts with other host-bound Gradio instances.

### Added
- Added `deploy.resources.limits` (`cpus: '1.0'`, `memory: 100M`) to the `gradio_invoker` service to cap resource consumption on worker nodes.

## [2.2.3] - 2026-08-04
### Added
- New `gradio_invoker` service running `wisrovi/train_service:worker_invoker_gradio_v1.0.0` on port 7860, mounting `/home/wyolo/train_service_results` for results download.

### Removed
- Removed the local `build:` context from the `worker` service (now pulled from the Docker Hub image).
- Deleted the obsolete `docker-compose.extras.yaml`.

## [2.2.2] - 2026-08-04
### Refactored
- Added dynamic detection for Docker Compose: uses `docker compose` (V2) or fallback to `docker-compose` (V1) dynamically on the host to avoid script execution failures depending on installed version.

## [2.2.1] - 2026-08-03
### Added
- Integrated auto-update synchronization logic in the worker node watchdog loop (`launcher_invoker.sh`) to automatically pull the latest `docker-compose.yaml` and `launcher_worker.sh` from the GitHub production repository main branch every 10 minutes.

## [2.2.0] - 2026-07-03
### Added
- Strategic **Partnership & Community Outreach Roadmap** in the production hub, planning the pitch of NeuralForge AI to the Ultralytics/YOLO ecosystem.
- Integrated the new **Phase 4: Outreach** into the project evolution GANTT timeline.
- Updated the main portfolio Web RPG (`wisrovi.github.io`) quest guidelines and the suite main index (`wisrovi` README) to align with v2.0.0 components.

## [2.1.0] - 2026-05-27
### Added
- Unified marketing landing page for the entire ecosystem.
- Gemini API key propagation across all environment files.

### Changed
- Refactored `docker-compose.frontend.yaml` for dynamic URL handling.
