"""Datos en memoria (suficiente para la práctica; no requiere base de datos)."""

SERVICIOS = [
    {"id": 1, "nombre": "Corte clásico", "precio": 5.00, "duracion_min": 40},
    {"id": 2, "nombre": "Corte fade", "precio": 7.00, "duracion_min": 40},
    {"id": 3, "nombre": "Barba", "precio": 3.00, "duracion_min": 20},
]

USUARIOS = {"admin": "admin123"}
CUPONES = {"DESCUENTO10": 0.10, "ESTUDIANTE20": 0.20, "BARBERIA15": 0.15}


def nuevo_estado():
    return {"clientes": [], "reservas": []}
