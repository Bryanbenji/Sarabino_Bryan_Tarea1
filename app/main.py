"""Aplicación didáctica: portal sencillo de pedidos, sin dependencias externas."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


def estado_por_tiempo(milisegundos):
    """Decide si el tiempo de respuesta es aceptable para este ejemplo."""
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")
    return "saludable" if milisegundos <= 500 else "revisar"


class Manejador(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/salud", "/pedidos/limite"):
            self.send_error(404, "Ruta no encontrada")
            return
        mantenimiento = (
            self.path == "/salud"
            and os.getenv("MAINTENANCE_MODE", "false").strip().lower() == "true"
        )
        estado = "mantenimiento" if mantenimiento else "activo"
        version = os.getenv("APP_VERSION", "1.0")
        respuesta = {"aplicacion": "portal-pedidos", "estado": estado, "version": version}
        if self.path == "/pedidos/limite":
            predeterminado = {"1.0": 10, "2.0": 20}[version]
            respuesta["limite"] = int(os.getenv("LIMITE_PEDIDOS", predeterminado))
        datos = json.dumps(respuesta).encode("utf-8")
        self.send_response(503 if mantenimiento else 200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    print(f"Portal de ejemplo disponible en http://localhost:{puerto}")
    HTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()
