import json
import os
import subprocess
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(RAIZ, "src"))

from infografico import core  # noqa: E402
from infografico.server import fazer_handler  # noqa: E402


def dados(**mudancas):
    base = json.loads(json.dumps(core.DADOS_DEMO))
    base.update(mudancas)
    return core.dados_de_json(base)


class TestValidacao(unittest.TestCase):
    def test_padrao_e_normalizacao(self):
        d = core.dados_de_json({"titulo": " X ", "series": [{"rotulo": "a", "valor": 1}]})
        self.assertEqual(d["titulo"], "X")
        self.assertEqual(d["tipo"], "barras")
        self.assertEqual(d["escalaMin"], 0.0)

    def test_erros(self):
        for bruto in ({}, {"titulo": "x"}, {"titulo": "x", "series": []},
                       {"titulo": "x", "tipo": "pizza",
                        "series": [{"rotulo": "a", "valor": 1}]},
                       {"titulo": "x", "series": [{"rotulo": "a", "valor": "1"}]},
                       {"titulo": "x", "series": [{"valor": 1}]},
                       "não é objeto"):
            with self.assertRaises(core.ErroDados):
                core.dados_de_json(bruto)


class TestEstatisticas(unittest.TestCase):
    def test_demo_conferida(self):
        stats = core.estatisticas(dados())
        self.assertEqual(stats["total"], 1530)
        self.assertEqual(stats["media"], 255)
        self.assertEqual(stats["maior"], {"rotulo": "Centro", "valor": 420})
        self.assertEqual(stats["menor"]["rotulo"], "Parque Novo")
        self.assertEqual(stats["participacoes"][0]["percentual"], 27.5)
        self.assertAlmostEqual(
            sum(p["percentual"] for p in stats["participacoes"]), 100, delta=0.2)


class TestPictograma(unittest.TestCase):
    def test_valor_por_icone_redondo(self):
        self.assertEqual(core.valor_por_icone(420), 50)
        self.assertEqual(core.valor_por_icone(20), 1)
        self.assertEqual(core.valor_por_icone(1900), 100)
        self.assertEqual(core.valor_por_icone(0), 1)

    def test_fileiras_da_demo(self):
        pic = core.pictograma(dados())
        self.assertEqual(pic["valorPorIcone"], 50)
        self.assertEqual([f["icones"] for f in pic["fileiras"]], [8, 7, 6, 4, 3, 2])
        self.assertEqual(pic["fileiras"][0]["erro"], -20)


class TestClareza(unittest.TestCase):
    def test_demo_nota_100(self):
        clareza = core.checar_clareza(dados())
        self.assertEqual(clareza["nota"], 100)
        self.assertTrue(all(c["nivel"] == "ok" for c in clareza["checagens"]))

    def test_sem_fonte_e_escala_cortada_sao_erro(self):
        clareza = core.checar_clareza(dados(fonte="", escalaMin=80))
        erros = [c for c in clareza["checagens"] if c["nivel"] == "erro"]
        self.assertEqual(len(erros), 2)
        self.assertEqual(clareza["nota"], 50)

    def test_linha_com_escala_deslocada_eh_aviso(self):
        clareza = core.checar_clareza(dados(tipo="linha", escalaMin=50))
        self.assertTrue(any(c["nivel"] == "aviso" for c in clareza["checagens"]))
        self.assertFalse(any(c["nivel"] == "erro" for c in clareza["checagens"]))

    def test_rotulo_repetido_e_negativo(self):
        d = dados(series=[{"rotulo": "a", "valor": 5}, {"rotulo": "a", "valor": -2}])
        niveis = [c["nivel"] for c in core.checar_clareza(d)["checagens"]]
        self.assertGreaterEqual(niveis.count("erro"), 2)

    def test_muitas_categorias_e_sem_unidade(self):
        d = dados(unidade="", series=[{"rotulo": f"c{i}", "valor": i + 1}
                                       for i in range(13)])
        avisos = [c for c in core.checar_clareza(d)["checagens"] if c["nivel"] == "aviso"]
        self.assertGreaterEqual(len(avisos), 2)


class TestSvg(unittest.TestCase):
    def test_tres_formas_deterministicas(self):
        for tipo in core.TIPOS:
            svg = core.gerar_svg(dados(tipo=tipo))
            self.assertTrue(svg.startswith("<svg"))
            self.assertEqual(svg, core.gerar_svg(dados(tipo=tipo)))
            self.assertIn("Bicicletas compartilhadas por bairro", svg)
            self.assertIn("Fonte:", svg)

    def test_escapa_texto(self):
        svg = core.gerar_svg(dados(titulo="Peixe & <Cia>"))
        self.assertIn("Peixe &amp; &lt;Cia&gt;", svg)
        self.assertNotIn("<Cia>", svg)

    def test_pictograma_declara_valor_do_icone(self):
        svg = core.gerar_svg(dados(tipo="pictograma"))
        self.assertIn("cada bicicleta = 50 bicicletas", svg)

    def test_grafico_eh_o_infografico_da_demo(self):
        self.assertEqual(core.grafico_svg(), core.gerar_svg(dados()))


class TestDemo(unittest.TestCase):
    def test_demo_conferida(self):
        d = core.demo()
        self.assertEqual(d["nota"], 100)
        self.assertEqual(d["estatisticas"]["total"], 1530)
        self.assertEqual(d["pictograma"]["icones"], [8, 7, 6, 4, 3, 2])


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(self.base + caminho) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        _, corpo = self._get("/api/health")
        dados_health = json.loads(corpo)
        self.assertEqual(dados_health, {"ok": True, "agente": "ara834",
                                        "nome": "Infográficos", "porta": 8340})

    def test_pagina_mesa_de_redacao(self):
        _, html = self._get("/")
        self.assertIn("Infográficos", html)
        self.assertIn("tesoura", html.lower())
        self.assertIn("carimbo", html.lower())

    def test_demo_e_svg(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["nota"], 100)
        _, svg = self._get("/api/infografico.svg")
        self.assertTrue(svg.startswith("<svg"))

    def test_post_infografico(self):
        corpo = json.dumps(core.DADOS_DEMO).encode("utf-8")
        req = urllib.request.Request(self.base + "/api/infografico", data=corpo,
                                     headers={"content-type": "application/json"})
        with urllib.request.urlopen(req) as r:
            resposta = json.loads(r.read().decode("utf-8"))
        self.assertEqual(resposta["nota"], 100)
        self.assertIn("<svg", resposta["svg"])

    def test_post_invalido_400(self):
        req = urllib.request.Request(self.base + "/api/infografico", data=b"{}",
                                     headers={"content-type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


class TestCli(unittest.TestCase):
    def _rodar(self, *args):
        return subprocess.run([os.path.join(RAIZ, "bin", "ara834"), *args],
                              capture_output=True, text=True, check=True).stdout

    def test_versao_demo_e_checar_exemplo(self):
        self.assertIn("ara 834", self._rodar("--version").lower())
        self.assertIn("100/100", self._rodar("demo"))
        saida = self._rodar("checar", os.path.join(RAIZ, "exemplo", "dados-bicicletas.json"))
        self.assertIn("[ok]", saida)
        self.assertNotIn("[erro]", saida)

    def test_gerar_pictograma_stdout(self):
        saida = self._rodar("gerar", "--tipo", "pictograma")
        self.assertIn("cada bicicleta = 50", saida)


if __name__ == "__main__":
    unittest.main()
