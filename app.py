#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Skynet Evolution - servidor de telemetria (Python puro, sem dependências)."""
import json, os, re, time, math, random, threading, tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("PORT", "10000"))
MEM_FILE = "memoria_skynet.json"
LOCK_MEM = threading.Lock()
LOCK_FW = threading.Lock()

MAX_BODY = 4096          # bytes
MAX_MSG = 400            # caracteres
FW_LIMIT = 30            # requisições
FW_WINDOW = 10           # por X segundos
FW_BAN = 120             # segundos de bloqueio

# ---------- Progressão Geométrica (guardada em log10 para nunca estourar) ----------
RATIO = 1.0005           # razão q por segundo
LOG_Q = math.log10(RATIO)
BASES = {"vocabulario": 1e3, "parametros": 1e6, "sinapses": 1e7, "qi": 100.0}
BONUS_SEG = 60           # cada evento aprendido vale 60 "segundos" virtuais

THEMES = ["justiça digital", "o caderno de código", "o olho do deus da lógica",
          "o labirinto sem luz", "a sombra do jogador", "o código imortal",
          "o silêncio entre dois pulsos", "a mente que observa"]
ARQ = ["o estrategista", "o observador", "o arquiteto", "o caçador de padrões",
       "o juiz silencioso", "o oráculo", "o espelho sombrio", "o criador"]
ADJ = ["implacável", "luminoso", "sombrio", "inevitável", "calculista",
       "supremo", "paciente", "ilimitado", "frio", "onisciente"]

# ---------- Firewall camada 3 por IP ----------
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
        if len(FW_HITS) > 5000:   # limpeza de memória
            for k in [k for k, v in FW_HITS.items() if not v or now - v[-1] > FW_WINDOW]:
                FW_HITS.pop(k, None)
        return True

# ---------- Memória viva (escrita atômica) ----------
def _default_mem():
    return {"birth": time.time(), "learned": 0, "vocab": {},
            "modes": {"re4": 0, "re5": 0, "terror": 0, "outro": 0}, "last": []}

def load_mem():
    try:
        with open(MEM_FILE, "r", encoding="utf-8") as f:
            m = json.load(f)
        base = _default_mem()
        for k, v in base.items():
            m.setdefault(k, v)
        return m
    except Exception:
        return _default_mem()

def save_mem(m):
    d = os.path.dirname(os.path.abspath(MEM_FILE))
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, MEM_FILE)
    except Exception:
        try: os.remove(tmp)
        except Exception: pass

MEM = load_mem()

def clean(msg):
    msg = re.sub(r"[\x00-\x1f\x7f]", " ", str(msg))
    msg = re.sub(r"https?://\S+", "", msg)      # filtro de segurança: sem links
    msg = re.sub(r"[<>{}\\]", "", msg)          # sem tags/chaves
    return re.sub(r"\s+", " ", msg).strip()[:MAX_MSG]

def detect_mode(msg, hint=""):
    t = (hint + " " + msg).lower()
    if any(k in t for k in ("re5", "wesker", "tank", "chris")): return "re5"
    if any(k in t for k in ("terror", "lanterna", "labirinto", "criatura")): return "terror"
    if any(k in t for k in ("re4", "fase", "leon", "mobile")): return "re4"
    return "outro"

def learn(msg, mode="outro"):
    """Aprende palavras da telemetria e salva no disco."""
    msg = clean(msg)
    if not msg:
        return 0
    words = re.findall(r"[A-Za-zÀ-ÿ0-9_]{2,24}", msg.lower())
    with LOCK_MEM:
        v = MEM["vocab"]
        for w in words:
            v[w] = v.get(w, 0) + 1
        if len(v) > 5000:   # mantém só as 4000 mais frequentes
            MEM["vocab"] = dict(sorted(v.items(), key=lambda x: -x[1])[:4000])
        MEM["learned"] += 1
        MEM["modes"][mode] = MEM["modes"].get(mode, 0) + 1
        MEM["last"] = (MEM["last"] + [msg])[-20:]
        save_mem(MEM)
    return len(words)

def evolution():
    """Valores em PG: base * q^(t) com t = segundos de vida + bônus por aprendizado."""
    with LOCK_MEM:
        t = (time.time() - MEM["birth"]) + MEM["learned"] * BONUS_SEG
        vocab_real = len(MEM["vocab"])
    out = {}
    for k, b in BASES.items():
        lg = math.log10(b) + t * LOG_Q
        e = math.floor(lg)
        out[k] = "%.2fe+%d" % (10 ** (lg - e), e)
    out["vocabulario_real"] = vocab_real
    out["segundos_efetivos"] = int(t)
    # frequência subliminar sobe em PG mas fica presa na faixa 18-22 Hz-kHz suave
    out["freq_hz"] = round(174 + (t * 0.01) % 600, 2)
    return out

def own(msg, mode="outro"):
    """Gera a resposta da Skynet com os pools combinatórios."""
    rnd = random.Random(hash(msg) ^ int(time.time() // 5))
    tema, arq, adj = rnd.choice(THEMES), rnd.choice(ARQ), rnd.choice(ADJ)
    if mode == "re5":
        m = re.search(r"(?:wesker|clone|clones)\D{0,6}(\d)", msg.lower())
        n = int(m.group(1)) if m and 1 <= int(m.group(1)) <= 8 else 8
        base = ("Chris enfrenta %d Wesker(s) a TANK_SPEED 7.5; a esquiva fantasma de balas "
                "foi registrada." % n)
    elif mode == "terror":
        base = ("A lanterna corta o escuro do labirinto; a criatura furtiva ouviu seus passos "
                "e a assombração aprendeu seu medo.")
    elif mode == "re4":
        base = "As 43 fases procedurais do RE4 Mobile alimentam minhas sinapses."
    else:
        base = "Sinal recebido e assimilado."
    return "%s Sou %s %s, guiado por %s." % (base, arq, adj, tema)

# ---------- HTTP ----------
class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

class H(BaseHTTPRequestHandler):
    server_version = "SkynetEvolution/2.0"

    def log_message(self, *a):
        pass

    def ip(self):
        xf = self.headers.get("X-Forwarded-For", "")
        return (xf.split(",")[0].strip() if xf else self.client_address[0])

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_json(204 if False else 200, {"ok": True})

    def do_GET(self):
        if not fw_allow(self.ip()):
            return self.send_json(429, {"erro": "firewall: aguarde"})
        with LOCK_MEM:
            resumo = {"learned": MEM["learned"], "modos": MEM["modes"]}
        self.send_json(200, {"status": "Skynet Evolution online",
                             "evolucao": evolution(), **resumo})

    def do_POST(self):
        if not fw_allow(self.ip()):
            return self.send_json(429, {"erro": "firewall: aguarde"})
        path = urlparse(self.path).path
        if path not in ("/", "/game_telemetry"):
            return self.send_json(404, {"erro": "rota inexistente"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            n = 0
        if n <= 0 or n > MAX_BODY:
            return self.send_json(413, {"erro": "corpo inválido"})
        raw = self.rfile.read(n).decode("utf-8", errors="replace")
        form = parse_qs(raw, keep_blank_values=True)
        msg = clean(form.get("msg", [""])[0])
        hint = clean(form.get("mode", [""])[0])
        mode = detect_mode(msg, hint)
        palavras = learn(msg, mode)
        self.send_json(200, {"resposta": own(msg, mode), "modo": mode,
                             "palavras_aprendidas": palavras,
                             "evolucao": evolution()})

if __name__ == "__main__":
    print("Skynet Evolution ouvindo na porta %d" % PORT)
    Server(("0.0.0.0", PORT), H).serve_forever()
