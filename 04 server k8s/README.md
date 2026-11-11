# NeuralForgeAI Control Stack - Kubernetes Production Deployment

This module provides production Kubernetes manifests and deployment automations for the central control stack of the NeuralForgeAI YOLO training ecosystem under the `train-service` namespace.

---

## 🛠️ Key Technologies and Libraries

*   **Kubernetes (RKE2):** Deployments, NodePort Services, rolling update policies.
*   **FastAPI REST API Gateway:** Exposed on internal service DNS (`:8000`) and NodePort (`:32442`).
*   **Celery Manager Orchestrator:** Distributed Optuna trial orchestrator listening to the `managers` queue.
*   **React SPA Dashboard (W-Darwin Ops):** React 19, TypeScript, Vite, Tailwind CSS, reverse proxying through `/control-proxy` to the API gateway, exposed on NodePort (`:32432`).

---

## 📂 Architecture & Files

*   `manifests/01-configmap.yaml`: Cluster configuration and storage endpoints.
*   `manifests/02-api-deployment.yaml`: FastAPI Gateway Deployment & NodePort Service.
*   `manifests/03-manager-deployment.yaml`: Celery Optuna Orchestrator Deployment.
*   `manifests/04-ui-deployment.yaml`: React Frontend Dashboard Deployment & NodePort Service.
*   `deploy.sh`: Automated deployment and rollout status verifier script.

---

## 🚀 Deployment

```bash
bash deploy.sh
```

---

## 🌐 Network Endpoints

*   **UI Dashboard:** `http://<ANY_CLUSTER_NODE_IP>:32432/`
*   **API Gateway:** `http://<ANY_CLUSTER_NODE_IP>:32442/`
