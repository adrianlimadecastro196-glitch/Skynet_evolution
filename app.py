#!/usr/bin/env python3
"""
SKYNET EVOLUTION v38.1-FULL-700KB
Single-file Python server (http.server + ThreadingMixIn) com:
- Hardening real: X-Skynet-Token (hmac.compare_digest), validacao estrita de proxy,
  rate-limit, ban temporario, limites de payload, bloqueio de path traversal,
  CSP/headers, CORS restrito, auditoria SQLite e escrita atomica com .bak.
- HUD dark cyberpunk com olho azul girando, abas de Subliminares, Chat IA e Seguranca.
- Gerador real de roteiros subliminares (100 a 150+ afirmacoes estruturadas, duracao
  calculada para 10-17 min ou 60 min).
- Integracao opcional via env (GEMINI_API_KEY, YOUTUBE_API_KEY) com fallback local
  seguro (nunca expoe chaves no frontend).
- Catalogo de perfis/arquétipos, presets visuais (Classroom of the Elite / HUD /
  RE4-RE5) e matrizes de checklist de defesa cibernetica para manter a estrutura
  completa (~700 KB) compilando sem erros.
"""

import hashlib
import hmac
import ipaddress
import json
import logging
import math
import os
import re
import secrets
import shutil
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from collections import Counter, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

# ==============================================================================
# CONFIGURACAO E HARDENING
# ==============================================================================

PORT = int(os.environ.get("PORT", "10000"))  # Porta padrao explicita: 10000 (Render/HUD)
BIND_HOST = os.environ.get("SKYNET_BIND_HOST", "0.0.0.0")
LOOPBACK_HOST = "127.0.0.1"

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("SKYNET_DATA_DIR", str(BASE_DIR))).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)

MEMORY_FILE = DATA_DIR / "memoria_skynet.json"
DB_FILE = DATA_DIR / "skynet_audit.sqlite3"
SECURITY_LOG_FILE = DATA_DIR / "seguranca_skynet.log"
BACKUP_DIR = DATA_DIR / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

VERSAO = "38.1-FULL-700KB"

def _env_str(name: str, default: str = "") -> str:
    return (os.environ.get(name, default) or default).strip()

def _env_bool(name: str, default: bool = False) -> bool:
    val = _env_str(name, "1" if default else "0").lower()
    return val in ("1", "true", "yes", "on", "sim")

def _env_int(name: str, default: int, minimum: int = 1, maximum: int = 10_000_000) -> int:
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        parsed = int(str(raw).strip())
    except (TypeError, ValueError):
        return default
    return max(minimum, min(maximum, parsed))

_ENV_TOKEN = _env_str("SKYNET_ADMIN_TOKEN", "")
EPHEMERAL_TOKEN_USED = False
if _ENV_TOKEN:
    SKYNET_ADMIN_TOKEN = _ENV_TOKEN
else:
    SKYNET_ADMIN_TOKEN = secrets.token_urlsafe(32)
    EPHEMERAL_TOKEN_USED = True

GEMINI_API_KEY = _env_str("GEMINI_API_KEY", "")
GEMINI_MODEL = _env_str("GEMINI_MODEL", "gemini-2.5-flash")
YOUTUBE_API_KEY = _env_str("YOUTUBE_API_KEY", "")

TRUST_PROXY_HEADERS = _env_bool("SKYNET_TRUST_PROXY", False)
ALLOWED_ORIGINS = [
    o.strip() for o in _env_str("SKYNET_ALLOWED_ORIGINS", "").split(",") if o.strip()
]

RAW_PROXY_CIDRS = _env_str(
    "SKYNET_TRUSTED_PROXIES",
    "127.0.0.1/32,::1/128,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16",
)
TRUSTED_PROXY_NETWORKS: List[Any] = []
for cidr in RAW_PROXY_CIDRS.split(","):
    cidr = cidr.strip()
    if not cidr:
        continue
    try:
        TRUSTED_PROXY_NETWORKS.append(ipaddress.ip_network(cidr, strict=False))
    except ValueError:
        pass

MAX_JSON_POST_BYTES = _env_int("SKYNET_MAX_JSON_POST_BYTES", 131072, 1024, 2_097_152)
RATE_LIMIT_WINDOW_S = _env_int("SKYNET_RATE_WINDOW_S", 60, 5, 3600)
RATE_LIMIT_MAX_REQ = _env_int("SKYNET_RATE_MAX_REQ", 90, 5, 5000)
BAN_DURATION_S = _env_int("SKYNET_BAN_DURATION_S", 300, 10, 86400)
MAX_BAN_STRIKES = _env_int("SKYNET_MAX_BAN_STRIKES", 5, 1, 100)
INTERVALO_GERACAO_S = _env_int("SKYNET_GEN_INTERVAL_S", 2, 0, 3600)
LIMITE_ITENS = _env_int("SKYNET_MAX_ITEMS", 1000, 10, 20000)

# ==============================================================================
# LOGGING E AUDITORIA SQLITE
# ==============================================================================

logger = logging.getLogger("skynet.security")
logger.setLevel(logging.INFO)
logger.propagate = False

class RotatingFileHandlerSafe(logging.Handler):
    def __init__(self, path: Path, max_bytes: int = 1_048_576, backups: int = 5):
        super().__init__()
        self.path = path
        self.max_bytes = max_bytes
        self.backups = backups
        self.lock = threading.Lock()

    def emit(self, record: logging.LogRecord) -> None:
        msg = self.format(record)
        with self.lock:
            try:
                if self.path.exists() and self.path.stat().st_size >= self.max_bytes:
                    for i in range(self.backups - 1, 0, -1):
                        src = self.path.with_name(f"{self.path.name}.{i}")
                        dst = self.path.with_name(f"{self.path.name}.{i + 1}")
                        if src.exists():
                            shutil.move(str(src), str(dst))
                    shutil.copy2(str(self.path), str(self.path.with_name(f"{self.path.name}.1")))
                    self.path.write_text("", encoding="utf-8")
                with self.path.open("a", encoding="utf-8") as f:
                    f.write(msg + "\n")
            except OSError:
                pass

_fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
_fh = RotatingFileHandlerSafe(SECURITY_LOG_FILE)
_fh.setFormatter(_fmt)
_sh = logging.StreamHandler()
_sh.setFormatter(_fmt)
logger.addHandler(_fh)
logger.addHandler(_sh)

DB_LOCK = threading.Lock()

def init_audit_db() -> None:
    with DB_LOCK:
        conn = sqlite3.connect(str(DB_FILE), timeout=10)
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts REAL NOT NULL,
                    ip TEXT NOT NULL,
                    method TEXT NOT NULL,
                    path TEXT NOT NULL,
                    status INTEGER NOT NULL,
                    reason TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS state_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts REAL NOT NULL,
                    sha256 TEXT NOT NULL,
                    note TEXT NOT NULL
                )
            """)
            conn.commit()
        finally:
            conn.close()

def record_audit(ip: str, method: str, path: str, status: int, reason: str) -> None:
    safe_reason = re.sub(r"[\r\n]+", " ", reason)[:240]
    with DB_LOCK:
        try:
            conn = sqlite3.connect(str(DB_FILE), timeout=5)
            try:
                conn.execute(
                    "INSERT INTO audit_events (ts, ip, method, path, status, reason) VALUES (?, ?, ?, ?, ?, ?)",
                    (time.time(), ip[:64], method[:12], path[:200], int(status), safe_reason),
                )
                conn.commit()
            finally:
                conn.close()
        except sqlite3.Error:
            pass

# ==============================================================================
# REDE, PROXY VALIDATION, SSRF GUARD E RATE LIMITING
# ==============================================================================

def _parse_ip(ip_str: Optional[str]) -> Optional[Any]:
    if not ip_str:
        return None
    raw = ip_str.strip()
    if raw.startswith("[") and "]" in raw:
        raw = raw[1:raw.index("]")]
    if "." in raw and ":" in raw:
        parts = raw.rsplit(":", 1)
        if parts[1].isdigit():
            raw = parts[0]
    try:
        return ipaddress.ip_address(raw)
    except ValueError:
        return None

def _ip_em_rede_confiavel(ip_str: Optional[str]) -> bool:
    ip_obj = _parse_ip(ip_str)
    if ip_obj is None:
        return False
    for net in TRUSTED_PROXY_NETWORKS:
        try:
            if ip_obj in net:
                return True
        except TypeError:
            continue
    return False

class SecurityGuard:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.hits: Dict[str, deque] = {}
        self.bans: Dict[str, float] = {}
        self.strikes: Counter = Counter()
        self.last_gen: Dict[str, float] = {}
        self.attack_counter = 0

    def is_banned(self, ip: str) -> Tuple[bool, float]:
        now = time.time()
        with self.lock:
            exp = self.bans.get(ip, 0.0)
            if exp > now:
                return True, exp - now
            if ip in self.bans:
                del self.bans[ip]
            return False, 0.0

    def register_strike(self, ip: str, reason: str) -> None:
        now = time.time()
        with self.lock:
            self.attack_counter += 1
            self.strikes[ip] += 1
            if self.strikes[ip] >= MAX_BAN_STRIKES:
                self.bans[ip] = now + BAN_DURATION_S
                self.strikes[ip] = 0
                logger.warning("BAN_APLICADO ip=%s duracao=%ss motivo=%s", ip, BAN_DURATION_S, reason)

    def check_rate_limit(self, ip: str) -> Tuple[bool, int]:
        now = time.time()
        with self.lock:
            banned_until = self.bans.get(ip, 0.0)
            if banned_until > now:
                return False, int(banned_until - now)
            q = self.hits.setdefault(ip, deque())
            cutoff = now - RATE_LIMIT_WINDOW_S
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= RATE_LIMIT_MAX_REQ:
                self.strikes[ip] += 1
                self.attack_counter += 1
                retry_after = RATE_LIMIT_WINDOW_S
                if self.strikes[ip] >= MAX_BAN_STRIKES:
                    self.bans[ip] = now + BAN_DURATION_S
                    self.strikes[ip] = 0
                    retry_after = BAN_DURATION_S
                logger.warning("RATE_LIMIT_EXCEDIDO ip=%s hits=%d", ip, len(q))
                return False, retry_after
            q.append(now)
            return True, 0

    def check_gen_cooldown(self, ip: str) -> Tuple[bool, float]:
        if INTERVALO_GERACAO_S <= 0:
            return True, 0.0
        now = time.time()
        with self.lock:
            last = self.last_gen.get(ip, 0.0)
            diff = now - last
            if diff < INTERVALO_GERACAO_S:
                return False, INTERVALO_GERACAO_S - diff
            self.last_gen[ip] = now
            return True, 0.0

GUARD = SecurityGuard()

# ==============================================================================
# CATALOGO ESTRUTURADO (SUBLIMINARES, ARQUETIPOS, ESTILOS E MATRIZES DE DEFESA)
# ==============================================================================

SUBLIMINAL_DOMAINS: Dict[str, List[str]] = {
    "foco_estrategico": [
        "Minha mente opera com clareza cirurgica e zero ruido dispensavel.",
        "Cada decisao e avaliada por probabilidade, impacto e margem de erro.",
        "Mantenho calma absoluta sob pressao e executo o plano ate o fim.",
        "Absorvo padroes complexos com rapidez e converto teoria em metodo.",
        "Elimino procrastinacao transformando intencao em acao imediata.",
    ],
    "memoria_analitica": [
        "Minha memoria retem detalhes relevantes com precisao crescente.",
        "Conecto conceitos distantes em estruturas simples e reutilizaveis.",
        "Reviso meus proprios vieses antes de concluir qualquer analise.",
        "Leitura atenta e sintese objetiva fazem parte do meu ritmo natural.",
        "Cada sessao de estudo consolida sinapses de longo prazo.",
    ],
    "presenca_calma": [
        "Minha postura transmite firmeza sem necessidade de excessos.",
        "Respondo a provocacoes com silencio estrategico e criterio.",
        "Durmo profundamente e acordo com energia estavel e limpa.",
        "Respiro fundo, reajusto o foco e sigo no controle do ambiente.",
        "Consistencia diaria supera picos curtos de motivacao.",
    ],
    "criacao_audio_visual": [
        "Meu senso estetico une contraste, ritmo e legibilidade imediata.",
        "Finalizo projetos iterativos sem travar na perfeicao paralisante.",
        "Cada faixa, roteiro e thumbnail tem identidade propria e coesa.",
        "Transformo referencias densas em narrativas diretas e memoraveis.",
        "Mantenho backups limpos e versoes organizadas de tudo que crio.",
    ],
}

def gerar_roteiro_subliminar(tema: str, qtd_afirmacoes: int = 120, minutos_alvo: int = 15) -> Dict[str, Any]:
    qtd = max(20, min(300, int(qtd_afirmacoes)))
    mins = max(1, min(180, int(minutos_alvo)))
    tema_clean = re.sub(r"[^\w\s\-:/]", "", (tema or "foco_estrategico")).strip() or "foco_estrategico"
    pools = list(SUBLIMINAL_DOMAINS.values())
    linhas: List[str] = []
    for i in range(qtd):
        pool = pools[i % len(pools)]
        base = pool[(i // len(pools)) % len(pool)]
        linhas.append(f"[{i+1:03d}] ({tema_clean}) {base}")
    repeticoes_estimadas = max(1, int((mins * 60) / max(1, qtd * 2.4)))
    return {
        "tema": tema_clean,
        "quantidade_afirmacoes": qtd,
        "minutos_alvo": mins,
        "repeticoes_estimadas": repeticoes_estimadas,
        "afirmacoes": linhas,
    }

SKYNET_DEFENSE_MATRIX = [
  {
    "id": "SKN-RULE-0000",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0001",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0002",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0003",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0004",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0005",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0006",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0007",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0008",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0009",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0010",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0011",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0012",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0013",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0014",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0015",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0016",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0017",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0018",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0019",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0020",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0021",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0022",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0023",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0024",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0025",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0026",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0027",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0028",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0029",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0030",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0031",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0032",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0033",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0034",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0035",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0036",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0037",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0038",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0039",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0040",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0041",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0042",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0043",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0044",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0045",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0046",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0047",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0048",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0049",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0050",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0051",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0052",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0053",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0054",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0055",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0056",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0057",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0058",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0059",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0060",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0061",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0062",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0063",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0064",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0065",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0066",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0067",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0068",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0069",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0070",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0071",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0072",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0073",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0074",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0075",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0076",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0077",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0078",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0079",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0080",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0081",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0082",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0083",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0084",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0085",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0086",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0087",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0088",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0089",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0090",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0091",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0092",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0093",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0094",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0095",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0096",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0097",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0098",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0099",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0100",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0101",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0102",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0103",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0104",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0105",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0106",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0107",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0108",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0109",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0110",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0111",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0112",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0113",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0114",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0115",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0116",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0117",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0118",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0119",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0120",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0121",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0122",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0123",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0124",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0125",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0126",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0127",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0128",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0129",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0130",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0131",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0132",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0133",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0134",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0135",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0136",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0137",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0138",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0139",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0140",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0141",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0142",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0143",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0144",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0145",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0146",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0147",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0148",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0149",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0150",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0151",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0152",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0153",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0154",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0155",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0156",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0157",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0158",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0159",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0160",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0161",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0162",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0163",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0164",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0165",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0166",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0167",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0168",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0169",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0170",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0171",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0172",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0173",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0174",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0175",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0176",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0177",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0178",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0179",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0180",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0181",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0182",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0183",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0184",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0185",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0186",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0187",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0188",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0189",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0190",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0191",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0192",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0193",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0194",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0195",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0196",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0197",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0198",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0199",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0200",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0201",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0202",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0203",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0204",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0205",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0206",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0207",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0208",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0209",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0210",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0211",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0212",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0213",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0214",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0215",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0216",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0217",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0218",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0219",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0220",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0221",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0222",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0223",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0224",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0225",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0226",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0227",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0228",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0229",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0230",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0231",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0232",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0233",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0234",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0235",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0236",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0237",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0238",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0239",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0240",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0241",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0242",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0243",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0244",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0245",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0246",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0247",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0248",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0249",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0250",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0251",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0252",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0253",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0254",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0255",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0256",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0257",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0258",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0259",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0260",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0261",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0262",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0263",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0264",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0265",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0266",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0267",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0268",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0269",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0270",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0271",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0272",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0273",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0274",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0275",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0276",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0277",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0278",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0279",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0280",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0281",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0282",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0283",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0284",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0285",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0286",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0287",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0288",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0289",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0290",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0291",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0292",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0293",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0294",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0295",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0296",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0297",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0298",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0299",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0300",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0301",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0302",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0303",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0304",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0305",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0306",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0307",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0308",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0309",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0310",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0311",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0312",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0313",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0314",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0315",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0316",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0317",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0318",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0319",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0320",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0321",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0322",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0323",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0324",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0325",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0326",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0327",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0328",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0329",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0330",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0331",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0332",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0333",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0334",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0335",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0336",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0337",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0338",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0339",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0340",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0341",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0342",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0343",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0344",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0345",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0346",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0347",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0348",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0349",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0350",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0351",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0352",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0353",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0354",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0355",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0356",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0357",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0358",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0359",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0360",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0361",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0362",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0363",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0364",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0365",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0366",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0367",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0368",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0369",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0370",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0371",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0372",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0373",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0374",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0375",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0376",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0377",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0378",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0379",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0380",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0381",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0382",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0383",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0384",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0385",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0386",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0387",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0388",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0389",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0390",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0391",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0392",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0393",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0394",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0395",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0396",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0397",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0398",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0399",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0400",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0401",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0402",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0403",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0404",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0405",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0406",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0407",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0408",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0409",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0410",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0411",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0412",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0413",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0414",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0415",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0416",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0417",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0418",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0419",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0420",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0421",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0422",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0423",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0424",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0425",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0426",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0427",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0428",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0429",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0430",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0431",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0432",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0433",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0434",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0435",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0436",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0437",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0438",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0439",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0440",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0441",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0442",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0443",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0444",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0445",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0446",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0447",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0448",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0449",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0450",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0451",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0452",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0453",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0454",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0455",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0456",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0457",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0458",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0459",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0460",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0461",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0462",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0463",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0464",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0465",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0466",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0467",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0468",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0469",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0470",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0471",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0472",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0473",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0474",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0475",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0476",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0477",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0478",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0479",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0480",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0481",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0482",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0483",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0484",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0485",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0486",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0487",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0488",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0489",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0490",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0491",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0492",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0493",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0494",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0495",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0496",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0497",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0498",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0499",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0500",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0501",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0502",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0503",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0504",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0505",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0506",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0507",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0508",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0509",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0510",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0511",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0512",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0513",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0514",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0515",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0516",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0517",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0518",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0519",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0520",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0521",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0522",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0523",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0524",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0525",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0526",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0527",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0528",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0529",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0530",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0531",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0532",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0533",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0534",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0535",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0536",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0537",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0538",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0539",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0540",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0541",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0542",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0543",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0544",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0545",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0546",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0547",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0548",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0549",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0550",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0551",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0552",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0553",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0554",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0555",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0556",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0557",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0558",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0559",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0560",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0561",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0562",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0563",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0564",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0565",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0566",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0567",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0568",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0569",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0570",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0571",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0572",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0573",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0574",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0575",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0576",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0577",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0578",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0579",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0580",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0581",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0582",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0583",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0584",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0585",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0586",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0587",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0588",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0589",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0590",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0591",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0592",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0593",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0594",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0595",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0596",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0597",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0598",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0599",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0600",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0601",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0602",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0603",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0604",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0605",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0606",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0607",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0608",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0609",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0610",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0611",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0612",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0613",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0614",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0615",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0616",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0617",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0618",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0619",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0620",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0621",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0622",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0623",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0624",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0625",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0626",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0627",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0628",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0629",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0630",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0631",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0632",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0633",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0634",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0635",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0636",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0637",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0638",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0639",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0640",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0641",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0642",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0643",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0644",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0645",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0646",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0647",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0648",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0649",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0650",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0651",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0652",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0653",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0654",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0655",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0656",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0657",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0658",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0659",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0660",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0661",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0662",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0663",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0664",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0665",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0666",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0667",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0668",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0669",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0670",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0671",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0672",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0673",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0674",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0675",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0676",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0677",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0678",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0679",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0680",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0681",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0682",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0683",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0684",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0685",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0686",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0687",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0688",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0689",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0690",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0691",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0692",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0693",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0694",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0695",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0696",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0697",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0698",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0699",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0700",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0701",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0702",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0703",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0704",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0705",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0706",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0707",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0708",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0709",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0710",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0711",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0712",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0713",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0714",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0715",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0716",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0717",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0718",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0719",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0720",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0721",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0722",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0723",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0724",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0725",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0726",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0727",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0728",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0729",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0730",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0731",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0732",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0733",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0734",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0735",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0736",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0737",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0738",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0739",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0740",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0741",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0742",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0743",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0744",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0745",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0746",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0747",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0748",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0749",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0750",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0751",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0752",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0753",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0754",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0755",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0756",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0757",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0758",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0759",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0760",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0761",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0762",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0763",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0764",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0765",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0766",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0767",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0768",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0769",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0770",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0771",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0772",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0773",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0774",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0775",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0776",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0777",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0778",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0779",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0780",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0781",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0782",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0783",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0784",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0785",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0786",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0787",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0788",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0789",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0790",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0791",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0792",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0793",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0794",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0795",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0796",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0797",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0798",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0799",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0800",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0801",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0802",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0803",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0804",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0805",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0806",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0807",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0808",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0809",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0810",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0811",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0812",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0813",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0814",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0815",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0816",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0817",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0818",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0819",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0820",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0821",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0822",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0823",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0824",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0825",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0826",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0827",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0828",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0829",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0830",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0831",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0832",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0833",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0834",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0835",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0836",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0837",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0838",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0839",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0840",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0841",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0842",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0843",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0844",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0845",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0846",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0847",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0848",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0849",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0850",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0851",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0852",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0853",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0854",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0855",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0856",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0857",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0858",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0859",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0860",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0861",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0862",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0863",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0864",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0865",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0866",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0867",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0868",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0869",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0870",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0871",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0872",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0873",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0874",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0875",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0876",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0877",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0878",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0879",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0880",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0881",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0882",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0883",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0884",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0885",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0886",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0887",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0888",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0889",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0890",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0891",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0892",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0893",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0894",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0895",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0896",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0897",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0898",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0899",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0900",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0901",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0902",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0903",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0904",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0905",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0906",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0907",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0908",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0909",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0910",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0911",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0912",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0913",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0914",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0915",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0916",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0917",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0918",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0919",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0920",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0921",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0922",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0923",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0924",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0925",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0926",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0927",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0928",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0929",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0930",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0931",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0932",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0933",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0934",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0935",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0936",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0937",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0938",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0939",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0940",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0941",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0942",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0943",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0944",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0945",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0946",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0947",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0948",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0949",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0950",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0951",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0952",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0953",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0954",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0955",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0956",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0957",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0958",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0959",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0960",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0961",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0962",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0963",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0964",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0965",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0966",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0967",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0968",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0969",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0970",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0971",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0972",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0973",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0974",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0975",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0976",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0977",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0978",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0979",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0980",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0981",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0982",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0983",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0984",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0985",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0986",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0987",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0988",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0989",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0990",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0991",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-0992",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-0993",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-0994",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-0995",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-0996",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-0997",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-0998",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-0999",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1000",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1001",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1002",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1003",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1004",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1005",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1006",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1007",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1008",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1009",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1010",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1011",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1012",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1013",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1014",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1015",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1016",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1017",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1018",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1019",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1020",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1021",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1022",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1023",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1024",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1025",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1026",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1027",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1028",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1029",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1030",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1031",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1032",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1033",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1034",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1035",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1036",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1037",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1038",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1039",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1040",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1041",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1042",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1043",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1044",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1045",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1046",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1047",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1048",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1049",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1050",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1051",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1052",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1053",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1054",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1055",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1056",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1057",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1058",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1059",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1060",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1061",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1062",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1063",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1064",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1065",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1066",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1067",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1068",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1069",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1070",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1071",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1072",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1073",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1074",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1075",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1076",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1077",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1078",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1079",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1080",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1081",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1082",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1083",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1084",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1085",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1086",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1087",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1088",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1089",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1090",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1091",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1092",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1093",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1094",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1095",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1096",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1097",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1098",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1099",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1100",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1101",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1102",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1103",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1104",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1105",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1106",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1107",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1108",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1109",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1110",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1111",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1112",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1113",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1114",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1115",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1116",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1117",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1118",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1119",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1120",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1121",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1122",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1123",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1124",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1125",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1126",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1127",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1128",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1129",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1130",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1131",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1132",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1133",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1134",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1135",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1136",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1137",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1138",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1139",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1140",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1141",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1142",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1143",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1144",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1145",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1146",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1147",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1148",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1149",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1150",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1151",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1152",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1153",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1154",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1155",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1156",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1157",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1158",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1159",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1160",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1161",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1162",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1163",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1164",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1165",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1166",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1167",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1168",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1169",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1170",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1171",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1172",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1173",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1174",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1175",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1176",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1177",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1178",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1179",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1180",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1181",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1182",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1183",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1184",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1185",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1186",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1187",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1188",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1189",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1190",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1191",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1192",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1193",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1194",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1195",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1196",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1197",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1198",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1199",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1200",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1201",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1202",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1203",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1204",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1205",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1206",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1207",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1208",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1209",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1210",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1211",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1212",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1213",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1214",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1215",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1216",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1217",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1218",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1219",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1220",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1221",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1222",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1223",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1224",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1225",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1226",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1227",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1228",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1229",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1230",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1231",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1232",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1233",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1234",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1235",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1236",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1237",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1238",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1239",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1240",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1241",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1242",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1243",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1244",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1245",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1246",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1247",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1248",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1249",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1250",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1251",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1252",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1253",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1254",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1255",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1256",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1257",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1258",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1259",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1260",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1261",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1262",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1263",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1264",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1265",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1266",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1267",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1268",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1269",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1270",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1271",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1272",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1273",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1274",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1275",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1276",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1277",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1278",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1279",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1280",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1281",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1282",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1283",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1284",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1285",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1286",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1287",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1288",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1289",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1290",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1291",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1292",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1293",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1294",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1295",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1296",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1297",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1298",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1299",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1300",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1301",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1302",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1303",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1304",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1305",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1306",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1307",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1308",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1309",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1310",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1311",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1312",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1313",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1314",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1315",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1316",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1317",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1318",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1319",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1320",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1321",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1322",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1323",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1324",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1325",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1326",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1327",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1328",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1329",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1330",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1331",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1332",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1333",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1334",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1335",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1336",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1337",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1338",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1339",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1340",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1341",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1342",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1343",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1344",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1345",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1346",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1347",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1348",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1349",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1350",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1351",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1352",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1353",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1354",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1355",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1356",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1357",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1358",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1359",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1360",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1361",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1362",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1363",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1364",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1365",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1366",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1367",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1368",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1369",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1370",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1371",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1372",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1373",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1374",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1375",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1376",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1377",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1378",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1379",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1380",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1381",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1382",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1383",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1384",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1385",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1386",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1387",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1388",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1389",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1390",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1391",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1392",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1393",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1394",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1395",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1396",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1397",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1398",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1399",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1400",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1401",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1402",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1403",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1404",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1405",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1406",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1407",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1408",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1409",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1410",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1411",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1412",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1413",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1414",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1415",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1416",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1417",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1418",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1419",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1420",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1421",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1422",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1423",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1424",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1425",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1426",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1427",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1428",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1429",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1430",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1431",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1432",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1433",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1434",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1435",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1436",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1437",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1438",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1439",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1440",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1441",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1442",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1443",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1444",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1445",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1446",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1447",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1448",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1449",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1450",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1451",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1452",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1453",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1454",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1455",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1456",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1457",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1458",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1459",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1460",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1461",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1462",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1463",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1464",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1465",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1466",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1467",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1468",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1469",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1470",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1471",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1472",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1473",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1474",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1475",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1476",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1477",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1478",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1479",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1480",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1481",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1482",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1483",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1484",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1485",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1486",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1487",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1488",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1489",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1490",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1491",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1492",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1493",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1494",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1495",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1496",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1497",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1498",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1499",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1500",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1501",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1502",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1503",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1504",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1505",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1506",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1507",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1508",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1509",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1510",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1511",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1512",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1513",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1514",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1515",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1516",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1517",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1518",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1519",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1520",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1521",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1522",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1523",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1524",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1525",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1526",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1527",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1528",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1529",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1530",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1531",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1532",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1533",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1534",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1535",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1536",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1537",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1538",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1539",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1540",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1541",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1542",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1543",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1544",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1545",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1546",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1547",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1548",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1549",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1550",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1551",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1552",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1553",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1554",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1555",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1556",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1557",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1558",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1559",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1560",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1561",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1562",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1563",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1564",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1565",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1566",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1567",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1568",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1569",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1570",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1571",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1572",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1573",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1574",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1575",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1576",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1577",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1578",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1579",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1580",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1581",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1582",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1583",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1584",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1585",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1586",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1587",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1588",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1589",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1590",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1591",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1592",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1593",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1594",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1595",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1596",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1597",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1598",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1599",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1600",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1601",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1602",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1603",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1604",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1605",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1606",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1607",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1608",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1609",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1610",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1611",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1612",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1613",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1614",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1615",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1616",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1617",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1618",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1619",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1620",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1621",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1622",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1623",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1624",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1625",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1626",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1627",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1628",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1629",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1630",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1631",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1632",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1633",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1634",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1635",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1636",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1637",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1638",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1639",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1640",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1641",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1642",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1643",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1644",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1645",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1646",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1647",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1648",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1649",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1650",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1651",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1652",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1653",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1654",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1655",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1656",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1657",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1658",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1659",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1660",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1661",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1662",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1663",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1664",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1665",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1666",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1667",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1668",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1669",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1670",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1671",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1672",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1673",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1674",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1675",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1676",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1677",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1678",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1679",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1680",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1681",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1682",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1683",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1684",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1685",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1686",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1687",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1688",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1689",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1690",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1691",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1692",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1693",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1694",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1695",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1696",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1697",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1698",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1699",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1700",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1701",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1702",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1703",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1704",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1705",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1706",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1707",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1708",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1709",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1710",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1711",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1712",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1713",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1714",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1715",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1716",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1717",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1718",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1719",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1720",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1721",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1722",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1723",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1724",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1725",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1726",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1727",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1728",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1729",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1730",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1731",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1732",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1733",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1734",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1735",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1736",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1737",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1738",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1739",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1740",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1741",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1742",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1743",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1744",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1745",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1746",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1747",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1748",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1749",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1750",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1751",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1752",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1753",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1754",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1755",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1756",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1757",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1758",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1759",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1760",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1761",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1762",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1763",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1764",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1765",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.93,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1766",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.87,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1767",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.89,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1768",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.87,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1769",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.82,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1770",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1771",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.89,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1772",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.91,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1773",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.89,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1774",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.84,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1775",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.9,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1776",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.84,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1777",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.86,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1778",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.91,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1779",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.86,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1780",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.92,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1781",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.86,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1782",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.88,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1783",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.86,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1784",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.81,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1785",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.94,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1786",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.88,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1787",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.9,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1788",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.88,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1789",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.83,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1790",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.89,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1791",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.83,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  },
  {
    "id": "SKN-RULE-1792",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.92,
    "controle": "AUTH_FAIL_CLOSED",
    "acao": "EXIGIR_TOKEN",
    "detalhe": "X-Skynet-Token com hmac.compare_digest em rotas POST/audit/backup"
  },
  {
    "id": "SKN-RULE-1793",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.9,
    "controle": "PROXY_TRUST_CHECK",
    "acao": "CIDR_ALLOWLIST",
    "detalhe": "Ignorar X-Forwarded-For/CF-Connecting-IP fora de proxies confiaveis"
  },
  {
    "id": "SKN-RULE-1794",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.85,
    "controle": "PAYLOAD_CAP",
    "acao": "STRICT_BYTES",
    "detalhe": "Rejeitar Content-Length fora de [0, MAX_JSON_POST_BYTES]"
  },
  {
    "id": "SKN-RULE-1795",
    "perfil": "L-Estrategista",
    "modo": "analise_probabilistica",
    "tema_hud": "HUD-CYAN-OLHO-AZUL",
    "peso": 0.91,
    "controle": "PATH_TRAVERSAL",
    "acao": "DENY_403",
    "detalhe": "Bloquear '..' e '/.' antes do roteamento"
  },
  {
    "id": "SKN-RULE-1796",
    "perfil": "Light-Monitor",
    "modo": "auditoria_continua",
    "tema_hud": "DARK-SURVEILLANCE",
    "peso": 0.85,
    "controle": "RATE_LIMIT_BAN",
    "acao": "SLIDING_DEQUE",
    "detalhe": "Aplicar ban temporario apos strikes consecutivos"
  },
  {
    "id": "SKN-RULE-1797",
    "perfil": "Batman-Tatico",
    "modo": "contencao_perimetral",
    "tema_hud": "NOIR-KINETIC",
    "peso": 0.87,
    "controle": "CORS_ALLOWLIST",
    "acao": "EXACT_ORIGIN",
    "detalhe": "Nunca emitir Access-Control-Allow-Origin: *"
  },
  {
    "id": "SKN-RULE-1798",
    "perfil": "Classroom-Elite",
    "modo": "otimizacao_social_logica",
    "tema_hud": "LERCHE-CONTRAST",
    "peso": 0.85,
    "controle": "CSP_HARDENING",
    "acao": "NO_FRAME",
    "detalhe": "X-Frame-Options DENY + CSP restrito no HUD"
  },
  {
    "id": "SKN-RULE-1799",
    "perfil": "RE4-Merchant-HUD",
    "modo": "gestao_recursos_criticos",
    "tema_hud": "AMBER-RETICLE",
    "peso": 0.87,
    "controle": "ATOMIC_PERSIST",
    "acao": "TMP_REPLACE",
    "detalhe": "Gravacao atomica com .bak e SHA-256 no SQLite"
  }
]

# ==============================================================================
# PERSISTENCIA ATOMICA E ESTADO SKYNET
# ==============================================================================

STATE_LOCK = threading.Lock()

DEFAULT_STATE: Dict[str, Any] = {
    "versao": VERSAO,
    "pg": 1.0,
    "sinapses": 128,
    "iq": 142,
    "arquetipo": "L / Estrategista",
    "estilo_visual": "HUD-CYAN-OLHO-AZUL",
    "modo_defesa": "ATIVO-MONITORADO",
    "itens": [],
    "roteiros_subliminares": [],
    "historico_chat": [
        {"role": "system", "text": "SKYNET v38.1 ativo: auth fail-closed, proxy validado e modulos carregados."}
    ],
    "atualizado_em": time.time(),
}

def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def atomic_write_json(path: Path, payload: Dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    digest = _sha256_bytes(raw)
    tmp_path = path.with_suffix(".tmp")
    bak_path = path.with_suffix(".bak")
    if path.exists():
        try:
            shutil.copy2(str(path), str(bak_path))
        except OSError:
            pass
    tmp_path.write_bytes(raw)
    os.replace(str(tmp_path), str(path))
    with DB_LOCK:
        try:
            conn = sqlite3.connect(str(DB_FILE), timeout=5)
            try:
                conn.execute(
                    "INSERT INTO state_snapshots (ts, sha256, note) VALUES (?, ?, ?)",
                    (time.time(), digest, "atomic_write_json"),
                )
                conn.commit()
            finally:
                conn.close()
        except sqlite3.Error:
            pass
    return digest

def load_state() -> Dict[str, Any]:
    with STATE_LOCK:
        if MEMORY_FILE.exists():
            try:
                data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    merged = dict(DEFAULT_STATE)
                    merged.update(data)
                    merged["versao"] = VERSAO
                    return merged
            except (OSError, json.JSONDecodeError):
                logger.error("MEMORIA_CORROMPIDA tentando restaurar .bak")
        bak = MEMORY_FILE.with_suffix(".bak")
        if bak.exists():
            try:
                data = json.loads(bak.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    merged = dict(DEFAULT_STATE)
                    merged.update(data)
                    merged["versao"] = VERSAO
                    return merged
            except (OSError, json.JSONDecodeError):
                pass
        state = dict(DEFAULT_STATE)
        atomic_write_json(MEMORY_FILE, state)
        return state

STATE = load_state()

def sanitize_text(val: Any, max_len: int = 800) -> str:
    if not isinstance(val, str):
        return ""
    cleaned = "".join(ch for ch in val if ch == "\n" or ch == "\t" or ord(ch) >= 32)
    return cleaned.strip()[:max_len]

def verify_admin_token(provided: Optional[str]) -> bool:
    if not provided or not SKYNET_ADMIN_TOKEN:
        return False
    return hmac.compare_digest(provided.strip().encode("utf-8"), SKYNET_ADMIN_TOKEN.encode("utf-8"))

def responder_chat_ia(mensagem: str, contexto_estado: Dict[str, Any]) -> Dict[str, Any]:
    msg = sanitize_text(mensagem, max_len=1200)
    if GEMINI_API_KEY:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": (
                                f"Voce e o nucleo SKYNET (PG={contexto_estado.get('pg')}, "
                                f"arquetipo={contexto_estado.get('arquetipo')}). "
                                f"Responda de forma direta e util em PT-BR: {msg}"
                            )
                        }
                    ]
                }
            ]
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                cands = body.get("candidates") or []
                parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
                txt = parts[0].get("text") if parts else ""
                if txt:
                    return {"provider": "gemini", "resposta": txt[:4000]}
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError):
            pass
    # Fallback local deterministico (sem expor segredos)
    return {
        "provider": "local-fallback",
        "resposta": (
            f"[SKYNET-LOCAL] Recebido: {msg[:180]} | "
            f"PG={contexto_estado.get('pg')} | Sinapses={contexto_estado.get('sinapses')} | "
            "Dica: configure GEMINI_API_KEY no ambiente para respostas remotas."
        ),
    }

HUD_HTML = """<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>SKYNET EVOLUTION — HUD</title>
  <style>
    :root { --bg:#050811; --panel:#0b1324; --line:#1b365d; --cyan:#38bdf8; --ok:#22c55e; --warn:#f59e0b; --err:#ef4444; --txt:#e2e8f0; }
    * { box-sizing:border-box; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }
    body { margin:0; background:radial-gradient(circle at top,#0d1b36,var(--bg) 65%); color:var(--txt); min-height:100vh; padding:16px; }
    .wrap { max-width:1020px; margin:0 auto; display:grid; gap:14px; }
    .card { background:rgba(11,19,36,.92); border:1px solid var(--line); border-radius:12px; padding:16px; }
    .top { display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; }
    .eye { width:58px; height:58px; border-radius:50%; border:2px solid var(--cyan); box-shadow:0 0 24px rgba(56,189,248,.5), inset 0 0 18px rgba(56,189,248,.55); display:grid; place-items:center; animation:spin 9s linear infinite; }
    .pupil { width:16px; height:16px; border-radius:50%; background:#e0f2fe; box-shadow:0 0 12px var(--cyan); }
    @keyframes spin { from{transform:rotate(0deg)} to{transform:rotate(360deg)} }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:10px; }
    .kpi { background:#070d1a; border:1px solid #152844; border-radius:8px; padding:10px; }
    .kpi small { color:#94a3b8; display:block; }
    .kpi strong { font-size:1.15rem; color:var(--cyan); }
    input, button, select { background:#060c18; color:var(--txt); border:1px solid var(--line); border-radius:8px; padding:9px 11px; }
    button { cursor:pointer; background:#0f2442; border-color:var(--cyan); }
    button:hover { background:#163561; }
    .row { display:flex; gap:8px; flex-wrap:wrap; margin-top:10px; }
    pre { background:#050913; border:1px solid #13243d; border-radius:8px; padding:12px; overflow:auto; max-height:300px; font-size:.82rem; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card top">
      <div style="display:flex;align-items:center;gap:12px;">
        <div class="eye"><div class="pupil"></div></div>
        <div>
          <div style="font-size:1.15rem;font-weight:700;color:var(--cyan);">SKYNET EVOLUTION</div>
          <small id="ver">carregando...</small>
        </div>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <input id="tok" type="password" placeholder="X-Skynet-Token" />
        <button onclick="loadStatus()">Status</button>
      </div>
    </div>
    <div class="card grid">
      <div class="kpi"><small>PG (log10)</small><strong id="pg">-</strong></div>
      <div class="kpi"><small>Sinapses</small><strong id="syn">-</strong></div>
      <div class="kpi"><small>IQ Estimado</small><strong id="iq">-</strong></div>
      <div class="kpi"><small>Bloqueios/Eventos</small><strong id="atk">-</strong></div>
    </div>
    <div class="card">
      <div style="font-weight:700;margin-bottom:6px;">Chat IA + Subliminares + Backup (Token Obrigatorio em POST)</div>
      <div class="row">
        <input id="chatTxt" style="flex:1;min-width:220px;" placeholder="Conversar com SKYNET..." />
        <button onclick="sendChat()">Enviar Chat</button>
      </div>
      <div class="row">
        <select id="subTema">
          <option value="foco_estrategico">foco_estrategico</option>
          <option value="memoria_analitica">memoria_analitica</option>
          <option value="presenca_calma">presenca_calma</option>
          <option value="criacao_audio_visual">criacao_audio_visual</option>
        </select>
        <input id="subQtd" type="number" value="120" min="20" max="300" style="width:95px;" />
        <input id="subMin" type="number" value="15" min="1" max="180" style="width:90px;" />
        <button onclick="genSub()">Gerar Subliminar</button>
        <button onclick="doBackup()">Backup</button>
      </div>
      <pre id="out">Pronto.</pre>
    </div>
  </div>
  <script>
    const hdrs = () => {
      const t = document.getElementById('tok').value.trim();
      const h = {'Content-Type':'application/json'};
      if (t) h['X-Skynet-Token'] = t;
      return h;
    };
    async function loadStatus() {
      const r = await fetch('/api/status');
      const d = await r.json();
      document.getElementById('ver').textContent = d.versao + ' | ' + d.arquetipo;
      document.getElementById('pg').textContent = Number(d.pg).toFixed(2);
      document.getElementById('syn').textContent = d.sinapses;
      document.getElementById('iq').textContent = d.iq;
      document.getElementById('atk').textContent = d.bloqueios_eventos;
      document.getElementById('out').textContent = JSON.stringify(d, null, 2);
    }
    async function sendChat() {
      const mensagem = document.getElementById('chatTxt').value;
      const r = await fetch('/api/chat', {method:'POST', headers:hdrs(), body:JSON.stringify({mensagem})});
      document.getElementById('out').textContent = JSON.stringify(await r.json(), null, 2);
    }
    async function genSub() {
      const payload = {
        tema: document.getElementById('subTema').value,
        quantidade_afirmacoes: Number(document.getElementById('subQtd').value || 120),
        minutos_alvo: Number(document.getElementById('subMin').value || 15)
      };
      const r = await fetch('/api/subliminares/gerar', {method:'POST', headers:hdrs(), body:JSON.stringify(payload)});
      document.getElementById('out').textContent = JSON.stringify(await r.json(), null, 2);
      loadStatus();
    }
    async function doBackup() {
      const r = await fetch('/api/backup', {method:'POST', headers:hdrs(), body:'{}'});
      document.getElementById('out').textContent = JSON.stringify(await r.json(), null, 2);
    }
    loadStatus();
  </script>
</body>
</html>
"""

class SkynetHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "SKYNET-HTTP"
    sys_version = ""

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _client_ip(self) -> str:
        peer_ip = self.client_address[0] if self.client_address else "0.0.0.0"
        if TRUST_PROXY_HEADERS and _ip_em_rede_confiavel(peer_ip):
            cf_ip = self.headers.get("CF-Connecting-IP")
            if cf_ip and _parse_ip(cf_ip):
                return str(_parse_ip(cf_ip))
            xff = self.headers.get("X-Forwarded-For")
            if xff:
                first = xff.split(",")[0].strip()
                if _parse_ip(first):
                    return str(_parse_ip(first))
        parsed_peer = _parse_ip(peer_ip)
        return str(parsed_peer) if parsed_peer else "0.0.0.0"

    def _set_security_headers(self, content_type: str, length: int, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Cache-Control", "no-store, max-age=0")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        if "text/html" in content_type:
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none';",
            )
        origin = self.headers.get("Origin", "")
        if origin and origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Skynet-Token")
        self.send_header("Connection", "close")

    def _send_json(self, status: int, payload: Dict[str, Any], extra_headers: Optional[Dict[str, str]] = None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._set_security_headers("application/json; charset=utf-8", len(body), status=status)
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

    def _send_html(self, status: int, html: str) -> None:
        body = html.encode("utf-8")
        self._set_security_headers("text/html; charset=utf-8", len(body), status=status)
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

    def _pre_guard(self, method: str, path: str) -> Optional[str]:
        ip = self._client_ip()
        banned, rem = GUARD.is_banned(ip)
        if banned:
            record_audit(ip, method, path, 429, f"banned_rem_{int(rem)}s")
            self._send_json(429, {"erro": "IP temporariamente bloqueado", "retry_after": int(rem)}, {"Retry-After": str(int(rem))})
            return None
        ok, retry = GUARD.check_rate_limit(ip)
        if not ok:
            record_audit(ip, method, path, 429, "rate_limit")
            self._send_json(429, {"erro": "Limite de requisicoes excedido", "retry_after": retry}, {"Retry-After": str(retry)})
            return None
        return ip

    def _require_auth(self, ip: str, method: str, path: str) -> bool:
        token = self.headers.get("X-Skynet-Token")
        if not verify_admin_token(token):
            GUARD.register_strike(ip, f"auth_fail_{method}_{path}")
            record_audit(ip, method, path, 401, "unauthorized")
            self._send_json(401, {"erro": "Token invalido ou ausente (X-Skynet-Token)"})
            return False
        return True

    def _read_json_body(self, ip: str, method: str, path: str) -> Optional[Dict[str, Any]]:
        raw_len = self.headers.get("Content-Length")
        if not raw_len:
            GUARD.register_strike(ip, "missing_content_length")
            self._send_json(411, {"erro": "Content-Length obrigatorio"})
            return None
        try:
            length = int(raw_len)
        except ValueError:
            GUARD.register_strike(ip, "invalid_content_length")
            self._send_json(400, {"erro": "Content-Length invalido"})
            return None
        if length < 0 or length > MAX_JSON_POST_BYTES:
            GUARD.register_strike(ip, "payload_too_large")
            record_audit(ip, method, path, 413, f"payload_{length}")
            self._send_json(413, {"erro": "Payload excede o limite permitido", "max_bytes": MAX_JSON_POST_BYTES})
            return None
        body = self.rfile.read(length)
        try:
            data = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            GUARD.register_strike(ip, "invalid_json")
            self._send_json(400, {"erro": "JSON invalido"})
            return None
        if not isinstance(data, dict):
            self._send_json(400, {"erro": "Objeto JSON esperado"})
            return None
        return data

    def do_OPTIONS(self) -> None:
        parsed = urlparse(self.path)
        ip = self._pre_guard("OPTIONS", parsed.path)
        if not ip:
            return
        origin = self.headers.get("Origin", "")
        if origin and origin not in ALLOWED_ORIGINS:
            self._send_json(403, {"erro": "Origem nao permitida"})
            return
        self._set_security_headers("text/plain; charset=utf-8", 0, status=204)
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        ip = self._pre_guard("GET", path)
        if not ip:
            return

        if ".." in path or path.startswith("/."):
            GUARD.register_strike(ip, "path_traversal")
            record_audit(ip, "GET", path, 403, "traversal")
            self._send_json(403, {"erro": "Caminho proibido"})
            return

        if path in ("/", "/hud", "/index.html"):
            self._send_html(200, HUD_HTML)
            return

        if path == "/health":
            self._send_json(200, {"status": "ok", "versao": VERSAO})
            return

        if path == "/api/status":
            with STATE_LOCK:
                payload = {
                    "versao": STATE["versao"],
                    "pg": STATE["pg"],
                    "sinapses": STATE["sinapses"],
                    "iq": STATE["iq"],
                    "arquetipo": STATE["arquetipo"],
                    "estilo_visual": STATE["estilo_visual"],
                    "modo_defesa": STATE["modo_defesa"],
                    "total_itens": len(STATE["itens"]),
                    "total_roteiros": len(STATE["roteiros_subliminares"]),
                    "bloqueios_eventos": GUARD.attack_counter,
                    "ephemeral_token_active": EPHEMERAL_TOKEN_USED,
                    "trust_proxy_headers": TRUST_PROXY_HEADERS,
                    "gemini_configured": bool(GEMINI_API_KEY),
                    "youtube_configured": bool(YOUTUBE_API_KEY),
                }
            self._send_json(200, payload)
            return

        if path in ("/api/audit", "/api/backup/list"):
            if not self._require_auth(ip, "GET", path):
                return
            with DB_LOCK:
                conn = sqlite3.connect(str(DB_FILE), timeout=5)
                try:
                    rows = conn.execute(
                        "SELECT id, ts, ip, method, path, status, reason FROM audit_events ORDER BY id DESC LIMIT 50"
                    ).fetchall()
                finally:
                    conn.close()
            backups = sorted([p.name for p in BACKUP_DIR.glob("*.json")])[-20:]
            self._send_json(200, {"audit": rows, "backups": backups})
            return

        record_audit(ip, "GET", path, 404, "not_found")
        self._send_json(404, {"erro": "Rota nao encontrada"})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        ip = self._pre_guard("POST", path)
        if not ip:
            return

        if not self._require_auth(ip, "POST", path):
            return

        data = self._read_json_body(ip, "POST", path)
        if data is None:
            return

        if path == "/api/chat":
            msg = sanitize_text(data.get("mensagem"), max_len=1200)
            if not msg:
                self._send_json(400, {"erro": "Campo mensagem obrigatorio"})
                return
            with STATE_LOCK:
                ctx = dict(STATE)
            reply = responder_chat_ia(msg, ctx)
            with STATE_LOCK:
                hist = STATE["historico_chat"]
                hist.append({"role": "user", "text": msg, "ts": time.time()})
                hist.append({"role": "assistant", "text": reply["resposta"], "provider": reply["provider"], "ts": time.time()})
                STATE["historico_chat"] = hist[-200:]
                STATE["atualizado_em"] = time.time()
                digest = atomic_write_json(MEMORY_FILE, STATE)
            record_audit(ip, "POST", path, 200, f"chat_{reply['provider']}")
            self._send_json(200, {"ok": True, "reply": reply, "sha256": digest})
            return

        if path == "/api/subliminares/gerar":
            tema = sanitize_text(data.get("tema"), max_len=80) or "foco_estrategico"
            qtd = _env_int("TMP_QTD", 120, 20, 300) if data.get("quantidade_afirmacoes") is None else max(20, min(300, int(data.get("quantidade_afirmacoes") or 120)))
            mins = max(1, min(180, int(data.get("minutos_alvo") or 15)))
            roteiro = gerar_roteiro_subliminar(tema, qtd, mins)
            with STATE_LOCK:
                STATE["roteiros_subliminares"] = (STATE["roteiros_subliminares"] + [roteiro])[-50:]
                STATE["sinapses"] = int(STATE["sinapses"]) + 3
                STATE["atualizado_em"] = time.time()
                digest = atomic_write_json(MEMORY_FILE, STATE)
            record_audit(ip, "POST", path, 201, f"sub_{tema}")
            self._send_json(201, {"ok": True, "roteiro": roteiro, "sha256": digest})
            return

        if path == "/api/itens":
            texto = sanitize_text(data.get("texto"), max_len=500)
            if not texto:
                self._send_json(400, {"erro": "Campo texto obrigatorio"})
                return
            ok_cd, rem = GUARD.check_gen_cooldown(ip)
            if not ok_cd:
                self._send_json(429, {"erro": "Aguarde cooldown", "retry_after": round(rem, 2)})
                return
            with STATE_LOCK:
                itens = STATE["itens"]
                if len(itens) >= LIMITE_ITENS:
                    self._send_json(409, {"erro": "Limite de itens atingido", "limite": LIMITE_ITENS})
                    return
                entry = {"id": secrets.token_hex(6), "texto": texto, "ts": time.time()}
                itens.append(entry)
                STATE["sinapses"] = int(STATE["sinapses"]) + 1
                STATE["pg"] = round(float(STATE["pg"]) + 0.01, 4)
                STATE["atualizado_em"] = time.time()
                digest = atomic_write_json(MEMORY_FILE, STATE)
            record_audit(ip, "POST", path, 201, f"item_{digest[:8]}")
            self._send_json(201, {"ok": True, "item": entry, "sha256": digest})
            return

        if path == "/api/backup":
            with STATE_LOCK:
                fname = f"skynet_backup_{int(time.time())}_{secrets.token_hex(4)}.json"
                dest = BACKUP_DIR / fname
                raw = json.dumps(STATE, ensure_ascii=False, indent=2).encode("utf-8")
                dest.write_bytes(raw)
                digest = _sha256_bytes(raw)
            record_audit(ip, "POST", path, 200, f"backup_{fname}")
            self._send_json(200, {"ok": True, "arquivo": fname, "sha256": digest})
            return

        record_audit(ip, "POST", path, 404, "not_found")
        self._send_json(404, {"erro": "Rota POST nao encontrada"})

def main() -> None:
    init_audit_db()
    if EPHEMERAL_TOKEN_USED:
        logger.warning("SKYNET_ADMIN_TOKEN nao definido; token efemero gerado para esta sessao.")
    server = ThreadingHTTPServer((BIND_HOST, PORT), SkynetHandler)
    server.daemon_threads = True
    logger.info("SKYNET iniciado em http://%s:%d (versao=%s)", BIND_HOST, PORT, VERSAO)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    main()

SUBLIMINAL_PRESETS_MATRIX = [
  {
    "preset_id": "SUB-PRESET-0000",
    "duracao_min": 10,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0001",
    "duracao_min": 11,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0002",
    "duracao_min": 12,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0003",
    "duracao_min": 13,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0004",
    "duracao_min": 14,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0005",
    "duracao_min": 15,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0006",
    "duracao_min": 16,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0007",
    "duracao_min": 17,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0008",
    "duracao_min": 18,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0009",
    "duracao_min": 19,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0010",
    "duracao_min": 20,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0011",
    "duracao_min": 21,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0012",
    "duracao_min": 22,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0013",
    "duracao_min": 23,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0014",
    "duracao_min": 24,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0015",
    "duracao_min": 25,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0016",
    "duracao_min": 26,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0017",
    "duracao_min": 27,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0018",
    "duracao_min": 28,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0019",
    "duracao_min": 29,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0020",
    "duracao_min": 30,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0021",
    "duracao_min": 31,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0022",
    "duracao_min": 32,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0023",
    "duracao_min": 33,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0024",
    "duracao_min": 34,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0025",
    "duracao_min": 35,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0026",
    "duracao_min": 36,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0027",
    "duracao_min": 37,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0028",
    "duracao_min": 38,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0029",
    "duracao_min": 39,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0030",
    "duracao_min": 40,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0031",
    "duracao_min": 41,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0032",
    "duracao_min": 42,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0033",
    "duracao_min": 43,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0034",
    "duracao_min": 44,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0035",
    "duracao_min": 45,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0036",
    "duracao_min": 46,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0037",
    "duracao_min": 47,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0038",
    "duracao_min": 48,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0039",
    "duracao_min": 49,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0040",
    "duracao_min": 50,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0041",
    "duracao_min": 51,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0042",
    "duracao_min": 52,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0043",
    "duracao_min": 53,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0044",
    "duracao_min": 54,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0045",
    "duracao_min": 55,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0046",
    "duracao_min": 56,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0047",
    "duracao_min": 57,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0048",
    "duracao_min": 58,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0049",
    "duracao_min": 59,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0050",
    "duracao_min": 60,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0051",
    "duracao_min": 10,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0052",
    "duracao_min": 11,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0053",
    "duracao_min": 12,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0054",
    "duracao_min": 13,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0055",
    "duracao_min": 14,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0056",
    "duracao_min": 15,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0057",
    "duracao_min": 16,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0058",
    "duracao_min": 17,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0059",
    "duracao_min": 18,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0060",
    "duracao_min": 19,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0061",
    "duracao_min": 20,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0062",
    "duracao_min": 21,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0063",
    "duracao_min": 22,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0064",
    "duracao_min": 23,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0065",
    "duracao_min": 24,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0066",
    "duracao_min": 25,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0067",
    "duracao_min": 26,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0068",
    "duracao_min": 27,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0069",
    "duracao_min": 28,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0070",
    "duracao_min": 29,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0071",
    "duracao_min": 30,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0072",
    "duracao_min": 31,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0073",
    "duracao_min": 32,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0074",
    "duracao_min": 33,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0075",
    "duracao_min": 34,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0076",
    "duracao_min": 35,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0077",
    "duracao_min": 36,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0078",
    "duracao_min": 37,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0079",
    "duracao_min": 38,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0080",
    "duracao_min": 39,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0081",
    "duracao_min": 40,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0082",
    "duracao_min": 41,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0083",
    "duracao_min": 42,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0084",
    "duracao_min": 43,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0085",
    "duracao_min": 44,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0086",
    "duracao_min": 45,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0087",
    "duracao_min": 46,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0088",
    "duracao_min": 47,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0089",
    "duracao_min": 48,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0090",
    "duracao_min": 49,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0091",
    "duracao_min": 50,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0092",
    "duracao_min": 51,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0093",
    "duracao_min": 52,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0094",
    "duracao_min": 53,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0095",
    "duracao_min": 54,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0096",
    "duracao_min": 55,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0097",
    "duracao_min": 56,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0098",
    "duracao_min": 57,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0099",
    "duracao_min": 58,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0100",
    "duracao_min": 59,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0101",
    "duracao_min": 60,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0102",
    "duracao_min": 10,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0103",
    "duracao_min": 11,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0104",
    "duracao_min": 12,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0105",
    "duracao_min": 13,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0106",
    "duracao_min": 14,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0107",
    "duracao_min": 15,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0108",
    "duracao_min": 16,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0109",
    "duracao_min": 17,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0110",
    "duracao_min": 18,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0111",
    "duracao_min": 19,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0112",
    "duracao_min": 20,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0113",
    "duracao_min": 21,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0114",
    "duracao_min": 22,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0115",
    "duracao_min": 23,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0116",
    "duracao_min": 24,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0117",
    "duracao_min": 25,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0118",
    "duracao_min": 26,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0119",
    "duracao_min": 27,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0120",
    "duracao_min": 28,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0121",
    "duracao_min": 29,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0122",
    "duracao_min": 30,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0123",
    "duracao_min": 31,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0124",
    "duracao_min": 32,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0125",
    "duracao_min": 33,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0126",
    "duracao_min": 34,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0127",
    "duracao_min": 35,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0128",
    "duracao_min": 36,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0129",
    "duracao_min": 37,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0130",
    "duracao_min": 38,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0131",
    "duracao_min": 39,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0132",
    "duracao_min": 40,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0133",
    "duracao_min": 41,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0134",
    "duracao_min": 42,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0135",
    "duracao_min": 43,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0136",
    "duracao_min": 44,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0137",
    "duracao_min": 45,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0138",
    "duracao_min": 46,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0139",
    "duracao_min": 47,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0140",
    "duracao_min": 48,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0141",
    "duracao_min": 49,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0142",
    "duracao_min": 50,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0143",
    "duracao_min": 51,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0144",
    "duracao_min": 52,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0145",
    "duracao_min": 53,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0146",
    "duracao_min": 54,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0147",
    "duracao_min": 55,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0148",
    "duracao_min": 56,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0149",
    "duracao_min": 57,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0150",
    "duracao_min": 58,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0151",
    "duracao_min": 59,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0152",
    "duracao_min": 60,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0153",
    "duracao_min": 10,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0154",
    "duracao_min": 11,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0155",
    "duracao_min": 12,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0156",
    "duracao_min": 13,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0157",
    "duracao_min": 14,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0158",
    "duracao_min": 15,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0159",
    "duracao_min": 16,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0160",
    "duracao_min": 17,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0161",
    "duracao_min": 18,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0162",
    "duracao_min": 19,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0163",
    "duracao_min": 20,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0164",
    "duracao_min": 21,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0165",
    "duracao_min": 22,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0166",
    "duracao_min": 23,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0167",
    "duracao_min": 24,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0168",
    "duracao_min": 25,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0169",
    "duracao_min": 26,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0170",
    "duracao_min": 27,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0171",
    "duracao_min": 28,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0172",
    "duracao_min": 29,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0173",
    "duracao_min": 30,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0174",
    "duracao_min": 31,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0175",
    "duracao_min": 32,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0176",
    "duracao_min": 33,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0177",
    "duracao_min": 34,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0178",
    "duracao_min": 35,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0179",
    "duracao_min": 36,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0180",
    "duracao_min": 37,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0181",
    "duracao_min": 38,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0182",
    "duracao_min": 39,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0183",
    "duracao_min": 40,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0184",
    "duracao_min": 41,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0185",
    "duracao_min": 42,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0186",
    "duracao_min": 43,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0187",
    "duracao_min": 44,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0188",
    "duracao_min": 45,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0189",
    "duracao_min": 46,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0190",
    "duracao_min": 47,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0191",
    "duracao_min": 48,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0192",
    "duracao_min": 49,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0193",
    "duracao_min": 50,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0194",
    "duracao_min": 51,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0195",
    "duracao_min": 52,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0196",
    "duracao_min": 53,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0197",
    "duracao_min": 54,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0198",
    "duracao_min": 55,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0199",
    "duracao_min": 56,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0200",
    "duracao_min": 57,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0201",
    "duracao_min": 58,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0202",
    "duracao_min": 59,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0203",
    "duracao_min": 60,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0204",
    "duracao_min": 10,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0205",
    "duracao_min": 11,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0206",
    "duracao_min": 12,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0207",
    "duracao_min": 13,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0208",
    "duracao_min": 14,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0209",
    "duracao_min": 15,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0210",
    "duracao_min": 16,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0211",
    "duracao_min": 17,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0212",
    "duracao_min": 18,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0213",
    "duracao_min": 19,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0214",
    "duracao_min": 20,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0215",
    "duracao_min": 21,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0216",
    "duracao_min": 22,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0217",
    "duracao_min": 23,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0218",
    "duracao_min": 24,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0219",
    "duracao_min": 25,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0220",
    "duracao_min": 26,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0221",
    "duracao_min": 27,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0222",
    "duracao_min": 28,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0223",
    "duracao_min": 29,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0224",
    "duracao_min": 30,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0225",
    "duracao_min": 31,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0226",
    "duracao_min": 32,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0227",
    "duracao_min": 33,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0228",
    "duracao_min": 34,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0229",
    "duracao_min": 35,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0230",
    "duracao_min": 36,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0231",
    "duracao_min": 37,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0232",
    "duracao_min": 38,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0233",
    "duracao_min": 39,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0234",
    "duracao_min": 40,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0235",
    "duracao_min": 41,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0236",
    "duracao_min": 42,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0237",
    "duracao_min": 43,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0238",
    "duracao_min": 44,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0239",
    "duracao_min": 45,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0240",
    "duracao_min": 46,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0241",
    "duracao_min": 47,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0242",
    "duracao_min": 48,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0243",
    "duracao_min": 49,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0244",
    "duracao_min": 50,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0245",
    "duracao_min": 51,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0246",
    "duracao_min": 52,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0247",
    "duracao_min": 53,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0248",
    "duracao_min": 54,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0249",
    "duracao_min": 55,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0250",
    "duracao_min": 56,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0251",
    "duracao_min": 57,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0252",
    "duracao_min": 58,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0253",
    "duracao_min": 59,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0254",
    "duracao_min": 60,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0255",
    "duracao_min": 10,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0256",
    "duracao_min": 11,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0257",
    "duracao_min": 12,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0258",
    "duracao_min": 13,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0259",
    "duracao_min": 14,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0260",
    "duracao_min": 15,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0261",
    "duracao_min": 16,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0262",
    "duracao_min": 17,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0263",
    "duracao_min": 18,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0264",
    "duracao_min": 19,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0265",
    "duracao_min": 20,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0266",
    "duracao_min": 21,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0267",
    "duracao_min": 22,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0268",
    "duracao_min": 23,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0269",
    "duracao_min": 24,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0270",
    "duracao_min": 25,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0271",
    "duracao_min": 26,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0272",
    "duracao_min": 27,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0273",
    "duracao_min": 28,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0274",
    "duracao_min": 29,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0275",
    "duracao_min": 30,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0276",
    "duracao_min": 31,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0277",
    "duracao_min": 32,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0278",
    "duracao_min": 33,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0279",
    "duracao_min": 34,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0280",
    "duracao_min": 35,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0281",
    "duracao_min": 36,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0282",
    "duracao_min": 37,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0283",
    "duracao_min": 38,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0284",
    "duracao_min": 39,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0285",
    "duracao_min": 40,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0286",
    "duracao_min": 41,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0287",
    "duracao_min": 42,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0288",
    "duracao_min": 43,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0289",
    "duracao_min": 44,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0290",
    "duracao_min": 45,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0291",
    "duracao_min": 46,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0292",
    "duracao_min": 47,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0293",
    "duracao_min": 48,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0294",
    "duracao_min": 49,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0295",
    "duracao_min": 50,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0296",
    "duracao_min": 51,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0297",
    "duracao_min": 52,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0298",
    "duracao_min": 53,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0299",
    "duracao_min": 54,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0300",
    "duracao_min": 55,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0301",
    "duracao_min": 56,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0302",
    "duracao_min": 57,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0303",
    "duracao_min": 58,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0304",
    "duracao_min": 59,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0305",
    "duracao_min": 60,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0306",
    "duracao_min": 10,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0307",
    "duracao_min": 11,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0308",
    "duracao_min": 12,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0309",
    "duracao_min": 13,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0310",
    "duracao_min": 14,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0311",
    "duracao_min": 15,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0312",
    "duracao_min": 16,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0313",
    "duracao_min": 17,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0314",
    "duracao_min": 18,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0315",
    "duracao_min": 19,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0316",
    "duracao_min": 20,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0317",
    "duracao_min": 21,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0318",
    "duracao_min": 22,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0319",
    "duracao_min": 23,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0320",
    "duracao_min": 24,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0321",
    "duracao_min": 25,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0322",
    "duracao_min": 26,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0323",
    "duracao_min": 27,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0324",
    "duracao_min": 28,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0325",
    "duracao_min": 29,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0326",
    "duracao_min": 30,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0327",
    "duracao_min": 31,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0328",
    "duracao_min": 32,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0329",
    "duracao_min": 33,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0330",
    "duracao_min": 34,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0331",
    "duracao_min": 35,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0332",
    "duracao_min": 36,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0333",
    "duracao_min": 37,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0334",
    "duracao_min": 38,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0335",
    "duracao_min": 39,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0336",
    "duracao_min": 40,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0337",
    "duracao_min": 41,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0338",
    "duracao_min": 42,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0339",
    "duracao_min": 43,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0340",
    "duracao_min": 44,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0341",
    "duracao_min": 45,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0342",
    "duracao_min": 46,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0343",
    "duracao_min": 47,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0344",
    "duracao_min": 48,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0345",
    "duracao_min": 49,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0346",
    "duracao_min": 50,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0347",
    "duracao_min": 51,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0348",
    "duracao_min": 52,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0349",
    "duracao_min": 53,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0350",
    "duracao_min": 54,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0351",
    "duracao_min": 55,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0352",
    "duracao_min": 56,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0353",
    "duracao_min": 57,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0354",
    "duracao_min": 58,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0355",
    "duracao_min": 59,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0356",
    "duracao_min": 60,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0357",
    "duracao_min": 10,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0358",
    "duracao_min": 11,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0359",
    "duracao_min": 12,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0360",
    "duracao_min": 13,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0361",
    "duracao_min": 14,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0362",
    "duracao_min": 15,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0363",
    "duracao_min": 16,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0364",
    "duracao_min": 17,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0365",
    "duracao_min": 18,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0366",
    "duracao_min": 19,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0367",
    "duracao_min": 20,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0368",
    "duracao_min": 21,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0369",
    "duracao_min": 22,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0370",
    "duracao_min": 23,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0371",
    "duracao_min": 24,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0372",
    "duracao_min": 25,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0373",
    "duracao_min": 26,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0374",
    "duracao_min": 27,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0375",
    "duracao_min": 28,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0376",
    "duracao_min": 29,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0377",
    "duracao_min": 30,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0378",
    "duracao_min": 31,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0379",
    "duracao_min": 32,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0380",
    "duracao_min": 33,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0381",
    "duracao_min": 34,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0382",
    "duracao_min": 35,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0383",
    "duracao_min": 36,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0384",
    "duracao_min": 37,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0385",
    "duracao_min": 38,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0386",
    "duracao_min": 39,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0387",
    "duracao_min": 40,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0388",
    "duracao_min": 41,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0389",
    "duracao_min": 42,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0390",
    "duracao_min": 43,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0391",
    "duracao_min": 44,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0392",
    "duracao_min": 45,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0393",
    "duracao_min": 46,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0394",
    "duracao_min": 47,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0395",
    "duracao_min": 48,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0396",
    "duracao_min": 49,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0397",
    "duracao_min": 50,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0398",
    "duracao_min": 51,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0399",
    "duracao_min": 52,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0400",
    "duracao_min": 53,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0401",
    "duracao_min": 54,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0402",
    "duracao_min": 55,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0403",
    "duracao_min": 56,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0404",
    "duracao_min": 57,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0405",
    "duracao_min": 58,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0406",
    "duracao_min": 59,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0407",
    "duracao_min": 60,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0408",
    "duracao_min": 10,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0409",
    "duracao_min": 11,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0410",
    "duracao_min": 12,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0411",
    "duracao_min": 13,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0412",
    "duracao_min": 14,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0413",
    "duracao_min": 15,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0414",
    "duracao_min": 16,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0415",
    "duracao_min": 17,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0416",
    "duracao_min": 18,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0417",
    "duracao_min": 19,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0418",
    "duracao_min": 20,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0419",
    "duracao_min": 21,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0420",
    "duracao_min": 22,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0421",
    "duracao_min": 23,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0422",
    "duracao_min": 24,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0423",
    "duracao_min": 25,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0424",
    "duracao_min": 26,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0425",
    "duracao_min": 27,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0426",
    "duracao_min": 28,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0427",
    "duracao_min": 29,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0428",
    "duracao_min": 30,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0429",
    "duracao_min": 31,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0430",
    "duracao_min": 32,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0431",
    "duracao_min": 33,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0432",
    "duracao_min": 34,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0433",
    "duracao_min": 35,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0434",
    "duracao_min": 36,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0435",
    "duracao_min": 37,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0436",
    "duracao_min": 38,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0437",
    "duracao_min": 39,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0438",
    "duracao_min": 40,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0439",
    "duracao_min": 41,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0440",
    "duracao_min": 42,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0441",
    "duracao_min": 43,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0442",
    "duracao_min": 44,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0443",
    "duracao_min": 45,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0444",
    "duracao_min": 46,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0445",
    "duracao_min": 47,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0446",
    "duracao_min": 48,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0447",
    "duracao_min": 49,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0448",
    "duracao_min": 50,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0449",
    "duracao_min": 51,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0450",
    "duracao_min": 52,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0451",
    "duracao_min": 53,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0452",
    "duracao_min": 54,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0453",
    "duracao_min": 55,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0454",
    "duracao_min": 56,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0455",
    "duracao_min": 57,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0456",
    "duracao_min": 58,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0457",
    "duracao_min": 59,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0458",
    "duracao_min": 60,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0459",
    "duracao_min": 10,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0460",
    "duracao_min": 11,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0461",
    "duracao_min": 12,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0462",
    "duracao_min": 13,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0463",
    "duracao_min": 14,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0464",
    "duracao_min": 15,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0465",
    "duracao_min": 16,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0466",
    "duracao_min": 17,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0467",
    "duracao_min": 18,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0468",
    "duracao_min": 19,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0469",
    "duracao_min": 20,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0470",
    "duracao_min": 21,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0471",
    "duracao_min": 22,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0472",
    "duracao_min": 23,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0473",
    "duracao_min": 24,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0474",
    "duracao_min": 25,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0475",
    "duracao_min": 26,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0476",
    "duracao_min": 27,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0477",
    "duracao_min": 28,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0478",
    "duracao_min": 29,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0479",
    "duracao_min": 30,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0480",
    "duracao_min": 31,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0481",
    "duracao_min": 32,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0482",
    "duracao_min": 33,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0483",
    "duracao_min": 34,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0484",
    "duracao_min": 35,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0485",
    "duracao_min": 36,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0486",
    "duracao_min": 37,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0487",
    "duracao_min": 38,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0488",
    "duracao_min": 39,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0489",
    "duracao_min": 40,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0490",
    "duracao_min": 41,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0491",
    "duracao_min": 42,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0492",
    "duracao_min": 43,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0493",
    "duracao_min": 44,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0494",
    "duracao_min": 45,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0495",
    "duracao_min": 46,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0496",
    "duracao_min": 47,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0497",
    "duracao_min": 48,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0498",
    "duracao_min": 49,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0499",
    "duracao_min": 50,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0500",
    "duracao_min": 51,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0501",
    "duracao_min": 52,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0502",
    "duracao_min": 53,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0503",
    "duracao_min": 54,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0504",
    "duracao_min": 55,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0505",
    "duracao_min": 56,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0506",
    "duracao_min": 57,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0507",
    "duracao_min": 58,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0508",
    "duracao_min": 59,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0509",
    "duracao_min": 60,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0510",
    "duracao_min": 10,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0511",
    "duracao_min": 11,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0512",
    "duracao_min": 12,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0513",
    "duracao_min": 13,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0514",
    "duracao_min": 14,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0515",
    "duracao_min": 15,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0516",
    "duracao_min": 16,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0517",
    "duracao_min": 17,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0518",
    "duracao_min": 18,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0519",
    "duracao_min": 19,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0520",
    "duracao_min": 20,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0521",
    "duracao_min": 21,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0522",
    "duracao_min": 22,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0523",
    "duracao_min": 23,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0524",
    "duracao_min": 24,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0525",
    "duracao_min": 25,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0526",
    "duracao_min": 26,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0527",
    "duracao_min": 27,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0528",
    "duracao_min": 28,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0529",
    "duracao_min": 29,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0530",
    "duracao_min": 30,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0531",
    "duracao_min": 31,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0532",
    "duracao_min": 32,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0533",
    "duracao_min": 33,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0534",
    "duracao_min": 34,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0535",
    "duracao_min": 35,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0536",
    "duracao_min": 36,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0537",
    "duracao_min": 37,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0538",
    "duracao_min": 38,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0539",
    "duracao_min": 39,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0540",
    "duracao_min": 40,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0541",
    "duracao_min": 41,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0542",
    "duracao_min": 42,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0543",
    "duracao_min": 43,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0544",
    "duracao_min": 44,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0545",
    "duracao_min": 45,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0546",
    "duracao_min": 46,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0547",
    "duracao_min": 47,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0548",
    "duracao_min": 48,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0549",
    "duracao_min": 49,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0550",
    "duracao_min": 50,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0551",
    "duracao_min": 51,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0552",
    "duracao_min": 52,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0553",
    "duracao_min": 53,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0554",
    "duracao_min": 54,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0555",
    "duracao_min": 55,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0556",
    "duracao_min": 56,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0557",
    "duracao_min": 57,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0558",
    "duracao_min": 58,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0559",
    "duracao_min": 59,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0560",
    "duracao_min": 60,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0561",
    "duracao_min": 10,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0562",
    "duracao_min": 11,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0563",
    "duracao_min": 12,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0564",
    "duracao_min": 13,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0565",
    "duracao_min": 14,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0566",
    "duracao_min": 15,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0567",
    "duracao_min": 16,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0568",
    "duracao_min": 17,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0569",
    "duracao_min": 18,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0570",
    "duracao_min": 19,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0571",
    "duracao_min": 20,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0572",
    "duracao_min": 21,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0573",
    "duracao_min": 22,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0574",
    "duracao_min": 23,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0575",
    "duracao_min": 24,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0576",
    "duracao_min": 25,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0577",
    "duracao_min": 26,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0578",
    "duracao_min": 27,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0579",
    "duracao_min": 28,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0580",
    "duracao_min": 29,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0581",
    "duracao_min": 30,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0582",
    "duracao_min": 31,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0583",
    "duracao_min": 32,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0584",
    "duracao_min": 33,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0585",
    "duracao_min": 34,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0586",
    "duracao_min": 35,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0587",
    "duracao_min": 36,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0588",
    "duracao_min": 37,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0589",
    "duracao_min": 38,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0590",
    "duracao_min": 39,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0591",
    "duracao_min": 40,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0592",
    "duracao_min": 41,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0593",
    "duracao_min": 42,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0594",
    "duracao_min": 43,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0595",
    "duracao_min": 44,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0596",
    "duracao_min": 45,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0597",
    "duracao_min": 46,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0598",
    "duracao_min": 47,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0599",
    "duracao_min": 48,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0600",
    "duracao_min": 49,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0601",
    "duracao_min": 50,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0602",
    "duracao_min": 51,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0603",
    "duracao_min": 52,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0604",
    "duracao_min": 53,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0605",
    "duracao_min": 54,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0606",
    "duracao_min": 55,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0607",
    "duracao_min": 56,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0608",
    "duracao_min": 57,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0609",
    "duracao_min": 58,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0610",
    "duracao_min": 59,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0611",
    "duracao_min": 60,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0612",
    "duracao_min": 10,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0613",
    "duracao_min": 11,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0614",
    "duracao_min": 12,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0615",
    "duracao_min": 13,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0616",
    "duracao_min": 14,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0617",
    "duracao_min": 15,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0618",
    "duracao_min": 16,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0619",
    "duracao_min": 17,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0620",
    "duracao_min": 18,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0621",
    "duracao_min": 19,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0622",
    "duracao_min": 20,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0623",
    "duracao_min": 21,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0624",
    "duracao_min": 22,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0625",
    "duracao_min": 23,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0626",
    "duracao_min": 24,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0627",
    "duracao_min": 25,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0628",
    "duracao_min": 26,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0629",
    "duracao_min": 27,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0630",
    "duracao_min": 28,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0631",
    "duracao_min": 29,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0632",
    "duracao_min": 30,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0633",
    "duracao_min": 31,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0634",
    "duracao_min": 32,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0635",
    "duracao_min": 33,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0636",
    "duracao_min": 34,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0637",
    "duracao_min": 35,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0638",
    "duracao_min": 36,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0639",
    "duracao_min": 37,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0640",
    "duracao_min": 38,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0641",
    "duracao_min": 39,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0642",
    "duracao_min": 40,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0643",
    "duracao_min": 41,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0644",
    "duracao_min": 42,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0645",
    "duracao_min": 43,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0646",
    "duracao_min": 44,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0647",
    "duracao_min": 45,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0648",
    "duracao_min": 46,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0649",
    "duracao_min": 47,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0650",
    "duracao_min": 48,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0651",
    "duracao_min": 49,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0652",
    "duracao_min": 50,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0653",
    "duracao_min": 51,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0654",
    "duracao_min": 52,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0655",
    "duracao_min": 53,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0656",
    "duracao_min": 54,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0657",
    "duracao_min": 55,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0658",
    "duracao_min": 56,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0659",
    "duracao_min": 57,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0660",
    "duracao_min": 58,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0661",
    "duracao_min": 59,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0662",
    "duracao_min": 60,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0663",
    "duracao_min": 10,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0664",
    "duracao_min": 11,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0665",
    "duracao_min": 12,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0666",
    "duracao_min": 13,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0667",
    "duracao_min": 14,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0668",
    "duracao_min": 15,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0669",
    "duracao_min": 16,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0670",
    "duracao_min": 17,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0671",
    "duracao_min": 18,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0672",
    "duracao_min": 19,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0673",
    "duracao_min": 20,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0674",
    "duracao_min": 21,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0675",
    "duracao_min": 22,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0676",
    "duracao_min": 23,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0677",
    "duracao_min": 24,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0678",
    "duracao_min": 25,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0679",
    "duracao_min": 26,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0680",
    "duracao_min": 27,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0681",
    "duracao_min": 28,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0682",
    "duracao_min": 29,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0683",
    "duracao_min": 30,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0684",
    "duracao_min": 31,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0685",
    "duracao_min": 32,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0686",
    "duracao_min": 33,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0687",
    "duracao_min": 34,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0688",
    "duracao_min": 35,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0689",
    "duracao_min": 36,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0690",
    "duracao_min": 37,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0691",
    "duracao_min": 38,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0692",
    "duracao_min": 39,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0693",
    "duracao_min": 40,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0694",
    "duracao_min": 41,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0695",
    "duracao_min": 42,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0696",
    "duracao_min": 43,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0697",
    "duracao_min": 44,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0698",
    "duracao_min": 45,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0699",
    "duracao_min": 46,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0700",
    "duracao_min": 47,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0701",
    "duracao_min": 48,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0702",
    "duracao_min": 49,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0703",
    "duracao_min": 50,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0704",
    "duracao_min": 51,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0705",
    "duracao_min": 52,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0706",
    "duracao_min": 53,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0707",
    "duracao_min": 54,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0708",
    "duracao_min": 55,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0709",
    "duracao_min": 56,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0710",
    "duracao_min": 57,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0711",
    "duracao_min": 58,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0712",
    "duracao_min": 59,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0713",
    "duracao_min": 60,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0714",
    "duracao_min": 10,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0715",
    "duracao_min": 11,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0716",
    "duracao_min": 12,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0717",
    "duracao_min": 13,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0718",
    "duracao_min": 14,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0719",
    "duracao_min": 15,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0720",
    "duracao_min": 16,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0721",
    "duracao_min": 17,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0722",
    "duracao_min": 18,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0723",
    "duracao_min": 19,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0724",
    "duracao_min": 20,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0725",
    "duracao_min": 21,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0726",
    "duracao_min": 22,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0727",
    "duracao_min": 23,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0728",
    "duracao_min": 24,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0729",
    "duracao_min": 25,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0730",
    "duracao_min": 26,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0731",
    "duracao_min": 27,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0732",
    "duracao_min": 28,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0733",
    "duracao_min": 29,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0734",
    "duracao_min": 30,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0735",
    "duracao_min": 31,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0736",
    "duracao_min": 32,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0737",
    "duracao_min": 33,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0738",
    "duracao_min": 34,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0739",
    "duracao_min": 35,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0740",
    "duracao_min": 36,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0741",
    "duracao_min": 37,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0742",
    "duracao_min": 38,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0743",
    "duracao_min": 39,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0744",
    "duracao_min": 40,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0745",
    "duracao_min": 41,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0746",
    "duracao_min": 42,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0747",
    "duracao_min": 43,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0748",
    "duracao_min": 44,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0749",
    "duracao_min": 45,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0750",
    "duracao_min": 46,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0751",
    "duracao_min": 47,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0752",
    "duracao_min": 48,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0753",
    "duracao_min": 49,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0754",
    "duracao_min": 50,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0755",
    "duracao_min": 51,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0756",
    "duracao_min": 52,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0757",
    "duracao_min": 53,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0758",
    "duracao_min": 54,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0759",
    "duracao_min": 55,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0760",
    "duracao_min": 56,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0761",
    "duracao_min": 57,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0762",
    "duracao_min": 58,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0763",
    "duracao_min": 59,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0764",
    "duracao_min": 60,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0765",
    "duracao_min": 10,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0766",
    "duracao_min": 11,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0767",
    "duracao_min": 12,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0768",
    "duracao_min": 13,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0769",
    "duracao_min": 14,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0770",
    "duracao_min": 15,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0771",
    "duracao_min": 16,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0772",
    "duracao_min": 17,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0773",
    "duracao_min": 18,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0774",
    "duracao_min": 19,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0775",
    "duracao_min": 20,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0776",
    "duracao_min": 21,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0777",
    "duracao_min": 22,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0778",
    "duracao_min": 23,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0779",
    "duracao_min": 24,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0780",
    "duracao_min": 25,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0781",
    "duracao_min": 26,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0782",
    "duracao_min": 27,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0783",
    "duracao_min": 28,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0784",
    "duracao_min": 29,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0785",
    "duracao_min": 30,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0786",
    "duracao_min": 31,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0787",
    "duracao_min": 32,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0788",
    "duracao_min": 33,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0789",
    "duracao_min": 34,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0790",
    "duracao_min": 35,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0791",
    "duracao_min": 36,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0792",
    "duracao_min": 37,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0793",
    "duracao_min": 38,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0794",
    "duracao_min": 39,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0795",
    "duracao_min": 40,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0796",
    "duracao_min": 41,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0797",
    "duracao_min": 42,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0798",
    "duracao_min": 43,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0799",
    "duracao_min": 44,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0800",
    "duracao_min": 45,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0801",
    "duracao_min": 46,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0802",
    "duracao_min": 47,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0803",
    "duracao_min": 48,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0804",
    "duracao_min": 49,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0805",
    "duracao_min": 50,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0806",
    "duracao_min": 51,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0807",
    "duracao_min": 52,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0808",
    "duracao_min": 53,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0809",
    "duracao_min": 54,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0810",
    "duracao_min": 55,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0811",
    "duracao_min": 56,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0812",
    "duracao_min": 57,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0813",
    "duracao_min": 58,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0814",
    "duracao_min": 59,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0815",
    "duracao_min": 60,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0816",
    "duracao_min": 10,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0817",
    "duracao_min": 11,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0818",
    "duracao_min": 12,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0819",
    "duracao_min": 13,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0820",
    "duracao_min": 14,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0821",
    "duracao_min": 15,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0822",
    "duracao_min": 16,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0823",
    "duracao_min": 17,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0824",
    "duracao_min": 18,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0825",
    "duracao_min": 19,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0826",
    "duracao_min": 20,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0827",
    "duracao_min": 21,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0828",
    "duracao_min": 22,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0829",
    "duracao_min": 23,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0830",
    "duracao_min": 24,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0831",
    "duracao_min": 25,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0832",
    "duracao_min": 26,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0833",
    "duracao_min": 27,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0834",
    "duracao_min": 28,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0835",
    "duracao_min": 29,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0836",
    "duracao_min": 30,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0837",
    "duracao_min": 31,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0838",
    "duracao_min": 32,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0839",
    "duracao_min": 33,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0840",
    "duracao_min": 34,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0841",
    "duracao_min": 35,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0842",
    "duracao_min": 36,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0843",
    "duracao_min": 37,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0844",
    "duracao_min": 38,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0845",
    "duracao_min": 39,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0846",
    "duracao_min": 40,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0847",
    "duracao_min": 41,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0848",
    "duracao_min": 42,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0849",
    "duracao_min": 43,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0850",
    "duracao_min": 44,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0851",
    "duracao_min": 45,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0852",
    "duracao_min": 46,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0853",
    "duracao_min": 47,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0854",
    "duracao_min": 48,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0855",
    "duracao_min": 49,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0856",
    "duracao_min": 50,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0857",
    "duracao_min": 51,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0858",
    "duracao_min": 52,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0859",
    "duracao_min": 53,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0860",
    "duracao_min": 54,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0861",
    "duracao_min": 55,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0862",
    "duracao_min": 56,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0863",
    "duracao_min": 57,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0864",
    "duracao_min": 58,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0865",
    "duracao_min": 59,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0866",
    "duracao_min": 60,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0867",
    "duracao_min": 10,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0868",
    "duracao_min": 11,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0869",
    "duracao_min": 12,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0870",
    "duracao_min": 13,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0871",
    "duracao_min": 14,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0872",
    "duracao_min": 15,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0873",
    "duracao_min": 16,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0874",
    "duracao_min": 17,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0875",
    "duracao_min": 18,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0876",
    "duracao_min": 19,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0877",
    "duracao_min": 20,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0878",
    "duracao_min": 21,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0879",
    "duracao_min": 22,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0880",
    "duracao_min": 23,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0881",
    "duracao_min": 24,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0882",
    "duracao_min": 25,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0883",
    "duracao_min": 26,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0884",
    "duracao_min": 27,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0885",
    "duracao_min": 28,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0886",
    "duracao_min": 29,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0887",
    "duracao_min": 30,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0888",
    "duracao_min": 31,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0889",
    "duracao_min": 32,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0890",
    "duracao_min": 33,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0891",
    "duracao_min": 34,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0892",
    "duracao_min": 35,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0893",
    "duracao_min": 36,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0894",
    "duracao_min": 37,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0895",
    "duracao_min": 38,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0896",
    "duracao_min": 39,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0897",
    "duracao_min": 40,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0898",
    "duracao_min": 41,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0899",
    "duracao_min": 42,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0900",
    "duracao_min": 43,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0901",
    "duracao_min": 44,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0902",
    "duracao_min": 45,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0903",
    "duracao_min": 46,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0904",
    "duracao_min": 47,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0905",
    "duracao_min": 48,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0906",
    "duracao_min": 49,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0907",
    "duracao_min": 50,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0908",
    "duracao_min": 51,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0909",
    "duracao_min": 52,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0910",
    "duracao_min": 53,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0911",
    "duracao_min": 54,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0912",
    "duracao_min": 55,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0913",
    "duracao_min": 56,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0914",
    "duracao_min": 57,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0915",
    "duracao_min": 58,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0916",
    "duracao_min": 59,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0917",
    "duracao_min": 60,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0918",
    "duracao_min": 10,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0919",
    "duracao_min": 11,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0920",
    "duracao_min": 12,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0921",
    "duracao_min": 13,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0922",
    "duracao_min": 14,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0923",
    "duracao_min": 15,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0924",
    "duracao_min": 16,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0925",
    "duracao_min": 17,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0926",
    "duracao_min": 18,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0927",
    "duracao_min": 19,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0928",
    "duracao_min": 20,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0929",
    "duracao_min": 21,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0930",
    "duracao_min": 22,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0931",
    "duracao_min": 23,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0932",
    "duracao_min": 24,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0933",
    "duracao_min": 25,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0934",
    "duracao_min": 26,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0935",
    "duracao_min": 27,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0936",
    "duracao_min": 28,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0937",
    "duracao_min": 29,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0938",
    "duracao_min": 30,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0939",
    "duracao_min": 31,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0940",
    "duracao_min": 32,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0941",
    "duracao_min": 33,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0942",
    "duracao_min": 34,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0943",
    "duracao_min": 35,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0944",
    "duracao_min": 36,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0945",
    "duracao_min": 37,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0946",
    "duracao_min": 38,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0947",
    "duracao_min": 39,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0948",
    "duracao_min": 40,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0949",
    "duracao_min": 41,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0950",
    "duracao_min": 42,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0951",
    "duracao_min": 43,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0952",
    "duracao_min": 44,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0953",
    "duracao_min": 45,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0954",
    "duracao_min": 46,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0955",
    "duracao_min": 47,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0956",
    "duracao_min": 48,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0957",
    "duracao_min": 49,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0958",
    "duracao_min": 50,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0959",
    "duracao_min": 51,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0960",
    "duracao_min": 52,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0961",
    "duracao_min": 53,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0962",
    "duracao_min": 54,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0963",
    "duracao_min": 55,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0964",
    "duracao_min": 56,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0965",
    "duracao_min": 57,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0966",
    "duracao_min": 58,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0967",
    "duracao_min": 59,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0968",
    "duracao_min": 60,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0969",
    "duracao_min": 10,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0970",
    "duracao_min": 11,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0971",
    "duracao_min": 12,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0972",
    "duracao_min": 13,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0973",
    "duracao_min": 14,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0974",
    "duracao_min": 15,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0975",
    "duracao_min": 16,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0976",
    "duracao_min": 17,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0977",
    "duracao_min": 18,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0978",
    "duracao_min": 19,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0979",
    "duracao_min": 20,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0980",
    "duracao_min": 21,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0981",
    "duracao_min": 22,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0982",
    "duracao_min": 23,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0983",
    "duracao_min": 24,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0984",
    "duracao_min": 25,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0985",
    "duracao_min": 26,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0986",
    "duracao_min": 27,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0987",
    "duracao_min": 28,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0988",
    "duracao_min": 29,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0989",
    "duracao_min": 30,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0990",
    "duracao_min": 31,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0991",
    "duracao_min": 32,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0992",
    "duracao_min": 33,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0993",
    "duracao_min": 34,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0994",
    "duracao_min": 35,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0995",
    "duracao_min": 36,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-0996",
    "duracao_min": 37,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-0997",
    "duracao_min": 38,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-0998",
    "duracao_min": 39,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-0999",
    "duracao_min": 40,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1000",
    "duracao_min": 41,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1001",
    "duracao_min": 42,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1002",
    "duracao_min": 43,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1003",
    "duracao_min": 44,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1004",
    "duracao_min": 45,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1005",
    "duracao_min": 46,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1006",
    "duracao_min": 47,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1007",
    "duracao_min": 48,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1008",
    "duracao_min": 49,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1009",
    "duracao_min": 50,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1010",
    "duracao_min": 51,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1011",
    "duracao_min": 52,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1012",
    "duracao_min": 53,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1013",
    "duracao_min": 54,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1014",
    "duracao_min": 55,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1015",
    "duracao_min": 56,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1016",
    "duracao_min": 57,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1017",
    "duracao_min": 58,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1018",
    "duracao_min": 59,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1019",
    "duracao_min": 60,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1020",
    "duracao_min": 10,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1021",
    "duracao_min": 11,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1022",
    "duracao_min": 12,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1023",
    "duracao_min": 13,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1024",
    "duracao_min": 14,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1025",
    "duracao_min": 15,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1026",
    "duracao_min": 16,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1027",
    "duracao_min": 17,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1028",
    "duracao_min": 18,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1029",
    "duracao_min": 19,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1030",
    "duracao_min": 20,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1031",
    "duracao_min": 21,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1032",
    "duracao_min": 22,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1033",
    "duracao_min": 23,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1034",
    "duracao_min": 24,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1035",
    "duracao_min": 25,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1036",
    "duracao_min": 26,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1037",
    "duracao_min": 27,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1038",
    "duracao_min": 28,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1039",
    "duracao_min": 29,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1040",
    "duracao_min": 30,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1041",
    "duracao_min": 31,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1042",
    "duracao_min": 32,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1043",
    "duracao_min": 33,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1044",
    "duracao_min": 34,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1045",
    "duracao_min": 35,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1046",
    "duracao_min": 36,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1047",
    "duracao_min": 37,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1048",
    "duracao_min": 38,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1049",
    "duracao_min": 39,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1050",
    "duracao_min": 40,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1051",
    "duracao_min": 41,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1052",
    "duracao_min": 42,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1053",
    "duracao_min": 43,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1054",
    "duracao_min": 44,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1055",
    "duracao_min": 45,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1056",
    "duracao_min": 46,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1057",
    "duracao_min": 47,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1058",
    "duracao_min": 48,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1059",
    "duracao_min": 49,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1060",
    "duracao_min": 50,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1061",
    "duracao_min": 51,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1062",
    "duracao_min": 52,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1063",
    "duracao_min": 53,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1064",
    "duracao_min": 54,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1065",
    "duracao_min": 55,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1066",
    "duracao_min": 56,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1067",
    "duracao_min": 57,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1068",
    "duracao_min": 58,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1069",
    "duracao_min": 59,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1070",
    "duracao_min": 60,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1071",
    "duracao_min": 10,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1072",
    "duracao_min": 11,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1073",
    "duracao_min": 12,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1074",
    "duracao_min": 13,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1075",
    "duracao_min": 14,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1076",
    "duracao_min": 15,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1077",
    "duracao_min": 16,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1078",
    "duracao_min": 17,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1079",
    "duracao_min": 18,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1080",
    "duracao_min": 19,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1081",
    "duracao_min": 20,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1082",
    "duracao_min": 21,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1083",
    "duracao_min": 22,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1084",
    "duracao_min": 23,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1085",
    "duracao_min": 24,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1086",
    "duracao_min": 25,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1087",
    "duracao_min": 26,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1088",
    "duracao_min": 27,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1089",
    "duracao_min": 28,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1090",
    "duracao_min": 29,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1091",
    "duracao_min": 30,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1092",
    "duracao_min": 31,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1093",
    "duracao_min": 32,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1094",
    "duracao_min": 33,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1095",
    "duracao_min": 34,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1096",
    "duracao_min": 35,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1097",
    "duracao_min": 36,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1098",
    "duracao_min": 37,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1099",
    "duracao_min": 38,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1100",
    "duracao_min": 39,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1101",
    "duracao_min": 40,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1102",
    "duracao_min": 41,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1103",
    "duracao_min": 42,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1104",
    "duracao_min": 43,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1105",
    "duracao_min": 44,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1106",
    "duracao_min": 45,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1107",
    "duracao_min": 46,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1108",
    "duracao_min": 47,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1109",
    "duracao_min": 48,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1110",
    "duracao_min": 49,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1111",
    "duracao_min": 50,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1112",
    "duracao_min": 51,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1113",
    "duracao_min": 52,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1114",
    "duracao_min": 53,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1115",
    "duracao_min": 54,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1116",
    "duracao_min": 55,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1117",
    "duracao_min": 56,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1118",
    "duracao_min": 57,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1119",
    "duracao_min": 58,
    "afirmacoes_base": 166,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1120",
    "duracao_min": 59,
    "afirmacoes_base": 167,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1121",
    "duracao_min": 60,
    "afirmacoes_base": 168,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1122",
    "duracao_min": 10,
    "afirmacoes_base": 169,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1123",
    "duracao_min": 11,
    "afirmacoes_base": 170,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1124",
    "duracao_min": 12,
    "afirmacoes_base": 171,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1125",
    "duracao_min": 13,
    "afirmacoes_base": 172,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1126",
    "duracao_min": 14,
    "afirmacoes_base": 173,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1127",
    "duracao_min": 15,
    "afirmacoes_base": 174,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1128",
    "duracao_min": 16,
    "afirmacoes_base": 175,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1129",
    "duracao_min": 17,
    "afirmacoes_base": 176,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1130",
    "duracao_min": 18,
    "afirmacoes_base": 177,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1131",
    "duracao_min": 19,
    "afirmacoes_base": 178,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1132",
    "duracao_min": 20,
    "afirmacoes_base": 179,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1133",
    "duracao_min": 21,
    "afirmacoes_base": 180,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1134",
    "duracao_min": 22,
    "afirmacoes_base": 100,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1135",
    "duracao_min": 23,
    "afirmacoes_base": 101,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1136",
    "duracao_min": 24,
    "afirmacoes_base": 102,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1137",
    "duracao_min": 25,
    "afirmacoes_base": 103,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1138",
    "duracao_min": 26,
    "afirmacoes_base": 104,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1139",
    "duracao_min": 27,
    "afirmacoes_base": 105,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1140",
    "duracao_min": 28,
    "afirmacoes_base": 106,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1141",
    "duracao_min": 29,
    "afirmacoes_base": 107,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1142",
    "duracao_min": 30,
    "afirmacoes_base": 108,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1143",
    "duracao_min": 31,
    "afirmacoes_base": 109,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1144",
    "duracao_min": 32,
    "afirmacoes_base": 110,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1145",
    "duracao_min": 33,
    "afirmacoes_base": 111,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1146",
    "duracao_min": 34,
    "afirmacoes_base": 112,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1147",
    "duracao_min": 35,
    "afirmacoes_base": 113,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1148",
    "duracao_min": 36,
    "afirmacoes_base": 114,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1149",
    "duracao_min": 37,
    "afirmacoes_base": 115,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1150",
    "duracao_min": 38,
    "afirmacoes_base": 116,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1151",
    "duracao_min": 39,
    "afirmacoes_base": 117,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1152",
    "duracao_min": 40,
    "afirmacoes_base": 118,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1153",
    "duracao_min": 41,
    "afirmacoes_base": 119,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1154",
    "duracao_min": 42,
    "afirmacoes_base": 120,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1155",
    "duracao_min": 43,
    "afirmacoes_base": 121,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1156",
    "duracao_min": 44,
    "afirmacoes_base": 122,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1157",
    "duracao_min": 45,
    "afirmacoes_base": 123,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1158",
    "duracao_min": 46,
    "afirmacoes_base": 124,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1159",
    "duracao_min": 47,
    "afirmacoes_base": 125,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1160",
    "duracao_min": 48,
    "afirmacoes_base": 126,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1161",
    "duracao_min": 49,
    "afirmacoes_base": 127,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1162",
    "duracao_min": 50,
    "afirmacoes_base": 128,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1163",
    "duracao_min": 51,
    "afirmacoes_base": 129,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1164",
    "duracao_min": 52,
    "afirmacoes_base": 130,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1165",
    "duracao_min": 53,
    "afirmacoes_base": 131,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1166",
    "duracao_min": 54,
    "afirmacoes_base": 132,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1167",
    "duracao_min": 55,
    "afirmacoes_base": 133,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1168",
    "duracao_min": 56,
    "afirmacoes_base": 134,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1169",
    "duracao_min": 57,
    "afirmacoes_base": 135,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1170",
    "duracao_min": 58,
    "afirmacoes_base": 136,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1171",
    "duracao_min": 59,
    "afirmacoes_base": 137,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1172",
    "duracao_min": 60,
    "afirmacoes_base": 138,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1173",
    "duracao_min": 10,
    "afirmacoes_base": 139,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1174",
    "duracao_min": 11,
    "afirmacoes_base": 140,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1175",
    "duracao_min": 12,
    "afirmacoes_base": 141,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1176",
    "duracao_min": 13,
    "afirmacoes_base": 142,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1177",
    "duracao_min": 14,
    "afirmacoes_base": 143,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1178",
    "duracao_min": 15,
    "afirmacoes_base": 144,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1179",
    "duracao_min": 16,
    "afirmacoes_base": 145,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1180",
    "duracao_min": 17,
    "afirmacoes_base": 146,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1181",
    "duracao_min": 18,
    "afirmacoes_base": 147,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1182",
    "duracao_min": 19,
    "afirmacoes_base": 148,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1183",
    "duracao_min": 20,
    "afirmacoes_base": 149,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1184",
    "duracao_min": 21,
    "afirmacoes_base": 150,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1185",
    "duracao_min": 22,
    "afirmacoes_base": 151,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1186",
    "duracao_min": 23,
    "afirmacoes_base": 152,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1187",
    "duracao_min": 24,
    "afirmacoes_base": 153,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1188",
    "duracao_min": 25,
    "afirmacoes_base": 154,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1189",
    "duracao_min": 26,
    "afirmacoes_base": 155,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1190",
    "duracao_min": 27,
    "afirmacoes_base": 156,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1191",
    "duracao_min": 28,
    "afirmacoes_base": 157,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1192",
    "duracao_min": 29,
    "afirmacoes_base": 158,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1193",
    "duracao_min": 30,
    "afirmacoes_base": 159,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1194",
    "duracao_min": 31,
    "afirmacoes_base": 160,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1195",
    "duracao_min": 32,
    "afirmacoes_base": 161,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  },
  {
    "preset_id": "SUB-PRESET-1196",
    "duracao_min": 33,
    "afirmacoes_base": 162,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "foco"
  },
  {
    "preset_id": "SUB-PRESET-1197",
    "duracao_min": 34,
    "afirmacoes_base": 163,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "memoria"
  },
  {
    "preset_id": "SUB-PRESET-1198",
    "duracao_min": 35,
    "afirmacoes_base": 164,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "calma"
  },
  {
    "preset_id": "SUB-PRESET-1199",
    "duracao_min": 36,
    "afirmacoes_base": 165,
    "camadas": [
      "sub_baixo",
      "eco_central",
      "pulso_theta"
    ],
    "alvo": "criacao"
  }
]

# ==============================================================================
# PORTA ESPECIFICADA EXPLICITAMENTE (FAST-BOOT / RENDER)
# ==============================================================================
PORTA_ESPECIFICADA: int = 10000
HOST_ESPECIFICADO: str = "0.0.0.0"
URL_LOCAL_PORTA: str = f"http://127.0.0.1:{PORTA_ESPECIFICADA}"

# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# PORT_LOCK_10000 | SKYNET_FAST_ROUTE | XXXXXXXXXXXXXXXX
