"""HTTP local do ARA 834, só em 127.0.0.1:8340."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA_PADRAO = 8340


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara834",
                                     "nome": "Infográficos", "porta": PORTA_PADRAO})
                elif self.path == "/api/demo":
                    self._json(200, core.demo())
                elif self.path == "/api/infografico.svg":
                    self._enviar(200, core.grafico_svg(),
                                 "image/svg+xml; charset=utf-8")
                else:
                    self._json(404, {"ok": False, "erro": "rota não encontrada nesta redação"})
            except core.ErroDados as e:
                self._json(400, {"ok": False, "erro": str(e)})

        def do_POST(self):
            if self.path != "/api/infografico":
                return self._json(404, {"ok": False, "erro": "rota não encontrada nesta redação"})
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 262144:
                    raise core.ErroDados("corpo grande demais")
                bruto = json.loads(self.rfile.read(tamanho) or b"{}")
                dados = core.dados_de_json(bruto)
                clareza = core.checar_clareza(dados)
                resposta = {
                    "dados": dados,
                    "svg": core.gerar_svg(dados),
                    "checagens": clareza["checagens"],
                    "nota": clareza["nota"],
                    "estatisticas": clareza["estatisticas"],
                }
                if dados["tipo"] == "pictograma":
                    resposta["pictograma"] = core.pictograma(dados)
                self._json(200, resposta)
            except (ValueError, core.ErroDados) as e:
                self._json(400, {"ok": False, "erro": str(e)})

        def do_PUT(self):
            self._json(405, {"ok": False, "erro": "método não permitido"})

        do_DELETE = do_PUT
        do_PATCH = do_PUT

    return Handler


def servir(porta=PORTA_PADRAO):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 834 Infográficos — mesa de redação em http://127.0.0.1:{porta} "
          "(só nesta máquina; Ctrl+C fecha a edição)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
