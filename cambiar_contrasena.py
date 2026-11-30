"""
cambiar_contrasena.py
Cambia la contraseña de un usuario del personal (por ejemplo, al publicar la app en un servidor).
La contraseña se pide sin mostrarse en pantalla y se guarda cifrada.

Ejecutar:  python cambiar_contrasena.py admin
"""

import getpass
import sys

from werkzeug.security import generate_password_hash

import database as db


def cambiar(usuario, nueva):
    if len(nueva) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    db.inicializar()
    with db.conectar() as con:
        cambios = con.execute("UPDATE usuarios SET password_hash = ? WHERE usuario = ?",
                              (generate_password_hash(nueva), usuario.lower())).rowcount
    if cambios == 0:
        raise ValueError(f"No existe el usuario «{usuario}».")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python cambiar_contrasena.py <usuario>")
        sys.exit(1)
    usuario = sys.argv[1]
    nueva = getpass.getpass(f"Nueva contraseña para {usuario}: ")
    if nueva != getpass.getpass("Repite la contraseña: "):
        print("Las contraseñas no coinciden.")
        sys.exit(1)
    try:
        cambiar(usuario, nueva)
    except ValueError as error:
        print(error)
        sys.exit(1)
    print(f"Contraseña de {usuario} actualizada.")
