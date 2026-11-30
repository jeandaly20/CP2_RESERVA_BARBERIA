# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y
[Versionado Semántico](https://semver.org/lang/es/).

## [1.2.0]
### Agregado
- Interfaz web completa: inicio de sesión, servicios, clientes y reservas.
- En Premium: cupón en el formulario, panel de reportes y botón de exportación.
- En Básica: las funciones Premium aparecen bloqueadas.
- Prueba de la página principal según la variante.

## [1.1.0]
### Agregado
- Variante **Premium** (`config/variantes/premium.json`).
- Reportes estadísticos (`/api/reportes`).
- Descuentos con cupones en las reservas.
- Exportación de reservas a CSV (`/api/reportes/exportar`).
- Pipeline construye, prueba y despliega ambas variantes (matriz).

## [1.0.0]
### Agregado
- Base común: login, servicios, clientes y reservas.
- Variante **Básica** y modelo de características con validación automática.
- Pipeline de CI (pruebas + artefacto) y despliegue continuo a Render.
