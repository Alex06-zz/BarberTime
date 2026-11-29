"""
modulos/admin.py
Administración de la barbería (solo el administrador):
- Barberos: ver la lista, agregar, editar y activar/desactivar.
- Servicios: ver la lista, agregar y editar nombre, descripción, duración y precio.

Un barbero desactivado ya no aparece para reservar, pero sus citas anteriores se conservan.
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

import database as db
from modulos.auth import solo_admin

bp = Blueprint("admin", __name__, url_prefix="/admin")

MENU = [{"texto": "Administración", "endpoint": "admin.panel", "icono": "bi-gear", "rol": "admin"}]

DURACIONES = [30, 60, 90, 120]   # en minutos, múltiplos del intervalo de la agenda


def validar_barbero(nombre, especialidad):
    errores = []
    if len(nombre) < 3 or len(nombre) > 60:
        errores.append("El nombre del barbero debe tener entre 3 y 60 caracteres.")
    if len(especialidad) > 80:
        errores.append("La especialidad no puede pasar de 80 caracteres.")
    return errores


def validar_servicio(nombre, descripcion, duracion, precio):
    errores = []
    if len(nombre) < 3 or len(nombre) > 60:
        errores.append("El nombre del servicio debe tener entre 3 y 60 caracteres.")
    if len(descripcion) > 120:
        errores.append("La descripción no puede pasar de 120 caracteres.")
    try:
        if int(duracion) not in DURACIONES:
            errores.append("Elige una duración de la lista.")
    except ValueError:
        errores.append("La duración no es válida.")
    try:
        valor = float(precio)
        if valor <= 0 or valor > 200:
            errores.append("El precio debe ser mayor que $0 y menor que $200.")
    except ValueError:
        errores.append("El precio debe ser un número, por ejemplo 6.50")
    return errores


@bp.route("/")
@solo_admin
def panel():
    with db.conectar() as con:
        barberos = con.execute(
            "SELECT b.*, (SELECT COUNT(*) FROM citas c WHERE c.barbero_id = b.id) AS total_citas "
            "FROM barberos b ORDER BY b.activo DESC, b.nombre").fetchall()
        servicios = con.execute("SELECT * FROM servicios ORDER BY nombre").fetchall()
    return render_template("admin_panel.html", barberos=barberos, servicios=servicios, duraciones=DURACIONES)


# ---------------------------------------------------------------- barberos
@bp.route("/barberos/nuevo", methods=["POST"])
@solo_admin
def nuevo_barbero():
    nombre = " ".join((request.form.get("nombre") or "").split())
    especialidad = (request.form.get("especialidad") or "").strip()
    errores = validar_barbero(nombre, especialidad)
    if errores:
        for e in errores:
            flash(e, "danger")
    else:
        with db.conectar() as con:
            con.execute("INSERT INTO barberos (nombre, especialidad) VALUES (?, ?)", (nombre, especialidad))
        flash(f"Barbero {nombre} agregado.", "success")
    return redirect(url_for("admin.panel"))


@bp.route("/barberos/<int:barbero_id>/editar", methods=["POST"])
@solo_admin
def editar_barbero(barbero_id):
    nombre = " ".join((request.form.get("nombre") or "").split())
    especialidad = (request.form.get("especialidad") or "").strip()
    errores = validar_barbero(nombre, especialidad)
    if errores:
        for e in errores:
            flash(e, "danger")
        return redirect(url_for("admin.panel"))
    with db.conectar() as con:
        cambios = con.execute("UPDATE barberos SET nombre = ?, especialidad = ? WHERE id = ?",
                              (nombre, especialidad, barbero_id)).rowcount
    if cambios == 0:
        abort(404)
    flash("Datos del barbero actualizados.", "success")
    return redirect(url_for("admin.panel"))


@bp.route("/barberos/<int:barbero_id>/activo", methods=["POST"])
@solo_admin
def cambiar_activo(barbero_id):
    with db.conectar() as con:
        barbero = con.execute("SELECT * FROM barberos WHERE id = ?", (barbero_id,)).fetchone()
        if barbero is None:
            abort(404)
        activos = con.execute("SELECT COUNT(*) FROM barberos WHERE activo = 1").fetchone()[0]
        if barbero["activo"] and activos == 1:
            flash("Debe quedar al menos un barbero activo.", "warning")
            return redirect(url_for("admin.panel"))
        con.execute("UPDATE barberos SET activo = ? WHERE id = ?", (0 if barbero["activo"] else 1, barbero_id))
    estado = "desactivado" if barbero["activo"] else "activado"
    flash(f"{barbero['nombre']} fue {estado}.", "success")
    return redirect(url_for("admin.panel"))


# ---------------------------------------------------------------- servicios
def _datos_servicio():
    return (" ".join((request.form.get("nombre") or "").split()),
            (request.form.get("descripcion") or "").strip(),
            (request.form.get("duracion") or "").strip(),
            (request.form.get("precio") or "").strip().replace("$", ""))


@bp.route("/servicios/nuevo", methods=["POST"])
@solo_admin
def nuevo_servicio():
    nombre, descripcion, duracion, precio = _datos_servicio()
    errores = validar_servicio(nombre, descripcion, duracion, precio)
    if errores:
        for e in errores:
            flash(e, "danger")
    else:
        with db.conectar() as con:
            con.execute("INSERT INTO servicios (nombre, descripcion, duracion_min, precio) VALUES (?, ?, ?, ?)",
                        (nombre, descripcion, int(duracion), round(float(precio), 2)))
        flash(f"Servicio {nombre} agregado.", "success")
    return redirect(url_for("admin.panel"))


@bp.route("/servicios/<int:servicio_id>/editar", methods=["POST"])
@solo_admin
def editar_servicio(servicio_id):
    nombre, descripcion, duracion, precio = _datos_servicio()
    errores = validar_servicio(nombre, descripcion, duracion, precio)
    if errores:
        for e in errores:
            flash(e, "danger")
        return redirect(url_for("admin.panel"))
    with db.conectar() as con:
        cambios = con.execute(
            "UPDATE servicios SET nombre = ?, descripcion = ?, duracion_min = ?, precio = ? WHERE id = ?",
            (nombre, descripcion, int(duracion), round(float(precio), 2), servicio_id)).rowcount
    if cambios == 0:
        abort(404)
    flash("Servicio actualizado. Las citas ya reservadas conservan su horario.", "success")
    return redirect(url_for("admin.panel"))
