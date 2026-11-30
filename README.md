# Sistema de Reservas de Barbería — CI/CD y variabilidad

Componente Práctico 2 · Gestión de la Configuración de Software · UNEMI

Una sola base de código que genera **dos variantes** del producto:

| Característica | Tipo | Básica | Premium |
|---|---|:-:|:-:|
| Inicio de sesión | Obligatoria | Sí | Sí |
| Servicios | Obligatoria | Sí | Sí |
| Reservas | Obligatoria | Sí | Sí |
| Clientes | Obligatoria | Sí | Sí |
| Reportes estadísticos | Opcional | No | Sí |
| Descuentos (cupones) | Opcional | No | Sí |
| Exportación CSV | Opcional (requiere Reportes) | No | Sí |

La variante se elige con la variable de entorno `APP_VARIANT` y su archivo
`config/variantes/<variante>.json`. El modelo de características está en
`config/modelo_caracteristicas.json` y `scripts/validar_config.py` lo valida en el pipeline.

## Ejecutar en local

```bash
python -m venv venv
venv\Scripts\activate              # Windows
pip install -r requirements-dev.txt
python scripts/validar_config.py   # valida las variantes
pytest -v                          # pruebas automatizadas
set APP_VARIANT=premium            # Windows (PowerShell: $env:APP_VARIANT="premium")
python wsgi.py                     # http://127.0.0.1:5000
```

## Flujo de ramas

- `main`: versiones estables (tags `v1.0.0`, `v1.1.0`).
- `develop`: integración.
- `feature/*`: nuevas funcionalidades, integradas por Pull Request.

## Pipeline (GitHub Actions)

`.github/workflows/ci-cd.yml`: checkout → instalar dependencias → validar variantes →
pruebas (pytest) → construir → artefactos descargables → **deploy a Render solo si todo pasó
y el cambio está en `main`**.

`.github/workflows/release.yml`: al subir un tag `vX.Y.Z` crea el Release con los zip de cada variante.

## Endpoints

| Método | Ruta | Variante |
|---|---|---|
| GET | `/` | Ambas (página con las características activas) |
| GET | `/api/info` | Ambas |
| POST | `/api/login` | Ambas (`admin` / `admin123`, usuario de demostración) |
| GET | `/api/servicios` | Ambas |
| GET/POST | `/api/clientes` | Ambas |
| GET/POST | `/api/reservas` | Ambas (cupón solo aplica en Premium) |
| GET | `/api/reportes` | Premium |
| GET | `/api/reportes/exportar` | Premium |

## Equipo

| Integrante | Rol |
|---|---|
| Jean Carlos Suarez Acevedo | Líder / CI-CD |
