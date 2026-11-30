"""
datos_demo.py
Vuelve a crear barbertime.db (la base de datos del repositorio) con los datos iniciales
y citas de demostración de las últimas 3 semanas y los próximos días, para poder
probar la agenda y los reportes.

Ejecutar:  python datos_demo.py              (toma como referencia el día de hoy)
           python datos_demo.py 2026-12-01   (toma como referencia otra fecha, por ejemplo la de la feria)
(Después borra la carpeta instance/ para que la aplicación use la base nueva.)
"""

import os
import random
from datetime import date, timedelta

import database as db
from logica_horarios import horarios_disponibles, hora_fin

NOMBRES = ["Juan Pérez", "Carlos Romero", "Luis Martínez", "José Hernández", "Mario Rivas",
           "Kevin Flores", "Daniel Argueta", "Óscar Portillo", "Andrés Chávez", "Ricardo Ayala",
           "Fernando Reyes", "Eduardo Guevara", "Diego Sorto", "Jonathan Cruz", "Bryan Mejía",
           "Alejandro Fuentes", "Samuel Villalta", "Josué Benítez", "Héctor Ramos", "Marvin Lazo"]


def generar(dias_atras=24, dias_adelante=6, semilla=2026, referencia=None):
    aleatorio = random.Random(semilla)
    if os.path.exists(db.RUTA_BD_BASE):
        os.remove(db.RUTA_BD_BASE)

    db.RUTA_BD = db.RUTA_BD_BASE   # se trabaja directamente sobre la base del repositorio
    db.inicializar()

    total = 0
    hoy = referencia or date.today()   # las citas anteriores a este día quedan atendidas o canceladas
    with db.conectar() as con:
        servicios = con.execute("SELECT id, duracion_min FROM servicios").fetchall()
        barberos = [b["id"] for b in con.execute("SELECT id FROM barberos")]
        for desfase in range(-dias_atras, dias_adelante + 1):
            dia = hoy + timedelta(days=desfase)
            if dia.weekday() == 6:     # domingo cerrado
                continue
            for barbero_id in barberos:
                for _ in range(aleatorio.randint(3, 7)):
                    servicio = aleatorio.choice(servicios)
                    ocupadas = db.citas_ocupadas(con, barbero_id, dia.isoformat())
                    # Para días pasados se usa la medianoche como "ahora" para que haya horas disponibles.
                    libres = horarios_disponibles(dia, servicio["duracion_min"], ocupadas,
                                                  ahora=_medianoche(min(dia, hoy)))
                    if not libres:
                        break
                    hora = aleatorio.choice(libres)
                    if desfase < 0:
                        estado = "Cancelada" if aleatorio.random() < 0.12 else "Atendida"
                    else:
                        estado = "Pendiente"
                    telefono = f"{aleatorio.choice('67')}{aleatorio.randint(0, 999):03d}-{aleatorio.randint(0, 9999):04d}"
                    con.execute(
                        "INSERT INTO citas (cliente_nombre, cliente_telefono, barbero_id, servicio_id, fecha, "
                        "hora_inicio, hora_fin, estado, creada_en) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (aleatorio.choice(NOMBRES), telefono, barbero_id, servicio["id"], dia.isoformat(),
                         hora, hora_fin(hora, servicio["duracion_min"]), estado,
                         f"{(dia - timedelta(days=aleatorio.randint(0, 3))).isoformat()} 08:00:00"),
                    )
                    total += 1
    print(f"Base de datos creada: {db.RUTA_BD_BASE} ({total} citas de demostración)")


def _medianoche(dia):
    from datetime import datetime
    return datetime(dia.year, dia.month, dia.day, 0, 0)


if __name__ == "__main__":
    import sys
    generar(referencia=date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None)
