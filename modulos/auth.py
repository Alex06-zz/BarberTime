"""
modulos/auth.py
Inicio de sesión para el personal de la barbería (administrador y barberos).

- Las contraseñas se guardan cifradas (hash) con Werkzeug, nunca en texto plano.
- La sesión de Flask recuerda quién inició sesión.
- Los decoradores login_requerido y solo_admin protegen las páginas internas.
"""

from functools import wraps

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

import database as db

bp = Blueprint("auth", __name__)

MENU = []  # los enlaces de iniciar / cerrar sesión ya están en base.html

ROLES = {"admin": "Administrador", "barbero": "Barbero"}


def cargar_usuario():
    """Se ejecuta antes de cada petición: deja en g.usuario al usuario con sesión iniciada (o None)."""
    g.usuario = None
    usuario_id = session.get("usuario_id")
    if usuario_id is not None:
        with db.conectar() as con:
            g.usuario = con.execute(
                "SELECT id, usuario, nombre, rol, barbero_id FROM usuarios WHERE id = ? AND activo = 1",
                (usuario_id,)).fetchone()
        if g.usuario is None:  # el usuario fue desactivado o borrado
            session.clear()


def login_requerido(vista):
    """Decorador: la página solo se puede ver con sesión iniciada."""
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if g.get("usuario") is None:
            flash("Inicia sesión para entrar a esa página.", "warning")
            return redirect(url_for("auth.login", siguiente=request.path))
        return vista(*args, **kwargs)
    return envoltura


def solo_admin(vista):
    """Decorador: la página solo la puede ver el administrador."""
    @wraps(vista)
    @login_requerido
    def envoltura(*args, **kwargs):
        if g.usuario["rol"] != "admin":
            flash("Esa página es solo para el administrador.", "danger")
            return redirect(url_for("agenda"))
        return vista(*args, **kwargs)
    return envoltura


def es_admin():
    return g.get("usuario") is not None and g.usuario["rol"] == "admin"


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.get("usuario") is not None:
        return redirect(url_for("agenda"))

    usuario = ""
    if request.method == "POST":
        usuario = (request.form.get("usuario") or "").strip().lower()
        clave = request.form.get("clave") or ""
        if not usuario or not clave:
            flash("Escribe tu usuario y tu contraseña.", "danger")
        else:
            with db.conectar() as con:
                fila = con.execute("SELECT * FROM usuarios WHERE usuario = ? AND activo = 1",
                                   (usuario,)).fetchone()
            # Mismo mensaje si falla el usuario o la contraseña, para no dar pistas.
            if fila is None or not check_password_hash(fila["password_hash"], clave):
                flash("Usuario o contraseña incorrectos.", "danger")
            else:
                session.clear()
                session["usuario_id"] = fila["id"]
                flash(f"Bienvenido, {fila['nombre']}.", "success")
                siguiente = request.args.get("siguiente") or ""
                # Solo se permite volver a una ruta interna (evita redirecciones a otros sitios).
                if not siguiente.startswith("/") or siguiente.startswith("//"):
                    siguiente = url_for("agenda")
                return redirect(siguiente)
    return render_template("login.html", usuario=usuario), (400 if request.method == "POST" else 200)


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Cerraste sesión.", "success")
    return redirect(url_for("inicio"))
