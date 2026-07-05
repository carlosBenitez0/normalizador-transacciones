import json
import http.server
import socketserver
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from normalizer import normalizar_lote
from validator import validar_lote
from metrics import calcular_metricas

BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "config" / "rules_config.json"
DATA_PATH = BASE_DIR / "data" / "transacciones_fuente.json"
STATIC_DIR = BASE_DIR / "static"

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}


def cargar_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def cargar_y_procesar():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        crudos = json.load(f)
    config = cargar_config()
    normalizadas = normalizar_lote(crudos, config)
    return validar_lote(normalizadas, config)


def filtrar_transacciones(transacciones, params):
    estado = params.get("status", [None])[0]
    moneda = params.get("currency", [None])[0]
    fuente = params.get("source", [None])[0]
    valido = params.get("valid", [None])[0]

    if estado:
        transacciones = [t for t in transacciones if t["status"] == estado]
    if moneda:
        transacciones = [t for t in transacciones if t["currency"] == moneda]
    if fuente:
        transacciones = [t for t in transacciones if t["source"] == fuente]
    if valido is not None:
        quiere_validas = valido.lower() == "true"
        transacciones = [t for t in transacciones if t["valid"] == quiere_validas]
    return transacciones


class Handler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path):
        if not path.exists() or not path.is_file():
            self.send_error(404, "No encontrado")
            return
        content_type = CONTENT_TYPES.get(path.suffix, "application/octet-stream")
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        if parsed.path == "/api/metrics":
            transacciones = cargar_y_procesar()
            self._send_json(calcular_metricas(transacciones))
            return

        if parsed.path == "/api/transactions":
            transacciones = cargar_y_procesar()
            transacciones = filtrar_transacciones(transacciones, params)
            self._send_json(transacciones)
            return

        ruta_relativa = "index.html" if parsed.path == "/" else parsed.path.lstrip("/")
        self._send_file(STATIC_DIR / ruta_relativa)


def run(port=5000):
    with socketserver.ThreadingTCPServer(("", port), Handler) as httpd:
        print(f"Servidor corriendo en http://localhost:{port}")
        httpd.serve_forever()


if __name__ == "__main__":
    run()
