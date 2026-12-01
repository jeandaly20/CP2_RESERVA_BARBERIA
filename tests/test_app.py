"""Pruebas automatizadas del Sistema de Reservas de Barbería."""
import pytest

from app.features import ConfiguracionInvalida, cargar_modelo, validar
from app.precios import calcular_total


# 1. Característica obligatoria: login
def test_login_correcto_e_incorrecto(basica):
    assert basica.post("/api/login", json={"usuario": "admin", "clave": "admin123"}).status_code == 200
    assert basica.post("/api/login", json={"usuario": "admin", "clave": "mal"}).status_code == 401


# 2. Característica obligatoria: servicios
def test_lista_de_servicios(basica):
    datos = basica.get("/api/servicios").get_json()
    assert len(datos) == 3
    assert datos[0]["nombre"] == "Corte clásico"


# 3. Característica obligatoria: reservas (no permite doble reserva en el mismo horario)
def test_crear_reserva_y_bloquear_horario_ocupado(basica):
    reserva = {"cliente": "Ana", "servicio_id": 1, "fecha": "2026-12-01 10:00"}
    assert basica.post("/api/reservas", json=reserva).status_code == 201
    assert basica.post("/api/reservas", json=reserva).status_code == 409


# 4. Característica obligatoria: clientes
def test_registrar_cliente(basica):
    assert basica.post("/api/clientes", json={"nombre": "Luis"}).status_code == 201
    assert basica.post("/api/clientes", json={}).status_code == 400


# 5. Lógica de precios compartida por ambas variantes
def test_calculo_de_descuento():
    assert calcular_total(10.0, "DESCUENTO10", descuentos_activos=True) == 9.0
    assert calcular_total(10.0, "DESCUENTO10", descuentos_activos=False) == 10.0


# 6. Variabilidad: la variante básica NO expone reportes ni exportación
def test_basica_no_tiene_funciones_premium(basica):
    assert basica.get("/api/reportes").status_code == 404
    assert basica.get("/api/reportes/exportar").status_code == 404


# 7. Variabilidad: la variante premium SÍ tiene descuentos, reportes y exportación
def test_premium_tiene_reportes_descuentos_y_exportacion(premium):
    r = premium.post("/api/reservas", json={"cliente": "Ana", "servicio_id": 2,
                                            "fecha": "2026-12-01 11:00", "cupon": "DESCUENTO10"})
    assert r.get_json()["total"] == 6.3
    assert premium.get("/api/reportes").get_json() == {"reservas": 1, "ingresos": 6.3}
    csv = premium.get("/api/reportes/exportar")
    assert csv.status_code == 200 and "Ana" in csv.get_data(as_text=True)


# 8. Validación automática del modelo de características
def test_validacion_rechaza_configuraciones_invalidas():
    modelo = cargar_modelo()
    sin_login = {"features": {"login": False, "servicios": True, "reservas": True, "clientes": True}}
    with pytest.raises(ConfiguracionInvalida):
        validar(sin_login, modelo)
    exportar_sin_reportes = {"features": {"login": True, "servicios": True, "reservas": True,
                                          "clientes": True, "exportacion": True, "reportes": False}}
    with pytest.raises(ConfiguracionInvalida):
        validar(exportar_sin_reportes, modelo)


# 9. Interfaz web: cada variante muestra solo lo que tiene activo
def test_pagina_principal_segun_variante(basica, premium):
    html_basica = basica.get("/").get_data(as_text=True)
    html_premium = premium.get("/").get_data(as_text=True)
    assert "Disponible en el Plan Premium" in html_basica
    assert "Descargar reservas.csv" not in html_basica
    assert "Descargar reservas.csv" in html_premium
    assert 'id="r-cupon"' in html_premium
# 10. Un cupón que no existe no aplica descuento
def test_cupon_invalido_no_descuenta(premium):
    r = premium.post("/api/reservas", json={"cliente": "Pedro", "servicio_id": 1,
                                            "fecha": "2026-12-05 09:30", "cupon": "FALSO"})
    assert r.status_code == 201
    assert r.get_json()["total"] == 5.0
