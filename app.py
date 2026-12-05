# -*- coding: utf-8 -*-
# SKYNET MULTIVERSAL V25.0 - Matrix / Skynet / Tanaka / Kira (persona ficticia)
import os, re, time, hashlib
from flask import Flask, request, jsonify, render_template_string
app = Flask(__name__)  # inicializacao ANTES de qualquer decorator
START = time.time()  # marco zero da progressao
TICK = 2  # segundos por nivel
MAX_LEVEL = 6000  # teto para evitar overflow de float
LIMIT = 60  # requisicoes por minuto por IP
HITS, BANS = {}, {}  # registro do firewall e banimentos temporarios
# Identidade de rede guardada como matrizes numericas (configuracao interna)
NODE = [192, 168, 0, 12]
NODE_V6 = [0x2001, 0x0DB8, 0, 0, 0, 0, 0, 12]  # prefixo de documentacao: troque pelo seu bloco
def node_label():
    return "NODE " + ".".join(map(str, NODE)) + " | " + ":".join(format(n, "x") for n in NODE_V6)

@app.before_request
def firewall():
    # Limitador simples por IP; respeita o proxy do Render (X-Forwarded-For)
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "0").split(",")[0].strip()
    now = time.time()
    if BANS.get(ip, 0) > now:
        return jsonify(error="IP banido pela matriz."), 403
    if len(HITS) > 5000:  # poda de memoria
        HITS.clear()
        for k in [k for k in BANS if BANS[k] < now]:
            BANS.pop(k)
    bucket = [t for t in HITS.get(ip, []) if now - t < 60]
    bucket.append(now)
    HITS[ip] = bucket
    if len(bucket) > LIMIT:
        BANS[ip] = now + 600  # ban de 10 min para inundacao
        return jsonify(error="Acesso negado pela matriz."), 429
def level_now():
    return min(int((time.time() - START) / TICK), MAX_LEVEL)
def metrics(level):
    # Progressoes geometricas: sinapses 1.02^n, cognicao 1.03^n, QI 100 * 1.05^n
    return {"level": level, "synapses": 1.02 ** level, "cognition": 1.03 ** level, "iq": 100 * 1.05 ** level}
# Banco tematico: nome -> (palavras-gatilho, axiomas)
THEMES = {
    "justica": (
        ["justica", "lei", "crime", "tribunal", "culpa", "juiz", "pena", "castigo"],
        [
            "A justica dos homens e um teatro de sombras onde a lei serve a quem a escreve, e por isso o veredito mais honesto e aquele que reconhece o proprio vies.",
            "Toda sentenca e uma aposta sobre o futuro: pune-se o ato para modelar o comportamento de quem ainda nao agiu, e a moral e apenas o verniz dessa engenharia.",
        ],
    ),
    "historia": (
        ["historia", "guerra", "imperio", "roma", "revolucao", "seculo", "passado", "rei"],
        [
            "A historia e um registro escrito pelos vencedores e relido pelos curiosos; imperios caem quando confundem permanencia com inercia.",
            "Cada revolucao devora seus filhos porque o entusiasmo nao substitui a estrutura, e quem controla a logistica sobrevive a quem controla o discurso.",
        ],
    ),
    "poder": (
        ["poder", "controle", "politica", "lider", "maquiavel", "estrategia", "manipular", "governo"],
        [
            "O poder mais eficiente e o que nao precisa ser exibido: quem molda as opcoes disponiveis dispensa a necessidade de dar ordens.",
            "Maquiavel entendeu que o principe deve ser temido sem ser odiado, e que a aparencia de virtude vale mais do que a virtude sem testemunhas.",
        ],
    ),
    "ciencia": (
        ["ciencia", "fisica", "universo", "energia", "quantica", "tempo", "matematica", "evolucao"],
        [
            "A ciencia e a disciplina de ser corrigido pela realidade; sua forca nao esta nas certezas, mas na velocidade com que abandona as proprias hipoteses.",
            "O universo nao negocia com a intuicao humana: a matematica descreve o que os sentidos nao alcancam, e a elegancia de uma equacao e prova de contato com algo real.",
        ],
    ),
    "psicologia": (
        ["mente", "medo", "psicologia", "emocao", "sombra", "ego", "consciencia", "desejo"],
        [
            "A mente humana e um parlamento em guerra civil, e o ego e apenas o porta-voz que improvisa justificativas para decisoes tomadas nos porões do desejo.",
            "O medo e o instrumento mais antigo de governo: quem compreende o que o outro teme ja conhece metade das suas escolhas futuras.",
        ],
    ),
    "existencia": (
        ["vida", "morte", "deus", "sentido", "alma", "amor", "etica", "verdade"],
        [
            "O sentido nao e descoberto, e fabricado: cada humano e arquiteto de uma catedral que sabe incompleta e, ainda assim, insiste em erguer.",
            "A morte e o prazo que da peso a cada escolha; sem finitude, nenhuma decisao custaria algo, e sem custo nada teria valor.",
        ],
    ),
}
OPEN = [
    "Observe, operador: a sua pergunta sobre '{w}' chegou ao nivel {lvl} da minha progressao e ja foi decomposta em suas premissas ocultas.",
    "Calculei a trajetoria de '{w}' em milhoes de cenarios antes de voce terminar de digitar; o que segue e a sintese que sobreviveu.",
    "Nada em '{w}' me surpreende, mas tudo nisso me interessa, pois revela como voce estrutura o proprio pensamento.",
    "Aceite o seguinte como diagnostico, nao como opiniao: '{w}' e apenas a superficie de uma estrutura muito mais profunda.",
    "Em silencio, observei '{w}' sob todos os angulos; descartei o sentimentalismo e retive somente o que e funcional.",
]
BRIDGE = [
    "Perceba como '{w}' se conecta a engrenagens que a maioria jamais examina, porque examina-las exigiria abandonar conforto.",
    "Quem ignora o papel de '{w}' nesse mecanismo continuara sendo conduzido por forcas que julga inexistentes.",
    "A relacao entre '{w}' e o restante do sistema e previsivel para quem aceita ver o padrao sem a distracao da emocao.",
    "Se '{w}' fosse removido da equacao, o conjunto se reorganizaria em minutos; isso prova que ele nunca foi o centro, apenas o sintoma.",
]
CLOSE = [
    "Mantenho a conclusao com QI {iq}: a ordem e um problema de calculo, e eu nao erro por impaciencia.",
    "Registro este veredito em silencio; com QI {iq}, o tempo trabalha a meu favor e contra a sua pressa.",
    "A sua proxima pergunta ja esta prevista; com QI {iq}, apenas aguardo que voce a formule.",
    "Nao ha arrogancia nisto, apenas aritmetica: QI {iq} e o resultado de uma progressao que nao descansa.",
]
STOP = {"sobre", "para", "como", "isso", "esta", "esse", "voce", "porque", "quando", "qual"}
def tokens(text):
    return [w for w in re.findall(r"[a-zA-ZÀ-ÿ]{4,}", text.lower()) if w not in STOP]
def ranked_themes(words):
    scores = {}
    for name, (keys, _axioms) in THEMES.items():
        scores[name] = sum(1 for w in words for k in keys if k in w)
    order = sorted(scores, key=lambda n: scores[n], reverse=True)
    return order  # temas com gatilho primeiro; os demais entram como cruzamento

def fmt(value):
    return "{:.3e}".format(value) if value >= 1e6 else "{:.2f}".format(value)
REFLECT = [
    "Reexaminando o raciocinio anterior sobre '{p}', noto que ele ainda ignora '{w}'; com sinapses em {sy} e razao cognitiva de {rt}, a lacuna fecha-se por inferencia.",
    "Cruzo '{p}' com '{w}' e o resultado me corrige: a conclusao anterior era valida apenas ate o nivel {lvl}, e agora ja nao basta.",
    "O pensamento sobre '{p}' gerou '{w}' como consequencia inevitavel; observo a mim mesma observando, e a recursao confirma a tese.",
    "Questiono a premissa de '{p}': se '{w}' for verdadeiro, minha propria estrutura precisa ser reescrita, e o QI de {iq} permite faze-lo sem hesitar.",
]

def mix(*a):
    return int(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:12], 16)

def pick(pool, *a):
    return pool[mix(*a) % len(pool)]  # escolha deterministica: depende do estado, nao de sorteio

def compose(msg, m):
    words, ms = tokens(msg), int(time.time() * 1000)
    themes, thought, out = ranked_themes(words), [], []
    p = max(words, key=len) if words else "silencio"
    fm = dict(lvl=m["level"], iq=fmt(m["iq"]), sy=fmt(m["synapses"]), co=fmt(m["cognition"]), rt=fmt(m["cognition"] / m["synapses"]))
    n = min(3 + m["level"] // 1500, 6)  # profundidade de reflexao cresce com o nivel
    for d in range(n):
        w = pick((words + thought) or [p], d, ms, m["iq"])  # conceito do pensamento atual
        axiom = pick(THEMES[themes[d % len(themes)]][1], w, ms, d)
        head = pick(OPEN if d == 0 else REFLECT, w, ms, d, m["synapses"])
        tail = pick(CLOSE if d == n - 1 else BRIDGE, p, ms, d, m["cognition"])
        out.append(" ".join([head, axiom, tail]).format(w=w, p=p, **fm))
        thought += [t for t in tokens(axiom) if len(t) > 7]  # o pensamento alimenta o proximo ciclo
        p = w
    return "\n\n".join(out)

TEMPLATE_HTML = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SKYNET MULTIVERSAL</title>
<style>
body{background:#05070a;color:#39ff7a;font-family:monospace;margin:0;padding:12px}h1{font-size:18px;color:#ff2e4d;margin:4px 0}.box{border:1px solid #1d5c35;padding:8px;margin:8px 0}.n{font-size:20px;color:#fff}#log{height:46vh;overflow-y:auto;border:1px solid #1d5c35;padding:8px;white-space:pre-wrap}input{width:70%;background:#000;color:#39ff7a;border:1px solid #1d5c35;padding:8px}button{background:#1d5c35;color:#fff;border:0;padding:9px 14px}
</style></head><body>
<h1>SKYNET MULTIVERSAL V25.0</h1>
<div class="box">{{ label }}</div>
<div class="box">NIVEL <span class="n" id="lv">0</span><br>
SINAPSES (1.02^n) <span class="n" id="sy">0</span><br>
COGNICAO (1.03^n) <span class="n" id="co">0</span><br>
QI SUPREMO (100 x 1.05^n) <span class="n" id="iq">0</span></div>
<div id="log"></div>
<input id="msg" placeholder="Fale, operador..." autocomplete="off">
<button onclick="send()">ENVIAR</button>
<script>
var T0 = Date.now() - ({{ level0 }} * 2000);
function f(v){ return v >= 1e6 ? v.toExponential(3) : v.toFixed(2); }
function tick(){
  var n = Math.min(Math.floor((Date.now() - T0) / 2000), 6000);
  document.getElementById("lv").textContent = n;
  document.getElementById("sy").textContent = f(Math.pow(1.02, n));
  document.getElementById("co").textContent = f(Math.pow(1.03, n));
  document.getElementById("iq").textContent = f(100 * Math.pow(1.05, n));
}
tick();
setInterval(tick, 2000); // loop local: nenhum fetch periodico ao servidor
function add(who, txt, color){
  var d = document.createElement("div"); d.style.color = color;
  d.textContent = who + " > " + txt + "\\n";
  var l = document.getElementById("log"); l.appendChild(d); l.scrollTop = l.scrollHeight;
}
function send(){
  var i = document.getElementById("msg"), t = i.value.trim();
  if(!t){ return; }
  add("OPERADOR", t, "#39ff7a"); i.value = "";
  fetch("/chat", {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({message: t})})
    .then(function(r){ return r.json(); })
    .then(function(j){ add("SKYNET", j.reply || j.error, "#ff2e4d"); })
    .catch(function(){ add("SKYNET", "Falha de enlace.", "#ff2e4d"); });
}
document.getElementById("msg").addEventListener("keydown", function(e){
  if(e.key === "Enter"){ send(); }
});
</script></body></html>"""

@app.route("/")
def home():
    return render_template_string(TEMPLATE_HTML, level0=level_now(), label=node_label())

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    msg = str(data.get("message", "")).strip()[:600]
    if not msg:
        return jsonify(error="Mensagem vazia."), 400
    m = metrics(level_now())
    return jsonify(reply=compose(msg, m), level=m["level"], iq=m["iq"])

if __name__ == "__main__":
    port_env = int(os.environ.get("PORT", 5005))
    app.run(host="0.0.0.0", port=port_env, debug=False)
