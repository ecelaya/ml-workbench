# ML Workbench

**Pruébalo aquí: <https://ml-workbench-black.vercel.app>**

> **In English:** a web app to explore a CSV and train supervised models without writing code. The exploratory analysis runs entirely in your browser. You can then compare two or three scikit-learn models with 3-fold cross-validation and check the one you choose, once, against a test set that was held back from the start. Every comparison includes a baseline that ignores the predictors. The app and the rest of this README are in Spanish.

Una aplicación web para explorar un CSV y entrenar modelos supervisados sin escribir código. No hace falta cuenta, y trae seis datasets de ejemplo para probarla sin subir nada.

![Comparación de tres modelos sobre el dataset Titanic: ROC-AUC media de cada uno en validación cruzada](docs/comparacion.jpg)

*Tres modelos sobre el dataset Titanic, comparados por su ROC-AUC media en validación cruzada.*

## Qué puedes hacer

- **Explorar los datos:** tipos y roles de cada variable, distribuciones, correlaciones y valores ausentes por fila y por columna.
- **Entrenar un modelo** de clasificación o de regresión: lineal o logístico, árbol de decisión o Random Forest. Tú eliges el objetivo, los predictores y el preprocesamiento.
- **Comparar dos o tres modelos** con las mismas particiones y la métrica que prefieras.
- **Entender el resultado:** matriz de confusión, métricas por clase, residuos y diferencia entre el rendimiento en train y fuera de él.

## Cómo evita resultados engañosos

- **Sin fuga de datos por el preprocesamiento.** Primero se separan los datos. La imputación, la codificación y el escalado se ajustan después, solo con train o con el train de cada fold.
- **El test se reserva.** Al usar validación cruzada, solo se consulta si lo pides, una vez y con un único modelo.
- **Siempre hay una referencia.** Los resultados se comparan con un modelo que no usa los predictores.
- **Lo que no se puede calcular se dice.** Una métrica indefinida aparece como tal, con su motivo, y no como un 0.

La app avisa de algunas columnas sospechosas, pero no puede saber por sí sola si una variable revela el resultado. Eso hay que revisarlo.

## Privacidad

La exploración no envía tus datos a ningún sitio. Al pulsar **Entrenar** o **Ejecutar comparación CV**, se envían al backend todas las filas, pero solo con el objetivo y los predictores que usas. No se guardan datasets ni modelos de forma permanente.

## Límites

- CSV en UTF-8 de hasta 10 MB, 100.000 filas y 200 columnas.
- Un entrenamiento a la vez en el servidor, con un máximo de 60 segundos.
- La demo usa alojamiento gratuito: si lleva un rato sin uso, el primer entrenamiento puede tardar cerca de un minuto.
- No busca hiperparámetros, no descarga el modelo entrenado y no predice sobre archivos nuevos.

## Cómo está hecho

| Parte | Tecnología |
|---|---|
| `frontend/` | React, TypeScript, Vite, Tailwind CSS y Recharts, en Vercel |
| `backend/` | FastAPI y scikit-learn, en Render |

Cada entrenamiento se ejecuta en un proceso aparte, que se detiene si agota el tiempo o si el usuario se desconecta. GitHub Actions comprueba tipos, tests y build en cada cambio, y revisa las vulnerabilidades conocidas de las dependencias.

## Ejecutar en local

Hace falta Node.js 22.12 o superior. En PowerShell, si los scripts están bloqueados, usa `npm.cmd` en lugar de `npm`.

```sh
npm ci
npm run dev
```

Abre <http://127.0.0.1:5173>. Con esto ya funciona la exploración. Para entrenar modelos necesitas también el backend, con Python 3.12. En otra terminal de PowerShell:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000 --reload
```

Crea el archivo `frontend/.env.local` con esta línea y reinicia el frontend:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

Para comprobar los cambios:

```sh
npm run typecheck
npm test
npm run build
```

Los tests del backend se ejecutan desde `backend/` con `.\.venv\Scripts\python.exe -m pytest -q` y tardan unos minutos.

## Más detalle

- [Carga y exploración de datos](docs/exploracion.md): reglas del CSV, roles, estadísticos y valores ausentes.
- [API y entrenamiento](backend/README.md)
- [Comparaciones con validación cruzada](backend/COMPARISONS.md)
- [Generalización](backend/GENERALIZATION.md)
- [Recursos y despliegue](backend/RESOURCES.md)
- [Fuentes y licencias de los datasets](frontend/public/datasets/SOURCES.md)

## Derechos

© 2026 Eloy Celaya López. Todos los derechos reservados: el código se puede consultar, pero no copiar, modificar ni redistribuir sin permiso escrito. Las condiciones completas están en [LICENSE](LICENSE). Las dependencias y los datasets de terceros conservan sus propias licencias.
