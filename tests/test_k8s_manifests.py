"""Unit tests validating Kubernetes production manifests for Train Service 2.

This module verifies that:
1. Worker global ConfigMap (02-configmap.yaml) configures the true cluster ports:
   - MINIO_PORT = '23439' (not legacy port 9000)
   - MLFLOW_PORT = '23435' and MLFLOW_TRACKING_URI = 'http://192.168.10.252:23435' (not Synology DSM port 5000)
   - CIFS_PORT = '23449' and CIFS_SHARE_NAME = 'datasets'
2. Control Server ConfigMap (01-configmap.yaml) configures MINIO_URL on port 23439
   instead of Redis Commander UI port 23438.
3. Invoker DaemonSet (04-invoker-daemonset.yaml) hardware-detector initContainer
   does not lock nvidia.com/gpu: 1 quota, exports NVIDIA_VISIBLE_DEVICES='all',
   and provides a /proc/net/route fallback when iproute2 ('ip') is missing.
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
    assert data["MLFLOW_TRACKING_URI"].endswith(":23435")
    assert data["CIFS_PORT"] == "23449"
    assert data["CIFS_SHARE_NAME"] == "datasets"
    assert data["CIFS_SHARE_PATH"].endswith("/datasets")


def test_control_server_configmap_minio_port():
    """Validates control plane ConfigMap MINIO_URL port is 23439 (MinIO S3 API).

    Prevents accidental misrouting to port 23438 (Redis Commander web interface).
    """
    cm_path = REPO_ROOT / "04 server k8s" / "manifests" / "01-configmap.yaml"
    manifest = yaml.safe_load(cm_path.read_text(encoding="utf-8"))
    data = manifest["data"]

    assert data["MINIO_URL"].endswith(":23439")
    assert data["MLFLOW_TRACKING_URI"].endswith(":23435")


def test_invoker_daemonset_init_container_gpu_and_route_fallback():
    """Validates wyolo-invoker DaemonSet initContainer avoids GPU quota lock and ip command errors.

    Checks that:
    - hardware-detector initContainer has no resources.limits['nvidia.com/gpu']
    - NVIDIA_VISIBLE_DEVICES is set to 'all' so nvidia-smi detects GPUs under privileged mode
    - init script falls back to /proc/net/route when 'ip' utility is not installed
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
