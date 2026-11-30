"""Valida automáticamente todas las variantes contra el modelo de características.
Se ejecuta en el pipeline de CI y termina con código 1 si alguna variante es inválida."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.features import CONFIG_DIR, ConfiguracionInvalida, cargar_modelo, validar  # noqa: E402

modelo = cargar_modelo()
errores = 0
for ruta in sorted((CONFIG_DIR / "variantes").glob("*.json")):
    config = json.loads(ruta.read_text(encoding="utf-8"))
    try:
        validar(config, modelo)
        activas = [f for f, v in config["features"].items() if v]
        print(f"[OK]    {ruta.name}: {len(activas)} caracteristicas activas -> {activas}")
    except ConfiguracionInvalida as e:
        errores += 1
        print(f"[ERROR] {ruta.name}: {e}")

sys.exit(1 if errores else 0)
