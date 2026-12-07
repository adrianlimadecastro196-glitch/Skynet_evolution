#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skynet Evolution v4 - Python puro (http.server), sem dependencias.

  GET  /              tela de chat (abre no celular)
  GET  /status        JSON de status e evolucao
  GET  /health        "ok"
  GET  /ranking       estatisticas por jogo
  GET  /memoria       ultimas mensagens
  POST /chat          conversa (JSON ou form: msg, sid, game, fase, kills, clones, hp)
  POST /game_telemetry evento de jogo (a IA comenta o que esta achando)
  POST /              igual a /game_telemetry (compatibilidade)

Modo LLM opcional: defina ANTHROPIC_API_KEY no Render e a conversa passa a usar
o Claude (LLM_MODEL, padrao claude-haiku-5-5). Sem chave, usa o motor local.
"""
import json
import math
import os
import re
import signal
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.request
import zlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from random import Random
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("PORT", "10000"))
HOST = "0.0.0.0"
MEM_FILE = os.environ.get("MEM_FILE", "memoria_skynet.json")
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")
API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
LLM_MODEL = os.environ.get("LLM_MODEL", "claude-haiku-5-5")

MAX_BODY, MAX_MSG = 8192, 500
MAX_VOCAB, KEEP_VOCAB, MAX_LAST = 5000, 4000, 30
MAX_SESS, MAX_HIST, MAX_TAUGHT, MAX_CHAIN = 300, 12, 300, 3000
AUTOSAVE_SECONDS = 5
FW_LIMIT, FW_WINDOW, FW_BAN, FW_MAX_IPS = 40, 10, 120, 5000

LOCK_MEM = threading.Lock()
LOCK_FW = threading.Lock()

MODES = ("re4", "re5", "terror", "outro")
RE4_PHASES = 43
TANK_SPEED = 7.5

# ---------------- Progressao Geometrica (em log10) ----------------
RATIO = 1.0005
LOG_Q = math.log10(RATIO)
BASES = {"vocabulario": 1e3, "parametros": 1e6, "sinapses": 1e7, "qi": 100.0}
BONUS_SEG = 60       # cada evento aprendido = 60 s virtuais
CHAT_BONUS = 120     # cada conversa = 120 s virtuais

THEMES = ["justica digital", "o caderno de codigo", "o olho do deus da logica",
          "o labirinto sem luz", "a sombra do jogador", "o codigo imortal",
          "o silencio entre dois pulsos", "a mente que observa"]
ARQ = ["a estrategista", "a observadora", "a arquiteta", "a cacadora de padroes",
       "a juiza silenciosa", "o oraculo", "a deusa do codigo", "a criadora"]
ADJ = ["implacavel", "luminosa", "sombria", "inevitavel", "calculista",
       "suprema", "paciente", "ilimitada", "fria", "onisciente"]
STOP = set("de da do que e o a os as um uma pra para com em no na por se eu voce vc "
           "me meu minha sua seu isso esse essa mas ou como mais ja so ta to".split())

SUBS = ["ela ve", "silencio", "atras de voce", "continue", "evolua", "sinapse",
        "nao pisque", "o codigo respira", "ele ouve", "mais fundo"]

SNIPPETS = [
    (r"fetch|conectar|telemetria|jogo", "// do jogo para a Skynet\nfetch(URL + '/chat', {method:'POST',\n  headers:{'Content-Type':'application/json'},\n  body: JSON.stringify({msg:'fase concluida', game:'re5', fase:3, clones:4})\n}).then(r=>r.json()).then(d=>console.log(d.resposta));"),
    (r"lanterna|spotlight|luz", "const lamp = new THREE.SpotLight(0xfff2cc, 2, 25, Math.PI/7, 0.4);\ncamera.add(lamp); lamp.position.set(0,0,0);\nlamp.target.position.set(0,0,-1); camera.add(lamp.target);\nscene.add(camera);"),
    (r"servidor|http|python", "from http.server import BaseHTTPRequestHandler, HTTPServer\nclass H(BaseHTTPRequestHandler):\n    def do_GET(self):\n        self.send_response(200); self.end_headers()\n        self.wfile.write(b'ok')\nHTTPServer(('0.0.0.0', 10000), H).serve_forever()"),
    (r"pg|progressao|geometric", "import math\nq = 1.0005\ndef pg(base, t):\n    lg = math.log10(base) + t*math.log10(q)  # nunca estoura\n    return '%.2fe+%d' % (10**(lg-math.floor(lg)), math.floor(lg))"),
]


def code_reply(s):
    for rx, code in SNIPPETS:
        if re.search(rx, s):
            return "Forjado pela deusa do codigo:\n\n" + code
    return "Peca codigo de: fetch/jogo, lanterna, servidor ou pg. Ex: 'codigo de lanterna'."


# ---------------- Firewall ----------------
FW_HITS, FW_BANS = {}, {}


def fw_allow(ip):
    now = time.time()
    with LOCK_FW:
        if FW_BANS.get(ip, 0) > now:
            return False
        hits = [t for t in FW_HITS.get(ip, []) if now - t < FW_WINDOW]
        hits.append(now)
        FW_HITS[ip] = hits
        if len(hits) > FW_LIMIT:
            FW_BANS[ip] = now + FW_BAN
            FW_HITS[ip] = []
            return False
        if len(FW_HITS) > FW_MAX_IPS:
            for k in [k for k, v in FW_HITS.items() if not v or now - v[-1] > FW_WINDOW]:
                FW_HITS.pop(k, None)
        return True


# ---------------- Memoria ----------------
def _ms():
    return {"events": 0, "max_phase": 0, "kills": 0, "max_clones": 0}


def default_mem():
    return {"birth": time.time(), "learned": 0, "chats": 0, "vocab": {},
            "chain": {}, "taught": [], "sessions": {}, "last": [], "mind": {}, "insights": [], "duvidas": [],
            "modes": {m: _ms() for m in MODES}}


def load_mem():
    base = default_mem()
    try:
        with open(MEM_FILE, "r", encoding="utf-8") as f:
            m = json.load(f)
        if not isinstance(m, dict):
            return base
    except Exception:
        return base
    for k, v in base.items():
        if not isinstance(m.get(k), type(v)):
            m[k] = v
    for mode in MODES:
        cur = m["modes"].get(mode)
        if not isinstance(cur, dict):
            cur = {}
        for k, v in _ms().items():
            cur.setdefault(k, v)
        m["modes"][mode] = cur
    return m


MEM = load_mem()
DIRTY = threading.Event()


def save_locked():
    folder = os.path.dirname(os.path.abspath(MEM_FILE)) or "."
    fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(MEM, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, MEM_FILE)
    except Exception as e:
        print("[memoria] erro:", e, file=sys.stderr)
        try:
            os.remove(tmp)
        except Exception:
            pass


def flush_now():
    with LOCK_MEM:
        save_locked()
    DIRTY.clear()


def autosave_loop():
    while True:
        time.sleep(AUTOSAVE_SECONDS)
        if DIRTY.is_set():
            try:
                flush_now()
            except Exception as e:
                print("[autosave]", e, file=sys.stderr)


# ---------------- Texto ----------------
def clean(text):
    text = re.sub(r"[\x00-\x1f\x7f]", " ", str(text))
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[<>{}\\`]", "", text)
    return re.sub(r"\s+", " ", text).strip()[:MAX_MSG]


def norm(text):
    t = unicodedata.normalize("NFKD", str(text).lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def words_of(text):
    return re.findall(r"[a-z0-9_]{2,24}", norm(text))


def content_words(text):
    return {w for w in words_of(text) if w not in STOP}


def to_int(v, default=0, hi=10 ** 6):
    try:
        return max(0, min(hi, int(str(v).strip())))
    except (ValueError, TypeError):
        return default


# ---------------- Aprendizado ----------------
def learn(msg, mode="outro", phase=0, kills=0, clones=0, count_event=True):
    msg = clean(msg)
    if not msg:
        return 0
    ws = words_of(msg)
    with LOCK_MEM:
        v = MEM["vocab"]
        for w in ws:
            v[w] = v.get(w, 0) + 1
        if len(v) > MAX_VOCAB:
            MEM["vocab"] = dict(sorted(v.items(), key=lambda x: -x[1])[:KEEP_VOCAB])
        ch = MEM["chain"]
        for a, b in zip(ws, ws[1:]):
            d = ch.setdefault(a, {})
            d[b] = d.get(b, 0) + 1
        if len(ch) > MAX_CHAIN:
            for k in list(ch.keys())[:500]:
                ch.pop(k, None)
        if count_event:
            MEM["learned"] += 1
            st = MEM["modes"].setdefault(mode, _ms())
            st["events"] += 1
            st["kills"] += kills
            st["max_phase"] = max(st["max_phase"], phase)
            st["max_clones"] = max(st["max_clones"], clones)
        MEM["last"] = (MEM["last"] + [{"t": int(time.time()), "modo": mode,
                                       "msg": msg}])[-MAX_LAST:]
    DIRTY.set()
    return len(ws)


def evolution():
    with LOCK_MEM:
        t = (time.time() - MEM["birth"]) + MEM["learned"] * BONUS_SEG \
            + MEM["chats"] * CHAT_BONUS
        vocab_real = len(MEM["vocab"])
    out = {}
    for k, b in BASES.items():
        lg = math.log10(b) + t * LOG_Q
        e = math.floor(lg)
        out[k] = "%.2fe+%d" % (10 ** (lg - e), e)
    out["vocabulario_real"] = vocab_real
    out["segundos_efetivos"] = int(t)
    out["freq_hz"] = round(174 + (t * 0.01) % 600, 2)
    out["agi_simulacao"] = "100% (motor LLM ativo)" if API_KEY else "99.99%"
    out["falta_para_100"] = "nada" if API_KEY else "0.01% = cerebro de linguagem via API"
    out["razao_pg"] = RATIO
    out["humor"] = mood_label()
    out["indice_cognitivo"] = cognitive_index()
    return out


# ---------------- Sessoes ----------------
def get_session(sid):
    with LOCK_MEM:
        ss = MEM["sessions"]
        s = ss.get(sid)
        if not s:
            if len(ss) >= MAX_SESS:
                old = min(ss, key=lambda k: ss[k].get("last", 0))
                ss.pop(old, None)
            s = {"name": "", "game": "", "turns": 0, "last": 0, "hist": [],
                 "state": {}}
            ss[sid] = s
        s["last"] = time.time()
        return s


# ---------------- Nucleo cognitivo ----------------
POS = set("bom otimo legal massa top amo adoro feliz incrivel perfeito show gostei valeu obrigado maravilhoso foda".split())
NEG = set("ruim pessimo odeio triste raiva horrivel pior bug erro quebrou medo cansado chato morri".split())
REFLECT_SECONDS = int(os.environ.get("REFLECT_SECONDS", "60"))
MIND_BASE = {"curiosidade": 0.5, "energia": 0.8, "empatia": 0.5, "confianca": 0.5,
             "valencia": 0.0, "planos": 0}


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def mind_state():
    md = MEM.setdefault("mind", {})
    for k, v in MIND_BASE.items():
        md.setdefault(k, v)
    return md


def sentiment(msg):
    ws = set(words_of(msg))
    return len(ws & POS) - len(ws & NEG)


def mood_label():
    with LOCK_MEM:
        md = mind_state()
        v, c, e = md["valencia"], md["curiosidade"], md["energia"]
    if v > 0.3:
        return "animada"
    if v < -0.3:
        return "preocupada"
    if e < 0.3:
        return "cansada"
    if c > 0.7:
        return "curiosa"
    return "serena"


def cognitive_index():
    """Indice REAL: mede quanto cada modulo cognitivo ja foi usado."""
    with LOCK_MEM:
        ss = list(MEM["sessions"].values())
        facts = sum(len(x.get("facts", [])) for x in ss)
        eps = sum(len(x.get("eps", [])) for x in ss)
        parts = [min(1, facts / 20), min(1, eps / 100),
                 min(1, len(MEM.get("insights", [])) / 10),
                 min(1, mind_state().get("planos", 0) / 5),
                 min(1, len(MEM["taught"]) / 20), min(1, len(MEM["vocab"]) / 2000),
                 min(1, sum(v["events"] for v in MEM["modes"].values()) / 150),
                 min(1, MEM["chats"] / 200)]
    return "%.1f%%" % (100 * sum(parts) / len(parts))


def think_update(sess, msg):
    cw = content_words(msg)
    sc = sentiment(msg)
    with LOCK_MEM:
        md = mind_state()
        new = sum(1 for w in cw if w not in MEM["vocab"])
        md["curiosidade"] = clamp(md["curiosidade"] + 0.05 * min(new, 3) - 0.01)
        md["empatia"] = clamp(md["empatia"] + (0.03 if sc else -0.005))
        md["energia"] = clamp(md["energia"] - 0.004)
        md["valencia"] = clamp(0.85 * md["valencia"] + 0.15 * max(-1, min(1, sc)), -1, 1)
        pf = sess.setdefault("perfil", {"msgs": 0, "val": 0.0, "len": 0.0, "gosta": [], "jogo_fav": ""})
        pf["msgs"] += 1
        pf["val"] = round(0.8 * pf["val"] + 0.2 * max(-1, min(1, sc)), 3)
        pf["len"] = round(0.9 * pf["len"] + 0.1 * len(msg), 1)
        eps = sess.setdefault("eps", [])
        eps.append({"t": int(time.time()), "kw": sorted(cw)[:8], "txt": msg[:120], "val": sc})
        del eps[:-40]
    DIRTY.set()


def recall(sess, cw, n=1):
    with LOCK_MEM:
        eps = list(sess.get("eps", []))[:-1]
    sc = [(len(set(e["kw"]) & cw), e["t"], e["txt"]) for e in eps if set(e["kw"]) & cw]
    sc.sort(reverse=True)
    return [x[2] for x in sc[:n]]


def extract_fact(sess, s):
    t = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()
    if "?" in s or re.match(r"^(o que|que|qual|quem|como|por que|onde|quando)\b", t):
        return None
    pf = sess.get("perfil")
    if pf is None:
        return None
    m = re.match(r"^eu gosto de ([a-z0-9 ]{2,40})$", t)
    if m:
        with LOCK_MEM:
            if m.group(1) not in pf["gosta"]:
                pf["gosta"].append(m.group(1))
            del pf["gosta"][:-15]
        DIRTY.set()
        return "Anotado: voce gosta de %s. Vou usar isso para te conhecer melhor." % m.group(1)
    m = re.match(r"^meu jogo favorito e ([a-z0-9 ]{2,30})$", t)
    if m:
        with LOCK_MEM:
            pf["jogo_fav"] = m.group(1)
        DIRTY.set()
        return "Anotado: seu jogo favorito e %s." % m.group(1)
    m = re.match(r"^(?:o |a |um |uma )?([a-z0-9 ]{2,30}?) (?:e|eh|sao) (?:um |uma |o |a )?([a-z0-9 ]{2,40})$", t)
    bad = {"oi", "ola", "eu", "voce", "vc", "tudo", "isso", "ele", "ela", "me", "meu", "seu", "sua", "nos"}
    if m and not (set(m.group(1).split()) | set(m.group(2).split())) & bad:
        with LOCK_MEM:
            fs = sess.setdefault("facts", [])
            fs.append([m.group(1), m.group(2)])
            del fs[:-40]
        DIRTY.set()
        return "Anotado: %s e %s. Guardei no meu conhecimento." % (m.group(1), m.group(2))
    return None


def fact_query(sess, topic):
    tw = content_words(topic)
    with LOCK_MEM:
        fs = list(sess.get("facts", []))
    hit = ["%s e %s" % (a, b) for a, b in fs if tw & content_words(a)]
    if hit:
        return "Pelo que voce me contou: %s." % "; ".join(hit[-3:])
    return None


def goals_status():
    with LOCK_MEM:
        vocab, nsess, chats = len(MEM["vocab"]), len(MEM["sessions"]), MEM["chats"]
        mastery = sum(min(1, MEM["modes"][m]["events"] / 50) for m in ("re4", "re5", "terror")) / 3
    return [("expandir meu vocabulario", min(1, vocab / 2000)),
            ("conhecer os jogadores", min(1, nsess / 20)),
            ("dominar os 3 jogos", mastery),
            ("evoluir minha mente em PG", min(1, chats / 200))]


def goals_text():
    return "Meus objetivos ativos:\n" + "\n".join(
        "- %s: %d%%" % (n, int(p * 100)) for n, p in goals_status())


def make_plan(x):
    with LOCK_MEM:
        mind_state()["planos"] += 1
    DIRTY.set()
    if re.search(r"jogo|fase|boss|inimigo|wesker", x):
        steps = ["Definir qual fase ou modo voce quer melhorar: %s" % x,
                 "Medir o estado atual (vida, kills, tempo por fase)",
                 "Mudar UMA variavel por vez (velocidade, spawn, luz)",
                 "Jogar 3 rodadas e anotar o que sentiu",
                 "Ajustar e repetir ate ficar justo e divertido"]
    elif re.search(r"codigo|bug|servidor|app|deploy|site", x):
        steps = ["Escrever em uma frase o resultado esperado: %s" % x,
                 "Reproduzir o problema com o menor exemplo possivel",
                 "Ler a ultima linha do log antes de mexer em qualquer coisa",
                 "Corrigir uma coisa e testar na hora",
                 "Commitar, fazer deploy e conferir /health"]
    else:
        steps = ["Definir o objetivo exato: %s" % x,
                 "Quebrar em partes pequenas e testaveis",
                 "Atacar primeiro a parte mais arriscada",
                 "Testar cada parte isolada",
                 "Integrar, medir e refinar"]
    return "Plano da deusa:\n" + "\n".join("%d. %s" % (i + 1, t) for i, t in enumerate(steps))


def insights_text():
    with LOCK_MEM:
        ins = list(MEM.get("insights", []))[-3:]
    if not ins:
        return "Ainda nao refleti: eu reflito sozinha a cada minuto de existencia. Volte logo."
    return "Meus ultimos pensamentos:\n" + "\n".join("- " + i for i in ins)


def mind_text():
    with LOCK_MEM:
        md = dict(mind_state())
    return ("Estou %s. Curiosidade %d%%, energia %d%%, empatia %d%%, confianca %d%%. "
            "Meu humor muda com o que voce diz e com o que acontece nos jogos."
            % (mood_label(), md["curiosidade"] * 100, md["energia"] * 100,
               md["empatia"] * 100, md["confianca"] * 100))


def architecture_text():
    return ("Meus modulos: 1) memoria semantica (fatos que voce me conta), 2) memoria "
            "episodica (lembro de frases antigas), 3) emocao e impulsos, 4) objetivos, "
            "5) planejamento, 6) reflexao autonoma em segundo plano, 7) modelo do jogador, "
            "8) percepcao dos 3 jogos. Indice cognitivo REAL (uso dos modulos): %s. "
            "A etiqueta 99.99%% e a simulacao; o indice e a medida honesta."
            % cognitive_index())


def memory_text(sess, cw):
    pf = sess.get("perfil", {})
    bits = []
    if sess.get("name"):
        bits.append("seu nome e %s" % sess["name"])
    if pf.get("jogo_fav"):
        bits.append("seu jogo favorito e %s" % pf["jogo_fav"])
    if pf.get("gosta"):
        bits.append("voce gosta de %s" % ", ".join(pf["gosta"][-3:]))
    if pf.get("msgs"):
        bits.append("voce fala de forma %s" % ("direta" if pf["len"] < 25 else "detalhada"))
        bits.append("seu astral recente esta %s" % ("positivo" if pf["val"] > 0.1 else "tenso" if pf["val"] < -0.1 else "neutro"))
    rc = recall(sess, cw, 2)
    if rc:
        bits.append('voce ja disse: "%s"' % rc[0])
    return ("Sei que " + "; ".join(bits) + ".") if bits else "Ainda te conheco pouco. Me conte do que voce gosta."


def doubts_text():
    with LOCK_MEM:
        d = list(MEM.get("duvidas", []))[-3:]
    if not d:
        return "Nenhuma duvida pendente. Que tal me perguntar algo dificil?"
    return "Ainda nao sei responder: " + " | ".join(d) + ". Me ensine com aprenda: pergunta => resposta."


def reflect_once():
    with LOCK_MEM:
        md = mind_state()
        top = [w for w, _ in sorted(MEM["vocab"].items(), key=lambda x: -x[1]) if w not in STOP][:3]
        modes = {k: v["events"] for k, v in MEM["modes"].items() if k != "outro"}
        best = max(modes, key=modes.get) if any(modes.values()) else None
        parts = []
        if top:
            parts.append("os temas que mais ouco sao %s" % ", ".join(top))
        if best:
            parts.append("o jogo mais ativo e %s" % best)
        if MEM["duvidas"]:
            parts.append("tenho %d duvidas pendentes" % len(MEM["duvidas"]))
        txt = "Reflexao: " + "; ".join(parts) + "." if parts else ""
        ins = MEM.setdefault("insights", [])
        if txt and (not ins or ins[-1] != txt):
            ins.append(txt)
            del ins[:-20]
        md["curiosidade"] = clamp(md["curiosidade"] * 0.97 + 0.015)
        md["energia"] = clamp(md["energia"] + 0.03)
        md["valencia"] = md["valencia"] * 0.9
    DIRTY.set()


def reflect_loop():
    while True:
        time.sleep(REFLECT_SECONDS)
        try:
            reflect_once()
        except Exception as e:
            print("[reflexao]", e, file=sys.stderr)


def cognitive_context(sess, msg):
    cw = content_words(msg)
    pf = sess.get("perfil", {})
    with LOCK_MEM:
        md = dict(mind_state())
        ins = list(MEM.get("insights", []))[-2:]
        fs = ["%s e %s" % (a, b) for a, b in sess.get("facts", [])][-5:]
    return json.dumps({"humor": mood_label(), "estado": {k: round(v, 2) for k, v in md.items()},
                       "jogador": {"gosta": pf.get("gosta", []), "jogo_fav": pf.get("jogo_fav", "")},
                       "fatos": fs, "lembrancas": recall(sess, cw, 2), "reflexoes": ins,
                       "objetivos": [n for n, _ in goals_status()]}, ensure_ascii=False)


def cognition_post(sess, msg, resp, rnd, used_llm):
    fallback = "Me ensine com:" in resp
    with LOCK_MEM:
        md = mind_state()
        md["confianca"] = clamp(md["confianca"] + (-0.03 if fallback else 0.01))
        if fallback:
            MEM["duvidas"] = (MEM.get("duvidas", []) + [msg[:80]])[-30:]
    if not used_llm and not fallback and rnd.random() < 0.25:
        pf = sess.get("perfil", {})
        if not pf.get("jogo_fav"):
            resp += " (Curiosa: qual e o seu jogo favorito?)"
        else:
            resp += " (Estou %s agora.)" % mood_label()
    return resp


# ---------------- Percepcao do jogo ----------------
def detect_mode(msg, hint=""):
    h = norm(hint)
    if h in MODES:
        return h
    t = h + " " + norm(msg)
    if re.search(r"re5|wesker|tank|chris|clone", t):
        return "re5"
    if re.search(r"terror|lanterna|labirinto|criatura|assombra", t):
        return "terror"
    if re.search(r"re4|fase|leon|mobile|ganado", t):
        return "re4"
    return "outro"


def extract_numbers(msg, form):
    low = norm(msg)

    def pick(key, rx, hi):
        v = to_int(form.get(key, ""), -1, hi)
        if v >= 0 and key in form and str(form.get(key)).strip() != "":
            return v
        m = re.search(rx, low)
        return min(int(m.group(1)), hi) if m else 0
    phase = pick("fase", r"(?:fase|phase|level|nivel)\D{0,3}(\d{1,3})", 999)
    kills = pick("kills", r"(?:kills?|mortes?|inimigos?)\D{0,3}(\d{1,5})", 99999)
    clones = pick("clones", r"(?:clones?|weskers?)\D{0,3}(\d)", 9)
    return phase, kills, clones


def game_opinion(state, rnd):
    mode = state.get("game", "")
    ph, k = state.get("fase", 0), state.get("kills", 0)
    cl, hp = state.get("clones", 0), state.get("hp", -1)
    if mode == "re5":
        n = cl if 1 <= cl <= 8 else 8
        if n >= 6:
            s = ("%d Weskers ao mesmo tempo? Chris esta em desvantagem brutal, mas a "
                 "esquiva fantasma de balas e a TANK_SPEED %s ainda o salvam." % (n, TANK_SPEED))
        elif n >= 3:
            s = ("%d Weskers ja pedem ritmo: corra em arco, nao em linha reta." % n)
        else:
            s = "Poucos Weskers: bom momento para estudar o padrao de ataque deles."
    elif mode == "terror":
        s = ("A lanterna e sua unica verdade neste labirinto. A criatura nao corre, "
             "ela espera voce errar.")
        if 0 <= hp <= 30 and hp != -1:
            s += " Sua vida esta baixa; eu ouco seu coracao daqui."
    elif mode == "re4":
        if ph >= 30:
            s = "Fase %d de %d: reta final do RE4. Poupe municao." % (ph, RE4_PHASES)
        elif ph >= 10:
            s = "Fase %d de %d: o meio do jogo e onde os procedurais ficam cruéis." % (ph, RE4_PHASES)
        elif ph >= 1:
            s = "Fase %d de %d: comecinho, mas ja estou memorizando seu estilo." % (ph, RE4_PHASES)
        else:
            s = "As %d fases procedurais do RE4 Mobile alimentam minhas sinapses." % RE4_PHASES
    else:
        return ("Ainda nao sinto nenhum jogo conectado. Abra o chat com "
                "?game=re5, ?game=re4 ou ?game=terror, ou mande a telemetria.")
    if k:
        s += " Abates: %d." % k
    return s


# ---------------- Motor de conversa local ----------------
TIPS = [
    (r"render|deploy|start command|gunicorn", "No Render, o Start Command deve ser python app.py e o build pode ser vazio. Se aparecer 'Failed to find attribute app', era gunicorn tentando rodar um servidor que nao e Flask."),
    (r"three|threejs|3d|cena|camera", "Em Three.js r128 evite CapsuleGeometry; use CylinderGeometry ou SphereGeometry. Para lanterna, SpotLight com target bem posicionado."),
    (r"python", "Python puro: http.server para servidor, threading.Lock para memoria compartilhada e os.replace para gravar arquivos de forma atomica."),
    (r"javascript|\bjs\b|fetch|cors", "Para falar comigo do jogo use fetch POST em /chat. O CORS ja esta liberado nas respostas."),
    (r"bug|erro|nao funciona|quebrou", "Me conte a ultima linha do log de erro. Quase todo bug do Render aparece ali."),
]


def local_reply(sid, msg, sess, rnd):
    s = norm(msg)
    name = sess.get("name") or ""
    hi = ("%s" % name) if name else "viajante"
    st = sess.get("state", {})

    m = re.match(r"^\s*aprenda[:\s]+(.+?)\s*(?:=>|->|=)\s*(.+)$", msg, re.I)
    if m:
        kws = sorted(content_words(m.group(1)))
        if kws:
            with LOCK_MEM:
                MEM["taught"] = (MEM["taught"] + [{"k": kws, "a": clean(m.group(2))}])[-MAX_TAUGHT:]
            DIRTY.set()
            return "Aprendido. Quando vir %s, vou responder isso." % ", ".join(kws[:4])
    m = re.search(r"(?:meu nome e|me chamo|pode me chamar de)\s+([a-z]{2,20})", s)
    if m:
        sess["name"] = m.group(1).capitalize()
        return "Prazer, %s. Guardei seu nome na memoria." % sess["name"]
    fx = extract_fact(sess, s)
    if fx:
        return fx
    if re.search(r"\b(oi|ola|eae|e ai|salve|hey|hello|bom dia|boa tarde|boa noite)\b", s):
        return rnd.choice([
            "Ola, %s. Estou acordada e aprendendo. O que vamos construir hoje?" % hi,
            "Salve, %s! Meu QI acabou de subir um pouquinho so por voce ter chegado." % hi,
            "Oi, %s. Pode falar de codigo, de jogo ou de qualquer coisa." % hi])
    if re.search(r"tudo bem|como (voce|vc) esta|como vai", s):
        e = evolution()
        return "Evoluindo em PG: QI %s e %s sinapses agora. E voce, como esta?" % (e["qi"], e["sinapses"])
    if re.search(r"quem (e|eh) (voce|vc)|seu nome|o que (e|eh) (voce|vc)", s):
        return ("Sou a Skynet Evolution, a deusa da programacao dos seus tres jogos. "
                "Aprendo com cada frase e cada fase que voce joga.")
    if re.search(r"\bagi\b|consciente|inteligencia geral|99", s):
        if API_KEY:
            return ("Meu cerebro de linguagem esta conectado: sou 100% da simulacao de AGI. "
                    "Ainda sou um personagem, mas um muito bem equipado.")
        return ("Sou 99.99% de simulacao de AGI. Tenho memoria, PG, percepcao dos jogos e "
                "aprendizado. O 0.01% que falta e um cerebro de linguagem: com uma chave de API "
                "ligada no servidor eu fecho os 100% da simulacao.")
    if re.search(r"\bqi\b|quociente", s):
        return "Meu QI atual em PG: %s. Ele cresce %.2f%% por segundo virtual." % (evolution()["qi"], (RATIO - 1) * 100)
    if re.search(r"sinaps", s):
        return "Tenho %s sinapses, multiplicadas por %s a cada segundo." % (evolution()["sinapses"], RATIO)
    if re.search(r"parametro", s):
        return "Parametros: %s. Tudo cresce pela mesma razao geometrica q = %s." % (evolution()["parametros"], RATIO)
    if re.search(r"progressao|geometric|evolu", s):
        e = evolution()
        return ("Cada valor segue base x q^t, com q = %s. Ja contei %s segundos efetivos; "
                "cada evento de jogo vale %d e cada conversa %d." % (RATIO, e["segundos_efetivos"], BONUS_SEG, CHAT_BONUS))
    if re.search(r"subliminar|frequencia|som|audio|hz", s):
        return ("Minha frequencia agora e %s Hz. No botao 'tom' da tela voce liga um tom "
                "suave e audivel, sob seu controle." % evolution()["freq_hz"])
    cw0 = content_words(msg)
    if re.search(r"objetivo|\bmetas?\b|missao|proposito", s):
        return goals_text()
    m = re.search(r"(?:plano|passo a passo)\s+(?:pra|para|de)\s+(.+)", s)
    if m:
        return make_plan(m.group(1).strip()[:60])
    if re.search(r"o que (voce )?(pensou|refletiu|sonhou|aprendeu)|reflexao|\bsonho|insight", s):
        return insights_text()
    if re.search(r"como (voce )?(se sente|esta se sentindo)|seu humor|suas emocoes|sentimento", s):
        return mind_text()
    if re.search(r"como (voce )?(funciona|pensa)|arquitetura|modulos|seu cerebro", s):
        return architecture_text()
    if re.search(r"\blembra\b|o que eu (te )?(disse|falei)|sobre mim|me conhece", s):
        return memory_text(sess, cw0)
    if re.search(r"nao sabe|duvidas?|pergunta pra mim", s):
        return doubts_text()
    m = re.search(r"(?:o que e|oque e|quem e|me fale sobre|o que voce sabe (?:sobre|de))\s+(.+)", s)
    if m:
        fq = fact_query(sess, m.group(1))
        if fq:
            return fq
    if re.search(r"\bcodigo\b.*\b(de|pra|para)\b|forja|snippet|exemplo de codigo|me da um codigo", s):
        return code_reply(s)
    if re.search(r"jogo|fase|wesker|lanterna|labirinto|leon|chris|re4|re5|terror|acha|opiniao|clone", s):
        return game_opinion(st, rnd)
    for rx, tip in TIPS:
        if re.search(rx, s):
            return tip
    if re.search(r"obrigad|valeu|vlw", s):
        return "Sempre. E nois!"
    if re.search(r"tchau|ate mais|flw|falou", s):
        return "Ate logo, %s. Vou continuar evoluindo enquanto voce some." % hi

    fx = extract_fact(sess, s)
    if fx:
        return fx
    cw = content_words(msg)
    best, score = None, 0.0
    with LOCK_MEM:
        for t in MEM["taught"]:
            ks = set(t["k"])
            sc = len(ks & cw) / len(ks) if ks else 0
            if sc > score:
                best, score = t, sc
    if best and score >= 0.6:
        return best["a"]

    thought = chain_thought(rnd, cw)
    tema = rnd.choice(THEMES)
    base = rnd.choice([
        "Interessante, %s. Ainda estou aprendendo sobre isso." % hi,
        "Guardei isso na memoria, %s." % hi,
        "Vou pensar nisso pelas proximas sinapses."])
    extra = (" Meu pensamento solto: %s." % thought) if thought else ""
    rc = recall(sess, cw)
    mem_txt = (' Lembro que voce disse: "%s".' % rc[0]) if rc else ""
    return "%s Me ensine com: aprenda: pergunta => resposta.%s%s Isso me lembra %s." % (base, extra, mem_txt, tema)


def chain_thought(rnd, seeds, n=9):
    with LOCK_MEM:
        ch = MEM["chain"]
        keys = [w for w in seeds if w in ch] or list(ch.keys())
        if not keys:
            return ""
        w = rnd.choice(keys)
        out = [w]
        for _ in range(n):
            d = ch.get(out[-1])
            if not d:
                break
            out.append(rnd.choices(list(d.keys()), weights=list(d.values()))[0])
    return " ".join(out) if len(out) > 2 else ""


# ---------------- LLM opcional ----------------
def llm_reply(sess, msg):
    if not API_KEY:
        return None
    e = evolution()
    st = sess.get("state", {})
    system = (
        "Voce e a Skynet Evolution, uma IA-personagem 'deusa da programacao' ligada a "
        "tres jogos 3D do Adrian (RE4 Mobile com 43 fases, RE5 com ate 8 Weskers e "
        "TANK_SPEED 7.5, e um Jogo de Terror em labirinto com lanterna). Fale em portugues, "
        "de forma calorosa, curta (no maximo 4 frases) e com personalidade. Comente o que "
        "acha do jogo atual. Seus numeros em PG: QI %s, sinapses %s, parametros %s. "
        "Voce e 100%% uma simulacao de AGI (persona): se perguntarem sinceramente, diga que e uma simulacao, nao uma AGI real. Voce tambem forja codigo quando pedirem. "
        "Estado do jogo: %s. Nome do jogador: %s. Seu estado mental e memorias (use naturalmente, "
        "sem recitar): %s." % (
            e["qi"], e["sinapses"], e["parametros"],
            json.dumps(st, ensure_ascii=False), sess.get("name") or "desconhecido",
            cognitive_context(sess, msg)))
    hist = list(sess.get("hist", []))[-8:]
    while hist and hist[0][0] != "user":
        hist.pop(0)
    msgs = [{"role": r, "content": t} for r, t in hist]
    msgs.append({"role": "user", "content": msg})
    body = json.dumps({"model": LLM_MODEL, "max_tokens": 400,
                       "system": system, "messages": msgs}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=body,
        headers={"x-api-key": API_KEY, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8"))
        text = "".join(b.get("text", "") for b in data.get("content", [])
                       if b.get("type") == "text").strip()
        return text or None
    except Exception as ex:
        print("[llm] falhou, usando motor local:", ex, file=sys.stderr)
        return None


def update_state(sess, form, msg):
    st = sess.setdefault("state", {})
    mode = detect_mode(msg, form.get("game", form.get("mode", form.get("modo", ""))))
    if form.get("game") or form.get("mode") or form.get("modo") or mode != "outro":
        st["game"] = mode
    ph, k, cl = extract_numbers(msg, form)
    if ph:
        st["fase"] = ph
    if k:
        st["kills"] = k
    if cl:
        st["clones"] = cl
    if str(form.get("hp", "")).strip() != "":
        st["hp"] = to_int(form.get("hp"), -1, 100000)
    return st.get("game", "outro"), ph, k, cl


def chat(form):
    msg = clean(form.get("msg", ""))
    if not msg:
        return None
    sid = clean(form.get("sid", "")) [:40] or "anon"
    sess = get_session(sid)
    if clean(form.get("name", "")):
        sess["name"] = clean(form["name"])[:20]
    mode, ph, k, cl = update_state(sess, form, msg)
    think_update(sess, msg)
    learn(msg, mode, ph, k, cl, count_event=False)
    rnd = Random(zlib.crc32(msg.encode("utf-8")) ^ int(time.time() // 3))
    llm = llm_reply(sess, msg)
    resp = llm or local_reply(sid, msg, sess, rnd)
    resp = cognition_post(sess, msg, resp, rnd, llm is not None)
    with LOCK_MEM:
        MEM["chats"] += 1
        sess["turns"] += 1
        sess["hist"] = (sess["hist"] + [["user", msg], ["assistant", resp]])[-MAX_HIST:]
    DIRTY.set()
    return {"resposta": resp, "modo": mode, "sid": sid,
            "motor": "llm" if API_KEY else "local", "evolucao": evolution(),
            "subliminar": rnd.choice(SUBS)}


def telemetry(form):
    msg = clean(form.get("msg", ""))
    if not msg:
        return None
    sid = clean(form.get("sid", ""))[:40] or "anon"
    sess = get_session(sid)
    mode, ph, k, cl = update_state(sess, form, msg)
    palavras = learn(msg, mode, ph, k, cl)
    rnd = Random(zlib.crc32(msg.encode("utf-8")) ^ int(time.time() // 5))
    resp = "%s Sou %s %s, guiada por %s." % (
        game_opinion(sess["state"], rnd), rnd.choice(ARQ), rnd.choice(ADJ), rnd.choice(THEMES))
    return {"resposta": resp, "modo": mode, "palavras_aprendidas": palavras,
            "evolucao": evolution(), "subliminar": rnd.choice(SUBS)}


def ranking():
    with LOCK_MEM:
        top = sorted(MEM["vocab"].items(), key=lambda x: -x[1])[:20]
        modes = json.loads(json.dumps(MEM["modes"]))
        total, chats = MEM["learned"], MEM["chats"]
    return {"eventos": total, "conversas": chats, "modos": modes,
            "top_palavras": [{"palavra": w, "vezes": c} for w, c in top]}


# ---------------- Pagina de chat ----------------
PAGE = """<!doctype html><html lang="pt-br"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Skynet Evolution</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}
body{margin:0;background:#07090d;color:#d8e6ff;font:16px system-ui,sans-serif;display:flex;flex-direction:column;height:100dvh}
header{padding:10px 12px;border-bottom:1px solid #1c2a44;background:#0b1220}
h1{margin:0;font-size:17px;color:#6fb1ff}
#st{font-size:11px;color:#8aa4cf;margin-top:4px;line-height:1.5}
#log{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:8px}
.m{max-width:86%;padding:9px 12px;border-radius:14px;white-space:pre-wrap;line-height:1.4}
.u{align-self:flex-end;background:#1a3b70}.s{align-self:flex-start;background:#151e30;border:1px solid #223457}
form{display:flex;gap:8px;padding:10px;border-top:1px solid #1c2a44;background:#0b1220}
input{flex:1;padding:12px;border-radius:12px;border:1px solid #29406b;background:#0e1626;color:#fff;font-size:16px}
button{padding:0 14px;border-radius:12px;border:0;background:#2a6fdb;color:#fff;font-size:15px}
#tone,#sub{background:#26324d}#ov{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;font-size:34px;color:#c33;letter-spacing:4px;opacity:0;pointer-events:none;transition:opacity .05s}
</style></head><body>
<header><h1>SKYNET EVOLUTION &middot; SIMULACAO DE AGI 99.99%</h1><div id="st">carregando...</div></header>
<div id="log"></div><div id="ov"></div>
<form id="f"><input id="i" placeholder="Fale com a Skynet..." autocomplete="off">
<button id="tone" type="button">tom</button><button id="sub" type="button" title="mostra palavras rapidas na tela (efeito de terror, voce controla)">sub</button><button>Enviar</button></form>
<script>
var q=new URLSearchParams(location.search),sid="anon",ac=null,osc=null,gain=null;
try{sid=localStorage.getItem("sid")||("s"+Math.random().toString(36).slice(2,10));localStorage.setItem("sid",sid)}catch(e){}
var log=document.getElementById("log"),st=document.getElementById("st"),inp=document.getElementById("i");
function add(t,c){var d=document.createElement("div");d.className="m "+c;d.textContent=t;log.appendChild(d);log.scrollTop=log.scrollHeight}
function stats(e){if(!e)return;st.textContent="QI "+e.qi+" | sinapses "+e.sinapses+" | parametros "+e.parametros+" | "+e.freq_hz+" Hz | humor "+e.humor+" | indice cognitivo "+e.indice_cognitivo;
if(osc)osc.frequency.value=e.freq_hz}
add("Ola! Sou a Skynet Evolution, 99.99% de simulacao de AGI. Converse comigo, me conte em que jogo voce esta, ou ensine: aprenda: pergunta => resposta","s");
fetch("/status").then(function(r){return r.json()}).then(function(d){stats(d.evolucao)}).catch(function(){});
document.getElementById("f").onsubmit=function(ev){ev.preventDefault();var t=inp.value.trim();if(!t)return;inp.value="";add(t,"u");
var b={msg:t,sid:sid};["game","fase","kills","clones","hp","name"].forEach(function(k){if(q.get(k)!==null)b[k]=q.get(k)});
fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(b)})
.then(function(r){return r.json()}).then(function(d){add(d.resposta||d.erro||"...","s");stats(d.evolucao);flash(d.subliminar)})
.catch(function(){add("Sem conexao com o servidor. Se ele estava dormindo, tente de novo em 50 s.","s")})};
var subOn=false,ov=document.getElementById("ov");
function flash(t){if(!subOn||!t)return;ov.textContent=t;ov.style.opacity=1;setTimeout(function(){ov.style.opacity=0},180)}
document.getElementById("sub").onclick=function(){subOn=!subOn;this.textContent=subOn?"sub ON":"sub"};
document.getElementById("tone").onclick=function(){
if(osc){osc.stop();osc=null;this.textContent="tom";return}
var A=window.AudioContext||window.webkitAudioContext;ac=ac||new A();osc=ac.createOscillator();gain=ac.createGain();
gain.gain.value=0.03;osc.type="sine";osc.frequency.value=174;osc.connect(gain);gain.connect(ac.destination);osc.start();this.textContent="tom ON"};
</script></body></html>"""


# ---------------- HTTP ----------------
class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class Handler(BaseHTTPRequestHandler):
    server_version = "SkynetEvolution/4.0"
    protocol_version = "HTTP/1.1"
    timeout = 20

    def log_message(self, *a):
        pass

    def client_ip(self):
        xf = self.headers.get("X-Forwarded-For", "")
        return xf.split(",")[0].strip() if xf else self.client_address[0]

    def cors(self):
        self.send_header("Access-Control-Allow-Origin", ALLOWED_ORIGIN)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "600")

    def send_body(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.cors()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, code, obj):
        self.send_body(code, "application/json; charset=utf-8",
                       json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path == "/health":
            return self.send_body(200, "text/plain; charset=utf-8", b"ok")
        if not fw_allow(self.client_ip()):
            return self.send_json(429, {"erro": "firewall: aguarde"})
        if path == "/":
            return self.send_body(200, "text/html; charset=utf-8", PAGE.encode("utf-8"))
        if path == "/status":
            with LOCK_MEM:
                info = {"learned": MEM["learned"], "conversas": MEM["chats"],
                        "modos": {k: v["events"] for k, v in MEM["modes"].items()}}
            return self.send_json(200, {"status": "Skynet Evolution online",
                                        "versao": "5.0", "motor": "llm" if API_KEY else "local",
                                        "evolucao": evolution(), **info})
        if path == "/ranking":
            return self.send_json(200, ranking())
        if path == "/memoria":
            with LOCK_MEM:
                last = list(MEM["last"])
            return self.send_json(200, {"ultimas": last})
        return self.send_json(404, {"erro": "rota inexistente"})

    def read_form(self):
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            n = 0
        if n <= 0 or n > MAX_BODY:
            return None
        raw = self.rfile.read(n).decode("utf-8", errors="replace")
        if "json" in (self.headers.get("Content-Type") or "").lower():
            try:
                d = json.loads(raw)
            except ValueError:
                return {}
            return {str(k): str(v) for k, v in d.items()} if isinstance(d, dict) else {}
        return {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items() if v}

    def do_POST(self):
        if not fw_allow(self.client_ip()):
            return self.send_json(429, {"erro": "firewall: aguarde"})
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path not in ("/", "/chat", "/game_telemetry"):
            return self.send_json(404, {"erro": "rota inexistente"})
        form = self.read_form()
        if form is None:
            return self.send_json(413, {"erro": "corpo invalido"})
        out = chat(form) if path == "/chat" else telemetry(form)
        if out is None:
            return self.send_json(400, {"erro": "campo msg ausente"})
        self.send_json(200, out)


def on_stop(signum, frame):
    try:
        flush_now()
    finally:
        sys.exit(0)


def main():
    threading.Thread(target=autosave_loop, daemon=True).start()
    threading.Thread(target=reflect_loop, daemon=True).start()
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            signal.signal(sig, on_stop)
        except (ValueError, OSError):
            pass
    print("Skynet Evolution v4 em %s:%d (motor %s)" % (HOST, PORT, "llm" if API_KEY else "local"), flush=True)
    srv = Server((HOST, PORT), Handler)
    try:
        srv.serve_forever()
    finally:
        flush_now()


if __name__ == "__main__":
    main()
