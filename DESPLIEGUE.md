# Arrancar en local y desplegar

Notas de mantenimiento de ML Workbench. Para saber qué hace la app, consulta el [README](README.md).

El código no tiene licencia abierta: tenerlo a la vista no da permiso para copiarlo, modificarlo ni redistribuirlo. Las condiciones están en [LICENSE](LICENSE).

## Arrancar en local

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

## Comprobar los cambios

```sh
npm run typecheck
npm test
npm run build
```

Los tests del backend se ejecutan desde `backend/` con `.\.venv\Scripts\python.exe -m pytest -q` y tardan unos minutos.

## Desplegar

**Frontend, en Vercel**

1. Importa el repositorio y elige `frontend` como *Root Directory* y Vite como *preset*.
2. Usa `npm run build` como *Build Command* y `dist` como *Output Directory*, con Node.js 22 o superior.
3. Define `VITE_API_URL` con la dirección HTTPS del backend. Sin ella funciona la exploración, pero no el entrenamiento. Vite la lee al compilar: si la cambias, vuelve a desplegar.

**Backend, en Render:** la configuración, los límites y las variables están en [backend/RESOURCES.md](backend/RESOURCES.md). Añade el origen exacto del frontend a `CORS_ORIGINS`.

El detalle de la API está en [backend/README.md](backend/README.md).
