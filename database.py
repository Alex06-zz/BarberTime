"""
database.py
Conexión a SQLite, creación de tablas y datos iniciales (barberos, servicios y usuarios).

- barbertime.db (en la raíz del repositorio) es la base de datos del proyecto con los
  datos iniciales y de demostración.
- Al ejecutar la aplicación se trabaja sobre una copia en instance/barbertime.db
  (carpeta "instance", convención de Flask), para que las pruebas de cada integrante
  no modifiquen la base de datos del repositorio.
"""

import os
import shutil
import sqlite3

from werkzeug.security import generate_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_BD_BASE = os.path.join(BASE, "barbertime.db")
# La variable de entorno BARBERTIME_DB permite usar otra base (por ejemplo, en las pruebas).
RUTA_BD = os.environ.get("BARBERTIME_DB") or os.path.join(BASE, "instance", "barbertime.db")

ESQUEMA = """
CREATE TABLE IF NOT EXISTS barberos (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre  TEXT    NOT NULL,
    especialidad TEXT,
    activo  INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS servicios (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT    NOT NULL,
    descripcion  TEXT,
    duracion_min INTEGER NOT NULL CHECK (duracion_min > 0),
    precio       REAL    NOT NULL CHECK (precio >= 0)
);

CREATE TABLE IF NOT EXISTS citas (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_nombre   TEXT    NOT NULL,
    cliente_telefono TEXT    NOT NULL,
    barbero_id       INTEGER NOT NULL REFERENCES barberos(id),
    servicio_id      INTEGER NOT NULL REFERENCES servicios(id),
    fecha            TEXT    NOT NULL,   -- AAAA-MM-DD
    hora_inicio      TEXT    NOT NULL,   -- HH:MM
    hora_fin         TEXT    NOT NULL,   -- HH:MM
    estado           TEXT    NOT NULL DEFAULT 'Pendiente'
                     CHECK (estado IN ('Pendiente', 'Atendida', 'Cancelada')),
    creada_en        TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_citas_barbero_fecha ON citas (barbero_id, fecha);

CREATE TABLE IF NOT EXISTS usuarios (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario       TEXT    NOT NULL UNIQUE,
    nombre        TEXT    NOT NULL,
    password_hash TEXT    NOT NULL,
    rol           TEXT    NOT NULL CHECK (rol IN ('admin', 'barbero')),
    barbero_id    INTEGER REFERENCES barberos(id),   -- solo para el rol barbero
    activo        INTEGER NOT NULL DEFAULT 1
);
"""

BARBEROS_INICIALES = [
    ("Carlos Méndez", "Fades y cortes modernos"),
    ("José Ramírez", "Barba y afeitado clásico"),
    ("Luis Hernández", "Cortes infantiles y clásicos"),
]

SERVICIOS_INICIALES = [
    ("Corte de cabello", "Corte clásico o moderno con máquina y tijera", 30, 5.00),
    ("Corte + barba", "Corte completo y arreglo de barba", 60, 8.00),
    ("Arreglo de barba", "Perfilado y arreglo de barba con navaja", 30, 4.00),
    ("Corte infantil", "Corte para niños menores de 12 años", 30, 4.00),
    ("Diseño / líneas", "Corte con diseño o líneas personalizadas", 60, 7.00),
    ("Tinte o mechas", "Aplicación de tinte o mechas en el cabello", 60, 12.00),
]

# Usuarios de demostración: (usuario, nombre, contraseña, rol, barbero_id)
USUARIOS_INICIALES = [
    ("admin", "Administrador", "admin123", "admin", None),
    ("carlos", "Carlos Méndez", "barbero123", "barbero", 1),
    ("jose", "José Ramírez", "barbero123", "barbero", 2),
    ("luis", "Luis Hernández", "barbero123", "barbero", 3),
]


class Conexion(sqlite3.Connection):
    """Conexión que, al usarse con "with", guarda los cambios (o los deshace si hubo error)
    y además se cierra sola al terminar."""

    def __exit__(self, tipo, valor, traza):
        resultado = super().__exit__(tipo, valor, traza)
        self.close()
        return resultado


def conectar():
    os.makedirs(os.path.dirname(RUTA_BD), exist_ok=True)
    con = sqlite3.connect(RUTA_BD, factory=Conexion)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def inicializar():
    """Prepara la base de datos de trabajo: la copia desde barbertime.db si aún no existe,
    crea las tablas que falten y carga los datos iniciales si están vacías."""
    if not os.path.exists(RUTA_BD) and os.path.exists(RUTA_BD_BASE):
        os.makedirs(os.path.dirname(RUTA_BD), exist_ok=True)
        shutil.copyfile(RUTA_BD_BASE, RUTA_BD)
    with conectar() as con:
        con.executescript(ESQUEMA)
        if con.execute("SELECT COUNT(*) FROM barberos").fetchone()[0] == 0:
            con.executemany("INSERT INTO barberos (nombre, especialidad) VALUES (?, ?)", BARBEROS_INICIALES)
        if con.execute("SELECT COUNT(*) FROM servicios").fetchone()[0] == 0:
            con.executemany(
                "INSERT INTO servicios (nombre, descripcion, duracion_min, precio) VALUES (?, ?, ?, ?)",
                SERVICIOS_INICIALES,
            )
        if con.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
            con.executemany(
                "INSERT INTO usuarios (usuario, nombre, password_hash, rol, barbero_id) VALUES (?, ?, ?, ?, ?)",
                [(u, n, generate_password_hash(c), r, b) for u, n, c, r, b in USUARIOS_INICIALES],
            )


def citas_ocupadas(con, barbero_id, fecha):
    """Lista de (hora_inicio, hora_fin) de las citas activas del barbero en esa fecha."""
    filas = con.execute(
        "SELECT hora_inicio, hora_fin FROM citas "
        "WHERE barbero_id = ? AND fecha = ? AND estado != 'Cancelada' ORDER BY hora_inicio",
        (barbero_id, fecha),
    ).fetchall()
    return [(f["hora_inicio"], f["hora_fin"]) for f in filas]
