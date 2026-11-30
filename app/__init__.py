"""Sistema de Reservas de Barbería: una sola base de código, dos variantes."""
import csv
import io

from flask import Flask, Response, jsonify, render_template, request

from .datos import SERVICIOS, USUARIOS, nuevo_estado
from .features import activa, cargar_variante
from .precios import calcular_total

__version__ = "1.2.0"

def create_app(variante=None):
    cfg = cargar_variante(variante)
    app = Flask(__name__)
    app.config["VARIANTE"] = cfg
    estado = nuevo_estado()

    @app.get("/")
    def inicio():
        return render_template("index.html", cfg=cfg, features=cfg["features"], version=__version__)

    @app.get("/api/info")
    def info():
        return jsonify(variante=cfg["variante"], version=__version__, features=cfg["features"])

    # ---------- Características obligatorias (todas las variantes) ----------
    @app.post("/api/login")
    def login():
        datos = request.get_json(silent=True) or {}
        ok = USUARIOS.get(datos.get("usuario")) == datos.get("clave")
        if ok:
            return jsonify(ok=True), 200
        return jsonify(ok=False, error="Credenciales inválidas"), 401

    @app.get("/api/servicios")
    def servicios():
        return jsonify(SERVICIOS)

    @app.route("/api/clientes", methods=["GET", "POST"])
    def clientes():
        if request.method == "POST":
            datos = request.get_json(silent=True) or {}
            if not datos.get("nombre"):
                return jsonify(error="El nombre es obligatorio"), 400
            cliente = {"id": len(estado["clientes"]) + 1, "nombre": datos["nombre"]}
            estado["clientes"].append(cliente)
            return jsonify(cliente), 201
        return jsonify(estado["clientes"])

    @app.route("/api/reservas", methods=["GET", "POST"])
    def reservas():
        if request.method == "POST":
            datos = request.get_json(silent=True) or {}
            servicio = next((s for s in SERVICIOS if s["id"] == datos.get("servicio_id")), None)
            if not servicio or not datos.get("cliente") or not datos.get("fecha"):
                return jsonify(error="Datos incompletos"), 400
            if any(r["fecha"] == datos["fecha"] for r in estado["reservas"]):
                return jsonify(error="Horario no disponible"), 409
            total = calcular_total(servicio["precio"], datos.get("cupon"), activa(cfg, "descuentos"))
            reserva = {
                "id": len(estado["reservas"]) + 1,
                "cliente": datos["cliente"],
                "servicio": servicio["nombre"],
                "fecha": datos["fecha"],
                "total": total,
            }
            estado["reservas"].append(reserva)
            return jsonify(reserva), 201
        return jsonify(estado["reservas"])

    # ---------- Características opcionales (solo si la variante las activa) ----------
    if activa(cfg, "reportes"):
        @app.get("/api/reportes")
        def reportes():
            total = sum(r["total"] for r in estado["reservas"])
            return jsonify(reservas=len(estado["reservas"]), ingresos=round(total, 2))

    if activa(cfg, "exportacion"):
        @app.get("/api/reportes/exportar")
        def exportar():
            salida = io.StringIO()
            w = csv.writer(salida)
            w.writerow(["id", "cliente", "servicio", "fecha", "total"])
            for r in estado["reservas"]:
                w.writerow([r["id"], r["cliente"], r["servicio"], r["fecha"], r["total"]])
            return Response(salida.getvalue(), mimetype="text/csv",
                            headers={"Content-Disposition": "attachment; filename=reservas.csv"})

    return app
