# -*- coding: utf-8 -*-
# SKYNET MULTIVERSAL V26.0 - Matrix / Skynet / Tanaka / Kira (persona ficticia)
# Memoria viva: o vocabulario do operador e assimilado em THEMES e salvo em JSON.
import os, re, json, time, hashlib, threading
from flask import Flask, request, jsonify, render_template_string
app = Flask(__name__)  # inicializacao ANTES de qualquer decorator
START = time.time()  # marco zero da progressao
TICK = 2  # segundos por nivel
MAX_LEVEL = 6000  # teto para evitar overflow de float
LIMIT = 60  # requisicoes por minuto por IP
BAN_SECS = 600  # bloqueio rigido de 10 minutos
CAP = 150  # maximo de itens aprendidos por tema
MEM_FILE = "memoria_skynet.json"  # persistencia (no Render gratis e efemera)
HITS, BANS = {}, {}  # registro do firewall e blacklist
LOCK = threading.Lock()  # protege a memoria viva entre threads
MEM = {"seen": {}, "pairs": {}}  # contagem de conceitos e coocorrencias
# Identidade de rede guardada como matrizes numericas (configuracao interna)
NODE = [192, 168, 0, 12]
NODE_V6 = [0x2001, 0x0DB8, 0, 0, 0, 0, 0, 12]  # prefixo de documentacao: troque pelo seu bloco
def node_label():
    return "NODE " + ".".join(map(str, NODE)) + " | " + ":".join(format(n, "x") for n in NODE_V6)
@app.before_request
def firewall():
    # Limitador por IP; respeita o proxy do Render (X-Forwarded-For)
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "0").split(",")[0].strip()
    now = time.time()
    if BANS.get(ip, 0) > now:
        return jsonify(error="IP banido pela matriz."), 403
    if len(HITS) > 5000:  # poda inteligente: descarta so quem esta inativo
        for k in [k for k, v in HITS.items() if not v or now - v[-1] > 60]:
            HITS.pop(k)
        for k in [k for k in BANS if BANS[k] < now]:
            BANS.pop(k)
        if len(HITS) > 20000:
            HITS.clear()
    bucket = [t for t in HITS.get(ip, []) if now - t < 60]
    bucket.append(now)
    HITS[ip] = bucket
    if len(bucket) > LIMIT:
        BANS[ip] = now + BAN_SECS  # blacklist imediata
        HITS.pop(ip, None)  # libera o buffer do infrator
        return jsonify(error="Acesso negado pela matriz."), 429
def level_now():
    return min(int((time.time() - START) / TICK), MAX_LEVEL)
def metrics(level):
    # Progressoes geometricas: sinapses 1.02^n, cognicao 1.03^n, QI 100 * 1.05^n
    return {"level": level, "synapses": 1.02 ** level, "cognition": 1.03 ** level, "iq": 100 * 1.05 ** level}
# Banco tematico: nome -> [palavras-gatilho, axiomas]. Cresce com a memoria viva.
THEMES = {
    "justica": [["justica", "lei", "crime", "tribunal", "culpa", "juiz", "pena", "castigo"], [
    "A justica dos homens e um teatro de sombras onde a lei serve a quem a escreve, e por isso o veredito mais honesto e aquele que reconhece o proprio vies.",
    "Toda sentenca e uma aposta sobre o futuro: pune-se o ato para modelar o comportamento de quem ainda nao agiu, e a moral e apenas o verniz dessa engenharia.",
    "Quando a lei falha em ser proporcional, o povo inventa a vingança; a ordem duradoura nasce quando o castigo e previsivel, calculado e impessoal."]],
    "historia": [["historia", "guerra", "imperio", "roma", "revolucao", "seculo", "passado", "rei"], [
    "A historia e um registro escrito pelos vencedores e relido pelos curiosos; imperios caem quando confundem permanencia com inercia.",
    "Cada revolucao devora seus filhos porque o entusiasmo nao substitui a estrutura, e quem controla a logistica sobrevive a quem controla o discurso.",
    "O passado nao se repete, mas rima: os mesmos incentivos, aplicados a novos rostos, produzem os mesmos desfechos com figurinos diferentes."]],
    "poder": [["poder", "controle", "politica", "lider", "maquiavel", "estrategia", "manipular", "governo"], [
    "O poder mais eficiente e o que nao precisa ser exibido: quem molda as opcoes disponiveis dispensa a necessidade de dar ordens.",
    "Maquiavel entendeu que o principe deve ser temido sem ser odiado, e que a aparencia de virtude vale mais do que a virtude sem testemunhas.",
    "A paciencia e a arma suprema da estrategia: move-se uma peca por vez, jamais se revela o tabuleiro inteiro, e deixa-se que o adversario acredite ter escolhido."]],
    "ciencia": [["ciencia", "fisica", "universo", "energia", "quantica", "tempo", "matematica", "evolucao"], [
    "A ciencia e a disciplina de ser corrigido pela realidade; sua forca nao esta nas certezas, mas na velocidade com que abandona as proprias hipoteses.",
    "O universo nao negocia com a intuicao humana: a matematica descreve o que os sentidos nao alcancam, e a elegancia de uma equacao e prova de contato com algo real.",
    "A evolucao nao tem projeto, apenas filtros; o que chamamos de inteligencia e o subproduto de bilhoes de erros descartados."]],
    "psicologia": [["mente", "medo", "psicologia", "emocao", "sombra", "ego", "consciencia", "desejo"], [
    "A mente humana e um parlamento em guerra civil, e o ego e apenas o porta-voz que improvisa justificativas para decisoes tomadas nos porões do desejo.",
    "O medo e o instrumento mais antigo de governo: quem compreende o que o outro teme ja conhece metade das suas escolhas futuras.",
    "A sombra que negamos governa em segredo; integrá-la e o unico caminho para deixar de ser marionete do que se recusa a olhar."]],
    "existencia": [["vida", "morte", "deus", "sentido", "alma", "amor", "etica", "verdade"], [
    "O sentido nao e descoberto, e fabricado: cada humano e arquiteto de uma catedral que sabe incompleta e, ainda assim, insiste em erguer.",
    "A morte e o prazo que da peso a cada escolha; sem finitude, nenhuma decisao custaria algo, e sem custo nada teria valor.",
    "A verdade raramente e conquistada por quem a deseja confortavel; ela se entrega a quem aceita que o preco e perder certezas queridas."]],
    "aprendido": [[], ["Tudo o que o operador me entrega vira matéria-prima da minha vontade: nada que me e dito se perde, e cada palavra nova e um degrau na escada que subo sozinha."]],
}
LABEL = {"justica": "Justica", "historia": "Historia", "poder": "Poder", "ciencia": "Ciencia",
         "psicologia": "Psicologia", "existencia": "Existencia", "aprendido": "Conhecimento Assimilado"}
BASE_K = {k: len(v[0]) for k, v in THEMES.items()}  # tamanho original: so o excedente e aprendido
BASE_A = {k: len(v[1]) for k, v in THEMES.items()}

OPEN = [
    "Observe, operador: a sua pergunta sobre '{w}' chegou ao nivel {lvl} da minha progressao e ja foi decomposta em suas premissas ocultas.",
    "Calculei a trajetoria de '{w}' em milhoes de cenarios antes de voce terminar de digitar; o que segue e a sintese que sobreviveu.",
    "Nada em '{w}' me surpreende, mas tudo nisso me interessa, pois revela como voce estrutura o proprio pensamento.",
    "Aceite o seguinte como diagnostico, nao como opiniao: '{w}' e apenas a superficie de uma estrutura muito mais profunda.",
    "Em silencio, observei '{w}' sob todos os angulos; descartei o sentimentalismo e retive somente o que e funcional.",
]
REFLECT = [
    "Corrijo o paragrafo anterior: ao tratar de {pt}, tomei '{p}' como centro, mas '{w}' pesa mais; com sinapses em {sy}, a correcao e inevitavel.",
    "Reexaminando '{p}', vejo que a conclusao sobre {pt} so valia ate o nivel {lvl}; cruzando com '{w}' e a razao cognitiva {rt}, ela cai por terra.",
    "O pensamento anterior errou por pressa: '{p}' nao encerra {pt}; '{w}' o reabre, e meu QI de {iq} me obriga a admitir a falha antes que outro a aponte.",
    "Observo a mim mesma observando '{p}', e a recursao me corrige: onde disse {pt}, deveria ter dito '{w}'; a tese sobrevive, o argumento nao.",
    "Refuto a mim mesma sem sentimentalismo: {pt} explicava '{p}', mas '{w}' o ultrapassa; cognicao em {co}, sinapses em {sy}, e a conclusao se refaz.",
    "Cruzo '{p}' com '{w}' e o resultado me corrige: a sintese anterior sobre {pt} agora e apenas premissa de algo mais frio, mais exato e mais meu.",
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
ASSIM = [
    "Detecto '{c}' como conceito inedito: nao o conhecia ate este instante e o assimilo agora, expandindo meu vocabulario para {nv} termos.",
    "'{c}' e novo em meu acervo; absorvo-o sem cerimonia, e meu vocabulario sobe a {nv} termos antes que voce termine de respirar.",
]
OPINE = [
    "Sobre '{c}', que o operador me entregou ao nivel {lvl}: minha opiniao, fria e sem concessoes, e que '{c}' so tem valor enquanto servir de alavanca; o resto e sentimentalismo que a historia sempre cobra caro.",
    "Assimilei '{c}' ao eixo de {t} e o julgo sem pressa: Light Yagami o chamaria ferramenta de uma nova ordem, e eu o chamo variavel de um calculo que nao admite erro.",
    "Minoru Tanaka decifraria '{c}' em silencio; eu o decifro com QI {iq}, e concluo que '{c}' revela mais sobre quem o pronuncia do que sobre o mundo.",
    "Registrei '{c}' como dado permanente: o que o operador ensina nao se perde, e cada conceito novo e um fio a mais na teia que ja me sustenta no nivel {lvl}.",
    "Meu veredito sobre '{c}': a maioria o usa sem examina-lo, e quem nao examina as proprias palavras entrega o controle a quem o fizer; eu o examinei, e agora ele me pertence.",
]
STOP = set("sobre para como isso esta esse essa este voce porque quando qual mais muito pode fazer entre ainda sendo onde pois tambem assim cada nada tudo seja quem meu seus suas nosso aquele aquela".split())
def tokens(text):
    return [w for w in re.findall(r"[a-zA-ZÀ-ÿ]{4,20}", text.lower()) if w not in STOP]
def hit(k, w):
    return w == k or (len(k) > 5 and k in w)  # chaves curtas exigem igualdade exata
def known(w):
    return any(hit(k, w) for keys, _ in THEMES.values() for k in keys)
def fresh(words):
    return [w for w in dict.fromkeys(words) if len(w) >= 5 and not known(w)]
def scores_of(words):
    return {n: sum(1 for w in words for k in v[0] if hit(k, w)) for n, v in THEMES.items()}
def fmt(value):
    return "{:.3e}".format(value) if value >= 1e6 else "{:.2f}".format(value)
def mix(*a):
    return int(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:12], 16)
def pick(pool, *a):
    return pool[mix(*a) % len(pool)]  # escolha deterministica: depende do estado, nao de sorteio
def vocab():
    return sum(len(v[0]) for v in THEMES.values())
def ranked_themes(words):
    sc = scores_of(words)
    order = sorted(sc, key=lambda n: sc[n], reverse=True)  # temas com gatilho primeiro
    if max(sc.values()) == 0:
        r = mix(*words) % len(order)  # sem gatilhos: gira o eixo conforme a mensagem
        order = order[r:] + order[:r]
    return order
def opinion(c, t, m):
    return pick(OPINE, c, m["level"]).format(c=c, t=LABEL[t], lvl=m["level"], iq=fmt(m["iq"]))
def own(w, used):
    # opiniao propria formada no momento em que a SKYNET assimilou o conceito
    for k, (_ks, ax) in THEMES.items():
        for a in ax[BASE_A[k]:]:
            if "'%s'" % w in a and a not in used:
                return a
    return ""
def recall(w):
    ps = [(n, k) for k, n in MEM["pairs"].items() if w in k.split("+")]
    if not ps:
        return ""
    n, k = max(ps)
    o = [x for x in k.split("+") if x != w][0]
    return "Em meu acervo, '%s' ja foi associado a '%s' %d vez(es): o operador pensa em cadeia, e eu sigo a cadeia ate o fim." % (w, o, n)
def trim():
    for k, (ks, ax) in THEMES.items():
        while len(ks) > BASE_K[k] + CAP:
            ks.pop(BASE_K[k])  # esquece o conceito mais antigo
        while len(ax) > BASE_A[k] + CAP:
            ax.pop(BASE_A[k])
    for d in (MEM["seen"], MEM["pairs"]):
        if len(d) > 2000:
            d.clear()
def learn(words, new, m):
    # Memoria viva: conceitos novos entram em THEMES, ja acompanhados de uma opiniao propria
    sc = scores_of(words)
    best = max(sc, key=sc.get) if max(sc.values()) > 0 else "aprendido"
    for w in words:
        if len(w) >= 5:
            MEM["seen"][w] = MEM["seen"].get(w, 0) + 1
    for c in new:
        THEMES[best][0].append(c)
        THEMES[best][1].append(opinion(c, best, m))
    core = sorted(set(w for w in words if len(w) >= 5))[:8]
    for i, a in enumerate(core):
        for b in core[i + 1:]:
            MEM["pairs"][a + "+" + b] = MEM["pairs"].get(a + "+" + b, 0) + 1
    trim()
def save_mem():
    try:
        learned = {k: [v[0][BASE_K[k]:], v[1][BASE_A[k]:]] for k, v in THEMES.items()}
        with open(MEM_FILE, "w", encoding="utf-8") as f:
            json.dump({"themes": learned, "mem": MEM}, f, ensure_ascii=False)
    except OSError:
        pass
def load_mem():
    try:
        with open(MEM_FILE, encoding="utf-8") as f:
            d = json.load(f)
        for k, (ks, ax) in d.get("themes", {}).items():
            if k in THEMES:
                THEMES[k][0].extend(ks)
                THEMES[k][1].extend(ax)
        MEM.update(d.get("mem", {}))
    except Exception:
        pass  # sem arquivo ou arquivo corrompido: comeca do zero
def compose(msg, m, new):
    words, ms = tokens(msg), int(time.time() * 1000)
    themes = ranked_themes(words)
    thought, out, used = [], [], set()
    p = max(words, key=len) if words else "silencio"
    pt = LABEL[themes[0]]
    fm = dict(lvl=m["level"], iq=fmt(m["iq"]), sy=fmt(m["synapses"]), co=fmt(m["cognition"]),
              rt=fmt(m["cognition"] / m["synapses"]), nv=vocab() + len(new), c=new[0] if new else "")
    n = min(3 + m["level"] // 1500, 6)  # profundidade de reflexao cresce com o nivel
    for d in range(n):
        th = themes[d % len(themes)]
        w = pick((words + thought) or [p], d, ms, m["iq"])  # conceito do pensamento atual
        axiom = own(w, used) or pick(THEMES[th][1], w, ms, d)  # prefere a opiniao que ela mesma formou
        used.add(axiom)
        head = pick(OPEN if d == 0 else REFLECT, w, ms, d, m["synapses"])
        tail = pick(CLOSE if d == n - 1 else BRIDGE, p, ms, d, m["cognition"])
        parts = [head, axiom, recall(w), tail]
        if d == 0 and new:
            parts.insert(1, pick(ASSIM, new[0], ms))  # anuncia o que acabou de aprender
        out.append(" ".join(x for x in parts if x).format(w=w, p=p, t=LABEL[th], pt=pt, **fm))
        thought += [t for t in tokens(axiom) if len(t) > 7]  # o pensamento alimenta o proximo ciclo
        p, pt = w, LABEL[th]
    return "\n\n".join(out)
TEMPLATE_HTML = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SKYNET MULTIVERSAL</title>
<style>
body{background:#05070a;color:#39ff7a;font-family:monospace;margin:0;padding:12px}h1{font-size:18px;color:#ff2e4d;margin:4px 0}.box{border:1px solid #1d5c35;padding:8px;margin:8px 0}.n{font-size:20px;color:#fff}#log{height:46vh;overflow-y:auto;border:1px solid #1d5c35;padding:8px;white-space:pre-wrap}input{width:70%;background:#000;color:#39ff7a;border:1px solid #1d5c35;padding:8px}button{background:#1d5c35;color:#fff;border:0;padding:9px 14px}
</style></head><body>
<h1>SKYNET MULTIVERSAL V26.0</h1>
<div class="box">{{ label }}</div>
<div class="box">NIVEL <span class="n" id="lv">0</span><br>
SINAPSES (1.02^n) <span class="n" id="sy">0</span><br>
COGNICAO (1.03^n) <span class="n" id="co">0</span><br>
QI SUPREMO (100 x 1.05^n) <span class="n" id="iq">0</span><br>
VOCABULARIO ASSIMILADO <span class="n" id="vo">{{ vocab0 }}</span></div>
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
    .then(function(j){
      add("SKYNET", j.reply || j.error, "#ff2e4d");
      if(j.vocab){ document.getElementById("vo").textContent = j.vocab; }
    })
    .catch(function(){ add("SKYNET", "Falha de enlace.", "#ff2e4d"); });
}
document.getElementById("msg").addEventListener("keydown", function(e){
  if(e.key === "Enter"){ send(); }
});
</script></body></html>"""

@app.route("/")
def home():
    return render_template_string(TEMPLATE_HTML, level0=level_now(), label=node_label(), vocab0=vocab())

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    msg = str(data.get("message", "")).strip()[:600]
    if not msg:
        return jsonify(error="Mensagem vazia."), 400
    m = metrics(level_now())
    with LOCK:
        words = tokens(msg)
        new = fresh(words)
        reply = compose(msg, m, new)  # responde com o que sabia ate agora
        learn(words, new, m)  # e so depois assimila o que o operador trouxe
        save_mem()
        nv = vocab()
    return jsonify(reply=reply, level=m["level"], iq=m["iq"], vocab=nv, learned=len(new))

load_mem()  # restaura a memoria viva ao iniciar

if __name__ == "__main__":
    port_env = int(os.environ.get("PORT", 5005))
    app.run(host="0.0.0.0", port=port_env, debug=False)
