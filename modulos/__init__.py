"""
modulos
Cada archivo de esta carpeta es un módulo del sistema (un Blueprint de Flask):
inicio de sesión, administración, reportes, etc.

Para que app.py lo cargue solo, cada módulo debe definir:
    bp   = Blueprint("nombre", __name__, url_prefix="/ruta")
    MENU = [{"texto": "...", "endpoint": "nombre.funcion", "icono": "bi-...", "rol": "admin"}]

"rol" puede ser:
    "publico" -> el enlace lo ve cualquier persona
    "personal" -> lo ven el administrador y los barberos con sesión iniciada
    "admin"   -> solo lo ve el administrador
"""
