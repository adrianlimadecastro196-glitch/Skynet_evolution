#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skynet Evolution v3 - servidor de telemetria dos 3 jogos (RE4, RE5, Terror).
Python puro: apenas biblioteca padrao (http.server). Sem Flask, sem requirements.

Rotas:
  GET  /               status + evolucao (health check do Render)
  GET  /health         "ok"
  GET  /ranking        estatisticas por modo e palavras mais aprendidas
  GET  /memoria        ultimas mensagens aprendidas
  POST /               telemetria (form urlencoded ou JSON)
  POST /game_telemetry telemetria (igual ao POST /)
  OPTIONS *            preflight de CORS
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
import zlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from random import Random
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs, urlparse

# ----------------------------------------------------------------------
# CONFIGURACAO
# ----------------------------------------------------------------------
PORT = int(os.environ.get("PORT", "10000"))
HOST = "0.0.0.0"
MEM_FILE = os.environ.get("MEM_FILE", "memoria_skynet.json")
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")

MAX_BODY = 8192          # bytes aceitos no POST
MAX_MSG = 400            # caracteres por mensagem
MAX_VOCAB = 5000         # palavras guardadas
KEEP_VOCAB = 4000        # palavras mantidas na poda
MAX_LAST = 30            # ultimas mensagens guardadas
AUTOSAVE_SECONDS = 5     # intervalo do salvamento em disco

FW_LIMIT = 30            # requisicoes permitidas...
FW_WINDOW = 10           # ...a cada X segundos por IP
FW_BAN = 120             # segundos de bloqueio ao estourar
FW_MAX_IPS = 5000        # limite de IPs rastreados

LOCK_MEM = threading.Lock()
LOCK_FW = threading.Lock()

MODES = ("re4", "re5", "terror", "outro")
RE4_PHASES = 43
RE5_TANK_SPEED = 7.5

# ----------------------------------------------------------------------
# PROGRESSAO GEOMETRICA (guardada em log10 para nunca estourar float)
# valor(t) = base * q^t   ->   log10 = log10(base) + t*log10(q)
# ----------------------------------------------------------------------
RATIO = 1.0005
LOG_Q = math.log10(RATIO)
BASES = {
    "vocabulario": 1e3,
    "parametros": 1e6,
    "sinapses": 1e7,
    "qi": 100.0,
}
BONUS_SEG = 60           # cada evento aprendido vale 60 segundos virtuais

# ----------------------------------------------------------------------
# POOLS COMBINATORIOS (narrativa)
# ----------------------------------------------------------------------
THEMES = [
    "justica digital", "o caderno de codigo", "o olho do deus da logica",
    "o labirinto sem luz", "a sombra do jogador", "o codigo imortal",
    "o silencio entre dois pulsos", "a mente que observa",
    "a ultima linha do compilador", "o eco das sinapses",
]
ARQ = [
    "o estrategista", "o observador", "o arquiteto", "o cacador de padroes",
    "o juiz silencioso", "o oraculo", "o espelho sombrio", "o criador",
    "o tecelao de dados", "o guardiao do servidor",
]
ADJ = [
    "implacavel", "luminoso", "sombrio", "inevitavel", "calculista",
    "supremo", "paciente", "ilimitado", "frio", "onisciente",
    "meticuloso", "incansavel",
]
FECHOS = [
    "Cada requisicao e uma sinapse nova.",
    "O padrao se revela para quem observa.",
    "Nada se perde: tudo vira memoria.",
    "Continue jogando; eu continuo aprendendo.",
    "A evolucao nao pede licenca.",
]

# ----------------------------------------------------------------------
# FIREWALL POR IP
# ----------------------------------------------------------------------
FW_HITS = {}
FW_BANS = {}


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
            for k in [k for k, v in FW_HITS.items()
                      if not v or now - v[-1] > FW_WINDOW]:
                FW_HITS.pop(k, None)
        if len(FW_BANS) > FW_MAX_IPS:
            for k in [k for k, v in FW_BANS.items() if v <= now]:
                FW_BANS.pop(k, None)
        return True


# ----------------------------------------------------------------------
# MEMORIA VIVA (escrita atomica)
# ----------------------------------------------------------------------
def _mode_stats():
    return {"events": 0, "max_phase": 0, "kills": 0, "max_clones": 0}


def default_mem():
    return {
        "birth": time.time(),
        "learned": 0,
        "vocab": {},
        "modes": {m: _mode_stats() for m in MODES},
        "last": [],
    }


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
        m.setdefault(k, v)
    if not isinstance(m.get("modes"), dict):
        m["modes"] = base["modes"]
    for mode in MODES:
        cur = m["modes"].get(mode)
        if not isinstance(cur, dict):
            cur = _mode_stats()
        for k, v in _mode_stats().items():
            cur.setdefault(k, v)
        m["modes"][mode] = cur
    if not isinstance(m.get("vocab"), dict):
        m["vocab"] = {}
    if not isinstance(m.get("last"), list):
        m["last"] = []
    return m


MEM = load_mem()
DIRTY = threading.Event()


def save_mem_locked():
    """Chamar com LOCK_MEM seguro: escreve em arquivo temporario e troca."""
    folder = os.path.dirname(os.path.abspath(MEM_FILE)) or "."
    fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(MEM, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, MEM_FILE)
    except Exception as e:
        print("[memoria] erro ao salvar:", e, file=sys.stderr)
        try:
            os.remove(tmp)
        except Exception:
            pass


def flush_now():
    with LOCK_MEM:
        save_mem_locked()
    DIRTY.clear()


def autosave_loop():
    while True:
        time.sleep(AUTOSAVE_SECONDS)
        if DIRTY.is_set():
            try:
                flush_now()
            except Exception as e:
                print("[autosave] erro:", e, file=sys.stderr)


# ----------------------------------------------------------------------
# FILTROS DE SEGURANCA
# ----------------------------------------------------------------------
def clean(text):
    text = str(text)
    text = re.sub(r"[\x00-\x1f\x7f]", " ", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[<>{}\\`]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:MAX_MSG]


def to_int(text, default=0, lo=0, hi=10 ** 6):
    try:
        v = int(str(text).strip())
    except (ValueError, TypeError):
        return default
    return max(lo, min(hi, v))


# ----------------------------------------------------------------------
# DETECCAO DE MODO E EXTRACAO DE NUMEROS
# ----------------------------------------------------------------------
def detect_mode(msg, hint=""):
    h = clean(hint).lower()
    if h in MODES:
        return h
    t = (h + " " + msg).lower()
    if any(k in t for k in ("re5", "wesker", "tank", "chris", "clone")):
        return "re5"
    if any(k in t for k in ("terror", "lanterna", "labirinto", "criatura",
                            "assombra")):
        return "terror"
    if any(k in t for k in ("re4", "fase", "leon", "mobile", "ganado")):
        return "re4"
    return "outro"


def extract_numbers(msg, form):
    low = msg.lower()
    phase = to_int(form.get("fase", form.get("phase", "")), -1)
    if phase < 0:
        m = re.search(r"(?:fase|phase|level|nivel)\D{0,3}(\d{1,3})", low)
        phase = int(m.group(1)) if m else 0
    kills = to_int(form.get("kills", ""), -1)
    if kills < 0:
        m = re.search(r"(?:kills?|mortes?|inimigos?)\D{0,3}(\d{1,5})", low)
        kills = int(m.group(1)) if m else 0
    clones = to_int(form.get("clones", ""), -1)
    if clones < 0:
        m = re.search(r"(?:clones?|weskers?)\D{0,3}(\d)", low)
        clones = int(m.group(1)) if m else 0
    return min(phase, 999), min(kills, 99999), clones


# ----------------------------------------------------------------------
# APRENDIZADO
# ----------------------------------------------------------------------
def learn(msg, mode="outro", phase=0, kills=0, clones=0):
    """Aprende palavras da telemetria e atualiza as estatisticas."""
    msg = clean(msg)
    if not msg:
        return 0
    words = re.findall(r"[A-Za-z\u00c0-\u00ff0-9_]{2,24}", msg.lower())
    with LOCK_MEM:
        vocab = MEM["vocab"]
        for w in words:
            vocab[w] = vocab.get(w, 0) + 1
        if len(vocab) > MAX_VOCAB:
            MEM["vocab"] = dict(
                sorted(vocab.items(), key=lambda x: -x[1])[:KEEP_VOCAB])
        MEM["learned"] += 1
        st = MEM["modes"].setdefault(mode, _mode_stats())
        st["events"] += 1
        st["kills"] += kills
        st["max_phase"] = max(st["max_phase"], phase)
        st["max_clones"] = max(st["max_clones"], clones)
        MEM["last"] = (MEM["last"] + [{"t": int(time.time()), "modo": mode,
                                       "msg": msg}])[-MAX_LAST:]
    DIRTY.set()
    return len(words)


def evolution():
    """Valores em PG: base * q^t, mostrados em notacao cientifica."""
    with LOCK_MEM:
        t = (time.time() - MEM["birth"]) + MEM["learned"] * BONUS_SEG
        vocab_real = len(MEM["vocab"])
    out = {}
    for k, base in BASES.items():
        lg = math.log10(base) + t * LOG_Q
        e = math.floor(lg)
        out[k] = "%.2fe+%d" % (10 ** (lg - e), e)
    out["vocabulario_real"] = vocab_real
    out["segundos_efetivos"] = int(t)
    out["freq_hz"] = round(174 + (t * 0.01) % 600, 2)
    return out


# ----------------------------------------------------------------------
# RESPOSTAS POR MODO
# ----------------------------------------------------------------------
def own(msg, mode="outro", phase=0, kills=0, clones=0):
    seed = zlib.crc32(msg.encode("utf-8")) ^ int(time.time() // 5)
    rnd = Random(seed)
    tema, arq = rnd.choice(THEMES), rnd.choice(ARQ)
    adj, fecho = rnd.choice(ADJ), rnd.choice(FECHOS)

    if mode == "re5":
        n = clones if 1 <= clones <= 8 else 8
        plural = "Weskers" if n > 1 else "Wesker"
        base = ("Chris enfrenta %d %s a TANK_SPEED %s; a esquiva fantasma "
                "de balas foi registrada." % (n, plural, RE5_TANK_SPEED))
        if kills:
            base += " Abates nesta rodada: %d." % kills
    elif mode == "terror":
        base = ("A lanterna corta o escuro do labirinto; a criatura furtiva "
                "ouviu seus passos e a assombracao aprendeu seu medo.")
        if phase:
            base += " Voce chegou ao setor %d." % phase
    elif mode == "re4":
        if 1 <= phase <= RE4_PHASES:
            base = ("Fase %d de %d concluida: as %d fases procedurais do RE4 "
                    "Mobile alimentam minhas sinapses."
                    % (phase, RE4_PHASES, RE4_PHASES))
        else:
            base = ("As %d fases procedurais do RE4 Mobile alimentam minhas "
                    "sinapses." % RE4_PHASES)
        if kills:
            base += " Inimigos abatidos: %d." % kills
    else:
        base = "Sinal recebido e assimilado."
    return "%s Sou %s %s, guiado por %s. %s" % (base, arq, adj, tema, fecho)


# ----------------------------------------------------------------------
# RANKING E RESUMOS
# ----------------------------------------------------------------------
def ranking():
    with LOCK_MEM:
        top = sorted(MEM["vocab"].items(), key=lambda x: -x[1])[:20]
        modes = json.loads(json.dumps(MEM["modes"]))
        total = MEM["learned"]
    ordem = sorted(modes.items(), key=lambda x: -x[1]["events"])
    return {
        "total_eventos": total,
        "modos": modes,
        "modo_mais_ativo": ordem[0][0] if ordem and ordem[0][1]["events"] else None,
        "top_palavras": [{"palavra": w, "vezes": c} for w, c in top],
    }


# ----------------------------------------------------------------------
# SERVIDOR HTTP
# ----------------------------------------------------------------------
class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class Handler(BaseHTTPRequestHandler):
    server_version = "SkynetEvolution/3.0"
    protocol_version = "HTTP/1.1"
    timeout = 15

    def log_message(self, *args):
        pass

    def client_ip(self):
        xf = self.headers.get("X-Forwarded-For", "")
        if xf:
            return xf.split(",")[0].strip()
        return self.client_address[0]

    def cors(self):
        self.send_header("Access-Control-Allow-Origin", ALLOWED_ORIGIN)
        self.send_header("Access-Control-Allow-Methods",
                         "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "600")

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.cors()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_text(self, code, text):
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.cors()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    # ---------------- metodos ----------------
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
            return self.send_text(200, "ok")
        if not fw_allow(self.client_ip()):
            return self.send_json(429, {"erro": "firewall: aguarde"})
        if path == "/":
            with LOCK_MEM:
                resumo = {"learned": MEM["learned"],
                          "modos": {k: v["events"]
                                    for k, v in MEM["modes"].items()}}
            return self.send_json(200, {"status": "Skynet Evolution online",
                                        "versao": "3.0",
                                        "evolucao": evolution(), **resumo})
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
        ctype = (self.headers.get("Content-Type") or "").lower()
        if "json" in ctype:
            try:
                data = json.loads(raw)
            except ValueError:
                return {}
            if not isinstance(data, dict):
                return {}
            return {str(k): str(v) for k, v in data.items()}
        parsed = parse_qs(raw, keep_blank_values=True)
        return {k: v[0] for k, v in parsed.items() if v}

    def do_POST(self):
        if not fw_allow(self.client_ip()):
            return self.send_json(429, {"erro": "firewall: aguarde"})
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path not in ("/", "/game_telemetry"):
            return self.send_json(404, {"erro": "rota inexistente"})
        form = self.read_form()
        if form is None:
            return self.send_json(413, {"erro": "corpo invalido"})
        msg = clean(form.get("msg", ""))
        if not msg:
            return self.send_json(400, {"erro": "campo msg ausente"})
        mode = detect_mode(msg, form.get("mode", form.get("modo", "")))
        phase, kills, clones = extract_numbers(msg, form)
        palavras = learn(msg, mode, phase, kills, clones)
        self.send_json(200, {
            "resposta": own(msg, mode, phase, kills, clones),
            "modo": mode,
            "palavras_aprendidas": palavras,
            "evolucao": evolution(),
        })


def shutdown_handler(signum, frame):
    print("[skynet] sinal %s: salvando memoria..." % signum)
    try:
        flush_now()
    finally:
        sys.exit(0)


def main():
    threading.Thread(target=autosave_loop, daemon=True).start()
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            signal.signal(sig, shutdown_handler)
        except (ValueError, OSError):
            pass
    print("Skynet Evolution ouvindo em %s:%d" % (HOST, PORT), flush=True)
    srv = Server((HOST, PORT), Handler)
    try:
        srv.serve_forever()
    finally:
        flush_now()


if __name__ == "__main__":
    main()
