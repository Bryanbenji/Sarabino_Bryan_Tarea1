import json
import os
import unittest
from http.client import HTTPConnection
from http.server import HTTPServer
from threading import Thread
from unittest.mock import patch

from app.main import Manejador


class PruebasSalud(unittest.TestCase):
    def comprobar_salud(self, valor, codigo, estado):
        with patch.dict(os.environ):
            if valor is None:
                os.environ.pop("MAINTENANCE_MODE", None)
            else:
                os.environ["MAINTENANCE_MODE"] = valor

            with HTTPServer(("127.0.0.1", 0), Manejador) as servidor:
                servidor.timeout = 3
                hilo = Thread(target=servidor.handle_request)
                hilo.start()
                cliente = HTTPConnection(*servidor.server_address, timeout=3)
                try:
                    cliente.request("GET", "/salud")
                    respuesta = cliente.getresponse()
                    self.assertEqual(respuesta.status, codigo)
                    self.assertEqual(json.load(respuesta)["estado"], estado)
                finally:
                    cliente.close()
                    hilo.join()

    def test_sin_variable(self):
        self.comprobar_salud(None, 200, "activo")

    def test_desactivado(self):
        self.comprobar_salud("false", 200, "activo")

    def test_activado(self):
        self.comprobar_salud("true", 503, "mantenimiento")
