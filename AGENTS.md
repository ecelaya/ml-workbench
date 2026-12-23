# AGENTS.md

Guía para agentes y personas que trabajen en ML Workbench. La primera parte son reglas estables. La segunda, el estado conocido tras la auditoría del 2026-12-23: **actualízala al corregir cada punto**.

## Qué es

Aplicación web en español para explorar un CSV en el navegador y entrenar modelos supervisados sencillos con rigor metodológico.

- `frontend/`: React 19, TypeScript estricto, Vite, Recharts. El EDA es 100 % local. Se despliega en Vercel.
- `backend/`: FastAPI y scikit-learn. Solo recibe datos cuando el usuario pulsa entrenar. Pensado para Render Free (512 MB, un worker).
- Sin base de datos, cuentas ni persistencia de modelos.

## Comandos

Desde la raíz (en PowerShell con scripts bloqueados, `npm.cmd`):

```sh
npm ci
npm run dev          # http://127.0.0.1:5173
npm run typecheck
npm test
npm run build
```

Backend (Python 3.12):

```powershell
cd backend
py -3.12 -m venv .venv-local
.\.venv-local\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv-local\Scripts\python.exe -m uvicorn app.main:app --port 8000 --reload
.\.venv-local\Scripts\python.exe -m pytest -q
```

- Para conectar ambos: `VITE_API_URL=http://127.0.0.1:8000` en `frontend/.env.local`; reinicia Vite al cambiarlo. CORS admite los puertos 5173 y 5174; el resto, con `CORS_ORIGINS`.
- En el equipo donde se auditó, `.tools/ml-v031` está roto (apunta a una ruta antigua) y `backend/.venv` no tiene pytest. Crea un entorno nuevo.
- La suite del backend tarda unos minutos en serie. Se puede repartir por archivos en paralelo **solo si cada proceso tiene su propio `TMP`/`TEMP`/`TMPDIR`**: comparten `ml-workbench-training.lock` en el directorio temporal y, si no, se devuelven 429 entre sí.

## Dónde está cada cosa

| Tema | Archivo |
|---|---|
| Carga, límites y perfil del CSV | `frontend/src/lib/csv.ts` |
| Inferencia de tipos y roles | `frontend/src/lib/inference.ts` |
| Estadística y EDA | `frontend/src/lib/statistics.ts`, `eda.ts`, `missingness.ts` |
| Asistente de Modelos **y** Comparaciones | `frontend/src/components/ModelsWorkbench.tsx` (prop `comparison`) |
| Cliente HTTP y validación previa | `frontend/src/lib/experiments.ts`, `comparisons.ts` |
| Contrato de la API | `backend/app/schemas.py` ↔ `frontend/src/types/` |
| Rutas y admisión (un trabajo a la vez) | `backend/app/main.py`, `admission.py`, `permit.py` |
| Proceso hijo, timeout y memoria | `backend/app/execution.py`, `worker.py` |
| Entrenamiento, CV y métricas | `backend/app/training.py`, `comparison.py`, `evaluation.py` |
| Sesiones con test reservado | `backend/app/sessions.py` |
| Límites configurables | `backend/app/config.py` |
| Modelo de referencia, desbalanceo y ponderación | `backend/app/baseline.py`, `training.py` (`class_weight`), `frontend/src/lib/baseline.ts` |
| Límite de uso por cliente | `backend/app/client_budget.py` |

Detalle de diseño: `backend/COMPARISONS.md`, `GENERALIZATION.md` y `RESOURCES.md`.

## Reglas que no se deben romper

1. **Sin fuga de datos.** Primero el split; imputadores, codificadores, escaladores y comprobaciones de cardinalidad solo ven train (o el train de cada fold).
2. **Test se consulta una vez y por decisión explícita.** Nunca se usa para elegir modelo, umbral o hiperparámetros. La CV no devuelve métricas de test.
3. **Nada inventado.** Una métrica indefinida es `null` con su motivo, no 0. No se etiqueta sobreajuste con umbrales automáticos.
4. **Privacidad.** El EDA no hace peticiones con datos. No registres contenido de CSV ni tokens de sesión.
5. **La API no importa pandas, NumPy ni scikit-learn**; solo el proceso hijo.
6. **No amplíes límites de recursos** sin medirlo en el despliegue. El plazo de 60 s cubre el trabajo completo, no cada fold.
7. **El contrato cambia en los dos lados a la vez**: esquema, tipos, validación, tests y las versiones comprobadas por el cliente (`0.3.1` en experimento, `0.4.0` en CV).
8. `NA`, `NULL` y `NaN` son texto en CSV propios; solo el catálogo de ejemplos declara marcadores de ausencia.
9. No modifiques los CSV de `frontend/public/datasets/`: tienen tamaño y SHA-256 verificados.

## Convenciones

- Interfaz, errores y documentación en español; identificadores de código en inglés.
- Lógica pura y testeable en `lib/`, con su `*.test.ts`; los componentes solo presentan.
- Errores accionables para el usuario con `DataError` o `ExecutionError`; nunca trazas internas.
- Todo bug corregido lleva un test que fallaba antes. Hoy no hay tests de componentes: los fallos de interfaz se comprueban en el navegador.
- Antes de terminar: typecheck, tests y build del frontend; pytest si cambia el backend o el contrato.

---

# Estado conocido (auditoría 2026-12-23)

Base: typecheck y build correctos, 104 tests de frontend y 137 de backend en verde tras las correcciones. Los fallos siguientes no están cubiertos por ellos. «Reproducido» = observado con API o navegador reales; «código» = deducido al leerlo.

## Corregido el 2026-12-23

Todos los P0 (cupo de sesiones de CV, pérdida del resultado final, reintento tras 429, espacios en CSV y dependencias vulnerables) y los P1: el bloqueo al cambiar de rol, los predictores por defecto casi únicos, los trabajos huérfanos, las filas vacías, el envío de columnas no usadas, la navegación, el aviso de test compartido, el tamaño máximo y los límites por cliente. Decisiones que conviene conservar:

- El resultado se invalida solo cuando cambia la configuración (`evaluationSignature`), nunca al navegar entre pasos.
- La evaluación final se puede reintentar tras 429, 408 o falta de respuesta (`canRetryFinal`); el servidor es quien garantiza el uso único con 409.
- Una CV nueva no se rechaza por cupo: sustituye a la anterior del cliente o elimina la inactiva más antigua (`sessions.py`).
- Los espacios exteriores de una celda no son significativos en ningún lado.
- Los ajustes de preprocesamiento incompatibles con el rol se filtran al construir la configuración (`compatiblePreprocessing`); solo se envían los de los predictores seleccionados.
- El texto casi único (≥90 % de valores distintos) o con más de 2.000 categorías no se preselecciona (`nearlyUnique`), pero se avisa y se puede marcar.
- Si el cliente se desconecta, `while_connected` mata al hijo antes de liberar el permiso. Falta comprobar que el proxy de Render propague la desconexión.
- Una fila de solo separadores es un registro ausente; una línea en blanco no lo es, salvo en CSV de una columna (`csv.ts` lo lee en una segunda pasada).
- Del navegador solo salen el objetivo y los predictores activos, también en `roles` (`transmittedColumns`, `transmittedConfig`). Todo envío nuevo debe pasar por ahí.
- La sección activa se deriva de la URL (`navigation.ts`): para cambiarla se cambia el hash, no el estado.
- Con un dataset cargado, el navegador pide confirmación antes de recargar o cerrar, porque los datos solo están en memoria.
- El aviso de test consultado vive en `App.tsx` y es común a Modelos y Comparaciones.
- `MAX_CELLS` (cliente) refleja el valor por defecto de `ML_MAX_INPUT_CELLS`: si cambias uno, cambia el otro.
- Los límites por cliente (`client_budget.py`) solo confían en una cabecera que la plataforma sobrescriba; nunca en `X-Forwarded-For`.
- La CI (`.github/workflows/ci.yml`) es la primera ejecución en Linux: ahí se activan la supervisión de memoria y la limpieza de carpetas, que en Windows no se prueban.
- `starlette` está fijado en `requirements.txt`: súbelo junto con `fastapi` y comprueba `admission.py`.


## P2: calidad

- [ ] Accesibilidad: en el EDA, 85 de 120 textos miden menos de 12 px y 69 tienen contraste inferior a 4,5:1. Las pestañas no responden a las flechas.
- [ ] Documentación: falta `frontend/.env.example`, enlazado desde los README; hay caracteres `?` en lugar de tildes al final de `README.md`; el README dice que no hay cross-validation (sección v0.3.1), pero sí la hay.
- [ ] Sin tests de componentes o de extremo a extremo.
- [ ] `ModelsWorkbench` se monta dos veces y recalcula `targetSummary` sobre todas las filas en cada render, incluso inactivo. Memoizar.
- [ ] Starlette marca como obsoleto usar `httpx` en `TestClient`; recomienda `httpx2`.
- [ ] Recharts avisa en consola de gráficos con tamaño 0 al ocultar secciones.
- [ ] JSX en líneas de miles de caracteres: dividir `ModelsWorkbench`, `App` y `ProblemStep`, y añadir formateador y linter.

## Sobra o aporta poco

- `numericColumns` en `statistics.ts` y la clase CSS `.unavailable`: sin uso en la aplicación.
- Selector de folds con una única opción deshabilitada: sustituir por texto.
- «Mi espacio de trabajo», «Workspace» y la insignia «EXPLORER»: simulan funciones inexistentes.
- Modelos y Comparaciones repiten casi todo el asistente: valorar unirlos en uno que admita de 1 a 3 modelos.

## Próximos pasos

1. **Estabilizar:** comprobar la CI en su primera ejecución y añadir tests de extremo a extremo.
2. **Medir** en Render si la CV con Random Forest cabe en 60 s; no está comprobado.
3. **Evaluación más útil:** curvas ROC y precision-recall, e importancia de variables por permutación. La referencia (`baseline.py`), el aviso de desbalanceo y la ponderación opcional (`class_weight`) ya existen; se descartó SMOTE por las columnas categóricas, el riesgo de fuga y el coste.
4. **Cerrar el ciclo:** exportar informe y configuración, descargar el pipeline y predecir sobre un CSV nuevo. Sin esto el modelo entrenado no se puede usar.
5. **Más datos reales:** coma decimal y fechas `DD/MM/AAAA` (hoy son texto y se codifican como categorías), marcadores de ausencia configurables, variables derivadas de fechas y Excel.
6. **Modelado:** pocos hiperparámetros editables, gradient boosting, y validación temporal o por grupos.
7. **Persistencia opcional:** historial local de experimentos en IndexedDB antes de plantear cuentas o base de datos.
