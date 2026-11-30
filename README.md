<p align="center">
  <img src="static/img/logo.png" alt="Logo de BarberTime" width="420">
</p>

# 💈 BarberTime: sistema de reservas para barberías

**Universidad Gerardo Barrios**, Programación Computacional III, Tercer Cómputo (Laboratorio 2: segundo avance del proyecto)

**Docente:** Ing. Willian Alexis Montes Girón

Facultad de Ciencia y Tecnología, Ingeniería en Sistemas y Redes Informáticas

## Integrantes

| Nombre | Carnet |
|--------|--------|
| William Alexander Valencia Rosa | SMSS2535235 |
| Abner Lemuel Pérez Medrano | SMSS136525 |
| Velinda Lisseth Guevara Guevara | SMSS039325 |
| Mariela Elizabeth Perez Hernández | SMSS233823 |
| Fernando José Castro Méndez | SMSS024725 |

## Descripción

En muchas barberías de San Miguel las citas se manejan por mensajes de WhatsApp, llamadas o
"por orden de llegada". Eso provoca esperas largas, dos clientes citados a la misma hora,
clientes que no llegan y ningún registro ordenado de la agenda ni de los ingresos.

**BarberTime** es una aplicación web en Python (Flask + SQLite) que permite al cliente **reservar su
cita en línea eligiendo el servicio, el barbero y un horario libre**, consultar o cancelar su cita, y
al personal de la barbería **gestionar la agenda, los barberos, los servicios y ver reportes de
ingresos**. El sistema calcula los horarios disponibles según la duración de cada servicio y el
horario de atención, y **no permite choques de horario**.

## Funcionalidades

| Módulo | Quién lo usa | Qué hace |
|--------|--------------|----------|
| Reservar cita | Cliente | Reserva en 4 pasos (servicio → barbero → fecha y hora → datos). Solo muestra horarios libres y valida todos los datos |
| Mi cita | Cliente | Consulta la cita con su número y teléfono, y la cancela si faltan al menos 2 horas |
| Inicio de sesión | Personal | Acceso con usuario y contraseña cifrada; permisos por rol (administrador o barbero) |
| Agenda del día | Personal | Citas del día por barbero, totales e ingreso estimado; marcar como atendida o cancelar. Cada barbero ve solo su agenda |
| Administración | Administrador | Agregar, editar y activar/desactivar barberos; agregar y editar servicios con su duración y precio |
| Reportes | Administrador | Ingresos, citas atendidas, ticket promedio y % de cancelaciones en un rango de fechas, con gráficas |
| Recordatorios | Personal | Lista las citas pendientes de un día y genera el enlace de WhatsApp con el mensaje de recordatorio listo para enviar al cliente |

Horario de atención: lunes a viernes de 8:00 a 18:00 y sábado de 8:00 a 16:00 (domingo cerrado).

## Librerías y versiones

| Librería | Versión | Para qué se usa |
|----------|---------|-----------------|
| Python | 3.12 o superior (probado con 3.14) | Lenguaje del proyecto |
| Flask | 3.1.3 | Framework web: rutas, plantillas, sesiones y módulos (Blueprints) |
| Werkzeug | 3.1.x (se instala con Flask) | Cifrado de contraseñas (hash) y servidor de desarrollo |
| Jinja2 | 3.1.x (se instala con Flask) | Plantillas HTML |
| SQLite | 3 (incluido en Python, módulo `sqlite3`) | Base de datos |
| unittest | incluido en Python | Pruebas automáticas |
| Bootstrap | 5.3.3 (incluido en `static/vendor`) | Diseño responsivo de la interfaz |
| Bootstrap Icons | 1.11.3 (incluido en `static/vendor`) | Íconos |
| Chart.js | 4.4.1 (incluido en `static/vendor`) | Gráficas de los reportes |

Las librerías de Python están en `requirements.txt`. Bootstrap, Bootstrap Icons y Chart.js están
incluidas en `static/vendor/`, así que **la aplicación funciona sin conexión a internet**.

## Instalación

1. Instalar **Python 3.12 o superior** desde <https://www.python.org/downloads/>
   (en Windows, marcar la casilla **"Add python.exe to PATH"**).
2. Descargar el proyecto:
   ```bash
   git clone https://github.com/Alex06-zz/BarberTime.git
   cd BarberTime
   ```
3. Crear y activar el entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # Linux / Mac
   ```
4. Instalar las librerías:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecutar la aplicación y abrir <http://127.0.0.1:5000> en el navegador:
   ```bash
   python app.py
   ```
6. (Opcional) **Modo red**, para abrir la app desde un celular conectado al mismo WiFi:
   ```bash
   python app.py --red
   ```
   La terminal muestra la dirección para el celular (por ejemplo `http://192.168.0.10:5000`).
   Si Windows pregunta, permitir el acceso de Python a la red.
7. (Opcional) Ejecutar las pruebas automáticas:
   ```bash
   python -m unittest discover tests
   ```

### Usuarios de prueba

| Rol | Usuario | Contraseña |
|-----|---------|------------|
| Administrador | `admin` | `admin123` |
| Barbero | `carlos`, `jose` o `luis` | `barbero123` |

### Base de datos

`barbertime.db` es la base de datos SQLite del proyecto: trae 3 barberos, 6 servicios, los usuarios
de prueba y citas de demostración de noviembre y diciembre de 2026. Al ejecutar la aplicación se trabaja sobre una
copia en `instance/barbertime.db`, así las pruebas no modifican la base del repositorio.
Para empezar de nuevo, basta con borrar la carpeta `instance`.

## Cómo reservar una cita

1. Entrar a la página principal de BarberTime.
2. Elegir el servicio (corte, corte + barba, arreglo de barba, etc.); se muestra su precio y duración.
3. Elegir el barbero que lo atenderá.
4. Seleccionar la fecha: el sistema muestra solo las horas libres de ese barbero.
5. Tocar la hora deseada y escribir nombre completo y teléfono (WhatsApp).
6. Presionar "Confirmar cita". Aparece la confirmación con el número de cita.

## Estructura del repositorio

| Archivo / carpeta | Descripción |
|-------------------|-------------|
| `app.py` | Aplicación principal: reservas, agenda, API de horarios y carga automática de módulos |
| `logica_horarios.py` | Lógica central: horarios disponibles y validación de reservas |
| `database.py` | Conexión a SQLite, tablas y datos iniciales |
| `modulos/` | Módulos del sistema (Blueprints): `auth.py`, `admin.py`, `reportes.py`, `mi_cita.py`, `recordatorios.py` |
| `templates/` | Páginas HTML (Jinja2 + Bootstrap 5) |
| `static/` | Estilos, script de reserva, logo, ícono y librerías locales (`vendor/`) |
| `tests/` | Pruebas automáticas de horarios, validaciones e inicio de sesión |
| `barbertime.db` | Base de datos del proyecto |
| `datos_demo.py` | Vuelve a generar `barbertime.db` con datos de demostración |
| `cambiar_contrasena.py` | Cambia la contraseña de un usuario del personal (por ejemplo, al publicar la app) |
| `Documento_Avance1_BarberTime.pdf` | Documento del primer avance |
| `Documento_Avance2_BarberTime.pdf` | Documento del segundo avance |
| `requirements.txt` | Librerías de Python necesarias |
