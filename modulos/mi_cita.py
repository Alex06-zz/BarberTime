"""
modulos/mi_cita.py
Consulta y cancelación de la cita por parte del cliente (página pública).

El cliente escribe su número de cita y el teléfono con el que reservó.
Si los dos coinciden, ve el detalle y, si la cita está pendiente y faltan al menos
2 horas, puede cancelarla. Al cancelar, el horario queda libre para otro cliente.
"""

from datetime import datetime, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for

import database as db

bp = Blueprint("mi_cita", __name__, url_prefix="/mi-cita")

MENU = [{"texto": "Mi cita", "endpoint": "mi_cita.buscar", "icono": "bi-search", "rol": "publico"}]

HORAS_MINIMAS_PARA_CANCELAR = 2


def normalizar_telefono(texto):
    """'7123-4567' o '71234567' -> '7123-4567' (como se guarda en la base de datos)."""
    digitos = "".join(ch for ch in (texto or "") if ch.isdigit())
    return f"{digitos[:4]}-{digitos[4:]}" if len(digitos) == 8 else None


def buscar_cita(numero, telefono):
    with db.conectar() as con:
        return con.execute(
            "SELECT c.*, b.nombre AS barbero, s.nombre AS servicio, s.precio, s.duracion_min "
            "FROM citas c JOIN barberos b ON b.id = c.barbero_id JOIN servicios s ON s.id = c.servicio_id "
            "WHERE c.id = ? AND c.cliente_telefono = ?", (numero, telefono)).fetchone()


def se_puede_cancelar(cita):
    if cita["estado"] != "Pendiente":
        return False
    inicio = datetime.fromisoformat(f"{cita['fecha']} {cita['hora_inicio']}")
    return inicio - datetime.now() >= timedelta(hours=HORAS_MINIMAS_PARA_CANCELAR)


@bp.route("/", methods=["GET", "POST"])
def buscar():
    numero = (request.form.get("numero") or "").strip().lstrip("#")
    telefono_texto = (request.form.get("telefono") or "").strip()
    cita = None
    if request.method == "POST":
        telefono = normalizar_telefono(telefono_texto)
        if not numero.isdigit():
            flash("Escribe el número de tu cita (aparece en la confirmación, por ejemplo 15).", "danger")
        elif telefono is None:
            flash("El teléfono debe tener 8 dígitos, por ejemplo 7123-4567.", "danger")
        else:
            cita = buscar_cita(int(numero), telefono)
            if cita is None:
                # No se dice cuál dato está mal, para no dar pistas a otras personas.
                flash("No encontramos una cita con ese número y teléfono.", "warning")
    return render_template("mi_cita.html", cita=cita, numero=numero, telefono=telefono_texto,
                           puede_cancelar=bool(cita) and se_puede_cancelar(cita),
                           horas_minimas=HORAS_MINIMAS_PARA_CANCELAR)


@bp.route("/cancelar", methods=["POST"])
def cancelar():
    numero = (request.form.get("numero") or "").strip()
    telefono = normalizar_telefono(request.form.get("telefono"))
    cita = buscar_cita(int(numero), telefono) if numero.isdigit() and telefono else None
    if cita is None:
        flash("No encontramos esa cita.", "warning")
    elif not se_puede_cancelar(cita):
        flash(f"Esta cita ya no se puede cancelar en línea (debe estar pendiente y faltar al menos "
              f"{HORAS_MINIMAS_PARA_CANCELAR} horas). Comunícate con la barbería.", "warning")
    else:
        with db.conectar() as con:
            con.execute("UPDATE citas SET estado = 'Cancelada' WHERE id = ? AND estado = 'Pendiente'", (cita["id"],))
        flash(f"Tu cita #{cita['id']} fue cancelada. ¡Esperamos verte pronto!", "success")
    return redirect(url_for("mi_cita.buscar"))
