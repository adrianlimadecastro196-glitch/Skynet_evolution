#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKYNET EVOLUTION v37.0 DEUSA DE DEFESA CIBERNÉTICA // HUD TÁTICO GLOBAL - ARQUIVO UNICO (Python puro, somente biblioteca padrao)

Este arquivo JUNTA o app.py antigo com o skynet_biblioteca.py: voce so precisa
colar ESTE arquivo como app.py no GitHub. Nao existe mais nenhum import externo.

ARQUITETURA EM DUAS CAMADAS
  1. CAMADA DE TEXTO: API do muapi.ai (formato OpenAI, Llama 3.3 70B) escreve
     afirmacoes, beneficios e sinais em detalhe e responde o chat do painel.
     Sem chave => fallback local automatico (banco de dados expandido abaixo).
  2. CAMADA DE CODIGO (nativa): injeta o texto no compilador de som de 1 hora
     para o Termux. Telemetria dos jogos, Firewall e memoria seguem por regras.
"""

import argparse
import hashlib
import hmac
import ipaddress
import json
import math
import os
import re
import signal
import sys
import threading
import time
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

# ===========================================================================
# CHECKLIST FECHADO DE IP & PERÍMETRO (AEGIS-VALKYRIE)
# 1. IP confiável: loopback (127.0.0.1 / ::1) isento; X-Forwarded-For validado
#    com parse estrito via ipaddress antes de aplicar rate-limit/ban.
# 2. Auth nas rotas: rotas operacionais/mutáveis exigem token/sessão quando
#    expostas fora de loopback; rotas de leitura pública limitadas por janela.
# 3. Bloqueio de payload: filtro em camadas (tamanho, regex, assinatura SHA1)
#    antes de persistir ou chamar LLMs.
# 4. Headers: X-Content-Type-Options, X-Frame-Options, Cache-Control: no-store
#    e CORS explícito sem vazar credenciais.
# 5. Persistência: escrita atômica (.tmp -> os.replace), backup .bak, rotação
#    de log de segurança e flush em SIGTERM.
# ===========================================================================

AEGIS_REGRAS_SETOR_002 = {
    "AEGIS-RULE-0061": {
        "categoria": "HEURISTICA_VALKYRIE",
        "acao": "NEUTRALIZAR_PAYLOAD",
        "severidade": 3,
        "janela_s": 25,
        "latencia_alvo_ms": 12,
        "assinatura": "VALKYRIE-S002-R61",
        "ativo": True,
    },
    "AEGIS-RULE-0062": {
        "categoria": "SENTINELA_REDE_24",
        "acao": "BANIR_SUBREDE_E_ROTACIONAR",
        "severidade": 4,
        "janela_s": 30,
        "latencia_alvo_ms": 10,
        "assinatura": "VALKYRIE-S002-R62",
        "ativo": True,
    },
    "AEGIS-RULE-0063": {
        "categoria": "DEFESA_PERIMETRAL_L7",
        "acao": "BLOQUEAR_E_ISOLAR",
        "severidade": 5,
        "janela_s": 15,
        "latencia_alvo_ms": 8,
        "assinatura": "VALKYRIE-S002-R63",
        "ativo": True,
    },
}

MAX_PAYLOAD_BYTES = 1048576
DEFAULT_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store, no-cache, must-revalidate",
    "Content-Security-Policy": "default-src 'self' 'unsafe-inline' data:",
}

PAYLOAD_PATTERNS = [
    re.compile(r"(?i)<script\b[^>]*>"),
    re.compile(r"(?i)union\s+select\b"),
    re.compile(r"(?i)\b(drop|truncate|alter)\s+table\b"),
    re.compile(r"(?i)\.\./|\.\.\\"),
    re.compile(r"(?i)__import__|subprocess\.popen|os\.system"),
]


def validar_ip_confiavel(ip_bruto, trusted_proxies=None):
    """Valida IP via ipaddress e retorna (ip_normalizado, is_loopback, is_trusted_proxy)."""
    if not ip_bruto:
        return None, False, False
    limpo = str(ip_bruto).strip().split("%")[0]
    if limpo.startswith("[") and "]" in limpo:
        limpo = limpo[1:limpo.index("]")]
    if ":" in limpo and limpo.count(":") == 1 and "." in limpo:
        limpo = limpo.split(":", 1)[0]
    try:
        addr = ipaddress.ip_address(limpo)
    except ValueError:
        return None, False, False
    is_loop = bool(addr.is_loopback)
    proxies = trusted_proxies or set()
    is_proxy = is_loop or (str(addr) in proxies)
    return str(addr), is_loop, is_proxy


def extrair_ip_cliente(headers, peer_ip, trusted_proxies=None):
    """Resolve IP real aplicando parse estrito em X-Forwarded-For apenas se peer for proxy confiável."""
    peer_norm, peer_loop, peer_proxy = validar_ip_confiavel(peer_ip, trusted_proxies)
    if not peer_norm:
        return "0.0.0.0", False
    xff = headers.get("X-Forwarded-For") if headers else None
    if xff and peer_proxy:
        hops = [h.strip() for h in xff.split(",") if h.strip()]
        for hop in reversed(hops):
            hop_norm, hop_loop, hop_proxy = validar_ip_confiavel(hop, trusted_proxies)
            if hop_norm and not hop_proxy:
                return hop_norm, hop_loop
        if hops:
            hop_norm, hop_loop, _ = validar_ip_confiavel(hops[0], trusted_proxies)
            if hop_norm:
                return hop_norm, hop_loop
    return peer_norm, peer_loop


def inspecionar_payload(raw_bytes):
    """Camada de inspeção: tamanho, UTF-8, regex e assinatura SHA1."""
    if raw_bytes is None:
        return False, "EMPTY_PAYLOAD", ""
    if len(raw_bytes) > MAX_PAYLOAD_BYTES:
        return False, "PAYLOAD_TOO_LARGE", ""
    sha1_sig = hashlib.sha1(raw_bytes).hexdigest()
    try:
        texto = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return False, "INVALID_UTF8", sha1_sig
    for pat in PAYLOAD_PATTERNS:
        if pat.search(texto):
            return False, f"PATTERN_MATCH:{pat.pattern}", sha1_sig
    return True, "OK", sha1_sig


class PerimeterGuard:
    def __init__(self, rate_limit=60, window_s=60, ban_s=300, auth_token=""):
        self.rate_limit = rate_limit
        self.window_s = window_s
        self.ban_s = ban_s
        self.auth_token = auth_token or os.environ.get("SKYNET_ADMIN_TOKEN", "")
        self.hits = defaultdict(deque)
        self.banned_until = {}
        self.audit_log = deque(maxlen=2000)
        self.lock = threading.Lock()

    def check_auth(self, headers, is_loopback, require_token=False):
        if is_loopback and not require_token:
            return True
        if not self.auth_token:
            return is_loopback
        provided = ""
        if headers:
            auth_hdr = headers.get("Authorization", "")
            if auth_hdr.startswith("Bearer "):
                provided = auth_hdr[7:].strip()
            if not provided:
                provided = headers.get("X-Skynet-Token", "").strip()
        if not provided:
            return False
        return hmac.compare_digest(provided, self.auth_token)

    def allow_request(self, ip, path, is_loopback):
        now = time.time()
        with self.lock:
            exp = self.banned_until.get(ip, 0)
            if exp > now:
                self._record(ip, path, "BANNED", int(exp - now))
                return False, "IP_BANNED"
            if is_loopback:
                self._record(ip, path, "LOOPBACK_ALLOW", 0)
                return True, "LOOPBACK_EXEMPT"
            q = self.hits[ip]
            while q and (now - q[0]) > self.window_s:
                q.popleft()
            if len(q) >= self.rate_limit:
                self.banned_until[ip] = now + self.ban_s
                self._record(ip, path, "RATE_LIMIT_BAN", self.ban_s)
                return False, "RATE_LIMIT_EXCEEDED"
            q.append(now)
            self._record(ip, path, "ALLOW", 0)
            return True, "OK"

    def _record(self, ip, path, status, ttl):
        self.audit_log.append({
            "ts": round(time.time(), 3),
            "ip": ip,
            "path": path,
            "status": status,
            "ttl": ttl,
        })


class AtomicMemoryStore:
    def __init__(self, path="skynet_memoria.json"):
        self.path = path
        self.lock = threading.Lock()
        self.state = {
            "version": "v38.0-AEGIS-DEUSA-MAX",
            "pg_log10": 12.4,
            "synapses": 98400,
            "iq_index": 214,
            "rules_count": 0,
            "events": [],
        }
        self.load()

    def load(self):
        with self.lock:
            for candidate in (self.path, self.path + ".bak"):
                if os.path.exists(candidate):
                    try:
                        with open(candidate, "r", encoding="utf-8") as f:
                            data = json.load(f)
                        if isinstance(data, dict):
                            self.state.update(data)
                            return
                    except Exception:
                        continue

    def save(self):
        with self.lock:
            parent = os.path.dirname(os.path.abspath(self.path))
            os.makedirs(parent, exist_ok=True)
            tmp_path = f"{self.path}.{os.getpid()}.tmp"
            bak_path = f"{self.path}.bak"
            payload = json.dumps(self.state, ensure_ascii=False, indent=2)
            with open(tmp_path, "w", encoding="utf-8") as f:
                f.write(payload)
                f.flush()
                os.fsync(f.fileno())
            if os.path.exists(self.path):
                try:
                    with open(self.path, "rb") as src, open(bak_path, "wb") as dst:
                        dst.write(src.read())
                except Exception:
                    pass
            os.replace(tmp_path, self.path)


# ===========================================================================
# CATÁLOGO DETERMINÍSTICO DE ASSINATURAS E PERFIS AEGIS (EXPANDIDO)
# ===========================================================================
AEGIS_CATALOG = {}
AEGIS_CATALOG["AEGIS-0001"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d790c23f8793efc0",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0002"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "377524c5a9710fa3",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0003"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9773ea6a6fa4893f",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0004"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cdb22f252222f6ce",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0005"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "62d4861fae938da8",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0006"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8e00c332f9003454",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0007"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4e61b1a547ad035d",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0008"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "744634f670845f72",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0009"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a514b09dbe8372d7",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0010"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "040c27beefbe2358",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0011"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3d61388e1fc27862",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0012"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "faa596c767767dde",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0013"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e0d6b87ef6e3b384",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0014"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9eaed26077081e89",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0015"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e77326573f14e116",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0016"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7f5b68810a784cea",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0017"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a188deabd4634893",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0018"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3ce3ee4b88704a12",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0019"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6fa37d37a2965fc2",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0020"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c776142b1a248ac6",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0021"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0eecbcc39f6e0a77",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0022"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "04df6e3d11e4f260",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0023"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b1d41ea7648a95fa",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0024"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa1d89660f916dc0",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0025"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "24bb40b0a679ebf4",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0026"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e72b4cd6d768819",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0027"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e0d14dc8683e9c92",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0028"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0e172d5cfeea4e05",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0029"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d6d25629175d4164",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0030"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3f586aeb60e646b6",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0031"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "85bf85dbe21f4f47",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0032"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f956a36d8fb38c99",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0033"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3174ec85f8ba370c",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0034"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "836665b619e3de36",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0035"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4f35442a5e699245",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0036"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc6f24c22e009520",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0037"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7bfad24a7e3c36ed",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0038"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2b27f8c3e17aebdc",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0039"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bee2e957f4eb6643",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0040"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "109af9c9d6e8281a",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0041"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "846488b45582b6d9",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0042"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0fdbb8663a684035",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0043"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ddc3b624012fafd",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0044"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b98f3006e970964a",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0045"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "203e6e6845050f6c",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0046"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9a8eaca96e6596a8",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0047"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f55ff356911ed693",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0048"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "99bdbe9ef2cbf070",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0049"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7bc582aaa53b6f86",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0050"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "921a6a14b7f19eb7",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0051"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "636d5734875fd785",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0052"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bfad6ee9a2e5b11d",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0053"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "70d4399d8ccf9d68",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0054"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b05634fa378836c",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0055"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "02259867014a32d2",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0056"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cd1e8711b397156c",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0057"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5340542bfc395045",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0058"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "59fb3d18c65bf274",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0059"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1fe8db3eb32eb5ba",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0060"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "36567339ab4bcf69",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0061"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b08842f2755eee22",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0062"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5964bf837bb66de3",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0063"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "da286d88a7870cef",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0064"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e2467650097c3f76",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0065"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8dd4826b718a6f28",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0066"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "de22675da400085c",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0067"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a7ad0409dac7b6ae",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0068"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "84835cf12d0273a6",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0069"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7af9e2ada0de6003",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0070"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4561680508599a4a",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0071"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3ce7eec4b392bff3",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0072"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a53901a3578cec52",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0073"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2d561cc166022cbf",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0074"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "64a11530c1adf2ae",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0075"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "922641dbe414189c",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0076"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f1658c6543a20a8b",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0077"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8e9dd447ea07d815",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0078"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3354a55e0b073a01",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0079"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e087a8f31b99c8d3",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0080"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b9bf8f98494e2f07",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0081"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8aa3be1000a100ac",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0082"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8f7cdb21f9540e58",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0083"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "246db6972df3815f",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0084"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "68b56611f11a7e5c",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0085"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cd72ad82642c82e2",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0086"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9d81e5a9a604d52e",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0087"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e91fee693eccd4cc",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0088"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d97f49e813a459db",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0089"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "803efe780bd477de",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0090"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "50e60ee1942a0733",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0091"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4b6ae2b45fab52a",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0092"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "49475e906fb39c58",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0093"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a14f35139e3dd1d4",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0094"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b068b27a6b7c3f3",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0095"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "66390012415a9db9",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0096"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8605c9dcd38d34e",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0097"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "278312deb83d08b9",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0098"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "271d6a2564b4e488",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0099"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1819ec2411ce5e59",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0100"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ce63b66194740e08",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0101"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "42735964525b7ac2",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0102"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d68c980ef114d7a1",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0103"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "92535168c896c8fd",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0104"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4b83bee3a47b90e1",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0105"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d314a60751ca11bf",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0106"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b289fbf5c2c439d6",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0107"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "129f1e9340698c6f",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0108"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d55d158ee0f87d1a",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0109"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "61b190c0bdb36837",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0110"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3bed51cf85c72946",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0111"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a53d0a726a777634",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0112"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "103c495771b254ec",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0113"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4be36bc1ad79f0c6",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0114"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7fae3b6a1ad59dd9",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0115"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5af62723fe7a7c88",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0116"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e5fee3360fab94c",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0117"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "98d235582e68d491",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0118"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b3a06fc740a13732",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0119"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cd8216b586609b06",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0120"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3e5dd21cd31b97d9",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0121"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6419e2764be7ba9d",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0122"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d29697e20131931c",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0123"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e8458db4b73680dc",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0124"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e87c22c3814be3dd",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0125"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b50df9f82db23377",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0126"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ae5c842533c8c33e",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0127"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "241f39110d43be45",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0128"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d7e7ddb649ee4301",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0129"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d1340fdf4b443db1",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0130"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b12d5305cc625c9",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0131"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "12bab7dc31e356ad",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0132"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8e1a21f9b3e7bb8e",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0133"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a93b28cc170e25d9",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0134"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d041379e8bdc476a",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0135"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "62055176ec773b4b",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0136"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6400730c96bfe117",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0137"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f516fb1d2f610186",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0138"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9ee67b341adc127c",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0139"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6e7d281178475135",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0140"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "91ce5708e23e1bd7",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0141"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ba438d28da5700db",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0142"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7f5ad7a27380de1c",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0143"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa600850bbceec39",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0144"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7bb86621362d3a7a",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0145"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3f0be46170478092",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0146"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bfcee1950fb49d9f",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0147"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e959dcd108aabeaf",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0148"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "56243ac8a56142a1",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0149"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "813d2279226df79d",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0150"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "287a212c36e8804b",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0151"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7e7691b7847eef4",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0152"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1f3ef2fec6bd7713",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0153"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a0fe2b5095b685a9",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0154"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5ece17dd909a93db",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0155"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ba66705127318979",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0156"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0e2ed71989fc7961",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0157"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f3829ea304a4892a",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0158"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b9eb5c95db680cc",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0159"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d308d54ac034e230",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0160"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f16875e45a097140",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0161"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6e7f6e6d5d03d81b",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0162"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "525ed2caddea0a27",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0163"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "95c457c9226343c7",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0164"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "621794572b702e6d",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0165"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cdbdfeccb3392a0f",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0166"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0ed1cd1b5b88d6a1",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0167"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5f481cd0a5338770",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0168"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9e57796e064d44da",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0169"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4fc45bd001855995",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0170"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "80ec463d460d5e72",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0171"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b1c7ec8b196d2745",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0172"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2a047e2aa0ad3ca6",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0173"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2442af3a1aa5ee5f",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0174"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3c5cea548890131c",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0175"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a04fd5708c916614",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0176"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "839ea4f052aad916",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0177"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0941eff57e3b1623",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0178"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f6ab5ba24e97baf4",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0179"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c66f5def5f042c39",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0180"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dd29620e1d0a0eec",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0181"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "326203d4764a22d5",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0182"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "728c48871de274a5",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0183"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c6c8c1e70fce0675",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0184"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e79219c7ec7aed13",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0185"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4a3af0bb380118f0",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0186"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "352bb85e00adeb53",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0187"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "95e67d3c32e87568",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0188"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "76818236560ca231",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0189"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "240928901286142d",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0190"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b892fc49529f2d07",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0191"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a91108e187d453e9",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0192"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "be67bc73e6106e89",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0193"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dcc7954ab2a83a7c",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0194"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b8819077ccca48b5",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0195"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "58594753b2721c6a",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0196"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3a730c2b86288147",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0197"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0771426e4aebbdf7",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0198"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9f57b36797610035",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0199"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a8159f8a99ce1bec",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0200"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e3d1982d2b07b35b",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0201"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8381de77cf077d18",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0202"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6e69dd3de09a0e8e",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0203"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ae11ead04b3ce3cd",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0204"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5489038e63dfa1a0",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0205"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "519fd73afc77cf9a",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0206"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2697e84f8138c542",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0207"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c24d6495c9ce3aea",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0208"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "edb535916b30d57e",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0209"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ed4b2b8b6d6158bf",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0210"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d65ed057c119610f",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0211"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6e9d594c59fec137",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0212"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d0c06235c1bd06ec",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0213"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3bd71d7eea006379",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0214"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5c2a2a3fc959dee7",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0215"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5e7ef4304ce2785",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0216"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d48665dbd8da0d84",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0217"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3f5e14ef5cd02de6",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0218"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eeea0d97f893c45f",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0219"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3cdcb647f4c90ac4",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0220"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d869ee92ce4ef925",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0221"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2edf636cabf21503",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0222"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b95812fcd3b5cb4c",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0223"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9ad7e1048aae65e1",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0224"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e3d53a450bb22331",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0225"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8371d4cb2d5d311d",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0226"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "24a7ad89a8e903c5",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0227"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ca9bb9e7199106ab",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0228"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4d63f320b13654e3",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0229"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "394d6f7991e85093",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0230"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dc84cd06d605b311",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0231"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "074356d7ae074b42",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0232"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bacce86425de19c2",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0233"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "20ffde56d0565c75",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0234"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2b6327c6b8f11283",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0235"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bdfd9dee6eb7433d",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0236"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9c4dc3c016667a4f",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0237"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b51daddd418d148f",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0238"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0f453b0fca69e1a9",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0239"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "134a1bdc44768300",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0240"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5c60137731bc9c91",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0241"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "318a3a2379c9c073",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0242"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "afeb10fada3d620a",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0243"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "35311c66e375489c",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0244"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1d8e789f09944562",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0245"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f2c72bee6043f7ed",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0246"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "192f856b33544e5c",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0247"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6e8873d15b9342a9",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0248"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c8a33b8352d82d15",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0249"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a9cadd848e6943e6",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0250"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7ea56666bf9d03b",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0251"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "713a8b720aae0c43",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0252"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c4001cf5bc5db78c",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0253"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "119173b17743d1aa",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0254"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8601668523537219",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0255"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "794bf7d05986daf7",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0256"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c92abda0f8e6b38c",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0257"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4cd7cbeec28cd53d",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0258"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9907582231c1f106",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0259"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0c85f774d9afad0b",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0260"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa919dab0094d673",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0261"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7ab2893a517a9bc0",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0262"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "67b42f51bb66a908",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0263"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c7778e1ad6c37427",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0264"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c6798fe8e8afe6c3",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0265"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "556a6fcbc389dea0",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0266"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fbc2bf6347c2bbff",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0267"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8024eec71ce85aa9",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0268"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0f3bfd7957f69b3f",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0269"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c0e7d881bc5add4d",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0270"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "82f838d009859846",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0271"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0b36032fab386261",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0272"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad9b53f76adef07c",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0273"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b4d3609fde8b94e",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0274"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e2168ec3165b5fd9",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0275"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b1e70e5499afc503",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0276"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3152f2a2c61259bd",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0277"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0da5fa36967d81d3",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0278"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fe91889f8857c99f",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0279"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4839affb8a50069a",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0280"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c43109b8030c9621",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0281"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "21a814aaea80c779",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0282"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a9fb2b7af9286db9",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0283"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8807dbc23fdb8368",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0284"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6fa9d9339872b634",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0285"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "328e04db7ee7cb8a",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0286"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bd84fffb0c81cd29",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0287"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4d245c0706ea971d",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0288"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1397644bcde1ec86",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0289"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f1bb83242e83d064",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0290"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c3f1d569c319bb63",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0291"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5a354f8f7c685efc",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0292"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8546377b888d4b0a",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0293"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8353608308c4e1b7",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0294"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "66a04f1a2ef15439",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0295"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9de8d9b79703ac33",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0296"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0f1fb1dc9be2415c",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0297"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ba1eea4c5f8dfba8",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0298"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dfd1656fd10ed7e7",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0299"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6d4d2de180f5691b",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0300"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d9308fa7ca4c7d6e",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0301"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cac7c7951dfda4c6",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0302"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "59f1d3ff103b17ea",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0303"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c2ba7e923b5acda8",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0304"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3d9262a6e248425d",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0305"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b55a305c2509501",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0306"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bdc70a89fe63cd74",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0307"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5d4e3365d13bb24",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0308"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8e5ea005d78e8a90",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0309"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a0b8b94ac89f7883",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0310"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dace000078dc73cc",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0311"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7caadfaeabf9ac6e",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0312"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "948f62f4cd9b382c",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0313"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8926d700a822440",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0314"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "69d018f7be78561f",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0315"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e94077582e6bea3f",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0316"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ef0c174a8a2af93f",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0317"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "da219107bf6ba0fb",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0318"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bd56e51cdb3f45b0",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0319"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7c7f07a1ad0f24e7",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0320"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e850f5e7684906e1",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0321"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6ed15596644b3bc8",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0322"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc86ded0233a5079",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0323"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0541141331273d3f",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0324"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f4494c9caedae291",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0325"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "014cee7925eb7615",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0326"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac7d8b8341a6774b",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0327"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1f3b36623e0218e8",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0328"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "debc44273b62d5d7",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0329"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e1da5a69fa4eb6dd",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0330"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "537983a993f3a4a7",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0331"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5f7f89fe844fc31b",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0332"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0ea4cc88946c2b22",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0333"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "143ca1e3be555cf6",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0334"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "68d4350549c949c4",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0335"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ee7a69a5ebb0f7c",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0336"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9bef549ce4ae1403",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0337"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "56913acf1a2f023e",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0338"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ef6118ae50e2b45",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0339"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d9005566d6af82ca",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0340"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ec77408c42ebd40",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0341"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fe5f03e2910d3cfe",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0342"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d5710fde377540a8",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0343"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db78a96b8316f351",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0344"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f8a512425f5e4c56",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0345"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eeb32715d66cb548",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0346"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4be7efe181264abc",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0347"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ec9803212f920f46",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0348"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ba14e3cad1559ba7",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0349"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "682c977e447c895e",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0350"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8ecb2cf3776783d6",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0351"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c02983225fbf67da",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0352"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a508fc3be3cef60f",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0353"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6860bd143443c55",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0354"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "29a9c2b8aef25db7",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0355"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8096beec1d1d1c4a",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0356"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4574cbd4f28beb24",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0357"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0fd24aabbbb9cfb7",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0358"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "86166e9bda928595",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0359"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7d35acc6cc861898",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0360"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "73148cf0dd8f08a7",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0361"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "af7253efc4614aec",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0362"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d0f57bc94b49cfa0",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0363"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b3161ed9b0ae0c2f",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0364"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8651a18a83ff0e0c",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0365"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d7df384106f2620d",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0366"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "328564007e1140b2",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0367"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "261bf7f42cb5335f",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0368"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ef5bf501b6248d16",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0369"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d5ef3c9612ff6031",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0370"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0b77df3a62275bb5",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0371"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "74d082e4abdd7580",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0372"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "868d2fda7b079e9e",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0373"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4b87c255f4a434d1",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0374"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "705ac5160007b841",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0375"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1ef73f8d5663d5ad",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0376"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eea73bdbee99d905",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0377"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5198ae332565f197",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0378"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "45ecb69075854b1d",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0379"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e8521b87c3c97229",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0380"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f3750b9903db355c",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0381"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "70b48c67354595d9",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0382"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b1aac109712b8a6",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0383"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4e736bb98d96ec6",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0384"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ef019d993855a2f4",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0385"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ce397571e05d6c82",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0386"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "396220218c4d8cb5",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0387"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7e9e4e13efd90992",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0388"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "53c8fae1aa01afc5",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0389"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "697c346f19661465",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0390"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "042af4a15f37338a",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0391"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "da61a2629728e201",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0392"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "03f6893b575cdcd9",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0393"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb864da70db7accf",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0394"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d48ad1119ef2f042",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0395"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3ca11777e6c4412a",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0396"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d546b49ce9fca876",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0397"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8a2703c4fa25023",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0398"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e56dcbf643c87cb0",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0399"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c146b3be264ce9bd",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0400"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "86e596e30d7178ac",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0401"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "511f5baca46bd418",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0402"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1570dad068dfaa56",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0403"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "24037351fb5058bd",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0404"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9d35a584ead12ab4",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0405"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dfab7497330c3e18",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0406"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1297479ee6c84f19",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0407"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "40a638ecd2e7084c",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0408"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0f3b4d7c0e5146c5",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0409"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c9eff1bbdbdbe8f2",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0410"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "846765361874c724",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0411"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "55b1b06d81819538",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0412"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f0916e54d5f55d0a",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0413"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "840fbab5a43b09c1",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0414"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "754e2101f3033c1f",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0415"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5dfab27c7e2ed6b5",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0416"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "630ed70e8c25e901",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0417"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b8adbc5b8a47e81b",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0418"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b3a16aefdd4b0213",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0419"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b9d137e5874479d3",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0420"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "11f809a54b41faa2",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0421"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3746c3f5b6283bd9",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0422"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cbe8363a4a466ce6",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0423"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "70845ce15187f8ef",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0424"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e8f29f1765a215fb",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0425"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "466aa7ab38ee19ff",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0426"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7adfcd14d7eace2c",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0427"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "02aaf96b4a761814",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0428"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0d945442b1991cf4",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0429"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "496869f890d81cc6",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0430"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b3f8a68610d8b0a2",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0431"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ef0637911ce12e57",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0432"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6cdd7c8a4fae36b5",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0433"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d124ad62a7111d58",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0434"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f8a0f442ed9856b1",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0435"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a1a0409a59db850a",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0436"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6278d711e37d829b",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0437"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3bf3867ffaed054c",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0438"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f9604c60f7936c31",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0439"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4a52b57a886cb203",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0440"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1fd7e0e59c2e0e33",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0441"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0c1449e394e0a3d6",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0442"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb71e478aae28dbd",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0443"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db0feaaa6e0eaebb",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0444"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4f6812329e8e50a",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0445"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d44e2e83ac447773",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0446"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ae3efa37abd55275",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0447"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1d68ae581270d00f",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0448"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2a691709fc74c89f",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0449"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ca892742d3eb1c2",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0450"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "676cdd76bf67f400",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0451"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5f71b6e186bbeedf",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0452"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8ead24824ec31545",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0453"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fddfe426b9ac0610",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0454"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4123e13b50c655b6",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0455"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "71429385941669fb",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0456"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7980345fb2084e9",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0457"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ef4341fe13304bed",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0458"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "542c4788ecd3d2b0",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0459"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d3e9f938fefd9f5b",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0460"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "629f72df97856480",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0461"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "825e6202762f4537",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0462"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a3e7e873c7b1adb4",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0463"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f260c93f0234bf2d",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0464"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "76f0c2e16dc9432f",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0465"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "960b631f90532651",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0466"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e60cd0408ec66b42",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0467"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c91b2dd1af04c0c5",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0468"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7dbd810c6c76e771",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0469"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "09df2fe3623134db",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0470"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ae358c7ab98a1af1",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0471"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "82572cad77f6341d",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0472"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cde81f8edfd24520",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0473"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1271c128b326a3bc",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0474"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "98606dbcd2e766ff",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0475"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "699158459bdf52dd",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0476"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0b5532c91ed80754",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0477"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b7b91d34eefa0d11",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0478"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4528d2fe8a35e0be",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0479"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "537facd3375b8a48",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0480"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e6120a37b36fb28d",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0481"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "82aae1ebacd44846",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0482"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb8b6d9030937e3b",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0483"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f568c8e7e62d36f2",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0484"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "314cf72001f43030",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0485"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cff998442bc8ba34",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0486"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bb0ddacd3b87a86d",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0487"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c406cc352c942948",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0488"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e69aea51c2054ea6",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0489"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "52e32801fac64b09",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0490"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fcada909655a99cf",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0491"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8cf74842214cfdda",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0492"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7891691f049e04a9",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0493"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e414c8dee5c8247e",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0494"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5bdde29795645412",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0495"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f790dfcdc47950dc",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0496"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1151583173a3c8f0",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0497"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bfbf1d7928163724",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0498"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "254836e4f9839b0d",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0499"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "12f1f2c282e65bbd",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0500"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5704f50bb39e06df",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0501"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3e0d80e955ad3f98",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0502"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "26896228b4f12f53",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0503"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "27ee3dd8d08f904e",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0504"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eeee043aa84a9b28",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0505"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fdfb63622e143006",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0506"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "854db96a6ed03963",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0507"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cbf9bd1140fe508e",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0508"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "62d42b050e213cd9",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0509"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa409d197347db21",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0510"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "322ba42611a03b52",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0511"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b26da9702870e6f2",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0512"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ccd208ef87f754a6",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0513"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8f3515e42dbc4b9a",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0514"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "be222c844e5b5adf",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0515"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "33cbc68ec48206cb",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0516"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9d6ccc20fcfb817e",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0517"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e4ef072af05c9811",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0518"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d5dec12929035b8c",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0519"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0b9e5d5ff7c8c690",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0520"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "daef497559a57c2f",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0521"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3d089d1dc3af24ab",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0522"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8e0908fafdc13ba2",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0523"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2c2960622bf15fc9",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0524"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5ed4df25b232c4b0",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0525"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7020fd85d5ee66d9",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0526"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6ae5e987471a893e",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0527"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "947539e6fa298cc2",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0528"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "735a31904594e3a7",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0529"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "64151eb145814314",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0530"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4acf3ff68e9f0e7f",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0531"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d909cc5c0bb4b804",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0532"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "986e9e68e2cdb396",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0533"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ea88884fc5039ae8",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0534"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6c1c719d5c435e99",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0535"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3f49d8d3c472b745",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0536"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5edf815fb335315a",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0537"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "59c2cdac5b9518e3",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0538"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "88ba6bc61ba58c90",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0539"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4c9c7da8b500c3c9",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0540"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5fa5a870102ae7d7",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0541"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f169924082754639",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0542"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bb206bd089f6f4ea",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0543"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0fe4b095b3c5123e",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0544"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6985d4e461e900df",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0545"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ea76bdb2756930fa",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0546"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8218faa0fa0945db",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0547"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b2ef9e6a1ac4918",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0548"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8f4e022e4c024180",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0549"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "36cfec298b288380",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0550"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c9f7499f12d08bcb",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0551"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ffc5d853d4405a4d",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0552"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "253e64bbc3ab351b",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0553"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "859c7629c0082467",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0554"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0939885b454dd0ff",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0555"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d94e9de4c44129a9",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0556"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ede6134628950a5",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0557"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0cf98ba863b9f8be",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0558"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8f6d2fd512bb450",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0559"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bec9ddb4c2a73e5d",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0560"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2ad643c06fa45d70",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0561"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ccc1e7a04dc10c1",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0562"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e8da5eae50bcd5f7",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0563"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a626f37842e6cab2",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0564"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "63c21b11168dfb52",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0565"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd295bd1c3b832bd",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0566"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ab1bc6b7ed6f32a0",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0567"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6013504b1bdcdb35",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0568"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "517577b297220bf9",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0569"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "44e169246d095a83",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0570"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "291c7d376087d49b",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0571"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ffb37ba7f09f99a4",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0572"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "060a2d0d6cf4616f",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0573"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ae0c810616a08445",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0574"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e3c24ac61319e7c4",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0575"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "52143ab2f7859e4a",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0576"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b779c3155610976f",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0577"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e3a18a1447f13d9a",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0578"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bd716258cac672c1",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0579"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "63aac43676569c3c",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0580"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6c8cded0023e245e",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0581"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "917941b5e8c5e127",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0582"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9855e1d9c73b2609",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0583"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e260992933785bdb",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0584"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fdea246858fce854",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0585"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eb938082cc2c82c8",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0586"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "42caf06a7c730cc5",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0587"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a9ef9ad3f40fae70",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0588"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ed54a3a872a6f603",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0589"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "78ec6deac827c089",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0590"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2bcd5cd932d292c4",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0591"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dfa5cb6b3da2e64e",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0592"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d707dbe18275b3cf",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0593"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e0a2080f9e6246d1",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0594"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "674c2ae0e55dbddf",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0595"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "125a7245297ec6bc",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0596"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4ee168ad2da5dd7",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0597"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2fff5f6e17ba3149",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0598"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2960dada19ee65e3",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0599"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b0693db25de85229",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0600"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6ea530db439285a8",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0601"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db3ab3052810189c",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0602"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bcc7eeef366f42a6",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0603"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2e00889ef4375d16",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0604"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "180cd57340ce4942",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0605"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b044f1f213d7db8",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0606"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad97caf081e758c0",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0607"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0edeb9d996eabe20",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0608"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "79cae6a0f93f3049",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0609"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "002c5318feb94033",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0610"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "05f61f8c41c870b1",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0611"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8419b7b73055dae7",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0612"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c6126756bb7e5a35",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0613"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "78a9685fed3b7d4f",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0614"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9228d87f236755de",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0615"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "24f98bd2dea70b48",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0616"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9aca14adba1f3b83",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0617"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3346208399a67fa7",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0618"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4272f65af9f3c2e2",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0619"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c47c80aed8290c90",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0620"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "544b05e6aa1bbf51",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0621"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "54e1d464b6b79d55",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0622"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4339c14866fee31f",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0623"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "227b07eb107306a7",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0624"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f5ddbc90689baa47",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0625"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "85c2b249b2a32dbe",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0626"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "043a2efc9f67313f",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0627"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7c03d8acbf630b5",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0628"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "74af33d172bf3cbf",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0629"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "38f5b16467f84545",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0630"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db345f82be1a25c0",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0631"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5712c5a04635ca19",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0632"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3246ca8a95e5b154",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0633"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0952d43878078bcc",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0634"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5fad0fca36ac7c4d",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0635"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "707ee949bba9c697",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0636"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cce85dea31b3fef9",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0637"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "de85585ce5d74ff8",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0638"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5f1cf373d7f66fa7",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0639"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "00a259f1f7d9c09a",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0640"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a5551144219b3e3d",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0641"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d66d8993a471f3cc",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0642"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "739889998a5b84db",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0643"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7d4450fecc03f12c",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0644"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cd2593ccee8a671c",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0645"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "58c6c18a732f529d",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0646"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c0981473bdac6537",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0647"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "76baf3ba8a0fc0d1",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0648"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9d8ab1b394095e48",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0649"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "26aa525637213fd0",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0650"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "48508720394b8253",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0651"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "aa85f919a7bd208c",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0652"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "89d9b601f1804210",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0653"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b110feff21b4220b",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0654"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f1ed076b70202b8a",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0655"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "383fb07696358777",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0656"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9af658a16107ef5f",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0657"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4257e53a39f19f5b",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0658"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1a96ac2f7685324a",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0659"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cbfe5d9f6e2ca83e",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0660"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f56c90add5e94da0",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0661"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e89fb205ba9c36b6",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0662"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "72b782314964ce07",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0663"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5c928d7cdfbcb6fc",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0664"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b5a8ea56d8bb26dd",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0665"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f5f8f6341faece51",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0666"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4a468e6658b759b6",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0667"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b340262ebba522fa",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0668"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e1b0029deb4d27f6",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0669"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9c0b3c81918c30df",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0670"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3635bdd8fd461c4e",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0671"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "43cd26cf7d6f7558",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0672"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "df25766a301bc1ff",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0673"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9069888190edf5d",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0674"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9dac8317f24e1358",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0675"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "012ff1f81a5ac5c3",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0676"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1c02c32ec95da254",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0677"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4bce0448f65b3117",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0678"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ecbd29665cc1e454",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0679"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c484f9c8f2e014bb",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0680"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ec1a82257f0c5284",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0681"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8498bfe437ba4855",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0682"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f3ffa9e41c920469",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0683"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f8c0ed65cef85954",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0684"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5e11488207e61c7d",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0685"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d4f477ad9ebb0c76",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0686"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2249d006f9cd61bf",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0687"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0189684582301efd",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0688"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "92e8305afc8a3200",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0689"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "32109a4b38d1cbf3",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0690"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "13a997358d7290d1",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0691"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3c4640ac9341b57f",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0692"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c49e016d42db59b6",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0693"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a6816842c9be01f2",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0694"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f5d7520e9f6e8f70",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0695"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d126d3dc7f9bb176",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0696"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9c5c7b2d3804754b",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0697"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d51f9d33f7d93763",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0698"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "865fab4007bf86a0",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0699"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ea4e9f3247203065",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0700"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c4036b32affa8d18",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0701"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a89fcc084858e12b",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0702"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0e5d165cb27ce6ad",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0703"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "aeb9671c2a19daff",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0704"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "969947d569921468",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0705"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1926304ed5ae7636",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0706"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9a113e386e04c332",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0707"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d3b15a4bec58159e",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0708"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a2c8cb0157f9410b",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0709"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2b7c519cef246a9f",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0710"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ed52b39400a7fbd5",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0711"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "59629b815ac01d3b",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0712"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "828981d40c6447d0",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0713"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "01c0e9233cef3179",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0714"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b710f54c85714660",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0715"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d33a9be3e827fed0",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0716"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0ec385b96b545307",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0717"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "07a1ad9de9e824f6",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0718"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4e49d28e50869190",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0719"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9ed34272242b84fb",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0720"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "780c4b2f02461a0b",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0721"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1cbb4cba1936ab98",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0722"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2033274eb7a99308",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0723"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cf10dad011f56164",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0724"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cdb768db8b6aeb1d",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0725"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b99b8e932f0a8f9",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0726"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f548866146060520",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0727"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "29a2b681f871472d",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0728"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a75f231546428e40",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0729"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ba230c24aee93560",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0730"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "24189acabe7a3359",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0731"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b31120180bf0ad59",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0732"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a08d11ab7b28bedd",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0733"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "091087ebd7b121ee",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0734"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ace0419c92c41bba",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0735"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0a239ae6fb507796",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0736"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "70227e8168c654f2",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0737"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0701e371b026b636",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0738"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa2e131000d90ece",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0739"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "86b90f3a8551c24b",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0740"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5a8fa290dafbff71",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0741"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "871a88dd7b7abfd1",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0742"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d3ff3d8b657b348f",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0743"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "479f6eca21c7a82d",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0744"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f49c275f137d343a",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0745"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e987c3cf39700c66",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0746"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c191d8f15298bdbd",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0747"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d9688be50f6979f7",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0748"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "022f1c519c3f3997",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0749"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5eebbf28894989aa",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0750"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ca0c5253162ae80",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0751"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5c555b743b3591d",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0752"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4683f23541168b13",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0753"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c2691db6cef50d66",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0754"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9fbf0abde40b9a99",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0755"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bf450513ea893a16",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0756"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a066afd751049d36",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0757"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0c17bbda3acff0ad",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0758"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd37b6c0e8d238ff",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0759"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1303897c0357cceb",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0760"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "608ff6b6e175c657",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0761"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d26da6472f49df3a",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0762"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "890e6a36ecadf919",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0763"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a0ff29ef36a4829b",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0764"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "194d04dff3abc646",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0765"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7df7a2c958e2b952",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0766"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9ff2ea8cc8cc2f32",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0767"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "120f709ee77c6b33",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0768"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5e2fe0b6b2be2a13",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0769"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1de29d5e2ac49221",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0770"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a959b1d3ae2b5e56",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0771"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b77d874f62f59b20",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0772"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8ffd1c9d41a155e3",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0773"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "866d8da029389bbd",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0774"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "26845845e499b2da",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0775"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "48758885a7bdd972",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0776"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0da56e976fbf81de",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0777"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "23b0170189998849",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0778"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0b4619ed609e246f",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0779"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b961e8abffe41fd0",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0780"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "45af0bf7f2c93317",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0781"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bf37ed333beb1720",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0782"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "39acad06b60527f8",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0783"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0bbc72087121a0e3",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0784"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3895e0c2d37675e8",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0785"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "be97dd6d383d0b7d",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0786"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f3086ff71d7157af",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0787"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb108c4a41fd5899",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0788"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "221f639dc07493c7",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0789"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "229bf50ba7e34f0e",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0790"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb5f94a4f0f20c23",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0791"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db6461b2a9d70586",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0792"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "defc8a34cd4cc1c0",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0793"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b8bcff883b7540c1",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0794"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9e4347c51b2c88e",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0795"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "28a5e3274fcfa67d",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0796"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9e414768295d7c33",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0797"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d0def31d01a28e37",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0798"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f23c2df197d487fa",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0799"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c99251b176b3049b",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0800"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "33e15fcf3fb5eef9",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0801"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ae67ef9fdd74cb4d",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0802"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "596dc15fdcc30307",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0803"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "14ac349f6a23f174",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0804"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ba375f231a4268cb",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0805"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4973d09e2736b715",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0806"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1bf3e12d1bffc755",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0807"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "abfbd3dfde951e78",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0808"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "792b5b989ffba6e6",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0809"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "96e9ddcb2010fd6f",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0810"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "42af463894517688",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0811"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "919878ebf43b5b26",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0812"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fc6ac9ba09f658d7",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0813"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "90fb529826b0955b",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0814"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6eca69815be6a30b",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0815"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a53bb21945820162",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0816"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4dd24d795d6291fd",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0817"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f4a9428001bd4740",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0818"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8acc6ed10118aa41",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0819"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3a4ef42251e2cce8",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0820"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c8a1943c774d324d",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0821"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cb2098be52f1ffa0",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0822"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e84b4b3c3a8083d",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0823"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "565b8e59ce57dd82",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0824"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d520878600aa93fc",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0825"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e65f472c0b1ac91",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0826"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e68cdc8e3563bc64",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0827"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6c9c6d5a686ca372",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0828"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "864e33baa39ca5a3",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0829"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6461f24fcf52c4dd",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0830"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "11f3d5ff0f4310b2",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0831"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2fd61fd2a21ecdce",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0832"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6c44ecb6f531b053",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0833"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "55a27dba9b78bdeb",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0834"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d6efc3e8f3ff8e35",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0835"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3c87bd50328bc841",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0836"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "698b8aa707c541d5",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0837"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f204cd3b08997e53",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0838"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "63336bf3d15834e7",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0839"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "109463a538101689",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0840"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bea050b8e38f4c7c",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0841"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cd59cf9fadc58204",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0842"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "94eb39ec19d98254",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0843"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0039bcbba188e688",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0844"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cad03686552e8ae4",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0845"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dcc564764467384b",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0846"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "21cff316f58dcd3a",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0847"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1b2dda0b950cbf2a",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0848"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "120458f3922b4f37",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0849"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "41d09761fba046f9",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0850"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "88f17df140004657",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0851"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b67cad5ffd14ed16",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0852"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "19bf05ae59e1ce87",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0853"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "22c51983d1b55281",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0854"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8293c902fa957438",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0855"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc21b1ec07c6cd37",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0856"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eda138b8f48f3406",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0857"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e10116eedf070750",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0858"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fe52e7683ff8eaf5",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0859"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bd5e9f10d28a6e80",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0860"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1981fa45ef97e63c",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0861"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0dc826b4947ede75",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0862"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0266eb4cc3e8af23",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0863"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "874139ca86d3fd82",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0864"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "afc83b469a5207a9",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0865"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "80ab755541099fda",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0866"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9700cec2d86b7cd5",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0867"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "71c464ea2958115a",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0868"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "07d3114d320a1920",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0869"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "137db15583ca673f",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0870"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dbfe0fb91f6d0fc9",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0871"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3e8c59b0435c334b",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0872"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e1943fd1c514abc5",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0873"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "817aef2e558b1af2",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0874"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d4d9175361ff87fa",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0875"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1583c2530bf52075",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0876"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0d576b24abc170b9",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0877"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "37e1a97e3e874e27",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0878"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "16904025344be423",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0879"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "25f925c5131246c2",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0880"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d1aeb30ea53f2d31",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0881"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2e65ed85f8c65b6a",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0882"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "909ade0369e7cbb2",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0883"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "94ca9315b2ef0109",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0884"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0cbe893e1ff43b26",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0885"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "773a186906c6bd9b",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0886"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ace11875f5328f9b",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0887"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4fea4209294307b5",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0888"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "38b04ae3fab1e9b9",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0889"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ba43a87f8f585be2",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0890"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e8995903efbc77e7",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0891"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4de86eeb5ccaee59",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0892"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1bbf20bf65425c33",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0893"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b50dc5730963b1a7",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0894"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "16bd66dd5cc469fa",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0895"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9afa4302c14e2b0c",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0896"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0860cb92f12c0998",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0897"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5cba02d26b76ad3e",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0898"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "69205d61bc05ec5c",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0899"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8d7d53e79f662b15",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0900"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ec5bef637b028c5b",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0901"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4d0e5703445dc109",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0902"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f21ea354d36e7645",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0903"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b190617b77e04cb9",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0904"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c870e91171e115d6",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0905"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cec551b652fbdeb0",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0906"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac1483a210bd7863",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0907"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6107411ca6deee76",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0908"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9c151147088d18fc",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0909"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e30654e80a554763",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0910"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "80373025f0d4ff60",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0911"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a14acbc1e6d074f5",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0912"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e619f7d32ee1b7a3",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0913"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3220f426897969a2",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0914"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ccc0a129c530a42f",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0915"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3deea8a7e21cb76b",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0916"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5382f05d7ada759",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0917"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "11dd447118a226c4",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0918"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dc780b3e079de6ff",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0919"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b138d98e26c1c343",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0920"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e6a376945885c078",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0921"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "592b4e672222852b",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0922"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7ba540d29e991eea",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0923"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "055f855e279f1a72",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0924"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "be4f4301c2821660",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0925"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b10511d366e83a1e",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0926"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0b82ef56521f8f75",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0927"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e63be6022ae95183",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0928"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "01d10ce2276e7345",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0929"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5005066414866384",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0930"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c8461209b250e3a5",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0931"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "86cc990f0d0904dd",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0932"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "76ff8d4ce9f1e843",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0933"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad388a194cbed828",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0934"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "89f6df1f7202e5d6",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0935"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4aead3697b326b33",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0936"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "576296538de45c7b",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0937"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "455f21ace4797f0b",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0938"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b1df69e6bff58135",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0939"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "53dc6fc45bb4d571",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0940"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8b36bc82fc477662",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0941"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8705496d6ed1f9ab",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0942"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "260ec6618d32919d",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0943"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3070864fe829cffc",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0944"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f183c827fabcb592",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0945"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3c761b91ca051e66",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0946"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "61ba6a69318e86f2",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0947"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0ad54e5c5a09d381",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0948"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "896f7f049f013bd4",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0949"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0382f9b992b9e74e",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0950"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "907e7924b83e5f20",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0951"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd5c1253a259c62f",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0952"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b44a3ebee3a08ad",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0953"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "00ff0475afe6a27b",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0954"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "40ee6456cd54553d",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0955"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5aa8085860fb9bd",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0956"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8bebdc655dc1c0b3",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0957"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "50d270e5baf5b435",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0958"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3fa318688eb8151d",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0959"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7476f04ef9b8bfb0",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0960"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d547fd30a9bb9d68",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0961"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ff002f0d49315a34",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0962"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "da440ade2c762a62",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0963"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a9493505eb171d7a",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0964"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "746323af605c0b80",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0965"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7f18785c752ad43d",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0966"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "13319b6618a75513",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0967"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e35d438995a24be2",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0968"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1007021df89f9175",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0969"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "66b75fdfb65b67ef",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0970"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "40868055b0501ef0",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0971"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5683dbe3782dc4e2",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0972"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "61f1831079bd1e3e",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0973"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cf156d06d71447c8",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0974"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "01668882431a9ae5",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0975"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d3ca9869f6fb63ea",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0976"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e64ae49c8c022f91",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0977"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "741970b37fdb79cf",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0978"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1689b2ac497c65e0",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0979"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b0210f3543566480",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0980"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "165c1bc46f81932c",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0981"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c4cb1dc1988d48f5",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0982"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8d716d2667824fc3",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0983"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "12bd37d261d94c21",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0984"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f22947bc69c4d868",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0985"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2f37e47a4c05b334",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0986"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9f325d665d6100a3",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0987"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "75397d950402280e",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0988"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b7ee1358128f082",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0989"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9443b029fd97a9c6",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0990"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cab4420d675d336d",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0991"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "39dd90f832b25c45",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0992"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "44c8c50aa85d1b78",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0993"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "53a0b587b3592910",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0994"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "285a4a60c32c643c",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0995"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dcf5abce9802cb3a",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0996"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "91dc0e958f9b95cc",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0997"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cf1a8db9fd34f8ef",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0998"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "45c18e9214983783",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-0999"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0dc9b9ba880fd108",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1000"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "75d22c6ffd281209",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1001"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d4a549df623e92dc",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1002"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "93898b3d22fa3613",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1003"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5a7557e71b527cec",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1004"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "13d9c04288286346",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1005"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "71f2da81b89803b8",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1006"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c5bcd433fbd00a8a",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1007"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd18ae616fb914b4",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1008"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dd40455192c5f276",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1009"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6baa0636f75d09ff",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1010"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "645ebd22efba2c14",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1011"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "069910cdc0f76c02",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1012"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b79a3054bc4c0add",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1013"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a0f22397e5789edf",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1014"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9e9dc4f4b0373ce5",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1015"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8ed550931e6f84eb",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1016"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "67719ee3860518b7",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1017"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7fd735b6f2531a4c",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1018"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad20e8bc95056136",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1019"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "83e6d6aa27652185",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1020"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d5c72848caae0c1d",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1021"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5bcae8e821f7ed9f",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1022"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b2e4188b4116d9bb",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1023"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7285e4c8fcf55ab4",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1024"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "791079308694faed",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1025"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0148b8cee8e66171",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1026"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "baae0ba644ece856",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1027"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "358e0cc3198ad3b6",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1028"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5b7a33bb75b08e6c",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1029"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d0f9183f96434f90",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1030"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c28551d7785b7ca2",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1031"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b66ff95369b4ad27",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1032"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ce45a68da1dfb8ab",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1033"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5d76c629f607d919",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1034"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dddcbadb3a6be0a7",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1035"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cf68e35e3c85639d",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1036"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e6cc2d529835e8e9",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1037"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "405cb447160bc350",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1038"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3531c896173f5e4f",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1039"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b756237866079172",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1040"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "37ec215d39ec4d19",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1041"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eee2a268a354949b",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1042"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "67bfb95753367fdd",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1043"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a4885e8fb5b53059",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1044"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d349101f59c853c1",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1045"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5074969707604635",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1046"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "243732ae6b0c6d36",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1047"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7e2921ea08201470",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1048"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b517395c2578efea",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1049"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "65bb8146ae7f1a87",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1050"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5cef4d6105130b86",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1051"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2eda1054c955863c",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1052"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "72e1eac7dcc96101",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1053"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "279eb81887748ef3",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1054"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a2de163cec9f0bd6",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1055"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4c1a458e0675da3a",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1056"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4589a0c5cc90254d",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1057"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ebb7f2732c18ff07",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1058"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9639ef584bf96b7b",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1059"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "efb589220e8f6fc2",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1060"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8ca1dec7c504be98",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1061"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c262302846f0b0a5",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1062"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "06460900d1b47ddb",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1063"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "81c457b83b9f410d",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1064"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b15ab73482c70012",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1065"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad7fb0a998510678",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1066"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "27db171d425da746",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1067"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0eaed4d8c0270627",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1068"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2e47a102c30f8999",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1069"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e702bb9bd09eda39",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1070"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c500c29ab1f9ba53",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1071"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "80fd8cde7a84799f",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1072"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8b1117d920f8d0c9",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1073"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "87691f12e79be947",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1074"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ae1395c5d8b2fadd",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1075"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9c2334d2a6f6206f",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1076"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5554183c4f588c30",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1077"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3105555340ddc490",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1078"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "30b09f69355ec853",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1079"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e1ee9c55125d8e32",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1080"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1bbfbe8db8766512",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1081"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f490be64733752cc",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1082"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "81a370a636d488e6",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1083"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c65d9cd393f30fcd",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1084"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9a9b8ca0ada20d8b",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1085"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bbc894a75528967e",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1086"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "685346966dd4fc96",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1087"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5ea3e493f4de7b74",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1088"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c255912b2d6a416d",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1089"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ec95a7ea43962ff5",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1090"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "557d88265e88f0f9",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1091"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fab6760dcb6614ad",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1092"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bc91c78d201578e1",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1093"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "92e95635b68c8e40",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1094"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d9098d8ef4683943",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1095"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c328d4951278b8c8",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1096"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e49407a60a1a710d",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1097"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8bbd91475bf50ad3",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1098"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5d412ba37c2b1b02",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1099"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2240554ac5921afd",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1100"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "90738f11bdac5552",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1101"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0bdcae9d50bc4e01",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1102"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d023930519c3bb0f",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1103"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "249ff54be66ff1fb",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1104"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5d6be54e376daf96",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1105"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dd2ca1b95d830fe7",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1106"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "80af14f68e90851c",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1107"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ea06cb5c53729533",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1108"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "620c29d988c0a05e",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1109"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6a98479bf4f7684f",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1110"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7fd96c2fa9964e96",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1111"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "17ab8c3653b717d0",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1112"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a294cf4350a2fbc5",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1113"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bd166ae9df22ecf5",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1114"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b1f4b2996709a308",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1115"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8f4c16d62334f899",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1116"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b1d290de1274241e",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1117"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b249b0222527bc1e",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1118"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b1b3040269f61122",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1119"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b9f4748ec035ed5f",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1120"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b289fc3e8f98ce8d",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1121"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8a45bbf1daaa611e",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1122"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d2e957bbd4ab1cf2",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1123"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "50daf5e5a1a391f0",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1124"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a1c778b52fbb3436",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1125"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "12949c2df3c186c4",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1126"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bcb9fe081fbcf18a",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1127"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4026f087b780f891",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1128"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6f1eca5a2e3f468a",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1129"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "358a220036ee7afa",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1130"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "16dfc13cc4044060",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1131"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a3e81e96c365d629",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1132"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bd68664ae3683f4e",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1133"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "49463c706f23d2f5",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1134"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "602b25891328e91f",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1135"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "763274b1e67910e3",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1136"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5b7d92b0455c152a",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1137"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "37e80780780eff84",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1138"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "26425f5abd069aec",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1139"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad985ac2b45415d7",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1140"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd390d8aa101660a",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1141"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "81eb9727de91a888",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1142"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac1e6566c60d8392",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1143"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "83c4639c5385b4d3",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1144"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4bec7a200500659",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1145"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b2dfe10b540503d",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1146"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e59c22af9d7b35fe",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1147"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cfd85bff677511ab",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1148"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c90b3c48ce2de62c",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1149"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ae341300bd644e68",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1150"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d4629ffa756eb579",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1151"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4b906e7e4cf4af88",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1152"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5bc64c810c2b8a99",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1153"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c387d9603de5eedc",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1154"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "036e03d3d70b27bd",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1155"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e0d417ab1175fcc8",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1156"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5f4954d1444b82d4",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1157"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bfe4c6ce70c423b5",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1158"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "32d95cc89f868231",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1159"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2224b79022b01385",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1160"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "882adf0f31b7929f",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1161"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a7a9a8fa108e491b",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1162"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cd21f5019b34c397",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1163"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5c3e1123c2885843",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1164"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b1c182b824bdb7d3",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1165"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5e58f09058657f11",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1166"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac6303c4577b6707",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1167"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b2d86d9e4453481",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1168"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "aae865c8a8c0c558",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1169"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "216bd4e0f8496d15",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1170"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6a3c874f3ec4d41b",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1171"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9fcaec190a5c0131",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1172"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3d3de2a2b8c27a54",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1173"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3fe57e08932e5158",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1174"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "12cbce11e81d0696",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1175"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "86dc9a41812f8284",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1176"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2ed7e8d437d5ffd1",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1177"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c7a481679778f34d",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1178"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5ac25f7c1a9ea3fe",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1179"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9808991b12906614",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1180"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "daed3283ff416a5a",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1181"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d1e8e76e8fea80df",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1182"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "49dbbc6f61683387",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1183"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "871c1e5dda1667a9",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1184"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "acca4e66febe7f71",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1185"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0786464fb6ec9cf4",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1186"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "237093b847b11d2c",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1187"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "495f20933a58da99",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1188"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "90139b3cfc9b8456",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1189"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "36fd36a0fd08eefd",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1190"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3660a722760b5d1a",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1191"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7ebcce9e06914a67",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1192"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ed1c78843a3baaaa",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1193"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0391530ca14375ee",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1194"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5cdfc65d7bae8c8d",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1195"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "392b9b7946a56e79",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1196"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a353344ec3d2c5bd",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1197"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b16f555cf48ffc60",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1198"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cf1e8d4e701698f9",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1199"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a3964b093d26ac07",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1200"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8abe04fe5c7710ab",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1201"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e0b8b26ae4e399dc",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1202"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e3758da4e0f3392",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1203"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "93fd22464ecb5452",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1204"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac1b67f77d240528",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1205"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "acd91b7478ad6b6a",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1206"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a0bc121bb3d482a9",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1207"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "38f8d839f79c34d4",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1208"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bfaf1dce6e4ee790",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1209"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "088e65ce798fb3d1",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1210"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d524531f652a54d8",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1211"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "edfa152be5ad8541",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1212"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3a23c71aef7859fb",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1213"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e8ee1e80fb0a3ef5",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1214"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a071d74029249c97",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1215"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9784d28c8c0fb9de",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1216"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "46c73e30dc59ff07",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1217"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3935f44f198081a3",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1218"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4bd21b43177c2ba",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1219"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "51d37933a4852e93",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1220"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "081f38b85ccbd922",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1221"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "86ccd3a5bbb0de48",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1222"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ee2853aa87f20cf7",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1223"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5d214e61fc975d3a",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1224"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "80cd32074f74ea44",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1225"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9e0d811355ff7a51",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1226"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ef549f870f6cc929",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1227"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "73d26833fc8eee49",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1228"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3f8954a5b66bfaed",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1229"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dabd82c8e8bca0c5",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1230"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1c0711824bef7143",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1231"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9e64f3ea557a9c2c",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1232"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "155171b7ae7f38db",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1233"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a40d39b23b59405f",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1234"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3255a6d80b86df67",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1235"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "31eb5afd74c26f14",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1236"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6442f0837565b88",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1237"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2ba2ceb82b90d156",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1238"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7f1e67bc7a8622e1",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1239"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "276092b600691ec3",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1240"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a0fb2182f26aee52",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1241"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c45dceafb47c700a",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1242"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "79f11469605dbc2c",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1243"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "677c67edccbb91dd",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1244"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9f200667f363dc64",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1245"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3644b05799b311df",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1246"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8d5be61f98943e9",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1247"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "38e06dcf2f904d86",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1248"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "752b2637262904c8",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1249"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7dd608e2a5a30b7",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1250"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b44558050c08729",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1251"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b5e222eb076ae57f",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1252"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ecd4e9c45c4938d3",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1253"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2957ce4876d8d2ee",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1254"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2389547f28f8932b",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1255"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4521c3806a9e373e",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1256"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4ae8bc0a477c189",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1257"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c45e2cc6aab58e96",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1258"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "69cd6e461e3c3c6b",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1259"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "23ec73050d7a2b3c",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1260"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7160a897597f677b",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1261"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9cfb1638b42ab102",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1262"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7de013da041df3e9",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1263"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad5177a013b8ba04",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1264"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b803f079f6f8b6a8",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1265"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9a117b4bbfefdfc4",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1266"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b486d44fa2daa14",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1267"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5aca18531d639add",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1268"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "854e2ec0c91959b3",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1269"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd973b1e3c046770",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1270"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8232564b58c869d8",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1271"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b773b92472fe54b8",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1272"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6abe3d2db0962e3",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1273"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a6b9197620faac1c",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1274"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e3f7a3377be07b53",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1275"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f6660a1da168e0dd",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1276"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "73e789d82322274d",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1277"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e80cb9aa9d51fcc8",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1278"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e80a92fe4a629df0",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1279"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "15ce0ef6d798d23b",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1280"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7bc13b572837ea59",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1281"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dc9f346a784dc455",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1282"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "adde34ebf4be92a5",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1283"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "58b1ec0ad95573f9",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1284"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "166b503fd7c3af47",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1285"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b47e5bf175fa1739",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1286"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc9f0e5ae20ebfd7",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1287"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "36f7a94acc2a82e6",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1288"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a283c3ef10f2fe59",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1289"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc779dd2643a297e",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1290"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "809dee10de18c90f",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1291"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "838b51c2c81f8d1a",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1292"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "defeebfa71160965",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1293"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e17961362a84f107",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1294"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7a18459434d7af0",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1295"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b22cac3fcae3e112",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1296"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "98c6a14ad1358c4d",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1297"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f74835fd896b6393",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1298"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "92834a6b85ab6c57",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1299"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4b8b1de97c8a62ae",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1300"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1471e6cbdcdc6202",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1301"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ff15136902299ecb",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1302"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0a6811b67a692c44",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1303"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fc6ddf3a64ea24f6",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1304"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "18f999ab9d5f5046",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1305"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1a1e052c15e636fd",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1306"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "752ae105aa9d8cdb",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1307"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2735bf51c230f386",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1308"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b74d1eea6a36a16",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1309"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1fc546445c8f2acf",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1310"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1ef0ab2c91fd6d7f",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1311"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c260dd7b05c81b2c",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1312"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b9bea5fd108419d0",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1313"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "01ce4f3fc5acc33d",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1314"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c3f9b49ec6253dbb",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1315"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5ce84f97014c04ef",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1316"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c998528fd0af138b",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1317"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "69cf03d3aa9e25e8",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1318"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9b59663cc57dfca",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1319"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "54deb433edb1aec4",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1320"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2cc2f0b983f0a442",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1321"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a94e438ca8bac2cd",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1322"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1ba935379f34df0c",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1323"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c208306d3f22a335",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1324"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a7288e13a90f4b21",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1325"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e4a5454309e8c895",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1326"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eafc47279dac8d93",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1327"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "da36687e3d2c1711",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1328"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "644345ac552fc7e0",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1329"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3eebc84a580031d0",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1330"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fc1ae789bfef2b03",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1331"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7d05b36947a0d62",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1332"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e615cf03c29e4c9d",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1333"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ed6cc3c87c35e19f",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1334"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2b3ddb58b8645812",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1335"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7e5fbfc6ce58d14c",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1336"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "90feb5d7b131cade",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1337"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "32ab0d04a46569de",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1338"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "03d49fd983061a95",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1339"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e76c87e26aead18b",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1340"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2d4e574ce1081954",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1341"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "997e3c103c71c7b0",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1342"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "46e7f5c412370be2",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1343"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6ad2c23f4705ebcc",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1344"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8903b454975581a",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1345"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c4b015bb92fef284",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1346"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "21152dca6de63631",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1347"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b30dc9dfb82d822",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1348"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d68ac6466ef088d1",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1349"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b38ce8fae39123a",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1350"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e05c2d7747c78b67",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1351"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "259bd31abc35caef",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1352"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9a6eede840a13c3b",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1353"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "48c2a570e918cc7f",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1354"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4491673fd58c9f80",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1355"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6d7e772a36375e44",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1356"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "58baf7ccbe239986",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1357"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2111fe9b249f223b",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1358"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "22105b8990b8d256",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1359"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c6feb44c4d5949d9",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1360"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b5f431c42beb5d88",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1361"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9ceba32b8e093f62",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1362"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9a928797f0d31c5",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1363"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8363168789797487",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1364"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4aa4bad45ad23ae2",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1365"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "17c53ddb40eb9c37",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1366"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2704621446f439e1",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1367"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "870d91efb66c67b3",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1368"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dcb9a5e1563a6e6e",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1369"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "14e5755ab6ff50f7",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1370"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "83f9c6da4987ed8e",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1371"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "741334621e79f4bf",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1372"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5b4bd6833f482719",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1373"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "359581d847564017",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1374"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "436bd7de638a4010",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1375"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0c53a52ba07a5374",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1376"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "051e96aef7cef386",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1377"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ebe3040d703bd625",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1378"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1d84a4a8fce57780",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1379"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eb15ddc2bbaad876",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1380"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3ea85df380f057e7",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1381"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c3e94b8dfb52fc4b",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1382"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac68a39df12c9cb6",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1383"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "74c2b5afde4a3d3f",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1384"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac274b893ea3daca",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1385"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a40dcbbfe12d2883",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1386"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5203b808ba7635e2",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1387"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "04bc8385f3e05e30",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1388"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c7488392c263cec6",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1389"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "45ab67fa9f6bade6",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1390"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a18e1f30eb7d0b65",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1391"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "93623bfd16a5971e",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1392"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6777b9c15104126",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1393"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6d95f69d73cb6ea",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1394"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "154b761b80054847",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1395"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "52eb786c58d82e12",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1396"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bda49719e560bf10",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1397"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ecd50bc99765dd13",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1398"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "16c4f4099123e392",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1399"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4a7b5e714a6c3b03",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1400"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3f94d7b6cc535608",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1401"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1932d6635555cf0d",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1402"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4dda7df56f3b4dcf",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1403"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8bc576b105d81d6d",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1404"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f380ac952da3e964",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1405"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2850ef8e45ca2859",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1406"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c044e57845050675",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1407"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6afafc2cd84fed94",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1408"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "48bdca0fb5643b14",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1409"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1dd1cbfe4d50ed54",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1410"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "27ae39249b24e590",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1411"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "736fed0c2b36ab89",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1412"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7f688ae591659541",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1413"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "96296e0af10452ee",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1414"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b58deafacf0d4f4e",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1415"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3c1b52e40d07a6de",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1416"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c21b1acd866ee806",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1417"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "278e032ade493644",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1418"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "acd9b53f34ad09fc",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1419"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8314b7eb4526112c",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1420"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bb04e52163d8d4ad",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1421"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc68e123a7226e55",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1422"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2c795fd18a2173dd",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1423"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b44ea1f853bc829",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1424"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5e6d9b2216ffc66e",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1425"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3871a45b0f85b872",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1426"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a642d4e690994a3e",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1427"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eb78517eae708f33",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1428"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b190e01bdddb330",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1429"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9dc7739aeeab0ad1",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1430"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bc2319abd448062f",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1431"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cf6a923c2cb4234f",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1432"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c3c664eadbd18f80",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1433"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "47b593261546789c",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1434"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0f41ca402f30291b",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1435"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "769f3f22136cc777",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1436"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ebd27af34ec4bed1",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1437"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad932aca0d693bfd",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1438"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9d823abdc73393c9",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1439"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2fae060b69752d2d",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1440"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e90ff3c59c4953a6",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1441"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5f3da57cc48badfb",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1442"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e36f39a3880d5e04",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1443"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "918445238340e1d3",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1444"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "388531d331d9c748",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1445"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "de34c6f3c6cc8e74",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1446"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5a932d554b8b135",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1447"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2c3e0bd52e7fc4a4",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1448"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "319c54462aae1a9c",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1449"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "946093b1437fa3db",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1450"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6893f3a827e09b0",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1451"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "94dca2502119ff4e",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1452"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "128a5d8df479e131",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1453"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "acdff87f83dda57d",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1454"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "310a9198da0bc894",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1455"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a93a88c0c1c8c4a4",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1456"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fff734842b9e887c",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1457"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e0517f6d258f9256",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1458"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "82d35d73342680d6",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1459"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b72004474d890c2",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1460"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8f6fed77e892b9a6",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1461"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0a2ce61e9608b404",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1462"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5404c5d6139fa027",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1463"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a6ee42a567a9fe82",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1464"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "caa64a0ea5ca2bbc",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1465"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "da2ca529561578ff",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1466"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1fee19ed9d4ed255",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1467"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "49fd4c3e7afa49da",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1468"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "120abd0cc97feb01",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1469"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a6b496598d5b3b0c",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1470"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4f63a33694123a14",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1471"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3378ec273c91e201",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1472"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b11dde3ede6c2692",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1473"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9c1c8966cd4be3e9",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1474"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f5d7d52a2827013b",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1475"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6e97158eea5ba9c0",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1476"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7c6799ffe4915383",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1477"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0aa4739110bb7fd0",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1478"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "06c3f80685d0d30c",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1479"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "86cbe62cc4f3b26e",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1480"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d81c612608bdea64",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1481"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "27e847eddf0c6922",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1482"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "de7c7e96b5de04af",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1483"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "83dea9a8b3b8ea31",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1484"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "65ae924adc5e68cc",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1485"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1b55a476429ae395",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1486"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0352b8efe77eb5ed",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1487"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "75ab389ac201e425",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1488"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2e4eaf260464895c",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1489"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ad35b0997d0aa0a0",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1490"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0faf7f76eaac9553",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1491"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4c15c8e0a0bbaf98",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1492"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e1f28fcf7f0b1edf",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1493"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd9cbc8016d56dc1",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1494"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "156c1c60daa7114a",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1495"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2ee8d0c4053714cb",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1496"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7ab95cce204dc9c4",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1497"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0edfdea5864cf0dd",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1498"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f81ef4cf47862dc2",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1499"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "06ee2d00aaac8d30",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1500"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "267cd7fd393b7e51",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1501"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cf499687fa3e98ab",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1502"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "899129adc5c66143",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1503"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1685e818c7d14e60",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1504"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5510f79bf4b481b0",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1505"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1843b5d790616a01",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1506"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b2858d3383521235",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1507"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4cd5cd01a82e1261",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1508"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ce278f841c28cf95",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1509"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "aabc555f6039f014",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1510"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "59e3fc6c79e607f7",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1511"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8aa4202eaf636278",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1512"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ca23474af0ffc813",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1513"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "024ee31f38805690",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1514"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e97b88435cfccc0f",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1515"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fec2089352e6f785",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1516"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "13b4d1cd37633d15",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1517"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "482bae3416283c63",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1518"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6ed9fc8e7c06fa8e",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1519"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ccc4e018bfbfe84a",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1520"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "065bfdd63d5a0e1b",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1521"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f4db2616a270d82a",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1522"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "aa898111e49281d6",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1523"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1fa4ca3b1f8b29c9",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1524"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "45f379fd300652a5",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1525"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "02d5c24487328ae5",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1526"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "58c7e9a474f184e3",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1527"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "870d52319cf181ce",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1528"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "437fc38f02e02d11",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1529"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a092c1c6a5548f09",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1530"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e8aef414063cbbe7",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1531"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "60106ccb6e01f455",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1532"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dbc7eddcc7f1135b",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1533"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8770e19c51eee402",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1534"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c2dc7b754bb3725c",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1535"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a14e846b2dfb8b9f",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1536"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6a9aae53a4e15380",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1537"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8724842a94d7e9c2",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1538"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa024b2f1ae72add",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1539"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "73db0f18dea66c8c",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1540"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d801bfbe728a2f72",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1541"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "10cffaaa06b5d2eb",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1542"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8d0c1f347964b1d",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1543"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f844b36b9896383e",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1544"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "665f664d6a6297c4",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1545"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f26786fd2b5b8aac",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1546"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "96a396e154168189",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1547"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7616f18e26cdee53",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1548"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3a10c9dda4a156c2",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1549"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bf2c3b41236ae878",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1550"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "36b9315ba7ca6784",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1551"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d31156ee9d06f8ba",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1552"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "67998bcdd3628025",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1553"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "007b19be34b78c09",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1554"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d2f882906820ef6c",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1555"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2ebe6927db3e5675",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1556"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "993488365bc2b3e5",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1557"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6749db9c5bb9da70",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1558"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3e98854e8006879e",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1559"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ba2eebb5c04650c3",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1560"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cdc033e4abd3b6e0",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1561"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "750c315ab4514004",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1562"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0fe96acffbe2ce5f",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1563"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0dc5f1ab7c4035c7",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1564"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8dccf78b5d97fbc5",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1565"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "450da3ff46f60608",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1566"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "300dc24b36d438f4",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1567"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2365396f6f5550cc",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1568"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2086a1a1d91be717",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1569"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8de3858b572c6ac3",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1570"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b2d12e277bf44c6",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1571"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5464f796c4ca129",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1572"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5b7d6d82dcf82f12",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1573"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "46809ae6017b66f9",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1574"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1188eabb6a585373",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1575"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9a0058630444cf67",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1576"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c20838814cacf29d",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1577"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b747030260d6e151",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1578"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b80a7bbadf21870f",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1579"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d10b2cd15087afc3",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1580"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cff3be8ec8e395a6",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1581"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c25903d36fcc4be5",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1582"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7de07d22dd49aaab",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1583"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7bf6f1b2b880feb",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1584"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ffeb624699e7d76b",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1585"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "172c65258199b26d",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1586"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "da5b304f4a7f28e1",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1587"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "277feff7132d525d",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1588"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1a20a5369c97bf3e",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1589"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ddbea82c4e7cae0",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1590"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "90264f77ccaf1f83",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1591"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c89899cea9646642",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1592"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "316b206b613dc021",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1593"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "00739375af58c5f6",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1594"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db8c0c14cf26e6b8",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1595"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "494b78bc2da209c3",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1596"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7d46abc62fedcf66",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1597"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ca91954e9ae618de",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1598"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "34e9206229f0c368",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1599"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7795fb84b6cb5281",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1600"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0015f9f760a9338c",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1601"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7be7da4e58d6d170",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1602"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7c5398c15600066d",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1603"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "40013af7d4736442",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1604"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bc0c454b1f62033e",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1605"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7c4b5a23fa8ecd3e",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1606"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8e298657f521736b",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1607"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b80aab0601c5eedc",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1608"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4a34df00eb6341f0",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1609"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a1778a3739928237",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1610"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a18dfc9702dc2206",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1611"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7265b54032687a76",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1612"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8d9ff379539c4829",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1613"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dc3dce9342c3b9fc",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1614"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2b6defe3640faa61",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1615"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3aebcd398eb2578d",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1616"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a0bcfd10bd3e283c",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1617"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eb0a34fe8d63a192",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1618"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9f6b8d8fd4bb0c22",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1619"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b785c4009b80893c",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1620"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "21b22232b1852557",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1621"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "38953e58c9a63ade",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1622"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6a06c9f8ad4ce338",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1623"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f6ebbf6af9de9e79",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1624"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5d1a0c0a4d95b0b2",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1625"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0e0e26538f7875ed",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1626"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "70702bf3bebaf8c7",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1627"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "28776e7ec24f8ccc",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1628"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c9d9e6b3aa74f1f9",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1629"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8ca31b7efa6d0bea",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1630"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6676360444472fd",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1631"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fee61de0674429ac",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1632"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "493a183206d4c33f",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1633"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "658092be01929f5a",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1634"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d670f2c812df13ff",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1635"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd3d33ebcd124117",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1636"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "11cc750f8b3ac6ee",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1637"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b55062e7e69017fc",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1638"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "532d5fba63e7482a",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1639"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "76d1f6baae07da05",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1640"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9d8a51af71fca98",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1641"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a2bbbc8201eefa76",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1642"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a88989e16a8abbb5",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1643"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "15587e961271c111",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1644"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "02bbb99995bb557a",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1645"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cf59ab0623e29cbd",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1646"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f062367d74fc71f0",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1647"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "73426ccd88c2af61",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1648"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "977321cf21a5288d",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1649"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1b7d7eb04467381c",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1650"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "69bc734eab2c9c78",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1651"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0bc7348b4ce9bcd5",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1652"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d4787423adf27e61",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1653"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "39e77adf73078558",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1654"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ef27c07aaac77e6",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1655"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "48749426817c9699",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1656"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "860e8f26af1ea663",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1657"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4f139b2d7e66ee9",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1658"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "78af43044f6d757b",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1659"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a7f72d2c850c7855",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1660"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "92a0ed88db4af928",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1661"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c7bedc8e7308777a",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1662"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ecd585deac57b88a",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1663"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6f3be4d60ee5f027",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1664"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5e9aa5bcd52ac78b",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1665"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "043e0100a9af339f",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1666"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fab1740144ae11e1",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1667"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "435803e41a1a72d1",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1668"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7684db7fa022261c",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1669"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9ba7966e762bcf74",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1670"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "178077d5fd2cf784",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1671"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a325b66edf14cfc5",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1672"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "adfbe70a33144f3b",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1673"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9e7f21cf8a205888",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1674"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "accc994eb21a62ff",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1675"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "968abe95f7431897",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1676"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "54eb57bc03148b81",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1677"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b0aaedb5283b8119",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1678"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ccbf9bce04981728",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1679"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "28111ce018773793",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1680"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0bd7437af7f019ef",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1681"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4385888e105a1970",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1682"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5dc2aa52e77453ae",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1683"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "56ee536708d64363",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1684"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "24e36d608c7a3d8d",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1685"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b32704b5097f78fd",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1686"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0218c937c39d855b",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1687"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "aedd953af0a08f7d",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1688"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4984f687361d8d8c",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1689"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ee1b1d2ca9d4431b",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1690"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dd00f0e8235f4b23",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1691"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f32b70190bd286bb",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1692"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db332baf6e33d958",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1693"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "72742169f2ede95f",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1694"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa3fc576c03d7d1e",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1695"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5e630d1b8911dbb4",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1696"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "723360926d7dbf37",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1697"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f9115c263b15169e",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1698"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "712fcb27a3fea2a4",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1699"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b400a140c7e8bb9b",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1700"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "84c59c5a5acc94b9",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1701"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8fc43e00d3923ea5",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1702"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "43809be631cbb1e8",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1703"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7675faa7563d38a9",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1704"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "23ffcc5ceb60ce39",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1705"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a6d66db1d7795811",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1706"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6838b9e1bc253ec7",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1707"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4dc25bc6e9d07261",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1708"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0730919e4ae1ccd6",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1709"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b7ca4e4066f4f964",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1710"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c336a2945c6f0301",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1711"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0a5c2f2aa23372ac",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1712"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dcbd5733dae52f78",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1713"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b5a9d5d5323c5611",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1714"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "042dd184a53f6d3a",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1715"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "99970f9041245f6a",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1716"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8e8f6652b60d7b4b",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1717"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4f6ce690cb1bf8ad",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1718"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "77816a6dfc8239ee",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1719"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9ecd35a42babcb35",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1720"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8580460992264da",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1721"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ca01e5ddffc0b765",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1722"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5b96c2926ef80223",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1723"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "521af8e8377adaf0",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1724"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8642f8c6a546ca18",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1725"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4e61069c7d292b87",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1726"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1245c3a81ed1fcdf",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1727"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "de8a67952ef61b42",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1728"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "336c1ed4bdae52c7",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1729"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1224c4750edcb17b",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1730"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c76158529a058468",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1731"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "32acbb1d80656024",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1732"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "67317c00c42373b5",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1733"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "92936737af596beb",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1734"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "333feb527ba6c5e4",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1735"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0f195737bbbdeb4d",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1736"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e8a5e845c6ed561c",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1737"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a34ebd0224aac96b",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1738"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5c30037d55c15f69",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1739"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bf922211e440ba5c",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1740"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "108dcced3b35bc15",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1741"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0a45b140a431e842",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1742"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "239f8c8c9ce35a8e",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1743"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "308148287d6910bd",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1744"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "43b1347d3d98bc01",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1745"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "684107216b8ae123",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1746"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d88470f28e58478d",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1747"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "68e2335f05e97d5f",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1748"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8502ed3f42a53a27",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1749"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "78ba49eaa14cb7f6",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1750"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0937da94f87a9f74",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1751"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f0178200cc38ea06",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1752"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c4ace8096a6b9bc0",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1753"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ab6331451fb26bfe",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1754"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "41700ffcef9a1a46",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1755"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "84c777b7f37f8594",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1756"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "494d461b5b610adf",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1757"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "328efe10188caaad",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1758"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4c04dd03eb1f7c6f",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1759"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e11a1d311a5ad7cb",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1760"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a3135f4aacb8ac71",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1761"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "853492dfbdd92136",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1762"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "950ed3d5da2ee879",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1763"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5aa008a0a570fe5b",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1764"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "61dab9c58179f86b",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1765"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c723a394b5190a91",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1766"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "69e18237c1ab3d77",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1767"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "21e76af83609506a",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1768"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b22514418f26d96",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1769"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b43a23456aa0db05",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1770"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0c72d8e5644230bd",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1771"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bd5614a2c9154854",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1772"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8bc13f3a1ce3df04",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1773"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f7f58d93a04e024a",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1774"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cbd6d5325e7a3168",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1775"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db72bd17ae7253ec",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1776"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "de1bb02e8a4e5f74",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1777"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "860c52e05fa21401",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1778"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "674008559cf809aa",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1779"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f9db3446c1750149",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1780"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5be5f04e026b9ee8",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1781"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2706dfae4969017c",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1782"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b2acb551d0ff52c",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1783"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2571792272a7739a",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1784"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2bd79cc070a80aba",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1785"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "22dbc63224b83878",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1786"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "acb5504d7564faf4",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1787"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5cb54a541378f36b",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1788"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "232c2308a40f41a3",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1789"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "75a2195c6364c5eb",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1790"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9eaa7c94df4395a",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1791"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9d998756e9dad9f9",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1792"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1b512e48d76179ba",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1793"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "14882026cdd94659",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1794"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "aee011fac8db1d61",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1795"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f5bd9abf942d2ded",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1796"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5ec9ed4be35003f0",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1797"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3691a0723ff23eda",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1798"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7895b11963e7664f",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1799"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "42c438904dd70b50",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1800"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9e8a1725e1d96912",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1801"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c1ef67ef2f510300",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1802"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9173e43618b3b2b",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1803"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b27fd17438b0f5ee",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1804"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "427c6ee4a7a9b8f0",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1805"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a55d4cf779f830cc",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1806"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1c49a767f8dcffd9",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1807"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1734caa38d23959b",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1808"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6e1b7be401436f79",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1809"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c46f554f8d61edd1",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1810"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "33349f0cae3d5fee",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1811"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "77be3cf69d977921",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1812"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5032a810dba319d9",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1813"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "413021f666c3a8b8",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1814"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "801964937cf4288d",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1815"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5a7e2137c4953e65",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1816"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "26c07f256c7d1e8f",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1817"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac1ed6320f193540",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1818"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5312129eecc27798",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1819"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e847ca68e4976179",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1820"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c09bfe362dc8170b",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1821"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2e4902099b204f24",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1822"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "51ee76698166e3bf",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1823"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b12754fd81983cd2",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1824"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b0cb78d4296513b",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1825"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b8bd771055e718e",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1826"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8cf55f9f50a583b",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1827"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a590cc5ed9568d0c",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1828"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a3ef8cc82dac3d61",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1829"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2d8a3861e30fa616",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1830"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b921c2888403cf06",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1831"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "93e4025a86a17b05",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1832"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c5826f3c9f7d6301",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1833"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4a3c76b44af3dd77",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1834"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8723a637bc3bab50",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1835"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bf4ebf681dfff6f7",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1836"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d362370a30133223",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1837"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "68e67e099d9b4226",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1838"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "646c1ee5628d7fda",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1839"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ce284bc8896aa0f9",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1840"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bff60da2f6592cf7",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1841"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e4138668e22ddcef",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1842"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "71f2aad46709f9fb",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1843"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "510bcf13d4594665",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1844"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7034566e675cbb4f",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1845"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9ae8752173274412",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1846"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "40677ab984d24eca",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1847"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8c0e4d5f38169251",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1848"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "908b65125e462a73",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1849"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "676237bc7569ad0a",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1850"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2da3ed2aec2ecff8",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1851"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "95562b98a113f1cf",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1852"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "43504affa60541c1",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1853"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bbcece7adf0178c6",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1854"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5386c2f791ee90aa",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1855"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f5bf0d408093b48d",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1856"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3ad828eed3e36b85",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1857"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3d711a7bd5b2f8f7",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1858"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2e1ad2ff2121d3c7",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1859"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fbf1eba11dce82b1",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1860"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2004714ea4603a6e",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1861"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "12a5f4bd40b80d58",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1862"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "284c56af27d7e4a0",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1863"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5b8b80f4202298be",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1864"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "caa801c3d6e44170",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1865"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c3e3a97ca6783a75",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1866"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "aeb25a5db5eee4db",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1867"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a4cf0999946de8d1",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1868"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "394506886da7121a",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1869"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "41b1c60f44e0a19b",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1870"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9968f03d258fcd0d",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1871"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b7e613dd750caf35",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1872"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "76e351a076ef8f40",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1873"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3e72768d0e46a8e6",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1874"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "454afb914cb7113e",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1875"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "973ac2dbae753d8a",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1876"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8925504efe2eeb5f",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1877"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3c4b74d5bf76a28d",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1878"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d89083e12393add6",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1879"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "faafb4c812418bbb",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1880"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "809dd581920e0cfa",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1881"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b31aca1b16360a40",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1882"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0a3d942786ed32d2",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1883"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b02c714a01f3261e",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1884"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "87b3c7814e9de2d5",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1885"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "610a8e23b04ebca6",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1886"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9086c1377104c8b",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1887"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2f13d989f31eb567",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1888"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e90c9e82c6442e0d",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1889"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f90c4a3490cd0271",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1890"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2bca82481e83da0d",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1891"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d648fcf4c55c59cc",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1892"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dfd0191ec4017b73",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1893"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ec0283421ad76a99",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1894"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d71e7d7236a68267",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1895"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d5108b9a274f1d7f",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1896"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6f5cc46ae21a1baf",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1897"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b3581f15d5e64fd",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1898"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ffee5a16435649ba",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1899"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8bd66d64ea87c21d",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1900"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "677a042f7a743861",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1901"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a10699b0cbe43f39",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1902"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cee053151d483557",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1903"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "adfdc6c55b63d891",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1904"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3efcd8a0305ca008",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1905"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b709cf32088320d8",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1906"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e26ac9aa7244be59",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1907"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "929a2de6f3a0eaf8",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1908"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "332b5cb711078aa6",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1909"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "44783887f3b6a57e",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1910"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3d4c2e20a84c07f2",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1911"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6d9ce9f324bbcf57",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1912"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b2bd9da7c4dd6122",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1913"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7ef6ba334015aefb",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1914"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6bff1f0b8bd52b01",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1915"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "90405b41336d8b99",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1916"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c09fd66163e3bcc5",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1917"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5754d080c6a7ab2a",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1918"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "62266dcc6067910c",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1919"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "54e6a5f6476afc00",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1920"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dfeb6c84df2f084f",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1921"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "73277de5c4a4a7b4",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1922"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6ac03c6dbee96dee",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1923"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8f4ba996dda1982c",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1924"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "70e515f8b884a02d",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1925"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "306fc138113aee40",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1926"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2a168896b63ea807",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1927"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2659138c841e6552",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1928"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "44564670cd1fe42a",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1929"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c18ac5f38b3ef907",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1930"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e1f6d6cde872f7b",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1931"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "df52e043d7ff1407",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1932"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "763e6f65fe62df15",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1933"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1d21c74b17a63d22",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1934"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "962861a38ec517df",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1935"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb26f4eca3542a3f",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1936"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "435f1a508cd06db1",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1937"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b511cb5a206fb06",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1938"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "751bb7606a8df688",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1939"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "156000e33cb5ae90",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1940"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bffe1d970b408858",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1941"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "027806eb1997efb3",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1942"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0ba82acc8f66b023",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1943"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ea2ddd33720a426e",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1944"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3417680327b6b180",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1945"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e1609380fdb2a276",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1946"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "521e2ea201a2561d",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1947"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9f910ff7c2c649bb",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1948"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "219560b196c9841e",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1949"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9a590c706f224337",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1950"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "286c1c4f6f6c6795",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1951"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "23e1496130b37d36",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1952"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6677916fc5c5192a",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1953"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9706d767fa62e4e9",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1954"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1827df5a5b00c83c",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1955"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "45eaa114f22b973b",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1956"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e93e658c1fbc4815",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1957"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f5252956ff074608",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1958"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9f3341d172834764",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1959"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "93a8b544b9e1406b",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1960"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b8595221c023ce75",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1961"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9791ee456c6f7e0d",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1962"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "66eaa82258784eb7",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1963"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "697103384293eb26",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1964"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a15427a09dfe2502",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1965"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4ea5d5892c8e41a0",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1966"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "42c610e01978b02e",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1967"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6593e644cfb36ace",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1968"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "30a967fb03e4c919",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1969"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c68790443130ddf5",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1970"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4f68dc76b48884a7",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1971"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fc42588977e6bf42",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1972"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "335b57b9b8948db8",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1973"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cde0fd9a3529110b",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1974"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b860dd728f508bd8",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1975"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0a8db91010dcfdcf",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1976"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dfee8405150fa87b",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1977"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "378634243f830a9c",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1978"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8c043ced0cb6a429",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1979"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1cb56183d1822bb2",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1980"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "983481ff2d4e0be0",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1981"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3be583c20613095f",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1982"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "64cd725c0bcdae7b",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1983"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8f945845bd2d0b5",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1984"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ed8fd023c6917ee3",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1985"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8a66efa13f185662",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1986"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3a44367fef4e26c6",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1987"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4fdd84b7828dc33a",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1988"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5bdbc3c386e68150",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1989"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bfab8464c49629c6",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1990"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bf6e2014fdf7e830",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1991"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c841b65b270be325",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1992"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a191bbeb84a68a12",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1993"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bee6af7b0f3bb66f",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1994"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ff30349cc5da8678",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1995"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "22e01b05af8735c5",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1996"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b3d4e9170c0cdde",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1997"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9709d2557f0894b6",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1998"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dcebf8cf7cf856a9",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-1999"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "85b2e3cb94beea3a",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2000"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e136f0342daaa2a5",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2001"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb984b5e3a372baf",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2002"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bda961626e676461",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2003"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "55855e807fac0415",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2004"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0a782cdd921ccc88",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2005"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7c039e99b1e72245",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2006"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "436e9bed68bf3889",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2007"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "39053e6bec35408f",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2008"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9d6cac6c15630273",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2009"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c102a9df2c6f7237",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2010"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eed8b1a0a950e7e8",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2011"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc6fe923740bcb7e",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2012"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "40669c755c83c922",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2013"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6bb1e21eb1ff4588",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2014"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c6ab9801923f93d8",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2015"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "062ea067c496e8a5",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2016"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "062e48db684cd6ca",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2017"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5d4f00b062d9e181",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2018"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e37713597c130951",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2019"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "06cb9a6a4df0892a",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2020"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c6feb5282860c442",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2021"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cabbc473eb2a83f6",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2022"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d9d7107d85da47cb",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2023"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0d544b05233ba688",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2024"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "807d14bb2f2d3230",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2025"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bb472e2e54c37d7c",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2026"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c7bac0adafa2e748",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2027"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0754d7abd3f5f62d",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2028"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7b0efdc1f38e09d2",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2029"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "61545262ab6cb408",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2030"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b0dee7958be67269",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2031"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "af407bdde8a52eb4",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2032"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b15bbe95f26dcf33",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2033"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "973d71c1987c188f",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2034"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0dec18ede28b8136",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2035"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "496ec0166cf22a50",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2036"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2965a677a330cec7",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2037"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e67ab5bab100973c",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2038"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "16b97cb3da4e9d30",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2039"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d90d40e07dbd9893",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2040"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3241e15960e6dd2f",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2041"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f2c3af78c056a5e2",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2042"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1f74e65894eac6dc",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2043"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2b65fbbde08d5678",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2044"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bfd1b3c0951a2ae7",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2045"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b4e25f86ad7b208",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2046"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa78d9054dee8547",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2047"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f7007c22aa5f098b",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2048"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "85dc8f1b4660504f",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2049"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "859ee4feb83a1100",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2050"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "15ba2c41825ff9e0",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2051"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6eebf0c90b84671a",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2052"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c1bd9dce56fd2744",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2053"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "76bdadaf6b29b247",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2054"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e959a0b4bd1976a",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2055"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c74be8e6b3113253",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2056"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "317cca9ff0270133",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2057"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e4cb2119a38c114f",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2058"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c86bfa1e54a04dd4",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2059"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eb0495746c113cff",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2060"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6d0ea22a0220a5e0",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2061"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0aadc7f4df9615fe",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2062"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6875c527798ed06e",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2063"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b4f5fada856c2c33",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2064"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3b3543aed95c830e",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2065"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "34cf949539444925",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2066"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d4f78ed72cd5e684",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2067"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9c0b6e81da588625",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2068"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3062f53e0cd74adc",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2069"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "36c9b1cad4ab010f",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2070"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "08d082afaed58ea4",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2071"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d14de185dd4269e2",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2072"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9f74204e32ab3c32",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2073"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "91b1111a5d1a903e",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2074"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "43dc84f595ccdf3a",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2075"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c6c7c1cc351e4802",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2076"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "faf73a4e2a66486c",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2077"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e249f8eaabd65252",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2078"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f1486f37e1b8c3cc",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2079"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a45c59c28895cc59",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2080"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd32b56b6e5bcc3f",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2081"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e5fbd81bac6a842",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2082"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b5e6730d101c334c",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2083"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e79ff6070c68d3cd",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2084"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f3c477416a37c9b5",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2085"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "efc70d927a7f0574",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2086"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "64e11321c0445e66",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2087"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7415e307cf7b5952",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2088"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ff194d14e3e3945f",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2089"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "41610a4d6d9c34fd",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2090"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1b282f8c3d08b46a",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2091"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "625e7a1eda81ebb5",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2092"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "034cec562cad34e5",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2093"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f3251ec548a8cfec",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2094"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8e81494ef43accd1",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2095"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2989861daeb1c0c3",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2096"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "49bd74c5585683d8",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2097"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb066f8c9fc46037",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2098"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6ac8ce5d2624519c",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2099"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3639adbd2122509b",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2100"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "758ff113f7ed5012",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2101"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "95656991d9b2a169",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2102"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bc635b0afd4b1911",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2103"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ec4f679984c0504f",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2104"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9459dc46dea4165e",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2105"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2d819cc8d0a99d79",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2106"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "578f2315f2e099f1",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2107"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2a7af282979bdaa2",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2108"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4b584c809f7334db",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2109"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "22633e43a6dfc745",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2110"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "39ef850107cfe96b",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2111"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2f041107ff19dc5a",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2112"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "514fcc2c17602768",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2113"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8f457328af8800aa",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2114"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0edd2f8fd28c984b",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2115"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "885815f4be973f19",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2116"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f2500faa56417e74",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2117"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cd4aa5272a48bbc1",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2118"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "be7c1da090626f0a",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2119"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8e68b084e1ed348",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2120"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "479e1cc04dcea5b5",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2121"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ef25306000947e70",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2122"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "358ec96725619999",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2123"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "15d9a2a29a71af01",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2124"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "82eeff40fb4044dd",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2125"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2bc3a47bb8be5a11",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2126"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "95e66f96ca66d911",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2127"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "562fde0a203f0a27",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2128"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d51161aaaf3c7fec",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2129"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8b17709a6b70c4f",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2130"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "61779f16ae4e8cd4",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2131"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9cccee16ca42d693",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2132"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1b150b2e774a108c",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2133"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2c659858eaf196a4",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2134"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2af0aa7c1db09d62",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2135"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "793a3aa227b1d630",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2136"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2d9a78a0439743de",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2137"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "59b4db90c070dc53",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2138"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fcca3f631fa4f905",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2139"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7e909005d9998e14",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2140"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5c50c94d1bff5076",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2141"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e75d8ed4d9af4817",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2142"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8cc442855120d5e9",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2143"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e3be256f5c3d7c06",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2144"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "923d1cdf349bd10f",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2145"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2afb4e8f5e84dc31",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2146"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e1458c1f45bfc767",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2147"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d0c449827d1e73a8",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2148"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "46d9a3e9141284f6",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2149"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "34df2300e4d0a3a9",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2150"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2cc9408443c00aff",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2151"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bd6ca74254d6f86a",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2152"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4aabbe5befbf9c0a",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2153"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2703f2d45ccf41de",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2154"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1bd6a806b054aba2",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2155"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8effe8827dc17717",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2156"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "95ea2f06085d4c44",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2157"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "50ce6f758732fb05",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2158"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "74e1239bde14255c",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2159"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2a7b6daf9f8fbc1e",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2160"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4571ffc4b6186ace",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2161"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "10e016ef5c2dc3aa",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2162"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8b295d59a386598b",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2163"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "296119e35200afef",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2164"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "81420c9434f5291f",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2165"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "57b0a7c9b000636f",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2166"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bbbd36aea743de8f",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2167"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5ec0819aa5630f8e",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2168"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8086f4be0d0b14da",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2169"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "213c72a1c61da3c4",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2170"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a660ffe53bebe9db",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2171"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cbf18956fe389da4",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2172"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4e8d18ccf0a1c349",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2173"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "00ef6d57737ba2b2",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2174"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e9d8a055a4d2487c",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2175"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "663009b9d923d7d3",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2176"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "802ec4700d22a7eb",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2177"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "51c6cd477d8db2aa",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2178"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c8c99222d83379f7",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2179"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "61800221cedc4d61",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2180"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d49ecbfc4e4461e0",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2181"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "09d584f80a04e692",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2182"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ea27b3f0e7d9a2bc",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2183"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "be36bfc08c4b50d1",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2184"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ec0d0936d14d2401",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2185"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "563e0469b093fa0b",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2186"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c935e3c8d31ff05b",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2187"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a54344fc5f0e6791",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2188"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e205bc72307d729",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2189"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1e77ee5bca1cd837",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2190"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cdd7ff9f902cbf91",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2191"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2c1ac15cbb0c13bf",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2192"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0105d82e39686ee5",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2193"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "16f35b13f7d2d28a",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2194"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "40107086eb10ed13",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2195"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "032ab6a05164852d",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2196"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1f39fc54bfb0fda8",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2197"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1452f5efcc6511cd",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2198"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1f41b0b864543c87",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2199"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6463f8fe16329c2d",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2200"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2ada9a62f130eb58",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2201"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cfdac4916ba2637d",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2202"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2fbb2f4e8e5dc6d5",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2203"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "56ff6bc9ee4486ab",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2204"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "27dabc58102e2a9b",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2205"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d08905abe09cdbae",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2206"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "de0aacac66409284",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2207"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cb3763ad7c4d3fcf",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2208"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b5790d2aee9396a",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2209"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "862d73decf620231",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2210"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "16d13cec41e0ea17",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2211"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "615ca27bba1585db",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2212"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "abb757b2e3d5b3af",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2213"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "28df20c4fa5ae454",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2214"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fe80e98e69914864",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2215"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "982a5b0a8d440909",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2216"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db342d40bfb563b8",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2217"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "27a286aa5ab679e2",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2218"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "56d1fe5bf3579108",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2219"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "df7891a66ccfc3d0",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2220"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1da7c5d04be954a0",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2221"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "951e594f94f05c0f",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2222"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dab3d8b5218d6b01",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2223"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "418998d9ebab3d6c",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2224"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fff898b51c405ef5",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2225"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b53a98388af9e6ee",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2226"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c03e8714438a4a01",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2227"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7bb3efb3f1616384",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2228"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bdfbe1045de847bb",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2229"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "331c7c6d6d19fdf4",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2230"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f6afe7888575154e",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2231"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ca232914e23f2434",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2232"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "df129f4f23d6138d",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2233"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5072b553c5892e3",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2234"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "083a75c7518e61c9",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2235"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8620db889b905acd",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2236"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2e445e6030990131",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2237"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ce199eb20c0a4735",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2238"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5abf9cbb2540f3e8",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2239"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "acf432f9a812b7a3",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2240"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "463ebd23ac97dbed",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2241"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a19c2e1594dea6f4",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2242"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fb3d46d8be074f9f",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2243"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "78abac5001627385",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2244"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "435b629fcc311704",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2245"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "24519f4f7d9895ea",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2246"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "450c15bd4affd56d",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2247"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "709d7f46137227ff",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2248"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "263946113f00cd0d",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2249"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a0a0ac72cc3a5d48",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2250"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc5446320d9f07a3",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2251"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c1a3486264c97276",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2252"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fec8a6cd86ed4c01",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2253"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7121b7ebe4470e27",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2254"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "16ca71cb630590b5",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2255"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ac507c7607e10e1c",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2256"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "217099892c2cffee",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2257"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b90699238988f81e",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2258"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1ea061f78a06a95d",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2259"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5d65decc2ad5ca94",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2260"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5d569ace05cc734f",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2261"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b180af16e6c25ac",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2262"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa250f92a7ac4b83",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2263"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a005114d4a45d2b6",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2264"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "be6bf6b2bd2fde1e",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2265"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "85688b6d5a912871",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2266"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1150eef4e05846d2",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2267"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "853f5fd01441a2d5",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2268"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c5a0b8c212e883a5",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2269"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e187b4e56b221837",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2270"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "164c147737185fae",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2271"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4992d0cb952e6491",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2272"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a96e7a7870cea6f2",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2273"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fd9ff6146d6e542b",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2274"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9b25051ab687fbe9",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2275"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d96e158762e2d730",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2276"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b49633de363e2728",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2277"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0ca6c5079e7bdeb9",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2278"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "41acf76d8b19dc85",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2279"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8f679108e2e3af9d",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2280"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "029f4d73aea66ac7",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2281"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "349b2dc3c7227615",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2282"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "022a453c4e0b0154",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2283"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "54a1f4bb42081e62",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2284"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "54f0884b7130909e",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2285"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "eef05e6cd61b1369",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2286"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e3f9798ff81c9c2f",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2287"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fa23f4827409d32e",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2288"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "98b43fa52e02b03a",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2289"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c72cf5c4ba9a6537",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2290"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a1e3ed0f5ba005ce",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2291"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b37252adb2ebc11c",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2292"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1a96aba28c4c94ff",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2293"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ff0840bf22e18647",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2294"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c2746b92802065a0",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2295"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "58a981e5d85c4e29",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2296"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5e36c9cd62816f7f",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2297"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7db0c142e1b0eef6",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2298"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "286d944851579675",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2299"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8be32196236be200",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2300"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "446e4ba85f9d465b",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2301"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "48afd9d0788b40a3",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2302"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c460dc7e809e57e8",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2303"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "17d8c4a7dd023415",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2304"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c69ebd259910776c",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2305"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fe436ce2da07cb7d",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2306"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cc5784389712bff2",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2307"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9325d80084cfa982",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2308"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bc11ea223376f465",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2309"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "167ac57aca0f18bd",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2310"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "61bb6c1e9258314b",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2311"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "50a6b1f42e5649a3",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2312"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6d4b269fd95544c",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2313"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2666593b6d87197e",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2314"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e68b54a10b25e580",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2315"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "484812b7cd4b3cd8",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2316"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3349075cbc73001d",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2317"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "46f7a7f64c987dab",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2318"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "42e73597c1aced27",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2319"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e6c5a7aa4bfbc170",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2320"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "878a929775e866e9",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2321"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "32e3c34a954a731d",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2322"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "824f42f9ead428a6",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2323"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "4095578c863a0400",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2324"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f79c02ac86225809",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2325"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d3056c8ebcadc8c4",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2326"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a1c5089e382c452e",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2327"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "837c0593c791ee4a",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2328"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c629e5e931416f08",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2329"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b6dc86c40c9b0626",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2330"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "32283665b132841f",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2331"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dc503c8ed05b4d1f",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2332"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "b04ba0962defadc1",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2333"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c27a32560edb124d",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2334"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e7245ca3137a1c3c",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2335"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d232ce6019ec0455",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2336"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e5362f5948236887",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2337"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db5bad1d7afcbb5f",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2338"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7ddde51b9e42b730",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2339"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "cea17eb3fda3c584",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2340"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "8ab9d2f3af87594d",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2341"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d3d07b816cdd14bd",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2342"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e78bdf0477e73c06",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2343"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "626632969715aa6a",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2344"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1102b5a47e088c50",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2345"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "78e783e542a17d73",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2346"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "46e473ffc528ecd1",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2347"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f4b5ec570c434149",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2348"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "25e1a784acd6260c",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2349"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c883584617732746",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2350"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "5ace2078603dae22",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2351"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "118f1c680bde06b3",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2352"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "47853aece1ba576e",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2353"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "06333ad7a970a919",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2354"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c5160c3d4e5cba45",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2355"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6cb797af59c4912e",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2356"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1a4542c5352f8925",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2357"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7a9fe253078386ec",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2358"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "505514d5d22afdbe",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2359"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "80bcb0a667dd6955",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2360"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "877044e2ecc8edac",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2361"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "169bbe02450d5932",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2362"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a83f3c026db2329d",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2363"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f6d6c605474bdb0c",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2364"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1ae699b26e65e8fe",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2365"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "9a9e4764ba7d290b",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2366"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1c9962f038a00c88",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2367"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "05ba0a65f885d5ab",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2368"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "af0b82ad5e27962c",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2369"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6e50401c33683b7a",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2370"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "0490072ecdd32cfc",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2371"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "47e8bc4d7d410356",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2372"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6fb6656cf023d2b7",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2373"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "06dbb043eff55d8d",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2374"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "3da0c15cc84ebff2",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2375"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d6ec9b6fac14c001",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2376"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e51ab792606b888f",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2377"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "7fdc5b8ba681fd37",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2378"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "810fd9e91421c0a0",
    "janela_s": 53,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2379"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2f07d8f6d0522b7b",
    "janela_s": 54,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2380"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ed0f08b596f0c824",
    "janela_s": 55,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2381"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "92081aaf41a3b348",
    "janela_s": 56,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2382"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "26faa108b3379d42",
    "janela_s": 57,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2383"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "faa552bbe04ca6fb",
    "janela_s": 58,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2384"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "dada01822f298dd4",
    "janela_s": 59,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2385"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "46dc40b3b27bca50",
    "janela_s": 15,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2386"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "69d1c52a341d5260",
    "janela_s": 16,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2387"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f969e644d2f46ba3",
    "janela_s": 17,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2388"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f612569456de676d",
    "janela_s": 18,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2389"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f5068fdac556e628",
    "janela_s": 19,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2390"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "19a0785913b97b06",
    "janela_s": 20,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2391"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bc3b98ac1baf738e",
    "janela_s": 21,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2392"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6ac0677c60ab90f0",
    "janela_s": 22,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2393"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "34b9e112e2f5f8e5",
    "janela_s": 23,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2394"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "bad703cc0b6e3fa5",
    "janela_s": 24,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2395"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2c910c502411c299",
    "janela_s": 25,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2396"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2a3312c0800ceb15",
    "janela_s": 26,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2397"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "234298e2ff41e8da",
    "janela_s": 27,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2398"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "17fab6f4a797f7e8",
    "janela_s": 28,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2399"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d29f59d14767e8fa",
    "janela_s": 29,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2400"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6c567a36430c7bcd",
    "janela_s": 30,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2401"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "14f4e07d96ac1542",
    "janela_s": 31,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2402"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c700a963d7cd0d9f",
    "janela_s": 32,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2403"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c7e417f600a54f39",
    "janela_s": 33,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2404"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "ddeff7508d167277",
    "janela_s": 34,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2405"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "99e99ac78c7b60d4",
    "janela_s": 35,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2406"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "db89205f82f65a77",
    "janela_s": 36,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2407"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "37bc490ce8096a85",
    "janela_s": 37,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2408"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "120c86be5dcb7def",
    "janela_s": 38,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2409"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "df89888da3f8178b",
    "janela_s": 39,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2410"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "c5db9b16cc4eeaf0",
    "janela_s": 40,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2411"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "e0405b87d4c836ca",
    "janela_s": 41,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_11",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2412"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "58688786676fa169",
    "janela_s": 42,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_00",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2413"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "f6fc528561a29d3f",
    "janela_s": 43,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_01",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2414"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "d8005a62dae66667",
    "janela_s": 44,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_02",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2415"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "6b2def7f7948d51c",
    "janela_s": 45,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_03",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2416"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a42b81a8ab860a6c",
    "janela_s": 46,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_04",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2417"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "1a0febe2661dd755",
    "janela_s": 47,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_05",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2418"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "a6003e8e09e9e761",
    "janela_s": 48,
    "severidade": 4,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_06",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2419"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "041ea035aa8b3be5",
    "janela_s": 49,
    "severidade": 5,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_07",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2420"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "fcf40747b7663e40",
    "janela_s": 50,
    "severidade": 1,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_08",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2421"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2e09a2517eba0f56",
    "janela_s": 51,
    "severidade": 2,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_09",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}
AEGIS_CATALOG["AEGIS-2422"] = {
    "setor": "SETOR_002_DEUSA_MAX",
    "hash_sha256": "2bc8f0f24610916e",
    "janela_s": 52,
    "severidade": 3,
    "acao": "PERIMETER_VERIFY_AND_ISOLATE",
    "subliminal_tag": "FOCO_TÁTICO_E_PRECISÃO_10",
    "cidr_policy": "STRICT_IPADDRESS_PARSE",
}


def construir_hud_html(memoria_state):
    pg = memoria_state.get("pg_log10", 0)
    iq = memoria_state.get("iq_index", 0)
    total_regras = len(AEGIS_CATALOG) + len(AEGIS_REGRAS_SETOR_002)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SKYNET EVOLUTION v38.0-AEGIS-DEUSA-MAX</title>
  <style>
    body {{ background:#060911; color:#dce8ff; font-family:monospace; padding:24px; }}
    .card {{ border:1px solid #1e3a6e; background:#0c1424; padding:16px; border-radius:8px; max-width:760px; }}
    .eye {{ width:56px; height:56px; border-radius:50%; border:3px solid #38bdf8; box-shadow:0 0 18px #0284c7; margin-bottom:12px; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="eye"></div>
    <h2>SKYNET EVOLUTION // AEGIS-VALKYRIE HUD</h2>
    <p>PG (log10): <strong>{pg}</strong> | IQ: <strong>{iq}</strong> | Regras ativas: <strong>{total_regras}</strong></p>
    <p>Checklist IP: loopback isento, X-Forwarded-For validado via ipaddress, auth em rotas mutáveis, payload SHA1, persistência atômica.</p>
  </div>
</body>
</html>"""


def criar_handler(guard, memory):
    class SkynetHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def _send_headers(self, status_code, content_type="application/json", body_len=0):
            self.send_response(status_code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(body_len))
            for k, v in DEFAULT_SECURITY_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()

        def do_GET(self):
            parsed = urlparse(self.path)
            peer_ip = self.client_address[0] if self.client_address else "0.0.0.0"
            client_ip, is_loop = extrair_ip_cliente(self.headers, peer_ip)
            allowed, reason = guard.allow_request(client_ip, parsed.path, is_loop)
            if not allowed:
                body = json.dumps({"ok": False, "error": reason, "ip": client_ip}).encode("utf-8")
                self._send_headers(429, body_len=len(body))
                self.wfile.write(body)
                return

            if parsed.path == "/health":
                body = json.dumps({
                    "ok": True,
                    "version": memory.state.get("version"),
                    "catalog_size": len(AEGIS_CATALOG),
                    "ip": client_ip,
                    "loopback": is_loop,
                }).encode("utf-8")
                self._send_headers(200, body_len=len(body))
                self.wfile.write(body)
                return

            if parsed.path in ("/audit", "/backup"):
                if not guard.check_auth(self.headers, is_loop, require_token=True):
                    body = json.dumps({"ok": False, "error": "UNAUTHORIZED"}).encode("utf-8")
                    self._send_headers(401, body_len=len(body))
                    self.wfile.write(body)
                    return
                payload = {
                    "ok": True,
                    "audit": list(guard.audit_log)[-100:],
                    "state": memory.state,
                }
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self._send_headers(200, body_len=len(body))
                self.wfile.write(body)
                return

            html = construir_hud_html(memory.state).encode("utf-8")
            self._send_headers(200, "text/html; charset=utf-8", len(html))
            self.wfile.write(html)

        def do_POST(self):
            parsed = urlparse(self.path)
            peer_ip = self.client_address[0] if self.client_address else "0.0.0.0"
            client_ip, is_loop = extrair_ip_cliente(self.headers, peer_ip)
            allowed, reason = guard.allow_request(client_ip, parsed.path, is_loop)
            if not allowed:
                body = json.dumps({"ok": False, "error": reason}).encode("utf-8")
                self._send_headers(429, body_len=len(body))
                self.wfile.write(body)
                return

            if not guard.check_auth(self.headers, is_loop, require_token=not is_loop):
                body = json.dumps({"ok": False, "error": "UNAUTHORIZED"}).encode("utf-8")
                self._send_headers(401, body_len=len(body))
                self.wfile.write(body)
                return

            try:
                content_len = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                content_len = 0
            if content_len < 0 or content_len > MAX_PAYLOAD_BYTES:
                body = json.dumps({"ok": False, "error": "INVALID_CONTENT_LENGTH"}).encode("utf-8")
                self._send_headers(413, body_len=len(body))
                self.wfile.write(body)
                return

            raw = self.rfile.read(content_len)
            ok_payload, motivo, sha1_sig = inspecionar_payload(raw)
            if not ok_payload:
                body = json.dumps({"ok": False, "error": motivo, "sha1": sha1_sig}).encode("utf-8")
                self._send_headers(400, body_len=len(body))
                self.wfile.write(body)
                return

            with memory.lock:
                events = memory.state.setdefault("events", [])
                events.append({"ip": client_ip, "path": parsed.path, "sha1": sha1_sig, "ts": int(time.time())})
                memory.state["events"] = events[-500:]
                memory.state["rules_count"] = len(AEGIS_CATALOG)
            memory.save()

            body = json.dumps({"ok": True, "sha1": sha1_sig, "ip": client_ip}).encode("utf-8")
            self._send_headers(200, body_len=len(body))
            self.wfile.write(body)

        def log_message(self, format, *args):
            return

    return SkynetHandler


def main():
    parser = argparse.ArgumentParser(description="SKYNET EVOLUTION v38.0-AEGIS-DEUSA-MAX")
    parser.add_argument("--host", default=os.environ.get("HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    parser.add_argument("--memory", default=os.environ.get("SKYNET_MEMORY", "skynet_memoria.json"))
    args = parser.parse_args()

    memory = AtomicMemoryStore(args.memory)
    guard = PerimeterGuard()

    def _handle_sigterm(signum, frame):
        memory.save()
        sys.exit(0)

    signal.signal(signal.SIGTERM, _handle_sigterm)
    signal.signal(signal.SIGINT, _handle_sigterm)

    server = ThreadingHTTPServer((args.host, args.port), criar_handler(guard, memory))
    print(f"SKYNET EVOLUTION rodando em http://{args.host}:{args.port} (catalogo={len(AEGIS_CATALOG)})")
    try:
        server.serve_forever()
    finally:
        memory.save()
        server.server_close()


if __name__ == "__main__":
    main()
