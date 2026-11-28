"""
Pruebas del inicio de sesión y de los permisos del personal.
Usan una base de datos temporal, así no tocan la base de datos del proyecto.
Ejecutar:  python -m unittest discover tests
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["BARBERTIME_DB"] = os.path.join(_TMP.name, "prueba.db")

import app as aplicacion  # noqa: E402


class PruebasLogin(unittest.TestCase):
    def setUp(self):
        aplicacion.app.config["TESTING"] = True
        self.cliente = aplicacion.app.test_client()

    def entrar(self, usuario, clave):
        return self.cliente.post("/login", data={"usuario": usuario, "clave": clave})

    def test_agenda_pide_iniciar_sesion(self):
        r = self.cliente.get("/agenda")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_clave_incorrecta(self):
        r = self.entrar("admin", "clave-equivocada")
        self.assertEqual(r.status_code, 400)
        self.assertIn("incorrectos", r.get_data(as_text=True))

    def test_usuario_vacio(self):
        self.assertEqual(self.entrar("", "").status_code, 400)

    def test_admin_ve_todos_los_barberos(self):
        self.assertEqual(self.entrar("admin", "admin123").status_code, 302)
        html = self.cliente.get("/agenda").get_data(as_text=True)
        self.assertEqual(html.count("avatar avatar-sm"), 3)

    def test_barbero_solo_ve_su_agenda(self):
        self.entrar("jose", "barbero123")
        html = self.cliente.get("/agenda").get_data(as_text=True)
        self.assertEqual(html.count("avatar avatar-sm"), 1)
        self.assertIn("José Ramírez", html)

    def test_cerrar_sesion(self):
        self.entrar("admin", "admin123")
        self.cliente.post("/logout")
        self.assertEqual(self.cliente.get("/agenda").status_code, 302)

    def test_no_redirige_a_otro_sitio(self):
        r = self.cliente.post("/login?siguiente=//sitio-malicioso.com",
                              data={"usuario": "admin", "clave": "admin123"})
        self.assertNotIn("sitio-malicioso", r.headers["Location"])

    def test_cita_ajena_no_se_puede_ver(self):
        self.assertEqual(self.cliente.get("/cita/1").status_code, 404)


if __name__ == "__main__":
    unittest.main()
