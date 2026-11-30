"""
modulos/recordatorios.py
Recordatorios de cita por WhatsApp (para el personal con sesión iniciada).

Muestra las citas pendientes de un día (por defecto, mañana) y para cada una arma un
enlace de WhatsApp (https://wa.me/503XXXXXXXX?text=...) con el mensaje ya escrito.
Al tocarlo se abre WhatsApp Web o la aplicación con el chat del cliente listo para enviar.
No necesita ninguna cuenta ni servicio pagado.
"""

from datetime import date, timedelta
from urllib.parse import quote

from flask import Blueprint, flash, g, render_template, request

import database as db
from modulos.auth import es_admin, login_requerido

bp = Blueprint("recordatorios", __name__, url_prefix="/recordatorios")

MENU = [{"texto": "Recordatorios", "endpoint": "recordatorios.inicio", "icono": "bi-whatsapp", "rol": "personal"}]

CODIGO_PAIS = "503"   # El Salvador
NOMBRE_BARBERIA = "BarberTime"


def armar_mensaje(cita):
    """Texto del recordatorio que recibirá el cliente."""
    primer_nombre = cita["cliente_nombre"].split()[0]
    d = date.fromisoformat(cita["fecha"])
    return (f"¡Hola {primer_nombre}! 👋 Te recordamos tu cita en {NOMBRE_BARBERIA}:\n"
            f"✂️ {cita['servicio']} con {cita['barbero']}\n"
            f"📅 {d.strftime('%d/%m/%Y')} a las {cita['hora_inicio']}\n"
            f"N.º de cita: {cita['id']}\n"
            f"Si no puedes asistir, puedes cancelarla en la sección «Mi cita» o respondiendo este mensaje. ¡Te esperamos!")


def enlace_whatsapp(telefono, mensaje):
    """Arma el enlace wa.me con el número en formato internacional y el mensaje codificado para URL."""
    digitos = "".join(ch for ch in telefono if ch.isdigit())
    return f"https://wa.me/{CODIGO_PAIS}{digitos}?text={quote(mensaje)}"


@bp.route("/")
@login_requerido
def inicio():
    manana = date.today() + timedelta(days=1)
    try:
        fecha = date.fromisoformat(request.args.get("fecha") or manana.isoformat())
    except ValueError:
        flash("Fecha no válida; se muestran las citas de mañana.", "warning")
        fecha = manana

    consulta = ("SELECT c.*, b.nombre AS barbero, s.nombre AS servicio FROM citas c "
                "JOIN barberos b ON b.id = c.barbero_id JOIN servicios s ON s.id = c.servicio_id "
                "WHERE c.fecha = ? AND c.estado = 'Pendiente'")
    parametros = [fecha.isoformat()]
    if not es_admin():                      # cada barbero ve solo sus clientes
        consulta += " AND c.barbero_id = ?"
        parametros.append(g.usuario["barbero_id"])
    with db.conectar() as con:
        citas = con.execute(consulta + " ORDER BY c.hora_inicio", parametros).fetchall()

    recordatorios = [{"cita": c, "mensaje": armar_mensaje(c),
                      "enlace": enlace_whatsapp(c["cliente_telefono"], armar_mensaje(c))} for c in citas]
    return render_template("recordatorios.html", fecha=fecha.isoformat(), recordatorios=recordatorios)
