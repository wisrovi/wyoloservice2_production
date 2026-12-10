# Documentación Técnica, Funcional y Manual Completo — W-Darwin Ops (`NeuralForgeAI/UI`)

> **Repositorio analizado:** `NeuralForgeAI/UI` (`w-darwin-ops` v2.3.3)  
> **Entorno vivo inspeccionado:** `http://192.168.1.68:32432/` (Playwright MCP — modos `guest` y `admin`)  
> **Fecha de actualización:** 2026-12-10  

**Índice rápido:** [1. Introducción](#1-introducción) · [2. Visión General](#2-visión-general-y-modos-de-operación) · [3. Stack](#3-stack-tecnológico) · [4. Arquitectura](#4-arquitectura-general-estado-y-navegación) · [5. Módulos y Pestañas](#5-catálogo-completo-de-módulos-pestañas-y-opciones) · [6. Conclusiones](#6-conclusiones) · [7. Trabajo Futuro](#7-trabajo-futuro) · [8. Glosario Técnico](#8-glosario-técnico-y-de-acrónimos) · [9. Bibliografía](#9-bibliografía-y-referencias)

---

## 1. Introducción

**W-Darwin Ops** (`w-darwin-ops`, paquete `NeuralForgeAI/UI`, v2.3.3) es la consola web de orquestación, telemetría e interpretabilidad visual del ecosistema distribuido **NeuralForgeAI** (`train_service2`). Su propósito es desacoplar por completo la experiencia del investigador y del administrador de clúster respecto a la capa de cómputo GPU (Celery Invokers, contenedores Docker/containerd efímeros, Optuna y MLflow).

Este documento constituye una memoria de ingeniería inversa y manual operativo completo de todas las vistas, modos de acceso (**Modo Normal / Guest** y **Modo Administrador / Admin**), pestañas internas, flujos de entrenamiento, estudio visual XAI, integraciones REST, limitaciones comprobadas, trabajo futuro y bibliografía científica del ecosistema.

---

## 2. Visión General y Modos de Operación

La plataforma articula su experiencia alrededor de **dos perfiles operativos** conmutables desde `Settings` (`App.tsx` / `SettingsView.tsx`), sin capa de login/JWT en el cliente:

- **Modo Normal (`guest` — *Guest User / Read Only*):** Acceso por defecto al abrir la aplicación. Expone `Dashboard`, `Launch Training`, `MLflow Tracking`, `Redis Queue`, `Optuna Dashboard`, `About` y `Settings` (bloqueado para edición de URLs/IA y ocultando `Cluster Admin`).
- **Modo Administrador (`admin` — *System Admin / Full Access*):** Desbloquea cuatro módulos adicionales en el menú lateral (`Project Registry`, `API Reference`, `Training Monitor` vía Flower y `Team Access`) y habilita las tres pestañas completas de `Settings` (`Platform & Links`, `Intelligence (AI)` y `Cluster Admin`).

Adicionalmente, el shell global incorpora utilidades transversales accesibles en cualquier momento: **SplashScreen** (`2800ms` al inicio), **Header** (`Header.tsx`, con indicador pulsante morado de Gemini, toggle de tema oscuro/claro `aria-label="Toggle Dark Mode"`, y botones decorativos de búsqueda/campana sin handler `onClick`), **Favoritos** colapsables en el `Sidebar`, **Collapse Sidebar** (`w-64` ↔ `w-20`), **Presentation Mode** (`PresentationMode.tsx`, carrusel ejecutivo de **10 diapositivas** con navegación por teclado `ArrowLeft`/`ArrowRight`/`Space`/`Escape`), **CommandPalette** (`Ctrl/Cmd + K` para navegar a cualquier servicio visible o ejecutar *Toggle Theme* / *Toggle System Terminal*) y **TerminalWidget** (`NeuroForge-Kernel-v4.2`, consola flotante minimizable que simula trazas desde `MOCK_LOGS` cada `2500ms` hasta 50 líneas).

---

## 3. Stack Tecnológico

| Elemento | Tecnología / Librería | Versión | Evidencia y función |
|---|---|---|---|
| Framework UI | `react`, `react-dom` | `^19.2.1` | Montaje en `index.tsx`, 25 componentes funcionales en `components/` |
| Lenguaje | `typescript` | `~5.8.2` | Tipado estricto de props y entidades en `types.ts` |
| Build & Preview | `vite`, `@vitejs/plugin-react` | `^6.2.0` / `^5.0.0` | `vite.config.ts` con proxies `/control-proxy` y `/mlflow-proxy` |
| Estilos | `tailwindcss`, `postcss`, `autoprefixer` | `^3.4.19` | `tailwind.config.js`, tema oscuro por clase (`darkMode: 'class'`) |
| Iconografía | `lucide-react` | `^0.555.0` | Iconos vectoriales en navegación, tarjetas, formularios y XAI |
| Runtime Patch | `patch.cjs` (Node CommonJS) | Node 18 Alpine | Inyección de variables `VITE_*` en `dist/assets/index-*.js` al arrancar |

---

## 4. Arquitectura General, Estado y Navegación

### 4.1. Arquitectura de Despliegue y Proxies
El contenedor frontend (`Dockerfile`) compila la SPA y ejecuta `node patch.cjs && npm run preview -- --host 0.0.0.0` en el puerto `4173` (NodePort `32432`). Todas las llamadas HTTP del navegador pasan por los proxies de Vite (`/control-proxy/*` → FastAPI Gateway `:23442`/`:8000` y `/mlflow-proxy/*` → MLflow `:23435`).

![Arquitectura General](diagramas/arquitectura_general.png)

### 4.2. Arquitectura React y Gestión del Estado
`App.tsx` centraliza el estado global (`users`, `projects`, `services`, `userRole`, `isDarkMode`, `favoriteIds`, `geminiEnabled`). Al montar, hidrata estos registros desde Redis vía `Promise.all`; cada mutación aplica actualización optimista local y dispara un `POST` asíncrono.

![Arquitectura React](diagramas/arquitectura_react.png)

![Gestión de Estado y Persistencia](diagramas/gestion_estado_persistencia.png)

### 4.3. Navegación por Estado y Guard de Rol
No existe `react-router-dom`: el cambio de vista modifica `activeServiceId` en memoria manteniendo la URL en `/`. Un `useEffect` en `App.tsx:156-161` actúa como guard: si `userRole` deja de ser `'admin'` mientras hay una vista administrativa abierta, redirige automáticamente a `'dashboard'`.

![Diagrama de Navegación](diagramas/navegacion.png)

---

## 5. Catálogo Completo de Módulos, Pestañas y Opciones

### 5.1. Vistas Públicas (Modo Normal `guest` y `admin`)
1. **Dashboard (`DashboardHome.tsx`):** Sondea cada `30s` `/workers`, `/tasks` y `/health`. Muestra 4 KPIs (`GPU Workers` filtrando nodos manager, `Gateway CPU Load` + RAM, `Queue Depth`, `Host Disk Usage`), lista de `Active Training Jobs` con botón `Cancel Study` (`POST /study/{id}/cancel`) y panel `Infrastructure`.
2. **Launch Training (`LaunchTrainingView.tsx`):**
   - **Selección e identidad:** `SearchableSelect` (con filtrado interno) para `Initiating User` y `Target Project` (auto-asignables si el YAML declara `author:` o `/datasets/<proyecto>/`).
   - **Botones de Smoke Test (ocultos a 8 % de opacidad en cabecera sin guardia `userRole`):** *Launch Integration Smoke Test* (`smoke_test_config.yaml` con `yolov8n-cls.pt`, `dry_run: true`, `RandomSampler`, `n_trials: 5` y `alert()` con `study_id`) y *Launch Advanced E2E Smoke Test (3 Datasets)* (lanza secuencialmente clasificación, detección y segmentación).
   - **Auto-matching YAML (`processFile`):** Al cargar o generar un YAML, preselecciona automáticamente `Initiating User` por `author:` y `Target Project` por `/datasets/<proyecto>/`.
   - **Modo de despacho (`Dispatch Mode`):** `Public (Shared Cluster Queue)` con `Priority` (`High`/`Medium`/`Low`), o `Private (Dedicated GPU Worker)` que despliega `WorkerFleetSelector` (excluye `SHARED_CLUSTER_QUEUES` y cruza IPs con los **11 nodos de `STATIC_NODE_METADATA`**: Titán RTX 4090 `ultra`, Dani 3070 / Rápida 4060 / CIMA 3060 `standard`, Tomás y Yaiza `economy`, además de cola/IP manual en Modo Técnico).
   - **Programación (`Scheduled Start Time`):** Input `datetime-local` con botón `Quitar fecha` y atajos rápidos (`+1 Hora`, `+3 Horas`, `Esta noche 22:00`, `Mañana 08:00`).
   - **Configuración (`SmartConfigBuilder`):** Pestaña `Asistente Guiado` (perfiles `quick` 5 ép/`yolo11n`, `standard` 50 ép/`yolo11s`, `research` 100 ép + 5 trials/`yolo26m`; tareas `detect`/`segment`/`classify`; presets CIFS `arepo_protesis`, `cesped`, `tatuajes`, `kinesio` y `custom`) o pestaña `Subir Archivo YAML` (drag & drop / selector).
   - **Inspección y Pre-Vuelo:** `YamlFileInspector` valida sintaxis (`train.data` obligatorio, advertencia `cache: false`) y muestra visor numerado; `DatasetPreflightHealth` bloquea placeholders/extensiones inválidas/rutas genéricas, omite validación CIFS en rutas embebidas (`/examples/...`), consulta `GET /api/v1/datasets/validate?path=...` (debounce `250ms`) en rutas `/datasets/` y reconstruye el `File` en memoria al pulsar `Aplicar sugerencia`.
   - **Check Study Status y Seguimiento en Vivo:** Botón `Check` o disparo automático tras `POST /train` (polling `3000ms` sobre `GET /study/{id}`, evaluando `isStudyCompleted` vs `isFailed`). Renderiza `PipelineProgressViewer` (5 etapas WPipe con alternador `Nombres Técnicos (DAG)`), `LiveTrainingTelemetry` (resolución multi-alias de `train/box_loss`, `val/box_loss`, `train/cls_loss`, `val/cls_loss`, `metrics/recall(B)`, `metrics/mAP50(B)` y enlace MLflow), acordeón *Inspección Técnica Detallada* (`active_worker`, `all_invokers`, JSON crudo y `traceback`) y `StudyResultsViewer` al completar.
   - **StudyResultsViewer (4 Pestañas):**
     - *Vista Ejecutiva (Amigable):* Scorecard `Calidad Global (%)`, diagnóstico automático, descarga de informe `.md` y enlace MLflow.
     - *Vista Técnica (Expertos):* JSON crudo de métricas MLflow, métrica objetivo Optuna e hiperparámetros efectivos.
     - *Explicabilidad (XAI) (`VisualXaiStudio`):* Descubrimiento automático de runs MLflow y `xai_manifest.json` (fallback `artifacts/list`), slider comparador **Split 0%–100%** (fotografía original vs mapa de calor **Eigen-CAM**), intensidad de calor (`50%`/`85%`/`100%`), toggle `Caja Ground Truth (YOLO)`, selector de 10 muestras oficiales + matriz `val_batch0_pred.jpg`, botón `Probar con Otra Foto de Mi Equipo` (overlay SVG local) y métricas cuantitativas (`Deletion AUC`, `Insertion AUC`, `Incertidumbre MC`, `Recall`).
     - *Descargar Modelo (`ModelExportDeploymentStudio`):* Descarga binaria de `best.pt` y `best.onnx` (`/study/{id}/artifacts/download`), informe `.md`, snippet Python de inferencia y tabla comparativa de latencia hardware.
3. **Servicios Externos Embebidos (`ServiceViewer.tsx`):** `MLflow Tracking` (`:23435`), `Redis Queue` (`:23438`) y `Optuna Dashboard` (`:23443`) cargados en `<iframe>` con overlay de carga, botón `Retry Connection` y apertura externa.
4. **About (`AboutView.tsx`):** Perfil del autor, arquitectura de alto nivel y stack.
5. **Settings — Modo Guest (`SettingsView.tsx`):** Conmutador `Admin` / `Guest`; en modo `Guest` bloquea `Platform & Links` e `Intelligence (AI)` con mensaje *Access Denied* y oculta `Cluster Admin`.

### 5.2. Vistas Exclusivas de Modo Administrador (`minRole: 'admin'`)
1. **Settings — Modo Admin (`SettingsView.tsx`):**
   - *Platform & Links:* Edición en vivo de las URLs de todos los microservicios y botón `Reset all to defaults`.
   - *Intelligence (AI):* Interruptor de activación de integración Gemini.
   - *Cluster Admin:* Campo `Target Docker Image` (`wisrovi/train_service:worker_executor_v1.0.0`) y botón `Trigger Update` (`POST /control-proxy/admin/broadcast-pull`) con reporte por nodo.
2. **Project Registry (`ProjectManagementView.tsx`):** Creación, edición inline y eliminación con confirmación (`window.confirm`) de proyectos persistidos en Redis.
3. **API Reference (`ApiDocsView.tsx`):** Documentación interactiva REST organizada en 4 categorías (`jobs`, `workers`, `models`, `examples`) con URL dinámica (`:32442` o `:23442`) y copia de snippets Python/JSON.
4. **Training Monitor (`ServiceViewer.tsx`):** Embebido de **Flower** (`:23441/`) para monitoreo de workers Celery.
5. **Team Access (`UserManagementView.tsx`):** Alta, edición y baja de usuarios (`name`, `email`, `role: 'admin' | 'dev'`) persistidos en Redis.
6. **Componente huérfano detectado (`DataIngestionView.tsx`):** Existe en `UI/components/` una vista simplificada de ingesta YAML (`Author/User`, `Experiment Name`, `View YAML Template` y envío a `/control-proxy/train`) que **no está importada ni enrutada en `App.tsx`**.

### 5.3. Diagramas de Ciclo de Vida y XAI
![Ciclo de Vida del Estudio](diagramas/ciclo_vida_estudio.png)

![Pipeline Visual XAI](diagramas/xai_pipeline_visual.png)

![Flujos Funcionales](diagramas/flujos_funcionales.png)

---

## 6. Conclusiones

1. **Separación de plano de control:** `NeuralForgeAI/UI` desacopla eficazmente la interacción humana del cómputo GPU mediante Vite proxies (`/control-proxy`, `/mlflow-proxy`) y `patch.cjs` en runtime, permitiendo desplegar la misma imagen en Docker Compose y Kubernetes.
2. **Trazabilidad científica integral:** La integración en una sola pantalla de **pre-vuelo CIFS**, **telemetría por época**, **resultados Optuna/MLflow**, **mapas de calor Eigen-CAM** y **descarga de pesos `.pt`/`.onnx`** cubre todo el ciclo de vida de un experimento de visión por computador.
3. **Brecha técnica identificada:** La aplicación carece de autenticación real (conmutación `guest`/`admin` en cliente), presenta un defecto responsive comprobado en móviles (`ml-64` fijo en `App.tsx:291`), mantiene módulos simulados (`TerminalWidget`, controles de `Header`) y no cuenta con suite de tests automatizados en `package.json`.

---

## 7. Trabajo Futuro

1. **Autenticación y RBAC real:** Sustituir el selector cliente `Admin`/`Guest` por autenticación JWT/OAuth2 respaldada por FastAPI Gateway.
2. **Corrección Responsive Móvil:** Aplicar prefijo `md:` al margen principal (`md:ml-64` / `md:ml-20`) y drawer colapsable en `<768px`, además de hacer visibles los botones de acción en `ProjectManagementView` y `UserManagementView` en dispositivos táctiles.
3. **Tiempo Real por WebSockets/SSE y Limpieza de Polling:** Migrar los intervalos de `3000ms` (`LaunchTrainingView`) y `30000ms` (`DashboardHome`) a SSE/WebSockets o encapsular `setInterval` en `useRef` con cleanup en unmount.
4. **Eliminación de Stubs y Testing Frontend:** Conectar `TerminalWidget` y el buscador de `Header` a logs/búsqueda reales, e incorporar `Vitest` + `Playwright` en CI para validar regresiones visuales y de flujo.

---

## 8. Glosario Técnico y de Acrónimos

| Término / Acrónimo | Categoría | Definición Técnica |
|---|---|---|
| **API Gateway (`Control Server`)** | Backend | Servicio FastAPI (`:23442` / `:8000`) que orquesta Celery, valida CIFS y persiste estado en Redis. |
| **Broadcast Pull** | Operación | Comando Celery desde `Cluster Admin` para actualizar imágenes Docker en todos los invokers. |
| **CIFS / Samba** | Almacenamiento | Sistema compartido (`/datasets/`) donde residen datasets e imágenes del clúster. |
| **Deletion / Insertion AUC** | Métrica XAI | Área bajo la curva que cuantifica fidelidad visual al ocultar o revelar píxeles relevantes. |
| **Eigen-CAM** | Explicabilidad | Activación visual por componentes principales sin requerir gradientes. |
| **Invoker / Executor** | Cómputo | Agente Celery en nodo GPU (`invoker`) y contenedor efímero de entrenamiento (`executor`). |
| **mAP50 / mAP50-95** | Métrica YOLO | Mean Average Precision a IoU 0.50 o promediado 0.50–0.95; métrica objetivo de Optuna. |
| **`patch.cjs`** | Infraestructura | Script Node.js que inyecta variables `VITE_*` en el bundle JS al arrancar el contenedor. |
| **Preflight** | Validación | Auditoría previa de sintaxis YAML y existencia física en CIFS antes de consumir GPU. |
| **WPipe** | Pipeline | Framework declarativo de 5 etapas en UI y seguimiento forense en worker. |

---

## 9. Bibliografía y Referencias (Formato APA 7.ª Edición)

### 9.1. Publicaciones Científicas del Ecosistema (`wyoloservice2_paper` e `IplusD.md`)

Rodriguez Villamizar, W. S. (2026a). *Automated explainable AI pipeline for YOLO models: Deletion/Insertion AUC and t-SNE validation* (`paper_3_xai` — IEEE Aceptado v1.3.0) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026b). *Autonomous evaluation framework: Robustness, faithful explainability & failure-mode auditing* (`rnd_papers/paper_9_autonomous_evaluation`) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026c). *Cross-domain generalization assessment using Fréchet Inception Distance (FID)* (`paper_5_crossdomain` — IEEE Aceptado v1.7.0) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026d). *Decoupled invoker-executor compute architecture for heterogeneous GPU clusters* (`paper_2_invoker_executor`) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026e). *IplusD.md: Catálogo de 12 módulos de I+D y 7 líneas de investigación del ecosistema train_service2* [Documento técnico]. Repositorio central `train_service2`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026f). *LLM-powered automated research reporting via local OpenCode models* (`paper_7_llm_reporting` — IEEE Aceptado v1.1.0) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026g). *NeuralForge: A distributed MLOps framework — Invoker-Executor pattern with ephemeral Docker isolation* (`paper_1_mlops` — IEEE Aceptado v1.2.0) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026h). *Predicting downstream performance degradation under representation-level domain shift* (`rnd_papers/paper_8_domain_shift_prediction`) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026i). *Quantifying YOLO model robustness: Adversarial FGSM, noise resilience and MC Dropout* (`paper_4_robustness` — IEEE Aceptado v1.5.0) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026j). *Statistical rigor in YOLO model evaluation: Bootstrap confidence intervals and non-parametric tests* (Paper 6 — IEEE Aceptado v1.7.0) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

Rodriguez Villamizar, W. S. (2026k). *WPipe: A declarative pipeline framework with SQLite forensic tracking and checkpointing* (`paper_8_wpipe` — IEEE Aceptado v1.4.0) [Manuscrito]. Repositorio `wyoloservice2_paper`, eCaptureDtech.

### 9.2. Referencias Científicas y Tecnológicas Fundamentales

Akiba, T., Sano, S., Yanase, T., Ohta, T., & Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining*, 2623–2631.

Celery Project & Redis Ltd. (2025). *Distributed task queue and in-memory data store documentation* [Documentación técnica]. https://docs.celeryq.dev/

Chattopadhay, A., Sarkar, A., Howlader, P., & Balasubramanian, V. N. (2018). Grad-CAM++: Generalized gradient-based visual explanations for deep convolutional networks. *2018 IEEE Winter Conference on Applications of Computer Vision (WACV)*, 839–847.

Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research*, *7*, 1–30.

Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall/CRC.

Goodfellow, I. J., Shlens, J., & Szegedy, C. (2015). Explaining and harnessing adversarial examples. *International Conference on Learning Representations (ICLR)*.

Hendrycks, D., & Dietterich, T. (2019). Benchmarking neural network robustness to common corruptions and perturbations. *International Conference on Learning Representations (ICLR)*.

Heusel, M., Ramsauer, H., Unterthiner, T., Nessler, B., & Hochreiter, S. (2017). GANs trained by a two time-scale update rule converge to a local Nash equilibrium. *Advances in Neural Information Processing Systems (NeurIPS)*, *30*, 6626–6637.

Kendall, A., & Gal, Y. (2017). What uncertainties do we need in Bayesian deep learning for computer vision? *Advances in Neural Information Processing Systems (NeurIPS)*, *30*, 5574–5584.

Meta Open Source. (2025). *React 19 documentation: Hooks, concurrent rendering & component model* [Documentación técnica]. https://react.dev/

Microsoft Corporation. (2025). *Playwright: Browser automation and Model Context Protocol (MCP) verification* [Documentación técnica]. https://playwright.dev/

Muhammad, M. B., & Yeasin, M. (2020). Eigen-CAM: Class activation map using principal components. *2020 International Joint Conference on Neural Networks (IJCNN)*, 1–7.

Petsiuk, V., Das, A., & Saenko, K. (2018). RISE: Randomized input sampling for explanation of black-box models. *British Machine Vision Conference (BMVC)*.

Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, real-time object detection. *2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 779–788.

Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. *2017 IEEE International Conference on Computer Vision (ICCV)*, 618–626.

Tailwind Labs & Lucide Contributors. (2025). *Tailwind CSS v3.4 & Lucide React iconography documentation* [Documentación técnica]. https://tailwindcss.com/

TypeScript Team & Vite Contributors. (2025). *TypeScript 5.8 & Vite 6 server proxy architecture* [Documentación técnica]. https://vite.dev/

Ultralytics. (2025). *YOLO11, YOLOv8 & YOLO26 detection, segmentation and classification documentation* [Documentación técnica]. https://docs.ultralytics.com/

van der Maaten, L., & Hinton, G. (2008). Visualizing data using t-SNE. *Journal of Machine Learning Research*, *9*, 2579–2605.

Zaharia, M., Chen, A., Davidson, A., Ghodsi, A., Hong, S. A., Konwinski, A., Murching, S., Nykodym, T., Ogilvie, P., Parkhe, M., Xie, F., & Zumar, C. (2018). Accelerating the machine learning lifecycle with MLflow. *IEEE Data Engineering Bulletin*, *41*(4), 39–45.
