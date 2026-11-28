"""
modulos/reportes.py
Reportes de la barbería (solo el administrador): ingresos y citas en un rango de fechas.

- Indicadores: citas atendidas, ingresos, ticket promedio y porcentaje de cancelaciones.
- Gráficas (Chart.js): ingresos por día, ingresos por barbero y servicios más pedidos.

Los cálculos se hacen con consultas SQL (SUM, COUNT, GROUP BY) y los resultados se envían
a la página en formato JSON para dibujar las gráficas.
"""

from datetime import date, timedelta

from flask import Blueprint, flash, render_template, request

import database as db
from modulos.auth import solo_admin

bp = Blueprint("reportes", __name__, url_prefix="/reportes")

MENU = [{"texto": "Reportes", "endpoint": "reportes.inicio", "icono": "bi-bar-chart", "rol": "admin"}]

MAX_DIAS = 366


def leer_rango():
    """Lee las fechas del formulario. Por defecto: los últimos 14 días hasta hoy."""
    hoy = date.today()
    try:
        hasta = date.fromisoformat(request.args.get("hasta") or hoy.isoformat())
        desde = date.fromisoformat(request.args.get("desde") or (hasta - timedelta(days=13)).isoformat())
    except ValueError:
        flash("Las fechas no son válidas; se muestran los últimos 14 días.", "warning")
        hasta, desde = hoy, hoy - timedelta(days=13)
    if desde > hasta:
        flash("La fecha inicial era mayor que la final; se intercambiaron.", "warning")
        desde, hasta = hasta, desde
    if (hasta - desde).days >= MAX_DIAS:
        flash("El rango máximo es de un año; se ajustó la fecha inicial.", "warning")
        desde = hasta - timedelta(days=MAX_DIAS - 1)
    return desde, hasta


@bp.route("/")
@solo_admin
def inicio():
    desde, hasta = leer_rango()
    rango = (desde.isoformat(), hasta.isoformat())

    with db.conectar() as con:
        totales = con.execute(
            "SELECT COUNT(*) AS total, "
            "       SUM(c.estado = 'Atendida') AS atendidas, "
            "       SUM(c.estado = 'Cancelada') AS canceladas, "
            "       COALESCE(SUM(CASE WHEN c.estado = 'Atendida' THEN s.precio END), 0) AS ingresos "
            "FROM citas c JOIN servicios s ON s.id = c.servicio_id "
            "WHERE c.fecha BETWEEN ? AND ?", rango).fetchone()

        por_dia = con.execute(
            "SELECT c.fecha, SUM(s.precio) AS ingresos, COUNT(*) AS citas "
            "FROM citas c JOIN servicios s ON s.id = c.servicio_id "
            "WHERE c.estado = 'Atendida' AND c.fecha BETWEEN ? AND ? "
            "GROUP BY c.fecha ORDER BY c.fecha", rango).fetchall()

        por_barbero = con.execute(
            "SELECT b.nombre, COUNT(*) AS citas, SUM(s.precio) AS ingresos "
            "FROM citas c JOIN servicios s ON s.id = c.servicio_id JOIN barberos b ON b.id = c.barbero_id "
            "WHERE c.estado = 'Atendida' AND c.fecha BETWEEN ? AND ? "
            "GROUP BY b.id ORDER BY ingresos DESC", rango).fetchall()

        por_servicio = con.execute(
            "SELECT s.nombre, COUNT(*) AS veces, SUM(s.precio) AS ingresos "
            "FROM citas c JOIN servicios s ON s.id = c.servicio_id "
            "WHERE c.estado = 'Atendida' AND c.fecha BETWEEN ? AND ? "
            "GROUP BY s.id ORDER BY veces DESC", rango).fetchall()

    total = totales["total"] or 0
    atendidas = totales["atendidas"] or 0
    ingresos = totales["ingresos"] or 0
    indicadores = {
        "atendidas": atendidas,
        "ingresos": ingresos,
        "ticket": ingresos / atendidas if atendidas else 0,
        "cancelacion": (totales["canceladas"] or 0) * 100 / total if total else 0,
    }

    # Todos los días del rango, aunque no tengan citas (para que la gráfica no salte días).
    ingresos_dia = {f["fecha"]: f["ingresos"] for f in por_dia}
    dias = [desde + timedelta(days=i) for i in range((hasta - desde).days + 1)]
    graficas = {
        "dias": [d.strftime("%d/%m") for d in dias],
        "ingresos_dia": [round(ingresos_dia.get(d.isoformat(), 0), 2) for d in dias],
        "barberos": [f["nombre"] for f in por_barbero],
        "ingresos_barbero": [round(f["ingresos"], 2) for f in por_barbero],
        "servicios": [f["nombre"] for f in por_servicio],
        "veces_servicio": [f["veces"] for f in por_servicio],
    }
    return render_template("reportes.html", desde=desde.isoformat(), hasta=hasta.isoformat(),
                           indicadores=indicadores, graficas=graficas,
                           por_barbero=por_barbero, por_servicio=por_servicio)
