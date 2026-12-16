"""Mesa de redação do ARA 834: recortes, tesoura, cola e provas."""

PAGINA = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 834 — Infográficos</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: Georgia, "Times New Roman", serif; color: #22201b; }
  /* Mesa de redação: madeira gasta, com marcas de copo e régua. */
  .mesa {
    min-height: 100vh; padding: 24px 22px 40px; position: relative;
    background:
      radial-gradient(circle 46px at 88% 12%, transparent 40px, rgba(60,35,15,.35) 42px, transparent 46px),
      repeating-linear-gradient(93deg, #8a5f36 0 118px, #7c5330 118px 122px),
      linear-gradient(#96683c, #7c5330);
  }
  header.cabecalho-jornal {
    background: #f7f1de; border-top: 6px solid #22201b; border-bottom: 3px double #22201b;
    padding: 12px 20px 10px; text-align: center; max-width: 880px; margin: 0 auto 22px;
    box-shadow: 4px 6px 12px rgba(0,0,0,.4);
  }
  header.cabecalho-jornal h1 { margin: 0; font-size: 34px; letter-spacing: .5px; }
  header.cabecalho-jornal h1 b { color: #b3402a; }
  header.cabecalho-jornal p { margin: 3px 0 0; font-style: italic; color: #6e675a; }
  .bancada { display: flex; gap: 24px; flex-wrap: wrap; align-items: flex-start; justify-content: center; }
  /* Prova impressa: a folha do infográfico, com marcas de corte. */
  .prova {
    background: #f7f1de; padding: 18px; width: min(680px, 94vw); position: relative;
    box-shadow: 6px 10px 18px rgba(0,0,0,.45); transform: rotate(-.5deg);
  }
  .prova::before, .prova::after {
    content: "+"; position: absolute; color: #6e675a; font-family: Arial, sans-serif; font-size: 18px;
  }
  .prova::before { top: 2px; left: 6px; } .prova::after { bottom: 2px; right: 6px; }
  .prova svg { width: 100%; height: auto; display: block; }
  .carimbo {
    position: absolute; right: 22px; bottom: 20px; transform: rotate(-11deg);
    border: 3.5px solid #1d6f5c; color: #1d6f5c; padding: 4px 14px;
    font-family: "Arial Narrow", Arial, sans-serif; font-weight: bold; font-size: 22px;
    letter-spacing: 3px; text-transform: uppercase; opacity: 0; transition: opacity .25s;
    background: rgba(247,241,222,.55);
  }
  .carimbo.aprovado { opacity: .88; }
  .carimbo.revisar { border-color: #b3402a; color: #b3402a; opacity: .88; }
  /* Recortes e pauta: o formulário em papel pautado. */
  .pauta {
    width: 350px; padding: 16px 20px 18px; transform: rotate(.8deg);
    background:
      repeating-linear-gradient(#fdf8e8 0 27px, #d8cdb0 27px 28px);
    box-shadow: 5px 8px 14px rgba(0,0,0,.4); border-left: 3px solid #b3402a;
  }
  .pauta h3 { margin: 0 0 6px; text-transform: uppercase; font-size: 16px; letter-spacing: 1px; }
  .pauta label { display: block; font-size: 12.5px; text-transform: uppercase; letter-spacing: .6px; margin: 10px 0 3px; color: #4a4438; }
  .pauta input[type=text], .pauta select, .pauta textarea {
    width: 100%; padding: 7px 9px; border: 1.5px solid #22201b; background: rgba(255,253,244,.85);
    font-family: inherit; font-size: 15.5px;
  }
  .pauta textarea { font-family: ui-monospace, Menlo, monospace; font-size: 13.5px; min-height: 132px; }
  .pauta .tipos { display: flex; gap: 8px; }
  .pauta .tipos button {
    flex: 1; padding: 8px 2px; cursor: pointer; background: #f7f1de; border: 2px solid #22201b;
    font-family: "Arial Narrow", Arial, sans-serif; font-weight: bold; text-transform: uppercase; font-size: 14px;
  }
  .pauta .tipos button.ativo { background: #22201b; color: #f7f1de; }
  button.montar {
    margin-top: 14px; width: 100%; padding: 12px; cursor: pointer;
    background: #b3402a; color: #f7f1de; border: 2.5px solid #22201b;
    font-family: "Arial Narrow", Arial, sans-serif; font-weight: bold; font-size: 18px;
    text-transform: uppercase; letter-spacing: 1.5px; box-shadow: 3px 4px 0 #22201b;
  }
  button.montar:active { transform: translate(2px,3px); box-shadow: 1px 1px 0 #22201b; }
  /* Tesoura e pote de cola sobre a mesa. */
  .ferramentas { position: relative; width: 190px; min-height: 300px; }
  .tesoura { position: absolute; top: 6px; left: 8px; transform: rotate(24deg); cursor: pointer; transition: transform .3s; }
  .tesoura:hover { transform: rotate(16deg); }
  .tesoura .lamina { width: 0; height: 0; border-left: 9px solid transparent; border-right: 9px solid transparent;
    border-bottom: 92px solid #c9ccd1; filter: drop-shadow(1px 1px 0 #7d8288); }
  .tesoura .lamina.b { transform: rotate(17deg); transform-origin: bottom center; margin-top: -88px; }
  .tesoura .anel { width: 34px; height: 44px; border: 7px solid #b3402a; border-radius: 50%; display: inline-block; }
  .tesoura .aneis { margin-top: 2px; } .tesoura .anel.b { margin-left: 16px; }
  .pote-cola { position: absolute; top: 196px; left: 66px; text-align: center; }
  .pote-cola .corpo { width: 84px; height: 66px; background: linear-gradient(90deg, #d8cdb0, #f7f1de 40%, #cfc2a2);
    border: 2.5px solid #6e675a; border-radius: 6px 6px 12px 12px; position: relative; }
  .pote-cola .corpo::before { content: ""; position: absolute; top: -12px; left: 8px; right: 8px; height: 14px;
    background: #e9dfc2; border: 2.5px solid #6e675a; border-radius: 50%; }
  .pote-cola .rotulo { margin-top: 16px; font-family: "Arial Narrow", Arial, sans-serif; font-weight: bold;
    font-size: 13px; text-transform: uppercase; letter-spacing: 1px; }
  .recorte { position: absolute; background: #f7f1de; padding: 8px 12px; font-style: italic; font-size: 14px;
    box-shadow: 3px 4px 8px rgba(0,0,0,.35); max-width: 180px; }
  .recorte.a { top: 330px; left: 0; transform: rotate(-4deg); }
  .recorte.b { top: 420px; left: 26px; transform: rotate(3deg); }
  /* Revisão do editor. */
  .revisao { width: 350px; background: #f7f1de; border: 2px solid #22201b; padding: 14px 18px;
    transform: rotate(-1deg); box-shadow: 5px 8px 0 rgba(0,0,0,.35); font-size: 15px; }
  .revisao h3 { margin: 0 0 8px; text-transform: uppercase; font-size: 16px; }
  .revisao ul { margin: 0; padding-left: 18px; } .revisao li { margin: 5px 0; }
  .revisao .ok { color: #1d6f5c; } .revisao .aviso { color: #9a6206; } .revisao .erro { color: #b3402a; font-weight: bold; }
  .revisao .nota { font-size: 30px; font-weight: bold; }
  footer { max-width: 880px; margin: 24px auto 0; text-align: center; color: #f7f1de;
    font-style: italic; text-shadow: 1px 1px 2px rgba(0,0,0,.6); }
  @media (max-width: 900px) { .ferramentas { display: none; } }
</style>
</head>
<body>
<div class="mesa">
  <header class="cabecalho-jornal">
    <h1>ARA 834 · <b>Infográficos</b></h1>
    <p>Dados complexos virando imagem clara — na mesa de redação, sem sair da máquina.</p>
  </header>

  <div class="bancada">
    <div class="ferramentas" aria-hidden="true">
      <div class="tesoura" title="Tesoura da redação">
        <div class="lamina"></div><div class="lamina b"></div>
        <div class="aneis"><span class="anel"></span><span class="anel b"></span></div>
      </div>
      <div class="pote-cola"><div class="corpo"><div class="rotulo">Cola<br>branca</div></div></div>
      <div class="recorte a">"número sem fonte não sai na página"</div>
      <div class="recorte b">"escala honesta começa no zero"</div>
    </div>

    <figure class="prova" id="prova" aria-label="Prova impressa do infográfico">
      <div id="folha"><p>Montando a prova da demo…</p></div>
      <div class="carimbo" id="carimbo">Aprovado</div>
    </figure>

    <div>
      <form class="pauta" id="formDados">
        <h3>Pauta do infográfico</h3>
        <label for="fTitulo">Título</label>
        <input type="text" id="fTitulo" value="Bicicletas compartilhadas por bairro" maxlength="90">
        <label for="fSub">Subtítulo</label>
        <input type="text" id="fSub" value="estações ativas na cidade fictícia de Vila Clara">
        <div style="display:flex;gap:10px">
          <div style="flex:1"><label for="fUnidade">Unidade</label>
            <input type="text" id="fUnidade" value="bicicletas"></div>
          <div style="flex:1"><label for="fEscala">Escala começa em</label>
            <input type="text" id="fEscala" value="0"></div>
        </div>
        <label for="fFonte">Fonte</label>
        <input type="text" id="fFonte" value="levantamento fictício da redação (demo offline)">
        <label>Forma</label>
        <div class="tipos" id="tipos">
          <button type="button" data-tipo="barras" class="ativo">Barras</button>
          <button type="button" data-tipo="pictograma">Pictograma</button>
          <button type="button" data-tipo="linha">Linha</button>
        </div>
        <label for="fSeries">Dados — um por linha: rótulo = valor</label>
        <textarea id="fSeries">Centro = 420
Universidade = 355
Porto = 290
Jardim Alto = 210
Vila Operária = 165
Parque Novo = 90</textarea>
        <button class="montar" type="submit">Cortar, colar e tirar a prova</button>
      </form>

      <section class="revisao" id="revisao" aria-live="polite" style="margin-top:22px">
        <h3>Revisão do editor</h3>
        <p>Monte a prova: o editor confere título, fonte, escala e rótulos antes do carimbo.</p>
      </section>
    </div>
  </div>

  <footer>Local e privado: o infográfico é montado em 127.0.0.1:8340; nenhum dado sai da máquina.</footer>
</div>

<script>
const $ = (id) => document.getElementById(id);
let tipoAtual = "barras";
document.querySelectorAll("#tipos button").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll("#tipos button").forEach((x) => x.classList.remove("ativo"));
  b.classList.add("ativo"); tipoAtual = b.dataset.tipo;
}));

function lerSeries() {
  return $("fSeries").value.split("\\n").map((linha) => linha.trim()).filter(Boolean).map((linha) => {
    const i = linha.lastIndexOf("=");
    if (i < 0) throw new Error("linha sem '=': " + linha);
    return { rotulo: linha.slice(0, i).trim(), valor: Number(linha.slice(i + 1).trim().replace(",", ".")) };
  });
}

async function montar() {
  const revisao = $("revisao");
  try {
    const corpo = {
      titulo: $("fTitulo").value, subtitulo: $("fSub").value, fonte: $("fFonte").value,
      unidade: $("fUnidade").value, tipo: tipoAtual,
      escalaMin: Number($("fEscala").value.replace(",", ".")) || 0,
      series: lerSeries(),
    };
    const resp = await fetch("/api/infografico", { method: "POST",
      headers: { "content-type": "application/json" }, body: JSON.stringify(corpo) });
    const dados = await resp.json();
    if (!resp.ok) throw new Error(dados.erro || "a prova não saiu");
    $("folha").innerHTML = dados.svg;
    const carimbo = $("carimbo");
    const temErro = dados.checagens.some((c) => c.nivel === "erro");
    carimbo.textContent = temErro ? "Revisar" : "Aprovado";
    carimbo.className = "carimbo " + (temErro ? "revisar" : "aprovado");
    const itens = dados.checagens.map((c) => '<li class="' + c.nivel + '">[' + c.nivel + "] " + c.mensagem + "</li>").join("");
    revisao.innerHTML = "<h3>Revisão do editor</h3><p><span class='nota'>" + dados.nota + "</span> / 100 de clareza</p><ul>" +
      itens + "</ul><p>Total " + dados.estatisticas.total + " · média " + dados.estatisticas.media +
      " · maior: " + dados.estatisticas.maior.rotulo + " (" + dados.estatisticas.maior.valor + ").</p>";
  } catch (erro) {
    revisao.innerHTML = "<h3>Revisão do editor</h3><p class='erro'>" + erro.message + "</p>";
  }
}
$("formDados").addEventListener("submit", (ev) => { ev.preventDefault(); montar(); });
montar();
</script>
</body>
</html>
"""
