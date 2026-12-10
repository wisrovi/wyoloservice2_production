# Matriz de Cobertura y Trazabilidad — `NeuralForgeAI/UI`

| Área | Analizada (Estático) | Verificada (Playwright) | Evidencia principal | Observaciones |
|---|---|---|---|---|
| Arquitectura React | Sí | Sí | `App.tsx`, `index.tsx`, `diagramas/arquitectura_react.mmd` | React 19.2.1 + Vite 6.2.0 + Tailwind 3.4.19 |
| Componentes (`25` + datos) | Sí | Sí (`guest` y `admin`) | `components/*.tsx`, capturas `desktop/` e `interacciones/` | Cubiertos ambos modos (`guest` y `admin`) |
| Hooks y ciclo de vida | Sí | Sí | `useState`, `useEffect`, `useRef`, `useCallback` | Detectado `setInterval` sin cleanup en `LaunchTrainingView` |
| Routing y navegación | Sí | Sí | `App.tsx` (`activeServiceId`), `diagramas/navegacion.mmd` | Guard `admin` verificado al conmutar rol en `Settings` |
| APIs (`/control-proxy`, `/mlflow-proxy`) | Sí | Sí | `constants.tsx`, `vite.config.ts`, `VisualXaiStudio` | Verificados `/workers`, `/tasks`, `/health`, `/study/{id}`, `/get-artifact` |
| Roles (`guest` vs `admin`) | Sí | Sí | `settings_desktop.png`, `settings_admin_*.png`, `projects/users/api_docs` | Sin login/JWT; conmutación en cliente restaurada a `guest` |
| Interfaces Escritorio (`1440×900`) | Sí | Sí | `evidencias/desktop/*.png`, `evidencias/interacciones/*.png` | 17 capturas desktop/interacciones verificadas |
| Responsive Móvil (`390×844`) | Sí | Sí | `evidencias/mobile/*.png` | Comprobado recorte horizontal con sidebar abierto (`ml-64`) |
| Flujos funcionales y XAI | Sí | Sí | `evidencias/interacciones/*.png`, `diagramas/xai_pipeline_visual.mmd` | Verificado seguimiento `51bbfb96...`, métricas y 10 Eigen-CAM |
