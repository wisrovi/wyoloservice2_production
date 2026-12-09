"""Unit tests validating Kubernetes manifests, Docker Compose stacks, and deployment scripts.

This module verifies production configuration integrity across all deployment topologies
in the Train Service 2 (`wyoloservice2_production`) repository:
1. Worker global ConfigMap (`03 workers k8s/manifests/02-configmap.yaml`) configures live cluster ports:
   - `MINIO_PORT = '23439'` (not legacy port 9000)
   - `MLFLOW_PORT = '23435'` and `MLFLOW_TRACKING_URI = 'http://192.168.10.252:23435'`
   - `CIFS_PORT = '23449'` and `CIFS_SHARE_NAME = 'datasets'`
2. Worker K8s `deploy.sh`, `control_host.env`, and `03-secrets.template.yaml` align with the same
   ports/shares and use safe `<your_username>` / `<your_password>` placeholders instead of real secrets.
3. Control Server ConfigMap (`04 server k8s/manifests/01-configmap.yaml`) configures `MINIO_URL` on
   port `23439`, `MLFLOW_TRACKING_URI` on port `23435`, and uses `<your_password>` placeholder in `OPTUNA_DB_URL`.
4. Control Server K8s `deploy.sh` creates `namespace/train-service` idempotently and verifies
   `secret/train-service-secrets` prior to applying deployments.
5. Invoker DaemonSet (`03 workers k8s/manifests/04-invoker-daemonset.yaml`) avoids locking GPU quota
   in its `hardware-detector` initContainer, provides `/proc/net/route` fallback, and omits strict
   `type: Socket` on `docker-socket` so containerd-only K3s/RKE2 nodes can initialize pod volumes.
6. Control plane and worker Docker Compose files eliminate hardcoded API keys/Samba secrets,
   configure Watchtower labels, mount `/home/wyolo/events:/wyolo/worker/events`, include `wyolo_gpu_queue`
   without `--without-heartbeat`, and ensure `smoke_test.py` treats `REVOKED`/`CANCELLED` as success
   after graceful cancellation.
"""

from pathlib import Path
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_worker_global_configmap_ports_and_cifs_share():
    """Validates worker global ConfigMap ports for MinIO, MLflow, Redis, and CIFS.

    Ensures worker pods receive the exact ports exposed on control host 192.168.10.252
    rather than stale defaults (9000 or 5000) that cause HTTP 403 / connection timeouts.
    """
    cm_path = REPO_ROOT / "03 workers k8s" / "manifests" / "02-configmap.yaml"
    manifest = yaml.safe_load(cm_path.read_text(encoding="utf-8"))
    data = manifest["data"]

    assert data["REDIS_PORT"] == "23437"
    assert data["MINIO_PORT"] == "23439"
    assert data["MLFLOW_PORT"] == "23435"
    assert data["MLFLOW_TRACKING_URI"] == "http://192.168.10.252:23435"
    assert data["CIFS_PORT"] == "23449"
    assert data["CIFS_SHARE_NAME"] == "datasets"
    assert data["CIFS_SHARE_PATH"] == "//192.168.10.252/datasets"


def test_worker_k8s_deploy_env_and_secrets_alignment():
    """Validates worker Kubernetes deploy.sh, control_host.env, and 03-secrets.template.yaml.

    Checks that:
    - All three files configure `MINIO_PORT=23439`, `MLFLOW_PORT=23435`, `CIFS_PORT=23449`,
      and `CIFS_SHARE_NAME=datasets`.
    - `03-secrets.template.yaml` and `control_host.env` use `<your_username>` and `<your_password>`
      placeholders rather than real or hardcoded credentials.
    """
    deploy_text = (REPO_ROOT / "03 workers k8s" / "deploy.sh").read_text(encoding="utf-8")
    env_text = (REPO_ROOT / "03 workers k8s" / "control_host.env").read_text(encoding="utf-8")
    secrets_path = REPO_ROOT / "03 workers k8s" / "manifests" / "03-secrets.template.yaml"
    secrets_manifest = yaml.safe_load(secrets_path.read_text(encoding="utf-8"))

    assert 'MINIO_PORT="23439"' in deploy_text or 'MINIO_PORT:-23439' in deploy_text
    assert 'MLFLOW_PORT="23435"' in deploy_text or 'MLFLOW_PORT:-23435' in deploy_text
    assert 'CIFS_PORT="23449"' in deploy_text or 'CIFS_PORT:-23449' in deploy_text
    assert 'CIFS_SHARE_NAME="datasets"' in deploy_text

    assert "MINIO_PORT=23439" in env_text
    assert "MLFLOW_PORT=23435" in env_text
    assert "MLFLOW_TRACKING_URI=http://192.168.10.252:23435" in env_text
    assert "CIFS_PORT=23449" in env_text
    assert "CIFS_SHARE_NAME=datasets" in env_text
    assert "CIFS_SHARE_PATH=//192.168.10.252/datasets" in env_text
    assert "<your_username>" in env_text
    assert "<your_password>" in env_text

    string_data = secrets_manifest["stringData"]
    for key in ("CIFS_USER", "MINIO_ROOT_USER", "AWS_ACCESS_KEY_ID"):
        assert string_data[key] == "<your_username>"
    for key in ("CIFS_PASS", "MINIO_ROOT_PASSWORD", "AWS_SECRET_ACCESS_KEY"):
        assert string_data[key] == "<your_password>"


def test_control_server_configmap_and_deploy_prereqs():
    """Validates control plane ConfigMap endpoints, DB placeholder, and deploy.sh pre-flight checks.

    Ensures:
    - `MINIO_URL` points to port `23439` and `MLFLOW_TRACKING_URI` points to port `23435`.
    - `OPTUNA_DB_URL` uses `<your_password>` placeholder instead of hardcoded `postgres:postgres`.
    - `04 server k8s/deploy.sh` idempotently creates namespace `train-service` via dry-run apply
      and verifies `secret/train-service-secrets` exists before applying workloads.
    """
    cm_path = REPO_ROOT / "04 server k8s" / "manifests" / "01-configmap.yaml"
    manifest = yaml.safe_load(cm_path.read_text(encoding="utf-8"))
    data = manifest["data"]

    assert data["MINIO_URL"].endswith(":23439")
    assert data["MLFLOW_TRACKING_URI"].endswith(":23435")
    assert "<your_password>" in data["OPTUNA_DB_URL"]
    assert "postgres:postgres@" not in data["OPTUNA_DB_URL"]

    server_deploy = (REPO_ROOT / "04 server k8s" / "deploy.sh").read_text(encoding="utf-8")
    assert "kubectl create namespace train-service --dry-run=client -o yaml | kubectl apply -f -" in server_deploy
    assert "train-service-secrets" in server_deploy


def test_invoker_daemonset_init_container_and_containerd_volume_safety():
    """Validates wyolo-invoker DaemonSet initContainer and containerd-compatible hostPath volumes.

    Checks that:
    - `hardware-detector` initContainer has no `resources.limits['nvidia.com/gpu']`
    - `NVIDIA_VISIBLE_DEVICES` is set to `'all'` so `nvidia-smi` detects GPUs under privileged mode
    - init script falls back to `/proc/net/route` when `ip` utility is not installed
    - `docker-socket` volume omits `type: Socket` so K3s/RKE2 containerd-only nodes do not fail pod mount setup
    """
    ds_path = REPO_ROOT / "03 workers k8s" / "manifests" / "04-invoker-daemonset.yaml"
    manifest = yaml.safe_load(ds_path.read_text(encoding="utf-8"))
    spec = manifest["spec"]["template"]["spec"]
    init_c = spec["initContainers"][0]

    assert init_c["name"] == "hardware-detector"
    limits = init_c.get("resources", {}).get("limits", {})
    assert "nvidia.com/gpu" not in limits

    env_map = {item["name"]: item.get("value") for item in init_c.get("env", [])}
    assert env_map.get("NVIDIA_VISIBLE_DEVICES") == "all"

    init_script = "\n".join(init_c["command"])
    assert "command -v ip" in init_script
    assert "/proc/net/route" in init_script

    volumes = {vol["name"]: vol for vol in spec.get("volumes", [])}
    assert "docker-socket" in volumes
    assert "type" not in volumes["docker-socket"]["hostPath"]


def test_docker_compose_security_watchtower_and_worker_queues():
    """Validates control server and worker Docker Compose files against security and queue regressions.

    Verifies:
    - `01 control_server/api/docker-compose.yaml` removes live `AIza...` keys, replaces `192.168.1.137`
      with `${CONTROL_HOST:-192.168.10.252}`, fixes `VITE_FILEBROWSER_URL`, and adds Watchtower labels.
    - `01 control_server/environment/docker-compose.env.yml` removes hardcoded Samba `admin_deployd`
      credentials and uses safe `<your_username>` / `<your_password>` placeholders.
    - `02 workers/docker/docker-compose.yaml` mounts `/home/wyolo/events:/wyolo/worker/events`,
      subscribes to `${WORKER_HOST:-default},gpus_high,gpus_medium,gpus_low,wyolo_gpu_queue`,
      and removes `--without-heartbeat`.
    """
    api_compose_path = REPO_ROOT / "01 control_server" / "api" / "docker-compose.yaml"
    api_raw = api_compose_path.read_text(encoding="utf-8")
    api_compose = yaml.safe_load(api_raw)

    assert "AIza" not in api_raw
    assert "192.168.1.137" not in api_raw
    assert "${GEMINI_API_KEY:-<your_gemini_api_key>}" in api_raw
    assert "${CIFS_PASS:-<your_password>}" in api_raw
    assert "VITE_FILEBROWSER_URL=http://${CONTROL_HOST:-192.168.10.252}:23448/" in api_raw
    for svc_name in ("ui", "api"):
        labels = api_compose["services"][svc_name].get("labels", [])
        assert "com.centurylinklabs.watchtower.enable=true" in labels

    env_compose_raw = (
        REPO_ROOT / "01 control_server" / "environment" / "docker-compose.env.yml"
    ).read_text(encoding="utf-8")
    assert "admin_deployd" not in env_compose_raw
    assert "qoyaJYuFVsGvLOlz45Ad" not in env_compose_raw
    assert "<your_password>" in env_compose_raw
    assert "<your_username>" in env_compose_raw

    worker_compose_path = REPO_ROOT / "02 workers" / "docker" / "docker-compose.yaml"
    worker_compose = yaml.safe_load(worker_compose_path.read_text(encoding="utf-8"))
    worker_svc = worker_compose["services"]["worker"]
    assert "/home/wyolo/events:/wyolo/worker/events" in worker_svc["volumes"]
    assert "${WORKER_HOST:-default},gpus_high,gpus_medium,gpus_low,wyolo_gpu_queue" in worker_svc["command"]
    assert "--without-heartbeat" not in worker_svc["command"]


def test_smoke_test_handles_cancelled_and_revoked_states():
    """Validates both smoke_test.py scripts treat REVOKED and CANCELLED states as success when cancelled.

    Prevents false-negative 45-second timeouts after triggering `POST /study/{study_id}/cancel`.
    """
    for rel_path in ("smoke_test.py", "test/smoke_test.py"):
        script_text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        assert 'cancelled and state in ["REVOKED", "CANCELLED"]' in script_text
