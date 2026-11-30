"""Gestión de la variabilidad: carga y valida la configuración de cada variante.

La variante se elige con la variable de entorno APP_VARIANT (basica | premium).
Todas las variantes comparten el mismo código; solo cambia el archivo JSON.
"""
import json
import os
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
VARIANTE_POR_DEFECTO = "basica"


class ConfiguracionInvalida(Exception):
    """Se lanza cuando una variante no respeta el modelo de características."""


def cargar_modelo():
    with open(CONFIG_DIR / "modelo_caracteristicas.json", encoding="utf-8") as f:
        return json.load(f)


def cargar_variante(nombre=None):
    nombre = nombre or os.getenv("APP_VARIANT", VARIANTE_POR_DEFECTO)
    ruta = CONFIG_DIR / "variantes" / f"{nombre}.json"
    if not ruta.exists():
        raise ConfiguracionInvalida(f"La variante '{nombre}' no existe")
    with open(ruta, encoding="utf-8") as f:
        config = json.load(f)
    validar(config, cargar_modelo())
    return config


def validar(config, modelo):
    """Reglas del modelo de características:
    1. Toda característica debe estar declarada en el modelo.
    2. Las obligatorias deben estar activas.
    3. Si una opcional requiere otra, esa otra debe estar activa.
    """
    features = config.get("features", {})
    conocidas = set(modelo["obligatorias"]) | set(modelo["opcionales"])

    desconocidas = set(features) - conocidas
    if desconocidas:
        raise ConfiguracionInvalida(f"Características desconocidas: {sorted(desconocidas)}")

    for f in modelo["obligatorias"]:
        if not features.get(f, False):
            raise ConfiguracionInvalida(f"La característica obligatoria '{f}' está desactivada")

    for f, dependencias in modelo.get("requiere", {}).items():
        if features.get(f, False):
            for d in dependencias:
                if not features.get(d, False):
                    raise ConfiguracionInvalida(f"'{f}' requiere que '{d}' esté activa")
    return True


def activa(config, nombre):
    return bool(config["features"].get(nombre, False))
