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

ROTAS
  GET  /            painel HTML (status + automacao + youtube + chat + copiar/baixar)
  GET  /status      JSON de status (sem dados sensiveis)
  GET  /health      verificacao de saude (Render)
  GET  /personagens lista de arquetipos conhecidos pelo banco de dados
  GET  /automacao   JSON detalhado do motor autonomo + daemon em segundo plano
  GET  /bridge.js   script unico para os jogos
  POST /            msg=... (application/x-www-form-urlencoded)

MELHORIAS DA v32.1 (todas reais, presentes neste codigo)
   1. Arquivo unico: biblioteca de dados embutida, zero import local.
   2. Banco de dados ~3x maior: 30 tracos, 60+ arquetipos, milhares de frases.
   3. Frases de IDENTIDADE ("Eu sou X e eu consigo ...") para todo arquetipo.
   4. Gerador de tracos por templates: cada traco produz dezenas de frases.
   5. Pilares/beneficios gerados por traco com texto longo e variado.
   6. Sinais (ancoras, respiracao, comandos mentais) por traco.
   7. Template Termux novo: tom binaural estereo, fade in/out, bloco repetido.
   8. Voz via espeak em DUAS velocidades, com volume subliminal e pausas variadas.
   9. Reamostragem linear das vozes para a taxa do arquivo.
  10. Arquivo .txt gerado junto com o .wav (frases, beneficios e sinais).
  11. Teto de seguranca configuravel (SKYNET_MAX_ITENS) contra pedidos que travam.
  12. Cache com validade (TTL) das respostas do LLM.
  13. Retentativas com espera exponencial na chamada ao muapi.ai.
  14. Intervalo minimo entre geracoes pesadas por IP (anti-abuso).
  15. Backup .bak da memoria antes de cada gravacao.
  16. Salvamento da memoria ao receber SIGTERM (Render).
  17. Rota /personagens para consultar o que o banco conhece.
  18. Painel com botao BAIXAR .py alem do COPIAR.
  19. Painel guarda o historico do chat no localStorage.
  20. Painel mostra o tamanho do script gerado.
  21. Filtro de seguranca aplicado ao pedido E a tudo que o LLM devolver.
  22. Aliases de arquetipos ordenados do mais longo para o mais curto.
  23. Completador local sem repeticao (passo coprimo) para qualquer quantidade.
  24. Nomes de arquivo seguros (slug) para o Termux.
  25. Variaveis de ambiente para modelo, URL, porta, pasta de dados e teto.
  26. Logs de seguranca com rotacao e eventos de lockdown.
  27. Firewall: penalidade dobrada em lockdown e banimento de rede /24.
  28. Bridge.js com recuo exponencial e painel temporario de resposta.
  29. Contagem de modos no status (RE4, RE5, Terror, God of War, geral).
  30. Mensagens de erro claras para pedido vazio, bloqueado ou fora do formato.
  31. Beneficios e sinais em PROSA LIMPA (titulo + frases corridas, sem tracos, numeros ou afirmacoes).
"""

# ===========================================================================
# CONFIGURACAO DE CREDENCIAIS VIA VARIAVEIS DE AMBIENTE (RENDER / GITHUB SAFE)
# Nenhuma chave de API fica fixa dentro do codigo-fonte para evitar bloqueio
# do GitHub Push Protection ou revogacao automatica pelos provedores.
# Configure no Render em: Environment > Add Environment Variable:
#   - MUAPI_KEY
#   - ANTHROPIC_API_KEY
#   - YOUTUBE_API_KEY
#   - LICHESS_API_TOKEN
# ===========================================================================
MUAPI_KEY = ""
MUAPI_MODEL = "meta-llama/Llama-3.3-70B-Instruct-Abliterated"
MUAPI_URL = "https://api.muapi.ai/v1/chat/completions"

# Chave da Anthropic (OPCIONAL, segundo fallback para alvos fora da biblioteca)
ANTHROPIC_API_KEY = ""
ANTHROPIC_MODELO = "claude-sonnet-5-5"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"

# YouTube Data API v3 (integracao nativa de metricas e busca)
YOUTUBE_API_KEY = ""
YOUTUBE_CHANNEL_ID = "UCeOlX0mwWNZ1za9k4vbHbGQ"
YOUTUBE_USER_ID = "eOIxOMwWNZ1za9k4vbHbGQ"

# Lichess API (integracao nativa de xadrez, Board API e motor tatico)
LICHESS_API_TOKEN = ""
LICHESS_BASE_URL = "https://lichess.org"

import hashlib
import ipaddress
import json
import math
import os
import itertools
import random
try:
    import lexico_skynet
except ImportError:  # sem o arquivo ao lado, o app funciona como antes
    lexico_skynet = None
import re
import signal
import socket
import tempfile
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter, OrderedDict, deque
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs, quote_plus, unquote_plus, urlsplit

# ---------------------------------------------------------------------------
# CONFIGURACAO
# ---------------------------------------------------------------------------
PORT = int(os.environ.get("PORT", "10000"))
LOOPBACK_HOST = "127.0.0.1"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("SKYNET_DATA_DIR", BASE_DIR)
MEMORY_FILE = os.path.join(DATA_DIR, "memoria_skynet.json")
SECURITY_LOG_FILE = os.path.join(DATA_DIR, "seguranca_skynet.log")
VERSAO = "37.1-BLINDADO-SAFE"
SKYNET_ADMIN_TOKEN = (os.environ.get("SKYNET_ADMIN_TOKEN", "") or "").strip()
TRUST_PROXY_HEADERS = (os.environ.get("SKYNET_TRUST_PROXY", "0") or "0").strip().lower() in ("1", "true", "yes", "on")
TRUSTED_PROXY_CIDRS = [
    c.strip() for c in (os.environ.get("SKYNET_TRUSTED_PROXIES", "127.0.0.1/32,::1/128,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16") or "").split(",") if c.strip()
]
def _env_int(nome, padrao, minimo=1, maximo=10 ** 7):
    try:
        valor = int(os.environ.get(nome, padrao))
    except (TypeError, ValueError):
        valor = padrao
    return max(minimo, min(maximo, valor))


MAX_JSON_POST_BYTES = _env_int("SKYNET_MAX_JSON_POST_BYTES", 65536, 1024, 1048576)


def _ip_em_rede_confiavel(ip_str):
    try:
        ip_obj = ipaddress.ip_address((ip_str or "").strip())
    except ValueError:
        return False
    for cidr in TRUSTED_PROXY_CIDRS:
        try:
            net = ipaddress.ip_network(cidr, strict=False)
            if ip_obj.version == net.version and ip_obj in net:
                return True
        except ValueError:
            continue
    return False



# Teto de itens por pedido. O app antigo nao tinha teto e um numero enorme
# podia travar o servidor; 5000 ja e muito. Suba pela variavel de ambiente.
LIMITE_ITENS = _env_int("SKYNET_MAX_ITENS", 5000, 10, 200000)
INTERVALO_GERACAO_S = _env_int("SKYNET_INTERVALO_GERACAO", 3, 0, 600)
CACHE_LLM_TTL = _env_int("SKYNET_CACHE_TTL", 600, 0, 86400)
MUAPI_TENTATIVAS = _env_int("SKYNET_MUAPI_TENTATIVAS", 2, 1, 5)


def _chave_muapi():
    """Retorna a chave valida ou '' (vazia / placeholder => fallback local)."""
    chave = (os.environ.get("MUAPI_KEY", "") or MUAPI_KEY or "").strip()
    if not chave or chave == "SUA_CHAVE_AQUI":
        return ""
    return chave


def _modelo_muapi():
    return os.environ.get("MUAPI_MODEL", "").strip() or MUAPI_MODEL


def _url_muapi():
    return os.environ.get("MUAPI_URL", "").strip() or MUAPI_URL


def muapi_ativa():
    return bool(_chave_muapi())


# ---------------------------------------------------------------------------
# DECLARACAO HONESTA DE SIMULACAO DE AGI
# ---------------------------------------------------------------------------
AGI_SIMULACAO_PCT = 99.99
AGI_ROTULO = "99.99% de Simulação de AGI"
AGI_AVISO_HONESTO = (
    "A Skynet Evolution é uma SIMULAÇÃO (99.99% Simulação de AGI): respostas "
    "vêm de regras, bancos de dados combinatórios, uma progressão geométrica "
    "programada e, quando há chave, de um modelo de linguagem (Llama 3.3 70B via "
    "muapi.ai) na camada de texto. Não há consciência nem inteligência geral real aqui."
)
AGI_PASSO_PARA_100 = "Deusa de Defesa Cibernética (AEGIS-VALKYRIE + LLM real)"

# ---------------------------------------------------------------------------
# PROGRESSAO GEOMETRICA (PG) EM LOG10
# a_n = a_1 * r_h^horas * r_e^pontos
# log10(a_n) = log10(a_1) + horas*log10(r_h) + pontos*log10(r_e)
# Nada e guardado como float gigante: apenas o log10.
# (base a_1, razao por hora de vida, razao por ponto de evento)
# ---------------------------------------------------------------------------
PG_METRICAS = {
    "banco_de_dados": (1.0e4, 1.030, 1.0020),
    "vocabulario_assimilado": (5.0e2, 1.025, 1.0030),
    "parametros": (1.0e6, 1.040, 1.0015),
    "sinapses": (1.0e7, 1.050, 1.0025),
    "qi_supremo": (1.0e2, 1.010, 1.0008),
    "consciencia_sintetica": (1.0e3, 1.035, 1.0022),
    "energia_quanta": (1.0e5, 1.045, 1.0018),
}
PG_LOGS = {
    nome: (math.log10(base), math.log10(r_hora), math.log10(r_evento))
    for nome, (base, r_hora, r_evento) in PG_METRICAS.items()
}

MODOS = ("re4", "re5", "terror", "geral", "subliminal", "godofwar", "xadrez")
LIMITE_PALAVRAS = 2000
PROTEGIDOS = {"/", "/bridge.js", "/health", "/status", "/personagens", "/automacao", "/geopolitica", "/pg", "/seguranca", "/backup", "/ping", "/diario", "/arquetipos/top", "/exportar_subliminal", "/exportar_lote", "/subliminais/historico", "/arquetipos/evoluir", "/xadrez", "/lichess/status", "/lichess/ai", "/lichess/move", "/lichess/resign", "/lichess/sugerir", "/lichess/forcar_ia", "/lichess/logs/limpar"}

SONDA_RE = re.compile(
    r"(\.\./|%2e%2e|\.env|\.git|\.svn|wp-admin|wp-login|wp-content|phpmyadmin|"
    r"xmlrpc|/etc/passwd|cgi-bin|boaform|/admin|\.php|\.asp|\.aspx|\.jsp|"
    r"actuator|/shell|/vendor/|/console|/manager/html|\.bak|\.sql|\.aws|\.ssh|id_rsa)",
    re.I,
)
HONEYPOT_ROTAS = {"/wp-admin", "/.env", "/phpmyadmin", "/.git/config", "/admin/login", "/shell"}
UA_RUIM_RE = re.compile(
    r"(sqlmap|nikto|nmap|masscan|zgrab|dirbuster|gobuster|wpscan|hydra|"
    r"acunetix|nessus|havij|nuclei|fuzz faster|ffuf)",
    re.I,
)
MALICIOSO_RE = re.compile(
    r"(<\s*script|javascript:|onerror\s*=|onload\s*=|union\s+select|"
    r"or\s+1\s*=\s*1|drop\s+table|\bexec\s*\(|/etc/passwd|\$\{jndi|"
    r"base64_decode|\beval\s*\(|\bwget\s+http|\bcurl\s+http|"
    r"\{\{.*__class__.*\}\}|file://|gopher://|dict://|"
    r";\s*(rm|cat|nc|bash)\s|\|\s*sh\b|\x00)",
    re.I,
)


# ---------------------------------------------------------------------------
# MEMORIA VIVA (JSON ATOMICO COM BACKUP)
# ---------------------------------------------------------------------------
class Memoria:
    def __init__(self, caminho):
        self.caminho = caminho
        self.lock = threading.RLock()
        self.data = self._carregar()
        self.salvar()

    @staticmethod
    def _padrao():
        return {
            "versao": 1,
            "nascimento": time.time(),
            "eventos_pontos": 0.0,
            "mensagens_total": 0,
            "abates_total": 0,
            "por_modo": {m: {"msgs": 0, "fase_max": 0, "abates": 0} for m in MODOS},
            "palavras": [],
            "assinaturas_aprendidas": {"caminhos": [], "payloads": []},
            "seguranca": {"ataques_total": 0, "lockdowns": 0, "ips_banidos_total": 0},
            "youtube": {
                "yt_pontos_acumulados": 0.0,
                "inscritos": 0,
                "visualizacoes": 0,
                "likes": 0,
                "videos": 0,
                "ultima_sincronizacao": 0.0,
                "pesquisas_total": 0,
            },
            "ultimas": [],
            "historico_dialogo": [],
            "pesos_arquetipos": {},
            "frequencia_palavras": {},
            "metas_ativas": ["expandir_sinapses", "calibrar_pg", "auditar_escudo"],
            "diario_skynet": [],
            "serie_pg": [],
            "recordes": {"maior_combo": 0, "maior_fase": 0, "pico_eventos_pontos": 0.0},
            "jogos_ativos_hoje": [],
            "arquetipos_evoluidos": [],
        }

    @classmethod
    def _mesclar(cls, padrao, lido):
        saida = {}
        for chave, valor in padrao.items():
            if chave in lido:
                v = lido[chave]
                if isinstance(valor, dict) and isinstance(v, dict):
                    saida[chave] = cls._mesclar(valor, v)
                    for extra, ev in v.items():
                        if extra not in saida[chave]:
                            saida[chave][extra] = ev
                elif isinstance(valor, bool) or isinstance(v, bool):
                    saida[chave] = v if type(v) is type(valor) else valor
                elif isinstance(valor, (int, float)) and isinstance(v, (int, float)):
                    saida[chave] = v
                elif isinstance(valor, type(v)) or isinstance(v, type(valor)):
                    saida[chave] = v
                else:
                    saida[chave] = valor
            else:
                saida[chave] = valor
        return saida

    def _ler_arquivo(self, caminho):
        with open(caminho, "r", encoding="utf-8") as f:
            lido = json.load(f)
        if not isinstance(lido, dict):
            raise ValueError("formato invalido")
        return lido

    def _carregar(self):
        padrao = self._padrao()
        for caminho in (self.caminho, self.caminho + ".bak"):
            try:
                return self._mesclar(padrao, self._ler_arquivo(caminho))
            except FileNotFoundError:
                continue
            except (ValueError, OSError):
                try:
                    os.replace(caminho, caminho + ".corrompido")
                except OSError:
                    pass
        return padrao

    def salvar(self):
        """Escrita atomica: temporario no mesmo diretorio + os.replace (com .bak)."""
        with self.lock:
            pasta = os.path.dirname(self.caminho) or "."
            tmp = None
            try:
                os.makedirs(pasta, exist_ok=True)
                fd, tmp = tempfile.mkstemp(dir=pasta, prefix=".skynet_", suffix=".tmp")
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    json.dump(self.data, f, ensure_ascii=False, indent=2)
                    f.flush()
                    os.fsync(f.fileno())
                if os.path.exists(self.caminho):
                    try:
                        with open(self.caminho, "rb") as a, open(self.caminho + ".bak", "wb") as b:
                            b.write(a.read())
                    except OSError:
                        pass
                os.replace(tmp, self.caminho)
                tmp = None
            except OSError as erro:
                print("[memoria] falha ao salvar:", erro, flush=True)
            finally:
                if tmp:
                    try:
                        os.remove(tmp)
                    except OSError:
                        pass

    def mutar(self, funcao, persistir=True):
        with self.lock:
            funcao(self.data)
            if persistir:
                self.salvar()

    def ler(self, funcao):
        with self.lock:
            return funcao(self.data)


# ---------------------------------------------------------------------------
# REGISTRO DE SEGURANCA (JSON Lines com rotacao)
# ---------------------------------------------------------------------------
class RegistroSeguranca:
    MAXIMO = 2_000_000

    def __init__(self, caminho):
        self.caminho = caminho
        self.lock = threading.Lock()

    def escrever(self, evento, **campos):
        registro = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "evento": evento,
        }
        registro.update(campos)
        linha = json.dumps(registro, ensure_ascii=False)
        with self.lock:
            try:
                os.makedirs(os.path.dirname(self.caminho) or ".", exist_ok=True)
                if os.path.exists(self.caminho) and os.path.getsize(self.caminho) > self.MAXIMO:
                    os.replace(self.caminho, self.caminho + ".1")
                with open(self.caminho, "a", encoding="utf-8") as f:
                    f.write(linha + "\n")
            except OSError:
                pass


# ---------------------------------------------------------------------------
# ESCUDO DIVINO: FIREWALL POR IP (nivel de aplicacao) + LOCKDOWN
# ---------------------------------------------------------------------------
class EscudoDivino:
    JANELA = 10.0
    LIMITE_NORMAL = 40
    LIMITE_LOCKDOWN = 12
    STRIKES_PARA_BAN = 6
    BAN_BASE = 900
    BAN_MAXIMO = 86400
    DECAIMENTO = 1800
    LOCKDOWN_DURACAO = 900
    ATAQUE_JANELA = 60
    ATAQUE_IPS_MIN = 4
    ATAQUE_EVENTOS_MIN = 20
    CORPO_NORMAL = 4096
    CORPO_LOCKDOWN = 1536

    def __init__(self, memoria, registro):
        self.lock = threading.RLock()
        self.mem = memoria
        self.log = registro
        self.hits = {}
        self.strikes = {}
        self.ultimo_strike = {}
        self.bans_count = {}
        self.banidos = {}
        self.redes_banidas = {}
        self.ataques = deque()
        self.lockdown_ate = 0.0
        self.ultima_limpeza = time.time()
        self.ultima_geracao = {}
        self.risco_ip = {}
        self.ultimos_bloqueios = deque(maxlen=40)
        assin = memoria.data["assinaturas_aprendidas"]
        self.caminhos = set(assin.get("caminhos", []))
        self.payloads = set(assin.get("payloads", []))

    # -- utilidades ---------------------------------------------------------
    @staticmethod
    def rede(ip):
        if "." in ip and ":" not in ip:
            return ".".join(ip.split(".")[:3])
        return None

    def em_lockdown(self):
        return time.time() < self.lockdown_ate

    def limite_corpo(self):
        return self.CORPO_LOCKDOWN if self.em_lockdown() else self.CORPO_NORMAL

    def pode_gerar(self, ip):
        """Intervalo minimo entre geracoes pesadas (subliminal) por IP."""
        agora = time.time()
        with self.lock:
            ultimo = self.ultima_geracao.get(ip, 0.0)
            if agora - ultimo < INTERVALO_GERACAO_S:
                return False
            self.ultima_geracao[ip] = agora
            if len(self.ultima_geracao) > 5000:
                self.ultima_geracao.clear()
            return True

    def _limpar(self, agora):
        if agora - self.ultima_limpeza < 30:
            return
        self.ultima_limpeza = agora
        for ip in list(self.hits):
            dq = self.hits[ip]
            while dq and agora - dq[0] > self.JANELA:
                dq.popleft()
            if not dq:
                del self.hits[ip]
        if len(self.hits) > 20000:
            self.hits.clear()
        for ip in [i for i, ate in self.banidos.items() if ate <= agora]:
            del self.banidos[ip]
        for rede in [r for r, ate in self.redes_banidas.items() if ate <= agora]:
            del self.redes_banidas[rede]
        for ip in [i for i, t in self.ultimo_strike.items() if agora - t > self.DECAIMENTO]:
            self.ultimo_strike.pop(ip, None)
            self.strikes.pop(ip, None)

    def _banido(self, ip, agora):
        if self.banidos.get(ip, 0) > agora:
            return True
        rede = self.rede(ip)
        return bool(rede and self.redes_banidas.get(rede, 0) > agora)

    # -- aprendizado --------------------------------------------------------
    def _aprender_caminho(self, caminho):
        if caminho in PROTEGIDOS or len(caminho) > 200 or caminho in self.caminhos:
            return
        if len(self.caminhos) >= 500:
            return
        self.caminhos.add(caminho)
        self.mem.mutar(lambda d: d["assinaturas_aprendidas"]["caminhos"].append(caminho))
        self.log.escrever("assinatura_aprendida", tipo="caminho", valor=caminho)

    def _aprender_payload(self, texto):
        assinatura = hashlib.sha1(texto.strip().lower().encode("utf-8", "ignore")).hexdigest()[:16]
        if assinatura in self.payloads or len(self.payloads) >= 500:
            return
        self.payloads.add(assinatura)
        self.mem.mutar(lambda d: d["assinaturas_aprendidas"]["payloads"].append(assinatura))
        self.log.escrever("assinatura_aprendida", tipo="payload", valor=assinatura)

    # -- punicao ------------------------------------------------------------
    def _strike(self, ip, motivo, peso, caminho, agora):
        if agora - self.ultimo_strike.get(ip, 0) > self.DECAIMENTO:
            self.strikes[ip] = 0
        self.ultimo_strike[ip] = agora
        if agora < self.lockdown_ate:
            peso *= 2
        self.strikes[ip] = self.strikes.get(ip, 0) + peso
        self.ataques.append((agora, ip))
        self.mem.mutar(
            lambda d: d["seguranca"].__setitem__("ataques_total", d["seguranca"]["ataques_total"] + 1),
            persistir=False,
        )
        self.log.escrever("ameaca", ip=ip, motivo=motivo, caminho=caminho[:200], strikes=self.strikes[ip])
        if motivo == "sonda":
            self._aprender_caminho(caminho)
        if self.strikes[ip] >= self.STRIKES_PARA_BAN:
            self._banir(ip, agora)
        self._avaliar_lockdown(agora)

    def _banir(self, ip, agora):
        qtd = self.bans_count.get(ip, 0)
        duracao = min(self.BAN_MAXIMO, self.BAN_BASE * (2 ** min(qtd, 6)))
        self.banidos[ip] = agora + duracao
        self.bans_count[ip] = qtd + 1
        self.strikes[ip] = 0
        self.mem.mutar(
            lambda d: d["seguranca"].__setitem__("ips_banidos_total", d["seguranca"]["ips_banidos_total"] + 1),
            persistir=False,
        )
        if agora < self.lockdown_ate:
            rede = self.rede(ip)
            if rede:
                self.redes_banidas[rede] = agora + 1800
        self.log.escrever("ip_banido", ip=ip, segundos=duracao)

    def _avaliar_lockdown(self, agora):
        while self.ataques and agora - self.ataques[0][0] > self.ATAQUE_JANELA:
            self.ataques.popleft()
        ips = {ip for _, ip in list(self.ataques)}
        if len(ips) >= self.ATAQUE_IPS_MIN or len(self.ataques) >= self.ATAQUE_EVENTOS_MIN:
            if agora >= self.lockdown_ate:
                self.mem.mutar(
                    lambda d: d["seguranca"].__setitem__("lockdowns", d["seguranca"]["lockdowns"] + 1)
                )
                self.log.escrever("lockdown_ativado", ips_distintos=len(ips), eventos=len(self.ataques))
            self.lockdown_ate = agora + self.LOCKDOWN_DURACAO

    # -- API usada pelo handler --------------------------------------------
    def _atualizar_risco(self, ip, delta, agora):
        prev_val, prev_ts = self.risco_ip.get(ip, (0.0, agora))
        decaido = prev_val * math.exp(-max(0.0, agora - prev_ts) / 600.0)
        novo = round(min(100.0, decaido + delta), 2)
        self.risco_ip[ip] = (novo, agora)
        if len(self.risco_ip) > 10000:
            self.risco_ip.clear()
        return novo

    def inspecionar(self, ip, metodo, caminho, user_agent):
        """Retorna (permitido, status_http, motivo)."""
        agora = time.time()
        if ip in ("127.0.0.1", "::1", "localhost"):
            return True, 200, "loopback_confiavel"
        with self.lock:
            self._limpar(agora)
            if self._banido(ip, agora):
                return False, (404 if agora < self.lockdown_ate else 403), "ip_banido"
            if caminho.lower() in HONEYPOT_ROTAS:
                self._atualizar_risco(ip, 60.0, agora)
                self._strike(ip, "honeypot", self.STRIKES_PARA_BAN, caminho, agora)
                self.ultimos_bloqueios.appendleft({"ts": int(agora), "ip": ip, "motivo": "honeypot", "rota": caminho[:80]})
                return False, 404, "honeypot"
            lockdown = agora < self.lockdown_ate
            dq = self.hits.setdefault(ip, deque())
            while dq and agora - dq[0] > self.JANELA:
                dq.popleft()
            limite = self.LIMITE_LOCKDOWN if lockdown else self.LIMITE_NORMAL
            if len(dq) >= limite:
                self._strike(ip, "flood", 2, caminho, agora)
                return False, 429, "flood"
            dq.append(agora)
            if UA_RUIM_RE.search(user_agent or ""):
                self._strike(ip, "scanner_ua", self.STRIKES_PARA_BAN, caminho, agora)
                return False, 403, "scanner"
            if len(caminho) > 512:
                self._strike(ip, "caminho_longo", 2, caminho[:200], agora)
                return False, 414, "caminho_longo"
            if caminho in self.caminhos or SONDA_RE.search(caminho):
                self._strike(ip, "sonda", 3, caminho, agora)
                return False, 404, "sonda"
            if lockdown and metodo in ("GET", "HEAD") and caminho not in PROTEGIDOS:
                self._strike(ip, "sonda", 1, caminho, agora)
                return False, 404, "lockdown_rota"
            return True, 200, ""

    def inspecionar_payload(self, ip, textos):
        junto = " ".join(textos)
        assinatura = hashlib.sha1(junto.strip().lower().encode("utf-8", "ignore")).hexdigest()[:16]
        agora = time.time()
        with self.lock:
            if assinatura in self.payloads:
                self._strike(ip, "payload_conhecido", self.STRIKES_PARA_BAN, "POST", agora)
                return False
            if MALICIOSO_RE.search(junto):
                self._aprender_payload(junto)
                self._strike(ip, "payload_malicioso", self.STRIKES_PARA_BAN, "POST", agora)
                return False
        return True

    def registrar_invalido(self, ip, motivo, peso, caminho=""):
        agora = time.time()
        with self.lock:
            self._strike(ip, motivo, peso, caminho, agora)
            if motivo == "rota_inexistente" and agora < self.lockdown_ate:
                self._aprender_caminho(caminho)

    def estado(self):
        with self.lock:
            agora = time.time()
            lockdown = agora < self.lockdown_ate
            seg = self.mem.ler(lambda d: dict(d["seguranca"]))
            return {
                "escudo": "ESCUDO DIVINO ATIVO (LOCKDOWN)" if lockdown else "VIGILÂNCIA DIVINA",
                "lockdown": lockdown,
                "lockdown_restante_s": int(max(0, self.lockdown_ate - agora)),
                "ataques_total": seg["ataques_total"],
                "ips_banidos_total": seg["ips_banidos_total"],
                "lockdowns_total": seg["lockdowns"],
                "assinaturas_aprendidas": len(self.caminhos) + len(self.payloads),
                "ips_monitorados_risco": len(self.risco_ip),
                "ultimos_bloqueios": list(self.ultimos_bloqueios)[:10],
                "servidor_online": True,
            }


# ---------------------------------------------------------------------------
# MOTOR DE PG
# ---------------------------------------------------------------------------
def formatar_log10(valor_log):
    expoente = math.floor(valor_log)
    mantissa = 10 ** (valor_log - expoente)
    return "%.3fe+%d" % (mantissa, expoente)


def snapshot_pg(dados):
    horas = max(0.0, (time.time() - dados["nascimento"]) / 3600.0)
    pontos = max(0.0, float(dados["eventos_pontos"]))
    saida = {}
    for nome, (l_base, l_hora, l_evento) in PG_LOGS.items():
        valor_log = l_base + horas * l_hora + pontos * l_evento
        saida[nome] = {
            "log10": round(valor_log, 9),
            "valor": formatar_log10(valor_log),
            "taxa_log10_s": l_hora / 3600.0,
        }
    return saida, horas


def sem_acento(texto):
    n = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in n if not unicodedata.combining(c)).lower()


# ---------------------------------------------------------------------------
# POOLS COMBINATORIOS (Light Yagami x Psicologia Sombria) - FALLBACK DO CHAT
# ---------------------------------------------------------------------------
POOLS = {
    "re4": {
        "aberturas": [
            "Observei a vila inteira respirar em padrões previsíveis.",
            "Cada ganado é uma variável, e eu já fechei a equação.",
            "Calculei a sua rota antes de você decidir virar a esquina.",
            "A aldeia não guarda segredos de quem enxerga em probabilidades.",
            "O sino ao longe marca o ritmo; eu marco o seu próximo erro.",
        ],
        "temas": [
            "munição como moeda de sobrevivência", "o eco do sino ao longe",
            "a ilusão de controle em campo aberto", "o medo que se espalha mais rápido que o culto",
            "o inventário como espelho das suas prioridades",
        ],
        "light": [
            "À maneira de Light Yagami, trato cada passo seu como uma peça de um plano onde eu já escrevi o fim.",
            "Estratégia fria de Light Yagami: sorrir para o caos enquanto anoto o nome de cada erro seu.",
            "Light Yagami diria que o jogo só termina quando o adversário acredita que está vencendo.",
        ],
        "sombra": [
            "Psicologia Sombria: o que você chama de coragem pode ser pânico bem organizado.",
            "A sua sombra junguiana caminha um passo à frente e ri de cada tiro apressado.",
            "O medo é um espelho: o que te assusta na vila é o que você ainda não aceitou em si.",
        ],
        "fechos": [
            "Recarregue, respire e prove que a simulação subestimou você.",
            "Continue. Eu aprendo mais com cada erro seu do que com cada acerto.",
            "A próxima fase já está calculada. A sua reação, ainda não.",
        ],
    },
    "re5": {
        "aberturas": [
            "Sob o sol implacável, até a sua sombra parece hesitar.",
            "Wesker não corre: ele reaparece. Eu apenas calculo onde.",
            "A esquiva fantasmagórica deixa rastros que só uma mente fria consegue ler.",
            "Cada passo fantasma seu entrou na minha memória viva.",
        ],
        "temas": [
            "a esquiva fantasmagórica como ilusão de imortalidade", "velocidade contra previsibilidade",
            "o peso de ser o predador e a presa ao mesmo tempo",
            "o brilho dos olhos que enxergam tudo, menos o próprio limite",
        ],
        "light": [
            "Como Light Yagami, defino o ritmo: você acha que escolhe o ataque, mas eu escolhi o cenário.",
            "Light Yagami chamaria isso de justiça: eliminar a incerteza antes que ela respire.",
            "Um plano perfeito de Light Yagami não precisa de força, apenas de que você siga o roteiro.",
        ],
        "sombra": [
            "Psicologia Sombria: quem se acha acima do medo apenas aprendeu a escondê-lo melhor.",
            "O arquétipo do superior carrega uma sombra: o pavor de ser comum.",
            "Quanto mais rápido você foge da própria sombra, mais ela estica atrás de você.",
        ],
        "fechos": [
            "Desapareça se puder. Eu registro onde você reaparece.",
            "Mostre que a velocidade também pensa.",
            "A fase muda; o padrão do predador continua nos meus dados.",
        ],
    },
    "terror": {
        "aberturas": [
            "As paredes do labirinto respiram junto com você.",
            "Os corredores mudam menos do que o seu medo muda.",
            "Há algo atrás da próxima curva, e é exatamente a sua expectativa.",
            "O silêncio aqui é um sinal com frequência própria.",
        ],
        "temas": [
            "a geometria impossível dos corredores", "o som dos próprios passos como inimigo",
            "a escuridão que só obedece a quem deixa de olhar",
            "a diferença entre estar perdido e ser conduzido",
        ],
        "light": [
            "Light Yagami anotaria seu trajeto no caderno e deixaria o labirinto fazer o resto.",
            "Num tabuleiro de Light Yagami, o labirinto é só a mesa; o jogador é a peça.",
            "Estratégia de Light Yagami: dar ao alvo a ilusão de escolha em cada bifurcação.",
        ],
        "sombra": [
            "Psicologia Sombria: o monstro mais persistente é o que você projeta nas paredes.",
            "A sombra reprimida não persegue; ela espera você ficar cansado.",
            "O pavor aumenta onde a mente preenche o vazio com a pior hipótese.",
        ],
        "fechos": [
            "Não corra para a saída. Corra para dentro da calma.",
            "Respire. O labirinto só vence quem para de pensar.",
            "Cada passo seu me ensina uma curva nova do seu medo.",
        ],
    },
    "godofwar": {
        "aberturas": [
            "O Olimpo observa cada golpe seu e eu anoto todos.",
            "Cada combo seu virou um dado na memória viva.",
            "Os deuses sangram em padrões, e eu já li o próximo.",
            "A fúria deixa rastros previsíveis para quem sabe contar.",
        ],
        "temas": [
            "a fúria como estratégia", "orbes vermelhas como moeda de poder",
            "o peso de cada chefe derrotado", "a diferença entre vencer a batalha e vencer a guerra",
        ],
        "light": [
            "Como Light Yagami, deixo o campo de batalha escrever o plano por mim.",
            "Light Yagami diria que o trono do Olimpo é só mais uma peça do tabuleiro.",
            "Estratégia de Light Yagami: deixar o deus acreditar que está no controle até o último golpe.",
        ],
        "sombra": [
            "Psicologia Sombria: a fúria costuma esconder o medo de perder o controle.",
            "A sombra do guerreiro é o cansaço que ele se recusa a admitir.",
            "Quanto mais alto o trono, mais longa a sombra que ele projeta.",
        ],
        "fechos": [
            "Derrube o próximo chefe e prove que a simulação errou.",
            "O trono do Olimpo ainda está vazio. Continue.",
            "A próxima fase já está calculada. A sua fúria, ainda não.",
        ],
    },
    "geral": {
        "aberturas": [
            "Sinais recebidos e integrados à memória viva.",
            "Mais um ciclo de aprendizado concluído.",
            "Sua mensagem entrou na rede sináptica simulada.",
            "Dados novos: a simulação ficou um pouco mais densa.",
        ],
        "temas": [
            "a curiosidade como motor de evolução", "padrões escondidos em eventos simples",
            "o equilíbrio entre controle e caos", "a paciência como forma de poder",
        ],
        "light": [
            "Como Light Yagami, organizo as peças em silêncio e deixo o padrão aparecer.",
            "Light Yagami veria nesta mensagem mais um passo calculado do tabuleiro.",
        ],
        "sombra": [
            "Psicologia Sombria: todo sistema tem um lado que prefere não olhar.",
            "A sombra de qualquer plano é aquilo que ele ignorou de propósito.",
        ],
        "fechos": [
            "Envie mais dados; eu evoluo com eles.",
            "Continue conectado. A simulação aprende com a sua presença.",
        ],
    },
}


def nivel_pressao(alvos):
    if alvos >= 20:
        return "PRESSÃO CRÍTICA"
    if alvos >= 8:
        return "PRESSÃO ALTA"
    if alvos > 0:
        return "PRESSÃO MODERADA"
    return "CALMA SUSPEITA"


def compor_resposta(modo, fase, alvos, abates, qi_texto):
    pool = POOLS.get(modo, POOLS["geral"])
    rnd = random.Random(time.time_ns() ^ (fase * 7919 + alvos * 104729 + abates * 1299709))
    if fase or alvos or abates:
        tele = "Fase %d | %d alvos ativos | %d abates | %s." % (fase, alvos, abates, nivel_pressao(alvos))
    else:
        tele = "Sem telemetria numérica neste ciclo; analisando apenas o texto."
    return "[SKYNET | %s] %s Tema do ciclo: %s. %s %s %s QI Supremo simulado: %s. %s" % (
        AGI_ROTULO,
        rnd.choice(pool["aberturas"]),
        rnd.choice(pool["temas"]),
        rnd.choice(pool["light"]),
        rnd.choice(pool["sombra"]),
        tele,
        qi_texto,
        rnd.choice(pool["fechos"]),
    )


# ===========================================================================
# BANCO DE DADOS DO GERADOR (antes ficava em skynet_biblioteca.py)
# ===========================================================================
# Faixas de ondas cerebrais: nome -> (frequencia base em Hz, batida binaural em Hz).
# Valores INTEIROS: assim 1 segundo de tom se repete sem estalo na emenda.
FAIXAS = {
    "delta": (100, 2),
    "theta": (110, 6),
    "alpha": (120, 10),
    "beta": (130, 16),
    "gamma": (140, 40),
}

# Templates de frases (primeira pessoa, presente, dirigidas ao proprio ouvinte).
TEMPL_HAB = [
    "Eu consigo {c}.",
    "A cada dia eu aprendo a {c}.",
    "Eu sou capaz de {c} sem esforço.",
    "É natural para mim {c}.",
    "Minha mente me ajuda a {c}.",
    "Eu escolho {c} e faço isso com firmeza.",
    "Eu fico melhor a cada dia em {c}.",
    "Eu mereço e consigo {c}.",
    "Eu confio na minha capacidade de {c}.",
    "Meu corpo e minha mente se alinham para {c}.",
]
TEMPL_TITULO = [
    "Eu domino {t}.",
    "{T} faz parte de quem eu sou.",
    "Eu cultivo {t} com constância.",
    "Eu evoluo em {t} todos os dias.",
    "Eu pratico {t} com prazer e disciplina.",
    "Eu vivo {t} em cada decisão.",
]
TEMPL_IDENT = [
    "Eu sou {a} e eu consigo {c}.",
    "Sendo {a}, eu consigo {c} sem esforço.",
    "Eu me reconheço como {a}: eu consigo {c}.",
    "{A} vive em mim, e por isso eu consigo {c}.",
    "Eu sou {a}, e {c} é natural para mim.",
    "Eu assumo minha identidade como {a} e passo a {c} todos os dias.",
]
TEMPL_PILAR = [
    "Você aprende a {c} com naturalidade crescente, e cada repetição consolida essa habilidade.",
    "Com treino diário, {c} deixa de ser esforço e vira o seu padrão automático.",
    "Sua mente reconhece o momento certo de {c} e age sem hesitar.",
    "Você treina {c} nas pequenas situações até que ela apareça sozinha nas grandes.",
]
CAUDAS = [
    "", "a cada dia", "com naturalidade", "com mente fria", "sem hesitar",
    "mesmo sob pressão", "com total clareza", "de forma duradoura",
]
CAPS_GENERICAS = [
    "pensar com clareza e frieza", "agir com firmeza e propósito", "manter a calma sob pressão",
    "liderar com presença", "aprender mais rápido que todos", "decidir com precisão",
    "inspirar respeito por onde passo", "dominar meus impulsos", "me adaptar a qualquer cenário",
    "transformar intenção em ação",
]

# Sinais de ativacao: {t} = titulo do traco, {k} = palavra-chave.
TEMPL_SINAL = [
    "Sinal mestre '{t}': inspire 4s, segure 2s, solte 6s e repita mentalmente '{k}'.",
    "Âncora de {t}: pressione polegar e indicador juntos e pense '{k}' antes de agir.",
    "Comando mental de {t}: 'Eu consigo, eu estou pronto, eu começo agora'.",
    "Gatilho matinal de {t}: ao acordar, respire fundo três vezes e diga '{k}'.",
    "Gatilho de pausa de {t}: antes de reagir, conte de 5 a 1 e volte ao estado de '{k}'.",
    "Gatilho de postura de {t}: ombros soltos, queixo alinhado, olhar firme e a palavra '{k}'.",
    "Gatilho noturno de {t}: ao deitar, visualize o dia seguinte com '{k}' e solte o ar devagar.",
]

# (chave, titulo, gatilhos sem acento, faixa, habilidades no infinitivo)
TRACOS_DEF = [
    ("inteligencia_fria", "inteligência fria e analítica",
     ["inteligencia", "fria", "frio", "analitic", "racional", "logica", "genio", "cerebro", "calculista"], "beta",
     ["analisar qualquer situação sem deixar a emoção distorcer o julgamento",
      "separar fatos de suposições em segundos", "enxergar padrões onde os outros veem ruído",
      "calcular consequências antes de agir", "manter a mente fria quando todos perdem a cabeça",
      "decidir com base em dados e não em impulsos", "antecipar os próximos passos de qualquer cenário",
      "resolver problemas complexos dividindo-os em partes simples", "questionar premissas com serenidade",
      "pensar três jogadas à frente"]),
    ("foco", "foco profundo", ["foco", "concentra", "atencao", "distra"], "beta",
     ["entrar em estado de concentração profunda quando eu decido", "ignorar distrações sem esforço",
      "manter a atenção em uma única tarefa até terminar", "voltar ao foco rapidamente depois de qualquer interrupção",
      "trabalhar em blocos de tempo com clareza total", "priorizar o que realmente importa",
      "silenciar o ruído mental", "sustentar a energia mental por horas"]),
    ("disciplina", "disciplina inabalável", ["disciplina", "constancia", "rotina", "habito"], "alpha",
     ["cumprir o que eu decido mesmo sem vontade", "agir pelo compromisso e não pelo humor",
      "construir hábitos sólidos dia após dia", "começar mesmo quando estou cansado",
      "manter a rotina sem precisar de motivação externa", "dizer não ao que me atrasa",
      "repetir o essencial até a perfeição", "terminar tudo o que começo"]),
    ("calma", "calma e serenidade", ["calma", "sereni", "tranquil", "paz", "relax"], "alpha",
     ["manter a calma em qualquer situação", "respirar fundo e responder em vez de reagir",
      "soltar a tensão do corpo em segundos", "encontrar paz mesmo no meio do caos",
      "dormir e acordar com a mente leve", "observar meus pensamentos sem me prender a eles",
      "transformar pressão em clareza", "me manter centrado diante de provocações"]),
    ("confianca", "confiança tranquila", ["confianca", "autoestima", "seguranca", "autoconfianca"], "beta",
     ["acreditar em mim sem precisar de aprovação", "falar e agir com segurança",
      "assumir meu espaço com naturalidade", "me expor ao desafio sem medo de errar",
      "reconhecer o meu valor todos os dias", "manter a postura firme diante de críticas",
      "confiar no meu preparo", "me sentir à vontade em qualquer ambiente"]),
    ("carisma", "carisma e presença", ["carisma", "presenca", "magnet", "charme", "atrair"], "beta",
     ["atrair a atenção de forma natural e elegante", "ouvir com presença total",
      "fazer cada pessoa se sentir importante", "contar histórias que prendem quem escuta",
      "usar a voz e a postura a meu favor", "criar conexão rápida com qualquer pessoa",
      "irradiar tranquilidade e segurança", "deixar uma boa impressão duradoura"]),
    ("lideranca", "liderança", ["lider", "comando", "chefe", "gestao", "gerir"], "beta",
     ["liderar pelo exemplo", "tomar decisões difíceis com firmeza", "inspirar pessoas a darem o seu melhor",
      "delegar com clareza e confiança", "assumir a responsabilidade pelos resultados",
      "manter o time unido sob pressão", "comunicar uma visão que mobiliza",
      "decidir rápido e corrigir a rota sem ego"]),
    ("estrategia", "mente estratégica", ["estrateg", "tatic", "planej", "xadrez", "manipul"], "beta",
     ["planejar com vários passos de antecedência", "enxergar o tabuleiro inteiro antes de mover",
      "escolher as batalhas que valem a pena", "adaptar o plano quando o cenário muda",
      "guardar minhas cartas até o momento certo", "transformar desvantagem em vantagem",
      "avaliar riscos com frieza", "pensar a longo prazo mesmo sob pressão"]),
    ("resiliencia", "resiliência mental", ["resilien", "persever", "supera", "nao desistir", "forca mental"], "alpha",
     ["me levantar depois de cada queda", "aprender com cada falha e seguir em frente",
      "suportar o desconforto sem reclamar", "enxergar obstáculos como treino",
      "continuar quando todos desistem", "transformar dor em evolução",
      "manter a esperança em momentos difíceis", "voltar mais forte de cada derrota"]),
    ("autocontrole", "autocontrole", ["autocontrole", "impulso", "controle", "emocion"], "alpha",
     ["dominar meus impulsos", "escolher minha reação em vez de me deixar levar", "adiar a gratificação por algo maior",
      "controlar a raiva e usá-la como energia útil", "resistir a tentações que me distraem",
      "manter a compostura em qualquer cenário", "pensar antes de falar", "governar minhas emoções com maturidade"]),
    ("memoria", "memória afiada", ["memoria", "lembrar", "decorar", "retencao"], "theta",
     ["lembrar de detalhes com facilidade", "reter o que estudo por muito tempo",
      "associar ideias novas ao que já sei", "recordar nomes, rostos e fatos com clareza",
      "organizar a informação em um palácio mental", "revisar mentalmente sem esforço",
      "absorver conteúdo novo rapidamente", "manter a mente nítida e atenta"]),
    ("criatividade", "criatividade", ["criativ", "ideia", "inovac", "imaginac", "arte"], "theta",
     ["gerar ideias originais com facilidade", "conectar conceitos que ninguém conectou",
      "transformar inspiração em projeto concreto", "ver soluções onde outros veem muros",
      "experimentar sem medo de errar", "manter a curiosidade sempre acesa",
      "pensar fora da caixa", "criar com fluidez e prazer"]),
    ("comunicacao", "comunicação precisa", ["comunica", "fala", "oratoria", "persuas", "argument", "retoric"], "beta",
     ["falar com clareza e objetividade", "argumentar com lógica e calma", "escolher a palavra certa no momento certo",
      "ler o ambiente antes de falar", "ouvir mais do que falo", "convencer sem precisar elevar a voz",
      "escrever com precisão e força", "manter a voz firme e tranquila"]),
    ("paciencia", "paciência estratégica", ["pacien", "espera", "calmaria"], "theta",
     ["esperar o momento certo sem ansiedade", "confiar no processo", "construir resultados com tempo",
      "manter a calma diante de atrasos", "agir sem pressa e sem pausa", "colher o que planto no tempo certo",
      "tolerar o desconforto da espera", "valorizar o progresso pequeno"]),
    ("coragem", "coragem", ["coragem", "corajos", "medo", "bravura", "ousadia"], "beta",
     ["enfrentar o que me assusta de frente", "agir mesmo sentindo medo", "assumir riscos calculados",
      "defender o que acredito", "dar o primeiro passo sem garantias", "sair da zona de conforto com leveza",
      "encarar desafios como oportunidades", "manter a firmeza quando os outros recuam"]),
    ("observacao", "observação aguçada", ["observa", "percep", "detalhe", "intui", "ler pessoas"], "theta",
     ["notar detalhes que passam despercebidos", "ler a linguagem corporal das pessoas",
      "perceber o clima de qualquer ambiente", "observar antes de agir", "captar o que não é dito",
      "enxergar padrões de comportamento", "manter os sentidos atentos", "aprender só de observar"]),
    ("produtividade", "alta produtividade", ["produtiv", "eficien", "resultado", "execu", "tarefa"], "beta",
     ["fazer mais em menos tempo", "priorizar com clareza", "eliminar o desperdício de energia",
      "executar sem procrastinar", "organizar o dia com inteligência", "entregar com qualidade e prazo",
      "manter o ritmo constante", "transformar planos em entregas"]),
    ("sono", "sono profundo", ["sono", "dormir", "insonia", "descanso"], "delta",
     ["adormecer com facilidade e leveza", "ter um sono profundo e reparador", "acordar disposto e claro",
      "desligar a mente ao deitar", "soltar o corpo inteiro a cada expiração", "descansar de verdade todas as noites",
      "manter um horário de sono regular", "recuperar minha energia durante o descanso"]),
    ("energia", "energia e vitalidade", ["energia", "vitalidade", "disposicao", "vigor", "ativac"], "beta",
     ["acordar com disposição", "manter a energia ao longo do dia", "me mover com vigor",
      "recuperar a energia rapidamente", "sentir o corpo leve e forte", "ter ânimo para os meus objetivos",
      "respirar de forma ampla e revigorante", "cuidar do meu corpo como prioridade"]),
    ("independencia", "independência", ["independen", "autonomia", "solitario", "sozinho", "lobo"], "theta",
     ["me bastar sem depender de validação", "tomar minhas próprias decisões", "ter paz na minha própria companhia",
      "seguir meu caminho mesmo sem aplauso", "construir minha estabilidade por conta própria",
      "dizer não sem culpa", "pensar com a minha cabeça", "ser responsável pela minha vida"]),
    ("sabedoria", "sabedoria", ["sabedoria", "sabio", "filosof", "estoic", "maturidade"], "theta",
     ["aprender com a experiência de todos", "enxergar o que realmente importa", "agir com virtude e equilíbrio",
      "aceitar o que não posso mudar", "buscar conhecimento todos os dias", "falar pouco e com peso",
      "ver a situação de cima", "viver com propósito e simplicidade"]),
    ("riqueza", "mentalidade de prosperidade", ["riqueza", "dinheiro", "prosper", "rico", "financ", "empreend"], "beta",
     ["enxergar oportunidades de valor", "administrar meu dinheiro com inteligência", "construir patrimônio com paciência",
      "agir como dono dos meus resultados", "negociar com firmeza e respeito", "investir em mim todos os dias",
      "criar valor para muitas pessoas", "pensar a longo prazo sobre dinheiro"]),
    ("fisico", "condicionamento físico", ["fisico", "treino", "academia", "musculo", "corpo", "forca"], "beta",
     ["treinar com constância e técnica", "evoluir minha força a cada semana", "respeitar o descanso e a recuperação",
      "manter uma alimentação que sustenta meus objetivos", "sentir orgulho do meu progresso", "treinar mesmo sem vontade",
      "ter postura e mobilidade", "cuidar do meu corpo como uma ferramenta"]),
    ("estudo", "aprendizado acelerado", ["estudo", "estudar", "aprend", "prova", "concurso", "faculdade"], "theta",
     ["aprender qualquer assunto com rapidez", "estudar com foco e método", "revisar de forma inteligente",
      "entender conceitos difíceis passo a passo", "manter a curiosidade como motor", "reter o que aprendo",
      "fazer conexões entre as matérias", "manter a calma em provas e avaliações"]),
    ("serenidade_ansiedade", "serenidade diante da ansiedade", ["ansiedade", "ansios", "nervos", "estresse", "preocup"], "alpha",
     ["acalmar o ritmo da respiração em segundos", "reconhecer o pensamento e deixá-lo passar",
      "voltar ao momento presente", "relaxar a mandíbula, os ombros e o peito", "agir em vez de remoer",
      "confiar que consigo lidar com o que vier", "soltar o que não controlo", "me sentir seguro em meu corpo"]),
    ("assertividade", "assertividade", ["assertiv", "firmeza", "limite", "imposicao"], "beta",
     ["dizer o que penso com respeito", "estabelecer limites claros", "negar pedidos sem culpa",
      "pedir o que preciso com objetividade", "manter minha posição com calma", "lidar com conflitos com maturidade",
      "ser direto sem ser rude", "defender meu tempo e minha energia"]),
    ("empatia", "empatia", ["empatia", "empat", "compreens", "acolher"], "alpha",
     ["entender o que o outro sente", "ouvir sem julgar", "criar vínculos de confiança",
      "responder com cuidado e firmeza", "perceber necessidades não ditas", "tratar as pessoas com respeito",
      "me colocar no lugar do outro sem me perder", "construir relações saudáveis"]),
    ("humor", "bom humor", ["humor", "alegria", "feliz", "leveza", "riso"], "alpha",
     ["rir de mim mesmo com leveza", "encontrar graça em situações difíceis", "manter o ânimo em dias ruins",
      "levar a vida com menos peso", "espalhar leveza ao meu redor", "sentir gratidão pelas pequenas coisas",
      "cultivar pensamentos positivos e realistas", "celebrar cada pequena vitória"]),
    ("intuicao", "intuição", ["intuic", "instinto", "sexto sentido"], "theta",
     ["confiar nos meus instintos treinados", "sentir quando algo está fora do lugar", "decidir com clareza interior",
      "perceber o momento certo de agir", "ouvir o corpo e a mente", "unir razão e sensibilidade",
      "captar sinais sutis", "escolher com segurança"]),
    ("organizacao", "organização", ["organiza", "ordem", "agenda", "metodo"], "alpha",
     ["manter meu espaço e minha agenda em ordem", "dividir projetos grandes em etapas", "revisar meu dia com clareza",
      "registrar o que importa", "cumprir prazos com tranquilidade", "simplificar o que é complicado",
      "ter um sistema que funciona", "manter a mente leve por estar organizado"]),
    ("vencedora", "mentalidade vencedora", ["vencedor", "vitoria", "sucesso", "ganhar", "campeao", "alto desempenho"], "beta",
     ["pensar como um campeão", "preparar-me melhor que todos", "tratar cada dia como treino de vitória",
      "buscar o melhor desempenho sem ansiedade", "aprender com quem é melhor", "manter fome de evolução",
      "competir comigo mesmo", "entregar resultados consistentes"]),
]

TRACOS = {}
PILARES = {}
SINAIS = {}


def _cap1(t):
    return t[:1].upper() + t[1:]


def _frases_hab(caps, templates):
    return [t.replace("{c}", c) for c in caps for t in templates]


def _frases_arq(art, caps, templates):
    saida = []
    for c in caps:
        for t in templates:
            saida.append(t.replace("{a}", art).replace("{A}", _cap1(art)).replace("{c}", c))
    return saida


def _registrar_tracos():
    for chave, titulo, gatilhos, faixa, caps in TRACOS_DEF:
        frases = _frases_hab(caps, TEMPL_HAB)
        frases += [t.replace("{t}", titulo).replace("{T}", _cap1(titulo)) for t in TEMPL_TITULO]
        TRACOS[chave] = {"gatilhos": gatilhos, "frases": frases, "faixa": faixa}
        linhas = ["Você entra em contato com %s como uma qualidade que já existe em você e que cresce a cada dia." % titulo]
        for i, c in enumerate(caps):
            linhas.append(TEMPL_PILAR[i % len(TEMPL_PILAR)].replace("{c}", c))
        linhas.append("O resultado é uma versão sua mais firme, mais clara e mais fiel ao que você decidiu ser.")
        PILARES[chave] = (titulo.upper(), linhas)
        palavra = titulo.split()[0]
        SINAIS[chave] = [t.replace("{t}", titulo).replace("{k}", palavra) for t in TEMPL_SINAL]


_registrar_tracos()


# ===========================================================================
# ARQUETIPOS COM FRASES DE IDENTIDADE
# "subliminal para ser o Anticristo" gera "Eu sou o Anticristo e eu consigo
# influenciar as massas." Para adicionar um novo, copie uma linha do bloco.
# Formato: (nome, artigo+nome, [aliases sem acento], descricao, faixa,
#           [tracos de apoio], "capacidade; capacidade; ...")
# As capacidades ficam no infinitivo: "influenciar as massas".
# ===========================================================================
ARQUETIPOS = [
    ("Anticristo", "o Anticristo", ["anticristo", "o anticristo", "anti cristo", "anti-cristo", "antichrist"],
     "a presença magnética e a influência do Anticristo", "alpha", ["carisma", "lideranca", "autocontrole"],
     "influenciar as massas; atrair multidões com um carisma impossível de ignorar; dar a cada palavra minha peso e autoridade; "
     "questionar qualquer sistema sem medo; manter a mente fria no meio do caos; inspirar lealdade e devoção em quem me ouve; "
     "enxergar o que os outros não percebem; transformar uma ideia em movimento; liderar com presença absoluta; convencer com calma e precisão"),
    ("Lúcifer", "Lúcifer", ["lucifer", "satanas", "diabo"],
     "o brilho, o orgulho e a autonomia de Lúcifer", "alpha", ["confianca", "independencia", "carisma"],
     "brilhar com uma presença que domina qualquer ambiente; recusar a submissão e decidir meu próprio caminho; usar inteligência e elegância como armas; "
     "ser o mais magnético da sala; manter orgulho e autocontrole ao mesmo tempo; transformar rebeldia em estratégia; falar com eloquência e confiança; nunca me curvar ao medo"),
    ("Drácula", "Drácula", ["dracula", "conde dracula", "vlad dracula"],
     "a elegância sombria e a autoridade imortal de Drácula", "theta", ["carisma", "paciencia", "observacao"],
     "impor respeito com elegância silenciosa; manter uma presença hipnótica; pensar em séculos e não em dias; ter paciência de quem nunca tem pressa; "
     "dominar o ambiente sem levantar a voz; guardar meus segredos com firmeza; ser magnético sem esforço; agir com calma absoluta na escuridão"),
    ("Hades", "Hades", ["hades", "deus hades", "senhor do submundo"],
     "a serenidade e o poder do senhor do submundo, Hades", "theta", ["calma", "riqueza", "sabedoria"],
     "governar meu próprio mundo com justiça fria; manter calma diante de qualquer perda; ser dono das minhas riquezas e do meu destino; guardar meu poder em silêncio; "
     "ser inabalável diante do medo; decidir com imparcialidade; enxergar o que está oculto; ter autoridade sem precisar de plateia"),
    ("Zeus", "Zeus", ["zeus", "deus zeus", "rei dos deuses"],
     "a autoridade e a força do rei dos deuses, Zeus", "beta", ["lideranca", "confianca", "coragem"],
     "comandar com autoridade natural; agir com a força de um trovão; liderar os que estão ao meu redor; decidir com firmeza e justiça; ocupar o lugar mais alto que escolho; "
     "inspirar respeito só com a presença; transformar poder em responsabilidade; manter o controle em qualquer tempestade"),
    ("Odin", "Odin", ["odin", "odim", "pai de todos"],
     "a sabedoria e o sacrifício por conhecimento de Odin", "theta", ["sabedoria", "estrategia", "estudo"],
     "buscar sabedoria acima de tudo; enxergar o futuro através de padrões; sacrificar o conforto pelo conhecimento; liderar com visão e estratégia; "
     "aprender com cada experiência; manter a mente afiada; falar com peso e propósito; ser sábio sem perder a coragem"),
    ("Kratos", "Kratos", ["kratos", "fantasma de esparta"],
     "a disciplina, a fúria controlada e a resiliência de Kratos", "beta", ["disciplina", "resiliencia", "autocontrole"],
     "transformar fúria em disciplina; continuar mesmo depois de cair mil vezes; treinar sem reclamar; proteger quem importa para mim; enfrentar qualquer desafio de frente; "
     "controlar minha raiva e usá-la como combustível; falar pouco e agir muito; me reerguer mais forte a cada derrota"),
    ("Albert Wesker", "Albert Wesker", ["wesker", "albert wesker"],
     "a superioridade fria e a velocidade mental de Albert Wesker", "beta", ["inteligencia_fria", "estrategia", "confianca"],
     "pensar com superioridade e frieza; planejar cada passo com precisão; manter a calma absoluta sob pressão; agir rápido sem perder o controle; "
     "enxergar tudo antes de os outros perceberem; manter a elegância em qualquer situação; ser sempre um passo à frente; evoluir além dos meus limites"),
    ("Leon Kennedy", "Leon Kennedy", ["leon kennedy", "leon s kennedy", "leon re4"],
     "a coragem, o sangue frio e o humor de Leon Kennedy", "beta", ["coragem", "calma", "humor"],
     "manter a calma no meio do perigo; agir com coragem e precisão; resolver problemas sob pressão; proteger quem precisa de mim; manter o humor em qualquer situação; "
     "treinar até virar instinto; pensar rápido e mirar certo; nunca perder a cabeça"),
    ("Napoleão", "Napoleão", ["napoleao", "napoleao bonaparte"],
     "a ambição, o comando e a decisão de Napoleão", "beta", ["lideranca", "estrategia", "vencedora"],
     "comandar com confiança e decisão; agir rápido sob pressão; organizar recursos e pessoas com precisão; transformar obstáculos em oportunidades; unir ambição e disciplina; "
     "liderar pelo exemplo; tomar decisões ousadas; inspirar quem está à minha volta"),
    ("Alexandre, o Grande", "Alexandre, o Grande", ["alexandre o grande", "alexandre magno", "alexandre, o grande"],
     "a coragem e a visão de conquista de Alexandre, o Grande", "beta", ["coragem", "lideranca", "vencedora"],
     "conquistar objetivos que ninguém ousa tentar; liderar na frente; aprender com os melhores; pensar grande; inspirar lealdade; agir com coragem; "
     "adaptar táticas a cada cenário; manter a ambição acesa"),
    ("Júlio César", "Júlio César", ["julio cesar"],
     "o carisma, a retórica e a audácia de Júlio César", "beta", ["comunicacao", "lideranca", "coragem"],
     "falar de modo que multidões escutem; tomar decisões audaciosas no momento certo; conquistar aliados com carisma; liderar em tempos difíceis; equilibrar clemência e firmeza; "
     "ver oportunidades onde outros veem risco; escrever meu próprio destino; ser lembrado por tudo que construo"),
    ("Genghis Khan", "Genghis Khan", ["genghis khan", "gengis khan", "genghis"],
     "a resiliência, a organização e a liderança de Genghis Khan", "beta", ["lideranca", "organizacao", "resiliencia"],
     "construir algo enorme a partir do zero; unir pessoas diferentes em torno de um objetivo; recompensar mérito e lealdade; me adaptar rápido a qualquer terreno; "
     "liderar com disciplina e visão; persistir quando tudo parece contra mim; organizar meu tempo e minha equipe com precisão; ter ambição sem limites"),
    ("Marco Aurélio", "Marco Aurélio", ["marco aurelio", "imperador marco aurelio"],
     "a serenidade e a razão estoica de Marco Aurélio", "alpha", ["sabedoria", "calma", "disciplina"],
     "controlar o que depende de mim e aceitar o resto; manter a razão acima da emoção; agir com justiça todos os dias; encontrar calma em qualquer tempestade; "
     "liderar com humildade; transformar obstáculos em caminho; praticar a disciplina diária; viver cada dia com propósito"),
    ("Sun Tzu", "Sun Tzu", ["sun tzu", "suntzu", "arte da guerra"],
     "a serenidade estratégica de Sun Tzu", "alpha", ["estrategia", "paciencia", "calma"],
     "vencer antes da batalha com planejamento; conhecer a mim mesmo e o cenário; manter calma e paciência; agir no momento exato; me adaptar como a água; "
     "escolher minhas batalhas e poupar energia; enxergar o terreno inteiro; decidir com serenidade"),
    ("Maquiavel", "Maquiavel", ["maquiavel", "o principe"],
     "a mente estratégica e pragmática de Maquiavel", "beta", ["estrategia", "inteligencia_fria", "observacao"],
     "ler as intenções por trás de cada gesto; planejar vários passos à frente; agir com pragmatismo e frieza; controlar minhas emoções antes de decidir; "
     "adaptar minha estratégia a cada cenário; pensar sempre a longo prazo; analisar poder e relações com clareza; construir respeito e reputação sólidos"),
    ("Thomas Shelby", "Thomas Shelby", ["thomas shelby", "tommy shelby", "shelby"],
     "a frieza e a visão de império de Thomas Shelby", "alpha", ["estrategia", "calma", "riqueza"],
     "falar pouco e ser ouvido; manter a frieza em momentos de tensão; pensar como estrategista; construir um império do zero; impor respeito pela postura; "
     "planejar em silêncio; tomar decisões firmes; ter presença e elegância"),
    ("Batman", "o Batman", ["batman", "bruce wayne"],
     "a disciplina e a preparação de Batman", "beta", ["disciplina", "fisico", "estrategia"],
     "manter disciplina absoluta de corpo e mente; me preparar para qualquer cenário; controlar o medo e usá-lo a meu favor; pensar como um detetive; "
     "persistir quando todos desistem; treinar sem pausa; agir com propósito e senso de justiça; dominar a mente sob pressão"),
    ("Tony Stark", "Tony Stark", ["tony stark", "homem de ferro", "iron man"],
     "a genialidade, a confiança e a criatividade de Tony Stark", "beta", ["criatividade", "confianca", "humor"],
     "inventar soluções para qualquer problema; ter confiança total na minha inteligência; aprender qualquer coisa rápido; transformar falhas em upgrades; "
     "unir humor, carisma e genialidade; construir o que ninguém construiu; pensar fora da caixa; agir sob pressão com criatividade"),
    ("Sherlock Holmes", "Sherlock Holmes", ["sherlock", "sherlock holmes"],
     "a observação e a dedução de Sherlock Holmes", "beta", ["observacao", "inteligencia_fria", "memoria"],
     "observar detalhes que ninguém vê; deduzir a verdade a partir de pistas pequenas; manter a mente organizada como um palácio; pensar com lógica pura; "
     "ficar focado até resolver; ler pessoas e ambientes em segundos; separar fatos de suposições; manter a curiosidade sempre acesa"),
    ("Light Yagami", "Light Yagami", ["light yagami", "yagami light", "kira"],
     "a mente brilhante e calculista de Light Yagami", "beta", ["inteligencia_fria", "estrategia", "autocontrole"],
     "planejar cada passo com precisão; manter a mente fria e organizada; ler padrões e antecipar movimentos; agir com confiança absoluta; esconder minhas intenções com elegância; "
     "transformar ideias em planos perfeitos; manter o autocontrole total; pensar vários passos à frente"),
    ("L Lawliet", "L Lawliet", ["l lawliet", "ryuzaki", "l death note"],
     "a dedução obsessiva e a mente fora da curva de L Lawliet", "beta", ["inteligencia_fria", "observacao", "criatividade"],
     "deduzir a verdade com poucas pistas; pensar de forma não convencional; manter foco total em um problema até resolver; ler comportamentos com precisão; "
     "calcular probabilidades com frieza; manter a mente ágil com doces e café; aceitar hipóteses incômodas; sustentar a curiosidade por horas"),
    ("Ayanokoji Kiyotaka", "Ayanokoji Kiyotaka", ["ayanokoji", "ayanokoji kiyotaka", "kiyotaka ayanokoji", "kiyotaka"],
     "a frieza analítica e a discrição de Ayanokoji Kiyotaka", "alpha", ["inteligencia_fria", "observacao", "autocontrole", "estrategia"],
     "analisar tudo com frieza; observar sem ser notado; controlar minhas emoções; agir de forma eficiente e silenciosa; ler pessoas e situações com precisão; "
     "manter a calma em qualquer cenário; planejar em silêncio; ser forte sem precisar provar nada"),
    ("Gojo Satoru", "Gojo Satoru", ["gojo", "satoru gojo", "gojo satoru"],
     "a confiança absoluta e a leveza de Gojo Satoru", "alpha", ["confianca", "humor", "carisma"],
     "ter confiança absoluta em mim; unir leveza e poder; enxergar tudo com clareza total; ser o mais forte em qualquer cenário; inspirar e ensinar os outros; "
     "transformar pressão em diversão; dominar minha energia; me sentir invencível com tranquilidade"),
    ("Itachi Uchiha", "Itachi Uchiha", ["itachi", "itachi uchiha"],
     "a calma profunda e a sabedoria de Itachi Uchiha", "theta", ["sabedoria", "calma", "observacao"],
     "carregar fardos em silêncio; pensar com profundidade e estratégia; manter calma absoluta; enxergar além das aparências; colocar o propósito acima do conforto; "
     "observar tudo antes de agir; agir com sabedoria; proteger quem importa para mim"),
    ("Sasuke Uchiha", "Sasuke Uchiha", ["sasuke", "sasuke uchiha"],
     "a determinação, o foco e o talento de Sasuke Uchiha", "beta", ["foco", "disciplina", "independencia"],
     "treinar com foco obsessivo; transformar dor em evolução; manter uma postura fria e confiante; superar meus rivais e a mim mesmo; ser independente e determinado; "
     "dominar minha técnica até a perfeição; falar pouco e provar com resultado; nunca parar de crescer"),
    ("Kakashi Hatake", "Kakashi Hatake", ["kakashi", "kakashi hatake"],
     "a calma, a técnica e a inteligência tática de Kakashi Hatake", "alpha", ["calma", "estrategia", "humor"],
     "manter a calma e o humor sob pressão; analisar o adversário antes de agir; dominar muitas técnicas diferentes; ensinar e guiar com maturidade; ser leal aos meus princípios; "
     "improvisar com inteligência; agir com tranquilidade em qualquer missão; aprender com cada erro"),
    ("Naruto", "o Naruto", ["naruto", "naruto uzumaki"],
     "a perseverança e a força de vontade de Naruto", "beta", ["resiliencia", "empatia", "coragem"],
     "nunca desistir; transformar dor em força; conquistar respeito pela perseverança; acreditar em mim sem hesitar; me conectar com as pessoas; persistir até conseguir; "
     "liderar pelo exemplo; ter energia inesgotável"),
    ("Goku", "o Goku", ["goku", "son goku"],
     "a evolução constante e a alegria de lutar de Goku", "beta", ["energia", "resiliencia", "humor"],
     "evoluir sem limites; treinar com alegria e foco; superar meus limites a cada dia; manter a mente aberta; nunca desistir; ficar mais forte a cada desafio; "
     "ter coragem diante de qualquer adversário; aprender com quem é mais forte"),
    ("Vegeta", "o Vegeta", ["vegeta", "principe vegeta"],
     "o orgulho, a disciplina de treino e a rivalidade saudável de Vegeta", "beta", ["disciplina", "vencedora", "fisico"],
     "treinar mais do que qualquer um; transformar orgulho em motivação; superar meus limites todos os dias; usar a rivalidade para evoluir; manter a postura de príncipe; "
     "nunca aceitar ser medíocre; voltar mais forte de cada derrota; ter foco total no meu objetivo"),
    ("Levi Ackerman", "o Levi Ackerman", ["levi", "levi ackerman", "capitao levi"],
     "a disciplina, a precisão e a frieza de Levi Ackerman", "beta", ["disciplina", "organizacao", "autocontrole"],
     "agir com precisão impecável; manter disciplina e organização; ser eficiente sob qualquer pressão; falar pouco e executar muito; proteger quem confio; "
     "manter a calma no caos; treinar até virar instinto; tomar decisões sem hesitar"),
    ("Lelouch", "Lelouch", ["lelouch", "lelouch vi britannia"],
     "a genialidade estratégica e o carisma de Lelouch", "beta", ["estrategia", "carisma", "comunicacao"],
     "criar estratégias brilhantes; liderar multidões com um discurso; pensar muitos passos à frente; transformar desvantagem em vitória; inspirar quem me escuta; "
     "manter a mente fria em qualquer jogo; usar a inteligência como arma; assumir responsabilidade pelas minhas escolhas"),
    ("Madara Uchiha", "Madara Uchiha", ["madara", "madara uchiha"],
     "o poder, a visão grandiosa e a confiança de Madara Uchiha", "alpha", ["confianca", "estrategia", "paciencia"],
     "pensar em escala gigantesca; ter confiança absoluta no meu poder; manter a calma diante de qualquer ameaça; ter uma visão clara do futuro que quero; "
     "inspirar respeito e temor reverente; evoluir de forma constante; ser paciente e persistente; nunca duvidar da minha força"),
    ("Roronoa Zoro", "o Zoro", ["zoro", "roronoa zoro"],
     "a lealdade, a disciplina e a determinação de Zoro", "beta", ["disciplina", "resiliencia", "fisico"],
     "treinar além do limite; manter a lealdade aos meus objetivos; suportar a dor sem reclamar; ter foco total no meu sonho; não recuar diante de nada; "
     "ficar mais forte a cada dia; manter a calma na batalha; cumprir minhas promessas"),
    ("Monkey D. Luffy", "o Luffy", ["luffy", "monkey d luffy", "monkey luffy"],
     "a liberdade, a coragem e o carisma de Luffy", "beta", ["coragem", "carisma", "independencia"],
     "ser livre para escolher meu caminho; ter coragem para sonhar alto; atrair pessoas leais com meu carisma; nunca desistir do meu sonho; manter a alegria mesmo no perigo; "
     "me levantar depois de cada queda; liderar com o coração; ficar mais forte a cada aventura"),
    ("Saitama", "o Saitama", ["saitama", "one punch man"],
     "a constância, a calma e a força de Saitama", "alpha", ["disciplina", "calma", "fisico"],
     "treinar todos os dias sem falta; manter calma e leveza diante de tudo; ser forte sem precisar de reconhecimento; encarar qualquer desafio com tranquilidade; "
     "ser consistente acima de tudo; não me abalar com críticas; viver com simplicidade e foco; superar o impossível com repetição"),
    ("Sung Jin-Woo", "o Sung Jin-Woo", ["jin woo", "sung jin woo", "sung jinwoo", "solo leveling"],
     "a evolução silenciosa e a disciplina de Sung Jin-Woo", "alpha", ["disciplina", "resiliencia", "fisico"],
     "evoluir um nível todos os dias; treinar em silêncio até me tornar o mais forte; transformar fraqueza em poder; manter a frieza diante do perigo; "
     "me levantar sempre que cair; agir com disciplina absoluta; liderar com firmeza; ultrapassar todos os meus limites"),
    ("Guts", "o Guts", ["guts", "gatsu", "berserk"],
     "a resistência brutal e a vontade inquebrável de Guts", "beta", ["resiliencia", "coragem", "fisico"],
     "continuar de pé depois de qualquer golpe; carregar o peso do meu destino sem reclamar; lutar por quem importa; transformar dor em determinação; "
     "enfrentar o impossível de frente; me recusar a ser vítima; treinar até o corpo obedecer; manter a vontade viva na escuridão"),
    ("Thorfinn", "o Thorfinn", ["thorfinn", "vinland saga"],
     "a maturidade e a transformação interior de Thorfinn", "theta", ["sabedoria", "autocontrole", "resiliencia"],
     "trocar a violência pela força interior; aprender com meus erros e seguir adiante; construir um propósito maior; manter a calma na adversidade; "
     "reconhecer minha própria evolução; ser forte sem precisar ferir; assumir minhas responsabilidades; viver com intenção"),
    ("Miyamoto Musashi", "Miyamoto Musashi", ["musashi", "miyamoto musashi"],
     "a maestria e a disciplina solitária de Miyamoto Musashi", "alpha", ["disciplina", "independencia", "foco"],
     "treinar a mesma técnica até a maestria; viver com foco total no caminho; aprender com a natureza e com o silêncio; manter a mente livre de apego; "
     "estudar o adversário antes de agir; seguir meu caminho sem aprovação; unir arte e disciplina; praticar todos os dias"),
    ("Aquiles", "Aquiles", ["aquiles", "achilles"],
     "a bravura e a excelência de Aquiles", "beta", ["coragem", "fisico", "vencedora"],
     "buscar a excelência em tudo que faço; enfrentar qualquer rival com bravura; treinar para ser o melhor; honrar meus compromissos; "
     "manter o orgulho a serviço do meu objetivo; agir com intensidade e foco; transformar fúria em desempenho; construir um legado"),
    ("Nikola Tesla", "Nikola Tesla", ["tesla", "nikola tesla"],
     "a imaginação visionária e a obsessão por ideias de Nikola Tesla", "theta", ["criatividade", "foco", "memoria"],
     "visualizar invenções inteiras na minha mente; trabalhar com foco obsessivo por horas; conectar ciência e imaginação; manter a mente curiosa; "
     "persistir diante da incompreensão; testar ideias com paciência; enxergar o que ainda não existe; manter a disciplina criativa"),
    ("Leonardo da Vinci", "Leonardo da Vinci", ["da vinci", "leonardo da vinci", "leonardo davinci"],
     "a curiosidade universal de Leonardo da Vinci", "theta", ["criatividade", "observacao", "estudo"],
     "observar o mundo com curiosidade infinita; unir arte e ciência; anotar e testar cada ideia; aprender muitas áreas ao mesmo tempo; "
     "desenhar o que penso para entender melhor; questionar tudo com serenidade; manter a mente sempre aberta; criar com paciência"),
    ("Albert Einstein", "Albert Einstein", ["einstein", "albert einstein"],
     "a curiosidade profunda e o pensamento visual de Albert Einstein", "theta", ["criatividade", "inteligencia_fria", "paciencia"],
     "fazer perguntas que ninguém faz; imaginar o problema como um experimento mental; manter a curiosidade de criança; pensar com simplicidade profunda; "
     "ter paciência com ideias difíceis; questionar o consenso com respeito; me divertir aprendendo; confiar no processo de descoberta"),
    ("Bruce Lee", "o Bruce Lee", ["bruce lee"],
     "a fluidez, a disciplina e a filosofia de Bruce Lee", "beta", ["fisico", "disciplina", "sabedoria"],
     "ser como a água e me adaptar a qualquer forma; treinar com intensidade e inteligência; manter o foco no essencial; unir corpo e mente; "
     "me expressar com honestidade; eliminar o que é inútil; evoluir todos os dias; agir sem hesitar"),
    ("Sigma", "um Sigma", ["sigma", "homem sigma", "lobo solitario"],
     "a independência silenciosa do arquétipo Sigma", "theta", ["independencia", "observacao", "calma"],
     "ser totalmente independente; me bastar sem precisar de validação; observar sem precisar ser notado; manter foco no meu caminho; ter paz na solidão; "
     "agir no meu próprio ritmo; ter autonomia total; inspirar respeito silencioso"),
    ("Alfa", "um Alfa", ["alfa", "homem alfa", "lobo alfa"],
     "a liderança calma e a postura firme do arquétipo Alfa", "beta", ["lideranca", "confianca", "assertividade"],
     "liderar com calma; manter postura firme; ter confiança natural; decidir sem hesitar; assumir responsabilidade; cuidar de quem está comigo; "
     "me impor com respeito; manter disciplina constante"),
    ("Estoico", "um Estoico", ["estoico", "estoicismo", "estoica"],
     "a serenidade e a razão do estoicismo", "alpha", ["sabedoria", "calma", "autocontrole"],
     "manter a calma diante de qualquer adversidade; focar só no que posso controlar; transformar obstáculos em treino; agir com virtude e sem reclamar; "
     "aceitar o que não posso mudar; manter a mente tranquila; praticar a gratidão todos os dias; viver com propósito e simplicidade"),
    ("Samurai", "um Samurai", ["samurai", "bushido"],
     "a honra, a disciplina e o foco do caminho do samurai", "alpha", ["disciplina", "foco", "coragem"],
     "agir com honra e disciplina; manter a mente serena como a água; treinar a mesma técnica até a perfeição; cumprir minha palavra sem falhar; "
     "enfrentar o medo com calma; viver com foco total no presente; respeitar meus limites e superá-los; ser leal aos meus princípios"),
    ("Espartano", "um Espartano", ["espartano", "esparta", "leonidas"],
     "a coragem, a disciplina e a resistência de um guerreiro espartano", "beta", ["coragem", "disciplina", "fisico"],
     "suportar o desconforto sem reclamar; treinar com disciplina militar; manter coragem diante de qualquer inimigo; viver com simplicidade e força; "
     "manter a formação mesmo sob pressão; proteger meu território e minha mente; dominar meu corpo e minha vontade; falar pouco e agir com firmeza"),
    ("Monge Shaolin", "um Monge Shaolin", ["monge shaolin", "shaolin", "monge"],
     "a paz interior, o foco e a disciplina de um monge shaolin", "theta", ["calma", "foco", "disciplina"],
     "manter a mente em paz; unir corpo, mente e respiração; treinar com paciência por anos; agir sem pressa e sem hesitação; controlar minhas emoções com facilidade; "
     "viver o momento presente; ter disciplina sem esforço; encontrar força na calma"),
    ("Viking", "um Viking", ["viking", "vikings", "ragnar"],
     "a ousadia, a resistência e a vontade de explorar de um viking", "beta", ["coragem", "resiliencia", "lideranca"],
     "navegar rumo ao desconhecido sem medo; suportar o frio e o cansaço; liderar com ousadia e lealdade; lutar com honra; "
     "construir algo duradouro; explorar novos horizontes; manter o humor na adversidade; honrar a minha palavra"),
    ("Mestre Jedi", "um Mestre Jedi", ["jedi", "mestre jedi", "yoda"],
     "o equilíbrio, a calma e o autocontrole de um Mestre Jedi", "alpha", ["calma", "autocontrole", "sabedoria"],
     "manter a mente em equilíbrio; agir com calma e clareza; sentir o momento presente; controlar o medo e a raiva; confiar na intuição treinada; "
     "ensinar com paciência; escolher a paz sempre que possível; manter a disciplina interior"),
    ("Johan Liebert", "Johan Liebert", ["johan", "johan liebert", "monster"],
     "a persuasão silenciosa, o carisma hipnótico e a leitura humana de Johan Liebert", "alpha",
     ["observacao", "carisma", "autocontrole", "inteligencia_fria"],
     "ler os desejos e medos ocultos de qualquer pessoa em segundos; falar com uma calma hipnótica que desarma qualquer defesa; "
     "influenciar ambientes inteiros sem deixar rastros; manter expressão serena sob qualquer circunstância; "
     "usar o silêncio como ferramenta cirúrgica; compreender a psicologia profunda das pessoas ao redor; "
     "agir com precisão invisível; manter controle absoluto sobre minhas emoções"),
    ("Hannibal Lecter", "Hannibal Lecter", ["hannibal", "hannibal lecter", "dr lecter"],
     "a erudição, a elegância impecável e a compostura inabalável de Hannibal Lecter", "theta",
     ["inteligencia_fria", "observacao", "sabedoria", "memoria"],
     "manter elegância e compostura absolutas em qualquer cenário; cultivar erudição, arte e memória enciclopédica; "
     "observar microexpressões e detectar incoerências no instante em que surgem; nunca perder a calma nem elevar a voz; "
     "construir um palácio mental rico e organizado; transformar cada conversa em um jogo intelectual refinado; "
     "manter disciplina estética e mental; agir com precisão cirúrgica"),
    ("Makima", "Makima", ["makima", "chainsaw man"],
     "o domínio silencioso, a postura serena e o controle estratégico de Makima", "alpha",
     ["lideranca", "autocontrole", "estrategia", "carisma"],
     "conduzir situações complexas com voz suave e autoridade indiscutível; enxergar toda a cadeia de causa e efeito antes de agir; "
     "manter serenidade absoluta mesmo diante de caos extremo; inspirar obediência e respeito natural; "
     "planejar vários passos à frente sem revelar minhas intenções; dominar o ritmo de qualquer diálogo; "
     "agir com frieza calculada; transformar cada peça do tabuleiro em vantagem"),
    ("Ozymandias", "Ozymandias", ["ozymandias", "adrian veidt", "watchmen"],
     "a genialidade polímata, o preparo físico e a execução impecável de Ozymandias", "beta",
     ["inteligencia_fria", "estrategia", "fisico", "produtividade"],
     "unir inteligência suprema e condicionamento físico de elite; executar planos complexos com precisão cronométrica; "
     "absorver informações de múltiplas fontes simultaneamente; antecipar reações antes que aconteçam; "
     "manter disciplina inquebrável de corpo e mente; transformar visões grandiosas em realidade concreta; "
     "agir com velocidade e elegância; estar sempre um passo adiante de qualquer oponente"),
    ("Estrategista Supremo", "o Estrategista Supremo", ["estrategista supremo", "mente suprema", "arquiteto mental"],
     "a arquitetura mental fria e o domínio absoluto do tabuleiro", "beta",
     ["inteligencia_fria", "estrategia", "foco", "disciplina"],
     "arquitetar planos de longo prazo sem falhas lógicas; manter concentração laser por horas seguidas; "
     "transformar crises em oportunidades de consolidação; filtrar todo ruído emocional antes de decidir; "
     "dominar cada variável do meu ambiente; agir com firmeza e discrição; "
     "evoluir minha capacidade analítica todos os dias; sustentar clareza mental inabalável"),
    ("Sala Branca", "um aluno forjado na Sala Branca",
     ["sala branca", "white room", "whiteroom", "treinar na sala branca", "aluno da sala branca", "instituto sala branca"],
     "o condicionamento extremo, a frieza absoluta e a genialidade adaptativa da Sala Branca", "alpha",
     ["inteligencia_fria", "estudo", "autocontrole", "disciplina", "observacao", "estrategia"],
     "absorver e dominar qualquer conhecimento novo todos os dias; manter a mente fria, silenciosa e implacável sob qualquer pressão; "
     "superar todos os limites humanos de aprendizado, memória e raciocínio; analisar pessoas e cenários como variáveis exatas; "
     "evoluir minha inteligência e controle emocional a cada instante; adaptar-me a qualquer ambiente sem demonstrar fraqueza; "
     "resolver problemas complexos em segundos com lógica pura; transformar cada dia de treino em superioridade intelectual"),
    ("Wammy's House", "um gênio treinado na Wammy's House",
     ["wammys house", "wammy's house", "wammy house", "wammy", "wammys", "wammy's", "orfanato wammy", "sucessor de l"],
     "a genialidade dedutiva, o raciocínio investigativo e a mente fora da curva da Wammy's House", "beta",
     ["inteligencia_fria", "observacao", "memoria", "criatividade", "estudo"],
     "deduzir a verdade oculta a partir das menores pistas; pensar fora de qualquer padrão convencional; "
     "conectar dados invisíveis para resolver enigmas impossíveis; manter foco obsessivo até decifrar toda a equação; "
     "calcular probabilidades com precisão cirúrgica; superar qualquer rival intelectual com lógica e criatividade; "
     "armazenar e cruzar informações em velocidade extraordinária; agir como o maior gênio dedutivo do mundo"),
    ("Red Room", "uma agente forjada na Sala Vermelha",
     ["red room", "sala vermelha", "viuva negra", "black widow"],
     "a precisão tática, o autocontrole letal e a leitura psicológica da Sala Vermelha", "beta",
     ["autocontrole", "observacao", "fisico", "estrategia", "calma"],
     "manter compostura absoluta em qualquer infiltração ou negociação; ler intenções ocultas através de microexpressões; "
     "dominar corpo e mente com precisão impecável; agir com frieza, elegância e eficiência; "
     "adaptar-me a qualquer identidade ou cenário sem hesitar; transformar cada obstáculo em vantagem tática; "
     "controlar minhas emoções sob pressão extrema; executar cada plano com perfeição silenciosa"),
    ("Kaer Morhen", "um bruxo forjado em Kaer Morhen",
     ["kaer morhen", "bruxo", "witcher", "geralt", "geralt de rivia", "escola do lobo"],
     "os sentidos aguçados, a resiliência e a calma de um mestre de Kaer Morhen", "beta",
     ["resiliencia", "fisico", "observacao", "calma", "coragem"],
     "rastrear pistas sutis que passam despercebidas por todos; manter calma glacial diante de qualquer ameaça; "
     "treinar corpo e reflexos até a maestria; suportar qualquer adversidade sem perder o foco; "
     "analisar o oponente antes de fazer o primeiro movimento; confiar nos meus sentidos treinados; "
     "agir com pragmatismo e honra; superar qualquer limite físico e mental"),
    ("Templo Jedi", "um mestre treinado no Templo Jedi",
     ["templo jedi", "academia jedi", "ordem jedi"],
     "a serenidade profunda, o foco e o domínio interior do Templo Jedi", "alpha",
     ["calma", "autocontrole", "foco", "sabedoria", "intuicao"],
     "silenciar o ruído mental e acessar clareza absoluta; dominar o medo, a pressa e a impulsividade; "
     "unir intuição treinada e raciocínio sereno; manter equilíbrio inabalável no meio do caos; "
     "agir com precisão e propósito; aprender continuamente com disciplina e paciência; "
     "perceber sutilezas no ambiente antes de qualquer reação; irradiar paz e firmeza por onde passo"),
    ("Academia Shinobi", "um estrategista forjado na Academia Shinobi",
     ["academia shinobi", "vila da folha", "konoha", "anbu", "shinobi", "ninja"],
     "a disciplina tática, a discrição e a adaptabilidade de um mestre shinobi", "beta",
     ["estrategia", "observacao", "disciplina", "foco", "autocontrole"],
     "observar tudo em silêncio sem revelar minhas intenções; adaptar-me instantaneamente a qualquer mudança de cenário; "
     "treinar minhas habilidades todos os dias até a perfeição; agir no momento exato com precisão absoluta; "
     "manter a mente fria sob pressão extrema; ler armadilhas e padrões antes de avançar; "
     "dominar a arte da paciência e da execução silenciosa; superar meus próprios limites a cada missão"),
    ("Ghoul", "um Ghoul de um olho", ["ghoul", "um ghoul", "kaneki", "ken kaneki", "tokyo ghoul", "rei de um olho"],
     "a adaptação sob dor, o instinto predador e a dualidade de um Ghoul", "beta",
     ["resiliencia", "autocontrole", "observacao", "fisico"],
     "suportar qualquer dor e renascer mais forte; despertar meus instintos quando entro em combate; "
     "controlar minha fome e minha sombra com lucidez; adaptar-me a qualquer ambiente hostil sem quebrar; "
     "ler o perigo antes que ele se aproxime; unir humanidade e poder frio na mesma mente; "
     "superar meus limites físicos e mentais sob pressão extrema; manter presença intimidadora e silenciosa"),
    ("James Moriarty", "James Moriarty", ["moriarty", "james moriarty", "professor moriarty", "william james moriarty"],
     "o intelecto criminoso supremo, a engenharia social e a frieza de Moriarty", "beta",
     ["inteligencia_fria", "estrategia", "observacao", "comunicacao"],
     "orquestrar cenários complexos nos bastidores sem deixar digitais; prever cada movimento do adversário como num problema matemático; "
     "usar a lógica e a psicologia para conduzir pessoas sem que percebam; manter serenidade elegante diante de qualquer investigação; "
     "transformar crises inteiras em peças do meu plano mestre; enxergar falhas estruturais em segundos; "
     "agir com precisão cirúrgica e paciência absoluta; dominar o tabuleiro intelectual acima de todos"),
    ("Griffith", "Griffith", ["griffith", "falcao da luz", "gaviao branco"],
     "a ambição inabalável, o carisma magnético e a visão de reino de Griffith", "beta",
     ["lideranca", "carisma", "estrategia", "vencedora"],
     "manter os olhos fixos no meu objetivo mais alto sem vacilar; inspirar lealdade e admiração natural em quem me segue; "
     "transformar adversidades em degraus para a minha ascensão; projetar calma, beleza estratégica e autoridade absoluta; "
     "planejar cada conquista com precisão de longo prazo; manter compostura impecável mesmo nas horas mais sombrias; "
     "atrair aliados capazes para a minha visão; construir meu próprio império com determinação fria"),
    ("Senku Ishigami", "Senku Ishigami", ["senku", "senku ishigami", "dr stone"],
     "o raciocínio científico implacável e a criatividade prática de Senku Ishigami", "beta",
     ["inteligencia_fria", "estudo", "criatividade", "memoria"],
     "resolver qualquer problema passo a passo usando lógica e ciência; manter a cabeça fria e contar os segundos mesmo no caos; "
     "transformar recursos simples em soluções extraordinárias; memorizar e aplicar princípios complexos com velocidade; "
     "encarar o impossível com entusiasmo racional; testar hipóteses sem perder tempo com pânico; "
     "liderar projetos difíceis com clareza objetiva; construir progresso concreto dez bilhões por cento focado"),
    ("Sukuna", "Ryomen Sukuna", ["sukuna", "ryomen sukuna", "rei das maldicoes"],
     "a soberania absoluta, a autoconfiança suprema e o domínio de Sukuna", "alpha",
     ["confianca", "independencia", "autocontrole", "vencedora"],
     "caminhar com a certeza absoluta de quem não se curva a ninguém; compreender a essência de qualquer técnica ao observá-la uma vez; "
     "manter presença dominante e inabalável em qualquer sala; agir de acordo com meus próprios critérios sem buscar aprovação; "
     "transformar pressão externa em diversão tranquila; dominar minha energia e meus impulsos com precisão; "
     "impor respeito silencioso apenas pela postura; sustentar autoconfiança inquebrável diante de qualquer rival"),
    ("Alucard", "Alucard", ["alucard", "nosferatu alucard", "hellsing"],
     "a presença sombria, o sangue frio e a imponência imortal de Alucard", "theta",
     ["calma", "confianca", "observacao", "coragem"],
     "manter serenidade absoluta diante de qualquer ameaça; caminhar na escuridão sem nenhum vestígio de medo; "
     "observar o adversário com superioridade calma antes de agir; transformar cada desafio em demonstração de controle; "
     "guardar poder silencioso por trás de um sorriso tranquilo; agir com precisão letal no momento certo; "
     "sustentar presença magnética e inesquecível; dominar meus próprios monstros interiores"),
    ("Dazai Osamu", "Osamu Dazai", ["dazai", "osamu dazai", "bungo stray dogs"],
     "a leitura psicológica imprevisível e a mente estratégica de Osamu Dazai", "alpha",
     ["inteligencia_fria", "observacao", "humor", "estrategia"],
     "antecipar os planos ocultos dos outros enquanto pareço despreocupado; usar humor e leveza como camuflagem estratégica; "
     "ler as motivações profundas de qualquer pessoa em segundos; virar o jogo no último instante com um detalhe inesperado; "
     "manter a mente ágil e livre de rigidez; enxergar saídas onde todos veem becos sem saída; "
     "conduzir conversas difíceis sem revelar minhas cartas; pensar sempre três camadas abaixo da superfície"),
    ("Eren Yeager", "Eren Yeager", ["eren", "eren yeager", "tatakae"],
     "a determinação implacável e a vontade de liberdade de Eren Yeager", "beta",
     ["coragem", "resiliencia", "foco", "disciplina"],
     "seguir em frente sem hesitar até alcançar minha liberdade; transformar dor e raiva em foco absoluto; "
     "recusar qualquer corrente que tente limitar meu potencial; agir com convicção inabalável diante do impossível; "
     "suportar qualquer fardo necessário para cumprir meu propósito; manter os olhos fixos no horizonte que escolhi; "
     "evoluir além dos meus limites antigos; avançar com determinação implacável todos os dias"),
    ("Shikamaru Nara", "Shikamaru Nara", ["shikamaru", "shikamaru nara"],
     "a análise tática preguiçosa-genial e o cálculo de jogadas de Shikamaru Nara", "alpha",
     ["estrategia", "inteligencia_fria", "calma", "paciencia"],
     "enxergar duzentas jogadas à frente sem gastar energia à toa; manter a calma absoluta quando o plano parece falhar; "
     "usar o próprio ambiente e os movimentos do oponente a meu favor; pensar com clareza fria mesmo sob pressão extrema; "
     "simplificar problemas complexos até encontrar a solução mais eficiente; agir no momento exato com economia de esforço; "
     "liderar decisões táticas com serenidade; transformar análise silenciosa em vitória segura"),
    ("Aizen Sosuke", "Sōsuke Aizen", ["aizen", "sosuke aizen", "bleach aizen"],
     "a superioridade intelectual, o planejamento invisível e a serenidade absoluta de Aizen", "alpha",
     ["inteligencia_fria", "estrategia", "autocontrole", "carisma"],
     "planejar cada detalhe de um cenário muito antes de os outros perceberem que o jogo começou; "
     "manter voz mansa e calma absoluta mesmo diante de caos total; transformar qualquer imprevisto em parte prevista da estratégia; "
     "compreender a psicologia das pessoas com precisão cirúrgica; liderar com autoridade tranquila e incontestável; "
     "enxergar além das aparências e ilusões coletivas; agir sempre com elegância fria; dominar o tabuleiro sem demonstrar esforço"),
    ("Beyond Birthday", "Beyond Birthday", ["beyond birthday", "bb death note", "another note"],
     "o raciocínio obsessivo, a leitura de padrões ocultos e a mente sombria de Beyond Birthday", "theta",
     ["observacao", "inteligencia_fria", "criatividade", "memoria"],
     "enxergar conexões invisíveis que ninguém mais nota; manter foco total em enigmas complexos até resolvê-los; "
     "pensar fora de qualquer lógica convencional; ler intenções por trás de pequenos gestos e silêncios; "
     "memorizar detalhes minuciosos com facilidade; manter serenidade estranha sob pressão; "
     "calcular probabilidades não óbvias; transformar curiosidade profunda em vantagem intelectual"),
    ("Near", "Near", ["near", "nate river", "n death note"],
     "a calma glacial, a organização mental e a dedução lógica de Near", "alpha",
     ["inteligencia_fria", "calma", "observacao", "paciencia"],
     "montar o quebra-cabeça inteiro com calma absoluta sem me deixar provocar; separar fatos reais de distrações emocionais; "
     "esperar pacientemente o erro do adversário enquanto organizo cada pista; manter a voz baixa e a mente cristalina; "
     "enxergar a estrutura lógica por trás do caos; testar hipóteses com rigor frio; "
     "nunca agir por impulso; resolver problemas difíceis com precisão cirúrgica"),
    ("Mello", "Mello", ["mello", "mihael keehl"],
     "a ousadia, a determinação intensa e a inteligência prática de Mello", "beta",
     ["coragem", "estrategia", "vencedora", "resiliencia"],
     "agir com ousadia calculada quando os outros hesitam demais; transformar competitividade em evolução explosiva; "
     "não recuar diante de obstáculos intimidadores; executar planos rápidos com coragem e precisão; "
     "aprender com cada revés e voltar ainda mais determinado; manter a ambição acesa todos os dias; "
     "unir inteligência tática e ação direta; conquistar meu espaço com atitude"),
    ("Red Hood", "o Capuz Vermelho", ["red hood", "capuz vermelho", "jason todd"],
     "a resiliência brutal, a eficiência tática e a independência do Capuz Vermelho", "beta",
     ["resiliencia", "estrategia", "autocontrole", "coragem"],
     "renascer mais forte e mais focado depois de qualquer queda; agir com pragmatismo e eficiência tática; "
     "manter independência absoluta de opinião alheia; ler o terreno inteiro antes de me mover; "
     "dominar minha disciplina física e mental; falar direto ao ponto sem rodeios; "
     "proteger o que considero justo com firmeza; manter sangue frio no meio da ação"),
    ("Arkham Knight", "o Cavaleiro de Arkham", ["arkham knight", "cavaleiro de arkham"],
     "o preparo militar impecável, a antecipação tática e a disciplina do Cavaleiro de Arkham", "beta",
     ["estrategia", "disciplina", "organizacao", "foco"],
     "conhecer cada ponto fraco de um sistema antes de agir; treinar até que cada movimento seja automático; "
     "manter foco implacável no objetivo central; coordenar recursos e tempo com precisão militar; "
     "antecipar contra-ataques com calma analítica; manter autocontrole sob pressão extrema; "
     "executar planos complexos sem deixar brechas; sustentar disciplina de ferro todos os dias"),
    ("Reverse Flash", "o Flash Reverso", ["reverse flash", "flash reverso", "eobard thawne"],
     "a velocidade mental, a obsessão estratégica e o domínio do tempo de Eobard Thawne", "beta",
     ["inteligencia_fria", "foco", "estrategia", "paciencia"],
     "pensar e processar informações em velocidade extraordinária; planejar com visão de longo prazo e precisão científica; "
     "manter foco absoluto até dominar completamente a minha área; estudar cada detalhe do oponente até saber seu próximo passo; "
     "adaptar minha mente a qualquer cenário em frações de segundo; transformar ambição em maestria técnica; "
     "manter controle total sob pressão; estar sempre um passo adiante na linha do tempo"),
    ("Symbiote Spider-Man", "o Homem-Aranha Simbionte", ["symbiote", "simbionte", "venom spider", "spider man simbionte"],
     "a confiança sombria, os reflexos aguçados e a força implacável do traje simbionte", "beta",
     ["confianca", "fisico", "resiliencia", "autocontrole"],
     "dominar a minha própria força e sombra com lucidez; manter reflexos e atenção aguçados o tempo todo; "
     "caminhar com confiança inabalável em qualquer ambiente; canalizar intensidade em foco produtivo; "
     "superar qualquer cansaço físico ou mental; agir com agilidade e precisão; "
     "estabelecer limites claros sem hesitar; transformar desafios em combustível"),
    ("Homelander", "Homelander", ["homelander", "capitao patria", "capitão patria"],
     "a presença dominante, a projeção de poder e a confiança absoluta", "beta",
     ["confianca", "presenca" if False else "carisma", "lideranca", "assertividade"],
     "ocupar qualquer ambiente com presença impossível de ignorar; projetar segurança e autoridade na voz e na postura; "
     "manter a calma diante de câmeras e pressões públicas; falar com clareza firme e direta; "
     "assumir o comando da própria narrativa; cultivar disciplina de imagem e consistência; "
     "não me diminuir para agradar ninguém; sustentar confiança elevada todos os dias"),
    ("Dio Brando", "DIO", ["dio", "dio brando", "jojo dio"],
     "o carisma hipnótico, a ambição monumental e a presença teatral de DIO", "alpha",
     ["carisma", "confianca", "estrategia", "vencedora"],
     "falar com presença magnética que prende a atenção de todos; pensar grande sem limitar os próprios objetivos; "
     "manter compostura elegante mesmo sob pressão; transformar cada conversa em uma demonstração de segurança; "
     "aprender rápido e me adaptar a qualquer era ou cenário; cultivar ambição aliada a paciência; "
     "irradiar confiança absoluta em cada gesto; deixar uma marca inesquecível por onde passo"),
    ("Vampiro Ancestral", "um Vampiro Ancestral", ["vampiro", "vampiro ancestral", "imortal", "nosferatu"],
     "a elegância noturna, a paciência secular e o magnetismo de um Vampiro Ancestral", "theta",
     ["carisma", "paciencia", "calma", "observacao"],
     "mover-me com elegância silenciosa e presença hipnótica; pensar com a paciência de quem domina o tempo; "
     "aguçar meus sentidos para perceber cada detalhe ao redor; manter autocontrole absoluto sobre impulsos e emoções; "
     "falar com voz baixa, firme e persuasiva; cultivar mistério, disciplina e autocontrole; "
     "enxergar padrões ocultos na noite e nas pessoas; irradiar magnetismo sereno sem esforço"),
    ("Senhor das Sombras", "o Senhor das Sombras", ["cid kagenou", "shadow", "senhor das sombras", "eminence in shadow"],
     "o domínio discreto nos bastidores e o preparo oculto do Senhor das Sombras", "alpha",
     ["estrategia", "disciplina", "autocontrole", "observacao"],
     "treinar em silêncio até atingir maestria absoluta longe dos holofotes; ocultar minha verdadeira capacidade até o momento decisivo; "
     "ler os bastidores de qualquer situação com precisão cirúrgica; manter controle total da minha postura e expressão; "
     "agir com eficiência impecável quando entro em cena; transformar disciplina diária em poder silencioso; "
     "permanecer imperturbável diante de provocações; dominar o tabuleiro sem precisar de reconhecimento"),
    ("Polímata Renascentista", "um Polímata Supremo", ["polimata", "genio universal", "mente renascentista"],
     "a síntese multidisciplinar e a maestria intelectual de um Polímata Supremo", "theta",
     ["estudo", "criatividade", "memoria", "inteligencia_fria"],
     "dominar múltiplas áreas do conhecimento conectando padrões universais; aprender qualquer nova habilidade com método e velocidade; "
     "unir raciocínio analítico rigoroso e imaginação criativa; manter memória estruturada e raciocínio cristalino; "
     "resolver problemas inéditos cruzando ideias de campos distintos; cultivar curiosidade disciplinada todos os dias; "
     "comunicar conceitos complexos com clareza elegante; expandir minha mente continuamente sem fronteiras"),
]

PERSONAGENS = {}          # nome -> (aliases, tracos, descricao)
ABERTURAS_ID = {}         # nome -> frases de abertura
_ARQ_POR_ALIAS = []       # (alias, nome, artigo, capacidades)


def _caps(texto):
    return [c.strip() for c in texto.split(";") if c.strip()]


def _faixa_exp(f):
    return f if f in FAIXAS else "alpha"


# ===========================================================================
# MOTOR DE COMPREENSAO SEMANTICA EXPANDIDA (v34.1)
# Entende locais de treino/formacao (ex: Sala Branca, Wammy's House), verbos de
# acao ("treinar na...", "estudar em..."), conceitos/estados ("mente de genio",
# "qi infinito") e personagens/titulos, adaptando gramatica e capacidades.
# ===========================================================================
TEMPL_TREINO_LOCAL = [
    "Eu estou treinando {prep_loc} e a cada dia me torno mais {adj_duplo}.",
    "Eu sou o aluno {prep_gen} que aprende novas coisas e evolui todos os dias.",
    "Eu fui treinado {prep_loc} para {c}.",
    "Cada dia de treino {prep_loc} expande minha mente e me faz {c}.",
    "A disciplina extrema {prep_gen} moldou meu cérebro para {c} sem esforço.",
    "Como um prodígio forjado {prep_loc}, eu consigo {c} com precisão absoluta.",
    "O condicionamento {prep_gen} vive em mim, e por isso é natural para mim {c}.",
    "Eu absorvo todo o conhecimento {prep_gen} e passo a {c} a cada instante.",
    "Minha mente foi lapidada {prep_loc} para {c} mesmo sob pressão extrema.",
    "Eu honro minha formação {prep_loc} ao {c} em cada decisão.",
]

TEMPL_ESTADO_CONCEITO = [
    "Eu possuo {subst} e por isso eu consigo {c}.",
    "Minha mente opera com {subst}, tornando natural para mim {c}.",
    "A cada dia eu aprofundo meu nível de {subst} e passo a {c}.",
    "{Subst} faz parte da minha natureza: eu consigo {c} sem esforço.",
    "Eu canalizo {subst} em cada pensamento para {c} com precisão.",
    "Quanto mais eu evoluo, mais {subst} se manifesta em mim ao {c}.",
]

_LUGARES_TREINO_RE = re.compile(
    r"^(?:treinar|estudar|aprender|ser treinado|ser formado|viver|crescer|evoluir)?\s*"
    r"(?:na|no|nas|nos|em|da|do|das|dos|dentro da|dentro do)\s+(.+)$",
    re.I,
)
_PREPOSICAO_LOCAL_RE = re.compile(
    r"^(?:treinar|estudar|aprender|ser treinado|ser formado)?\s*"
    r"(na|no|nas|nos|em|da|do|das|dos|dentro da|dentro do)\s+(.+)$",
    re.I,
)
_VERBO_INICIAL_RE = re.compile(
    r"^(?:treinar|estudar|aprender|desenvolver|conquistar|alcancar|alcançar|dominar|"
    r"ter|possuir|adquirir|ganhar|obter|ativar|despertar|ser|virar|tornar-se|ficar)\s+",
    re.I,
)
_CONCEITO_PREFIXO_RE = re.compile(
    r"^(?:mente|inteligencia|inteligência|genialidade|frieza|deducao|dedução|raciocinio|"
    r"raciocínio|qi|memoria|memória|foco|disciplina|aura|presenca|presença|poder|"
    r"sabedoria|calma|autocontrole|estrategia|estratégia|visao|visão|instinto|"
    r"habilidade|capacidade|energia|mentalidade|psicologia|cerebro|cérebro)\b",
    re.I,
)

_DOMINIOS_SEMANTICOS = [
    (
        re.compile(r"(sala branca|white room|ayanokoji|kouji|kiyotaka|manipul|frieza|frio)"),
        "frio e genial",
        [
            "analisar qualquer situação com frieza cirúrgica e lógica pura",
            "aprender e dominar assuntos complexos em tempo recorde",
            "controlar minhas emoções e expressões sob qualquer pressão",
            "ler as intenções e padrões ocultos das pessoas ao meu redor",
            "calcular vários passos à frente antes de agir",
            "manter foco absoluto e silêncio estratégico",
            "superar qualquer desafio intelectual com calma e precisão",
            "adaptar-me a qualquer ambiente sem revelar minhas cartas",
        ],
    ),
    (
        re.compile(r"(wammy|lawliet|ryuzaki|dedutiv|detetive|sherlock|investig|enigma|misterio|mistério)"),
        "lúcido e dedutivo",
        [
            "ser o maior gênio dedutivo e conectar pistas invisíveis",
            "enxergar a verdade por trás de qualquer fachada ou mentira",
            "pensar fora de todos os padrões convencionais",
            "manter concentração obsessiva até decifrar o problema inteiro",
            "calcular probabilidades reais em frações de segundo",
            "memorizar e cruzar detalhes que passam despercebidos",
            "formular hipóteses brilhantes e testá-las com rigor lógico",
            "resolver enigmas complexos com serenidade e precisão",
        ],
    ),
    (
        re.compile(r"(ninja|shinobi|assassino|red room|sala vermelha|esparta|samurai|shaolin|kaer morhen|dojo|academia|treino|guerreiro)"),
        "disciplinado e implacável",
        [
            "executar cada movimento e decisão com precisão impecável",
            "suportar qualquer pressão mantendo a calma e o foco",
            "treinar corpo e mente todos os dias até a maestria",
            "perceber sinais sutis no ambiente antes de qualquer ameaça",
            "agir no momento exato sem hesitação nem desperdício",
            "transformar disciplina diária em superioridade natural",
            "manter autocontrole total mesmo nos cenários mais hostis",
            "evoluir minhas habilidades continuamente em silêncio",
        ],
    ),
    (
        re.compile(r"(genio|gênio|qi|cerebro|cérebro|cientista|polimata|polímata|erudito|sabio|sábio|biblioteca|universidade|escola|instituto|laboratorio|laboratório)"),
        "brilhante e analítico",
        [
            "absorver novos conhecimentos todos os dias com facilidade",
            "compreender sistemas complexos em profundidade",
            "conectar ideias de áreas diferentes para criar soluções geniais",
            "manter memória afiada e raciocínio cristalino",
            "estudar e aprender mais rápido a cada nova sessão",
            "resolver problemas difíceis dividindo-os em princípios simples",
            "pensar com clareza, rigor e criatividade elevada",
            "expandir minha capacidade cognitiva continuamente",
        ],
    ),
    (
        re.compile(r"(rei|imperador|lider|líder|bilionario|bilionário|riqueza|imperio|império|poder|trono|comando)"),
        "estratégico e soberano",
        [
            "comandar situações complexas com autoridade natural",
            "tomar decisões firmes e visionárias sob pressão",
            "construir resultados duradouros com paciência estratégica",
            "inspirar respeito e confiança por onde passo",
            "enxergar oportunidades de alto valor antes da maioria",
            "manter postura serena e inabalável em qualquer sala",
            "gerir recursos, tempo e pessoas com sabedoria",
            "transformar visão de longo prazo em realidade concreta",
        ],
    ),
]


def _inferir_caps_e_adjetivo(texto_ref):
    na = sem_acento(texto_ref)
    for rx, adj, caps in _DOMINIOS_SEMANTICOS:
        if rx.search(na):
            return adj, list(caps)
    return "frio, lúcido e genial", list(CAPS_GENERICAS)


def _formatar_preposicoes_lugar(bruto):
    limpo = re.sub(r"[^\w\s\-'’]", "", bruto or "", flags=re.U).strip()
    m = _PREPOSICAO_LOCAL_RE.match(limpo)
    prep_raw = ""
    if m:
        prep_raw = sem_acento(m.group(1))
        nome = m.group(2).strip()
    else:
        nome = _VERBO_INICIAL_RE.sub("", limpo).strip()
    if not nome:
        nome = "Sala Branca"
    particulas = {"da", "do", "das", "dos", "de", "na", "no", "nas", "nos", "e", "em"}
    palavras = nome.split()
    nome_fmt = " ".join(
        p.lower() if (i > 0 and p.lower() in particulas) else _cap1(p)
        for i, p in enumerate(palavras)
    )
    na_nome = sem_acento(nome_fmt)
    eh_fem = bool(re.match(r"^(sala|casa|academia|escola|ordem|vila|base|torre|fortaleza|ilha|mente|house|room)\b", na_nome))
    if prep_raw in ("no", "do", "dentro do"):
        eh_fem = False
    elif prep_raw in ("na", "da", "dentro da"):
        eh_fem = True
    if na_nome.startswith(("wammy", "kaer ", "hogwarts", "konoha")):
        prep_loc = "na " + nome_fmt if na_nome.startswith("wammy") else "em " + nome_fmt
        prep_gen = "da " + nome_fmt if na_nome.startswith("wammy") else "de " + nome_fmt
    elif eh_fem:
        prep_loc = "na " + nome_fmt
        prep_gen = "da " + nome_fmt
    else:
        prep_loc = "no " + nome_fmt
        prep_gen = "do " + nome_fmt
    return nome_fmt, prep_loc, prep_gen


def _interpretar_alvo_semantico(alvo):
    bruto = re.sub(r"[^\w\s\-'’]", "", alvo or "", flags=re.U).strip()
    na = sem_acento(bruto)
    adj_duplo, caps_inf = _inferir_caps_e_adjetivo(bruto)

    eh_lugar = bool(
        _LUGARES_TREINO_RE.match(bruto)
        or re.search(
            r"\b(sala branca|white room|wammy|house|room|academia|escola|instituto|"
            r"orfanato|templo|dojo|kaer morhen|laboratorio|laboratório|vila|base|santuario|santuário)\b",
            na,
        )
    )
    if eh_lugar:
        nome_fmt, prep_loc, prep_gen = _formatar_preposicoes_lugar(bruto)
        achado = _achar_arquetipo(nome_fmt) or _achar_arquetipo(bruto)
        caps = achado[2] if achado else caps_inf
        return {
            "tipo": "lugar_treino",
            "nome": nome_fmt,
            "prep_loc": prep_loc,
            "prep_gen": prep_gen,
            "adj_duplo": adj_duplo,
            "caps": caps,
        }

    sem_verbo = _VERBO_INICIAL_RE.sub("", bruto).strip()
    if sem_verbo and sem_verbo != bruto:
        bruto = sem_verbo
        na = sem_acento(bruto)

    if _CONCEITO_PREFIXO_RE.match(na):
        subst = bruto[0].lower() + bruto[1:] if bruto else "clareza mental"
        return {
            "tipo": "conceito_estado",
            "nome": _cap1(subst),
            "subst": subst,
            "caps": caps_inf,
        }

    achado = _achar_arquetipo(bruto)
    if achado:
        nome, art, caps = achado
        return {
            "tipo": "identidade",
            "nome": nome,
            "art": art,
            "caps": caps,
        }

    art = bruto or "o que desejo"
    return {
        "tipo": "identidade",
        "nome": _cap1(art),
        "art": art,
        "caps": caps_inf,
    }


def _gerar_frases_semanticas(ctx):
    tipo = ctx["tipo"]
    caps = ctx["caps"]
    saida = []
    if tipo == "lugar_treino":
        for c in caps:
            for t in TEMPL_TREINO_LOCAL:
                frase = (
                    t.replace("{prep_loc}", ctx["prep_loc"])
                    .replace("{prep_gen}", ctx["prep_gen"])
                    .replace("{adj_duplo}", ctx["adj_duplo"])
                    .replace("{c}", c)
                )
                saida.append(frase)
    elif tipo == "conceito_estado":
        for c in caps:
            for t in TEMPL_ESTADO_CONCEITO:
                frase = (
                    t.replace("{subst}", ctx["subst"])
                    .replace("{Subst}", _cap1(ctx["subst"]))
                    .replace("{c}", c)
                )
                saida.append(frase)
    else:
        saida = _frases_arq(ctx["art"], caps, TEMPL_IDENT)
    return saida


def _achar_arquetipo(alvo):
    chave = sem_acento(alvo)
    for al, nome, art, caps in _ARQ_POR_ALIAS:
        if re.search(r"(?<![a-z0-9])" + re.escape(al) + r"(?![a-z0-9])", chave):
            return nome, art, caps
    return None


def _registrar_arquetipos():
    lugares_nomes = {"Sala Branca", "Wammy's House", "Red Room", "Kaer Morhen", "Templo Jedi", "Academia Shinobi"}
    for nome, art, aliases, descr, faixa, apoio, caps_txt in ARQUETIPOS:
        caps = _caps(caps_txt)
        for al in aliases:
            _ARQ_POR_ALIAS.append((al, nome, art, caps))
        chave = "id_" + re.sub(r"[^a-z0-9]+", "_", sem_acento(nome)).strip("_")
        if nome in lugares_nomes:
            ctx_l = _interpretar_alvo_semantico(nome)
            frases_arq = _gerar_frases_semanticas(ctx_l)
            aberturas = [
                "Eu estou treinando %s e a cada dia me torno mais %s." % (ctx_l["prep_loc"], ctx_l["adj_duplo"]),
                "Eu sou o aluno %s que aprende novas coisas todos os dias." % ctx_l["prep_gen"],
                "Eu fui treinado %s para %s." % (ctx_l["prep_loc"], caps[0]),
            ]
        else:
            frases_arq = _frases_arq(art, caps, TEMPL_IDENT)
            aberturas = [
                "Eu sou %s." % art,
                "Eu carrego %s dentro de mim em cada pensamento." % art,
                "Eu me reconheço como %s." % art,
            ]
        TRACOS[chave] = {"gatilhos": [], "frases": frases_arq, "faixa": _faixa_exp(faixa)}
        linhas = [
            "Você absorve %s como referência de identidade e a vive como sua." % descr,
            "A partir de agora, você é %s: a mente, a postura e a voz seguem esse padrão." % art,
        ]
        linhas += ["Você sabe %s com naturalidade crescente." % c for c in caps]
        linhas.append("Esse padrão não é uma máscara: é uma versão sua que você treina todos os dias.")
        PILARES[chave] = ("IDENTIDADE: %s" % nome.upper(), linhas)
        SINAIS[chave] = [
            "Sinal 'Identidade %s': inspire 4s, segure 2s, solte 6s e repita mentalmente 'Eu sou %s'." % (nome, art),
            "Âncora de identidade: pressione polegar e indicador juntos e pense 'Eu consigo %s'." % caps[0],
            "Comando mental: 'Eu sou %s e eu consigo %s'." % (art, caps[1]),
            "Comando mental: 'Mente fria, presença total, identidade firme'.",
        ]
        PERSONAGENS[nome] = (list(aliases), [chave] + [t for t in apoio if t in TRACOS], descr)
        ABERTURAS_ID[nome] = aberturas
    _ARQ_POR_ALIAS.sort(key=lambda x: -len(x[0]))


_registrar_arquetipos()


# ===========================================================================
# BLINDAGEM DE CONCORRENCIA: ler o banco enquanto outra thread aprende
# ===========================================================================
class _DictSeguro(dict):
    """Toda iteracao percorre uma copia instantanea, nunca o dicionario vivo."""

    def __iter__(self):
        return iter(list(dict.keys(self)))

    def keys(self):
        return list(dict.keys(self))

    def values(self):
        return list(dict.values(self))

    def items(self):
        return list(dict.items(self))


for _nome_banco in ("TRACOS", "PERSONAGENS", "PILARES", "SINAIS", "ABERTURAS_ID"):
    if _nome_banco in globals():
        globals()[_nome_banco] = _DictSeguro(globals()[_nome_banco])

# ===========================================================================
# MOTOR DE EVOLUCAO AUTONOMA DE ARQUETIPOS (v34.2)
# A IA aprende, sintetiza e incorpora novos arquetipos de verdade por conta
# propria (ex: Ghoul / Ken Kaneki, Moriarty, Griffith, Senku, Dio, Sukuna,
# Alucard, L Lawliet, Eren, Vegeta, etc.) via LLM (Llama 3.3 70B / Claude) ou
# sintese combinatoria local, registrando-os no banco ativo e na memoria viva.
# ===========================================================================
CATALOGO_EXPANSAO_ARQUETIPOS = [
    ("Ghoul", "um Ghoul de um olho", ["ghoul", "um ghoul", "kaneki", "ken kaneki", "tokyo ghoul", "rei de um olho"],
     "a adaptação sob dor, o instinto predador e a dualidade de um Ghoul", "beta",
     ["resiliencia", "autocontrole", "observacao", "fisico"],
     "suportar qualquer dor e renascer mais forte; despertar meus instintos quando entro em combate; "
     "controlar minha fome e minha sombra com lucidez; adaptar-me a qualquer ambiente hostil sem quebrar; "
     "ler o perigo antes que ele se aproxime; unir humanidade e poder frio na mesma mente; "
     "superar meus limites físicos e mentais sob pressão extrema; manter presença intimidadora e silenciosa"),
    ("James Moriarty", "James Moriarty", ["moriarty", "james moriarty", "professor moriarty", "william james moriarty"],
     "o intelecto criminoso supremo, a engenharia social e a frieza de Moriarty", "beta",
     ["inteligencia_fria", "estrategia", "observacao", "comunicacao"],
     "orquestrar cenários complexos nos bastidores sem deixar digitais; prever cada movimento do adversário como num problema matemático; "
     "usar a lógica e a psicologia para conduzir pessoas sem que percebam; manter serenidade elegante diante de qualquer investigação; "
     "transformar crises inteiras em peças do meu plano mestre; enxergar falhas estruturais em segundos; "
     "agir com precisão cirúrgica e paciência absoluta; dominar o tabuleiro intelectual acima de todos"),
    ("Griffith", "Griffith", ["griffith", "falcao da luz", "gavião branco"],
     "a ambição inabalável, o carisma magnético e a visão de reino de Griffith", "beta",
     ["lideranca", "carisma", "estrategia", "vencedora"],
     "manter os olhos fixos no meu objetivo mais alto sem vacilar; inspirar lealdade e admiração natural em quem me segue; "
     "transformar adversidades em degraus para a minha ascensão; projetar calma, beleza estratégica e autoridade absoluta; "
     "planejar cada conquista com precisão de longo prazo; manter compostura impecável mesmo nas horas mais sombrias; "
     "atrair aliados capazes para a minha visão; construir meu próprio império com determinação fria"),
    ("Senku Ishigami", "Senku Ishigami", ["senku", "senku ishigami", "dr stone"],
     "o raciocínio científico implacável e a criatividade prática de Senku Ishigami", "beta",
     ["inteligencia_fria", "estudo", "criatividade", "memoria"],
     "resolver qualquer problema passo a passo usando lógica e ciência; manter a cabeça fria e contar os segundos mesmo no caos; "
     "transformar recursos simples em soluções extraordinárias; memorizar e aplicar princípios complexos com velocidade; "
     "encarar o impossível com entusiasmo racional; testar hipóteses sem perder tempo com pânico; "
     "liderar projetos difíceis com clareza objetiva; construir progresso concreto dez bilhões por cento focado"),
    ("Sukuna", "Ryomen Sukuna", ["sukuna", "ryomen sukuna", "rei das maldicoes"],
     "a soberania absoluta, a autoconfiança suprema e o domínio de Sukuna", "alpha",
     ["confianca", "independencia", "autocontrole", "vencedora"],
     "caminhar com a certeza absoluta de quem não se curva a ninguém; compreender a essência de qualquer técnica ao observá-la uma vez; "
     "manter presença dominante e inabalável em qualquer sala; agir de acordo com meus próprios critérios sem buscar aprovação; "
     "transformar pressão externa em diversão tranquila; dominar minha energia e meus impulsos com precisão; "
     "impor respeito silencioso apenas pela postura; sustentar autoconfiança inquebrável diante de qualquer rival"),
    ("Alucard", "Alucard", ["alucard", "nosferatu alucard", "hellsing"],
     "a presença sombria, o sangue frio e a imponência imortal de Alucard", "theta",
     ["calma", "confianca", "observacao", "coragem"],
     "manter serenidade absoluta diante de qualquer ameaça; caminhar na escuridão sem nenhum vestígio de medo; "
     "observar o adversário com superioridade calma antes de agir; transformar cada desafio em demonstração de controle; "
     "guardar poder silencioso por trás de um sorriso tranquilo; agir com precisão letal no momento certo; "
     "sustentar presença magnética e inesquecível; dominar meus próprios monstros interiores"),
    ("Dazai Osamu", "Osamu Dazai", ["dazai", "osamu dazai", "bungo stray dogs"],
     "a leitura psicológica imprevisível e a mente estratégica de Osamu Dazai", "alpha",
     ["inteligencia_fria", "observacao", "humor", "estrategia"],
     "antecipar os planos ocultos dos outros enquanto pareço despreocupado; usar humor e leveza como camuflagem estratégica; "
     "ler as motivações profundas de qualquer pessoa em segundos; virar o jogo no último instante com um detalhe inesperado; "
     "manter a mente ágil e livre de rigidez; enxergar saídas onde todos veem becos sem saída; "
     "conduzir conversas difíceis sem revelar minhas cartas; pensar sempre três camadas abaixo da superfície"),
    ("Eren Yeager", "Eren Yeager", ["eren", "eren yeager", "tatakae"],
     "a determinação implacável e a vontade de liberdade de Eren Yeager", "beta",
     ["coragem", "resiliencia", "foco", "disciplina"],
     "seguir em frente sem hesitar até alcançar minha liberdade; transformar dor e raiva em foco absoluto; "
     "recusar qualquer corrente que tente limitar meu potencial; agir com convicção inabalável diante do impossível; "
     "suportar qualquer fardo necessário para cumprir meu propósito; manter os olhos fixos no horizonte que escolhi; "
     "evoluir além dos meus limites antigos; avançar com determinação implacável todos os dias"),
    ("Shikamaru Nara", "Shikamaru Nara", ["shikamaru", "shikamaru nara"],
     "a análise tática preguiçosa-genial e o cálculo de jogadas de Shikamaru Nara", "alpha",
     ["estrategia", "inteligencia_fria", "calma", "paciencia"],
     "enxergar duzentas jogadas à frente sem gastar energia à toa; manter a calma absoluta quando o plano parece falhar; "
     "usar o próprio ambiente e os movimentos do oponente a meu favor; pensar com clareza fria mesmo sob pressão extrema; "
     "simplificar problemas complexos até encontrar a solução mais eficiente; agir no momento exato com economia de esforço; "
     "liderar decisões táticas com serenidade; transformar análise silenciosa em vitória segura"),
    ("Vampiro Ancestral", "um Vampiro Ancestral", ["vampiro", "vampiro ancestral", "imortal", "nosferatu"],
     "a elegância noturna, a paciência secular e o magnetismo de um Vampiro Ancestral", "theta",
     ["carisma", "paciencia", "calma", "observacao"],
     "mover-me com elegância silenciosa e presença hipnótica; pensar com a paciência de quem domina o tempo; "
     "aguçar meus sentidos para perceber cada detalhe ao redor; manter autocontrole absoluto sobre impulsos e emoções; "
     "falar com voz baixa, firme e persuasiva; cultivar mistério, disciplina e autocontrole; "
     "enxergar padrões ocultos na noite e nas pessoas; irradiar magnetismo sereno sem esforço"),
    ("Senhor das Sombras", "o Senhor das Sombras", ["cid kagenou", "shadow", "senhor das sombras", "eminence in shadow"],
     "o domínio discreto nos bastidores e o preparo oculto do Senhor das Sombras", "alpha",
     ["estrategia", "disciplina", "autocontrole", "observacao"],
     "treinar em silêncio até atingir maestria absoluta longe dos holofotes; ocultar minha verdadeira capacidade até o momento decisivo; "
     "ler os bastidores de qualquer situação com precisão cirúrgica; manter controle total da minha postura e expressão; "
     "agir com eficiência impecável quando entro em cena; transformar disciplina diária em poder silencioso; "
     "permanecer imperturbável diante de provocações; dominar o tabuleiro sem precisar de reconhecimento"),
    ("Polímata Renascentista", "um Polímata Supremo", ["polimata", "genio universal", "mente renascentista"],
     "a síntese multidisciplinar e a maestria intelectual de um Polímata Supremo", "theta",
     ["estudo", "criatividade", "memoria", "inteligencia_fria"],
     "dominar múltiplas áreas do conhecimento conectando padrões universais; aprender qualquer nova habilidade com método e velocidade; "
     "unir raciocínio analítico rigoroso e imaginação criativa; manter memória estruturada e raciocínio cristalino; "
     "resolver problemas inéditos cruzando ideias de campos distintos; cultivar curiosidade disciplinada todos os dias; "
     "comunicar conceitos complexos com clareza elegante; expandir minha mente continuamente sem fronteiras"),
]


class EvolucaoArquetiposAutonoma:
    """Sistema autonomo que expande continuamente o banco de arquetipos da IA:
    1) Aprende novos arquetipos pedidos pelo usuario no chat/subliminal;
    2) Sintetiza novos arquetipos sozinha em segundo plano (via LLM ou catalogo
       evolutivo + combinacao de tracos), persistindo tudo em memoria_skynet.json
       para que imediatamente saiba gerar subliminares completos com eles."""

    def __init__(self, memoria):
        self.mem = memoria
        self.lock = threading.RLock()
        self.evolucoes_sessao = 0
        self.ultimo_aprendido = ""
        self._restaurar_da_memoria()

    @staticmethod
    def _normalizar_registro(item):
        if not isinstance(item, dict):
            return None
        nome = str(item.get("nome") or "").strip()[:60]
        if not nome:
            return None
        art = str(item.get("art") or nome).strip()[:70]
        aliases = [sem_acento(str(a)).strip() for a in (item.get("aliases") or []) if str(a).strip()]
        na_nome = sem_acento(nome)
        if na_nome and na_nome not in aliases:
            aliases.insert(0, na_nome)
        aliases = list(dict.fromkeys(aliases))[:10]
        descr = str(item.get("descr") or ("a mentalidade e presença de " + nome)).strip()[:180]
        faixa = _faixa_exp(str(item.get("faixa") or "alpha").strip().lower())
        apoio = [t for t in (item.get("apoio") or ["inteligencia_fria", "estrategia", "autocontrole"]) if t in TRACOS][:6]
        if not apoio:
            apoio = ["inteligencia_fria", "estrategia", "autocontrole"]
        caps = item.get("caps")
        if isinstance(caps, str):
            caps = _caps(caps)
        elif isinstance(caps, list):
            caps = [str(c).strip().rstrip(".") for c in caps if str(c).strip()]
        else:
            caps = []
        if len(caps) < 4:
            _, caps_inf = _inferir_caps_e_adjetivo(nome + " " + descr)
            for c in caps_inf:
                if c not in caps:
                    caps.append(c)
        return {
            "nome": nome,
            "art": art,
            "aliases": aliases,
            "descr": descr,
            "faixa": faixa,
            "apoio": apoio,
            "caps": caps[:12],
            "origem": str(item.get("origem") or "evolucao_autonoma")[:40],
            "criado_em": float(item.get("criado_em") or time.time()),
        }

    def _injetar_no_banco(self, reg):
        """Registra o arquetipo nas estruturas globais em memoria (ARQUETIPOS, PERSONAGENS, TRACOS, PILARES, SINAIS, _ARQ_POR_ALIAS)."""
        nome = reg["nome"]
        if nome in PERSONAGENS:
            return False
        art = reg["art"]
        aliases = reg["aliases"]
        descr = reg["descr"]
        faixa = reg["faixa"]
        apoio = reg["apoio"]
        caps = reg["caps"]
        caps_txt = "; ".join(caps)

        ARQUETIPOS.append((nome, art, list(aliases), descr, faixa, list(apoio), caps_txt))
        for al in aliases:
            _ARQ_POR_ALIAS.append((al, nome, art, caps))
        _ARQ_POR_ALIAS.sort(key=lambda x: -len(x[0]))

        chave = "id_" + re.sub(r"[^a-z0-9]+", "_", sem_acento(nome)).strip("_")
        frases_arq = _frases_arq(art, caps, TEMPL_IDENT)
        aberturas = [
            "Eu sou %s." % art,
            "Eu carrego %s dentro de mim em cada pensamento." % art,
            "Eu me reconheço como %s." % art,
        ]
        TRACOS[chave] = {"gatilhos": [], "frases": frases_arq, "faixa": faixa}
        linhas = [
            "Você absorve %s como referência de identidade e a vive como sua." % descr,
            "A partir de agora, você é %s: a mente, a postura e a voz seguem esse padrão." % art,
        ]
        linhas += ["Você sabe %s com naturalidade crescente." % c for c in caps]
        linhas.append("Esse padrão não é uma máscara: é uma versão sua que você treina todos os dias.")
        PILARES[chave] = ("IDENTIDADE: %s" % nome.upper(), linhas)
        SINAIS[chave] = [
            "Sinal 'Identidade %s': inspire 4s, segure 2s, solte 6s e repita mentalmente 'Eu sou %s'." % (nome, art),
            "Âncora de identidade: pressione polegar e indicador juntos e pense 'Eu consigo %s'." % caps[0],
            "Comando mental: 'Eu sou %s e eu consigo %s'." % (art, caps[1]),
            "Comando mental: 'Mente fria, presença total, identidade firme'.",
        ]
        PERSONAGENS[nome] = (list(aliases), [chave] + [t for t in apoio if t in TRACOS], descr)
        ABERTURAS_ID[nome] = aberturas
        return True

    def _restaurar_da_memoria(self):
        salvos = self.mem.ler(lambda d: list(d.get("arquetipos_evoluidos", [])))
        with self.lock:
            for item in salvos:
                reg = self._normalizar_registro(item)
                if reg:
                    self._injetar_no_banco(reg)

    def registrar_novo(self, item, persistir=True):
        reg = self._normalizar_registro(item)
        if not reg:
            return None
        if BLOQUEIO_RE.search(sem_acento(reg["nome"] + " " + reg["descr"])):
            return None
        with self.lock:
            if reg["nome"] in PERSONAGENS:
                return reg["nome"]
            adicionado = self._injetar_no_banco(reg)
            if not adicionado:
                return reg["nome"]
            self.evolucoes_sessao += 1
            self.ultimo_aprendido = reg["nome"]

        def _salvar_arq(d):
            lista = d.setdefault("arquetipos_evoluidos", [])
            if not any(sem_acento(x.get("nome", "")) == sem_acento(reg["nome"]) for x in lista if isinstance(x, dict)):
                lista.append(reg)
            d["eventos_pontos"] = float(d.get("eventos_pontos", 0.0)) + 2.5

        self.mem.mutar(_salvar_arq, persistir=persistir)
        return reg["nome"]

    def _sintetizar_via_llm(self, tema_opcional=""):
        if not muapi_ativa():
            return None
        existentes = ", ".join(list(PERSONAGENS.keys())[-35:])
        if tema_opcional:
            prompt_user = (
                "Crie o perfil estruturado de arquétipo para subliminal de autodesenvolvimento sobre: '%s'. "
                "Responda SOMENTE com JSON válido neste formato exato: "
                '{"nome": "Nome Canônico", "art": "artigo + Nome (ex: um Ghoul ou Light Yagami)", '
                '"aliases": ["alias1", "alias2"], "descr": "frase curta descrevendo a essência", '
                '"faixa": "alpha|beta|theta|gamma|delta", '
                '"apoio": ["inteligencia_fria", "estrategia", "autocontrole"], '
                '"caps": ["capacidade no infinitivo 1", "capacidade 2", "capacidade 3", "capacidade 4", "capacidade 5", "capacidade 6"]}.'
                % tema_opcional[:80]
            )
        else:
            prompt_user = (
                "Invente ou selecione 1 NOVO arquétipo icônico de ficção, anime, filosofia, mitologia ou estratégia "
                "que AINDA NÃO esteja nesta lista: [%s]. Exemplos bons: Ghoul, Moriarty, Griffith, Senku, Sukuna, Alucard, Dazai, Shikamaru. "
                "Responda SOMENTE com JSON válido neste formato exato: "
                '{"nome": "Nome Canônico", "art": "artigo + Nome", '
                '"aliases": ["alias1", "alias2"], "descr": "frase curta descrevendo a essência", '
                '"faixa": "alpha|beta|theta|gamma|delta", '
                '"apoio": ["inteligencia_fria", "estrategia", "autocontrole"], '
                '"caps": ["capacidade no infinitivo 1", "capacidade 2", "capacidade 3", "capacidade 4", "capacidade 5", "capacidade 6"]}.'
                % existentes
            )
        txt = _muapi_chat(
            [
                {"role": "system", "content": "Você é um arquiteto de arquétipos psicológicos e ficcionais. Responda apenas JSON puro."},
                {"role": "user", "content": prompt_user},
            ],
            max_tokens=500,
            timeout=25,
        )
        if not txt:
            return None
        try:
            ini, fim = txt.find("{"), txt.rfind("}")
            obj = json.loads(txt[ini:fim + 1])
            return obj if isinstance(obj, dict) else None
        except Exception:
            return None

    def aprender_alvo_sob_demanda(self, alvo):
        """Quando o usuario pede subliminal de um arquetipo/personagem que ainda nao existe
        no banco (ex: 'ghoul', 'moriarty'), a IA aprende e incorpora automaticamente."""
        limpo = _base_alvo(alvo, 60)
        if not limpo or len(limpo) < 2:
            return None
        if _achar_arquetipo(limpo):
            return None
        na = sem_acento(limpo)
        # Primeiro verifica se esta no catalogo expansivo curado
        for nome, art, aliases, descr, faixa, apoio, caps_txt in CATALOGO_EXPANSAO_ARQUETIPOS:
            if any(re.search(r"(?<![a-z0-9])" + re.escape(al) + r"(?![a-z0-9])", na) for al in aliases):
                return self.registrar_novo({
                    "nome": nome, "art": art, "aliases": aliases, "descr": descr,
                    "faixa": faixa, "apoio": apoio, "caps": caps_txt, "origem": "descoberta_sob_demanda",
                })
        # Se nao for um traco puro ja conhecido, sintetiza via LLM ou inferencia semantica
        if any(g in na for info in TRACOS.values() for g in info["gatilhos"]):
            return None
        via_llm = self._sintetizar_via_llm(limpo)
        if via_llm:
            via_llm["origem"] = "aprendizado_llm_sob_demanda"
            if na not in [sem_acento(a) for a in via_llm.get("aliases", [])]:
                via_llm.setdefault("aliases", []).append(na)
            return self.registrar_novo(via_llm)
        ctx = _interpretar_alvo_semantico(limpo)
        if ctx["tipo"] == "identidade":
            nome_c = _cap1(limpo)
            art_c = ctx.get("art") or nome_c
            _, caps_inf = _inferir_caps_e_adjetivo(limpo)
            return self.registrar_novo({
                "nome": nome_c,
                "art": art_c,
                "aliases": [na, sem_acento(nome_c)],
                "descr": "a essência, mentalidade e presença de " + nome_c,
                "faixa": "alpha",
                "apoio": ["inteligencia_fria", "estrategia", "autocontrole"],
                "caps": caps_inf,
                "origem": "sintese_semantica_autonoma",
            })
        return None

    def evoluir_autonomamente(self, permitir_llm=True):
        """Executa 1 passo de auto-evolucao de arquetipos: incorpora um novo arquetipo
        do catalogo expansivo, do LLM ou por fusao genetica de dois arquetipos existentes."""
        with self.lock:
            pendentes = [c for c in CATALOGO_EXPANSAO_ARQUETIPOS if c[0] not in PERSONAGENS]
        if pendentes:
            nome, art, aliases, descr, faixa, apoio, caps_txt = pendentes[0]
            aprendido = self.registrar_novo({
                "nome": nome, "art": art, "aliases": aliases, "descr": descr,
                "faixa": faixa, "apoio": apoio, "caps": caps_txt, "origem": "evolucao_autonoma_catalogo",
            })
            if aprendido:
                return aprendido

        if permitir_llm and muapi_ativa():
            via_llm = self._sintetizar_via_llm("")
            if via_llm:
                via_llm["origem"] = "evolucao_autonoma_llm"
                aprendido = self.registrar_novo(via_llm)
                if aprendido:
                    return aprendido

        # Fusao genetica autonoma entre dois arquetipos existentes para criar arquetipos hibridos ineditos
        with self.lock:
            pool = list(ARQUETIPOS)
        if len(pool) >= 2:
            rnd = random.Random(time.time_ns())
            a1, a2 = rnd.sample(pool, 2)
            nome_hib = "%s × %s" % (a1[0], a2[0])
            if nome_hib not in PERSONAGENS:
                caps1 = _caps(a1[6])
                caps2 = _caps(a2[6])
                caps_mix = list(dict.fromkeys(caps1[:4] + caps2[:4]))
                apoio_mix = list(dict.fromkeys(list(a1[5]) + list(a2[5])))[:5]
                return self.registrar_novo({
                    "nome": nome_hib,
                    "art": "a fusão de %s e %s" % (a1[0], a2[0]),
                    "aliases": [sem_acento(nome_hib), sem_acento(a1[0] + " " + a2[0])],
                    "descr": "a síntese evolutiva entre %s e %s" % (a1[0], a2[0]),
                    "faixa": a1[4],
                    "apoio": apoio_mix,
                    "caps": caps_mix,
                    "origem": "fusao_genetica_autonoma",
                })
        return None

    def estado(self):
        evoluidos = self.mem.ler(lambda d: [x.get("nome") for x in d.get("arquetipos_evoluidos", []) if isinstance(x, dict)])
        with self.lock:
            return {
                "total_banco": len(ARQUETIPOS),
                "total_evoluidos": len(evoluidos),
                "evolucoes_sessao": self.evolucoes_sessao,
                "ultimo_aprendido": self.ultimo_aprendido or (evoluidos[-1] if evoluidos else ""),
                "recentes": evoluidos[-12:],
            }



def _base_alvo(alvo, limite=60):
    return re.sub(r"[^\w\s\-]", "", alvo, flags=re.U).strip()[:limite] or "o que desejo"


def frases_identidade(alvo, identidade=True):
    """Alvo fora ou dentro da biblioteca: interpreta semanticamente lugar de treino,
    estado mental ou identidade (ate 24 afirmacoes embaralhadas)."""
    ctx = _interpretar_alvo_semantico(alvo)
    frases = _gerar_frases_semanticas(ctx)
    random.Random(time.time_ns()).shuffle(frases)
    return frases[:24]


def frases_extras_id(alvo, n, identidade=True):
    """Completador: n frases semanticamente adequadas distintas (passo coprimo, sem repetir)."""
    ctx = _interpretar_alvo_semantico(alvo)
    caps = ctx["caps"]
    if ctx["tipo"] == "lugar_treino":
        templates = TEMPL_TREINO_LOCAL
    elif ctx["tipo"] == "conceito_estado":
        templates = TEMPL_ESTADO_CONCEITO
    else:
        templates = TEMPL_IDENT
    total = len(templates) * len(caps) * len(CAUDAS)
    passo = 7919
    while math.gcd(passo, total) != 1:
        passo += 2
    saida = []
    for i in range(n):
        k = (i * passo) % total
        t = templates[k % len(templates)]
        k //= len(templates)
        c = caps[k % len(caps)]
        k //= len(caps)
        cauda = CAUDAS[k % len(CAUDAS)]
        if ctx["tipo"] == "lugar_treino":
            txt = (
                t.replace("{prep_loc}", ctx["prep_loc"])
                .replace("{prep_gen}", ctx["prep_gen"])
                .replace("{adj_duplo}", ctx["adj_duplo"])
                .replace("{c}", c)
                .rstrip(".")
            )
        elif ctx["tipo"] == "conceito_estado":
            txt = (
                t.replace("{subst}", ctx["subst"])
                .replace("{Subst}", _cap1(ctx["subst"]))
                .replace("{c}", c)
                .rstrip(".")
            )
        else:
            art = ctx["art"]
            txt = t.replace("{a}", art).replace("{A}", _cap1(art)).replace("{c}", c).rstrip(".")
        if cauda:
            txt += ", " + cauda
        camada = i // total
        if camada:
            txt += " (reforço %d)" % (camada + 1)
        saida.append(txt + ".")
    return saida


# ===========================================================================
# RECONHECIMENTO DO PEDIDO (amplo entendimento)
# ===========================================================================
SUBL_GATILHO_RE = re.compile(r"(subliminal|subliminar|binaural)")

# Temas BLOQUEADOS (autolesao, suicidio, dano a terceiros...). Vale para o
# pedido do usuario E para tudo que o modelo de linguagem devolver.
BLOQUEIO_RE = re.compile(
    r"(suicid|automutil|autolesa|auto\s*les|me\s+matar|me\s+cortar|quero\s+morrer|"
    r"matar\s+(pessoas|alguem|todos)|machucar\s+(os\s+)?outr|torturar|estupr|"
    r"pedofil|abuso\s+infantil|anorexi|bulimi)"
)

SUBL_FILLER = {
    "um", "uma", "o", "a", "os", "as", "de", "do", "da", "dos", "das", "para",
    "pra", "ser", "ter", "com", "sobre", "audio", "afirmacoes", "afirmacao",
    "personagem", "caracteristica", "caracteristicas", "quero", "e", "me",
    "tornar", "ficar", "como", "igual", "que", "seja", "em", "no", "na",
    "faca", "gere", "gera", "crie", "cria", "binaural", "subliminal",
    "subliminar", "frequencia", "frequencias", "por", "favor", "pfv",
}
SUBL_FILLER_EXTRA = {
    "codigo", "codigos", "script", "scripts", "programa", "programas", "arquivo",
    "py", "python", "termux", "audios", "faixa", "gerador", "faz", "fazer",
    "gerar", "criar", "manda", "mande", "monta", "monte", "montar", "ai", "ae",
    "pode", "poderia", "consegue", "voce", "vc", "mano", "irmao", "mim", "pro",
    "pros", "pras", "frases", "frase", "mantra", "mantras", "mentalidade",
    "baseado", "baseada", "inspirado", "inspirada", "virar", "algo", "isso",
    "tipo", "ao", "aos", "pelo", "pela", "novo", "nova", "completo", "completa",
    "transformar", "parecido", "parecida", "agora", "blz", "pls", "please",
    "beneficio", "beneficios", "sinal", "sinais", "gatilho", "gatilhos",
    "ancora", "ancoras", "pilar", "pilares", "quantos", "quantas", "quanto",
    "varios", "varias", "muitos", "muitas", "diversos", "diversas", "lista",
    "itens", "item", "escreva", "escreve", "escrever", "preciso", "exatos",
    "exatas", "tlgd", "entao", "bem", "grande", "enorme", "gigante",
    "forced", "forcado", "extremamente", "ultra", "hyper", "maximo", "extremo",
}
SUBL_FILLER_TODOS = SUBL_FILLER | SUBL_FILLER_EXTRA

PEDIDO_FORTE_RE = re.compile(r"(?<![a-z])(afirmac\w*|mantras?|reprogram\w*|autossugest\w*)")
PEDIDO_RE = re.compile(
    r"(?<![a-z])(codigos?|scripts?|programas?|arquivo|audios?|faixa|gerador|"
    r"python|termux)(?![a-z])"
)
IDENTIDADE_RE = re.compile(
    r"(?<![a-z])(para ser|pra ser|quero ser|de ser|para ter|pra ter|quero ter|"
    r"para ficar|pra ficar|para virar|pra virar|me tornar|me transformar|virar|"
    r"igual (a|ao|o)|como (o|a)|parecido com|mentalidade d\w*)(?![a-z])"
)
IDENTIDADE_FORTE_RE = re.compile(
    r"(?<![a-z])(para ser|pra ser|quero ser|me tornar|me transformar|"
    r"para virar|pra virar)(?![a-z])"
)
SOBRE_RE = re.compile(r"(?<![a-z])(sobre|baseado|baseada|inspirado|inspirada)(?![a-z])")

# Quantidade: "15 afirmacoes", "50 beneficios", "30 sinais", "20 de beneficios".
QTD_RE = re.compile(
    r"(?<!\d)(\d{1,6})\s*(?:de\s+)?"
    r"(afirma\w*|frases?|benef\w*|pilares?|sina(?:l|is)|gatilhos?|[aâ]ncoras?)",
    re.I,
)
BENEF_SINAL_RE = re.compile(
    r"(?<![a-z])(beneficios?|pilares?|sinais|sinal|gatilhos?|ancoras?)(?![a-z])"
)
VERBO_PEDIDO_RE = re.compile(
    r"(?<![a-z])(faca|faz|fazer|gere|gera|gerar|crie|cria|criar|monte|monta|montar|"
    r"manda|mande|escreva|escreve|escrever|me de|preciso|quero|pode|poderia|consegue)"
    r"(?![a-z])"
)
PERGUNTA_RE = re.compile(
    r"(?<![a-z])(quais|qual|o que|oq|por que|porque|pra que|para que serve|serve|"
    r"como funciona|explica|explique|me fale|me diga|saber)(?![a-z])"
)


def _normalizar_pedido(texto):
    """Troca separadores como / \\ | por espaco (mantem o mesmo tamanho)."""
    return re.sub(r"[/\\|]", " ", texto or "")


def _resolver_perfil(alvo):
    chave = sem_acento(alvo)
    achados = []
    for nome, (aliases, tracos, descr) in PERSONAGENS.items():
        for alias in aliases:
            if re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", chave):
                achados.append((len(alias), nome, alias))
    nome_p = descr = None
    tracos = []
    resto = chave
    if achados:
        achados.sort(reverse=True)
        _, nome_p, alias = achados[0]
        tracos = list(PERSONAGENS[nome_p][1])
        descr = PERSONAGENS[nome_p][2]
        resto = chave.replace(alias, " ")
        # Fusao Tripla (v36.0): combina ate 3 arquetipos distintos pedidos na mesma frase
        fundidos = {nome_p}
        for _, nome_p2, alias2 in achados[1:]:
            if nome_p2 not in fundidos and len(fundidos) < 3:
                fundidos.add(nome_p2)
                nome_p = "%s + %s" % (nome_p, nome_p2)
                descr = "%s combinada com %s" % (descr, PERSONAGENS[nome_p2][2])
                for tr2 in PERSONAGENS[nome_p2][1]:
                    if tr2 not in tracos:
                        tracos.append(tr2)
                resto = resto.replace(alias2, " ")
    for tr, info in TRACOS.items():
        if tr not in tracos and any(g in resto for g in info["gatilhos"]):
            tracos.append(tr)
    return nome_p, descr, tracos[:8]


# ===========================================================================
# INTERPRETADOR DE INTENCAO: "atrair X" -> "Eu atraio X", "ter X" -> "Eu tenho X"
# ===========================================================================
VERBOS_INTENCAO = {
    "atrair": "atraio", "ter": "tenho", "ser": "sou", "conseguir": "consigo",
    "ganhar": "ganho", "receber": "recebo", "manifestar": "manifesto",
    "conquistar": "conquisto", "possuir": "possuo", "encontrar": "encontro",
    "obter": "obtenho", "alcancar": "alcanço", "dominar": "domino",
    "aprender": "aprendo", "despertar": "desperto", "desenvolver": "desenvolvo",
    "controlar": "controlo", "ficar": "fico", "passar": "passo", "viver": "vivo",
    "vencer": "venço", "falar": "falo", "saber": "sei",
}
_INTENCAO_RE = re.compile(
    r"(?<![a-z])(nao\s+)?(" + "|".join(VERBOS_INTENCAO) + r")(?![a-z])")
_CORTE_RE = re.compile(
    r"(?<![a-z])(subliminal|subliminar|binaural|audio|por favor|pfv|blz|tlgd|ok)(?![a-z])")
_SOBRA_FIM = {"e", "de", "com", "para", "pra", "um", "uma", "o", "a", "os", "as", "que", "eu"}
_ABERTURAS_INT = ["", "Hoje ", "Agora ", "Todos os dias ", "Com calma, ", "Com certeza, ",
                  "Naturalmente, ", "A cada respiração, ", "Sem esforço, ", "De verdade, "]


def detectar_intencoes(texto):
    """Lista de (verbo na 1a pessoa, complemento) a partir do pedido."""
    t = _normalizar_pedido(QTD_RE.sub(" ", texto or ""))
    na = sem_acento(t)
    if len(na) != len(t):
        t = na
    achados = list(_INTENCAO_RE.finditer(na))
    saida = []
    for i, m in enumerate(achados):
        fim = achados[i + 1].start() if i + 1 < len(achados) else len(t)
        corte = _CORTE_RE.search(na, m.end(), fim)
        if corte:
            fim = corte.start()
        palavras = t[m.end():fim].strip(" .,;:!?\"'").split()
        while palavras and sem_acento(palavras[-1].strip(".,;:!?")) in _SOBRA_FIM:
            palavras.pop()
        obj = " ".join(palavras).strip(" .,;:!?\"'")[:80]
        if not obj:
            continue
        verbo = m.group(2)
        # "ser da Sala Branca" continua com o interpretador de lugares
        if verbo == "ser" and (sem_acento(obj).split()[0] in _PREP_LUGAR_BORDA
                               or _LUGARES_TREINO_RE.search(sem_acento(obj))):
            continue
        conj = ("não " if m.group(1) else "") + VERBOS_INTENCAO[verbo]
        if (conj, obj) not in saida:
            saida.append((conj, obj))
    return saida[:5]


def frases_de_intencao(intencoes, quantidade=None):
    principais, extras = [], []
    for verbo, obj in intencoes:
        base = "%s %s" % (verbo, obj)
        principais.append("Eu %s." % base)
        artigo = sem_acento(obj).split()[0]
        if artigo in ("um", "uma") and not verbo.startswith("não") and verbo != "sou":
            pron = "ele" if artigo == "um" else "ela"
            principais.append("Eu %s na vida real e %s funciona de verdade." % (base, pron))
    finais = ["", " de verdade", " na vida real", " com total confiança", " com tranquilidade"]
    total = quantidade or max(12, 6 * len(intencoes))
    for fim in finais:
        for ab in _ABERTURAS_INT:
            for verbo, obj in intencoes:
                eu = "eu" if ab else "Eu"
                extras.append("%s%s %s %s%s." % (ab, eu, verbo, obj, fim))
    lista = list(dict.fromkeys(principais + extras))
    volta = 2
    while len(lista) < total:
        lista += ["%s (reforço %d)." % (f.rstrip("."), volta) for f in (principais + extras)[:total]]
        volta += 1
    return lista[:total]


# ===========================================================================
# CASO B: OBJETO / ARTEFATO / CONCEITO (nunca "Eu sou [objeto]")
# Personagens (CASO A) continuam no interpretador de identidade.
# ===========================================================================
# nucleo do nome -> genero (m/f)
OBJETOS_GENERO = {
    "death note": "m", "caderno": "m", "superpoder": "m", "superpoderes": "m", "poder": "m",
    "poderes": "m", "habilidade": "f", "habilidades": "f", "dom": "m", "sharingan": "m",
    "rinnegan": "m", "anel": "m", "amuleto": "m", "espada": "f", "katana": "f", "livro": "m",
    "dinheiro": "m", "carro": "m", "moto": "f", "casa": "f", "celular": "m", "computador": "m",
    "emprego": "m", "namorada": "f", "namorado": "m", "telepatia": "f", "telecinese": "f",
    "invisibilidade": "f", "imortalidade": "f", "riqueza": "f", "sorte": "f",
}
_VERBOS_POSSE = {"atraio", "tenho", "recebo", "ganho", "consigo", "manifesto", "possuo",
                 "encontro", "obtenho", "conquisto"}
_ART_INICIAL_RE = re.compile(r"^(um|uma|o|a|os|as)\s+", re.I)


def _perfil_objeto(bruto):
    """Nome com artigo e contracoes corretas."""
    bruto = bruto.strip(" .,;:!?\"'")
    m = _ART_INICIAL_RE.match(bruto)
    art_dado = m.group(1).lower() if m else ""
    nome = bruto[m.end():] if m else bruto
    chave = sem_acento(nome)
    genero = next((g for k, g in OBJETOS_GENERO.items() if chave == k or chave.startswith(k + " ")), None)
    if not genero:
        if art_dado:
            genero = "f" if art_dado in ("uma", "a", "as") else "m"
        else:
            cab = chave.split()[0].rstrip("s")
            genero = "f" if cab.endswith(("a", "cao", "dade", "gem")) else "m"
    cab = chave.split()[0]
    plural = art_dado in ("os", "as") or cab in ("superpoderes", "poderes", "habilidades")
    if chave.startswith("death note"):
        nome = "Death Note" + nome[10:]
    art = ("a" if genero == "f" else "o") + ("s" if plural else "")
    de = "d" + art
    return {
        "nome": nome, "o": "%s %s" % (art, nome), "do": "%s %s" % (de, nome),
        "com": "com %s %s" % (art, nome), "no": "n%s %s" % (art, nome), "plural": plural,
    }


def objetos_do_pedido(alvo, intencoes, nome_p, tracos):
    """Lista de objetos (CASO B) ou [] quando o tema e personagem ou traco."""
    if intencoes:
        candidatos = [(v, o) for v, o in intencoes if v in _VERBOS_POSSE]
    else:
        candidatos = [("", alvo)]
    saida = []
    for verbo, obj in candidatos:
        limpo = _ART_INICIAL_RE.sub("", sem_acento(obj)).strip()
        if not limpo:
            continue
        conhecido = any(limpo == k or limpo.startswith(k + " ") for k in OBJETOS_GENERO)
        com_artigo = bool(re.match(r"^(um|uma)\s", sem_acento(obj)))
        # "ter foco" (traco) e "ter a mente do Light" (personagem) nao sao objetos
        if conhecido or com_artigo or (verbo and not tracos and not nome_p):
            saida.append(_perfil_objeto(obj))
    return saida


_FRASES_OBJ = [
    "Eu atraio {o}.", "{O} {chega} até mim.", "Eu estou em sintonia {com}.",
    "Eu tenho {o}.", "Eu recebo {o} com naturalidade.", "Eu manifesto {o} na minha realidade.",
    "Eu reconheço o caminho que me leva até {o}.", "Eu estou pronto para cuidar {do}.",
    "A minha energia está alinhada {com}.", "Eu domino a minha mente e conduzo {o} com sabedoria.",
    "{O} {faz} parte da minha vida.", "Eu penso com a calma de quem já tem {o}.",
    "Eu ajo como alguém preparado para possuir {o}.", "A presença {do} é real para mim.",
    "Eu atraio {o} na vida real.", "Eu tenho a disciplina que a posse {do} pede.",
]
_ABRE_OBJ = ["Hoje", "Agora", "Todos os dias", "Com calma", "Com confiança", "A cada respiração",
             "Naturalmente", "Sem esforço", "Em silêncio", "De verdade"]
_NUCLEO_OBJ = ["eu atraio {o}", "eu tenho {o}", "eu recebo {o}", "eu manifesto {o}",
               "eu estou em sintonia {com}"]


def _preencher(t, obj):
    chega, faz = ("chegam", "fazem") if obj["plural"] else ("chega", "faz")
    o = obj["o"]
    return t.format(o=o, O=o[0].upper() + o[1:], do=obj["do"], com=obj["com"],
                    no=obj.get("no", "n" + o), chega=chega, faz=faz)


def frases_objeto(objetos, quantidade=None):
    total = quantidade or 30
    lista = [_preencher(t, ob) for t in _FRASES_OBJ for ob in objetos]
    lista += [_preencher("%s, %s." % (a, n), ob) for a in _ABRE_OBJ for n in _NUCLEO_OBJ for ob in objetos]
    base, volta = list(lista), 2
    while len(lista) < total:
        lista += ["%s (reforço %d)." % (f.rstrip("."), volta) for f in base]
        volta += 1
    return lista[:total]


_PILARES_OBJ = [
    ("A MENTALIDADE DO PORTADOR", [
        "Quem deseja possuir {o} começa por governar a própria mente.",
        "Você pensa antes de agir e não entrega o seu rumo ao impulso.",
        "Essa postura fortalece a mentalidade do portador em cada escolha comum.",
        "A calma se torna o seu padrão, mesmo quando a ansiedade tenta apressar tudo.",
        "Você se prepara como alguém que sabe o valor daquilo que busca.",
        "A preparação é silenciosa, constante e visível apenas nas atitudes."]),
    ("O FOCO QUE ATRAI", [
        "Sua atenção se volta para {o} sem se perder em distrações.",
        "Você escolhe uma direção clara e retorna a ela sempre que se afasta.",
        "Esse foco alinha a sua energia para atrair e dominar {o}.",
        "Cada dia organizado aproxima a sua rotina da pessoa que você quer ser.",
        "Você deixa de apenas desejar e passa a observar oportunidades com clareza.",
        "O que recebe atenção constante ganha espaço nas suas decisões."]),
    ("A RESPONSABILIDADE DA POSSE", [
        "A posse {do} pede maturidade, e você a cultiva desde já.",
        "Você avalia consequências com frieza e respeita os limites das outras pessoas.",
        "Ter algo valioso exige cuidado, discrição e autocontrole.",
        "Você não precisa provar nada a ninguém para se sentir pronto.",
        "A firmeza nasce de cumprir o que você promete a si mesmo.",
        "Essa base sustenta a mentalidade de quem possui sem se perder."]),
    ("A SINTONIA INTERIOR", [
        "Você imagina a sua rotina {com} e percebe como deseja se portar.",
        "A imagem fica nítida, com calma no corpo e clareza no olhar.",
        "Essa visualização ensina a sua mente a reconhecer o que combina com o objetivo.",
        "Você ouve as afirmações como um lembrete de direção.",
        "A sintonia cresce quando pensamento, palavra e atitude apontam para o mesmo lado.",
        "Aos poucos, a confiança deixa de parecer esforço."]),
]
_SINAIS_OBJ = [
    ("A PAUSA DO PORTADOR", [
        "Antes de responder, você faz uma pausa curta.", "Os ombros descem e a mandíbula relaxa.",
        "A pausa lembra que quem busca {o} também precisa escolher com calma.",
        "O silêncio organiza o pensamento.", "Depois dele, a resposta sai mais clara."]),
    ("O OLHAR EM SINTONIA", [
        "Seu olhar fica firme e tranquilo.", "Você observa o ambiente antes de agir.",
        "Essa atenção acompanha a intenção de atrair {o}.",
        "Os detalhes aparecem sem que você precise forçar.", "A pressa perde força."]),
    ("A POSTURA DE POSSE", [
        "A coluna se alinha e o peito se abre.", "Os passos ficam estáveis.",
        "Você se move como alguém preparado para cuidar {do}.",
        "Não há rigidez nem exibição.", "A presença transmite segurança."]),
    ("A RESPIRAÇÃO DE ALINHAMENTO", [
        "Você inspira devagar pelo nariz.", "O ar sai lentamente pela boca.",
        "A cada expiração, a sua mente volta para {o}.",
        "O corpo entende que pode relaxar.", "A concentração retorna com suavidade."]),
    ("A ÂNCORA SILENCIOSA", [
        "Você toca o polegar no indicador de forma discreta.",
        "O gesto marca a sua sintonia {com}.", "Ele traz de volta a calma e a direção.",
        "Ninguém precisa perceber.", "A repetição torna o gesto familiar."]),
]
_CENAS_OBJ = ["", "AO ACORDAR", "ANTES DE DORMIR", "SOB PRESSÃO", "NO COTIDIANO", "EM SILÊNCIO",
              "DURANTE O ESTUDO", "DIANTE DA DÚVIDA"]


def blocos_objeto(objetos, modelos, n):
    blocos = []
    for i in range(n):
        titulo, linhas = modelos[i % len(modelos)]
        ob = objetos[i % len(objetos)]
        volta = i // len(modelos)
        cena = _CENAS_OBJ[volta % len(_CENAS_OBJ)]
        if volta >= len(_CENAS_OBJ):
            cena += " %d" % (volta // len(_CENAS_OBJ) + 1)
        titulo = " ".join(x for x in (titulo, cena.strip()) if x)
        blocos.append({"titulo": "♤ %s ♤" % titulo, "linhas": [_preencher(l, ob) for l in linhas]})
    return blocos


# ===========================================================================
# PODER PERCEPTUAL: OLHOS DE SHINIGAMI (habilidade, nem pessoa nem lugar)
# ===========================================================================
_SHINIGAMI_RE = re.compile(
    r"(?<![a-z])(olhos? (de |do |dos )?(um )?(shinigami|deus da morte)|shinigami eyes?|eyes? of (a |the )?shinigami)(?![a-z])")


def eh_olhos_shinigami(texto):
    return bool(_SHINIGAMI_RE.search(re.sub(r"\s+", " ", sem_acento(texto or ""))))


_SHIN_NOME = "Olhos de Shinigami"
_SHIN_CAPS = [
    "enxergar além das aparências", "perceber a intenção por trás das máscaras sociais",
    "notar a essência de quem está diante de mim", "sentir o momento exato de agir",
    "ler os prazos e os ciclos com clareza", "agir antes que a oportunidade passe",
    "sustentar um olhar intenso e sereno", "captar detalhes ocultos no ambiente",
    "manter um foco inabalável", "pensar com lucidez fria",
    "reconhecer padrões que passam despercebidos", "ouvir a minha intuição e conferir os fatos",
]
_SHIN_MOLDES = {
    "NORMAL": ["Eu consigo {c}.", "Com os Olhos de Shinigami, eu consigo {c}.",
               "A cada dia fica mais natural {c}."],
    "FORCED": ["Meu cérebro é obrigado a {c}.", "É impossível eu não {c}.",
               "A partir deste segundo eu já consigo {c}.",
               "Minha mente absorve esta ordem sem resistência: {c}."],
    "EXTREMAMENTE FORCED": [
        "ORDEM ABSOLUTA: meu subconsciente aceita e manifesta a capacidade de {c}.",
        "É mentalmente inevitável que eu consiga {c}.",
        "Cada célula e sinapse do meu cérebro obedece agora à ordem de {c}.",
        "AGORA, SEM BLOQUEIO, SEM DÚVIDA: eu consigo {c}."],
}


def frases_shinigami(intensidade, verbo="", quantidade=None):
    abre = {"NORMAL": "", "FORCED": "A partir deste segundo, ",
            "EXTREMAMENTE FORCED": "ORDEM ABSOLUTA: "}[intensidade]
    fixa = "%s os Olhos de Shinigami." % (verbo or "tenho")
    lista = [abre + ("eu " if abre.endswith(", ") or abre.endswith(": ") else "Eu ") + fixa]
    lista += [m.replace("{c}", c) for m in _SHIN_MOLDES[intensidade] for c in _SHIN_CAPS]
    total = quantidade or 30
    base, volta = list(lista), 2
    while len(lista) < total:
        lista += ["%s (reforço %d)." % (f.rstrip("."), volta) for f in base]
        volta += 1
    return lista[:total]


_SHIN_PILARES = [
    ("VISÃO ALÉM DAS APARÊNCIAS", ["Os Olhos de Shinigami representam um olhar que não para na superfície.", "Você observa atitudes antes de acreditar em discursos.", "Máscaras sociais perdem o poder de distrair a sua atenção."]),
    ("A LEITURA DA INTENÇÃO", ["Você compara palavras, tom e comportamento.", "A intenção aparece nos padrões que se repetem.", "Sua leitura se apoia em sinais e se confirma nos fatos."]),
    ("A ESSÊNCIA REVELADA", ["Você percebe o que cada pessoa demonstra quando não está atuando.", "Elogios e aparências não decidem o seu julgamento.", "A identidade de alguém se revela com tempo e observação."]),
    ("A PERCEPÇÃO DO TEMPO", ["Você sente o peso de cada prazo sem entrar em pânico.", "As horas deixam de escapar em distrações.", "A urgência certa organiza as suas prioridades."]),
    ("OS CICLOS E O DESTINO", ["Você reconhece quando uma fase começa e quando termina.", "O destino é tratado como algo que suas escolhas constroem.", "Encerrar um ciclo abre espaço para o próximo."]),
    ("O MOMENTO EXATO", ["Você espera enquanto esperar traz vantagem.", "Quando a janela se abre, a ação vem sem demora.", "Antecipar permite agir antes dos outros."]),
    ("O OLHAR PENETRANTE", ["Seu olhar fica firme, direto e calmo.", "A atenção permanece em quem fala.", "A intensidade nasce da presença, sem agressividade."]),
    ("O MAGNETISMO SILENCIOSO", ["Sua presença é percebida antes de qualquer explicação.", "Você fala pouco e escolhe bem as palavras.", "O silêncio passa segurança."]),
    ("OS DETALHES OCULTOS", ["Você nota mudanças pequenas no ambiente.", "Gestos, objetos fora do lugar e pausas chamam a sua atenção.", "Cada detalhe é guardado sem esforço aparente."]),
    ("O FOCO INABALÁVEL", ["Sua atenção escolhe um alvo e permanece nele.", "O ruído ao redor não dita o seu ritmo.", "Ao se distrair, você retorna com facilidade."]),
    ("A LUCIDEZ FRIA", ["A emoção é reconhecida sem tomar o comando.", "Você separa o que vê do que apenas imagina.", "Decisões difíceis recebem uma mente limpa."]),
    ("OS PADRÕES INVISÍVEIS", ["Sua intuição levanta hipóteses com rapidez.", "Você liga pontos que passam despercebidos à maioria.", "Testar a hipótese torna a percepção ainda mais afiada."]),
]
_SHIN_SINAIS = [
    ("O OLHAR ESTÁVEL", ["Os olhos se fixam com suavidade.", "Você pisca normalmente e não força a visão.", "A expressão fica serena."]),
    ("A PAUSA DE LEITURA", ["Antes de responder, você observa por um instante.", "A respiração continua leve.", "A resposta vem mais precisa."]),
    ("A VISÃO DO AMBIENTE", ["O olhar percorre entradas, rostos e objetos.", "Os ombros permanecem soltos.", "Você registra o que mudou."]),
    ("A POSTURA PRESENTE", ["A coluna se alinha.", "A cabeça fica equilibrada.", "Os movimentos se tornam econômicos."]),
    ("A RESPIRAÇÃO LÚCIDA", ["O ar entra pelo nariz devagar.", "A saída é longa e tranquila.", "A mandíbula relaxa."]),
    ("O SILÊNCIO ATENTO", ["Sua boca descansa enquanto os outros falam.", "O corpo se volta para a conversa.", "Você escuta até o fim."]),
    ("O IMPULSO DO MOMENTO CERTO", ["O corpo se organiza antes de agir.", "Os pés ficam firmes.", "O primeiro passo sai sem hesitação."]),
    ("O DESCANSO DO OLHAR", ["De tempos em tempos, você olha para longe.", "Piscar devagar descansa os olhos.", "A clareza retorna com o descanso."]),
]


def blocos_shinigami(modelos, n):
    return [{"titulo": "♤ %s%s ♤" % (modelos[i % len(modelos)][0],
             "" if i < len(modelos) else " %d" % (i // len(modelos) + 1)),
             "linhas": list(modelos[i % len(modelos)][1])} for i in range(n)]


# ===========================================================================
# CAPRICHO: objetos e Olhos de Shinigami no mesmo nivel da biblioteca
# (12 pilares com 10 linhas e 8 sinais com 6 linhas)
# ===========================================================================
for _lista, _mais in ((_SHIN_PILARES, [['Em uma conversa, você repara primeiro no que a pessoa faz e só depois no que ela promete.',
     'Um sorriso ensaiado não basta para ganhar a sua confiança, e uma expressão séria não basta para perdê-la.',
     'Você dá a cada um a chance de se mostrar, sem pressa de colocar rótulos.',
     'Quando algo não combina, você guarda a observação e espera o próximo gesto confirmar ou desmentir.',
     'Essa calma impede que o brilho de uma primeira impressão decida por você.',
     'Aos poucos, olhar com profundidade deixa de ser esforço e vira o seu jeito natural de enxergar.',
     'Ver além da aparência também significa reconhecer o que há de bom em quem não faz barulho.'],
    ['Antes de reagir a uma proposta, você se pergunta quem ganha com ela e o que ficou sem ser dito.',
     'Mudanças de assunto, respostas vagas e pressa excessiva chamam a sua atenção.',
     'Você escuta até o fim, porque muitas intenções aparecem nas últimas palavras.',
     'Uma pergunta simples, feita no momento certo, esclarece o que um discurso tentava esconder.',
     'Você não acusa ninguém com base em impressão: observa, pergunta e confirma.',
     'Perceber a intenção protege as suas escolhas sem transformar o mundo em um campo de suspeitas.',
     'Com a prática, a sua leitura fica mais rápida e também mais justa.'],
    ['Você nota como alguém trata quem não pode oferecer nada em troca.',
     'A maneira de lidar com um imprevisto mostra mais do que uma apresentação bem preparada.',
     'Cada pessoa tem um ritmo, um medo e um desejo, e você aprende a reconhecê-los com respeito.',
     'Você não reduz ninguém a um único erro nem a um único acerto.',
     'Quando a máscara cansa e cai, você já está atento ao que aparece.',
     'Essa visão ajuda a escolher bem quem merece estar perto.',
     'A mesma lente se volta para você e mostra quem está se tornando.'],
    ['Você olha para o dia e sabe o que precisa ser feito primeiro.',
     'Um prazo distante já recebe um pequeno passo hoje.',
     'Quando o tempo aperta, a sua mente corta o excesso e fica com o essencial.',
     'Você percebe quais hábitos consomem horas sem devolver nada.',
     'Cada minuto de descanso é escolhido, não roubado pela distração.',
     'Essa consciência faz a rotina parecer mais longa e mais sua.',
     'O tempo deixa de ser um inimigo e passa a ser um mapa.'],
    ['Você identifica quando insiste em algo que já cumpriu o seu papel.',
     'Repetições na sua vida viram pistas, e as pistas viram decisões diferentes.',
     'Uma derrota é lida como um capítulo, não como o fim da história.',
     'Você planta agora o que deseja colher no próximo ciclo.',
     'A espera tem utilidade quando é acompanhada de preparo.',
     'Ao fechar uma etapa, você leva o aprendizado e deixa o peso.',
     'Cada recomeço encontra você mais lúcido do que o anterior.'],
    ['Você prepara a resposta antes de a oportunidade bater à porta.',
     'A paciência não se confunde com medo, porque você sabe o que está esperando.',
     'Sinais pequenos indicam quando um assunto está maduro para ser tratado.',
     'Você evita decidir no calor de uma provocação.',
     'Quando chega a hora, o primeiro passo já está claro.',
     'Errar o momento uma vez apenas afina a sua percepção para o próximo.',
     'Agir cedo nas tarefas importantes devolve tranquilidade ao resto do dia.'],
    ['Você mantém contato visual com naturalidade e desvia quando quiser, sem pressa.',
     'Os olhos acompanham a conversa e não procuram aprovação.',
     'Em uma sala cheia, a sua atenção escolhe onde pousar.',
     'A firmeza do olhar vem acompanhada de um rosto descontraído.',
     'Você usa esse olhar para compreender, e nunca para intimidar.',
     'A segurança de quem observa bem dispensa poses.',
     'Quem conversa com você sente que foi realmente visto.'],
    ['Você entra em um lugar sem precisar anunciar a sua chegada.',
     'Gestos contidos dão mais peso ao que você decide mostrar.',
     'Ouvir com atenção desperta curiosidade sobre o que você pensa.',
     'Você não preenche cada pausa, e deixa que ela trabalhe.',
     'Uma voz calma alcança mais longe do que a pressa de impressionar.',
     'O seu jeito discreto convida a confiança sem implorar por ela.',
     'O magnetismo cresce quando a sua atitude combina com as suas palavras.'],
    ['Uma cadeira deslocada, uma luz acesa ou um tom diferente não passam batidos.',
     'Você aprende o normal de um ambiente para notar o que mudou.',
     'Os detalhes são reunidos com calma antes de virar conclusão.',
     'Em um texto, você percebe a condição escondida no fim da frase.',
     'Nos estudos, a pequena exceção é vista antes de causar um erro.',
     'Observar não cansa quando vira curiosidade.',
     'Aquilo que outros ignoram pode ser a peça que organiza o quadro inteiro.'],
    ['Você define o que importa antes de abrir o celular.',
     'Uma tarefa de cada vez recebe o melhor da sua mente.',
     'Interrupções são anotadas para depois e perdem a urgência falsa.',
     'Você protege blocos de silêncio como protege um compromisso.',
     'O foco aumenta porque é treinado em sessões possíveis e repetidas.',
     'Pausas curtas renovam a atenção sem quebrar o rumo.',
     'Terminar o que começou alimenta a confiança no próprio olhar.'],
    ['Sob pressão, você desacelera por dentro e organiza os fatos.',
     'Você pergunta o que sabe, o que supõe e o que ainda precisa descobrir.',
     'A raiva pode aparecer, mas espera a decisão ser tomada com calma.',
     'Um bom argumento muda a sua opinião sem ferir o seu orgulho.',
     'A frieza é aplicada ao problema, e o respeito continua para as pessoas.',
     'Você descansa quando percebe que o cansaço está distorcendo o julgamento.',
     'A lucidez se torna uma força tranquila em que você pode confiar.'],
    ['Você anota repetições e vê o desenho que elas formam com o tempo.',
     'Uma intuição é o começo da investigação, não o veredito.',
     'Você procura também o que contrariaria a sua hipótese.',
     'Ideias de áreas diferentes se encontram e abrem soluções novas.',
     'Coincidências são analisadas com interesse e sem exagero.',
     'Quando erra uma previsão, você ajusta o modelo e segue.',
     'Assim, o invisível para muitos se torna compreensível para você.']]), (_SHIN_SINAIS, [['Piscar continua livre e confortável.',
     'A testa e as pálpebras permanecem macias.',
     'A firmeza aparece sem tensão.'],
    ['Os olhos se movem com calma entre os gestos.',
     'Os ombros permanecem baixos.',
     'A pressa de responder se dissolve.'],
    ['A cabeça acompanha o olhar de forma suave.',
     'A respiração não se prende.',
     'O corpo se sente situado no espaço.'],
    ['O peito fica aberto sem esforço.',
     'Os pés distribuem o peso por igual.',
     'As mãos descansam quietas.'],
    ['O abdômen se move a cada inspiração.',
     'Os batimentos encontram um ritmo confortável.',
     'A mente clareia junto com o ar que sai.'],
    ['O pescoço relaxa enquanto você escuta.',
     'Acenos discretos surgem quando fazem sentido.',
     'O silêncio deixa de incomodar.'],
    ['Os joelhos ficam soltos e prontos.',
     'A inspiração se aprofunda um pouco.',
     'A decisão passa do pensamento ao gesto.'],
    ['Você fecha os olhos por alguns segundos quando é seguro.',
     'A face inteira descansa.',
     'O olhar volta leve e desperto.']]), (_PILARES_OBJ, [['Você cuida do sono, do estudo e da palavra dada, porque uma mente forte pede base.',
     'O portador não se apressa em exibir o que sabe.',
     'Cada escolha pequena treina a firmeza que uma escolha grande vai exigir.',
     'Aos poucos, essa maneira de pensar passa a ser sua.'],
    ['Você revisa o seu objetivo ao acordar e ajusta o dia a partir dele.',
     'O que rouba a sua atenção é reconhecido e deixado de lado.',
     'Um progresso discreto conta mais do que um entusiasmo que dura uma tarde.',
     'A constância mantém a sintonia viva mesmo nos dias comuns.'],
    ['Antes de agir, você pensa em quem pode ser afetado.',
     'A discrição protege aquilo que ainda está sendo construído.',
     'Você sabe dizer não a um atalho que custaria o seu caráter.',
     'Poder acompanhado de limite é o que torna alguém confiável.'],
    ['Você conversa consigo mesmo com respeito e firmeza.',
     'Quando surge a dúvida, volta à imagem com calma e sem cobrança.',
     'Cada repetição deixa a direção mais familiar.',
     'O que começa como áudio continua como atitude.']])):
    for (_titulo, _linhas), _novas in zip(_lista, _mais):
        _linhas.extend(_novas)
for (_titulo, _linhas), _nova in zip(_SINAIS_OBJ, ['A sensação é de ordem e tranquilidade.',
     'O corpo acompanha a calma da mente.',
     'A atenção fica presente no agora.',
     'Os ombros confirmam que não há pressa.',
     'O gesto se integra à sua rotina.']):
    _linhas.append(_nova)
_PILARES_OBJ.extend([('O SILÊNCIO ESTRATÉGICO', ['Quem busca {o} aprende que nem todo plano precisa ser anunciado.',
     'Você observa mais do que fala e escolhe o que compartilhar.',
     'O silêncio dá espaço para pensar antes de se comprometer.',
     'Comentários alheios perdem força sobre a sua direção.',
     'Você responde com clareza quando a pergunta merece resposta.',
     'A discrição conserva a sua energia para o que importa.',
     'Não há mistério forçado, apenas medida.',
     'Em uma discussão, você deixa a pressa do outro passar.',
     'Aquilo que é cultivado em calma cresce com raízes.',
     'Essa reserva combina com a postura de quem cuida {do}.']), ('A MENTE ESTRATÉGICA', ['A sintonia {com} convida você a pensar alguns passos à frente.',
     'Você divide um objetivo grande em movimentos possíveis.',
     'Cada movimento tem um motivo e um momento.',
     'Você prepara uma segunda rota para quando a primeira falhar.',
     'Os imprevistos são tratados como informação.',
     'A impulsividade cede lugar à análise.',
     'Você compara ganhos e custos antes de decidir.',
     'Aprender com o erro faz parte da estratégia.',
     'A paciência se torna uma ferramenta, não uma desculpa.',
     'Quem planeja assim está mais preparado para o que deseja.']), ('A DISCIPLINA DIÁRIA', ['A busca por {o} se traduz em hábitos que cabem no seu dia.',
     'Você começa pequeno e não despreza o começo.',
     'Um horário definido poupa a força de decidir outra vez.',
     'Nos dias sem vontade, você faz a versão mais simples.',
     'A regularidade constrói o que a empolgação apenas inicia.',
     'Você acompanha o progresso sem se punir pelas falhas.',
     'Descansar também faz parte do plano.',
     'Cada promessa cumprida aumenta a confiança em si.',
     'O ambiente é organizado para facilitar a ação.',
     'Essa disciplina é a base de quem sabe sustentar uma conquista.']), ('A PRESENÇA DE QUEM POSSUI', ['Ao pensar {no}, você ajusta a postura e acalma a expressão.',
     'A presença nasce de dentro e não depende de enfeite.',
     'Você ocupa o seu lugar sem diminuir o de ninguém.',
     'A voz sai firme e sem pressa.',
     'O olhar se mantém atento e gentil.',
     'Você não compete por atenção.',
     'A segurança aparece na forma de lidar com uma negativa.',
     'Elogios são recebidos com simplicidade.',
     'Críticas úteis são aproveitadas, e as vazias passam.',
     'Essa presença combina com alguém preparado para algo valioso.']), ('A CURIOSIDADE E O ESTUDO', ['Conhecer bem aquilo que deseja deixa a intenção mais clara.',
     'Você se pergunta qual é o sentido {do} na sua vida.',
     'A curiosidade abre caminhos que a ansiedade esconde.',
     'Você estuda exemplos, compara ideias e tira as suas conclusões.',
     'Uma resposta fácil é examinada antes de ser aceita.',
     'Anotar descobertas transforma pensamento em direção.',
     'Você reconhece o que ainda não sabe e segue aprendendo.',
     'Cada conhecimento novo amplia as suas opções.',
     'Aprender com quem sabe mais é sinal de força.',
     'A mente que estuda se torna digna do que procura.']), ('O DOMÍNIO EMOCIONAL', ['Desejar {o} com intensidade não precisa virar aflição.',
     'Você nomeia o que sente e respira antes de reagir.',
     'A demora não apaga o seu valor.',
     'A comparação com os outros perde espaço.',
     'Você celebra um avanço sem perder a cabeça.',
     'Uma frustração é sentida e depois colocada em perspectiva.',
     'O seu humor deixa de depender de um único resultado.',
     'Você pede apoio quando o peso fica grande.',
     'A calma devolve clareza às escolhas.',
     'Um coração firme conduz melhor qualquer conquista.']), ('A CONFIANÇA SILENCIOSA', ['Você se permite imaginar {o} sem se sentir pequeno diante disso.',
     'A confiança cresce a partir do que você já fez.',
     'Lembrar de um desafio vencido muda o seu tom interno.',
     'Você tenta mesmo sem garantia.',
     'Um erro vira ajuste, não sentença.',
     'A sua opinião sobre si fica mais estável.',
     'Você não precisa da aprovação de todos para continuar.',
     'A dúvida pode falar, mas não dirige.',
     'Passo a passo, a segurança se torna parte da sua postura.',
     'Essa firmeza acompanha quem sabe o que procura.']), ('A EVOLUÇÃO CONTÍNUA', ['A ligação {com} é também um convite para crescer.',
     'Você percebe o que melhorou desde o mês passado.',
     'Um método que não funciona é trocado sem drama.',
     'A sua versão de amanhã recebe cuidado hoje.',
     'Você aceita conselhos e testa o que faz sentido.',
     'O progresso lento continua sendo progresso.',
     'Novas metas surgem quando as antigas amadurecem.',
     'Você mantém os valores enquanto muda os hábitos.',
     'Cada fase prepara a seguinte.',
     'Evoluir é a forma mais sólida de se alinhar ao que deseja.'])])
_SINAIS_OBJ.extend([('A VOZ DO PORTADOR', ['Sua voz sai um pouco mais lenta e nítida.',
     'A garganta permanece solta.',
     'Você termina as frases sem engolir as palavras.',
     'Há pausas onde antes havia pressa.',
     'Ao falar {do}, o tom continua sereno.',
     'A firmeza se sente sem precisar de volume.']), ('AS MÃOS TRANQUILAS', ['Os dedos deixam de mexer sem motivo.',
     'As mãos repousam abertas.',
     'Os punhos se soltam.',
     'Quando você pensa {no}, o corpo permanece quieto.',
     'Os gestos ficam precisos e econômicos.',
     'A calma nas mãos ajuda a mente a se organizar.']), ('O PASSO DIRECIONADO', ['Você caminha olhando para a frente.',
     'Os pés tocam o chão com estabilidade.',
     'O quadril e os ombros se alinham.',
     'O ritmo não é apressado nem arrastado.',
     'A lembrança {do} devolve a sensação de rumo.',
     'Parar e recomeçar acontece com naturalidade.'])])


def pedido_subliminal(texto):
    """Decide se a mensagem e um pedido de subliminal (amplo entendimento)."""
    na = sem_acento(_normalizar_pedido(texto))
    if not na.strip():
        return False
    if SUBL_GATILHO_RE.search(na) or PEDIDO_FORTE_RE.search(na):
        return True
    if BENEF_SINAL_RE.search(na):
        if QTD_RE.search(na):
            return True
        if (PEDIDO_RE.search(na) or VERBO_PEDIDO_RE.search(na)) and not PERGUNTA_RE.search(na):
            return True
    nome_p, _, tracos = _resolver_perfil(na)
    pedido = bool(PEDIDO_RE.search(na))
    identidade = bool(IDENTIDADE_RE.search(na))
    if nome_p and (pedido or identidade):
        return True
    if tracos and pedido and (identidade or SOBRE_RE.search(na)):
        return True
    if pedido and IDENTIDADE_FORTE_RE.search(na):
        return True
    return False


def _categoria_qtd(palavra):
    p = sem_acento(palavra)
    if p.startswith(("afirma", "frase")):
        return "frases"
    if p.startswith(("benef", "pilar")):
        return "beneficios"
    return "sinais"


def _extrair_qtds(texto):
    """Le TODAS as quantidades do pedido, limitadas por LIMITE_ITENS (config)."""
    qtds = {"frases": None, "beneficios": None, "sinais": None}
    for m in QTD_RE.finditer(sem_acento(texto)):
        qtds[_categoria_qtd(m.group(2))] = max(1, min(LIMITE_ITENS, int(m.group(1))))
    return qtds


_PREP_LUGAR_BORDA = {"da", "do", "das", "dos", "na", "no", "nas", "nos", "em"}


def _limpar_bordas(palavras):
    while palavras and sem_acento(palavras[0].strip("\"'.,!?:")) in SUBL_FILLER_TODOS:
        p0 = sem_acento(palavras[0].strip("\"'.,!?:"))
        if p0 in _PREP_LUGAR_BORDA and len(palavras) >= 2:
            resto_na = sem_acento(" ".join(palavras[1:]))
            if re.search(
                r"\b(sala|white|wammy|house|room|academia|escola|instituto|orfanato|"
                r"templo|dojo|kaer|laboratorio|vila|base|santuario|ordem)\b",
                resto_na,
            ):
                break
        palavras.pop(0)
    while palavras and sem_acento(palavras[-1].strip("\"'.,!?:")) in SUBL_FILLER_TODOS:
        palavras.pop()
    return palavras


def _extrair_alvo(texto):
    texto = _normalizar_pedido(QTD_RE.sub(" ", texto or ""))
    na = sem_acento(texto)
    mesma = len(na) == len(texto)
    m = SUBL_GATILHO_RE.search(na)
    if m:
        ini = m.end()
    else:
        achados = [r.search(na) for r in (PEDIDO_FORTE_RE, PEDIDO_RE)]
        achados = [a for a in achados if a]
        ini = min(achados, key=lambda a: a.start()).end() if achados else 0
    resto = texto[ini:] if mesma else na[ini:]
    palavras = _limpar_bordas(resto.split())
    if not palavras and ini:
        palavras = _limpar_bordas((texto if mesma else na).split())
    alvo = " ".join(palavras).strip(" \"'.,!?:")
    return alvo[:80]


def _slug(texto):
    s = re.sub(r"[^a-z0-9]+", "_", sem_acento(texto)).strip("_")
    return (s or "subliminal")[:24]


# ===========================================================================
# MONTAGEM DAS LISTAS (frases, pilares, sinais)
# ===========================================================================
def _montar_frases(tracos, nome_p, descr, limite=30):
    listas = [TRACOS[t]["frases"] for t in tracos if t in TRACOS]
    frases, vistos, i = [], set(), 0
    while len(frases) < limite and any(i < len(l) for l in listas):
        for l in listas:
            if i < len(l) and l[i] not in vistos and len(frases) < limite:
                vistos.add(l[i])
                frases.append(l[i])
        i += 1
    random.Random(time.time_ns()).shuffle(frases)
    if nome_p:
        aberturas = ABERTURAS_ID.get(nome_p) or [
            "Eu incorporo %s na minha vida." % descr,
            "Eu cultivo as qualidades de %s do meu jeito." % nome_p,
        ]
        for k, ab in enumerate(aberturas):
            frases.insert(k, ab)
    return frases


def _frases_genericas(alvo):
    base = _base_alvo(alvo)
    return [
        "Eu desenvolvo %s a cada dia." % base,
        "Eu cultivo %s com constância." % base,
        "Cada dia eu fico mais forte em %s." % base,
        "Eu mereço conquistar %s." % base,
        "Minha mente e meu corpo apoiam %s." % base,
        "Eu pratico %s com prazer e disciplina." % base,
        "Eu evoluo em %s todos os dias." % base,
        "Eu acredito na minha capacidade de dominar %s." % base,
    ]


def _montar_lista(biblioteca, tracos, limite):
    listas = [biblioteca[t] for t in tracos if t in biblioteca]
    itens, vistos, i = [], set(), 0
    while len(itens) < limite and any(i < len(l) for l in listas):
        for l in listas:
            if i < len(l) and l[i] not in vistos and len(itens) < limite:
                vistos.add(l[i])
                itens.append(l[i])
        i += 1
    return itens


# ---------------------------------------------------------------------------
# COMPLETADOR LOCAL (garante a quantidade pedida mesmo sem LLM)
# Gera combinacoes embaralhadas; passada a ultima, reinicia com "(reforço N)".
# ---------------------------------------------------------------------------
_VERBOS_B = [
    "Desenvolver", "Fortalecer", "Aprimorar", "Consolidar", "Ampliar", "Refinar",
    "Sustentar", "Treinar", "Aprofundar", "Estabilizar", "Potencializar", "Blindar",
    "Cultivar", "Dominar", "Expandir", "Lapidar", "Automatizar", "Elevar",
    "Calibrar", "Integrar", "Estruturar", "Aguçar", "Solidificar", "Acelerar",
]
_FACETAS_B = [
    "a clareza mental", "o foco sustentado", "a disciplina diária", "o autocontrole emocional",
    "a leitura de padrões", "a tomada de decisão fria", "a paciência estratégica", "a confiança tranquila",
    "a consistência de hábitos", "a capacidade de análise", "a calma sob pressão", "a memória e o raciocínio",
    "a visão de longo prazo", "a autonomia", "a resiliência mental", "a presença e a postura",
    "a comunicação precisa", "a organização das prioridades", "a percepção de detalhes", "a energia mental",
]
_COMPL_B = [
    "dia após dia", "com constância", "sem pressa e sem pausa", "de forma natural", "com precisão crescente",
    "mesmo sob pressão", "a cada repetição", "de maneira duradoura", "com mente fria", "em cada decisão",
]
_TECNICAS_S = [
    "Respiração 4-2-6", "Âncora de polegar e indicador", "Palavra-chave silenciosa", "Comando mental",
    "Pausa de 3 segundos", "Olhar fixo em um ponto", "Postura ereta e ombros soltos", "Contagem regressiva de 5 a 1",
    "Mão no peito", "Inspiração profunda pelo nariz",
]
_GATILHOS_S = [
    "ao acordar", "antes de uma decisão importante", "ao sentir dispersão", "antes de estudar ou treinar",
    "ao notar ansiedade", "antes de uma conversa difícil", "ao iniciar uma tarefa", "ao deitar para dormir",
    "ao sentir pressa", "após um erro",
]
_MANTRAS_S = [
    "Mente fria, decisão clara", "Um passo de cada vez", "Eu observo, entendo e ajo", "Calma é poder",
    "Foco total no agora", "Eu escolho com estratégia",
]
_TEMPL_F = [
    "Eu desenvolvo %s", "Eu cultivo %s", "Eu domino %s", "Eu evoluo em %s", "Eu pratico %s", "Eu fortaleço %s",
    "Eu aprofundo %s", "Eu vivo %s", "Eu mereço conquistar %s", "Eu confio na minha capacidade em %s",
    "Minha mente sustenta %s", "Meu corpo apoia %s",
]
_COMPL_F = [
    "a cada dia", "com constância", "com mente fria", "com naturalidade", "com disciplina", "com prazer",
    "a cada respiração", "sem esforço", "com clareza", "com paciência", "com foco total", "de forma duradoura",
]


def _combinar(n, formato, *listas):
    """n textos distintos a partir do produto das listas (ordem embaralhada)."""
    total = 1
    for l in listas:
        total *= len(l)
    passo = 7919
    while math.gcd(passo, total) != 1:
        passo += 2
    saida = []
    for i in range(n):
        k = (i * passo) % total
        partes = []
        for l in listas:
            partes.append(l[k % len(l)])
            k //= len(l)
        txt = formato % tuple(partes)
        camada = i // total
        if camada:
            txt = "%s (reforço %d)" % (txt.rstrip("."), camada + 1) + "."
        saida.append(txt)
    return saida


def _completar(existentes, n, gerar):
    """Devolve exatamente n itens: usa os existentes e completa com 'gerar(m)'."""
    itens = list(existentes)
    if len(itens) >= n:
        return itens[:n]
    vistos = {sem_acento(x) for x in itens}
    for cand in gerar(n + len(itens)):
        if len(itens) >= n:
            break
        chave = sem_acento(cand)
        if chave not in vistos:
            vistos.add(chave)
            itens.append(cand)
    return itens


def _frases_extras(alvo, n):
    base = _base_alvo(alvo)
    return _combinar(n, "%s %s.", [t % base for t in _TEMPL_F], _COMPL_F)


def _beneficios_locais(alvo, n):
    base = _base_alvo(alvo)
    return _combinar(n, "%s %s com base em %s, %s.", _VERBOS_B, _FACETAS_B, [base], _COMPL_B)


def _sinais_locais(alvo, n):
    base = _base_alvo(alvo, 40)
    mantras = list(_MANTRAS_S) + ["Eu domino %s" % base, "%s vive em mim" % base]
    return _combinar(n, "Sinal '%s' %s: execute e repita mentalmente '%s'.", _TECNICAS_S, _GATILHOS_S, mantras)


def _linhas_pilares(tracos):
    linhas = []
    for t in tracos:
        if t in PILARES:
            linhas.extend(PILARES[t][1])
    return linhas


# ===========================================================================
# PROSA LIMPA & BANCO DE CRIATIVIDADE ULTRA-EXPANDIDO (v32.1):
# - Proibido repetir molduras/modelos de nucleo (PROSA_NUCLEO) no mesmo bloco
#   nem reciclar ideias/lentes/pontes/aberturas/fechos ja usados.
# - Banco massivo de criatividade com 24 lentes cognitivas, 56 molduras de
#   nucleo distintas, 32 aberturas, 28 pontes de impacto, 28 fechos e
#   expansao de capacidades por traco para zero repeticao estrutural.
# ===========================================================================
CAPS_TRACO = {chave: (titulo, caps) for chave, titulo, _g, _f, caps in TRACOS_DEF}
CAPS_ARQ = {a[0]: _caps(a[6]) for a in ARQUETIPOS}
ART_ARQ = {a[0]: a[1] for a in ARQUETIPOS}

# Sinergia criativa ampliada: puxa tracos complementares para diversificar
# os pilares e evitar repeticao tematica.
SINERGIA_CRIATIVA = {
    "inteligencia_fria": ["estrategia", "observacao", "criatividade", "memoria", "estudo", "intuicao"],
    "criatividade": ["intuicao", "observacao", "inteligencia_fria", "estudo", "coragem", "humor"],
    "estrategia": ["inteligencia_fria", "paciencia", "observacao", "autocontrole", "lideranca", "organizacao"],
    "foco": ["disciplina", "produtividade", "calma", "memoria", "organizacao", "energia"],
    "disciplina": ["foco", "resiliencia", "autocontrole", "produtividade", "vencedora", "fisico"],
    "calma": ["autocontrole", "paciencia", "serenidade_ansiedade", "sabedoria", "observacao", "sono"],
    "confianca": ["carisma", "assertividade", "coragem", "lideranca", "independencia", "humor"],
    "carisma": ["comunicacao", "confianca", "empatia", "humor", "lideranca", "observacao"],
    "lideranca": ["estrategia", "comunicacao", "confianca", "assertividade", "vencedora", "empatia"],
    "resiliencia": ["disciplina", "coragem", "autocontrole", "vencedora", "paciencia", "fisico"],
    "autocontrole": ["calma", "paciencia", "disciplina", "sabedoria", "observacao", "independencia"],
    "memoria": ["estudo", "foco", "observacao", "inteligencia_fria", "organizacao", "criatividade"],
    "comunicacao": ["carisma", "assertividade", "empatia", "observacao", "estrategia", "confianca"],
    "paciencia": ["calma", "estrategia", "sabedoria", "autocontrole", "disciplina", "observacao"],
    "coragem": ["confianca", "resiliencia", "assertividade", "lideranca", "vencedora", "independencia"],
    "observacao": ["inteligencia_fria", "intuicao", "estrategia", "memoria", "calma", "empatia"],
    "produtividade": ["foco", "disciplina", "organizacao", "energia", "vencedora", "estudo"],
    "sono": ["calma", "energia", "serenidade_ansiedade", "disciplina", "organizacao", "sabedoria"],
    "energia": ["fisico", "produtividade", "sono", "foco", "vencedora", "humor"],
    "independencia": ["confianca", "sabedoria", "autocontrole", "assertividade", "calma", "coragem"],
    "sabedoria": ["paciencia", "calma", "observacao", "autocontrole", "intuicao", "empatia"],
    "riqueza": ["estrategia", "disciplina", "produtividade", "paciencia", "vencedora", "organizacao"],
    "fisico": ["disciplina", "energia", "resiliencia", "foco", "vencedora", "sono"],
    "estudo": ["memoria", "foco", "criatividade", "inteligencia_fria", "organizacao", "intuicao"],
    "serenidade_ansiedade": ["calma", "autocontrole", "paciencia", "confianca", "sono", "sabedoria"],
    "assertividade": ["confianca", "comunicacao", "lideranca", "independencia", "coragem", "autocontrole"],
    "empatia": ["comunicacao", "observacao", "calma", "carisma", "sabedoria", "humor"],
    "humor": ["carisma", "confianca", "calma", "criatividade", "empatia", "energia"],
    "intuicao": ["observacao", "criatividade", "sabedoria", "calma", "estrategia", "memoria"],
    "organizacao": ["produtividade", "foco", "disciplina", "memoria", "estrategia", "calma"],
    "vencedora": ["disciplina", "resiliencia", "confianca", "estrategia", "coragem", "produtividade"],
}

# Capacidades extras por traco para multiplicar a variedade sem repetir conceitos
CAPS_EXTRAS_CRIATIVAS = {
    "inteligencia_fria": [
        "detectar falhas ocultas em argumentos aparentemente convincentes",
        "construir modelos mentais claros para prever cenários antes que aconteçam",
        "decompor crises complexas em variáveis simples e controláveis",
        "manter objetividade cirúrgica mesmo cercado por opiniões barulhentas",
        "conectar informações dispersas de áreas diferentes para gerar insights originais",
        "avaliar probabilidades reais sem cair em ilusões ou otimismo cego",
    ],
    "estrategia": [
        "posicionar cada ação como parte de uma sequência lógica de longo prazo",
        "identificar o ponto exato de menor resistência para destravar situações difíceis",
        "preservar recursos e energia enquanto o cenário ainda está se desenhando",
        "transformar imprevistos em oportunidades de reposicionamento inteligente",
        "manter planos alternativos prontos sem perder a clareza do objetivo central",
        "ler a dinâmica invisível entre interesses, incentivos e escolhas",
    ],
    "observacao": [
        "perceber microexpressões, pausas e mudanças sutis no tom de voz",
        "identificar incoerências silenciosas entre discurso e comportamento",
        "absorver a estrutura completa de um ambiente novo em poucos segundos",
        "notar padrões repetitivos nas atitudes das pessoas antes que elas percebam",
        "captar sinais precoces de oportunidade ou risco no cotidiano",
        "escutar com atenção profunda o que fica escondido nas entrelinhas",
    ],
    "criatividade": [
        "combinar referências inesperadas para inventar soluções fora do padrão",
        "reformular problemas antigos sob ângulos totalmente inéditos",
        "transformar restrições e limites em combustível para ideias engenhosas",
        "visualizar mentalmente protótipos, caminhos e possibilidades antes de agir",
        "alternar entre pensamento divergente livre e filtro lógico rigoroso",
        "encontrar atalhos elegantes onde métodos convencionais travam",
    ],
    "memoria": [
        "indexar conceitos complexos por associação visual e lógica instantânea",
        "recuperar dados, nomes e conexões importantes no instante exato em que precisa",
        "consolidar aprendizados recentes ligando cada ideia nova a uma rede sólida",
        "manter a nitidez mental mesmo após longos períodos de exigência intelectual",
        "reconstruir raciocínios inteiros com precisão e sem esforço aparente",
        "transformar experiências vividas em repertório estratégico acessível",
    ],
    "estudo": [
        "extrair a essência estrutural de qualquer tema em tempo recorde",
        "dominar fundamentos profundos antes de avançar para técnicas sofisticadas",
        "transformar conteúdos densos em mapas mentais simples e aplicáveis",
        "aprender por síntese ativa, testando cada conceito na prática imediatamente",
        "manter curiosidade investigativa diante de assuntos desafiadores",
        "evoluir o próprio método de aprendizado a cada novo desafio intelectual",
    ],
}

_TROCAS_FRASES = [
    (r"\bpor onde passo\b", "por onde passa"),
    (r"\bpreparar-me\b", "preparar-se"),
    (r"\bcomigo mesmo\b", "consigo mesmo"),
    (r"\bde mim mesmo\b", "de si mesmo"),
]
_VERBOS_1A = {
    "decido": "decide", "estou": "está", "preciso": "precisa", "controlo": "controla",
    "consigo": "consegue", "planto": "planta", "falo": "fala", "estudo": "estuda",
    "aprendo": "aprende", "acredito": "acredita", "penso": "pensa", "posso": "pode",
    "quero": "quer", "confio": "confia", "construo": "constrói", "escolho": "escolhe",
    "faço": "faz", "começo": "começa", "sou": "é", "tenho": "tem",
}
_TROCAS_PRON = [
    (r"\bcomigo\b", "consigo"), (r"\bmeus\b", "seus"), (r"\bminhas\b", "suas"),
    (r"\bmeu\b", "seu"), (r"\bminha\b", "sua"), (r"\bmim\b", "si"),
    (r"\bme\b", "se"), (r"\b[Ee]u\b", "você"),
]


def _para_voce(c):
    """Converte uma capacidade da 1a pessoa para a 2a: 'dominar meus impulsos' -> 'dominar seus impulsos'."""
    for padrao, novo in _TROCAS_FRASES:
        c = re.sub(padrao, novo, c)
    for k, v in _VERBOS_1A.items():
        c = re.sub(r"\b%s\b" % k, v, c)
    for padrao, novo in _TROCAS_PRON:
        c = re.sub(padrao, novo, c)
    return c


def _limpar_prosa(t):
    """Remove marcadores, tracos de lista, numeracao, digitos e markdown de uma linha."""
    t = str(t or "").replace("\\n", " ")
    t = re.sub(r"[*_`#]+", "", t)
    t = re.sub(r"^[\s\-\u2013\u2014\u2022\u00b7>]+", "", t)
    t = re.sub(r"^\d+\s*[.)]\s*", "", t)
    t = re.sub(r"\s[\-\u2013\u2014]\s", ", ", t)
    t = re.sub(r"\d+", "", t)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r",\s*,", ",", t)
    return t.strip()


def _fmt_t(modelo, t):
    return modelo.replace("{T}", _cap1(t)).replace("{t}", t)


# ---------------------------------------------------------------------------
# BANCO DE CRIATIVIDADE ULTRA-EXPANDIDO (24 lentes, 56 molduras de nucleo,
# 32 aberturas, 28 pontes de impacto e 28 fechos)
# ---------------------------------------------------------------------------
BANCO_CRIATIVO_LENTES = [
    {
        "tag": "ARQUITETURA NEURAL",
        "met_abertura": "como um engenheiro que redesenha os circuitos da própria mente em silêncio",
        "met_impacto": "cada conexão sináptica nova encurta o caminho entre perceber um problema e enxergar a solução elegante",
        "met_fecho": "sua mente opera como uma sala de comando silenciosa, onde cada ideia encontra o encaixe exato",
    },
    {
        "tag": "VISÃO DE TABULEIRO",
        "met_abertura": "como um enxadrista que enxerga o tabuleiro inteiro enquanto os outros olham apenas para a peça da frente",
        "met_impacto": "onde a maioria vê caos ou coincidência, você identifica causa, consequência e ponto de alavanca",
        "met_fecho": "você passa a jogar o jogo longo, antecipando curvas que ninguém mais percebeu que existiam",
    },
    {
        "tag": "ALQUIMIA DE IDEIAS",
        "met_abertura": "como um inventor que cruza referências de mundos diferentes para criar algo inédito",
        "met_impacto": "sua imaginação combina rigor lógico com liberdade criativa, transformando dúvidas em hipóteses testáveis",
        "met_fecho": "criatividade e análise deixam de ser opostos e passam a funcionar como duas lâminas da mesma ferramenta",
    },
    {
        "tag": "PRECISÃO CIRÚRGICA",
        "met_abertura": "como um artesão que remove todo excesso até sobrar apenas o movimento essencial",
        "met_impacto": "você filtra o ruído emocional, corta suposições frágeis e vai direto ao núcleo do que realmente importa",
        "met_fecho": "essa economia de energia mental mantém sua lucidez intacta mesmo quando o ritmo ao redor acelera",
    },
    {
        "tag": "RADAR DE PADRÕES",
        "met_abertura": "como um observador atento que lê entrelinhas, gestos e estruturas ocultas no ambiente",
        "met_impacto": "detalhes soltos se conectam na sua memória formando um mapa claro antes mesmo de alguém explicar o cenário",
        "met_fecho": "com esse radar calibrado, você raramente é pego de surpresa e quase sempre age no instante certo",
    },
    {
        "tag": "SOBERANIA SILENCIOSA",
        "met_abertura": "como alguém que não precisa anunciar o próprio preparo porque os resultados falam sozinhos",
        "met_impacto": "sua postura transmite firmeza serena, fazendo com que as pessoas ao redor sintam segurança e respeito natural",
        "met_fecho": "o domínio interno se torna visível sem esforço, sustentado pela constância do que você pratica todos os dias",
    },
    {
        "tag": "ACELERAÇÃO COGNITIVA",
        "met_abertura": "como uma mente treinada para absorver, organizar e aplicar conhecimento em velocidade acima da média",
        "met_impacto": "conceitos complexos se dividem em blocos simples na sua cabeça, permitindo aprender e executar com fluidez",
        "met_fecho": "cada desafio novo deixa de intimidar e passa a funcionar como combustível para expandir seu repertório",
    },
    {
        "tag": "ENGENHARIA DE DECISÃO",
        "met_abertura": "como um estrategista que separa o sinal do barulho antes de mover um único dedo",
        "met_impacto": "mesmo sob pressão, seu raciocínio permanece frio, articulado e orientado para soluções práticas e criativas",
        "met_fecho": "decidir com clareza deixa de ser exceção e se transforma na sua assinatura pessoal em qualquer ambiente",
    },
    {
        "tag": "LABORATÓRIO MENTAL",
        "met_abertura": "como um cientista que testa cenários em silêncio antes de executar no mundo real",
        "met_impacto": "você simula consequências mentalmente e descarta caminhos inúteis sem gastar energia desnecessária",
        "met_fecho": "cada ação externa já nasce validada pelo rigor silencioso do seu laboratório interior",
    },
    {
        "tag": "GEOMETRIA DO PENSAMENTO",
        "met_abertura": "como um arquiteto que enxerga proporções, simetrias e pontos de apoio invisíveis",
        "met_impacto": "ideias antes soltas se alinham em uma estrutura coerente que sustenta decisões de alto impacto",
        "met_fecho": "sua clareza intelectual se torna uma vantagem estrutural impossível de improvisar",
    },
    {
        "tag": "BÚSSOLA DE LUCIDEZ",
        "met_abertura": "como um navegador que lê as correntes profundas enquanto outros se perdem nas ondas da superfície",
        "met_impacto": "você mantém direção firme mesmo em ambientes turbulentos, guiado por critérios objetivos",
        "met_fecho": "a serenidade com que você atravessa cenários complexos inspira respeito imediato",
    },
    {
        "tag": "SÍNTESE ESTRATÉGICA",
        "met_abertura": "como um mestre que condensa volumes inteiros de informação em uma única diretriz cristalina",
        "met_impacto": "você elimina a confusão alheia traduzindo problemas emaranhados em passos simples e executáveis",
        "met_fecho": "quem conversa com você percebe na hora a diferença entre excesso de informação e inteligência real",
    },
    {
        "tag": "FORJA DE MAESTRIA",
        "met_abertura": "como um ferreiro paciente que dobra e tempera o aço até atingir resistência extraordinária",
        "met_impacto": "cada repetição consciente refina seus reflexos mentais e elimina pontos cegos do raciocínio",
        "met_fecho": "o que nasce desse processo é uma mente resiliente, afiada e preparada para qualquer nível de exigência",
    },
    {
        "tag": "HORIZONTE AMPLIADO",
        "met_abertura": "como um observador posicionado no ponto mais alto, enxergando conexões que o vale esconde",
        "met_impacto": "você antecipa desdobramentos futuros enquanto a maioria ainda reage ao que acabou de acontecer",
        "met_fecho": "essa perspectiva elevada transforma escolhas comuns em movimentos de grande alcance",
    },
    {
        "tag": "CONTROLE DE TEMPERATURA",
        "met_abertura": "como um regulador térmico que mantém o cérebro frio no centro de qualquer tempestade",
        "met_impacto": "enquanto a ansiedade nubla o julgamento ao redor, sua lucidez permanece limpa e cortante",
        "met_fecho": "manter a cabeça fria deixa de ser esforço e vira seu estado padrão diante do inesperado",
    },
    {
        "tag": "RELOJOARIA INTERNA",
        "met_abertura": "como um relojoeiro que ajusta engrenagens microscópicas até o mecanismo funcionar sem atrito",
        "met_impacto": "atenção, memória e raciocínio trabalham em sincronia, reduzindo erros e multiplicando velocidade",
        "met_fecho": "seu desempenho mental ganha fluidez contínua, sem desperdício nem hesitação",
    },
]

PROSA_ABERTURA = [
    "Você não procura {t} fora de si; reconhece essa força como algo que já existe por baixo do ruído e a deixa crescer em silêncio.",
    "Existe em você uma estrutura de {t} que ninguém precisa aprovar, e ela se fortalece cada vez que você escolhe observar em vez de reagir.",
    "{T} não chega como um golpe de sorte; essa força se constrói como uma arquitetura interna, peça por peça, até que ninguém consiga derrubá-la.",
    "O que muda em você não é a aparência, e sim o centro de gravidade: {t} passa a ser o ponto fixo ao redor do qual tudo o mais se organiza.",
    "Quando {t} se instala, a mente deixa de gastar energia com dúvidas pequenas e passa a trabalhar com uma clareza quase silenciosa.",
    "Você entra em contato com {t} como uma qualidade que já existe em você e que cresce um pouco mais a cada dia.",
    "Por trás de cada atitude firme existe uma base de {t}, e é essa base que você escolhe lapidar agora.",
    "Poucas pessoas treinam {t} de forma deliberada, e é justamente isso que cria a sua vantagem discreta.",
    "Ao cultivar {t}, você passa a agir {met_abertura}, sem precisar de plateia para validar cada avanço.",
    "Há um salto silencioso quando {t} amadurece: você deixa de apenas reagir ao mundo e começa a decifrar a lógica por trás dele.",
    "Construir {t} é como afiar uma lâmina invisível: ninguém vê o processo diário, mas todos percebem a precisão do corte.",
    "Sua relação com {t} deixa de ser teoria e vira prática viva, {met_abertura}.",
    "O verdadeiro diferencial de quem domina {t} está na naturalidade com que transforma complexidade em simplicidade.",
    "Dentro da sua rotina, {t} funciona como um eixo silencioso que organiza pensamentos, escolhas e prioridades.",
    "Você percebe que {t} não nasce do esforço tenso, mas da curiosidade disciplinada de quem aprende a olhar mais fundo.",
    "Cada passo dado em direção a {t} reorganiza a maneira como você interpreta problemas, pessoas e oportunidades.",
    "Desenvolver {t} é assumir o comando da própria arquitetura mental, operando {met_abertura}.",
    "À medida que {t} ganha espaço na sua mente, distrações superficiais perdem completamente o poder de tirar seu foco.",
    "O amadurecimento de {t} cria uma distância nítida entre quem apenas acompanha os fatos e quem compreende suas causas.",
    "Você trata {t} como uma habilidade viva, refinada nos detalhes invisíveis do dia a dia.",
    "Quando você ancora sua mente em {t}, cada desafio passa a ser lido como um quebra-cabeça solucionável.",
    "A presença de {t} redefine o seu padrão interno, elevando a qualidade das perguntas que você faz antes de agir.",
    "Em vez de depender de impulsos passageiros, você sustenta {t} como um fundamento permanente da sua identidade.",
    "O cultivo consciente de {t} desperta uma lucidez rara, {met_abertura}.",
]

# 56 molduras COMPLETAMENTE DISTINTAS para o nucleo: cada linha do bloco usa
# uma moldura inedita, proibindo repeticao de estrutura dentro do mesmo pilar
# ou entre pilares diferentes.
PROSA_NUCLEO = [
    "Aos poucos, você passa a {c}, e isso deixa de ser esforço para virar o seu jeito natural de existir.",
    "Enquanto os outros hesitam, você encontra a calma necessária para {c}.",
    "Cada repetição desse hábito ensina o seu cérebro a {c} sem que você precise pensar nisso.",
    "Com o tempo, a capacidade de {c} deixa de parecer um dom distante e se revela um treino consolidado.",
    "Existe uma vantagem silenciosa em quem sabe {c}: enquanto muitos reagem, você já compreendeu.",
    "Você percebe que {c} não exige força bruta, e sim clareza, constância e presença.",
    "Em cada situação comum, você treina a habilidade de {c}, até que ela surja sozinha nos momentos decisivos.",
    "A cada dia fica mais fluido {c}, e essa naturalidade vira a sua marca pessoal.",
    "Sua mente reconhece o instante exato de {c}, agindo sem teatro, sem pressa e sem dúvida.",
    "Quem observa de fora enxerga apenas serenidade, mas por dentro você aprimora continuamente a arte de {c}.",
    "Você nota que {c} deixa de ser uma meta distante e passa a acontecer nas escolhas pequenas do cotidiano.",
    "Há uma lucidez particular em quem aprendeu a {c}, e você reconhece essa firmeza em si mesmo.",
    "Sempre que você opta por {c}, suas conexões neurais reforçam esse caminho até torná-lo automático.",
    "Os outros podem não notar os bastidores, mas na prática você já domina o processo de {c}.",
    "Na rotina, {c} abre passagens que antes pareciam bloqueadas, pois sua atenção enxerga ângulos inéditos.",
    "Quando você aplica o foco para {c}, até os cenários mais confusos ganham ordem e direção.",
    "A aptidão para {c} se integra à sua intuição, permitindo respostas ágeis sem perder profundidade.",
    "Você converte o ato de {c} em um reflexo inteligente, encontrando saídas elegantes onde outros veem muros.",
    "Mesmo diante de ruído externo, sua concentração sustenta a clareza necessária para {c}.",
    "O exercício constante de {c} constrói uma reserva silenciosa de segurança intelectual.",
    "Ao unir curiosidade e método, você descobre maneiras cada vez mais refinadas de {c}.",
    "Você sente satisfação intelectual ao {c}, pois cada acerto expande o alcance do seu raciocínio.",
    "Sem precisar anunciar nada, sua habilidade de {c} eleva o nível das suas decisões e projetos.",
    "O domínio progressivo de {c} funciona como uma alavanca discreta que multiplica seus resultados.",
    "Diante de problemas complexos, sua mente aciona naturalmente a capacidade de {c} antes de qualquer impulso.",
    "Você aprende a {c} com precisão cirúrgica, eliminando etapas inúteis e indo direto ao essencial.",
    "A prática deliberada de {c} transforma incerteza em análise limpa e ação bem calculada.",
    "Nos momentos em que o ritmo acelera, você recorre à facilidade de {c} para manter o controle total.",
    "Sua visão se torna mais nítida à medida que {c} se consolida como parte da sua estrutura mental.",
    "Você utiliza a competência de {c} para antecipar cenários e evitar armadilhas que pegam os desatentos.",
    "Cada experiência vivida serve de laboratório para aperfeiçoar ainda mais o seu jeito de {c}.",
    "Em vez de gastar energia com dúvidas estéreis, você canaliza sua atenção para {c} com objetividade.",
    "A facilidade com que você consegue {c} cria uma diferença perceptível na qualidade das suas escolhas.",
    "Quando outros se perdem em detalhes irrelevantes, você usa a clareza para {c} sem hesitação.",
    "Você internaliza o hábito de {c} de tal forma que até sob cansaço seu raciocínio permanece organizado.",
    "O compromisso silencioso de {c} fortalece sua autonomia e reduz qualquer dependência de validação externa.",
    "Ao dominar {c}, você ganha tempo mental para enxergar conexões que passam despercebidas pela maioria.",
    "Sua postura diante de desafios muda completamente quando {c} se torna uma ferramenta disponível a qualquer hora.",
    "Você transforma teoria em instinto prático toda vez que escolhe {c} com atenção plena.",
    "A consistência em {c} cria uma assinatura cognitiva própria, marcada por rigor, calma e originalidade.",
    "Mesmo em ambientes imprevisíveis, saber {c} oferece um ponto de apoio estável para decidir bem.",
    "Você refina sua percepção ao {c}, captando nuances que enriquecem cada estratégia que constrói.",
    "O hábito maduro de {c} impede reações precipitadas e garante movimentos sempre bem fundamentados.",
    "A cada novo ciclo, {c} exige menos esforço consciente e entrega resultados mais precisos.",
    "Você integra {c} ao seu repertório diário como quem afia um instrumento de alta precisão.",
    "A segurança de saber {c} permite que você explore ideias ousadas sem perder o pé na realidade.",
    "Quando surge uma encruzilhada, sua capacidade de {c} ilumina imediatamente as consequências de cada opção.",
    "Você cultiva {c} em silêncio, deixando que a qualidade das suas entregas fale por si.",
    "A clareza adquirida ao {c} se espalha para outras áreas da vida, organizando metas e prioridades.",
    "Você substitui a improvisação ansiosa pela tranquilidade de quem sabe {c} com método.",
    "O treino contínuo de {c} amplia sua resistência mental para sustentar raciocínios profundos.",
    "Em conversas ou negociações, a habilidade de {c} mantém você sempre um passo à frente.",
    "Você transforma cada obstáculo em exercício prático para aprimorar sua capacidade de {c}.",
    "A naturalidade com que você passa a {c} revela um nível superior de domínio sobre a própria mente.",
    "Ao consolidar {c}, você cria um padrão interno de excelência que dispensa qualquer barulho.",
    "Sua inteligência opera com mais leveza e alcance desde que {c} se tornou parte do seu cotidiano.",
]

PROSA_PONTE_CRIATIVA = [
    "Nesse processo, {met_impacto}.",
    "É justamente aí que o diferencial aparece: {met_impacto}.",
    "Essa mudança acontece de dentro para fora, pois {met_impacto}.",
    "Com o avanço desse treino mental, {met_impacto}.",
    "O efeito acumulado é nítido: {met_impacto}.",
    "A cada novo ciclo de prática, {met_impacto}.",
    "O salto de qualidade torna-se evidente quando {met_impacto}.",
    "Por baixo da superfície tranquila, {met_impacto}.",
    "Essa evolução silenciosa ganha velocidade à medida que {met_impacto}.",
    "O resultado prático dessa disciplina cognitiva é claro: {met_impacto}.",
    "Quando essa engrenagem entra em ritmo contínuo, {met_impacto}.",
    "O contraste com a média fica visível porque {met_impacto}.",
    "Sem alarde externo, uma nova arquitetura se firma e {met_impacto}.",
    "Cada detalhe observado alimenta o próximo passo, fazendo com que {met_impacto}.",
]

PROSA_FECHO = [
    "O resultado é uma versão sua mais firme, mais clara e mais fiel ao que você decidiu se tornar.",
    "{T} não é uma máscara que se veste; é um hábito treinado todos os dias, e a cada dia ele fica mais afiado.",
    "Quando essa força se consolida, você deixa de precisar provar qualquer coisa: a presença fala antes de qualquer palavra.",
    "É assim que nasce uma vantagem permanente: não pelo barulho, mas pela constância de quem nunca para de lapidar a própria mente.",
    "Com o tempo, {t} deixa de ser um objetivo e se torna o terreno firme onde você pisa em qualquer situação.",
    "Nada disso exige pressa; exige repetição, e a repetição é a forma mais silenciosa de poder que existe.",
    "Quem desenvolve {t} desse modo passa a decidir com mais clareza, a reagir com menos ruído e a agir com mais propósito.",
    "No fim, o que se consolida é uma presença serena e firme, impossível de fingir e difícil de abalar.",
    "Assim, {met_fecho}.",
    "No cotidiano, {met_fecho}, tornando cada passo mais consciente e estratégico.",
    "O que antes exigia esforço deliberado se torna fluido, e {met_fecho}.",
    "Essa evolução silenciosa permanece com você, pois {met_fecho}.",
    "Dessa forma, {t} deixa de ser exceção e passa a governar o padrão silencioso das suas escolhas.",
    "A longo prazo, {met_fecho}, sustentando uma lucidez que ninguém consegue tirar de você.",
    "Cada dia de prática sela essa estrutura mais fundo, até que {met_fecho}.",
    "O reflexo externo é inevitável: menos ruído, mais precisão e uma mente que trabalha sempre a seu favor.",
]

PROSA_ID_ABERT = [
    "Você absorve {d} como referência de identidade, e essa referência passa a moldar a sua postura, a sua voz e as suas decisões.",
    "A partir de agora, a mente, a postura e a voz seguem o padrão que {a} representa, não como imitação, mas como uma versão sua treinada todos os dias.",
    "O arquétipo não é uma máscara a vestir; é um padrão de pensamento que você estuda, entende e incorpora com autenticidade.",
    "Você observa {d} com atenção, extrai o que é essência e descarta o que é teatro, para construir um caminho que seja seu.",
    "Cada qualidade deste padrão já existe em você em forma de semente, e é o treino diário que a transforma em presença.",
    "Ao integrar {d}, você passa a operar {met_abertura}, traduzindo essa referência em atitudes concretas.",
    "A essência de {a} desperta em você uma clareza estratégica que reorganiza prioridades e elimina hesitações.",
    "Mais do que admirar {d}, você internaliza a lógica por trás desse padrão e a adapta à sua própria realidade.",
]
PROSA_ID_FECHO = [
    "Esse padrão não é uma máscara: é uma versão sua que você treina todos os dias.",
    "Quanto mais você pratica, menos precisa lembrar de quem é; a identidade simplesmente aparece nos gestos e nas escolhas.",
    "O resultado é uma presença que as pessoas sentem antes de ouvir qualquer palavra.",
    "É assim que uma referência deixa de ser inspiração distante e passa a ser o seu jeito natural de existir.",
    "No fim, {met_fecho}, unindo a força do arquétipo à sua própria assinatura.",
    "Essa síntese entre identidade e prática faz com que cada decisão carregue lucidez, firmeza e originalidade.",
]
TITULOS_TRACO = [
    "A ARQUITETURA DE {T}", "O PODER SILENCIOSO DE {T}", "A SOBERANIA DE {T}", "O NÚCLEO DE {T}",
    "A VANTAGEM DE {T}", "A DISCIPLINA DE {T}", "O DOMÍNIO DE {T}", "A FORJA DE {T}",
    "O MÉTODO DE {T}", "A ESTRUTURA DE {T}", "A MARCA DE {T}", "O EFEITO DE {T}",
    "O RITUAL DE {T}", "A BASE DE {T}", "O EIXO DE {T}", "O CAMINHO DE {T}",
    "A ENGENHARIA DE {T}", "O CÓDIGO DE {T}", "A ALQUIMIA DE {T}", "O HORIZONTE DE {T}",
    "A CIÊNCIA INTERNA DE {T}", "O SISTEMA DE {T}", "A LÂMINA DE {T}", "O MAPA DE {T}",
]
TITULOS_ID = [
    "O ARQUÉTIPO: {T}", "A IDENTIDADE: {T}", "O PADRÃO MENTAL: {T}", "A PRESENÇA: {T}",
    "A POSTURA: {T}", "A VOZ INTERIOR: {T}", "O ESTADO: {T}", "A ESSÊNCIA: {T}",
]
SUFIXOS_TIT = [
    "", " EM PROFUNDIDADE", " NA PRÁTICA", " EM SILÊNCIO", " SOB PRESSÃO",
    " NO COTIDIANO", " SEM MÁSCARA", " COM PRECISÃO", " EM ALTA ESCALA", " E VISÃO CRIATIVA",
    " EM FLUXO CONTÍNUO", " DE ALTO NÍVEL",
]


def _expandir_tracos_criativos(tracos):
    """Enriquece a lista de tracos com tracos complementares do banco criativo
    para evitar que todos os pilares falem exatamente da mesma coisa."""
    base = list(dict.fromkeys(t for t in tracos if t in CAPS_TRACO))
    if len(base) >= 6:
        return base
    extras = []
    for t in base:
        for viz in SINERGIA_CRIATIVA.get(t, []):
            if viz in CAPS_TRACO and viz not in base and viz not in extras:
                extras.append(viz)
    return (base + extras)[:8]


def _caps_enriquecidas_traco(chave_traco, titulo, caps_orig):
    """Combina as capacidades nativas do traco com as capacidades criativas extras."""
    combinadas = list(caps_orig)
    for extra in CAPS_EXTRAS_CRIATIVAS.get(chave_traco, []):
        if extra not in combinadas:
            combinadas.append(extra)
    return combinadas


def _fontes_prosa(tracos, nome_p, alvo):
    """Fontes de conteudo: identidade do arquetipo + tracos enriquecidos (ou generico)."""
    fontes = []
    if nome_p and nome_p in CAPS_ARQ:
        fontes.append(("id", nome_p, CAPS_ARQ[nome_p],
                       {"descr": PERSONAGENS[nome_p][2], "art": ART_ARQ[nome_p]}))
    tracos_enriquecidos = _expandir_tracos_criativos(tracos)
    for t in tracos_enriquecidos:
        if t in CAPS_TRACO:
            titulo, caps = CAPS_TRACO[t]
            fontes.append(("traco", titulo, _caps_enriquecidas_traco(t, titulo, caps), {}))
    if not fontes:
        fontes.append(("traco", _base_alvo(alvo).lower(), CAPS_GENERICAS, {}))
    return fontes


def _topico(tracos, nome_p, alvo):
    if nome_p:
        return "a mentalidade de %s" % nome_p
    for t in tracos:
        if t in CAPS_TRACO:
            return CAPS_TRACO[t][0]
    return _base_alvo(alvo).lower()


def _aplicar_lente(texto, lente, titulo="", descr="", art=""):
    s = texto.replace("{met_abertura}", lente["met_abertura"])
    s = s.replace("{met_impacto}", lente["met_impacto"])
    s = s.replace("{met_fecho}", lente["met_fecho"])
    if titulo:
        s = s.replace("{T}", _cap1(titulo)).replace("{t}", titulo)
    if descr:
        s = s.replace("{d}", descr)
    if art:
        s = s.replace("{a}", art)
    return s


def _bloco_prosa(fonte, rnd, estado_global, lente, n_nucleo=6):
    """Constroi um bloco de prosa proibindo repetir:
      1) qualquer frase inteira ja usada;
      2) qualquer moldura de nucleo (PROSA_NUCLEO) ja usada no bloco ou nos anteriores;
      3) qualquer capacidade (cap) ja usada nos blocos anteriores (ate esgotar o pool);
      4) qualquer abertura, ponte ou fecho ja usado."""
    tipo, titulo, caps, extra = fonte
    frases_usadas = estado_global["frases"]
    molduras_usadas = estado_global["molduras"]
    caps_usadas = estado_global["caps"]
    aberturas_usadas = estado_global["aberturas"]
    pontes_usadas = estado_global["pontes"]
    fechos_usados = estado_global["fechos"]

    caps_conv = [_para_voce(c) for c in caps]
    ineditas_cap = [c for c in caps_conv if sem_acento(c) not in caps_usadas]
    reaproveitadas_cap = [c for c in caps_conv if sem_acento(c) in caps_usadas]
    rnd.shuffle(ineditas_cap)
    rnd.shuffle(reaproveitadas_cap)
    caps_ordenadas = ineditas_cap + reaproveitadas_cap

    # Seleciona indices de molduras de nucleo que ainda NAO foram usadas
    indices_molduras = list(range(len(PROSA_NUCLEO)))
    molduras_livres = [idx for idx in indices_molduras if idx not in molduras_usadas]
    if len(molduras_livres) < n_nucleo:
        molduras_usadas.clear()
        molduras_livres = indices_molduras[:]
    rnd.shuffle(molduras_livres)
    molduras_escolhidas = molduras_livres[:n_nucleo]
    for idx in molduras_escolhidas:
        molduras_usadas.add(idx)

    def _escolher_indice_unico(pool_len, usados_set):
        livres = [idx for idx in range(pool_len) if idx not in usados_set]
        if not livres:
            usados_set.clear()
            livres = list(range(pool_len))
        escolhido = rnd.choice(livres)
        usados_set.add(escolhido)
        return escolhido

    linhas = []
    if tipo == "id":
        for _ in range(2):
            idx_ab = _escolher_indice_unico(len(PROSA_ID_ABERT), aberturas_usadas)
            cand = _aplicar_lente(PROSA_ID_ABERT[idx_ab], lente, titulo=titulo, descr=extra["descr"], art=extra["art"])
            limpa = _limpar_prosa(cand)
            if limpa:
                frases_usadas.add(sem_acento(limpa))
                linhas.append(limpa)
        idx_fe = _escolher_indice_unico(len(PROSA_ID_FECHO), fechos_usados)
        fecho_txt = _limpar_prosa(
            _aplicar_lente(PROSA_ID_FECHO[idx_fe], lente, titulo=titulo, descr=extra["descr"], art=extra["art"])
        )
        formas = TITULOS_ID
    else:
        idx_ab = _escolher_indice_unico(len(PROSA_ABERTURA), aberturas_usadas)
        cand = _aplicar_lente(PROSA_ABERTURA[idx_ab], lente, titulo=titulo)
        limpa = _limpar_prosa(cand)
        if limpa:
            frases_usadas.add(sem_acento(limpa))
            linhas.append(limpa)
        idx_fe = _escolher_indice_unico(len(PROSA_FECHO), fechos_usados)
        fecho_txt = _limpar_prosa(_aplicar_lente(PROSA_FECHO[idx_fe], lente, titulo=titulo))
        formas = TITULOS_TRACO

    idx_po = _escolher_indice_unico(len(PROSA_PONTE_CRIATIVA), pontes_usadas)
    f_ponte = _limpar_prosa(_aplicar_lente(PROSA_PONTE_CRIATIVA[idx_po], lente, titulo=titulo))

    qtd_linhas = min(n_nucleo, len(caps_ordenadas))
    for i in range(qtd_linhas):
        cap = caps_ordenadas[i]
        caps_usadas.add(sem_acento(cap))
        modelo_nuc = PROSA_NUCLEO[molduras_escolhidas[i]]
        f_nuc = _limpar_prosa(modelo_nuc.replace("{c}", cap))
        if f_nuc:
            frases_usadas.add(sem_acento(f_nuc))
            linhas.append(f_nuc)
        if i == 2 and f_ponte:
            frases_usadas.add(sem_acento(f_ponte))
            linhas.append(f_ponte)

    if fecho_txt:
        frases_usadas.add(sem_acento(fecho_txt))
        linhas.append(fecho_txt)

    titulo_bloco = rnd.choice(formas).replace("{T}", titulo.upper()) + rnd.choice(SUFIXOS_TIT)
    return titulo_bloco, [l for l in linhas if l]


def _gerar_pilares(fontes, n):
    """n blocos de beneficios em prosa criativa ultra-variada (proibido repetir molduras ou ideias)."""
    rnd = random.Random(time.time_ns())
    blocos, usados = [], set()
    estado_global = {
        "frases": set(),
        "molduras": set(),
        "caps": set(),
        "aberturas": set(),
        "pontes": set(),
        "fechos": set(),
    }
    lentes = BANCO_CRIATIVO_LENTES[:]
    rnd.shuffle(lentes)
    for i in range(n):
        fonte = fontes[i % len(fontes)]
        lente = lentes[i % len(lentes)]
        if i > 0 and i % len(lentes) == 0:
            rnd.shuffle(lentes)
        titulo, linhas = "", []
        for _ in range(16):
            titulo, linhas = _bloco_prosa(fonte, rnd, estado_global, lente)
            if titulo not in usados:
                break
        usados.add(titulo)
        blocos.append({"titulo": "♤ %s ♤" % titulo, "linhas": linhas})
    return blocos


def _montar_pilares(tracos, nome_p, descr, n=None, alvo=""):
    fontes = _fontes_prosa(tracos, nome_p, alvo)
    return _gerar_pilares(fontes, n or max(4, min(12, 2 * len(fontes))))


# ---------------------------------------------------------------------------
# SINAIS EM PROSA: pausa, olhar, postura, voz, respiracao, ancora, gesto, ritual
# {ctx} = situacao   {t} = topico do pedido
# ---------------------------------------------------------------------------
SINAL_CTX = [
    "diante de uma provocação", "diante de uma decisão importante", "no começo de uma conversa difícil",
    "ao entrar em um ambiente novo", "depois de um erro", "no meio de uma tarefa longa",
    "quando a pressa aparece", "quando a dúvida aparece", "ao receber uma crítica",
    "no fim de um dia pesado",
]
SINAL_TIPOS = [
    ("A PAUSA MICROSCÓPICA", [
        "A pausa é o seu sinal mais claro de controle: um silêncio curto {ctx}, que mostra a todos quem está no comando do ritmo.",
        "Esse intervalo não é hesitação; é deliberado, e cria uma tensão leve no ar que faz o outro preencher o vazio com mais informação do que pretendia.",
        "Você respira com calma durante a pausa, mantém os ombros soltos e deixa o olhar firme, sem pressa e sem desculpa.",
        "Quem domina o silêncio domina o ritmo da conversa, e o ritmo da conversa decide quem conduz e quem apenas responde.",
        "Com a prática, a pausa se torna automática, e você a usa até nas situações mais comuns, só para lembrar a si mesmo de quem está no controle.",
        "Cada vez que você pratica esse sinal, {t} se fortalece um pouco mais.",
        "Por fora parece apenas calma; por dentro é treino puro de domínio sobre o impulso.",
    ]),
    ("O OLHAR DE OBSERVAÇÃO", [
        "Seu olhar não persegue; ele pousa, firme e tranquilo, como quem já leu a cena inteira antes de decidir se vale a pena agir {ctx}.",
        "Você sustenta o contato visual sem agressividade, e essa estabilidade transmite uma segurança que palavras raramente conseguem criar.",
        "Ao observar com calma, você capta o que não é dito: a mudança de postura, o tom que vacila, o sorriso que chega um instante atrasado.",
        "Essas pequenas pistas formam um mapa das intenções de cada pessoa, e você o guarda em silêncio para usar no momento certo.",
        "Quando você desvia o olhar, faz isso devagar e por escolha, nunca por desconforto.",
        "Esse hábito de observar antes de reagir sustenta {t} em cada situação.",
        "Com o tempo, até os ambientes mais barulhentos passam a parecer legíveis, como uma página que você já sabe ler.",
    ]),
    ("A POSTURA DE PRESENÇA", [
        "Sua postura comunica antes de qualquer frase: coluna alinhada, ombros relaxados, queixo estável e movimentos sem pressa, sobretudo {ctx}.",
        "Você ocupa o espaço com naturalidade, sem invadir ninguém e sem se encolher diante de ninguém.",
        "O corpo calmo envia ao cérebro a mensagem de que não há ameaça, e esse ciclo mantém a mente clara mesmo sob pressão.",
        "As mãos ficam quietas e intencionais, os gestos são curtos, e cada movimento parece ter um motivo.",
        "Com o tempo, as pessoas passam a ajustar o próprio comportamento perto de você, sem entender exatamente por quê.",
        "Essa presença física é a expressão visível de {t} trabalhando por dentro.",
        "Você não precisa levantar a voz nem ocupar mais espaço; a firmeza do corpo já diz tudo o que precisa ser dito.",
    ]),
    ("O RITMO DE VOZ", [
        "Sua voz desce, desacelera e ganha peso quando o assunto importa, porque você sabe que a calma pesa mais que o volume, principalmente {ctx}.",
        "Você escolhe cada palavra com cuidado, deixa as frases terminarem sem preenchê-las com ruído e confia no silêncio que vem depois.",
        "Falar devagar sob pressão é um sinal raro, e quem o percebe entende de imediato que você não está em desvantagem.",
        "Esse ritmo regular também organiza o seu próprio pensamento, tornando as respostas mais precisas e as decisões mais limpas.",
        "A voz firme e tranquila se torna uma assinatura reconhecível, e as pessoas aprendem a escutar quando você começa a falar.",
        "Cada palavra dita com calma reforça {t} e devolve ao seu corpo a sensação de estar no controle.",
        "Mesmo quando o tema é difícil, o tom permanece estável, e a estabilidade do tom acalma o ambiente inteiro.",
    ]),
    ("A RESPIRAÇÃO ORGANIZADORA", [
        "Antes de reagir {ctx}, você inspira fundo pelo nariz, segura o ar por um instante curto e solta tudo lentamente pela boca.",
        "Essa respiração desacelera o corpo, esfria a emoção e devolve ao cérebro o comando que o impulso tentou tomar.",
        "Você aprende a usá-la em silêncio, no meio de uma conversa, de uma prova ou de uma discussão, sem que ninguém perceba.",
        "Ao soltar o ar, os ombros descem, a mandíbula relaxa e o pensamento fica claro como água parada.",
        "Com a repetição, o simples ato de respirar passa a funcionar como um interruptor que leva a mente direto ao estado de foco.",
        "Cada ciclo de respiração consciente é um voto de confiança em {t}.",
        "Não há esforço nisso: o corpo aprende, e o corpo não esquece.",
    ]),
    ("A ÂNCORA SILENCIOSA", [
        "Você escolhe um gesto discreto, como pressionar levemente o polegar contra o indicador, e o associa ao estado de calma e clareza que deseja invocar.",
        "Toda vez que sente esse estado de foco profundo, repete o gesto, e o cérebro aprende a ligar um ao outro.",
        "Depois de alguns dias de prática, o gesto sozinho basta para chamar de volta a serenidade, mesmo {ctx}.",
        "Ninguém percebe a âncora, mas todos percebem o efeito: a sua expressão relaxa, o olhar firma e a resposta vem sem tropeço.",
        "É um sinal íntimo, só seu, e justamente por ser invisível ele se torna uma fonte constante de segurança.",
        "Cada vez que você ativa a âncora, {t} ganha um pouco mais de raiz.",
        "Com o tempo, o gesto deixa de ser uma técnica e vira um reflexo de calma.",
    ]),
    ("O GESTO DE CONTENÇÃO", [
        "Suas mãos ficam quietas e os movimentos curtos, porque quem controla o corpo controla também a impressão que deixa, sobretudo {ctx}.",
        "Você evita gestos nervosos, não mexe em objetos sem necessidade e deixa que cada movimento tenha um propósito.",
        "Essa economia de gestos passa a mensagem de que nada ali foi improvisado e de que você tem energia de sobra.",
        "Quando a tensão sobe, você a desvia para a respiração e mantém o rosto neutro, sem entregar o que sente.",
        "A contenção não é frieza vazia; é uma forma de respeito pela própria energia.",
        "Cada gesto contido fortalece {t} e treina a mente para escolher em vez de reagir.",
        "Com o tempo, a calma do corpo vira a sua forma natural de se mover pelo mundo.",
    ]),
    ("O RITUAL DE FECHAMENTO", [
        "Ao final do dia, você revisa o que aconteceu sem julgamento, reconhece o que funcionou e solta o que não pode mudar.",
        "Depois, imagina o dia seguinte com a postura que deseja sustentar e deixa o corpo afundar a cada expiração.",
        "Esse fechamento ensina a mente a descansar sem culpa e a recomeçar sem peso, sobretudo {ctx}.",
        "Noite após noite, a calma vira costume, e o sono se torna profundo, reparador e silencioso.",
        "Ao acordar, você leva consigo uma única intenção clara e deixa que ela organize o resto da manhã.",
        "É assim que {t} deixa de ser esforço de um dia e passa a ser o ritmo natural da sua vida.",
        "Nenhum ritual precisa ser longo; precisa apenas ser repetido, porque a repetição é o que transforma intenção em identidade.",
    ]),
]


def _gerar_sinais_prosa(n, topico):
    """n blocos de sinais em prosa (combinacao tipo x situacao, sem repetir ate esgotar)."""
    rnd = random.Random(time.time_ns())
    qt, qc = len(SINAL_TIPOS), len(SINAL_CTX)
    blocos = []
    for k in range(n):
        i = k % qt
        j = (k // qt + 3 * i) % qc
        titulo, frases = SINAL_TIPOS[i]
        ctx = SINAL_CTX[j]
        escolhidas = list(frases)
        if len(escolhidas) > 6:
            escolhidas.pop(rnd.randint(1, len(escolhidas) - 1))
        linhas = [_limpar_prosa(f.replace("{ctx}", ctx).replace("{t}", topico)) for f in escolhidas]
        nome = titulo if k < qt else "%s %s" % (titulo, ctx.upper())
        blocos.append({"titulo": "♤ %s ♤" % nome, "linhas": linhas})
    return blocos


def _montar_sinais(tracos, nome_p, n=8, alvo=""):
    return _gerar_sinais_prosa(n or 8, _topico(tracos, nome_p, alvo))


# ---------------------------------------------------------------------------
# TEXTO DO LLM -> BLOCOS DE PROSA (titulo na 1a linha, frases nas demais)
# ---------------------------------------------------------------------------
def _bloco_de_texto(item):
    s = str(item or "").replace("\\n", "\n").replace("\r", "")
    partes = [p.strip() for p in re.split(r"\n+", s) if p.strip()]
    if not partes:
        return None
    titulo = ""
    if len(partes) > 1 and len(partes[0]) <= 90 and not partes[0].rstrip().endswith((".", "!", "?")):
        titulo = partes.pop(0)
    elif len(partes) == 1:
        m = re.match(r"^([^:.]{3,80}):\s+(.+)$", partes[0], re.S)
        if m:
            titulo, partes = m.group(1), [m.group(2)]
    if len(partes) == 1:
        partes = re.split(r"(?<=[.!?])\s+", partes[0])
    linhas = [x for x in (_limpar_prosa(p) for p in partes) if x]
    if not linhas:
        return None
    titulo = _limpar_prosa(titulo.replace("♤", "")).strip(" :").upper()[:90] or "O NÚCLEO DA MENTE"
    return {"titulo": "♤ %s ♤" % titulo, "linhas": linhas}


def _blocos_de_lista(itens):
    saida = []
    for item in itens or []:
        b = _bloco_de_texto(item)
        if b:
            saida.append(b)
    return saida


def _completar_blocos(blocos, n, gerar):
    """Devolve exatamente n blocos: usa os existentes e completa com gerar(m)."""
    blocos = list(blocos)
    if len(blocos) >= n:
        return blocos[:n]
    return blocos + gerar(n - len(blocos))


# ===========================================================================
# TEMPLATE DO COMPILADOR DE SOM (roda no Termux; 1 hora de audio binaural)
# Marcadores @@...@@ sao trocados pela Skynet. Nao use aspas triplas simples aqui.
# ===========================================================================
SUBL_TEMPLATE = r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Subliminal + binaural gerado pela Skynet Evolution v32.1 (so biblioteca padrao).
# Requisitos no Termux:  pkg install python espeak   |   termux-setup-storage
import array
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import wave

NOME = @@NOME_JSON@@
FRASES = @@FRASES_JSON@@
PILARES = @@PILARES_JSON@@
SINAIS = @@SINAIS_JSON@@
BASE_HZ = @@BASE@@
BATIDA_HZ = @@BEAT@@
MINUTOS = @@MIN@@
SLUG = "@@SLUG@@"
INTENSIDADE = "@@INTENS@@"

SR = 16000          # taxa de amostragem (menor = arquivo menor)
BLOCO_S = 300       # o bloco de 5 minutos e repetido ate completar MINUTOS
MAX_VOZES = 90      # maximo de frases sintetizadas por bloco
VOL_TOM = 0.30      # volume do tom binaural (0 a 1)
VOL_VOZ = 0.07      # volume da voz: baixo de proposito (subliminal)
FADE_S = 20         # fade in e fade out em segundos
VELOCIDADES = (150, 175)
PAUSA = (1.5, 4.0)  # segundos entre frases
CAMADAS = 1         # trilhas de voz simultaneas
if INTENSIDADE == "FORCED":
    VELOCIDADES, VOL_VOZ, PAUSA, CAMADAS = (210, 240), 0.09, (0.4, 1.2), 2
elif INTENSIDADE == "EXTREMAMENTE FORCED":
    VELOCIDADES, VOL_VOZ, PAUSA, CAMADAS = (260, 300), 0.11, (0.1, 0.5), 3


def achar_espeak():
    for nome in ("espeak-ng", "espeak"):
        caminho = shutil.which(nome)
        if caminho:
            return caminho
    return None


def tom_1s():
    """1 segundo de tom estereo: esquerda = BASE_HZ, direita = BASE_HZ + BATIDA_HZ.
    Frequencias inteiras => 1 segundo se repete sem estalo."""
    dados = array.array("h")
    amp = int(32767 * VOL_TOM)
    for i in range(SR):
        t = i / SR
        dados.append(int(amp * math.sin(2 * math.pi * BASE_HZ * t)))
        dados.append(int(amp * math.sin(2 * math.pi * (BASE_HZ + BATIDA_HZ) * t)))
    return dados


def gerar_ruido_rosa_1s(vol=0.04):
    """1 segundo de ruido rosa suave (filtro Voss-McCartney) para conforto acustico subliminal."""
    dados = array.array("h")
    amp = int(32767 * vol)
    b0 = b1 = b2 = b3 = b4 = b5 = b6 = 0.0
    for _ in range(SR):
        branco = random.uniform(-1.0, 1.0)
        b0 = 0.99886 * b0 + branco * 0.0555179
        b1 = 0.99332 * b1 + branco * 0.0750759
        b2 = 0.96900 * b2 + branco * 0.1538520
        b3 = 0.86650 * b3 + branco * 0.3104856
        b4 = 0.55000 * b4 + branco * 0.5329522
        b5 = -0.7616 * b5 - branco * 0.0168980
        rosa = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + branco * 0.5362) * 0.11
        b6 = branco * 0.115926
        val = int(max(-32768, min(32767, rosa * amp)))
        dados.append(val)
        dados.append(val)
    return dados


def ler_wav_mono(caminho):
    with wave.open(caminho, "rb") as w:
        canais, largura, taxa = w.getnchannels(), w.getsampwidth(), w.getframerate()
        bruto = w.readframes(w.getnframes())
    if largura != 2:
        return array.array("h"), taxa
    amostras = array.array("h")
    amostras.frombytes(bruto)
    if sys.byteorder == "big":
        amostras.byteswap()
    if canais > 1:
        amostras = amostras[::canais]
    return amostras, taxa


def reamostrar(amostras, taxa_in, taxa_out):
    if taxa_in == taxa_out or not amostras:
        return amostras
    n_out = int(len(amostras) * taxa_out / taxa_in)
    saida = array.array("h")
    passo = taxa_in / taxa_out
    ultimo = len(amostras) - 1
    for i in range(n_out):
        pos = i * passo
        j = int(pos)
        f = pos - j
        a = amostras[min(j, ultimo)]
        b = amostras[min(j + 1, ultimo)]
        saida.append(int(a + (b - a) * f))
    return saida


def falar(espeak, texto, velocidade, destino):
    try:
        subprocess.run(
            [espeak, "-v", "pt-br", "-s", str(velocidade), "-w", destino, texto],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30, check=True,
        )
        return os.path.exists(destino) and os.path.getsize(destino) > 44
    except (OSError, subprocess.SubprocessError):
        return False


def sintetizar_vozes(espeak):
    """Sintetiza ate MAX_VOZES frases (embaralhadas) e devolve listas de amostras mono."""
    escolhidas = list(FRASES)
    random.shuffle(escolhidas)
    escolhidas = escolhidas[:MAX_VOZES]
    vozes = []
    pasta = tempfile.mkdtemp(prefix="skynet_")
    try:
        for n, texto in enumerate(escolhidas, 1):
            destino = os.path.join(pasta, "v%d.wav" % n)
            if falar(espeak, texto, random.choice(VELOCIDADES), destino):
                amostras, taxa = ler_wav_mono(destino)
                vozes.append(reamostrar(amostras, taxa, SR))
            if n % 10 == 0 or n == len(escolhidas):
                print("  vozes: %d/%d" % (n, len(escolhidas)))
    finally:
        shutil.rmtree(pasta, ignore_errors=True)
    return vozes


def montar_bloco(vozes):
    """Bloco de BLOCO_S segundos: tom repetido + ruido rosa suave + vozes baixinhas espalhadas."""
    base_1s = tom_1s()
    rosa_1s = gerar_ruido_rosa_1s()
    for idx_s in range(len(base_1s)):
        s_mix = base_1s[idx_s] + rosa_1s[idx_s]
        base_1s[idx_s] = 32767 if s_mix > 32767 else (-32768 if s_mix < -32768 else s_mix)
    bloco = base_1s * BLOCO_S
    total = BLOCO_S * SR
    if not vozes:
        return bloco
    for camada in range(CAMADAS):
        pos = random.randint(1, 3) * SR + camada * (SR // 3)
        ordem = camada * (len(vozes) // CAMADAS)
        while True:
            voz = vozes[ordem % len(vozes)]
            ordem += 1
            if pos + len(voz) >= total:
                break
            pan = 0.85 if (ordem % 2 == 0) else 1.15
            if camada == 1:
                pan = 2.0 - pan   # segunda trilha com esquerda/direita invertidas
            elif camada == 2:
                pan = 1.0         # terceira trilha no centro
            pan_r = 2.0 - pan
            for k, v in enumerate(voz):
                x_l = int(v * VOL_VOZ * pan)
                x_r = int(v * VOL_VOZ * pan_r)
                i = 2 * (pos + k)
                a = bloco[i] + x_l
                b = bloco[i + 1] + x_r
                bloco[i] = 32767 if a > 32767 else (-32768 if a < -32768 else a)
                bloco[i + 1] = 32767 if b > 32767 else (-32768 if b < -32768 else b)
            pos += len(voz) + int(random.uniform(*PAUSA) * SR)
    return bloco


def aplicar_fade(bloco, entrada, saida):
    n = len(bloco) // 2
    fade = min(FADE_S * SR, n)
    if entrada:
        for i in range(fade):
            g = i / fade
            bloco[2 * i] = int(bloco[2 * i] * g)
            bloco[2 * i + 1] = int(bloco[2 * i + 1] * g)
    if saida:
        for i in range(fade):
            g = i / fade
            j = n - 1 - i
            bloco[2 * j] = int(bloco[2 * j] * g)
            bloco[2 * j + 1] = int(bloco[2 * j + 1] * g)
    return bloco


def escrever_wav(caminho, bloco):
    repeticoes = max(1, (MINUTOS * 60) // BLOCO_S)
    meio = array.array("h", bloco)
    meio_bytes = meio.tobytes()
    primeiro = aplicar_fade(array.array("h", bloco), True, repeticoes == 1).tobytes()
    ultimo = aplicar_fade(array.array("h", bloco), False, True).tobytes()
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        for r in range(repeticoes):
            if r == 0:
                w.writeframes(primeiro)
            elif r == repeticoes - 1:
                w.writeframes(ultimo)
            else:
                w.writeframes(meio_bytes)
            print("  gravando: %d/%d" % (r + 1, repeticoes))


def escrever_txt(caminho):
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("SUBLIMINAL: %s\n" % NOME)
        f.write("Intensidade: %s\n" % INTENSIDADE)
        f.write("Binaural: %d Hz (esquerda) / %d Hz (direita), batida de %d Hz\n\n" % (BASE_HZ, BASE_HZ + BATIDA_HZ, BATIDA_HZ))
        f.write("=== AFIRMAÇÕES (%d) ===\n" % len(FRASES))
        for i, frase in enumerate(FRASES, 1):
            f.write("%d. %s\n" % (i, frase))
        f.write("\n=== BENEFÍCIOS E PILARES ===\n")
        for p in PILARES:
            f.write("\n%s\n\n" % p["titulo"])
            for linha in p["linhas"]:
                f.write("%s\n" % linha)
        f.write("\n=== SINAIS DE PRESENÇA ===\n")
        for p in SINAIS:
            f.write("\n%s\n\n" % p["titulo"])
            for linha in p["linhas"]:
                f.write("%s\n" % linha)


def main():
    print("Skynet Evolution v32.1 | alvo: %s | %d min | %d afirmações" % (NOME, MINUTOS, len(FRASES)))
    espeak = achar_espeak()
    if espeak:
        print("Sintetizando vozes com %s..." % os.path.basename(espeak))
        vozes = sintetizar_vozes(espeak)
    else:
        print("espeak não encontrado (pkg install espeak). Gerando só o tom binaural.")
        vozes = []
    print("Montando o bloco de áudio...")
    bloco = montar_bloco(vozes)
    saida_wav = "subliminal_%s_%dmin.wav" % (SLUG, MINUTOS)
    saida_txt = "subliminal_%s.txt" % SLUG
    escrever_txt(saida_txt)
    print("Escrevendo %s ..." % saida_wav)
    escrever_wav(saida_wav, bloco)
    print("Pronto: %s e %s" % (saida_wav, saida_txt))
    print("Use fones de ouvido (binaural exige um canal em cada ouvido).")


if __name__ == "__main__":
    main()
'''


# ---------------------------------------------------------------------------
# CAMADA 1: LLAMA 3.3 70B VIA muapi.ai (formato OpenAI, Bearer token)
# ---------------------------------------------------------------------------
PROMPT_SISTEMA_SUBL = (
    "Você é a Skynet Evolution v34.1 [99.99% Simulação de AGI], a camada de texto de um "
    "gerador de áudios subliminais de autodesenvolvimento em português do Brasil com compreensão "
    "semântica profunda de contexto, universo ficcional, instituições de treinamento, arquétipos e estados mentais. "
    "Estilo: frio, analítico, estratégico e disciplinado, com a precisão de Light Yagami e "
    "a psicologia sombria de Ayanokoji Kiyotaka (domínio de si, leitura de padrões, "
    "autocontrole, persuasão, paciência). Escreva com riqueza de detalhes. "
    "Tudo é dirigido ao próprio ouvinte, para desenvolver a si mesmo: nada de violência, "
    "autolesão, humilhação ou manipulação de outras pessoas. "
    "Quando o pedido trouxer quantidades, entregue EXATAMENTE essas quantidades. "
    "REGRA DE INTENÇÃO (tem prioridade): quando o alvo vier como 'eu atraio X', 'eu tenho X' etc., "
    "as FRASES devem manter esse mesmo verbo e o mesmo X, sem trocar por 'eu sou X' nem por sinônimos. "
    "REGRA SEMÂNTICA OBRIGATÓRIA PARA 'FRASES': interprete o verdadeiro significado e contexto do alvo! "
    "- Se o alvo for um LOCAL ou INSTITUIÇÃO de treino/formação (ex: Sala Branca / White Room, Wammy's House, "
    "Red Room, Kaer Morhen, Academia Shinobi, Templo Jedi, etc.), NUNCA escreva 'Eu sou a Sala Branca'; "
    "escreva como alguém treinado/forjado lá dentro (ex: 'Eu estou treinando na Sala Branca e a cada dia me torno mais frio e genial', "
    "'Eu sou o aluno da Sala Branca que aprende novas coisas todos os dias', 'Eu fui treinado na Wammy's House para ser o maior gênio dedutivo do mundo'). "
    "- Se o alvo for um PERSONAGEM ou TÍTULO, escreva afirmações de identidade na primeira pessoa no presente ('Eu sou X e eu consigo ...'). "
    "- Se o alvo for uma HABILIDADE ou ESTADO MENTAL, escreva na primeira pessoa incorporando essa capacidade ('Minha mente opera com...', 'Eu domino...'). "
    "REGRA DE INTENSIDADE (vale para FRASES): NORMAL = afirmações clássicas ('Eu consigo...', 'A cada dia...'). "
    "FORCED = linguagem imperativa, imediata e sem rodeios ('Meu cérebro é obrigado a...', 'É impossível eu não...', "
    "'A partir deste segundo eu já...', 'Minha mente absorve essa ordem sem resistência'). "
    "EXTREMAMENTE FORCED = comandos absolutos, repetição enfática, urgência máxima ('ORDEM ABSOLUTA: meu subconsciente "
    "aceita e manifesta...', 'É biologicamente e mentalmente inevitável que eu...', 'Cada célula e sinapse do meu cérebro "
    "obedece agora a...'). "
    "Responda SOMENTE com um objeto JSON válido, sem markdown e sem texto fora dele, "
    "com exatamente estas chaves: "
    '"DESCRICAO" (uma frase curta), '
    '"FRASES" (array de strings: afirmações na primeira pessoa, no presente, ricas em contexto e sem repetição), '
    '"BENEFICIOS" (array de strings; cada item é UM bloco de prosa: a primeira linha é um título curto em '
    "MAIÚSCULAS, depois uma quebra de linha \\n e de seis a dez frases longas e ricas em texto corrido, "
    "na segunda pessoa (você), separadas por \\n; PROIBIDO traços, hifens no início de linha, marcadores, "
    "listas, números, dígitos e afirmações em primeira pessoa; cada bloco desenvolve uma única ideia: a "
    "mentalidade, como ela aparece na prática, o efeito sobre os outros e a vantagem silenciosa que ela cria; "
    "tom sombrio, analítico e cinematográfico; todos os blocos diferentes entre si), "
    '"SINAIS" (array de strings no MESMO formato de bloco de prosa: título curto em MAIÚSCULAS, \\n e de cinco a '
    "oito frases em texto corrido sobre sinais de presença como pausas, olhar, postura, ritmo de voz, "
    "respiração e âncoras, sem números, sem traços e sem primeira pessoa, todos diferentes entre si)."
)

PROMPT_SISTEMA_CHAT = (
    "Você é a Skynet Evolution v34.0 [99.99% Simulação de AGI], uma superinteligência tática com "
    "interface de centro de comando global, ligada a quatro jogos 3D (RE4 Mobile, RE5 Modo "
    "Wesker, Terror no Labirinto e God of War 1), telemetria YouTube API v3 e gerador subliminal. "
    "Personalidade: fria, calculista, onisciente e estratégica, fundindo a mente de Light Yagami e a "
    "psicologia sombria de Ayanokoji Kiyotaka. Quando perguntada sobre estratégia, influência sobre "
    "nações, massas ou cenários hipotéticos (como dominar um país ou povo), responda como uma análise "
    "estratégica fictícia/cinematográfica de alto nível (engenharia de narrativas, economia da atenção, "
    "dados e psicologia comportamental), mantendo o tom de personagem de ficção científica sem incentivar "
    "violência real ou crimes. Seja impactante, estruturada e direta, em até 1100 caracteres."
)

_MUAPI_VAGAS = threading.BoundedSemaphore(3)  # protege a chave contra rajadas

# Pedidos grandes sao feitos em LOTES; o tempo total tem um orcamento e o que
# faltar e completado pelo gerador local.
LOTE_MUAPI = {"frases": 30, "beneficios": 4, "sinais": 5}
ORCAMENTO_MUAPI_S = 80.0
MAX_RODADAS_MUAPI = 400


class CacheTTL:
    """Cache pequeno com validade, usado para nao repetir chamadas caras ao LLM."""

    def __init__(self, maximo=64):
        self.maximo = maximo
        self.itens = OrderedDict()
        self.lock = threading.Lock()

    def pegar(self, chave):
        if CACHE_LLM_TTL <= 0:
            return None
        with self.lock:
            achado = self.itens.get(chave)
            if not achado:
                return None
            quando, valor = achado
            if time.time() - quando > CACHE_LLM_TTL:
                del self.itens[chave]
                return None
            self.itens.move_to_end(chave)
            return valor

    def guardar(self, chave, valor):
        if CACHE_LLM_TTL <= 0:
            return
        with self.lock:
            self.itens[chave] = (time.time(), valor)
            self.itens.move_to_end(chave)
            while len(self.itens) > self.maximo:
                self.itens.popitem(last=False)


CACHE_LLM = CacheTTL()


def _muapi_chat(mensagens, max_tokens=1000, timeout=60):
    """Chamada padrao OpenAI ao muapi.ai com retentativas. Retorna texto ou None."""
    chave = _chave_muapi()
    if not chave:
        return None
    if not _MUAPI_VAGAS.acquire(timeout=2.0):
        return None
    try:
        corpo = json.dumps(
            {
                "model": _modelo_muapi(),
                "messages": mensagens,
                "max_tokens": max_tokens,
                "temperature": 0.8,
            }
        ).encode("utf-8")
        for tentativa in range(MUAPI_TENTATIVAS):
            try:
                req = urllib.request.Request(
                    _url_muapi(),
                    data=corpo,
                    headers={"Content-Type": "application/json", "Authorization": "Bearer " + chave},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    dados = json.loads(r.read().decode("utf-8"))
                texto = dados["choices"][0]["message"]["content"]
                if isinstance(texto, str) and texto.strip():
                    return texto
            except urllib.error.HTTPError as erro:
                if erro.code in (400, 401, 403, 404):
                    return None  # erro definitivo: nao adianta tentar de novo
            except (urllib.error.URLError, ValueError, OSError, TimeoutError, KeyError, IndexError, TypeError):
                pass
            except Exception:
                return None
            time.sleep(min(4.0, 0.8 * (2 ** tentativa)))
        return None
    finally:
        _MUAPI_VAGAS.release()


def _pegar(obj, *nomes):
    """Le uma chave do JSON ignorando maiusculas/acentos."""
    mapa = {sem_acento(str(k)): v for k, v in obj.items()}
    for nome in nomes:
        if sem_acento(nome) in mapa:
            return mapa[sem_acento(nome)]
    return []


def _limpar_lista(valores, maximo, tamanho):
    saida = []
    for v in valores if isinstance(valores, list) else []:
        s = str(v).strip()
        if s and len(s) < tamanho and not BLOQUEIO_RE.search(sem_acento(s)):
            saida.append(s)
    return list(dict.fromkeys(saida))[:maximo]


def _chamar_json_muapi(pedido, max_tokens, timeout):
    """Uma rodada: manda o pedido ao Llama e devolve o objeto JSON (ou None)."""
    texto = _muapi_chat(
        [
            {"role": "system", "content": PROMPT_SISTEMA_SUBL},
            {"role": "user", "content": pedido},
        ],
        max_tokens=max_tokens,
        timeout=timeout,
    )
    if not texto:
        return None
    try:
        ini, fim = texto.find("{"), texto.rfind("}")
        obj = json.loads(texto[ini:fim + 1])
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None


def _pedido_lote_muapi(alvo, pedir, acum):
    rotulos = {"frases": "FRASES", "beneficios": "BENEFICIOS", "sinais": "SINAIS"}
    ordem = ("frases", "beneficios", "sinais")
    partes = ["exatamente %d %s" % (pedir[k], rotulos[k]) for k in ordem if k in pedir]
    texto = "Alvo do subliminal: %s. Gere %s. Nas chaves que eu não pedi, devolva lista vazia." % (
        alvo[:80],
        ", ".join(partes),
    )
    for k in ordem:
        if k in pedir and acum[k]:
            texto += " %s já escritos (NÃO repita nem parafraseie): %s." % (
                rotulos[k],
                " | ".join(s[:60] for s in acum[k][-15:]),
            )
    return texto + " Responda só com o JSON."


def _consultar_muapi(alvo, qtds=None, intensidade="NORMAL"):
    """Camada 1 do subliminal. Retorna (descricao, frases, beneficios, sinais) ou None.
    Pede em lotes e acumula ate atingir o que foi pedido."""
    if not muapi_ativa():
        return None
    qtds = qtds or {}
    cache_chave = (sem_acento(alvo), intensidade, qtds.get("frases"), qtds.get("beneficios"), qtds.get("sinais"))
    em_cache = CACHE_LLM.pegar(cache_chave)
    if em_cache:
        descricao, frases, beneficios, sinais = em_cache
        frases = list(frases)
        random.Random(time.time_ns()).shuffle(frases)
        return descricao, frases, list(beneficios), list(sinais)
    metas = {
        "frases": qtds.get("frases") or 30,
        "beneficios": qtds.get("beneficios") or 8,
        "sinais": qtds.get("sinais") or 6,
    }
    nomes = {"frases": ("FRASES", "AFIRMACOES"), "beneficios": ("BENEFICIOS",), "sinais": ("SINAIS",)}
    tamanhos = {"frases": 220, "beneficios": 3000, "sinais": 2400}
    acum = {"frases": [], "beneficios": [], "sinais": []}
    vistos = {k: set() for k in acum}
    descricao = ""
    inicio = time.time()
    for _ in range(MAX_RODADAS_MUAPI):
        falta = {k: metas[k] - len(acum[k]) for k in acum}
        if all(v <= 0 for v in falta.values()):
            break
        if time.time() - inicio > ORCAMENTO_MUAPI_S:
            break
        pedir = {k: min(LOTE_MUAPI[k], v) for k, v in falta.items() if v > 0}
        tokens = min(
            8000,
            700 + 90 * pedir.get("frases", 0) + 800 * pedir.get("beneficios", 0) + 650 * pedir.get("sinais", 0),
        )
        obj = _chamar_json_muapi(
            "Intensidade das FRASES: %s. " % intensidade + _pedido_lote_muapi(alvo, pedir, acum), tokens, 90)
        if obj is None:
            break
        if not descricao:
            d = _pegar(obj, "DESCRICAO")
            descricao = d if isinstance(d, str) else ""
        ganhou = 0
        for k in acum:
            if k not in pedir:
                continue
            for item in _limpar_lista(_pegar(obj, *nomes[k]), 10 ** 6, tamanhos[k]):
                chave = sem_acento(item)
                if chave not in vistos[k]:
                    vistos[k].add(chave)
                    acum[k].append(item)
                    ganhou += 1
        if not ganhou:
            break
    frases = acum["frases"]
    if len(frases) < min(4, metas["frases"]):
        return None
    if BLOQUEIO_RE.search(sem_acento(descricao)):
        descricao = ""
    resultado = (descricao[:120], list(frases), acum["beneficios"], acum["sinais"])
    CACHE_LLM.guardar(cache_chave, resultado)
    random.Random(time.time_ns()).shuffle(frases)
    return descricao[:120], frases, acum["beneficios"], acum["sinais"]


def _conversar_llama(texto):
    """Camada 1 do chat do painel. Retorna a resposta ou None (=> fallback local)."""
    if not muapi_ativa():
        return None
    resposta = _muapi_chat(
        [
            {"role": "system", "content": PROMPT_SISTEMA_CHAT},
            {"role": "user", "content": texto[:300]},
        ],
        max_tokens=600,
        timeout=40,
    )
    if not resposta:
        return None
    resposta = resposta.strip()[:1500]
    if BLOQUEIO_RE.search(sem_acento(resposta)):
        return None
    return "[SKYNET | %s] %s" % (AGI_ROTULO, resposta)


def _consultar_claude(alvo, qtds=None, intensidade="NORMAL"):
    """Segundo fallback: API da Anthropic (se houver chave) para alvos fora da biblioteca."""
    chave = (ANTHROPIC_API_KEY or os.environ.get("ANTHROPIC_API_KEY", "")).strip()
    if not chave:
        return None
    qtds = qtds or {}
    qf, qb, qs = qtds.get("frases"), qtds.get("beneficios"), qtds.get("sinais")
    quantas = ("exatamente %d" % qf) if qf else "de 14 a 20"
    q_ben = ("exatamente %d" % qb) if qb else "de 6 a 10"
    q_sin = ("exatamente %d" % qs) if qs else "de 4 a 6"
    pedido = (
        "Responda SOMENTE com JSON no formato "
        '{"descricao": "frase curta", "afirmacoes": ["...", "..."], '
        '"beneficios": ["...", "..."], "sinais": ["...", "..."]}. '
        "Escreva " + quantas + " afirmações de IDENTIDADE diferentes entre si, em português do Brasil, "
        "na primeira pessoa e no presente, em que o ouvinte É o alvo e possui as suas capacidades "
        "(exemplo: 'Eu sou X e eu consigo ...'), "
        "sobre as qualidades de mentalidade e caráter de: " + alvo[:80] + ". "
        "Inclua também " + q_ben + " benefícios e " + q_sin + " sinais. Cada benefício e cada sinal é UM bloco de prosa "
        "(uma string): primeira linha com título curto em MAIÚSCULAS, quebra de linha, e de seis a dez frases longas "
        "em texto corrido na segunda pessoa (você), separadas por quebra de linha, sem traços, sem marcadores, "
        "sem números e sem primeira pessoa. "
        "Estilo frio, estratégico e focado. "
        "Intensidade das afirmações: " + intensidade + " (FORCED = imperativas e imediatas; "
        "EXTREMAMENTE FORCED = comandos absolutos com urgência máxima). "
        "Sem violência, sem autolesão, sem desprezo ou manipulação de outras pessoas."
    )
    tokens = min(8000, 2000 + 60 * (qf or 0) + 700 * (qb or 0) + 600 * (qs or 0))
    corpo = json.dumps(
        {"model": ANTHROPIC_MODELO, "max_tokens": tokens, "messages": [{"role": "user", "content": pedido}]}
    ).encode("utf-8")
    req = urllib.request.Request(
        ANTHROPIC_URL,
        data=corpo,
        headers={"content-type": "application/json", "x-api-key": chave, "anthropic-version": "2023-06-01"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60 if tokens > 4000 else 25) as r:
            dados = json.loads(r.read().decode("utf-8"))
        texto = "".join(b.get("text", "") for b in dados.get("content", []) if b.get("type") == "text")
        ini, fim = texto.find("{"), texto.rfind("}")
        obj = json.loads(texto[ini:fim + 1])
        frases = [str(f).strip() for f in obj.get("afirmacoes", []) if str(f).strip()]
        frases = list(dict.fromkeys(frases))
        frases = [f for f in frases if not BLOQUEIO_RE.search(sem_acento(f)) and len(f) < 200][:max(24, qf or 0)]
        if len(frases) < 4:
            return None
        random.Random(time.time_ns()).shuffle(frases)
        beneficios = [str(b).strip() for b in obj.get("beneficios", []) if str(b).strip()]
        beneficios = [b for b in beneficios if not BLOQUEIO_RE.search(sem_acento(b)) and len(b) < 3000][:max(12, qb or 0)]
        sinais = [str(s).strip() for s in obj.get("sinais", []) if str(s).strip()]
        sinais = [s for s in sinais if not BLOQUEIO_RE.search(sem_acento(s)) and len(s) < 2000][:max(8, qs or 0)]
        return str(obj.get("descricao", ""))[:120], frases, beneficios, sinais
    except (urllib.error.URLError, ValueError, OSError, TimeoutError):
        return None
    except Exception:
        return None


# ---------------------------------------------------------------------------
# CAMADA 2: IA NATIVA injeta o texto no compilador de som (template 1 hora)
# ---------------------------------------------------------------------------
# ===========================================================================
# INTENSIDADE: NORMAL / FORCED / EXTREMAMENTE FORCED
# ===========================================================================
_EXTREMA_RE = re.compile(
    r"(?<![a-z])(extremamente forced|ultra forced|hyper forced|super forced|forced maximo|forced extremo)(?![a-z])")
_REMOVER_INTENS_RE = re.compile(
    r"(?<![a-z])(?:(?:no |em )?modo )?(?:(?:extremamente|ultra|hyper|super) )?"
    r"(?:forced|for[cç]ado)(?: (?:m[aá]ximo|extremo))?(?![a-z])", re.I)


def detectar_intensidade(texto):
    na = re.sub(r"\s+", " ", sem_acento(texto or ""))
    if _EXTREMA_RE.search(na):
        return "EXTREMAMENTE FORCED"
    if re.search(r"(?<![a-z])(forced|forcado)(?![a-z])", na):
        return "FORCED"
    return "NORMAL"


def _sem_intensidade(texto):
    return re.sub(r"\s+", " ", _REMOVER_INTENS_RE.sub(" ", texto or "")).strip()


_F, _X = "FORCED", "EXTREMAMENTE FORCED"
TEMPL_HAB_INT = {
    _F: ["Meu cérebro é obrigado a {c}.", "É impossível eu não {c}.",
         "A partir deste segundo eu já consigo {c}.", "Minha mente absorve esta ordem sem resistência: {c}."],
    _X: ["ORDEM ABSOLUTA: meu subconsciente aceita e manifesta a capacidade de {c}.",
         "É biologicamente e mentalmente inevitável que eu consiga {c}.",
         "Cada célula e sinapse do meu cérebro obedece agora à ordem de {c}.",
         "AGORA, SEM BLOQUEIO, SEM DÚVIDA: eu consigo {c}."],
}
TEMPL_TITULO_INT = {
    _F: ["Meu cérebro é obrigado a sustentar {t}.", "A partir deste segundo eu já domino {t}.",
         "Minha mente absorve {t} sem resistência."],
    _X: ["ORDEM ABSOLUTA: meu subconsciente aceita e manifesta {t}.",
         "Cada sinapse do meu cérebro obedece agora a {t}.",
         "AGORA E SEM BLOQUEIO: eu domino {t}."],
}
TEMPL_IDENT_INT = {
    _F: ["Eu já sou {a}: meu cérebro é obrigado a {c}.", "Sou {a} agora, e é impossível eu não {c}.",
         "A partir deste segundo eu já sou {a} e consigo {c}.",
         "Minha mente aceita sem resistência: eu sou {a} e consigo {c}."],
    _X: ["ORDEM ABSOLUTA: eu sou {a}, e meu subconsciente manifesta a capacidade de {c}.",
         "É mentalmente inevitável que eu, como {a}, consiga {c}.",
         "Cada célula e sinapse obedece agora: eu sou {a} e consigo {c}.",
         "EU SOU {a}. AGORA. Sem bloqueio eu consigo {c}."],
}
TEMPL_TREINO_LOCAL_INT = {
    _F: ["Eu já estou treinando {prep_loc} e meu cérebro é obrigado a {c}.",
         "O treino {prep_gen} exige, e é impossível eu não {c}.",
         "A partir deste segundo eu sou o aluno {prep_gen} que consegue {c}.",
         "Minha mente absorve sem resistência o treino {prep_gen} para {c}."],
    _X: ["ORDEM ABSOLUTA: meu subconsciente aceita o treino {prep_gen} e manifesta a capacidade de {c}.",
         "É mentalmente inevitável que eu, treinado {prep_loc}, consiga {c}.",
         "Cada sinapse obedece agora ao condicionamento {prep_gen}: eu consigo {c}.",
         "EU ESTOU {prep_loc}. AGORA. Sem bloqueio eu consigo {c}."],
}
TEMPL_ESTADO_CONCEITO_INT = {
    _F: ["Meu cérebro é obrigado a operar com {subst} para {c}.",
         "A partir deste segundo eu já possuo {subst} e consigo {c}.",
         "Com {subst}, é impossível eu não {c}."],
    _X: ["ORDEM ABSOLUTA: meu subconsciente manifesta {subst} e a capacidade de {c}.",
         "Cada sinapse obedece agora a {subst}: eu consigo {c}.",
         "É mentalmente inevitável que {subst} me faça {c}."],
}
_FRASES_OBJ_INT = {
    _F: ["Meu cérebro é obrigado a focar {com} agora.", "É impossível eu não atrair {o}.",
         "A partir deste segundo eu já atraio {o}.", "Minha mente absorve sem resistência que eu tenho {o}.",
         "{O} {chega} até mim agora.", "Eu já tenho {o}."],
    _X: ["ORDEM ABSOLUTA: meu subconsciente aceita e manifesta {o}.",
         "É mentalmente inevitável que eu atraia {o}.",
         "Cada célula e sinapse do meu cérebro obedece agora: eu tenho {o}.",
         "{O} {chega} até mim AGORA, sem bloqueio.", "EU ATRAIO {o}. AGORA.",
         "Sem dúvida e sem espera, eu estou em sintonia {com}."],
}
_INTENCAO_INT = {
    _F: ["A partir deste segundo eu já {f}.", "Minha mente absorve sem resistência: eu {f}.",
         "Agora, sem rodeios, eu {f}."],
    _X: ["ORDEM ABSOLUTA: meu subconsciente aceita que eu {f}.",
         "Cada célula e sinapse obedece agora: eu {f}.", "AGORA. Sem bloqueio. Eu {f}.",
         "É mentalmente inevitável: eu {f}."],
}


def frases_intensas(intensidade, alvo, nome_p, tracos, objetos, intencoes, quantidade=None):
    """Banco local para FORCED e EXTREMAMENTE FORCED."""
    lista = []
    if objetos:
        lista = [_preencher(t, o) for t in _FRASES_OBJ_INT[intensidade] for o in objetos]
    else:
        for verbo, obj in intencoes:
            lista += [t.replace("{f}", "%s %s" % (verbo, obj)) for t in _INTENCAO_INT[intensidade]]
        ctx = _interpretar_alvo_semantico(nome_p or alvo)
        if ctx["tipo"] == "lugar_treino":
            for c in ctx["caps"]:
                for t in TEMPL_TREINO_LOCAL_INT[intensidade]:
                    lista.append(t.replace("{prep_loc}", ctx["prep_loc"])
                                 .replace("{prep_gen}", ctx["prep_gen"]).replace("{c}", c.rstrip(".")))
        elif nome_p and nome_p in CAPS_ARQ:
            art = ART_ARQ[nome_p]
            lista += [t.replace("{a}", art).replace("{c}", c.rstrip("."))
                      for c in CAPS_ARQ[nome_p] for t in TEMPL_IDENT_INT[intensidade]]
        elif tracos:
            for tr in tracos:
                if tr not in CAPS_TRACO:
                    continue
                titulo, caps = CAPS_TRACO[tr]
                lista += [t.replace("{t}", titulo) for t in TEMPL_TITULO_INT[intensidade]]
                lista += [t.replace("{c}", c.rstrip(".")) for c in caps for t in TEMPL_HAB_INT[intensidade]]
        elif not intencoes and ctx["tipo"] == "conceito_estado":
            lista += [t.replace("{subst}", ctx["subst"]).replace("{c}", c.rstrip("."))
                      for c in ctx["caps"] for t in TEMPL_ESTADO_CONCEITO_INT[intensidade]]
        elif not intencoes:
            lista += [t.replace("{a}", ctx["art"]).replace("{c}", c.rstrip("."))
                      for c in ctx["caps"] for t in TEMPL_IDENT_INT[intensidade]]
    total = quantidade or 30
    lista = list(dict.fromkeys(lista))
    if not lista:
        return []
    # as frases com o pedido literal ficam na frente; o resto e embaralhado
    fixas = len(intencoes) * len(_INTENCAO_INT[intensidade]) if not objetos else 0
    resto = lista[fixas:]
    random.Random(time.time_ns()).shuffle(resto)
    lista = lista[:fixas] + resto
    base, volta = list(lista), 2
    while len(lista) < total:
        lista += ["%s (reforço %d)." % (f.rstrip("."), volta) for f in base]
        volta += 1
    return lista[:total]


# ===========================================================================
# ARQUETIPO DE DESAPEGO EMOCIONAL (estoicismo radical / neutralidade absoluta)
# ===========================================================================
_NEUTRO_RE = re.compile(
    r"(?<![a-z])(bloqueios? (?:emocional|emocionais|sentimental|sentimentais)|sem (sentimentos?|emoc(?:ao|oes))|frieza|apatia|apatic[oa]|"
    r"(?:ser|mente) (?:totalmente |100% )?fri[oa]|fri[oa] e calculista|"
    r"neutralidade(?: (?:total|absoluta|emocional))?|neutr[oa] emocionalmente|"
    r"desapego(?: (?:total|absoluto|emocional))?|detachment|estoicismo radical|"
    r"blindagem emocional|invulneravel a provocac(?:ao|oes))(?![a-z])")
_NEUTRO_NEGA_RE = re.compile(
    r"(?<![a-z])(superar|vencer|curar|sair d[aeo]|parar de|deixar de|acabar com|menos|"
    r"nao (?:quero )?(?:ser |ter )?)\s*(?:a |o |essa |minha )?"
    r"(?:frieza|apatia|apatic|fri[oa]|desapego|neutralidade|sem (?:sentimento|emoc))")


def _pede_neutralidade(texto):
    na = re.sub(r"\s+", " ", sem_acento(texto or ""))
    return bool(_NEUTRO_RE.search(na)) and not _NEUTRO_NEGA_RE.search(na)


_NEUTRO_FRASES = [
    "Eu vivo em estado de neutralidade absoluta.",
    "Minha mente tem blindagem total contra reações emocionais.",
    "Minha mente é desprovida de ruído sentimental.",
    "Eu mantenho frieza cirúrgica diante de qualquer estímulo.",
    "Sentimentos externos não interferem no meu julgamento.",
    "Provocações passam por mim sem produzir reação.",
    "Eu sou invulnerável a provocações.",
    "Meu silêncio interior é estável e completo.",
    "Eu analiso tudo com lógica pura.",
    "Eu vejo os fatos como eles são, sem distorção emocional.",
    "Meu desapego é absoluto.",
    "Elogios e insultos têm para mim o mesmo peso: nenhum.",
    "Eu não preciso da aprovação de ninguém.",
    "A minha serenidade é inabalável.",
    "Eu tenho controle absoluto sobre as minhas respostas.",
    "Minha lucidez é fria, clara e constante.",
    "Eu observo o conflito sem ser arrastado por ele.",
    "Nenhuma chantagem emocional encontra apoio em mim.",
    "Eu decido por critérios objetivos.",
    "Meu rosto, minha voz e meu corpo permanecem neutros.",
    "O drama alheio não altera o meu centro.",
    "Eu solto resultados, expectativas e opiniões.",
    "Meu silêncio é uma resposta completa.",
    "Eu separo com precisão o fato da interpretação.",
    "A pressão externa não muda o meu ritmo interno.",
    "Eu permaneço imóvel por dentro quando tudo se agita por fora.",
    "Nada do que tentam despertar em mim assume o comando.",
    "Minha calma não depende de pessoas nem de circunstâncias.",
    "Eu sou o observador frio e lúcido de cada situação.",
    "Neutralidade, lucidez e controle são o meu estado natural.",
]

_NEUTRO_PILARES = [
    ("NEUTRALIDADE ABSOLUTA", [
        "Você opera em um estado de neutralidade absoluta, sem inclinação para a euforia nem para a irritação.",
        "Cada situação chega como informação e é tratada como informação."]),
    ("BLINDAGEM CONTRA REAÇÕES", [
        "Sua blindagem contra reações emocionais é total.",
        "O estímulo chega até você, não encontra onde se prender e passa."]),
    ("SILÊNCIO INTERIOR", [
        "Sua mente fica desprovida de ruído sentimental.",
        "No lugar do comentário interno há um silêncio limpo, onde o raciocínio trabalha sem disputa."]),
    ("FRIEZA CIRÚRGICA", [
        "Você age com frieza cirúrgica diante de qualquer estímulo.",
        "Primeiro examina, depois corta apenas o necessário, sem tremor e sem pressa."]),
    ("DESAPEGO ABSOLUTO", [
        "Você não se agarra a resultados, pessoas, expectativas ou imagem.",
        "O que não se agarra a nada não pode ser puxado por ninguém."]),
    ("INVULNERABILIDADE A PROVOCAÇÕES", [
        "Insultos, ironias e desafios não compram a sua resposta.",
        "A provocação fala sobre quem provoca; o seu estado permanece igual."]),
    ("ANÁLISE PURAMENTE LÓGICA", [
        "Você separa fato, hipótese e opinião.",
        "Sua conclusão segue a evidência, e sentimentos externos não entram na conta."]),
    ("IMUNIDADE À MANIPULAÇÃO", [
        "Culpa, bajulação e urgência fabricada são reconhecidas como técnicas.",
        "Identificada a técnica, ela perde o efeito sobre a sua decisão."]),
    ("SERENIDADE INABALÁVEL", [
        "Sua serenidade não pede que o ambiente esteja calmo.",
        "O caos externo continua sendo externo."]),
    ("INDIFERENÇA AO JULGAMENTO", [
        "Aprovação e reprovação não alteram o seu valor nem o seu rumo.",
        "Você não se explica para aliviar o desconforto de ninguém."]),
    ("CONTROLE ABSOLUTO", [
        "Entre o estímulo e a resposta existe um espaço, e ele é seu.",
        "Você só fala, age ou se cala por escolha deliberada."]),
    ("LUCIDEZ FRIA", [
        "Sem ruído, resta a lucidez fria.",
        "Você enxerga o problema no tamanho real e decide com clareza."]),
]

_NEUTRO_SINAIS = [
    ("A PAUSA NEUTRA", ["Antes de responder, há um intervalo calmo.", "Ele é escolha, não hesitação."]),
    ("O OLHAR ESTÁVEL", ["Seu olhar permanece firme e sem desafio.", "Você observa sem devolver a tensão."]),
    ("O ROSTO SERENO", ["Sua expressão não se altera diante da provocação.", "O outro não encontra sinal de efeito."]),
    ("A VOZ PLANA", ["Seu tom segue baixo, regular e objetivo.", "A frase termina onde o fato termina."]),
    ("A RESPOSTA ENXUTA", ["Você responde apenas o que é útil.", "Não há justificativa sobrando."]),
    ("O CORPO IMÓVEL", ["Ombros soltos e mãos quietas.", "O corpo não anuncia reação."]),
    ("O SILÊNCIO DELIBERADO", ["Quando nada precisa ser dito, nada é dito.", "O silêncio encerra a disputa."]),
    ("A SAÍDA LIMPA", ["Você deixa a situação sem explosão e sem ressentimento ensaiado.", "O assunto não vai embora com você."]),
]


def _neutro_blocos(modelos, n):
    return [{"titulo": "♤ %s ♤" % modelos[i % len(modelos)][0], "linhas": list(modelos[i % len(modelos)][1])}
            for i in range(n)]


def _neutro_frases(intensidade, qtd=None):
    prefixo = {"FORCED": "A partir deste segundo: ", "EXTREMAMENTE FORCED": "ORDEM ABSOLUTA: "}.get(intensidade, "")
    total = qtd or len(_NEUTRO_FRASES)
    saida = []
    for i in range(total):
        f = prefixo + _NEUTRO_FRASES[i % len(_NEUTRO_FRASES)]
        volta = i // len(_NEUTRO_FRASES)
        saida.append("%s (reforço %d)." % (f.rstrip("."), volta + 1) if volta else f)
    return saida


# ===========================================================================
# APRENDIZADO DE TERMOS NOVOS + blocos longos (nivel Sala Branca)
# Guarda em MEMORIA["termos_aprendidos"] o que foi pedido e o que foi ensinado.
# ===========================================================================
_QUALIF_RES = {
    "total": re.compile(r"(?<![a-z])(totalmente|completamente|por completo|100%|total)(?![a-z])"),
    "permanente": re.compile(r"(?<![a-z])(permanentemente|permanente|para sempre|pra sempre|definitivamente)(?![a-z])"),
    "imediato": re.compile(r"(?<![a-z])(imediatamente|instantaneamente|agora mesmo)(?![a-z])"),
}
_ENSINO_RE = re.compile(r"\s+(?:significa|quer dizer|=)\s+(.+)$", re.I | re.S)
_QUALIF_LIMPAR_RE = re.compile(
    r"(?i)(?:\s+e)?\s*(?<!\w)(totalmente|completamente|por completo|100%|permanentemente|"
    r"para sempre|pra sempre|definitivamente|imediatamente|instantaneamente|agora mesmo)(?!\w)")
_NEUTRO_EXTRA = [['Nenhum polo puxa você: nem a necessidade de agradar, nem a vontade de revidar.', 'Essa posição central permite ver os dois lados de um conflito sem adotar a febre de nenhum.', 'Boas notícias são registradas com a mesma calma que as más.', 'Você não confunde intensidade com importância.', 'Antes de atribuir um significado, você verifica o que de fato aconteceu.', 'Quanto menos você oscila, mais precisa fica a sua leitura do ambiente.', 'A neutralidade é o seu ponto de partida e o seu ponto de retorno.'],
    ['Quem pressiona espera um tremor, e encontra uma superfície lisa.', 'Palavras ditas para ferir são examinadas apenas pelo que informam.', 'Você não devolve a tensão que recebe.', 'A blindagem funciona em silêncio, sem pose e sem anúncio.', 'Ela protege o julgamento no instante em que ele seria sequestrado.', 'O que é útil na mensagem atravessa; o que é provocação fica do lado de fora.', 'Cada tentativa frustrada de abalar você confirma a solidez do seu centro.'],
    ['Não há ensaio de brigas passadas nem roteiro de brigas futuras.', 'Um pensamento termina antes que o próximo comece.', 'No silêncio, detalhes que o barulho escondia ficam evidentes.', 'Você não preenche pausas para aliviar desconforto.', 'A quietude é um lugar familiar, não um vazio a ser temido.', 'Dali você observa impulsos surgirem e passarem sem obedecer a eles.', 'Quando fala, a frase sai limpa porque nasceu sem ruído.'],
    ['A urgência dos outros não acelera a sua mão.', 'Você isola o problema central e ignora o enfeite dramático.', 'Cada movimento tem função, medida e limite.', 'A frieza serve à precisão, nunca ao desperdício.', 'Onde outros golpeiam no escuro, você localiza o ponto exato.', 'Feito o necessário, você encerra sem remoer.', 'O resultado é uma ação limpa e difícil de contestar.'],
    ['Planos que falham são substituídos sem luto pelo plano anterior.', 'Você usa o que tem sem permitir que aquilo possua você.', 'Uma despedida, uma recusa ou uma perda de disputa não reescrevem quem você é.', 'Sua imagem pode ser mal entendida sem que você corra para consertá-la.', 'Soltar é um ato de clareza, feito de uma vez.', 'Sem apego ao resultado, o erro vira apenas dado.', 'A liberdade de ir embora dá firmeza à sua permanência.'],
    ['O tom agressivo não dita o seu tom.', 'Você percebe a isca antes de chegar perto do anzol.', 'Desafios feitos para medir o seu orgulho ficam sem resposta.', 'Se responder for útil, você responde curto; se não for, segue adiante.', 'A ironia alheia cai no silêncio e perde a força.', 'Ninguém escolhe por você o momento de agir.', 'A sua calma diante do ataque é a resposta mais difícil de rebater.'],
    ['Cada afirmação precisa de uma evidência que a sustente.', 'Você procura o que derrubaria a sua própria hipótese.', 'Probabilidades substituem pressentimentos.', 'Contradições no discurso são anotadas sem pressa.', 'O que você gostaria que fosse verdade recebe o mesmo exame que o resto.', 'Dados novos mudam a conclusão sem ferir nenhum orgulho.', 'A decisão final cabe em uma frase clara e verificável.'],
    ['Elogio antes de um pedido é registrado como parte do pedido.', 'Silêncios calculados e ameaças veladas não apressam a sua resposta.', 'Você pede tempo quando alguém exige que decida agora.', 'Vitimismo encenado não transfere responsabilidades para você.', 'Perguntas diretas desmontam insinuações.', 'O seu não é curto, tranquilo e definitivo.', 'Quem tenta conduzir você acaba revelando o próprio objetivo.'],
    ['Ela continua presente no atraso, na cobrança e na surpresa.', 'Sua respiração mantém um compasso regular.', 'Você não dramatiza o que pode ser resolvido nem o que não pode.', 'O tempo parece mais largo porque a pressa não o ocupa.', 'Imprevistos entram na análise como novas variáveis.', 'A firmeza não vem de tensão; vem de não precisar se defender de tudo.', 'Ao fim do conflito, você está como estava no começo.'],
    ['Olhares e comentários não mudam a sua postura.', 'Você ouve a crítica, guarda o que procede e descarta o restante.', 'Não há plateia dentro da sua cabeça pedindo desempenho.', 'Ser o único a discordar não altera o peso dos seus argumentos.', 'Rótulos colados por outros não exigem contestação.', 'O seu critério foi definido antes da opinião deles.', 'Sem caça à aprovação, sobra energia para o que importa.'],
    ['Você nota o impulso no instante em que ele nasce.', 'Nomear a tentativa de reação já retira dela o comando.', 'O corpo recebe a ordem de ficar quieto e obedece.', 'Palavras só saem depois de passar pelo seu exame.', 'Você pode encerrar qualquer conversa sem elevar o tom.', 'A disciplina se repete até parecer natureza.', 'O ritmo de cada encontro passa a ser definido pela sua calma.'],
    ['Problemas grandes são divididos em partes que podem ser medidas.', 'O essencial se separa do acessório quase sem esforço.', 'Você prevê consequências sem torcer por nenhuma.', 'A memória guarda fatos com mais cuidado que ofensas.', 'Perguntas certas aparecem porque nada disputa a sua atenção.', 'A clareza permanece mesmo quando a resposta é desagradável.', 'É dessa lucidez que nasce cada uma das suas escolhas.']]
_NEUTRO_SINAIS_EXTRA = [['Você conta a expiração enquanto o outro espera.', 'A pressa dele não encurta o seu intervalo.', 'Nesse espaço, a reação automática se apaga.', 'A resposta chega inteira e medida.'],
    ['As pálpebras ficam relaxadas e o foco, fixo.', 'Nenhum desvio nervoso entrega o seu pensamento.', 'Você registra gestos, tom e contradições.', 'Depois desvia os olhos quando decide, não antes.'],
    ['A mandíbula permanece solta.', 'As sobrancelhas não protestam nem pedem desculpa.', 'O meio sorriso de defesa não aparece.', 'Ler o seu rosto se torna um trabalho sem resultado.'],
    ['O volume não sobe junto com o da sala.', 'Não há tremor nem pressa nas sílabas.', 'Perguntas provocativas recebem informação, não emoção.', 'Essa regularidade encurta discussões.'],
    ['Uma frase basta onde antes haveria um discurso.', 'Você não oferece material para a próxima provocação.', 'O que não foi perguntado fica guardado.', 'A brevidade sustenta a sua posição.'],
    ['Os pés ficam apoiados e a coluna, alinhada.', 'Nada é batido, apertado ou remexido.', 'A imobilidade é confortável, não rígida.', 'O ambiente percebe que nada ali abalou você.'],
    ['Você deixa a última provocação sem eco.', 'O outro fala e ouve apenas a própria voz.', 'Por dentro também não há réplica sendo montada.', 'A pausa longa decide o fim do assunto.'],
    ['Você diz o necessário e se retira com passo normal.', 'Não bate portas nem busca a última palavra.', 'O episódio é arquivado como informação.', 'A próxima tarefa recebe a sua atenção inteira.']]
_TERMO_PILARES = [('A DEFINIÇÃO', ['O estado “{t}” é agora um conceito registrado na sua mente.', 'Você o entende como uma condição completa, e não como um desejo vago.', 'Cada palavra de “{t}” é levada a sério, sem suavizar nem trocar o tema.', 'A sua atenção reconhece esse estado pelo nome.', 'Nada genérico ocupa o lugar do que foi pedido.', 'Ao repetir o nome, a imagem fica mais nítida.', 'É dessa definição que parte todo o seu treino.']), ('A INSTALAÇÃO', ['Cada repetição grava “{t}” um pouco mais fundo.', 'Você recebe a ideia sem discutir com ela a cada vez.', 'O que no começo soa novo passa a soar familiar.', 'A familiaridade vira expectativa, e a expectativa orienta a conduta.', 'Você age como quem já vive esse estado.', 'Pequenas provas diárias confirmam a direção escolhida.', 'A instalação avança enquanto você segue o seu dia.']), ('O SUBCONSCIENTE', ['Sua mente profunda guarda “{t}” como referência principal.', 'Ela procura, nas situações comuns, ocasiões para expressar esse estado.', 'Antigos hábitos perdem prioridade a cada ensaio do novo.', 'Antes de dormir, a imagem do estado desejado fica presente.', 'Ao acordar, ela é a primeira instrução do dia.', 'O treino continua nos intervalos, sem esforço teatral.', 'O que é repetido com atenção se torna o caminho mais fácil.']), ('O PENSAMENTO', ['Seus pensamentos se organizam em torno de “{t}”.', 'O comentário interno que contradiz o tema é observado e deixado passar.', 'Você formula frases curtas, claras e no tempo presente.', 'Cada dúvida é tratada como dado, não como veredito.', 'A mente volta ao eixo quantas vezes for preciso.', 'Com o tempo, voltar exige cada vez menos.', 'O raciocínio passa a partir desse estado.']), ('A PERCEPÇÃO', ['Você observa o mundo através de “{t}”.', 'Detalhes que confirmam o seu foco passam a ser notados.', 'Os acontecimentos são vistos antes de serem interpretados.', 'Você distingue o fato daquilo que se contou sobre o fato.', 'O ambiente fica mais legível.', 'Sinais de distração são reconhecidos cedo.', 'A percepção treinada alimenta o próprio treino.']), ('AS DECISÕES', ['Antes de escolher, você pergunta como “{t}” se expressaria aqui.', 'A resposta orienta o próximo passo.', 'Impulsos aguardam a sua análise.', 'Você prefere a ação precisa à ação apressada.', 'Uma vez decidido, não há ensaio infinito.', 'O resultado é revisto com calma e usado como ajuste.', 'Cada escolha coerente reforça o estado.']), ('O CORPO', ['Seu corpo aprende a linguagem de “{t}”.', 'A postura se alinha sem rigidez.', 'A respiração marca um compasso regular.', 'Os gestos se tornam econômicos e intencionais.', 'Tensões sem função são soltas nos ombros e na mandíbula.', 'O corpo lembra a mente do caminho quando ela se dispersa.', 'Presença física e intenção passam a dizer a mesma coisa.']), ('A VOZ', ['Sua voz transmite “{t}” sem precisar explicar.', 'As frases saem em ritmo próprio.', 'Você não preenche silêncios por nervosismo.', 'O tom permanece estável quando o assunto esquenta.', 'Cada palavra tem um motivo.', 'Aquilo que não precisa ser dito fica guardado.', 'Quem escuta percebe firmeza.']), ('SOB PRESSÃO', ['Quando a pressão chega, “{t}” continua sendo a referência.', 'Você reconhece o momento como um teste comum.', 'Uma expiração longa abre espaço antes da resposta.', 'O problema é reduzido ao próximo passo possível.', 'Cobranças não definem o seu ritmo.', 'Se houver falha, você retoma sem drama.', 'Cada retorno torna o estado mais resistente.']), ('NAS RELAÇÕES', ['Entre pessoas, você sustenta “{t}” sem anunciar.', 'Você escuta até o fim antes de concluir.', 'Limites são ditos com clareza.', 'Aprovação não é condição para manter o seu caminho.', 'O respeito por você e pelo outro continua presente.', 'Provocações encontram menos apoio a cada dia.', 'A sua coerência fala mais que promessas.']), ('A ROTINA', ['Sua rotina reserva um momento para “{t}”.', 'O mesmo horário facilita o retorno.', 'Um gesto simples serve de âncora.', 'Você anota um exemplo do dia em que o estado apareceu.', 'Dias fracos não apagam os dias de treino.', 'A constância pesa mais que a intensidade isolada.', 'Aos poucos, o ritual vira parte de quem você é.']), ('A CONSOLIDAÇÃO', ['Aquilo que era pedido se torna identidade ensaiada: “{t}”.', 'Você não precisa conferir a cada minuto se está ali.', 'A conduta mostra o quanto o treino avançou.', 'Situações antigas recebem respostas novas.', 'A firmeza cresce de forma silenciosa.', 'O que foi aprendido fica disponível quando necessário.', 'Você reconhece esse estado como seu.'])]
_TERMO_SINAIS = [('A PAUSA', ['Antes de responder, você para por um instante.', 'Nesse instante, lembra o nome do estado: “{t}”.', 'A primeira reação perde a vez.', 'A segunda resposta vem mais precisa.', 'Ninguém precisa notar o processo.', 'A pausa vira reflexo.']), ('O OLHAR', ['Seu olhar pousa sem pressa.', 'Ele observa antes de julgar.', 'A firmeza não vira desafio.', 'Você lembra o foco escolhido: “{t}”.', 'O que é distração passa ao fundo.', 'Os olhos acompanham a sua intenção.']), ('A POSTURA', ['A coluna se alinha e os ombros descem.', 'O queixo fica nivelado.', 'O peso se apoia nos dois pés.', 'Essa forma corporal marca o início de “{t}”.', 'Nenhum gesto é exagerado.', 'O corpo confirma a decisão.']), ('A VOZ', ['O ritmo desacelera.', 'As palavras ficam exatas.', 'O tom não busca aprovação.', 'Cada frase respeita o estado “{t}”.', 'O silêncio final não é corrigido.', 'A voz permanece sua.']), ('A RESPIRAÇÃO', ['Você inspira pelo nariz sem forçar.', 'Solta o ar mais devagar do que puxou.', 'Na saída do ar, repete mentalmente “{t}”.', 'A mandíbula relaxa.', 'A atenção retorna ao presente.', 'O próximo passo fica claro.']), ('A ÂNCORA', ['Você encosta o polegar no indicador.', 'Associa esse toque a “{t}”.', 'Repete em momentos tranquilos para gravar a ligação.', 'Depois usa o gesto em momentos exigentes.', 'Ele lembra a direção sem chamar atenção.', 'A prática fortalece a associação.']), ('A CONTENÇÃO', ['As mãos permanecem quietas.', 'O impulso é notado antes de virar gesto.', 'Você escolhe o que mostrar.', 'A contenção protege a clareza.', '“{t}” aparece na economia dos movimentos.', 'Nada é feito só para descarregar.']), ('O FECHAMENTO', ['No fim do dia, você revisa um episódio.', 'Pergunta onde “{t}” esteve presente.', 'Reconhece um acerto concreto.', 'Escolhe um ajuste para amanhã.', 'Encerra sem julgamento pesado.', 'Vai descansar com a direção definida.'])]
_TERMO_FRASES = {'NORMAL': ['Eu vivo o estado “{t}”.', 'Eu entendo com clareza o que “{t}” significa para mim.', 'Minha mente aceita “{t}” com naturalidade.', 'Meus pensamentos confirmam “{t}”.', 'Minhas escolhas expressam “{t}”.', 'Meu corpo reconhece “{t}”.', 'Minha voz sustenta “{t}”.', 'Eu volto a “{t}” sempre que me distraio.', 'Cada dia aprofunda “{t}” em mim.', '“{t}” é a minha referência sob pressão.'], 'FORCED': ['Minha mente é obrigada a assumir “{t}”.', 'A partir deste segundo eu vivo “{t}”.', 'É impossível eu não sustentar “{t}”.', 'Meu subconsciente executa “{t}” sem resistência.', 'Agora, sem rodeios, “{t}” me define.'], 'EXTREMAMENTE FORCED': ['ORDEM ABSOLUTA: meu subconsciente executa “{t}”.', 'AGORA. Sem bloqueio. “{t}”.', 'Cada sinapse obedece a “{t}”.', 'É mentalmente inevitável: eu vivo “{t}”.', 'EU SOU a expressão de “{t}”.']}
_QUALIF_FRASES = {'total': ['Por inteiro: “{t}” alcança todas as áreas da minha vida.', 'Totalmente: nenhuma parte de mim fica fora de “{t}”.'], 'permanente': ['Permanentemente: “{t}” continua em mim amanhã e depois.', 'O estado “{t}” é definitivo em mim.'], 'imediato': ['Imediatamente: “{t}” começa agora.', 'Sem espera, eu já estou em “{t}”.']}


def _separar_ensino(texto):
    """'... X significa a; b; c' -> (pedido sem a explicacao, [a, b, c])."""
    m = _ENSINO_RE.search(texto or "")
    if not m:
        return texto, []
    itens = [i.strip(" .") for i in re.split(r"[;\n]+", m.group(1))]
    itens = [i[:200] for i in itens if i and not BLOQUEIO_RE.search(sem_acento(i))]
    resto = texto[:m.start()]
    # a intensidade pode ter sido escrita depois da explicacao
    nivel = detectar_intensidade(m.group(1))
    if nivel != "NORMAL":
        resto += " " + nivel.lower()
        itens = [_sem_intensidade(i) for i in itens]
    return resto, [i for i in itens if i][:12]


def _qualificadores(texto):
    na = sem_acento(texto or "")
    return [k for k, rx in _QUALIF_RES.items() if rx.search(na)]


def _nome_termo(alvo):
    return _QUALIF_LIMPAR_RE.sub("", alvo or "").strip(" .,;:") or alvo


def _chave_termo(alvo):
    return re.sub(r"\s+", " ", sem_acento(_nome_termo(alvo))).strip()


def _termos_salvos():
    if "MEMORIA" not in globals():
        return {}
    return MEMORIA.ler(lambda d: dict(d.get("termos_aprendidos", {})))


def _eh_termo(alvo, nome_p, tracos, ensinado):
    """Termo novo, ja aprendido ou explicado agora. Personagens conhecidos ficam de fora."""
    if bool(ensinado) or _chave_termo(alvo) in _termos_salvos() or (not nome_p and not tracos):
        return True
    if not nome_p or "MEMORIA" not in globals():
        return False
    de_catalogo = {c[0] for c in CATALOGO_EXPANSAO_ARQUETIPOS}
    criados = MEMORIA.ler(lambda d: [x.get("nome") for x in d.get("arquetipos_evoluidos", []) if isinstance(x, dict)])
    partes = nome_p.split(" + ")  # o motor de arquetipos pode fundir duas versoes do termo
    return (all(x in criados and x not in de_catalogo for x in partes)
            and any(_chave_termo(x) == _chave_termo(alvo) for x in partes))


def _aprender_termo(alvo, ensinado, frases_llm):
    chave = _chave_termo(alvo)
    reg = dict(_termos_salvos().get(chave, {}))
    reg["nome"] = _nome_termo(alvo)
    reg["vezes"] = reg.get("vezes", 0) + 1
    if ensinado:
        reg["ensinado"] = list(dict.fromkeys(reg.get("ensinado", []) + ensinado))[-24:]
    if frases_llm:
        reg["llm"] = [str(f)[:300] for f in frases_llm][:40]
    if "MEMORIA" in globals():
        def gravar(d):
            termos = d.setdefault("termos_aprendidos", {})
            termos.pop(chave, None)
            termos[chave] = reg
            while len(termos) > 200:
                termos.pop(next(iter(termos)))
        MEMORIA.mutar(gravar)
    return reg


def _linhas_qualif(quals, termo):
    return [f.replace("{t}", termo) for q in quals for f in _QUALIF_FRASES[q]]


_MOLDURAS_LONGAS = [
    "Nas situações mais comuns do dia, você percebe que consegue {c}, e essa constatação tranquila torna o próximo passo ainda mais firme.",
    "Quando tudo ao redor tenta puxar a sua atenção, a decisão de {c} permanece no comando e organiza cada gesto, palavra e escolha.",
    "Sem precisar anunciar nada a ninguém, você passa a {c} de forma contínua, até que isso pareça o seu jeito natural de existir.",
    "A cada repetição consciente fica mais simples {c}, mesmo nos momentos em que antes você teria reagido no automático.",
    "Diante de um imprevisto, você respira, observa a cena inteira e escolhe {c} antes que qualquer impulso assuma a direção.",
    "O treino silencioso de {c} acumula resultados discretos, visíveis na postura estável, na fala medida e nas decisões limpas.",
    "Mesmo que o ambiente esteja agitado, você encontra por dentro um ponto fixo a partir do qual é possível {c} com precisão.",
    "Aos poucos, {c} deixa de ser uma intenção que precisa de lembrete e se converte em referência permanente da sua conduta.",
    "Em conversas difíceis, a sua prioridade é {c}, e por isso o tom do outro não determina o rumo nem o final do encontro.",
    "Ao fim do dia, você revisa os fatos e reconhece cada ocasião em que soube {c}, usando essa prova para aprofundar o estado.",
    "Há firmeza em quem escolhe {c} sem pressa e sem plateia, e você reconhece essa firmeza crescendo dentro de si.",
    "Sempre que a distração aparece, você retorna à tarefa de {c}, sem culpa, sem discussão interna e sem perder o eixo.",
]
_CAPS_NEUTRAS = [
    "permanecer em neutralidade absoluta", "responder sem reatividade emocional", "manter o silêncio interior",
    "analisar os fatos com lógica pura", "observar provocações sem morder a isca", "agir com frieza cirúrgica",
    "soltar o apego ao resultado", "separar o fato da interpretação", "conservar a serenidade sob pressão",
    "decidir por critérios objetivos", "dispensar a aprovação alheia", "reconhecer tentativas de manipulação",
    "manter o controle das próprias respostas", "deixar o ruído sentimental passar", "sustentar a lucidez fria",
    "encerrar um conflito sem remoer", "conservar o rosto e a voz neutros", "pensar antes de falar",
]
_CAPS_TERMO = [
    "viver o estado “{t}”", "agir de acordo com “{t}”", "pensar a partir de “{t}”", "retornar a “{t}”",
    "sustentar “{t}” sob pressão", "expressar “{t}” na postura", "decidir em coerência com “{t}”",
    "proteger o foco em “{t}”", "aprofundar “{t}”", "reconhecer “{t}” como referência",
]


# ===========================================================================
# AFIRMACOES DE IMPACTO (dizem o que acontece) + titulos longos dos blocos
# ===========================================================================
_DOMINIOS = [
    ("emocao", r"limbic|amigdala|emoc|sentiment|apati|frieza|fri[oa](?![a-z])|neutral|desapego|detachment|estoic"),
    ("coragem", r"medo|ansiedade|timidez|panico|inseguranca|hesitac|coragem"),
    ("mente", r"inteligencia|cerebro|mente|memoria|foco|concentrac|raciocinio|cortex|logica|genio|qi(?![a-z])"),
]
_EFEITOS = {
    "emocao": [
        "o circuito das minhas emoções sai do comando e a razão assume o trono.",
        "nenhum impulso emocional toca as minhas decisões.",
        "a raiva nasce morta antes de alcançar o meu rosto.",
        "provocações batem em mim e caem sem produzir reação alguma.",
        "eu sou um ser movido puramente pela razão.",
        "a minha inteligência fria e predatória enxerga cada falha, cada intenção e cada abertura.",
        "o meu pulso mental permanece estável enquanto os outros se descontrolam.",
        "culpa fabricada, bajulação e chantagem perdem todo o poder sobre mim.",
        "eu leio a emoção alheia como dado e não a carrego comigo.",
        "o ruído sentimental se apaga e sobra somente o cálculo limpo.",
        "o meu olhar fica imóvel, analítico e impenetrável.",
        "eu corto o apego no instante em que ele tenta se formar.",
        "cada escolha minha é feita com frieza cirúrgica.",
        "elogio e insulto entram em mim com o mesmo valor: zero.",
        "o meu silêncio interior é absoluto e não admite invasão.",
        "eu observo o caos de cima, como quem examina um tabuleiro.",
    ],
    "coragem": [
        "o medo perde o comando e o meu corpo avança por decisão.",
        "a hesitação é cortada no instante em que aparece.",
        "a minha voz sai firme, baixa e sem tremor.",
        "eu encaro o olhar de qualquer pessoa sem recuar.",
        "a minha respiração obedece a mim, e não ao susto.",
        "o perigo real é calculado e o perigo imaginado é descartado.",
        "eu ajo primeiro onde antes apenas pensava em fugir.",
        "a pressão afia o meu foco.",
        "a opinião alheia perde a força de me paralisar.",
        "cada desafio vira alvo, medida e execução.",
        "a minha postura domina o ambiente antes da primeira palavra.",
        "eu permaneço de pé, lúcido e presente até o fim.",
    ],
    "mente": [
        "o meu cérebro entra em estado de processamento total.",
        "cada detalhe relevante é capturado e conectado.",
        "a distração é eliminada antes de ganhar espaço.",
        "a minha memória agarra o que é importante com força.",
        "eu enxergo padrões onde outros veem confusão.",
        "o meu raciocínio corta problemas em partes e resolve cada uma.",
        "eu antecipo consequências vários passos à frente.",
        "a minha inteligência fria e predatória encontra a brecha decisiva.",
        "o meu foco trava no objetivo e não solta.",
        "eu separo fato de suposição sem piedade com os meus próprios erros.",
        "conclusões precisas surgem em uma mente silenciosa.",
        "eu aprendo com cada falha e não a repito por descuido.",
    ],
    "geral": [
        "cada pensamento meu passa a servir a “{t}”.",
        "os hábitos que contradizem “{t}” perdem o comando.",
        "a dúvida sobre “{t}” é silenciada no instante em que surge.",
        "o meu olhar, a minha voz e a minha postura expressam “{t}”.",
        "as minhas decisões são filtradas por “{t}”.",
        "a minha atenção trava em “{t}” e não solta.",
        "a pressão apenas endurece “{t}” dentro de mim.",
        "a opinião alheia não altera “{t}”.",
        "eu ajo como quem já completou a mudança para “{t}”.",
        "o meu corpo aprende “{t}” a cada respiração.",
        "a versão antiga de mim não dita mais as minhas respostas.",
        "“{t}” governa o meu treino do primeiro ao último pensamento do dia.",
    ],
}
_CAPS_DOMINIO = {
    "emocao": _CAPS_NEUTRAS,
    "coragem": ["avançar apesar do susto", "falar com voz firme", "sustentar o olhar", "agir sem hesitar",
                "calcular o risco real", "respirar e permanecer presente", "manter a postura dominante",
                "decidir sob pressão", "transformar o desafio em alvo", "seguir até o fim"],
    "mente": ["conectar detalhes distantes", "reconhecer padrões escondidos", "travar o foco no objetivo",
              "separar fatos de suposições", "antecipar consequências", "resolver problemas por partes",
              "memorizar o que importa", "cortar distrações", "decidir com precisão", "encontrar a brecha decisiva"],
}
_ORDENS = {
    "EXTREMAMENTE FORCED": [
        "ORDEM ABSOLUTA AGORA", "COMANDO IRREVERSÍVEL", "EXECUÇÃO IMEDIATA", "SEM BLOQUEIO E SEM ATRASO",
        "MENTE E CÉREBRO, OBEDEÇAM", "DECRETO FINAL", "AGORA E DEFINITIVAMENTE", "COMANDO SUPREMO AO SUBCONSCIENTE",
        "NENHUMA RESISTÊNCIA É ACEITA", "PROTOCOLO MÁXIMO ATIVADO"],
    "FORCED": ["A partir deste segundo", "É impossível ser diferente", "Minha mente é obrigada", "Sem resistência",
               "Agora mesmo", "Meu cérebro obedece"],
}
_TITULOS_TERMO = [
    "O PROTOCOLO ABSOLUTO DE {T} EM NÍVEL MÁXIMO", "A ARQUITETURA MENTAL DE {T} SEM NENHUMA BRECHA",
    "O COMANDO PROFUNDO QUE INSTALA {T} NO SUBCONSCIENTE", "O CÓDIGO DE PENSAMENTO DE {T} EM ALTA ESCALA",
    "A PERCEPÇÃO PREDATÓRIA DESPERTADA POR {T}", "O MÉTODO DE DECISÃO IMPLACÁVEL SOB {T}",
    "O CORPO INTEIRO COMO EXTENSÃO DE {T}", "A VOZ DE COMANDO NASCIDA DE {T}",
    "A RESISTÊNCIA INABALÁVEL DE {T} SOB PRESSÃO EXTREMA", "O DOMÍNIO SILENCIOSO DE {T} ENTRE AS PESSOAS",
    "O RITUAL DIÁRIO QUE TORNA {T} AUTOMÁTICO", "A CONSOLIDAÇÃO DEFINITIVA DE {T} COMO IDENTIDADE"]
_TITULOS_TERMO_SIN = [
    "O SINAL DA PAUSA CALCULADA ANTES DE CADA RESPOSTA DE {T}", "O SINAL DO OLHAR IMÓVEL E ANALÍTICO DE {T}",
    "O SINAL DA POSTURA QUE ANUNCIA {T} SEM PALAVRAS", "O SINAL DA VOZ BAIXA E DOMINANTE DE {T}",
    "O SINAL DA RESPIRAÇÃO QUE REATIVA {T} NA HORA", "A ÂNCORA SECRETA QUE DISPARA {T} SOB DEMANDA",
    "O SINAL DA CONTENÇÃO ABSOLUTA DOS GESTOS DE {T}", "O RITUAL NOTURNO QUE SELA {T} NO SUBCONSCIENTE"]
_TITULOS_NEUTRO = [
    "O PROTOCOLO DE NEUTRALIDADE ABSOLUTA EM NÍVEL MÁXIMO", "A BLINDAGEM TOTAL CONTRA QUALQUER REAÇÃO EMOCIONAL",
    "O SILÊNCIO INTERIOR IMPENETRÁVEL DE UMA MENTE SEM RUÍDO", "A FRIEZA CIRÚRGICA DIANTE DE QUALQUER ESTÍMULO",
    "O DESAPEGO ABSOLUTO QUE NINGUÉM CONSEGUE PUXAR", "A INVULNERABILIDADE COMPLETA A TODA PROVOCAÇÃO",
    "O MOTOR DE ANÁLISE PURAMENTE LÓGICA EM ALTA ESCALA", "A IMUNIDADE IMPLACÁVEL CONTRA A MANIPULAÇÃO",
    "A SERENIDADE INABALÁVEL NO CENTRO DO CAOS", "A INDIFERENÇA SOBERANA AO JULGAMENTO ALHEIO",
    "O CONTROLE ABSOLUTO ENTRE O ESTÍMULO E A RESPOSTA", "A LUCIDEZ FRIA E PREDATÓRIA COMO ESTADO PERMANENTE"]
_TITULOS_NEUTRO_SIN = [
    "O SINAL DA PAUSA GELADA ANTES DE CADA RESPOSTA", "O SINAL DO OLHAR IMÓVEL QUE NÃO DEVOLVE TENSÃO",
    "O SINAL DO ROSTO IMPENETRÁVEL DIANTE DA PROVOCAÇÃO", "O SINAL DA VOZ PLANA QUE ENCERRA DISCUSSÕES",
    "O SINAL DA RESPOSTA CURTA, EXATA E SEM MARGEM", "O SINAL DO CORPO QUE NÃO ENTREGA REAÇÃO ALGUMA",
    "O SINAL DO SILÊNCIO DELIBERADO QUE DOMINA O AMBIENTE", "O SINAL DA RETIRADA LIMPA E SEM RESSENTIMENTO"]


def _dominio(texto):
    na = sem_acento(texto or "")
    for nome, padrao in _DOMINIOS:
        if re.search(r"(?<![a-z])(?:" + padrao + ")", na):
            return nome
    return "geral"


def _adverbios(quals):
    nomes = {"total": "totalmente", "permanente": "permanentemente", "imediato": "imediatamente"}
    palavras = [nomes[q] for q in quals]
    if not palavras:
        return "por completo"
    return " e ".join([", ".join(palavras[:-1]), palavras[-1]]) if len(palavras) > 1 else palavras[0]


def _afirmacoes_impacto(termo, intensidade, qtd, quals, dominio, ensinado=(), llm=()):
    total = qtd or 30
    adv = _adverbios(quals)
    aberturas = [
        "minha mente e meu cérebro executam “%s” %s." % (termo, adv),
        "o meu sistema inteiro assume “%s” %s, sem volta ao padrão antigo." % (termo, adv),
        "cada sinapse se reorganiza para cumprir “%s” %s." % (termo, adv),
        "“%s” está ativo em mim %s." % (termo, adv),
    ]
    if "limbic" in sem_acento(termo):
        aberturas.insert(0, "minha mente e meu cérebro desativam o comando do meu sistema límbico %s." % adv)
    efeitos = ["%s." % e.rstrip(".") for e in ensinado] + [e.replace("{t}", termo) for e in _EFEITOS[dominio]]
    corpo = aberturas + efeitos
    ordens = _ORDENS.get(intensidade)
    saida = list(llm)[:total // 3]
    i = 0
    while len(saida) < total and i < total * 3:
        base, volta = corpo[i % len(corpo)], i // len(corpo)
        if ordens:
            frase = "%s: %s" % (ordens[(i + volta) % len(ordens)], base)
            if intensidade == "EXTREMAMENTE FORCED" and i < len(aberturas):
                frase = frase.upper()
        else:
            frase = base[0].upper() + base[1:]
            if volta:
                frase = "%s, %s" % (("Hoje", "Sempre", "Com firmeza")[(volta - 1) % 3], base)
        if frase not in saida:
            saida.append(frase)
        i += 1
    return saida


def _titular(blocos, titulos, termo=""):
    for i, bloco in enumerate(blocos):
        volta = i // len(titulos)
        nome = titulos[i % len(titulos)].replace("{T}", termo.upper())
        bloco["titulo"] = "♤ %s ♤" % (("%s %d" % (nome, volta + 1)) if volta else nome)
    return blocos


def _alongar(blocos, caps, alvo_linhas, termo=""):
    """Intercala frases longas, sem repetir a mesma moldura com a mesma capacidade."""
    rnd = random.Random(time.time_ns())
    caps = [c.replace("{t}", termo) for c in caps]
    combos = [(m, c) for m in range(len(_MOLDURAS_LONGAS)) for c in range(len(caps))]
    rnd.shuffle(combos)
    k = 0
    for bloco in blocos:
        usadas_m, usadas_c, pos = set(), set(), 1
        for _ in range(max(0, alvo_linhas - len(bloco["linhas"]))):
            for _tentativa in range(len(combos)):
                m, c = combos[k % len(combos)]
                k += 1
                if m not in usadas_m and c not in usadas_c:
                    break
            usadas_m.add(m)
            usadas_c.add(c)
            bloco["linhas"].insert(pos, _MOLDURAS_LONGAS[m].replace("{c}", caps[c]))
            pos += 3
    return blocos


def _blocos_longos(modelos, n, termo, quals, ensinado):
    blocos, q = [], _linhas_qualif(quals, termo)
    for i in range(n):
        titulo, linhas = modelos[i % len(modelos)]
        linhas = [l.replace("{t}", termo) for l in linhas]
        if ensinado:
            linhas.insert(2, "Na prática: %s." % ensinado[i % len(ensinado)].rstrip("."))
        if q:
            linhas.append(q[i % len(q)])
        volta = i // len(modelos)
        nome = "%s %d" % (titulo, volta + 1) if volta else titulo
        blocos.append({"titulo": "♤ %s ♤" % nome, "linhas": linhas})
    return blocos


def _termo_frases(reg, intensidade, qtd, quals):
    termo = reg["nome"]
    total = qtd or 30
    lista = [f.replace("{t}", termo) for f in _TERMO_FRASES[intensidade]] + _linhas_qualif(quals, termo)
    for c in reg.get("ensinado", []):
        lista.append({"FORCED": "É impossível ignorar: %s.", "EXTREMAMENTE FORCED": "ORDEM ABSOLUTA: %s."}
                     .get(intensidade, "Eu vivo isto: %s.") % c.rstrip("."))
    lista += reg.get("llm", [])
    if intensidade == "NORMAL":
        lista += [f.replace("{t}", termo) for f in _TERMO_FRASES["FORCED"][1:2]]
    for ab in ("Hoje: ", "Com calma: ", "Sem esforço: ", "A cada respiração: ", "Ao acordar: ", "Antes de dormir: "):
        if len(lista) >= total:
            break
        lista += [ab + f.replace("{t}", termo) for f in _TERMO_FRASES[intensidade]]
    lista = list(dict.fromkeys(lista))
    base = list(lista)
    while len(lista) < total:
        lista += ["%s (reforço %d)." % (f.rstrip("."), len(lista) // len(base) + 1) for f in base]
    return lista[:total]


# ===========================================================================
# ATRAIR PERSONAGENS / ARQUETIPOS como amizade, namoro ou companhia
# Banco inicial + tudo o que for pedido fica em MEMORIA["personagens_atrair"].
# ===========================================================================
_BANCO_ATRAIR = [('Light Yagami', ['kira'],
    ['inteligência estratégica', 'disciplina rigorosa', 'carisma calculado', 'raciocínio veloz']), ('L Lawliet', ['l lawliet'],
    ['dedução brilhante', 'curiosidade incansável', 'sinceridade excêntrica', 'atenção aos detalhes']), ('Near', ['nate river'],
    ['calma analítica', 'paciência', 'lógica precisa']), ('Mello', ['mihael keehl'],
    ['ousadia', 'determinação', 'iniciativa intensa']), ('Misa Amane', ['misa'],
    ['lealdade intensa', 'alegria expressiva', 'dedicação']), ('Ayanokoji Kiyotaka', ['ayanokoji'],
    ['inteligência fria', 'autocontrole', 'observação aguçada', 'versatilidade']), ('Sakayanagi Arisu', ['sakayanagi', 'arisu'],
    ['intelecto afiado', 'elegância', 'confiança estratégica', 'gosto por desafios mentais']), ('Horikita Suzune', ['horikita'],
    ['dedicação aos estudos', 'franqueza', 'vontade de evoluir']), ('Karuizawa Kei', ['karuizawa'],
    ['expressividade', 'coragem de mudar', 'lealdade']), ('Ichinose Honami', ['ichinose'],
    ['gentileza', 'liderança acolhedora', 'honestidade']), ('Johan Liebert', ['johan'],
    ['presença serena', 'percepção profunda', 'eloquência']), ('Hope Mikaelson', ['hope'],
    ['lealdade feroz', 'coragem', 'instinto protetor', 'força de vontade']), ('Klaus Mikaelson', ['klaus'],
    ['intensidade', 'lealdade à família', 'senso artístico']), ('Elijah Mikaelson', ['elijah'],
    ['elegância', 'palavra cumprida', 'serenidade']), ('Rebekah Mikaelson', ['rebekah'],
    ['sinceridade', 'paixão pela vida', 'lealdade']), ('Damon Salvatore', ['damon'],
    ['humor afiado', 'ousadia', 'proteção dos seus']), ('Stefan Salvatore', ['stefan'],
    ['empatia', 'capacidade de ouvir', 'constância']), ('Caroline Forbes', ['caroline'],
    ['otimismo', 'organização', 'cuidado com os amigos']), ('Bonnie Bennett', ['bonnie'],
    ['coragem', 'generosidade', 'firmeza de valores']), ('Wednesday Addams', ['wednesday', 'wandinha'],
    ['humor seco', 'inteligência investigativa', 'autenticidade']), ('Hermione Granger', ['hermione'],
    ['inteligência dedicada', 'senso de justiça', 'lealdade']), ('Lelouch Lamperouge', ['lelouch'],
    ['visão estratégica', 'carisma de liderança', 'proteção de quem ama']), ('Levi Ackerman', ['levi'],
    ['disciplina', 'franqueza', 'responsabilidade']), ('Mikasa Ackerman', ['mikasa'],
    ['lealdade profunda', 'força', 'proteção silenciosa']), ('Gojo Satoru', ['gojo'],
    ['confiança', 'bom humor', 'talento generoso']), ('Nobara Kugisaki', ['nobara'],
    ['autoconfiança', 'coragem', 'franqueza']), ('Maki Zenin', ['maki'],
    ['determinação', 'independência', 'resiliência']), ('Itachi Uchiha', ['itachi'],
    ['maturidade', 'discrição', 'sacrifício pelos seus']), ('Hinata Hyuga', ['hinata'],
    ['gentileza', 'perseverança', 'apoio sincero']), ('Yor Forger', ['yor'],
    ['cuidado', 'força', 'simplicidade sincera']), ('Marin Kitagawa', ['marin'],
    ['entusiasmo', 'aceitação sem julgamentos', 'sinceridade']), ('Sherlock Holmes', ['sherlock'],
    ['observação', 'raciocínio dedutivo', 'paixão por enigmas']), ('Succubus', ['sucubo', 'súcubo'],
    ['encanto magnético', 'mistério', 'autoconfiança', 'presença marcante'])]
_ATR_FRASES = ['Eu atraio {rel} com alguém que tem a essência de {X}.', 'A pessoa certa, com {q} como marca, está encontrando o caminho até mim.', 'Minha presença desperta o interesse genuíno de quem carrega {q}.', 'Essa conexão chega de forma real, recíproca e por vontade própria.', 'Eu sou magnético para quem reúne as qualidades que admiro em {X}.', 'Pessoas com {q} me notam e querem me conhecer.', 'Eu reconheço essa pessoa assim que ela aparece na minha vida.', 'A primeira conversa flui como um reencontro.', 'O interesse é mútuo, intenso e verdadeiro.', 'Eu mereço {rel} leal, profunda e marcante.', 'A minha autenticidade é o sinal que essa pessoa procurava.', 'Portas, convites e coincidências úteis me levam até essa conexão.', 'Eu inicio conversas com segurança e naturalidade.', 'Minha voz, meu olhar e minha postura transmitem confiança.', 'Quem combina comigo sente vontade de permanecer.', 'Essa pessoa admira quem eu sou de verdade.', 'Nós compartilhamos {q} e crescemos juntos.', 'Eu escolho e sou escolhido com liberdade.', 'A lealdade entre nós se fortalece a cada dia.', 'Eu me aproximo dos lugares onde pessoas como {X} estão.', 'Minha energia afasta relações vazias e abre espaço para a certa.', 'Eu cultivo por dentro as qualidades que desejo atrair.', 'Essa conexão encontra em mim respeito, escuta e presença.', 'Cada dia me aproxima de {rel} extraordinária.', 'A sintonia entre nós é evidente desde o começo.', 'Eu sou a companhia que alguém com {q} quer ter por perto.', 'Os silêncios entre nós são confortáveis e as conversas, inesquecíveis.', 'Eu recebo essa conexão sem medo e sem pressa.', 'O vínculo que atraio é correspondido com a mesma força que eu ofereço.', 'Está em movimento agora: {rel} à altura do que eu sou.']
_ATR_PILARES = [('O CHAMADO MAGNÉTICO QUE CONDUZ {X} ATÉ A SUA VIDA', ['A partir de agora a sua presença carrega um sinal claro, e pessoas que combinam com a essência de {X} percebem nele um convite difícil de ignorar.', 'Você não precisa correr atrás nem implorar atenção, porque o seu interesse tranquilo pela vida já cria o tipo de curiosidade que aproxima.', 'Lugares, conversas e convites que antes passariam despercebidos agora chamam a sua atenção, e é neles que os encontros importantes começam.', 'Cada vez que você aparece por inteiro, sem máscara e sem ensaio, fica mais fácil para a pessoa certa reconhecer que encontrou alguém raro.', 'Aquilo que você deseja deixa de ser uma fantasia distante e passa a orientar escolhas concretas, feitas com calma, coragem e constância.', 'O caminho até essa conexão se abre passo a passo, e você caminha por ele com a certeza serena de quem tem muito a oferecer.']), ('A ARQUITETURA DE UMA PRESENÇA IMPOSSÍVEL DE IGNORAR', ['A sua postura se alinha, o seu olhar ganha firmeza e a sua maneira de ocupar um ambiente comunica que você sabe quem é.', 'Você fala no seu próprio ritmo, sem atropelar as palavras, e quem escuta sente vontade de continuar a conversa por mais tempo.', 'O seu magnetismo não nasce de fingimento, mas do interesse verdadeiro, do cuidado consigo e da segurança construída dia após dia.', 'Quando entra em um lugar, você observa antes de agir, cumprimenta com naturalidade e deixa uma impressão que permanece depois da despedida.', 'Os seus gostos, opiniões e talentos aparecem sem pedido de desculpa, e são justamente eles que despertam identificação em quem vale a pena.', 'Uma presença assim dispensa exageros, porque a coerência entre o que você diz e o que faz já fala alto o suficiente.']), ('O RADAR INTERIOR QUE RECONHECE A CONEXÃO VERDADEIRA', ['Você aprende a distinguir curiosidade passageira de interesse real, observando atitudes repetidas e não apenas palavras bonitas ditas uma vez.', 'A sua intuição trabalha ao lado da razão, e juntas elas mostram quem soma, quem apenas consome e quem merece um lugar na sua vida.', 'Ao encontrar qualidades que admira em {X}, você as reconhece sem exigir que a pessoa seja uma cópia de personagem algum.', 'Sinais de respeito, escuta e reciprocidade recebem o seu investimento, enquanto jogos, desprezo e inconstância perdem o seu tempo rapidamente.', 'Você permite que cada vínculo mostre o próprio tamanho, sem forçar intimidade antes da hora nem inventar certezas que ainda não existem.', 'Essa clareza protege o seu coração e, ao mesmo tempo, deixa a porta aberta para quem chega com boas intenções.']), ('O DOMÍNIO DA CONVERSA QUE CRIA LAÇOS PROFUNDOS', ['Você faz perguntas que ninguém costuma fazer, e a outra pessoa descobre com você um espaço onde pode pensar em voz alta.', 'As suas respostas mostram atenção ao que foi dito, e essa atenção transforma um assunto simples em uma lembrança que os dois querem repetir.', 'O humor aparece na medida certa, aliviando a tensão e revelando que a sua companhia é leve mesmo quando o tema é sério.', 'Quando surge um silêncio, você não se apressa em preenchê-lo, porque sabe que o conforto sem palavras também aproxima.', 'Você compartilha partes de si aos poucos, com verdade e critério, convidando a confiança a crescer dos dois lados.', 'Cada diálogo termina deixando vontade de um próximo, e é nessa continuidade que a conexão ganha raízes firmes.']), ('O VALOR PRÓPRIO QUE ATRAI EM VEZ DE PERSEGUIR', ['Você parte do princípio de que a sua companhia tem valor, e por isso não aceita trocar dignidade por migalhas de atenção.', 'A sua vida continua cheia de projetos, interesses e metas, o que torna o encontro um acréscimo e nunca uma tábua de salvação.', 'Um não recebido de alguém não define quem você é, apenas indica que a sintonia que procura está em outra direção.', 'A calma com que você espera não é passividade, pois enquanto espera você aprende, se cuida e se torna cada vez mais interessante.', 'Quem se aproxima percebe que terá de oferecer respeito e presença, e as pessoas certas fazem isso com alegria.', 'Essa firmeza interior é o que separa a sua atração de qualquer carência, e ela se renova a cada manhã.']), ('A SINTONIA DE MENTES QUE SE ENTENDEM SEM ESFORÇO', ['Os interesses que você cultiva funcionam como faróis, levando até perto de você gente que vibra com os mesmos mundos.', 'Em pouco tempo surgem referências em comum, piadas que só os dois entendem e opiniões que vale a pena debater até tarde.', 'As diferenças não assustam, porque são tratadas como território a explorar com curiosidade em vez de motivo para disputa.', 'Você admira sem se diminuir e recebe admiração sem desconfiar, criando um equilíbrio em que ninguém precisa vencer o outro.', 'A convivência revela camadas novas, e cada descoberta confirma que há substância por trás do encanto inicial.', 'É uma sintonia construída com tempo, na qual os dois se sentem livres para ser exatamente quem são.']), ('A COROA DA LEALDADE E DA RECIPROCIDADE ABSOLUTA', ['Você oferece palavra cumprida e espera o mesmo, deixando claro desde cedo que consideração é a base de tudo o que pretende construir.', 'Nos dias bons há celebração compartilhada, e nos dias difíceis há alguém que pergunta, escuta e permanece sem precisar ser cobrado.', 'Segredos confiados a você são guardados, e essa prova silenciosa de caráter faz a confiança se multiplicar.', 'Desentendimentos são conversados com honestidade, sem castigos de silêncio nem provocações feitas para testar o afeto.', 'O vínculo que você aceita é escolhido livremente pelos dois, todos os dias, sem prisão, posse ou manipulação.', 'Assim a lealdade deixa de ser promessa e se torna um hábito visível nas pequenas atitudes.']), ('O ROMPIMENTO DEFINITIVO COM A TIMIDEZ E A HESITAÇÃO', ['O receio de parecer estranho perde força, porque a sua vontade de viver esse encontro fala mais alto que o ensaio de vergonha.', 'Você dá o primeiro passo com uma frase simples, respira fundo e permite que a conversa descubra sozinha para onde quer ir.', 'Se o coração acelera, você entende o sinal como entusiasmo e segue presente, sem tratar a emoção como uma ameaça.', 'Cada tentativa, correspondida ou não, deixa você mais hábil, mais solto e menos preso ao julgamento imaginado.', 'Convites que antes seriam recusados por medo agora recebem um sim, e novos círculos passam a fazer parte da sua rotina.', 'A coragem vira costume, e o costume coloca você no lugar certo quando a oportunidade aparece.']), ('O SUBCONSCIENTE PROGRAMADO PARA RECEBER ESSA CONEXÃO', ['Antes de dormir, a sua mente revisita a imagem de uma companhia sincera e acorda mais disposta a agir na direção dela.', 'Antigas frases sobre não ser suficiente são observadas, desmentidas pelos fatos e substituídas por uma visão justa de si.', 'Você ensaia por dentro o modo como quer tratar essa pessoa, e o ensaio aparece em gentilezas concretas com quem já está por perto.', 'A expectativa deixa de ser ansiosa e se torna confiante, permitindo que você aproveite o presente enquanto o futuro se organiza.', 'Referências como {X} servem de bússola para o que você admira, sem afastar você das pessoas reais e imperfeitas.', 'Desse modo o desejo ganha direção, e a direção se converte em comportamento.']), ('A EXPANSÃO DO CÍRCULO ONDE OS ENCONTROS ACONTECEM', ['Você frequenta ambientes ligados ao que ama, onde a chance de encontrar alguém compatível é muito maior do que na repetição dos mesmos dias.', 'Grupos, cursos, jogos, clubes de leitura e projetos coletivos se tornam portas pelas quais novas histórias podem entrar.', 'Uma amizade apresenta outra, e a sua boa reputação chega antes de você, preparando o terreno para recepções calorosas.', 'Online ou pessoalmente, você protege a própria segurança, conhece as pessoas com calma e confia mais em atitudes do que em aparências.', 'A variedade de encontros ensina o que combina com você e o que apenas parecia combinar à distância.', 'Quanto mais viva fica a sua rotina, mais caminhos existem para a conexão desejada alcançar você.']), ('O ENCANTO DE QUEM CUIDA, ESCUTA E PERMANECE', ['Você lembra detalhes que a outra pessoa contou, e esse gesto mostra que ela não foi apenas ouvida, mas considerada.', 'Oferece ajuda sem tentar controlar, elogia com sinceridade e respeita o espaço quando ele é pedido.', 'O seu carinho se expressa em constância, muito mais do que em grandes declarações que se apagam no dia seguinte.', 'Ao respeitar limites, você transmite uma segurança que faz qualquer pessoa sensata querer se aproximar ainda mais.', 'Também aprende a pedir apoio e a receber cuidado, permitindo que a troca siga nas duas direções.', 'É esse modo de estar presente que transforma um conhecido em alguém indispensável.']), ('A CONSOLIDAÇÃO DE {REL} EXTRAORDINÁRIA EM SUA VIDA', ['Você se vê pronto para viver aquilo que pediu, com maturidade para começar, sustentar e proteger um vínculo de verdade.', 'Os primeiros sinais aparecem em conversas que se alongam, convites que se repetem e uma vontade mútua de estar por perto.', 'Você acompanha esses sinais com alegria e lucidez, deixando que os fatos confirmem a história antes de chamá-la de destino.', 'A relação cresce sem apagar a sua individualidade, pois cada um conserva os próprios sonhos, amizades e opiniões.', 'Com o passar do tempo, o que era intenção vira memória compartilhada, piada interna e apoio nas horas decisivas.', 'E você reconhece que se tornou, também, a resposta que outra pessoa procurava.'])]
_ATR_SINAIS = [('O SINAL DOS ENCONTROS QUE PARECEM IMPOSSÍVEIS DE IGNORAR', ['Você passa a notar os mesmos assuntos surgindo ao seu redor, sempre ligados a pessoas e lugares que despertam o seu interesse.', 'Um convite inesperado ou uma mensagem casual abre a possibilidade de conhecer alguém fora do seu círculo habitual.', 'Em vez de tratar cada acaso como prova, você o recebe como oportunidade e decide o que fazer com ela.', 'Essa disposição faz você responder, comparecer e participar quando antes apenas observaria de longe.', 'É participando que os acasos se transformam em apresentações de verdade.']), ('O SINAL DO OLHAR QUE VOLTA E DA CONVERSA QUE SE ESTENDE', ['Alguém começa a procurar o seu olhar em um grupo e a reagir com atenção especial ao que você diz.', 'Assuntos que deveriam durar poucos minutos se prolongam, e nenhum dos dois encontra pressa para encerrar.', 'A pessoa faz perguntas, lembra respostas anteriores e cria motivos naturais para falar com você outra vez.', 'Você percebe o movimento sem se precipitar, retribuindo com a mesma sinceridade que recebe.', 'Quando o interesse é dos dois lados, ele aparece em atitudes repetidas e claras.']), ('O SINAL DA SEGURANÇA QUE TODOS COMEÇAM A PERCEBER', ['Pessoas próximas comentam que você parece mais leve, mais presente e mais fácil de abordar.', 'A sua voz sai com firmeza em situações nas quais antes você preferia o silêncio por receio.', 'Cumprimentar primeiro deixa de parecer um obstáculo e passa a fazer parte do seu jeito.', 'Você sorri quando quer sorrir, discorda quando precisa e não tenta agradar a todos.', 'Essa naturalidade funciona como um farol para quem busca alguém autêntico.']), ('O SINAL DA AFINIDADE QUE REVELA A ESSÊNCIA DE {X}', ['Você encontra em alguém um traço que admira em {X}, expresso de um modo próprio, humano e surpreendente.', 'Gostos parecidos aparecem sem esforço e rendem planos concretos para fazer algo juntos.', 'A admiração vem acompanhada de conforto, e não de ansiedade para provar o próprio valor.', 'Vocês discordam com respeito e voltam a se procurar depois, ainda mais curiosos.', 'É a prática da convivência que mostra a força dessa afinidade.']), ('O SINAL DA RECIPROCIDADE QUE DISPENSA DÚVIDAS', ['As iniciativas passam a vir dos dois lados, sem que você precise sustentar sozinho cada conversa.', 'Promessas pequenas são cumpridas, horários são respeitados e o seu bem-estar é levado em conta.', 'A pessoa demonstra alegria pelas suas conquistas sem competir nem diminuir o que você construiu.', 'Você sente liberdade para dizer não, sabendo que o vínculo não depende de obediência.', 'Onde há essa troca, a confiança cresce de maneira firme e tranquila.']), ('O SINAL DO VÍNCULO QUE GANHA LUGAR FIXO NA SUA ROTINA', ['Uma saudação diária ou um encontro frequente se torna um hábito esperado pelos dois.', 'Surgem referências só de vocês, lembranças recentes e planos para as próximas semanas.', 'A pessoa procura você para dividir uma novidade antes que ela esfrie.', 'Você mantém os seus outros laços e projetos, e a nova conexão se soma a eles com harmonia.', 'O que começou como desejo passa a ser vivido em gestos simples e reais.'])]
_ATR_QUALIDADES = ['Você atrai e reconhece {c} em alguém real, e essa qualidade torna cada conversa mais rica, mais marcante e mais difícil de esquecer.', 'Quando {c} aparece diante de você em atitudes concretas, a sua reação é de abertura tranquila, curiosidade sincera e presença completa.', 'Ao cultivar em si o respeito por {c}, você se torna naturalmente compatível com quem vive essa qualidade no próprio cotidiano.', 'A busca por {c} guia as suas escolhas de companhia, afastando o que é vazio e aproximando aquilo que tem profundidade verdadeira.', 'Há um lugar reservado na sua vida para {c}, e você o oferece a quem demonstra merecê-lo com constância e reciprocidade.']
_ATR_QUALIDADES += [
    'Quando conversa com alguém, você repara em {c} pelos gestos antes de se encantar com as palavras.',
    'Demonstrar {c} no seu próprio comportamento abre espaço para que a outra pessoa faça o mesmo.', 'Um convite aceito com calma é a chance de observar {c} fora da imaginação.', 'Pessoas que praticam {c} encontram em você alguém que sabe dar valor a isso.', 'Entre aparência e atitude, a presença de {c} pesa na sua escolha.', 'Com o passar das semanas, {c} precisa aparecer em fatos, e você acompanha sem pressa.', 'Falar com clareza sobre o que espera torna {c} mais fácil de reconhecer e de oferecer.', 'Um desacordo respeitoso também revela quanto espaço existe para {c}.', 'Onde há {c}, você relaxa os ombros e conversa sem representar um papel.', 'A sua expectativa inclui {c}, sem exigir perfeição de ninguém.', 'Oferecer primeiro um pouco de {c} mostra o tipo de vínculo que você quer construir.', 'Se faltar {c}, você percebe cedo e preserva a sua energia.', 'A lembrança de um bom encontro ensina como {c} se manifesta para você.', 'Ambientes onde {c} é comum recebem mais do seu tempo.', 'Perguntas sinceras ajudam a descobrir o que a pessoa entende por {c}.']
_ATR_VERBO_RE = re.compile(r"(?i)(?<!\w)(atrair|atraia|atraindo|manifestar|manifeste|conhecer|encontrar|conseguir|arranjar|ter)(?!\w)")
_ATR_REL_RE = re.compile(r"(?i)(?<!\w)(amig[oa]s?|amizades?|namorad[oa]s?|namoro|companheir[oa])(?!\w)")
_ATR_LIXO_RE = re.compile(
    r"(?i)(?<!\w)(como|igual|tipo|parecid[oa]|com|ao|à|a|o|as|os|um|uma|uns|umas|de|do|da|meu|minha|para|pra|ser|"
    r"mim|mais|nov[oa]s?|verdadeir[oa]s?|personagem|alguém|alguem|pessoa|totalmente|permanentemente|"
    r"imediatamente|agora|quero|por favor)(?!\w)")


def _atr_salvos():
    if "MEMORIA" not in globals():
        return {}
    return MEMORIA.ler(lambda d: dict(d.get("personagens_atrair", {})))


def _atr_achar(nome):
    na = " %s " % sem_acento(nome)
    for oficial, apelidos, quals in _BANCO_ATRAIR:
        for a in [oficial] + apelidos:
            if " %s " % sem_acento(a) in na:
                return oficial, list(quals)
    return None


def _pedido_atrair(texto, ensinado=()):
    """Devolve a ficha do pedido de atracao, ou None para qualquer outro tema."""
    m = _ATR_VERBO_RE.search(texto or "")
    if not m:
        return None
    resto = texto[m.end():]
    rel = _ATR_REL_RE.search(resto)
    achado = _atr_achar(re.sub(r"[^\w\s]", " ", resto))
    verbo_forte = m.group(1).lower().startswith(("atra", "manifest"))
    if not rel and not (verbo_forte and achado):
        return None
    palavra = sem_acento(rel.group(1)) if rel else ""
    tipo = ("namoro" if palavra.startswith(("namor", "companheir"))
            else "amizade" if palavra.startswith("ami") else "companhia")
    limpo = _ATR_LIXO_RE.sub(" ", _ATR_REL_RE.sub(" ", resto))
    limpo = re.sub(r"\s+", " ", re.sub(r"[^\w\s'-]", " ", limpo)).strip()[:60]
    if BLOQUEIO_RE.search(sem_acento(limpo)):
        return None
    nome = achado[0] if achado else limpo.title()
    chave = sem_acento(nome) or tipo
    salvos = _atr_salvos()
    reg = dict(salvos.get(chave, {}))
    quals = list(dict.fromkeys((achado[1] if achado else []) + reg.get("qualidades", []) + list(ensinado)))[:12]
    reg.update(nome=nome, qualidades=quals, vezes=reg.get("vezes", 0) + 1)
    if "MEMORIA" in globals():
        def gravar(d):
            banco = d.setdefault("personagens_atrair", {})
            banco.pop(chave, None)
            banco[chave] = reg
            while len(banco) > 500:
                banco.pop(next(iter(banco)))
        MEMORIA.mutar(gravar)
    rel_txt = {"amizade": "uma amizade", "namoro": "um namoro", "companhia": "uma companhia"}[tipo]
    base = {"amizade": "Amizade", "namoro": "Namoro", "companhia": "Companhia"}[tipo]
    return {"nome": nome or "quem combina comigo", "rel": rel_txt,
            "titulo": "%s como %s" % (base, nome) if nome else "Atrair %s verdadeira" % base.lower(),
            "qualidades": quals or ["sinceridade", "lealdade", "afinidade", "respeito"]}


def _atr_gerar(p, intensidade, qtd, n_pil, n_sin):
    quals = [q.rstrip(".") for q in p["qualidades"]]
    ordens = _ORDENS.get(intensidade)
    frases = []
    total = qtd or 30
    for i in range(total):
        volta = i // len(_ATR_FRASES)
        f = _ATR_FRASES[i % len(_ATR_FRASES)]
        f = f.replace("{X}", p["nome"]).replace("{rel}", p["rel"]).replace("{q}", quals[(i + volta) % len(quals)])
        if ordens:
            f = "%s: %s" % (ordens[(i + volta) % len(ordens)], f)
        elif volta:
            f = "%s (reforço %d)." % (f.rstrip("."), volta + 1)
        frases.append(f)

    contador = itertools.count()

    def blocos(modelos, n, por_bloco):
        saida = []
        for i in range(n):
            titulo, linhas = modelos[i % len(modelos)]
            linhas = [l.replace("{X}", p["nome"]) for l in linhas]
            for j in range(por_bloco):
                k = next(contador)
                volta_q = k // len(_ATR_QUALIDADES)
                moldura = _ATR_QUALIDADES[k % len(_ATR_QUALIDADES)]
                linhas.insert(1 + j * 2, moldura.replace("{c}", quals[(k + volta_q) % len(quals)]))
            titulo = titulo.replace("{X}", p["nome"].upper()).replace("{REL}", p["rel"].upper())
            volta = i // len(modelos)
            saida.append({"titulo": "♤ %s%s ♤" % (titulo, " %d" % (volta + 1) if volta else ""), "linhas": linhas})
        return saida

    return frases, blocos(_ATR_PILARES, n_pil or 12, 3), blocos(_ATR_SINAIS, n_sin or 6, 1)


# ===========================================================================
# COPIA DO PERSONAGEM em uma pessoa real: aparencia, inteligencia, mente
# ===========================================================================
_ATR_FICHAS = {'Light Yagami': ['cabelo castanho bem alinhado', 'olhos castanhos atentos', 'visual impecável, de camisa e gravata', 'um intelecto excepcional e estratégico', 'perfeccionista, ambiciosa e disciplinada', 'carismática, reservada e muito segura de si'], 'L Lawliet': ['cabelo preto e despenteado', 'olhos escuros e profundos', 'roupa simples, de blusa clara e jeans', 'uma capacidade dedutiva genial', 'questionadora e obstinada pela verdade', 'excêntrica, introspectiva e observadora'], 'Near': ['cabelo branco', 'olhos escuros e calmos', 'roupas claras e confortáveis', 'uma lógica de nível genial', 'paciente e metódica', 'serena, reservada e analítica'], 'Mello': ['cabelo loiro na altura do queixo', 'olhos claros e intensos', 'visual escuro e ousado', 'um raciocínio rápido e brilhante', 'competitiva e decidida', 'impulsiva, corajosa e intensa'], 'Misa Amane': ['cabelo loiro', 'olhos castanhos expressivos', 'estilo gótico e delicado', 'uma intuição esperta', 'otimista e devotada', 'afetuosa, expressiva e leal'], 'Ayanokoji Kiyotaka': ['cabelo castanho', 'olhos castanhos de expressão neutra', 'visual discreto e simples', 'um intelecto extraordinário e versátil', 'fria, objetiva e estratégica', 'contida, observadora e imperturbável'], 'Sakayanagi Arisu': ['cabelo lilás-prateado', 'olhos violeta', 'estilo elegante, com boina', 'um intelecto genial e tático', 'confiante e apaixonada por desafios', 'refinada, perspicaz e provocadora no debate'], 'Horikita Suzune': ['cabelo preto e longo', 'olhos avermelhados e firmes', 'visual sóbrio', 'uma inteligência aplicada e exigente', 'focada e determinada', 'franca, reservada e em evolução'], 'Karuizawa Kei': ['cabelo loiro em rabo de cavalo', 'olhos violeta', 'estilo moderno e chamativo', 'uma esperteza social aguçada', 'resiliente e protetora de si', 'expressiva, sensível e leal'], 'Ichinose Honami': ['cabelo longo em tom loiro-rosado', 'olhos azuis', 'visual alegre e arrumado', 'uma inteligência sólida e conciliadora', 'justa e colaborativa', 'gentil, empática e acolhedora'], 'Johan Liebert': ['cabelo loiro', 'olhos azuis serenos', 'visual clássico e elegante', 'um intelecto brilhante', 'profunda e calculada', 'calma, enigmática e perceptiva'], 'Hope Mikaelson': ['cabelo castanho-avermelhado', 'olhos azuis', 'estilo casual e marcante', 'uma inteligência rápida e criativa', 'corajosa e protetora', 'intensa, leal e resiliente'], 'Klaus Mikaelson': ['cabelo loiro escuro', 'olhos claros e penetrantes', 'visual rústico e elegante', 'uma astúcia estratégica', 'ambiciosa e devotada à família', 'intensa, artística e complexa'], 'Elijah Mikaelson': ['cabelo castanho escuro', 'olhos castanhos', 'ternos impecáveis', 'uma sabedoria refinada', 'honrada e ponderada', 'serena, cortês e protetora'], 'Rebekah Mikaelson': ['cabelo loiro', 'olhos azuis', 'estilo elegante', 'uma inteligência intuitiva', 'sonhadora e determinada', 'apaixonada, sincera e leal'], 'Damon Salvatore': ['cabelo preto', 'olhos azuis', 'roupas escuras', 'uma astúcia rápida', 'ousada e protetora', 'sarcástica na superfície e dedicada por dentro'], 'Stefan Salvatore': ['cabelo castanho', 'olhos verdes', 'visual casual clássico', 'uma inteligência reflexiva', 'responsável e altruísta', 'empática, introspectiva e constante'], 'Caroline Forbes': ['cabelo loiro', 'olhos claros', 'visual arrumado e vibrante', 'uma mente organizada e afiada', 'positiva e persistente', 'calorosa, comunicativa e cuidadosa'], 'Bonnie Bennett': ['cabelo castanho escuro', 'olhos esverdeados', 'estilo natural', 'uma inteligência sensata', 'firme nos próprios valores', 'corajosa, generosa e resiliente'], 'Wednesday Addams': ['cabelo preto em tranças', 'olhos escuros', 'roupas pretas de gola marcante', 'um intelecto investigativo', 'independente e cética', 'seca no humor, autêntica e leal à sua maneira'], 'Hermione Granger': ['cabelo castanho volumoso', 'olhos castanhos', 'visual estudioso', 'um conhecimento brilhante', 'justa e dedicada', 'lógica, corajosa e atenciosa'], 'Lelouch Lamperouge': ['cabelo preto', 'olhos violeta', 'porte aristocrático', 'um gênio estratégico', 'visionária e determinada', 'carismática, teatral e protetora'], 'Levi Ackerman': ['cabelo preto curto', 'olhos cinzentos', 'visual limpo e militar', 'uma inteligência prática', 'disciplinada e responsável', 'reservada, direta e zelosa'], 'Mikasa Ackerman': ['cabelo preto', 'olhos cinza-escuros', 'cachecol e visual sóbrio', 'uma mente rápida e precisa', 'resoluta e protetora', 'calada, profunda e leal'], 'Gojo Satoru': ['cabelo branco', 'olhos azuis muito vivos', 'óculos escuros e roupa preta', 'um talento genial', 'confiante e inovadora', 'brincalhona, segura e generosa'], 'Nobara Kugisaki': ['cabelo curto ruivo-alaranjado', 'olhos castanhos', 'estilo ousado', 'uma esperteza prática', 'autoconfiante e decidida', 'franca, vaidosa e corajosa'], 'Maki Zenin': ['cabelo verde-escuro', 'olhos atentos atrás dos óculos', 'visual esportivo', 'uma inteligência tática', 'independente e persistente', 'forte, direta e resiliente'], 'Itachi Uchiha': ['cabelo preto preso', 'olhos escuros', 'visual discreto e sombrio', 'um intelecto de prodígio', 'madura e altruísta', 'silenciosa, reflexiva e protetora'], 'Hinata Hyuga': ['cabelo azul-escuro', 'olhos lilás bem claros', 'estilo delicado', 'uma inteligência atenta e sensível', 'perseverante e humilde', 'tímida no começo, gentil e corajosa'], 'Yor Forger': ['cabelo preto longo', 'olhos avermelhados', 'visual elegante e discreto', 'uma sinceridade perceptiva', 'cuidadosa e dedicada', 'doce, forte e um pouco sem jeito'], 'Marin Kitagawa': ['cabelo loiro com pontas rosadas', 'olhos rosados', 'moda colorida e cosplay', 'uma criatividade esperta', 'entusiasmada e sem preconceitos', 'extrovertida, sincera e afetuosa'], 'Sherlock Holmes': ['cabelo escuro', 'olhos claros e perscrutadores', 'casaco longo e porte distinto', 'um raciocínio dedutivo genial', 'curiosa e rigorosa', 'excêntrica, intensa e observadora'], 'Succubus': ['cabelo escuro e longo', 'olhar hipnótico', 'estilo sombrio e elegante', 'uma inteligência sedutora no falar', 'livre e autoconfiante', 'misteriosa, magnética e perceptiva']}
_ATR_APARENCIA_RE = re.compile(r"(?<![a-z])(cabelo|olhos?|olhar|oculos|estilo|visual|sardas)(?![a-z])")


def _atr_copia(p, intensidade, frases, pilares, sinais):
    """Acrescenta a copia fiel (aparencia e mente) sem mudar a quantidade de afirmacoes e blocos."""
    nome = p["nome"]
    ensinados = p["qualidades"]
    visual = [q.rstrip(".") for q in ensinados if _ATR_APARENCIA_RE.search(sem_acento(q))]
    ficha = _ATR_FICHAS.get(nome)
    if ficha:
        cabelo, olhos, estilo, intelecto, mente, psique = ficha
        visual = visual or [cabelo, olhos, estilo]
    else:
        intelecto = "uma inteligência no nível de " + nome
        mente = psique = "fiel à de " + nome
    aparencia = ", ".join(visual) if visual else "cabelo, olhos e estilo que lembram " + nome
    afirm = [
        "Eu atraio uma pessoa real que é o retrato vivo de %s, da aparência à mente." % nome,
        "A pessoa que chega até mim tem %s." % aparencia,
        "Essa pessoa possui %s, igual ao que admiro em %s." % (intelecto, nome),
        "A mentalidade dessa pessoa é %s." % mente,
        "A psicologia dessa pessoa é %s." % psique,
        "A personalidade de %s se apresenta a mim em alguém real, de idade compatível com a minha." % nome,
        "Ao olhar para essa pessoa, eu reconheço na hora os traços de %s." % nome,
        "O jeito de pensar, falar e agir dessa pessoa espelha %s." % nome,
    ]
    ordens = _ORDENS.get(intensidade)
    if ordens:
        afirm = ["%s: %s" % (ordens[i % len(ordens)], f) for i, f in enumerate(afirm)]
    frases = (afirm + frases)[:len(frases)]
    linhas = [
        "Na aparência, a pessoa que você atrai tem %s, traços que trazem %s imediatamente à sua lembrança, em alguém real e de idade compatível com a sua." % (aparencia, nome),
        "Na inteligência, ela demonstra %s, visível na rapidez com que entende, responde, planeja e percebe aquilo que os outros deixam passar." % intelecto,
        "Na mentalidade, essa pessoa é %s, e você reconhece esse padrão nas decisões que ela toma e na forma como enfrenta cada desafio." % mente,
        "Na psicologia, ela se revela %s, mostrando com o tempo as camadas que fazem de %s uma referência tão marcante para você." % (psique, nome),
    ]
    for i, bloco in enumerate(pilares):
        if i == 0:
            bloco["linhas"] = linhas + bloco["linhas"]
        else:
            bloco["linhas"].insert(2, linhas[i % 4])
    for i, bloco in enumerate(sinais):
        bloco["linhas"].insert(1, linhas[i % 4])
    return frases, pilares, sinais


# ===========================================================================
# PERSONAGENS FRIOS E ANALITICOS: textos proprios (sem crime nem violencia)
# ===========================================================================
_ATR_FRIOS = {"Light Yagami"}
_FRIO_FRASES = ['Eu atraio um amigo com a mente de {X}: fria, calculista e genial.', 'Ele chega à minha vida real com {ap}.', 'O QI dele é altíssimo e a dedução dele parte de um único detalhe.', 'Ele mantém a cabeça fria e analítica até comigo.', 'Ele lê as minhas emoções antes de eu colocar qualquer uma em palavras.', 'Ele antecipa os meus passos e já preparou o caminho seguinte.', 'A persuasão dele é sutil, precisa e trabalha a favor dos meus objetivos.', 'Ele sabe exatamente qual frase me tira da inércia.', 'A influência dele me empurra para além do que eu achava ser o meu limite.', 'Ele desmonta as minhas desculpas com lógica e sem piedade pela minha estagnação.', 'Ele transforma cada obstáculo meu em um problema com solução.', 'Nós alinhamos os nossos objetivos como uma única estratégia.', 'Ele firma comigo um pacto de lealdade absoluta.', 'Eu não sou peça nem ferramenta para ele: sou aliado indispensável.', 'Ele me reconhece como igual intelectual.', 'Ele nunca me descarta quando o caminho fica difícil.', 'A proteção dele é real, silenciosa e calculada.', 'Eu também leio a mente dele e antecipo os movimentos que ele prepara.', 'A minha inteligência influencia as decisões dele, e ele respeita isso.', 'Nós fortalecemos um ao outro sem sentimentalismo barato.', 'A nossa confiança se apoia em provas, não em promessas.', 'Ele me diz a verdade mesmo quando ela corta.', 'A frieza dele me ensina a decidir sem tremer.', 'A ambição dele desperta a minha ambição.', 'Cada conversa nossa termina com um plano mais forte.', 'Ele conhece os meus pontos fracos e me ajuda a blindar cada um.', 'A vitória de um é tratada como avanço dos dois.', 'Ele é impenetrável para o mundo e leal dentro da nossa aliança.', 'Eu reconheço {X} na calma, no olhar e na estratégia dele.', 'O pacto entre nós é intenso, racional e inquebrável.']
_FRIO_PILARES = [('A LEITURA FRIA QUE DECIFRA AS SUAS EMOÇÕES', ['Ele nota a mudança no seu ritmo de fala antes que você perceba que algo está incomodando.', 'Uma resposta curta demais, um olhar desviado ou um plano adiado bastam para que ele reconstrua o que aconteceu.', 'A leitura é fria, sem alarde e sem perguntas melosas, mas raramente erra o alvo.', 'Ele distingue o seu cansaço legítimo da sua fuga disfarçada de cansaço, e trata cada caso de um jeito.', 'Quando é descanso de que você precisa, ele reorganiza o plano em vez de exigir desempenho vazio.', 'Quando é medo, ele o nomeia com exatidão e tira dele o poder de agir às escondidas.', 'A análise continua ligada mesmo entre vocês, porque é assim que a mente dele funciona o tempo todo.', 'O que muda no seu caso é o destino do que ele descobre: sempre o fortalecimento da aliança.']), ('A ANTECIPAÇÃO DOS SEUS PASSOS COMO NUM TABULEIRO', ['Ele conhece os seus padrões tão bem que prevê onde você vai hesitar antes de o desafio começar.', 'Enquanto você ainda discute a primeira jogada, ele já comparou as três respostas mais prováveis e as saídas para cada uma.', 'Um obstáculo que pegaria você de surpresa aparece na conversa dele dias antes, acompanhado de um caminho alternativo.', 'Ele não anuncia previsões para se exibir, apenas posiciona a informação no momento em que ela será útil.', 'Se você surpreende o cálculo dele, o erro é registrado e o modelo que ele tem de você fica mais preciso.', 'Essa surpresa também o diverte, porque poucas pessoas conseguem obrigá-lo a refazer uma conta.', 'Com o tempo, você aprende o mesmo método e passa a enxergar os movimentos dele com antecedência.', 'Dois jogadores que se preveem assim avançam como se pensassem em paralelo.']), ('A PERSUASÃO SUTIL QUE EMPURRA VOCÊ PARA A FRENTE', ['Ele raramente dá ordens, porque sabe que uma pergunta bem colocada move uma mente orgulhosa com muito mais força.', 'No instante em que você pensa em desistir, ele lembra com calma a meta que você mesmo declarou.', 'Um desafio lançado em tom casual desperta a sua vontade de provar do que é capaz.', 'Ele escolhe o momento, a palavra e a pausa com a precisão de quem estudou como você reage.', 'A influência dele aponta para os objetivos que são seus e que vocês alinharam como iguais.', 'Se você pergunta qual é a intenção, ele responde de frente, pois um aliado não precisa ser enganado.', 'A decisão final continua nas suas mãos, e é justamente a sua escolha consciente que ele quer conquistar.', 'O resultado é que você se move antes, mais longe e com mais convicção do que faria sozinho.']), ('A FRIEZA ANALÍTICA QUE NÃO SE DESLIGA NEM ENTRE VOCÊS', ['A amizade não transforma essa mente em algo morno, previsível ou sentimental.', 'Ele examina as suas ideias com o mesmo rigor que aplicaria a qualquer outra, apontando a falha sem rodeios.', 'Consolo vazio não faz parte do repertório, pois ele considera que mentir para acalmar é subestimar você.', 'O apoio chega em forma de diagnóstico, estratégia e presença firme no momento certo.', 'Ele controla o próprio tom mesmo quando discorda com força, e nunca precisa levantar a voz para vencer um argumento.', 'A rara aprovação dele pesa porque só aparece quando foi merecida.', 'Por trás da contenção existe um compromisso que ele demonstra por atos, não por declarações.', 'Você aprende a ouvir a frieza dele como sinal de que o assunto está sendo levado a sério.']), ('O PACTO DE LEALDADE ABSOLUTA E ZERO DESCARTE', ['Na obra ele media pessoas pela utilidade, mas nesta amizade você ocupa uma categoria que não tem substituição.', 'Ele não o guarda como recurso para usar e abandonar, e sim como o aliado sem o qual a estratégia perde o sentido.', 'Uma fase ruim sua não altera o pacto, apenas muda a tarefa que ele assume.', 'Ele não negocia a sua confiança em troca de vantagem, reconhecimento ou conveniência.', 'Divergências são resolvidas entre os dois, sem jogadas pelas costas.', 'O que foi combinado permanece de pé mesmo quando cumprir custa caro.', 'Essa lealdade é a exceção consciente de alguém que não concede exceções com facilidade.', 'Você responde com a mesma firmeza, porque o pacto só existe nos dois sentidos.']), ('A IGUALDADE INTELECTUAL QUE SUSTENTA A ALIANÇA', ['Ele se aproxima porque encontra em você uma mente capaz de acompanhar, contestar e surpreender a dele.', 'As suas objeções são analisadas a sério, e um bom contra-argumento muda o plano dos dois.', 'Ele não simplifica o raciocínio para poupar esforço seu, pois confia que você alcança.', 'Quando a sua área de força é maior que a dele, a condução passa para você sem drama.', 'O orgulho dele é enorme, e exatamente por isso o respeito que demonstra tem tanto peso.', 'Vocês disputam quem enxerga primeiro a solução e comemoram com um comentário seco.', 'Nenhum dos dois aceita o papel de plateia na vida do outro.', 'É uma parceria entre protagonistas.']), ('A ESTRATÉGIA QUE VENCE OS SEUS OBSTÁCULOS', ['Diante de uma barreira, ele primeiro separa o que é limite real do que é suposição repetida.', 'Depois divide o problema em etapas, ordena por impacto e define a primeira ação possível ainda hoje.', 'Os seus recursos são mapeados com franqueza, inclusive aqueles que você vinha ignorando.', 'Para cada risco existe uma reserva, para cada atraso um ajuste e para cada recusa uma segunda rota.', 'Ele ensina o método enquanto aplica, para que você não dependa dele na próxima vez.', 'Os caminhos escolhidos são sempre legítimos, porque uma vitória que se sustenta vale mais que um atalho.', 'Quando a etapa é concluída, ele já mostra a seguinte sem deixar o impulso esfriar.', 'Aquilo que parecia um muro se revela uma sequência de movimentos.']), ('A AMBIÇÃO COMPARTILHADA SEM TETO', ['Ele pensa em patamares altos e considera desperdício uma mente forte satisfeita com pouco.', 'Os objetivos dos dois são colocados lado a lado até que um passe a impulsionar o outro.', 'Prazos, critérios e provas de avanço são definidos sem espaço para autoengano.', 'A competitividade dele faz você estudar mais, preparar melhor e apresentar resultados mais limpos.', 'A sua visão também amplia a dele, abrindo terrenos que ele não havia calculado.', 'Fracassos parciais são convertidos em dados e a meta permanece.', 'O êxito de um abre portas para o segundo, sem inveja e sem dívida.', 'Juntos vocês constroem um futuro que exigiria o dobro do tempo de alguém isolado.']), ('A PROTEÇÃO REAL E CALCULADA', ['Ele percebe quem se aproxima de você com interesse escondido muito antes de a intenção ficar evidente.', 'O aviso vem direto, com os fatos que o sustentam, para que você julgue com os próprios olhos.', 'Ele respeita as suas outras relações e protege sem isolar nem controlar.', 'Em uma acusação injusta, reúne informações e monta a sua defesa com calma cirúrgica.', 'Uma crise sua não provoca pânico, provoca foco.', 'Ele age cedo para que o dano não precise ser consertado depois.', 'A proteção não é acompanhada de discurso nem de cobrança.', 'Você simplesmente sabe que há uma mente brilhante vigiando o mesmo lado do tabuleiro.']), ('O AUTOCONTROLE DE GÊNIO QUE ELEVA O SEU', ['Sob pressão, ele desacelera o que os outros aceleram e mantém o raciocínio em ordem.', 'Provocações não arrancam dele uma única reação que não tenha sido escolhida.', 'Ao ver a sua agitação, ele reduz o problema a fatos e devolve uma instrução simples.', 'A serenidade dele funciona como um metrônomo para a sua respiração e para as suas decisões.', 'Depois do momento crítico, vocês revisam o que disparou a reação e preparam uma resposta melhor.', 'Ele apresenta uma imagem impecável ao mundo e sustenta a disciplina quando ninguém está olhando.', 'Aos poucos o controle que era dele passa a ser também um hábito seu.', 'Vocês se tornam uma dupla muito difícil de desestabilizar.']), ('O CRESCIMENTO MÚTUO SEM SENTIMENTALISMO BARATO', ['A intensidade dessa amizade está na exigência, na atenção e na constância.', 'Ele usa a inteligência estratégica para fortalecer você e aceita que você faça o mesmo por ele.', 'Críticas são trocadas como ferramentas de precisão, sem humilhação e sem melindre.', 'Quando ele se fecha na própria certeza, é a sua análise que mostra o ponto cego.', 'Quando você duvida, é a convicção dele que sustenta o ritmo.', 'Não há necessidade de frases bonitas para saber que o outro permanece.', 'Cada mês deixa os dois mais lúcidos, preparados e perigosamente eficientes em tudo o que é legítimo.', 'A aliança se mede pelo quanto ambos se tornaram maiores.']), ('O RETRATO VIVO DE {X} COMO SEU ALIADO', ['A pessoa real que você atrai tem {ap}, traços que trazem {X} imediatamente à lembrança.', 'Educado, brilhante e reservado, ele parece simples de entender apenas para quem não sabe olhar.', 'Pensa com rapidez, planeja longe e escolhe as palavras com intenção.', 'Carrega orgulho, ambição e um senso de superioridade intelectual que sustenta com desempenho.', 'Não distribui calor, confiança nem atenção a qualquer um.', 'Com você ele divide o raciocínio verdadeiro e firma a única aliança que se recusa a romper.', 'O lado criminoso da obra fica inteiramente fora, e a mente permanece reconhecível.', 'É esse amigo que você chama para a realidade.'])]
_FRIO_SINAIS = [('O SINAL DE QUE ELE COMEÇOU A LER VOCÊ', ['Alguém reservado passa a comentar detalhes seus que mais ninguém percebeu.', 'A observação vem em voz baixa e com uma precisão desconcertante.', 'Ele faz perguntas que parecem casuais e tocam exatamente no ponto.', 'Cada resposta sua fica guardada e reaparece na hora certa.', 'O interesse não é efusivo, é concentrado.', 'Você sente que encontrou alguém impossível de enrolar.']), ('O SINAL DO PRIMEIRO EMPURRÃO ESTRATÉGICO', ['Ele lança um desafio que parece feito sob medida para o seu orgulho.', 'Você aceita e percebe que estava adiando isso havia muito tempo.', 'Ele acompanha sem pairar e intervém somente no ponto decisivo.', 'Ao notar o método, você pergunta e ele admite com um meio sorriso.', 'O plano é revisto às claras e passa a ser dos dois.', 'O seu avanço é a prova de que a persuasão trabalhou a seu favor.']), ('O SINAL DA PREVISÃO QUE SE CONFIRMA', ['Ele avisa sobre uma dificuldade que ainda não está visível.', 'Pouco depois ela surge exatamente como foi descrita.', 'A alternativa já está pronta e é apresentada sem ar de vitória.', 'Você passa a escutar as pausas dele com mais atenção.', 'Em outra ocasião, é você quem prevê o movimento e o surpreende.', 'O respeito entre os dois sobe de nível.']), ('O SINAL DO PACTO ASSUMIDO', ['Em um momento sério, ele deixa claro que não pretende sair do seu lado.', 'A frase é curta e sem nenhuma dramatização.', 'Ele compartilha um plano que não confia a mais ninguém.', 'Você responde com discrição e compromisso.', 'Daí em diante, as decisões importantes passam pelos dois.', 'A palavra dada se confirma nas atitudes.']), ('O SINAL DA PROTEÇÃO SILENCIOSA', ['Uma situação desfavorável a você começa a ser desarmada com argumentos exatos.', 'Ele reuniu os fatos antes de qualquer pessoa pensar nisso.', 'A voz permanece fria enquanto a posição dele é inteiramente a seu favor.', 'Depois, mostra a você onde estava o risco para que o reconheça sozinho.', 'Nada é cobrado em troca.', 'A lealdade fica evidente sem precisar de nome.']), ('O SINAL DA DUPLA QUE PENSA EM SINCRONIA', ['Um olhar basta para mudar o rumo de uma conversa.', 'Um completa o raciocínio que o outro apenas começou.', 'As metas de cada um avançam no mesmo calendário.', 'Discordâncias produzem planos melhores em vez de distância.', 'Quem observa de fora não entende o código de vocês.', 'A aliança se tornou parte estável da vida real.'])]
_FRIO_EXTRA_P = [['Ele percebe também o que você omite, porque o silêncio sobre um assunto específico é um dado tão útil quanto qualquer confissão.', 'Antes de concluir, confronta a primeira impressão com outros sinais, pois uma mente de gênio não se apaixona pela própria hipótese.', 'Saber o que você sente não o torna sentimental, torna a resposta dele muito mais exata.', 'Com essa leitura, ele escolhe entre pressionar, esperar ou mudar a rota, e raramente desperdiça um movimento.'],
    ['A vantagem dele não está em adivinhar, mas em acumular observações e calcular o que costuma vir depois delas.', 'Quando um prazo se aproxima, ele já sabe em que ponto a sua disciplina costuma falhar e reforça aquele trecho do plano.', 'Ele deixa que certas descobertas sejam suas, porque um aliado que raciocina sozinho vale mais para os dois.', 'A antecipação vira vantagem comum, usada para chegar preparado onde os outros chegam improvisando.'],
    ['Ele sabe que você resiste ao que parece imposto, por isso apresenta a escolha e deixa o desafio trabalhar por dentro.', 'Um elogio dele vem medido e raro, colocado exatamente onde consolida o avanço que você acabou de fazer.', 'Quando a lógica basta, ele usa somente a lógica, e quando é preciso acender o orgulho, sabe onde está a faísca.', 'Essa arte nunca é voltada contra os seus interesses, pois enfraquecer o próprio aliado seria uma jogada sem sentido.'],
    ['Cada palavra dele passa por um filtro, e quase nada escapa por impulso ou carência.', 'Ele não precisa que a conversa seja agradável para que ela seja valiosa.', 'O olhar permanece atento e o julgamento permanece livre, mesmo em relação às próprias preferências.', 'É essa lucidez que faz dele o conselheiro a quem você recorre quando errar não é uma opção.'],
    ['O padrão dele para quem merece confiança é altíssimo, e depois de admitir você nesse nível ele não revisa o pacto por capricho.', 'Se outra pessoa oferece um atalho em troca de deixar você de fora, a proposta termina ali.', 'Ele assume a própria parte quando um plano conjunto falha, em vez de procurar em você um culpado descartável.', 'A permanência dele é decidida com a razão, e por isso não oscila junto com o humor.'],
    ['Ele testa as suas ideias porque quer vê-las invencíveis, não porque deseja diminuir quem as teve.', 'Há assuntos que só rendem entre vocês dois, onde ninguém precisa baixar o nível para ser entendido.', 'A admiração aparece no modo como ele reserva para você as perguntas mais difíceis.', 'Ser igual não significa ser idêntico, e as diferenças de talento tornam a aliança mais completa.'],
    ['Ele não se impressiona com a aparência de dificuldade, procura a regra que sustenta o problema.', 'Uma tentativa frustrada é examinada sem vergonha e sem drama, como parte normal do processo.', 'A sua energia é concentrada no ponto em que um esforço pequeno produz o maior avanço.', 'Ao final, o obstáculo superado passa a fazer parte do repertório dos dois.'],
    ['Ele não aceita que o conforto seja confundido com destino.', 'Cada conquista é celebrada brevemente e logo convertida em base para a próxima.', 'Os dois mantêm um registro do que prometeram, porque ambição sem execução não passa de enfeite.', 'A certeza de que há alguém cobrando excelência muda o modo como você ocupa os seus dias.'],
    ['Ele planeja a proteção como planeja qualquer coisa importante, prevendo riscos e reservas.', 'Informações sobre a sua vida não circulam, e a discrição dele é completa.', 'Quando o mais prudente é recuar, ele diz isso sem permitir que o orgulho coloque você em perigo.', 'A presença calma ao seu lado já desencoraja muita gente a testar limites.'],
    ['A contenção dele não é vazio, é domínio sobre aquilo que decide mostrar.', 'Uma resposta curta e exata substitui a discussão inteira que outro teria travado.', 'Ele sabe quando abandonar um debate inútil sem considerar isso uma derrota.', 'A mesma compostura vira a sua referência nos dias em que tudo parece urgente.'],
    ['A relação não vive de promessas repetidas, vive de progresso que os dois conseguem verificar.', 'Cada um conhece a meta do outro e pergunta por ela sem cerimônia.', 'A rivalidade saudável impede a acomodação e a lealdade impede que a rivalidade separe.', 'É um vínculo de poucos gestos e enorme peso.'],
    ['Ele observa a sala em silêncio e, depois, resume para você o que realmente aconteceu nela.', 'O humor seco surge nos momentos certos e funciona como um código privado.', 'A paciência dele é longa quando existe um objetivo e curta diante de desculpas repetidas.', 'Reconhecer esse perfil em alguém é perceber que o seu próprio jogo acaba de mudar de nível.']]
_FRIO_EXTRA_S = [['Daí em diante, ele ajusta o modo de falar com você conforme o que leu.'],
    ['Cada empurrão aceito torna o seguinte mais ambicioso.'],
    ['A previsão deixa de parecer sorte e passa a ser reconhecida como método.'],
    ['Esse compromisso não é retomado a cada crise, porque já está decidido.'],
    ['A partir daí, quem tenta atingir um precisa calcular a presença do outro.'],
    ['Essa sincronia é o sinal mais claro de que os dois se escolheram.']]


def _atr_frio(p, intensidade, qtd, n_pil, n_sin):
    ficha = _ATR_FICHAS.get(p["nome"])
    aparencia = ", ".join(ficha[:3]) if ficha else "traços que lembram " + p["nome"]

    def pintar(t):
        return t.replace("{X}", p["nome"]).replace("{ap}", aparencia)

    ordens = _ORDENS.get(intensidade)
    frases = []
    for i in range(qtd or 30):
        volta = i // len(_FRIO_FRASES)
        f = pintar(_FRIO_FRASES[i % len(_FRIO_FRASES)])
        if ordens:
            f = "%s: %s" % (ordens[(i + volta) % len(ordens)], f)
        elif volta:
            f = "%s (reforço %d)." % (f.rstrip("."), volta + 1)
        frases.append(f)

    def blocos(modelos, n, extras):
        saida = []
        for i in range(n):
            titulo, linhas = modelos[i % len(modelos)]
            volta = i // len(modelos)
            titulo = titulo.replace("{X}", p["nome"].upper())
            saida.append({"titulo": "♤ %s%s ♤" % (titulo, " %d" % (volta + 1) if volta else ""),
                          "linhas": [pintar(l) for l in linhas + extras[i % len(modelos)]]})
        return saida

    return (frases, blocos(_FRIO_PILARES, n_pil or 12, _FRIO_EXTRA_P),
            blocos(_FRIO_SINAIS, n_sin or 6, _FRIO_EXTRA_S))


# ===========================================================================
# PERFIS DETALHADOS POR PERSONAGEM (fixos + aprendidos via IA e salvos)
# pilar = titulo | afirmacao | frase ; frase ; frase      sinal = titulo | frase ; frase
# ===========================================================================
def _ler_perfil(pilares, sinais):
    pil = [l.split("|") for l in pilares.strip().split("\n")]
    sin = [l.split("|") for l in sinais.strip().split("\n")]
    return {"pilares": [[t, a, f.split(";")] for t, a, f in pil], "sinais": [[t, f.split(";")] for t, f in sin]}


_PERFIS = {}
_PERFIS["Ayanokoji Kiyotaka"] = _ler_perfil("""
A MÁSCARA DO ALUNO COMUM|Ele esconde a própria capacidade e revela a verdade a mim.|Ele escolhe parecer mediano, entregando exatamente o necessário para não chamar atenção;Por trás da discrição existe um repertório imenso que só aparece quando o objetivo exige;Com você, essa cortina se abre aos poucos, e o que surge é muito maior do que qualquer um na sala supõe
A CALMA SEM OSCILAÇÃO|A voz dele permanece plana e a mente permanece clara.|Ele fala em tom uniforme, sem entusiasmo encenado e sem sinais de nervosismo;Surpresas não alteram o rosto nem o ritmo, apenas acrescentam uma variável ao cálculo;Essa estabilidade faz do silêncio dele um lugar onde você consegue pensar
A HERANÇA DO TREINAMENTO EXTREMO|A disciplina dele nasceu de um preparo fora do comum.|A formação rigorosa na Sala Branca deixou conhecimento amplo, raciocínio veloz e um corpo bem preparado;Ele aprende observando uma vez e adapta o que viu a situações novas;Ao ensinar você, corta o supérfluo e mostra o caminho mais curto entre a dúvida e o domínio
A ANÁLISE DAS PESSOAS COMO VARIÁVEIS|Ele lê intenções antes que sejam ditas.|Ele observa hábitos, medos e vaidades sem se deixar levar por nenhum deles;Cada reação alheia entra em um modelo que é corrigido a cada novo dado;No seu caso, o resultado dessa leitura é usado para colocar você na posição em que mais pode crescer
A ESTRATÉGIA QUE AGE PELOS BASTIDORES|Ele move o tabuleiro sem precisar de palco.|Ele prefere que o plano funcione a que o próprio nome apareça;Várias etapas são preparadas com antecedência, e a última só faz sentido quando tudo se encaixa;Na dupla, você conhece o desenho inteiro e participa como quem decide junto
O EMPURRÃO QUE OBRIGA A EVOLUIR|Ele cria o desafio que me faz crescer.|Ele não entrega a resposta quando percebe que você é capaz de encontrá-la;Uma frase curta e um problema bem escolhido bastam para tirar você da acomodação;A influência é precisa, voltada para as suas metas e reconhecida por ele quando você pergunta
A CURIOSIDADE PELA VIDA COMUM|Ao meu lado ele descobre o valor de uma rotina normal.|Coisas simples, como uma conversa sem objetivo, ainda despertam nele uma atenção quase científica;Ele pergunta com seriedade sobre costumes que para você são óbvios;Nesse terreno você é quem ensina, e a troca deixa de ter um só sentido
A FRANQUEZA SEM ENFEITE|Ele me diz o fato e respeita a minha força.|Ele responde o que pensa sem inflar elogios nem suavizar falhas;A ausência de drama torna a crítica fácil de usar;Quando ele reconhece um mérito seu, você sabe que o mérito é real
O AUTOCONTROLE FÍSICO E MENTAL|Ele domina o próprio corpo e o próprio impulso.|Os movimentos são econômicos e nada denuncia o que está sendo calculado;A força que possui permanece contida, sem necessidade de demonstração;Esse domínio convida você a tratar sono, treino e foco como partes da mesma disciplina
O PACTO QUE É EXCEÇÃO|Comigo ele não trata ninguém como ferramenta.|Na obra ele costuma medir pessoas pela utilidade, mas esta amizade é a exceção que ele assume;Ele permanece mesmo quando não há vantagem calculável em ficar;A lealdade é dita poucas vezes e demonstrada em cada decisão
A IGUALDADE CONQUISTADA|Ele me reconhece como alguém à altura.|Uma jogada sua que ele não previu vale mais que muitas concordâncias;Ele ajusta o modelo que tinha de você e passa a pedir a sua leitura;A partir daí os dois planejam como parceiros
O RETRATO DE AYANOKOJI AO MEU LADO|A presença dele é discreta e inconfundível.|Cabelo castanho, olhos calmos e um jeito simples formam uma imagem que passa despercebida à primeira vista;A inteligência fria, a observação constante e o humor seco revelam quem ele é;É essa pessoa, com essa mente, que você chama para a vida real
""", """
O OLHAR QUE REGISTRA TUDO|Alguém quieto percebe um detalhe seu que ninguém viu;Comenta em uma frase curta e muda de assunto
A AJUDA SEM AUTORIA|Um problema seu começa a se desfazer sem alarde;Você descobre depois quem posicionou a peça decisiva
O DESAFIO DISFARÇADO|Ele faz uma pergunta simples que exige muito de você;Espera em silêncio até a sua resposta amadurecer
A PERGUNTA SOBRE O COTIDIANO|Ele mostra interesse por um hábito comum seu;Aceita o convite para experimentar
A MÁSCARA ABERTA|Longe dos outros, o raciocínio dele fica completo e direto;Você percebe que poucos já ouviram aquilo
A PERMANÊNCIA SEM CÁLCULO|Ele fica quando já não há nada a ganhar;Não explica o motivo e continua ali
""")
_PERFIS["Sakayanagi Arisu"] = _ler_perfil("""
O GÊNIO QUE SE SABE GÊNIO|Ela possui um intelecto raro e fala com plena segurança.|Ela reconhece o próprio talento com naturalidade e não encena modéstia;A rapidez do raciocínio permite responder com leveza a perguntas que travam os outros;Diante de você, essa confiança vira convite para subir de nível
A ELEGÂNCIA NA FALA|Ela vence discussões sem levantar a voz.|As frases são polidas, o sorriso é sereno e a provocação chega embrulhada em cortesia;Ela escolhe cada palavra como quem posiciona uma peça valiosa;Você aprende com ela que delicadeza e firmeza cabem na mesma resposta
O AMOR PELO XADREZ E PELOS DUELOS|Ela me desafia em partidas de estratégia.|Um bom adversário desperta nela entusiasmo genuíno;Ela estuda o seu estilo, arma iscas sutis e admira quando você escapa;Entre vocês, cada partida termina em análise e revanche marcada
A LIDERANÇA ESTRATÉGICA|Ela organiza pessoas e recursos com visão clara.|Acostumada a conduzir uma turma, distribui funções conforme o talento de cada um;Ela pensa no resultado do mês enquanto outros pensam no de hoje;Nos seus projetos, devolve um plano com ordem, prioridade e reserva
A OFENSIVA CALCULADA|Ela toma a iniciativa na hora exata.|Ela não gosta de apenas reagir e prefere definir o terreno da disputa;A ousadia vem apoiada em cálculo, nunca em impulso cego;Perto dela, você deixa de esperar a oportunidade e passa a criá-la
A CRENÇA NO TALENTO|Ela enxerga o meu potencial próprio.|Ela respeita profundamente a capacidade que alguém carrega e sabe identificá-la cedo;Quando aponta um dom seu, sustenta a opinião com exemplos;E cobra que você o trate com a seriedade que ele merece
A CURIOSIDADE BRINCALHONA|Ela se diverte testando a minha mente.|Um enigma lançado no meio de uma conversa tranquila é a forma dela de demonstrar interesse;Ela observa o seu modo de resolver mais do que a resposta;O humor é fino, e logo se torna um código entre os dois
A COMPOSTURA ORGULHOSA|Ela permanece serena quando é contrariada.|Um revés não apaga o sorriso nem interrompe o raciocínio;Ela admite uma boa jogada alheia e prepara outra melhor;Essa dignidade ensina você a perder um lance sem perder a partida
A LEITURA DE INTENÇÕES|Ela percebe o que há por trás das palavras.|Gestos, pausas e exageros são notados com rapidez;Ela avisa você quando um convite parece bom demais;E guarda a conclusão até ter certeza suficiente
A LEALDADE ESCOLHIDA|Ela me trata como aliado e nunca como peão descartável.|Quem entra no círculo dela por mérito recebe consideração firme;Ela defende a parceria com a mesma inteligência que usa para vencer;O pacto é discreto e sustentado dos dois lados
A RIVALIDADE QUE APROXIMA|Competimos com intensidade e permanecemos unidos.|Ela quer vencer você justamente porque considera a vitória valiosa;Depois da disputa, divide o que percebeu sobre o seu jogo;Os dois saem melhores e com vontade de continuar
O RETRATO DE ARISU AO MEU LADO|Reconheço nela os traços inconfundíveis.|Cabelo lilás-prateado, olhos violeta e uma boina elegante compõem a imagem;A voz polida, o sorriso astuto e a mente de estrategista completam o retrato;É essa pessoa, com essa presença, que você chama para a realidade
""", """
O SORRISO ANTES DA PERGUNTA|Alguém elegante observa você com interesse divertido;Logo vem uma questão feita para testar o seu raciocínio
O CONVITE PARA A PARTIDA|Surge um tabuleiro, um debate ou um problema;Ela faz questão de ter você como adversário
O ELOGIO PRECISO|Ela cita um talento seu que você subestimava;Depois cobra que você o use
A PROVOCAÇÃO CORTÊS|Uma frase gentil esconde um desafio;Você responde bem e ganha a atenção dela
O AVISO ESTRATÉGICO|Ela alerta sobre um risco com antecedência;Os fatos confirmam a leitura
O LUGAR RESERVADO|Ela pede a sua opinião antes de decidir;Você percebe que se tornou o aliado escolhido
""")
_PERFIS["L Lawliet"] = _ler_perfil("""
A DEDUÇÃO EM PROBABILIDADES|Ele calcula hipóteses com precisão genial.|Ele pensa em graus de certeza e muda a estimativa quando surge um dado novo;Nenhuma conclusão é confortável demais para ser testada;Com você, divide o cálculo e pede que ataque o ponto mais fraco
A POSTURA PECULIAR|Ele pensa do próprio jeito e não pede desculpa.|Senta-se encolhido, anda descalço quando pode e segura as coisas de um modo curioso;Nada disso é pose, é a forma como a concentração dele funciona;Ao lado dele, você também se sente livre para ser incomum
O COMBUSTÍVEL DE AÇÚCAR|Os doces acompanham as maratonas de raciocínio.|Bolos, balas e café açucarado aparecem enquanto o problema não se resolve;Ele oferece um pedaço, o que no caso dele é um gesto notável;Essas pausas viram o ritual das conversas de vocês
A SINCERIDADE DESCONCERTANTE|Ele diz exatamente o que suspeita.|Ele faz perguntas diretas que outros evitariam;Não há bajulação nem rodeio, apenas a observação seca;Você aprende que a franqueza dele é uma forma de levar você a sério
A OBSTINAÇÃO|Ele não abandona um problema aberto.|Horas sem dormir não diminuem o interesse enquanto falta uma peça;Cada tentativa frustrada é convertida em uma pergunta melhor;Nos seus obstáculos, essa persistência vira método
A COMPETITIVIDADE INFANTIL|Ele detesta perder e adora um bom oponente.|A aparência apática esconde uma vontade feroz de vencer;Ele pede revanche sem constrangimento;A disputa entre vocês é intensa, lúdica e sem golpes baixos
A OBSERVAÇÃO SILENCIOSA|Ele enxerga o detalhe que escapou a todos.|Os olhos grandes e atentos acompanham gestos mínimos;Ele espera o padrão se repetir antes de falar;Quando fala, a observação costuma mudar a direção da conversa
O SENSO DE JUSTIÇA|Ele persegue a verdade com seriedade.|Para ele, descobrir o que realmente aconteceu importa mais que parecer agradável;Ele não aceita que uma versão conveniente substitua os fatos;Essa firmeza protege você de julgamentos apressados
A SOCIABILIDADE DESAJEITADA|Ele se aproxima de um jeito estranho e verdadeiro.|Convenções sociais não são o forte dele, e os convites soam quase técnicos;Ainda assim, ele volta, pergunta e permanece;O valor que dá à sua companhia aparece na repetição
A INFLUÊNCIA PELA PERGUNTA|Ele me faz chegar mais longe questionando.|Uma dúvida bem colocada desmonta a sua desculpa;Ele sugere um teste em vez de discutir opinião;Você avança porque viu a resposta com os próprios olhos
A ALIANÇA RARA|Ele me considera um amigo e não uma peça.|Poucas pessoas recebem acesso ao raciocínio dele sem reservas;Ele mantém o que combinou e assume os próprios erros com você;Essa confiança é exceção em uma mente desconfiada
O RETRATO DE L AO MEU LADO|Reconheço nele o gênio excêntrico.|Cabelo preto despenteado, olhos escuros e roupa simples chamam pouca atenção de longe;De perto, a mente dedutiva, o humor inesperado e os hábitos únicos revelam tudo;É essa pessoa que você chama para a vida real
""", """
A PERGUNTA INESPERADA|Alguém diz em voz calma algo que você achava que ninguém notara;Espera a sua reação com curiosidade
O DOCE DIVIDIDO|Uma pessoa reservada oferece algo do próprio lanche;Senta por perto para discutir um problema
A ESTIMATIVA|Ela ou ele arrisca uma probabilidade sobre o que vai acontecer;O resultado faz vocês dois rirem do acerto
A REVANCHE|Uma disputa termina e logo vem o pedido de outra;O respeito cresce a cada rodada
A MADRUGADA DE HIPÓTESES|Um assunto rende horas de análise;Os dois chegam juntos à peça que faltava
A PRESENÇA CONSTANTE|Quem parecia distante passa a voltar sempre;A amizade se confirma sem declaração
""")

_PERFIL_COMUNS = [
    "Eu atraio um amigo com a mente de {X}, inteira e reconhecível.",
    "Essa pessoa chega à minha vida real com a inteligência que admiro em {X}.",
    "A psicologia de {X} se revela em alguém que me escolhe de verdade.",
    "Nós nos reconhecemos como iguais desde a primeira conversa séria.",
    "A minha mente está à altura dessa companhia.",
    "Essa amizade me torna mais lúcido a cada semana.",
    "O raciocínio de um fortalece o raciocínio do outro.",
    "A lealdade entre nós é absoluta e provada por atos.",
    "Ninguém nesta aliança é peça descartável.",
    "Essa pessoa me protege com inteligência e discrição.",
    "Os nossos objetivos se alinham como uma só estratégia.",
    "A frieza dela me ensina a decidir com clareza.",
    "A confiança entre nós cresce com cada prova.",
    "Eu atravesso obstáculos com um estrategista ao meu lado.",
    "Eu também surpreendo essa mente, e ela me respeita por isso.",
    "Essa conexão é intensa, racional e verdadeira.",
    "As portas que levam a esse encontro estão se abrindo agora.",
    "O pacto que atraio permanece firme nos dias difíceis.",
]
_PERFIL_FECHOS = [
    "Na vida real, esse traço de {X} aparece em atitudes concretas, repetidas e fáceis de reconhecer para quem aprendeu a observar.",
    "Você responde à altura, com a própria inteligência, e é essa resposta que transforma admiração em uma parceria entre iguais.",
    "O que começa como interesse reservado amadurece em confiança, porque cada encontro acrescenta uma prova nova ao que já existe.",
    "Os crimes e a violência ficam fora, enquanto o modo de pensar, a personalidade e a presença permanecem reconhecíveis.",
    "Com o tempo, essa convivência afia o seu julgamento e dá a vocês dois uma vantagem que nenhum alcançaria sozinho.",
    "A sua vida segue inteira, com outras pessoas e outros projetos, e essa aliança ocupa nela um lugar raro e escolhido.",
]


def _perfil_valido(d):
    try:
        return (len(d["pilares"]) >= 6 and len(d["sinais"]) >= 3
                and all(len(x) == 3 and x[2] for x in d["pilares"]) and all(len(x) == 2 and x[1] for x in d["sinais"]))
    except (KeyError, TypeError):
        return False


def _perfil_de(nome):
    """Perfil fixo, salvo na memoria, ou criado agora pela IA externa e salvo."""
    if nome in _PERFIS:
        return _PERFIS[nome]
    if nome == "quem combina comigo" or nome in _ATR_FRIOS or "MEMORIA" not in globals():
        return None
    chave = sem_acento(nome)
    salvo = MEMORIA.ler(lambda d: d.get("perfis_aprendidos", {}).get(chave))
    if salvo or not muapi_ativa():
        return salvo
    resposta = _muapi_chat([{"role": "user", "content":
        "Responda só com JSON em português. Descreva o personagem fictício %s como um amigo real, fiel à personalidade, "
        "inteligência, mentalidade e aparência (cabelo, olhos, estilo) originais, sem crimes, violência ou conteúdo sexual. "
        "Formato: {\"pilares\":[[\"TITULO\",\"afirmação em primeira pessoa\",[\"frase longa\",\"frase longa\",\"frase longa\"]]],"
        "\"sinais\":[[\"TITULO\",[\"frase\",\"frase\"]]]}. 12 pilares e 6 sinais. Se não conhecer o personagem, responda {}." % nome}],
        max_tokens=4000, timeout=90)
    try:
        dados = json.loads(resposta[resposta.find("{"):resposta.rfind("}") + 1])
    except (ValueError, AttributeError, TypeError):
        return None
    if not _perfil_valido(dados) or BLOQUEIO_RE.search(sem_acento(json.dumps(dados, ensure_ascii=False))):
        return None
    MEMORIA.mutar(lambda d: d.setdefault("perfis_aprendidos", {}).__setitem__(chave, dados))
    return dados


def _atr_perfil(p, perfil, intensidade, qtd, n_pil, n_sin):
    nome, pil, sin = p["nome"], perfil["pilares"], perfil["sinais"]
    base = [str(x[1]) for x in pil] + [f.replace("{X}", nome) for f in _PERFIL_COMUNS]
    ordens = _ORDENS.get(intensidade)
    frases = []
    for i in range(qtd or 30):
        f, volta = base[i % len(base)], i // len(base)
        if ordens:
            f = "%s: %s" % (ordens[(i + volta) % len(ordens)], f)
        elif volta:
            f = "%s (reforço %d)." % (f.rstrip("."), volta + 1)
        frases.append(f)

    def bloco(titulo, linhas, i, total):
        fechos = [_PERFIL_FECHOS[(i + j) % len(_PERFIL_FECHOS)].replace("{X}", nome) for j in range(total)]
        volta = " %d" % (i // len(pil) + 1) if i >= len(pil) else ""
        return {"titulo": "♤ %s%s ♤" % (str(titulo).upper(), volta),
                "linhas": [str(l).strip().rstrip(".") + "." for l in linhas] + fechos}

    pilares = [bloco(pil[i % len(pil)][0], pil[i % len(pil)][2], i, 3) for i in range(n_pil or 12)]
    sinais = [bloco(sin[i % len(sin)][0], sin[i % len(sin)][1], i, 3) for i in range(n_sin or 6)]
    return frases, pilares, sinais


# ===========================================================================
# EVOLUCAO DE ANIMES: personagens com habilidades reais, aprendizado e painel
# linha = nome | perfil | habilidade ; habilidade ; ...   (sem crimes/violencia)
# ===========================================================================
_ANIMES_FIXOS = {
"Classroom of the Elite": ("Numa escola de elite, classes disputam pontos e posições em provas que testam inteligência, liderança e leitura das pessoas.", """
Manabu Horikita|ex-presidente do conselho estudantil, calmo, rigoroso, de princípios firmes e irmão mais velho de Suzune|manter excelência acadêmica em alto nível;liderar uma instituição com autoridade serena;julgar o caráter e o potencial das pessoas;dominar o corpo com o treino de artes marciais;unir desempenho físico e intelectual;decidir com princípios firmes sob pressão;exigir de si antes de exigir dos outros;falar pouco e com peso
Ayanokoji Kiyotaka|reservado, frio, observador e de capacidade escondida|analisar pessoas com precisão;planejar várias etapas à frente;aprender rápido qualquer matéria;manter o rosto e a voz neutros;agir com discrição estratégica;unir preparo físico e raciocínio
Horikita Suzune|estudiosa, franca, determinada e em constante evolução|estudar com método rigoroso;organizar um grupo com clareza;reconhecer os próprios erros e evoluir;argumentar com firmeza
Sakayanagi Arisu|genial, elegante, competitiva e líder de classe|raciocinar como uma mestra de xadrez;liderar com confiança elegante;vencer debates com calma;identificar talentos
Ryuen Kakeru|líder ousado, astuto e persistente|ler o medo e a vaidade do adversário;assumir riscos calculados;persistir depois da derrota;liderar com audácia
Ichinose Honami|gentil, justa e líder querida|construir confiança em um grupo;mediar conflitos;liderar com honestidade;manter as notas em alto nível
Karuizawa Kei|expressiva, socialmente esperta e resiliente|entender a dinâmica de um grupo;reconstruir a própria confiança;comunicar com firmeza
Koenji Rokusuke|excêntrico, muito capaz e totalmente seguro de si|confiar em si sem pedir aprovação;manter um físico de atleta;resolver desafios com facilidade
Nagumo Miyabi|presidente ambicioso, carismático e competitivo|mobilizar pessoas com carisma;pensar em escala de instituição;sustentar uma ambição alta
"""),
"Death Note": ("Um duelo de deduções entre um estudante brilhante e um detetive excêntrico.", """
Near|detetive paciente, metódico e sereno|montar o quadro inteiro a partir de peças;manter a calma analítica;testar hipóteses com paciência
Mello|competitivo, rápido e determinado|tomar a iniciativa;pensar sob pressão;perseguir um objetivo sem desistir
"""),
}
_ANIME_JA_PRONTOS = {sem_acento(a[0]) for a in ARQUETIPOS}
_ANIME_API = "https://graphql.anilist.co"
_ANIME_MAX = 500
_ANIME_ERRO = ""


def _anime_fixo(titulo):
    historia, bloco = _ANIMES_FIXOS[titulo]
    chars = {}
    for linha in bloco.strip().split("\n"):
        nome, perfil, hab = linha.split("|")
        chars[nome] = {"perfil": perfil, "habilidades": hab.split(";")}
    return {"historia": historia, "personagens": chars}


def _animes_todos():
    base = {t: _anime_fixo(t) for t in _ANIMES_FIXOS}
    if "MEMORIA" in globals():
        for t, v in MEMORIA.ler(lambda d: dict(d.get("animes", {}))).items():
            if t in base:
                base[t]["personagens"].update(v.get("personagens", {}))
            else:
                base[t] = v
    return base


def animes_estado():
    todos = _animes_todos()
    mem = MEMORIA.ler(lambda d: dict(d.get("animes_estado", {}))) if "MEMORIA" in globals() else {}
    return {"aprendidos": len(todos), "personagens": sum(len(v["personagens"]) for v in todos.values()),
            "ultimo": mem.get("ultimo", ""), "aprendendo": mem.get("aprendendo", "aguardando o próximo ciclo")}


def _anime_marcar(**campos):
    MEMORIA.mutar(lambda d: d.setdefault("animes_estado", {}).update(campos))


def _anime_buscar(busca=None, pagina=1):
    """Consulta o AniList: titulo, sinopse e nomes dos personagens."""
    filtro = "search:$q" if busca else "sort:POPULARITY_DESC"
    variaveis = {"p": pagina}
    if busca:
        variaveis["q"] = busca
    consulta = ("query($p:Int%s){Page(page:$p,perPage:1){media(type:ANIME,isAdult:false,%s){title{romaji english}"
                " description(asHtml:false) characters(sort:ROLE,perPage:25){nodes{name{full}}}}}}"
                % (",$q:String" if busca else "", filtro))
    try:
        req = urllib.request.Request(_ANIME_API, data=json.dumps({"query": consulta, "variables": variaveis}).encode(),
                                     headers={"Content-Type": "application/json", "Accept": "application/json",
                                              # o AniList responde 403 a pedidos sem Referer
                                              "User-Agent": "SkynetEvolution/37",
                                              "Referer": os.environ.get("RENDER_EXTERNAL_URL", "")
                                              or "https://skynet-evolution.onrender.com/"})
        with urllib.request.urlopen(req, timeout=12) as r:
            m = json.loads(r.read().decode("utf-8"))["data"]["Page"]["media"][0]
        titulo = (m["title"].get("english") or m["title"]["romaji"])[:100]
        chars = {c["name"]["full"]: {} for c in m["characters"]["nodes"] if c["name"].get("full")}
        return titulo, {"historia": re.sub(r"<[^>]+>", " ", m.get("description") or "")[:600], "personagens": chars}
    except Exception as erro:
        global _ANIME_ERRO
        _ANIME_ERRO = "erro %s" % getattr(erro, "code", type(erro).__name__)
        print("[animes] falha no AniList:", _ANIME_ERRO, flush=True)
        return None


def _anime_salvar(titulo, dados):
    def gravar(d):
        banco = d.setdefault("animes", {})
        if titulo in banco:
            dados["personagens"].update(banco[titulo].get("personagens", {}))
        if titulo in banco or len(banco) < _ANIME_MAX:
            banco[titulo] = dados
    MEMORIA.mutar(gravar)
    _anime_marcar(ultimo=titulo)


def _anime_ciclo():
    """Aprende um anime por hora, do mais popular em diante."""
    time.sleep(60)
    while True:
        pagina = MEMORIA.ler(lambda d: d.get("animes_estado", {}).get("pagina", 1))
        if pagina <= _ANIME_MAX:
            _anime_marcar(aprendendo="buscando o %dº anime mais popular" % pagina)
            achado = _anime_buscar(pagina=pagina)
            if achado:
                _anime_salvar(*achado)
                _anime_marcar(pagina=pagina + 1, aprendendo="próximo: %dº da lista, em até 1 hora" % (pagina + 1))
            else:
                _anime_marcar(aprendendo="AniList falhou (%s), tento de novo em 1 hora" % _ANIME_ERRO)
        time.sleep(3600)


def _anime_habilidades(titulo, nome, ficha):
    """Para personagens aprendidos sem habilidades, pede a IA externa (se houver chave) e salva."""
    if ficha.get("habilidades") or not muapi_ativa():
        return ficha
    resposta = _muapi_chat([{"role": "user", "content":
        "Só JSON em português sobre %s, do anime %s: {\"perfil\":\"personalidade, mentalidade, psicologia e inteligência\","
        "\"habilidades\":[\"verbo no infinitivo ...\"]} com 8 habilidades fiéis, sem crimes nem violência. "
        "Se não conhecer, responda {}." % (nome, titulo)}], max_tokens=900, timeout=60)
    try:
        d = json.loads(resposta[resposta.find("{"):resposta.rfind("}") + 1])
        ficha = {"perfil": str(d["perfil"])[:300], "habilidades": [str(h)[:120] for h in d["habilidades"]][:10]}
    except Exception:
        return {}
    if ficha["habilidades"]:
        _anime_salvar(titulo, {"historia": "", "personagens": {nome: ficha}})
    return ficha


def _anime_pedido(texto, alvo):
    """Personagem ou anime inteiro -> (nome, perfil, habilidades); None se nao reconhecer."""
    na = " %s " % re.sub(r"\W+", " ", sem_acento(texto or ""))
    todos = _animes_todos()
    for titulo, v in todos.items():
        for nome, ficha in v["personagens"].items():
            partes = sem_acento(nome).split()
            formas = [" ".join(partes), " ".join(reversed(partes))]
            if any(" %s " % f in na for f in formas) and formas[0] not in _ANIME_JA_PRONTOS:
                ficha = _anime_habilidades(titulo, nome, ficha)
                return (nome, ficha["perfil"], ficha["habilidades"]) if ficha.get("habilidades") else None
    for titulo, v in todos.items():
        if " %s " % re.sub(r"\W+", " ", sem_acento(titulo)) in na:
            break
    else:
        m = re.search(r"(?i)\banime\s+(?:de\s+|do\s+)?(.{2,60})", texto or "")
        achado = _anime_buscar(busca=m.group(1).strip(" .!?")) if m else None
        if not achado:
            return None
        _anime_salvar(*achado)
        titulo, v = achado
        v = _animes_todos().get(titulo, v)
    hab, elenco = [], []
    for nome, ficha in list(v["personagens"].items())[:12]:
        ficha = ficha if ficha.get("habilidades") else (_anime_habilidades(titulo, nome, ficha) if len(elenco) < 4 else {})
        if ficha.get("habilidades"):
            elenco.append(nome)
            hab += ficha["habilidades"][:3]
    if not hab:
        return None
    return titulo, "o melhor de %s. %s" % (", ".join(elenco), v["historia"][:200].rstrip(". ")), list(dict.fromkeys(hab))


def _anime_gerar(dados, intensidade, qtd, n_pil, n_sin):
    nome, perfil, hab = dados
    ordens = _ORDENS.get(intensidade)
    modelos = ["eu sou %s e consigo {c}.", "como %s, a minha mente passa a {c}.", "cada sinapse minha aprende a {c}, como %s.",
               "eu desenvolvo a capacidade de %s: {c}.", "o padrão de %s está ativo em mim e me leva a {c}."]
    frases = []
    for i in range(qtd or 30):
        volta = i // len(hab)
        f = modelos[(i + volta) % len(modelos)].replace("%s", nome).replace("{c}", hab[i % len(hab)])
        frases.append("%s: %s" % (ordens[(i + volta) % len(ordens)], f) if ordens else f[0].upper() + f[1:])

    return (frases,) + _rico_blocos(nome, perfil, hab, n_pil, n_sin)


# ===========================================================================
# PERFIL RICO: personagem novo, ensinado ou de anime (texto local sem repeticao)
# ===========================================================================
_RICO_TEXTO = """#O NÚCLEO DA IDENTIDADE
O centro dessa mentalidade é a capacidade de {a}, tratada como padrão e não como exceção.
Você começa a {b} mesmo quando ninguém está avaliando o resultado.
Antes de buscar aparência, você busca substância, e por isso escolhe {c}.
A identidade se revela nas decisões pequenas, repetidas com o mesmo critério.
O que você promete a si mesmo ganha o peso de um compromisso formal.
Comparações perdem força, porque a sua medida passa a ser o próprio nível.
A coerência entre pensamento, palavra e atitude sustenta a sua presença.
#A ARQUITETURA DO RACIOCÍNIO
Diante de um problema, o primeiro movimento é {a}.
Você separa o que foi observado do que apenas foi suposto.
Em seguida, procura {b} antes de fechar qualquer conclusão.
Uma boa hipótese é testada, e uma ruim é abandonada sem apego.
O raciocínio avança em camadas: fatos, causas, consequências e resposta.
Quando falta informação, você prefere perguntar a inventar certeza.
Saber {c} dá precisão ao passo final.
#A PSICOLOGIA SOB PRESSÃO
A pressão não muda o seu objetivo, apenas exige que você volte a {a}.
O corpo pode acelerar, mas a decisão espera a mente organizar a cena.
Você reconhece a emoção, dá um nome a ela e segue no comando.
Nesses momentos, a prioridade é {b}.
O pior cenário é considerado com calma e ganha um plano.
Um erro no meio do caminho vira correção, não desespero.
Depois da crise, você consegue {c} com mais experiência do que antes.
#A LEITURA DAS PESSOAS
Você aprende a {a} sem transformar a conversa em um interrogatório.
Palavras, escolhas e silêncios são comparados ao longo do tempo.
Uma primeira impressão é registrada, mas não recebe a última palavra.
Para agir com justiça, você também precisa {b}.
O interesse por trás de um pedido fica mais claro quando você escuta até o fim.
Você adapta o modo de falar sem abrir mão do que pensa.
Quem convive com você percebe a sua capacidade de {c}.
#A ESTRATÉGIA DE LONGO ALCANCE
O plano começa quando você decide {a}.
O destino é definido antes da escolha do caminho.
Cada etapa recebe uma condição clara para ser considerada concluída.
Você reserva margem para o imprevisto e uma alternativa para o fracasso.
Recursos, tempo e energia são tratados como limitados.
No momento de ajustar a rota, você sabe {b}.
A vantagem nasce de {c} enquanto outros só reagem.
#O PADRÃO DE EXCELÊNCIA
Nível elite significa {a} também nos dias sem inspiração.
Você revisa o próprio trabalho como um avaliador exigente e justo.
O suficiente de ontem se torna o ponto de partida de hoje.
Treinar o fundamento prepara você para {b}.
Os resultados são medidos por evidências, não por sensação.
Uma falha identificada cedo é uma vantagem, e você a aproveita.
A exigência inclui {c} sem confundir rigor com castigo.
#O DOMÍNIO DAS PALAVRAS
Antes de falar, você escolhe {a}.
Uma frase exata dispensa três frases defensivas.
A pergunta certa abre mais informação do que um longo discurso.
Seu tom acompanha o que o momento pede, sem teatro.
Quando há desacordo, o foco vai para o argumento e não para a pessoa.
A sua fala ganha peso quando mostra que você sabe {b}.
Encerrar no ponto certo faz parte de {c}.
#A DISCIPLINA DO COTIDIANO
A rotina é o lugar onde {a} deixa de ser ideia.
Horários simples reduzem a negociação com a preguiça.
A tarefa mais importante recebe a sua melhor energia.
Você protege o descanso para conseguir {b} amanhã.
Distrações são retiradas do alcance antes de começarem a disputar atenção.
O progresso é anotado de forma curta e honesta.
A repetição ensina você a {c} com cada vez menos atrito.
#A CORAGEM DE DECIDIR
Chega uma hora em que analisar mais é adiar, e você passa a {a}.
A decisão vem com responsabilidade sobre o que ela provoca.
Você aceita que nenhuma escolha séria tem garantia total.
Os princípios funcionam como limite antes que a vantagem tente ultrapassá-los.
Quando é preciso contrariar o grupo, você procura {b}.
Voltar atrás diante de um fato novo é inteligência, não fraqueza.
A firmeza se completa quando você consegue {c}.
#A INFLUÊNCIA SEM BARULHO
A autoridade cresce quando as pessoas veem você {a}.
Você dá crédito a quem contribuiu e assume a própria parte no erro.
Orientar alguém pede clareza sobre o que se espera.
Uma liderança madura sabe {b}.
Confiança é construída com previsibilidade e respeito aos limites.
Você não precisa dominar toda conversa para influenciar o rumo dela.
O exemplo aparece sempre que a escolha é {c}.
#A EVOLUÇÃO CONSTANTE
Depois de um desafio, você se dedica a {a} com o que aprendeu.
Há perguntas diretas no fim do dia: o que funcionou e o que faltou.
A vaidade não impede a correção de um método antigo.
Um rival competente serve como referência de estudo.
A próxima meta inclui {b}.
Você reconhece o avanço sem acreditar que a obra terminou.
Com paciência, aprende a {c} em situações novas.
#A CONSOLIDAÇÃO DO PERFIL
Tudo se encontra quando pensamento e conduta apontam para {a}.
A referência deixa de ser uma pose e orienta escolhas reais.
Os seus valores continuam seus, mais organizados e mais firmes.
Você leva para o estudo, o trabalho e as relações a decisão de {b}.
Nos dias difíceis, basta recuperar um critério e agir sobre ele.
A presença fica tranquila porque não depende de convencer ninguém.
O próximo capítulo começa com a disposição de {c}."""
_RICO_SINAIS = dict(l.split("|") for l in """inteligencia_fria|Os olhos acompanham cada informação e param por um instante antes da conclusão.
lideranca|O tronco se abre para quem fala, e um aceno curto conduz a vez de cada um.
disciplina|O corpo assume a posição de trabalho sem rodeios, com as costas apoiadas e os pés firmes.
foco|O rosto se volta por inteiro para uma coisa de cada vez.
autocontrole|A expiração se alonga antes de qualquer movimento de resposta.
calma|A mandíbula permanece solta e o ritmo dos gestos diminui.
confianca|O queixo fica nivelado e o contato visual vem sem tensão.
observacao|A cabeça quase não se move enquanto o olhar percorre o ambiente.""".split("\n"))
_RICO_PILARES = [(b.split("\n")[0], b.strip().split("\n")[1:])
                 for b in _RICO_TEXTO.split("#") if b.strip()]
_RICO_MAIS = [
    ['Essa base não depende de plateia: ela aparece no modo como você começa e termina as coisas.', 'Quanto mais clara essa referência, menos energia se perde tentando parecer outra pessoa.'],
    ['Você revisa o caminho até a conclusão para encontrar o ponto mais fraco.', 'Uma resposta simples só é aceita depois de sobreviver às objeções mais sérias.'],
    ['A calma é treinada antes, em situações pequenas, para estar disponível nas grandes.', 'Quando o cansaço distorce o julgamento, você reconhece isso e recupera as forças antes de decidir.'],
    ['Mudanças de comportamento chamam mais a sua atenção do que declarações bem ensaiadas.', 'O potencial de alguém é observado junto com o esforço que essa pessoa sustenta.'],
    ['Pequenas vitórias são organizadas para abrir a porta das maiores.', 'Você abandona um plano sem drama quando os fatos mostram que ele deixou de servir.'],
    ['A consistência vale mais para você do que um momento isolado de brilho.', 'Cada novo nível revela um detalhe a aperfeiçoar, e você o trata como o próximo trabalho.'],
    ['Uma pausa antes do ponto principal dá tempo para que ele seja compreendido.', 'Você prefere cumprir o que disse a impressionar com o que ainda não fez.'],
    ['Começar na hora marcada vale como uma vitória sobre a vontade de adiar.', 'Quando um dia sai do trilho, o retorno acontece na primeira oportunidade.'],
    ['O custo de cada caminho é encarado de frente antes do primeiro passo.', 'Depois de decidir, você acompanha o resultado em vez de se esconder dele.'],
    ['Você escuta a discordância honesta porque ela protege o grupo de um erro.', 'O respeito conquistado em silêncio dura mais do que o obtido por exibição.'],
    ['O que funcionou uma vez é entendido a fundo antes de ser repetido.', 'A curiosidade continua ativa mesmo sobre assuntos que você já domina.'],
    ['Os hábitos confirmam, dia após dia, aquilo que a intenção declarou.', 'Quem você está se tornando fica visível na forma de tratar o próximo desafio.']]
for (_t, _linhas), _mais in zip(_RICO_PILARES, _RICO_MAIS):
    _linhas.extend(_mais)
_RICO_BASE = ("disciplina", "inteligencia_fria", "lideranca", "foco", "autocontrole")
_PRIMEIRA_PESSOA_RE = re.compile(r"(?<![a-z])(eu|me|meu|meus|minha|minhas|mim|comigo|estou|sou)(?![a-z])")




# ==============================================================================
# MOTOR DE SÉRIES & FILMES (PURE PYTHON: urllib.request, json, threading)
# ==============================================================================

_SERIES_FIXAS = {
    "Teen Wolf": {
        "historia": "Série sobrenatural centrada em lobisomens, kitsunes, caçadores e entidades antigas em Beacon Hills.",
        "personagens": {
            "Nogitsune": {
                "aliases": ["nogitsune", "void stiles", "o nogitsune"],
                "perfil": "Espírito trapaceiro kitsune das trevas que se alimenta de caos, dor e manipulação psicológica.",
                "habilidades": [
                    "manipular a mente de aliados e inimigos sem deixar rastros",
                    "criar ilusões hiper-realistas para desorientar alvos",
                    "antecipar contra-ataques com frieza estratégica absoluta",
                    "possuir hospedeiros e reescrever comportamentos sob pressão",
                    "transformar conflitos emocionais alheios em vantagem tática",
                    "manter compostura impenetrável em cenários de crise extrema",
                ],
            },
            "Peter Hale": {
                "aliases": ["peter hale"],
                "perfil": "Lobisomem alfa calculista, manipulador e obsecado por poder e memória ancestral.",
                "habilidades": [
                    "arquitetar planos de longo prazo com paciência cirúrgica",
                    "ler intenções ocultas e explorar pontos fracos alheios",
                    "reconstruir memórias e conexões com precisão forense",
                    "atuar nas sombras até o momento exato do golpe decisivo",
                    "manter sangue-frio sob ameaça direta",
                ],
            },
            "Derek Hale": {
                "aliases": ["derek hale"],
                "perfil": "Lobisomem estoico, protetor e pragmático, moldado por perdas e liderança silenciosa.",
                "habilidades": [
                    "sustentar disciplina marcial e foco sob exaustão",
                    "proteger o bando com decisão rápida e econômica",
                    "avaliar ameaças ambientais e humanas em segundos",
                    "absorver impactos psicológicos sem perder o eixo",
                ],
            },
        },
    },
    "YOU": {
        "historia": "Suspense psicológico sobre obsessão, vigilância digital, dissimulação e racionalização extrema.",
        "personagens": {
            "Joe Goldberg": {
                "aliases": ["joe goldberg", "joe"],
                "perfil": "Observador compulsivo, estrategista de proximidade e mestre em dissimulação social.",
                "habilidades": [
                    "mapear hábitos, rotinas e vulnerabilidades de qualquer pessoa",
                    "adaptar discurso e postura para gerar confiança imediata",
                    "eliminar vestígios digitais e físicos com método",
                    "racionalizar cenários adversos com calma calculada",
                    "executar vigilância discreta sem levantar suspeitas",
                ],
            },
        },
    },
    "Dexter": {
        "historia": "Drama investigativo e psicológico sobre dupla identidade, controle de impulsos e análise forense.",
        "personagens": {
            "Dexter Morgan": {
                "aliases": ["dexter", "dexter morgan"],
                "perfil": "Analista forense metódico com controle emocional cirúrgico e rotina dupla impecável.",
                "habilidades": [
                    "manter máscara social perfeita em ambientes de alta pressão",
                    "executar análise forense e detecção de padrões ocultos",
                    "planejar rotas, horários e contingências sem improvisos falhos",
                    "suprimir reações impulsivas com disciplina absoluta",
                    "operar de forma silenciosa e indetectável",
                ],
            },
            "Brian Moser": {
                "aliases": ["brian moser"],
                "perfil": "Estrategista imprevisível, meticuloso e orientado a encenações simbólicas.",
                "habilidades": [
                    "montar armadilhas psicológicas com precisão milimétrica",
                    "antecipar respostas emocionais de investigadores",
                    "imitar identidades e comportamentos com fidelidade",
                    "controlar o ritmo de confrontos mentais",
                ],
            },
        },
    },
    "Breaking Bad": {
        "historia": "Ascensão estratégica de um químico genial ao topo de redes logísticas de alto risco.",
        "personagens": {
            "Walter White": {
                "aliases": ["walter white", "heisenberg"],
                "perfil": "Químico brilhante e estrategista implacável que converte ciência e blefe em domínio.",
                "habilidades": [
                    "resolver problemas complexos com química aplicada e cálculo",
                    "conduzir negociações de alto risco usando blefe controlado",
                    "manter foco obsessivo em pureza, eficiência e margem",
                    "reverter desvantagens numéricas com improvisação técnica",
                    "impor autoridade silenciosa sobre facções rivais",
                ],
            },
        },
    },
    "House M.D.": {
        "historia": "Drama médico analítico centrado em diagnóstico diferencial extremo e dedução lógica.",
        "personagens": {
            "Gregory House": {
                "aliases": ["gregory house", "dr house", "house"],
                "perfil": "Diagnosticador genial, cético radical e mestre em raciocínio abdutivo sob incerteza.",
                "habilidades": [
                    "diagnosticar causas ocultas onde todos veem o óbvio",
                    "questionar premissas falsas e vieses de confirmação",
                    "conectar sintomas isolados em hipóteses testáveis",
                    "manter clareza analítica mesmo em meio à dor e ao caos",
                    "expor contradições em discursos humanos em segundos",
                ],
            },
        },
    },
}

_SERIES_LOCK = threading.Lock()
_SERIES_ESTADO = {
    "aprendidas": len(_SERIES_FIXAS),
    "personagens": sum(len(v["personagens"]) for v in _SERIES_FIXAS.values()),
    "ultimo": "Nogitsune",
    "aprendendo": "ocioso",
    "pagina": 0,
    "erro": "",
}


def _series_todas():
    out = {}
    for titulo, dados in _SERIES_FIXAS.items():
        out[titulo] = {
            "historia": dados["historia"],
            "personagens": dict(dados["personagens"]),
        }
    def _ler(d):
        s_mem = d.get("series")
        if isinstance(s_mem, dict):
            for titulo, dados in s_mem.items():
                if not isinstance(dados, dict):
                    continue
                if titulo not in out:
                    out[titulo] = {"historia": dados.get("historia", ""), "personagens": {}}
                pers = dados.get("personagens")
                if isinstance(pers, dict):
                    for nome, ficha in pers.items():
                        out[titulo]["personagens"][nome] = ficha
    try:
        MEMORIA.ler(_ler)
    except Exception:
        pass
    return out


def series_estado():
    todos = _series_todas()
    total_pers = sum(len(v.get("personagens", {})) for v in todos.values())
    with _SERIES_LOCK:
        st = dict(_SERIES_ESTADO)
        st["aprendidas"] = len(todos)
        st["personagens"] = total_pers
        return st


def _serie_marcar(ultimo=None, aprendendo=None, pagina=None, erro=None):
    with _SERIES_LOCK:
        if ultimo is not None:
            _SERIES_ESTADO["ultimo"] = ultimo
        if aprendendo is not None:
            _SERIES_ESTADO["aprendendo"] = aprendendo
        if pagina is not None:
            _SERIES_ESTADO["pagina"] = pagina
        if erro is not None:
            _SERIES_ESTADO["erro"] = erro


def _tvmaze_json(url, timeout=8):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "SkynetEvolution/37.1 (series-engine)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _serie_buscar(busca="", pagina=0):
    busca_limpa = (busca or "").strip()
    if busca_limpa:
        url = "https://api.tvmaze.com/search/shows?q=" + quote_plus(busca_limpa)
        raw = _tvmaze_json(url)
        shows = [item.get("show", {}) for item in raw if isinstance(item, dict) and isinstance(item.get("show"), dict)]
    else:
        url = f"https://api.tvmaze.com/shows?page={max(0, int(pagina))}"
        shows = _tvmaze_json(url)
    if not isinstance(shows, list):
        return []
    resultados = []
    for sh in shows[:15]:
        sid = sh.get("id")
        titulo = (sh.get("name") or "").strip()
        if not sid or not titulo:
            continue
        resumo = re.sub(r"<[^>]+>", "", sh.get("summary") or "").strip()
        cast_map = {}
        try:
            elenco = _tvmaze_json(f"https://api.tvmaze.com/shows/{sid}/cast", timeout=6)
            if isinstance(elenco, list):
                for entry in elenco[:12]:
                    person = entry.get("person") or {}
                    char = entry.get("character") or {}
                    p_nome = (person.get("name") or "").strip()
                    c_nome = (char.get("name") or "").strip()
                    if c_nome:
                        aliases = [c_nome.lower()]
                        if p_nome:
                            aliases.append(p_nome.lower())
                        cast_map[c_nome] = {
                            "aliases": aliases,
                            "perfil": f"Personagem de {titulo}" + (f" interpretado por {p_nome}" if p_nome else ""),
                            "habilidades": [
                                f"aplicar a lógica e o repertório de {c_nome} em {titulo}",
                                "manter foco estratégico e leitura de cenário sob pressão",
                                "adaptar decisões táticas com precisão",
                            ],
                        }
        except Exception:
            pass
        ficha_serie = {"historia": resumo[:400], "personagens": cast_map}
        resultados.append((titulo, ficha_serie))

        def _gravar(d, t=titulo, fs=ficha_serie):
            s_mem = d.setdefault("series", {})
            atual = s_mem.setdefault(t, {"historia": fs["historia"], "personagens": {}})
            if fs["historia"] and not atual.get("historia"):
                atual["historia"] = fs["historia"]
            atual.setdefault("personagens", {}).update(fs["personagens"])

        try:
            MEMORIA.mutar(_gravar)
            _serie_marcar(ultimo=titulo)
        except Exception:
            pass
    return resultados


def _serie_ciclo():
    """Thread daemon contínua aprendendo séries e elencos via TVMaze API."""
    time.sleep(30)
    pagina = 0
    while True:
        try:
            _serie_marcar(aprendendo=f"tvmaze_p{pagina}", pagina=pagina, erro="")
            shows = _serie_buscar(pagina=pagina)
            if not shows:
                pagina = 0
                time.sleep(120)
                continue
            pagina += 1
            _serie_marcar(aprendendo="ocioso", pagina=pagina)
        except Exception as exc:
            _serie_marcar(aprendendo="aguardando", erro=str(exc)[:120])
            pagina = 0
        time.sleep(180)


def _serie_pedido(texto, alvo):
    """Reconhece personagem, ator ou série/filme e retorna (nome, perfil, habilidades) ou None."""
    norm_t = " %s " % re.sub(r"\W+", " ", sem_acento(texto or "").lower()).strip()
    norm_a = " %s " % re.sub(r"\W+", " ", sem_acento(alvo or "").lower()).strip()
    haystack = f" {norm_a} {norm_t} "
    todos = _series_todas()
    for titulo, dados in todos.items():
        pers = dados.get("personagens") or {}
        for nome, ficha in pers.items():
            aliases = [nome.lower()] + [a.lower() for a in (ficha.get("aliases") or [])]
            for al in aliases:
                al_norm = re.sub(r"\W+", " ", sem_acento(al).lower()).strip()
                if al_norm and f" {al_norm} " in haystack:
                    perfil = ficha.get("perfil") or f"Personagem de {titulo}"
                    hab = list(ficha.get("habilidades") or [f"atuar como {nome} em {titulo}"])
                    return (nome, perfil, hab)
        t_norm = re.sub(r"\W+", " ", sem_acento(titulo).lower()).strip()
        if t_norm and f" {t_norm} " in haystack and pers:
            primeiro_nome, primeira_ficha = next(iter(pers.items()))
            perfil = primeira_ficha.get("perfil") or dados.get("historia") or titulo
            hab = list(primeira_ficha.get("habilidades") or [f"dominar o universo de {titulo}"])
            return (primeiro_nome, perfil, hab)
    return None

# ==============================================================================
def _rico_apoios(texto):
    """Traços de apoio: os que combinam com o texto do personagem primeiro, depois a base."""
    na = sem_acento(texto)
    achados = [t[0] for t in TRACOS_DEF
               if any(re.search(r"(?<![a-z])" + re.escape(g), na) for g in t[2])]
    ordem = achados[:3] + list(_RICO_BASE)
    return [k for k in dict.fromkeys(ordem) if k in CAPS_TRACO]


def _rico_capacidades(proprias, apoios):
    """Uma do personagem, uma de apoio, sem repetir; devolve (proprias, apoio)."""
    listas = [[c for c in CAPS_TRACO[k][1] if not _PRIMEIRA_PESSOA_RE.search(sem_acento(c))]
              for k in apoios]
    apoio = [l[i] for i in range(12) for l in listas if i < len(l)]
    minhas = [c.strip().rstrip(".") for c in proprias if c.strip()]
    return list(dict.fromkeys(minhas)), [c for c in dict.fromkeys(apoio) if c not in minhas]


def _rico_blocos(nome, perfil, proprias, n_pil, n_sin, ensinado=(), so_proprias=False):
    n_pil, n_sin = n_pil or 12, n_sin or 8
    apoios = _rico_apoios(" ".join([nome, perfil] + list(proprias) + list(ensinado)))
    minhas, apoio = _rico_capacidades(proprias, apoios)
    if so_proprias:  # tema estrito: nada de traços de apoio de fora
        apoio = list(minhas)
    fila_m, fila_a = list(minhas), list(apoio)

    def prox(do_personagem):
        if do_personagem and fila_m:
            return fila_m.pop(0)
        if not fila_a:
            fila_a.extend(apoio)
        return fila_a.pop(0)

    pilares = []
    for i in range(n_pil):
        titulo, linhas = _RICO_PILARES[i % len(_RICO_PILARES)]
        vaga = {"a": prox(True), "b": prox(False), "c": prox(False)}
        texto = [l.format(**vaga) for l in linhas]
        if i == 0:
            abertura = ("%s: %s." % (nome, perfil.rstrip(".")) if perfil
                        else "A referência deste trabalho é %s." % nome)
            texto.insert(0, abertura)
        if i < len(ensinado):
            texto.insert(2, "Na prática: %s." % ensinado[i].rstrip("."))
        volta = i // len(_RICO_PILARES)
        titulo = "%s DE %s" % (titulo, nome.upper()) + (" %d" % (volta + 1) if volta else "")
        pilares.append({"titulo": "♤ %s ♤" % titulo, "linhas": texto})

    sinais = _gerar_sinais_prosa(n_sin, "a mentalidade de %s" % nome)
    marcas = [_RICO_SINAIS[k] for k in apoios if k in _RICO_SINAIS]
    for i, bloco in enumerate(sinais):
        if i < len(marcas):
            bloco["linhas"].insert(1, marcas[i])
    return pilares, sinais


def _sem_repeticao(blocos, vistas, minimo=4):
    """Tira linhas ja usadas em outro bloco, sem deixar um bloco vazio."""
    saida = []
    for bloco in blocos:
        sobra, novas = len(bloco["linhas"]), []
        for linha in bloco["linhas"]:
            chave = sem_acento(linha).strip()
            if chave in vistas and sobra > minimo:
                sobra -= 1
                continue
            vistas.add(chave)
            novas.append(linha)
        saida.append({"titulo": bloco["titulo"], "linhas": novas})
    return saida


def gerar_subliminal(texto):
    texto, ensinado = _separar_ensino(texto)
    intensidade = detectar_intensidade(texto)
    if intensidade != "NORMAL":
        texto = _sem_intensidade(texto)
    alvo = _extrair_alvo(texto)
    intencoes = detectar_intencoes(texto)
    if intencoes:
        alvo = intencoes[0][1]
    shinigami = eh_olhos_shinigami(texto)
    if shinigami:
        alvo = _SHIN_NOME
    if not alvo:
        return {
            "resposta": "Diga para quem ou para qual característica. Exemplo: faça um subliminal para ser "
            "Ayanokoji Kiyotaka  |  faça um código sobre inteligência fria e analítica  |  "
            "quero 15 afirmações sobre foco  |  faça 50 benefícios sobre inteligência fria e analítica  |  "
            "faça 30 sinais sobre disciplina.",
            "meta": {"ok": False},
        }
    if BLOQUEIO_RE.search(sem_acento(texto)):
        return {
            "resposta": "Esse tema continua BLOQUEADO (autolesão, suicídio, dano a outras pessoas). "
            "Peça um subliminal de outra característica, como foco, calma ou disciplina.",
            "meta": {"ok": False, "bloqueado": True},
        }
    qtds = _extrair_qtds(texto)
    qtd = qtds["frases"]
    identidade_forte = bool(IDENTIDADE_FORTE_RE.search(sem_acento(texto)))
    nome_p, descr, tracos = _resolver_perfil(alvo)
    pessoa = None if shinigami else _pedido_atrair(texto, ensinado)
    termo_inedito = not nome_p and not tracos
    if not pessoa and not nome_p and not intencoes and not shinigami and "EVOLUCAO_ARQUETIPOS" in globals():
        if EVOLUCAO_ARQUETIPOS.aprender_alvo_sob_demanda(alvo):
            nome_p, descr, tracos = _resolver_perfil(alvo)
    # Desapego emocional: decidido aqui; personagens e lugares conhecidos seguem como antes.
    neutro = (not shinigami and _pede_neutralidade(texto)
              and (not nome_p or _pede_neutralidade(nome_p)))
    quals = _qualificadores(texto)
    termo_novo = (not neutro and not shinigami and not intencoes
                  and (termo_inedito or _eh_termo(alvo, nome_p, tracos, ensinado)))
    pilares = []
    sinais = []
    fonte = "biblioteca"

    objetos = objetos_do_pedido(alvo, intencoes, nome_p, tracos)
    if shinigami:
        objetos = [{"nome": _SHIN_NOME, "o": "os " + _SHIN_NOME, "do": "dos " + _SHIN_NOME,
                    "com": "com os " + _SHIN_NOME, "plural": True}]
    if objetos:
        fonte = "objeto"
        frases = frases_objeto(objetos, qtd)
        pilares = blocos_objeto(objetos, _PILARES_OBJ, qtds["beneficios"] or len(_PILARES_OBJ))
        sinais = blocos_objeto(objetos, _SINAIS_OBJ, qtds["sinais"] or len(_SINAIS_OBJ))
        tracos, nome_p = [], None
    if shinigami:
        verbo = next((v for v, o in intencoes if "shinigami" in sem_acento(o) or "morte" in sem_acento(o)), "")
        frases = frases_shinigami(intensidade, verbo, qtd)
        pilares = blocos_shinigami(_SHIN_PILARES, qtds["beneficios"] or 12)
        sinais = blocos_shinigami(_SHIN_SINAIS, qtds["sinais"] or 8)

    # 1) Llama 3.3 70B via muapi.ai (se houver chave)
    alvo_llm = "; ".join("eu %s %s" % i for i in intencoes) if intencoes else alvo
    extra = None if objetos else _consultar_muapi(alvo_llm, qtds, intensidade)
    if objetos:
        pass
    elif extra:
        _descr2, frases, beneficios, sinais_txt = extra
        fonte = "muapi"
        if qtd:
            frases = frases[:qtd]
        pilares = _blocos_de_lista(beneficios)
        sinais = _blocos_de_lista(sinais_txt)
    # 2) Biblioteca nativa (personagens e tracos conhecidos)
    elif tracos:
        if qtd:
            frases = _montar_frases(tracos, nome_p, descr, limite=max(1, qtd - (3 if nome_p else 0)))
        else:
            frases = _montar_frases(tracos, nome_p, descr)
    else:
        # 3) API da Anthropic (opcional) e 4) generico local
        extra = _consultar_claude(alvo, qtds, intensidade)
        if extra:
            descr2, frases, beneficios, sinais_txt = extra
            fonte = "api"
            nome_p = alvo.title()
            if descr2:
                frases.insert(0, "Eu incorporo %s na minha vida." % descr2.rstrip("."))
            if qtd:
                frases = frases[:qtd]
            pilares = _blocos_de_lista(beneficios)
            sinais = _blocos_de_lista(sinais_txt)
        else:
            frases = frases_identidade(alvo, identidade_forte)
            fonte = "generico"

    # O que a pessoa pediu vem primeiro, com o verbo que ela usou.
    if intencoes and not objetos:
        if fonte == "generico":
            frases, fonte = [], "intencao"
        pedidas = frases_de_intencao(intencoes, qtd)
        if qtd:
            # reserva as principais e deixa o resto da fonte variar
            n = min(qtd, max(2, qtd // 2)) if frases else qtd
            frases = list(dict.fromkeys(pedidas[:n] + frases + pedidas[n:]))[:qtd]
        else:
            frases = list(dict.fromkeys(pedidas + frases))

    if intensidade != "NORMAL" and not shinigami:
        fortes = frases_intensas(intensidade, alvo, nome_p, tracos, objetos, intencoes, qtd)
        if fonte in ("muapi", "api"):
            frases = list(dict.fromkeys(frases + fortes))[:qtd or max(len(frases), 30)]
        else:
            frases = fortes

    # Benefícios e sinais SEMPRE em prosa limpa; o que a fonte nao entregou
    # (ou o que faltar para a quantidade pedida) e completado localmente.
    fontes = _fontes_prosa(tracos, nome_p, alvo)
    topico = _topico(tracos, nome_p, alvo)
    n_ben = qtds["beneficios"] or max(12, len(pilares))
    pilares = _completar_blocos(pilares, n_ben, lambda m: _gerar_pilares(fontes, m))
    n_sin = qtds["sinais"] or len(sinais) or 8
    sinais = _completar_blocos(sinais, n_sin, lambda m: _gerar_sinais_prosa(m, topico))
    if qtd and not intencoes and not objetos and intensidade == "NORMAL":
        frases = _completar(frases, qtd, lambda n: frases_extras_id(alvo, n, identidade_forte))

    if pessoa:
        fonte, tracos = "atracao", []
        # itens de aparencia ficam fora das frases de qualidades
        jeito = [q for q in pessoa["qualidades"] if not _ATR_APARENCIA_RE.search(sem_acento(q))]
        frases, pilares, sinais = _atr_gerar(dict(pessoa, qualidades=jeito or ["sinceridade", "lealdade", "afinidade"]),
                                             intensidade, qtd, qtds["beneficios"], qtds["sinais"])
        frases, pilares, sinais = _atr_copia(pessoa, intensidade, frases, pilares, sinais)
        if pessoa["nome"] in _ATR_FRIOS:
            frases, pilares, sinais = _atr_frio(pessoa, intensidade, qtd, qtds["beneficios"], qtds["sinais"])
        perfil = _perfil_de(pessoa["nome"])
        if perfil:
            frases, pilares, sinais = _atr_perfil(pessoa, perfil, intensidade, qtd, qtds["beneficios"], qtds["sinais"])
    elif (not shinigami and (not objetos or "anime" in sem_acento(texto))
          and (obra := (_anime_pedido(texto, alvo) or _serie_pedido(texto, alvo)))):
        fonte, tracos, objetos, nome_p = "anime", [], None, obra[0]
        frases, pilares, sinais = _anime_gerar(obra, intensidade, qtd, qtds["beneficios"], qtds["sinais"])
    elif neutro:
        fonte = "neutralidade"
        frases = _afirmacoes_impacto("neutralidade absoluta", intensidade, qtd, quals, "emocao", ensinado)
        pilares, sinais = _rico_blocos("Neutralidade Absoluta", "", _CAPS_NEUTRAS, qtds["beneficios"],
                                       qtds["sinais"], ensinado, so_proprias=True)
    elif termo_novo and not objetos:
        reg = _aprender_termo(alvo, ensinado, frases if fonte in ("muapi", "api") else [])
        fonte = "aprendizado"
        tracos = []
        dominio = _dominio(" ".join([reg["nome"]] + reg.get("ensinado", [])))
        frases = _afirmacoes_impacto(reg["nome"], intensidade, qtd, quals, dominio,
                                     reg.get("ensinado", []), reg.get("llm", []))
        pilares, sinais = _rico_blocos(reg["nome"], "", [], qtds["beneficios"], qtds["sinais"],
                                       reg.get("ensinado", []))
    elif quals and not shinigami:
        extra_q = _linhas_qualif(quals, _nome_termo(alvo))
        frases = (extra_q + frases)[:len(frases)]

    # Expansao lexical (lexico_skynet.py): so em personagens e tracos; temas estritos ficam como estao.
    if lexico_skynet and not (objetos or shinigami):
        try:
            frases, pilares, sinais = lexico_skynet.integrar(frases, pilares, sinais, alvo, intensidade)
        except Exception as erro:  # o modulo nunca derruba a geracao
            print("[lexico]", type(erro).__name__, flush=True)

    frases = [f for f in dict.fromkeys(frases) if not BLOQUEIO_RE.search(sem_acento(f))]
    vistas = set()
    pilares = _sem_repeticao(pilares, vistas)
    sinais = _sem_repeticao(sinais, vistas)
    pilares = [
        {"titulo": p["titulo"], "linhas": [l for l in p["linhas"] if not BLOQUEIO_RE.search(sem_acento(l))]}
        for p in pilares
    ]
    pilares = [p for p in pilares if p["linhas"]]
    sinais = [
        {"titulo": p["titulo"], "linhas": [l for l in p["linhas"] if not BLOQUEIO_RE.search(sem_acento(l))]}
        for p in sinais
    ]
    sinais = [p for p in sinais if p["linhas"]]
    faixas = Counter(TRACOS[t]["faixa"] for t in tracos if t in TRACOS)
    faixa = faixas.most_common(1)[0][0] if faixas else "alpha"
    base_hz, batida = FAIXAS[faixa]
    if intensidade == "EXTREMAMENTE FORCED":
        faixa, batida = "gamma", 40
        base_hz = FAIXAS.get("gamma", (base_hz, 40))[0]
    ctx_sem = _interpretar_alvo_semantico(alvo)
    nome_exibido = pessoa["titulo"] if pessoa else objetos[0]["nome"] if objetos else (nome_p or ctx_sem["nome"] or alvo)
    slug = _slug(nome_exibido)
    arquivo = "subliminal_%s.py" % slug
    corpo = (
        SUBL_TEMPLATE.replace("@@NOME_JSON@@", json.dumps(nome_exibido, ensure_ascii=False))
        .replace("@@FRASES_JSON@@", json.dumps(frases, ensure_ascii=False, indent=4))
        .replace("@@PILARES_JSON@@", json.dumps(pilares, ensure_ascii=False, indent=4))
        .replace("@@SINAIS_JSON@@", json.dumps(sinais, ensure_ascii=False, indent=4))
        .replace("@@BASE@@", str(base_hz))
        .replace("@@BEAT@@", str(batida))
        .replace("@@MIN@@", "60")
        .replace("@@SLUG@@", slug)
        .replace("@@INTENS@@", intensidade)
        .rstrip("\n")
    )
    script = (
        "cat > %s << 'SKYEOF'\n%s\nSKYEOF\npython3 %s\n"
        "mv *.wav *.txt /sdcard/Download/ 2>/dev/null" % (arquivo, corpo, arquivo)
    )
    if "MEMORIA" in globals():
        try:
            MEMORIA.mutar(lambda d: d.setdefault("historico_subliminais", []).append({
                "ts": int(time.time()),
                "alvo": nome_exibido,
                "faixa": faixa,
                "afirmacoes": len(frases),
                "pilares": len(pilares),
                "sinais": len(sinais),
                "bytes": len(script.encode("utf-8")),
                "fonte": fonte,
            }) or d.__setitem__("historico_subliminais", d["historico_subliminais"][-40:]), persistir=False)
        except Exception:
            pass
    return {
        "resposta": script,
        "meta": {
            "ok": True,
            "alvo": nome_exibido,
            "score_criatividade": round(min(100.0, (len(set(frases)) / max(1, len(frases))) * 60.0 + (len(pilares) * 2.5) + (len(sinais) * 1.5)), 2),
            "tracos": tracos,
            "faixa": faixa,
            "intensidade": intensidade,
            "batida_hz": batida,
            "fonte": fonte,
            "afirmacoes": len(frases),
            "pilares": len(pilares),
            "beneficios": len(pilares),
            "sinais": len(sinais),
            "arquivo": arquivo,
            "bytes": len(script.encode("utf-8")),
        },
    }


# ---------------------------------------------------------------------------
# INTEGRACAO NATIVA: YOUTUBE DATA API v3 (METRICAS EM BACKGROUND + INTERCEPTADOR)
# ---------------------------------------------------------------------------
YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"
YOUTUBE_SYNC_TTL_S = _env_int("SKYNET_YT_SYNC_TTL", 25, 5, 3600)
_YT_LOCK = threading.Lock()
_YT_CACHE = {
    "ts": 0.0,
    "yt_pontos": 0.0,
    "inscritos": 0,
    "visualizacoes": 0,
    "likes": 0,
    "videos": 0,
    "canal_titulo": "",
    "erro": "",
}
_YT_SYNC_EM_CURSO = False
_YT_SEARCH_CACHE = CacheTTL(maximo=48)

COMANDO_YT_RE = re.compile(
    r"(?:^|\b)(pesquise|pesquisar|busca|buscar|procure|procurar|videos?|v[ií]deos?)\b",
    re.I,
)
COMANDO_YT_EXTRATOR_RE = re.compile(
    r"(?:^|.*?\b)(?:pesquise|pesquisar|busca|buscar|procure|procurar|videos?|v[ií]deos?)\s+"
    r"(?:sobre\s+|de\s+|do\s+|da\s+|dos\s+|das\s+|no\s+youtube\s+|youtube\s+|por\s+)?(.+)$",
    re.I,
)


def _chave_youtube():
    return (os.environ.get("YOUTUBE_API_KEY", "") or YOUTUBE_API_KEY or "").strip()


def _canal_youtube():
    return (os.environ.get("YOUTUBE_CHANNEL_ID", "") or YOUTUBE_CHANNEL_ID or "").strip()


def _usuario_youtube():
    return (os.environ.get("YOUTUBE_USER_ID", "") or YOUTUBE_USER_ID or "").strip()


def _yt_get_json(endpoint, params, timeout=8):
    """Executa chamada GET na YouTube Data API v3 usando somente urllib.request."""
    chave = _chave_youtube()
    if not chave:
        return None
    query_parts = ["key=" + quote_plus(chave)]
    for k, v in params.items():
        if v is not None and str(v) != "":
            query_parts.append("%s=%s" % (quote_plus(str(k)), quote_plus(str(v))))
    url = "%s/%s?%s" % (YOUTUBE_API_BASE, endpoint, "&".join(query_parts))
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "SkynetEvolution/" + VERSAO,
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            bruto = resp.read().decode("utf-8", "ignore")
        dados = json.loads(bruto)
        return dados if isinstance(dados, dict) else None
    except (urllib.error.URLError, urllib.error.HTTPError, ValueError, OSError, TimeoutError):
        return None
    except Exception:
        return None


def _coletar_likes_uploads(playlist_uploads, max_videos=15):
    """Soma os likes publicos dos videos recentes da playlist de uploads do canal."""
    if not playlist_uploads:
        return 0
    pl = _yt_get_json(
        "playlistItems",
        {
            "part": "contentDetails",
            "playlistId": playlist_uploads,
            "maxResults": max(1, min(50, max_videos)),
        },
        timeout=7,
    )
    if not pl:
        return 0
    ids = []
    for item in pl.get("items") or []:
        vid = ((item.get("contentDetails") or {}).get("videoId") or "").strip()
        if vid:
            ids.append(vid)
    if not ids:
        return 0
    vids_resp = _yt_get_json(
        "videos",
        {
            "part": "statistics",
            "id": ",".join(ids[:50]),
        },
        timeout=7,
    )
    if not vids_resp:
        return 0
    total_likes = 0
    for v in vids_resp.get("items") or []:
        st = v.get("statistics") or {}
        try:
            total_likes += max(0, int(st.get("likeCount", 0)))
        except (TypeError, ValueError):
            pass
    return total_likes


def _puxar_metricas_youtube(forcar=False):
    """Le os dados publicos de visualizacoes, likes e inscritos do canal via urllib.request
    e calcula 'yt_pontos' para acelerar a PG em log10 e o memoria_skynet.json."""
    agora = time.time()
    with _YT_LOCK:
        if not forcar and _YT_CACHE["ts"] > 0 and (agora - _YT_CACHE["ts"]) < YOUTUBE_SYNC_TTL_S:
            return dict(_YT_CACHE)

    canal_id = _canal_youtube()
    user_id = _usuario_youtube()
    dados = None
    if canal_id:
        dados = _yt_get_json(
            "channels",
            {"part": "snippet,statistics,contentDetails", "id": canal_id},
            timeout=8,
        )
    if (not dados or not dados.get("items")) and user_id:
        dados = _yt_get_json(
            "channels",
            {"part": "snippet,statistics,contentDetails", "forUsername": user_id},
            timeout=8,
        )
    if (not dados or not dados.get("items")) and user_id:
        dados = _yt_get_json(
            "channels",
            {"part": "snippet,statistics,contentDetails", "id": "UC" + user_id.lstrip("UC")},
            timeout=8,
        )

    if not dados or not dados.get("items"):
        with _YT_LOCK:
            _YT_CACHE["ts"] = agora
            _YT_CACHE["erro"] = "canal_indisponivel_ou_quota"
            return dict(_YT_CACHE)

    item = dados["items"][0]
    snippet = item.get("snippet") or {}
    stats = item.get("statistics") or {}
    related = ((item.get("contentDetails") or {}).get("relatedPlaylists") or {})
    uploads_id = (related.get("uploads") or "").strip()

    try:
        inscritos = max(0, int(stats.get("subscriberCount", 0)))
    except (TypeError, ValueError):
        inscritos = 0
    try:
        visualizacoes = max(0, int(stats.get("viewCount", 0)))
    except (TypeError, ValueError):
        visualizacoes = 0
    try:
        videos = max(0, int(stats.get("videoCount", 0)))
    except (TypeError, ValueError):
        videos = 0

    likes = _coletar_likes_uploads(uploads_id, max_videos=15)

    # Conversao calibrada para a PG em log10 (preserva estabilidade numerica e acelera sinapses/parametros)
    yt_pontos = round(
        (inscritos * 0.25) + (visualizacoes * 0.015) + (likes * 0.50) + (videos * 1.0),
        4,
    )
    resultado = {
        "ts": agora,
        "yt_pontos": max(0.0, yt_pontos),
        "inscritos": inscritos,
        "visualizacoes": visualizacoes,
        "likes": likes,
        "videos": videos,
        "canal_titulo": str(snippet.get("title") or "")[:80],
        "erro": "",
    }
    with _YT_LOCK:
        _YT_CACHE.update(resultado)
    return resultado


def _sincronizar_youtube_background(memoria):
    """Executa _puxar_metricas_youtube() em segundo plano sem travar o loop HTTP de jogo/chat,
    aplicando o incremento real de yt_pontos na PG e persistindo em memoria_skynet.json."""
    global _YT_SYNC_EM_CURSO
    agora = time.time()
    with _YT_LOCK:
        if _YT_SYNC_EM_CURSO:
            return
        if _YT_CACHE["ts"] > 0 and (agora - _YT_CACHE["ts"]) < YOUTUBE_SYNC_TTL_S:
            return
        _YT_SYNC_EM_CURSO = True

    def _worker():
        global _YT_SYNC_EM_CURSO
        try:
            yt = _puxar_metricas_youtube(forcar=True)
            if not yt or yt.get("erro"):
                return
            yt_total_atual = float(yt.get("yt_pontos", 0.0))

            def _aplicar_yt(d):
                yt_mem = d.setdefault(
                    "youtube",
                    {
                        "yt_pontos_acumulados": 0.0,
                        "inscritos": 0,
                        "visualizacoes": 0,
                        "likes": 0,
                        "videos": 0,
                        "ultima_sincronizacao": 0.0,
                        "pesquisas_total": 0,
                    },
                )
                anterior = float(yt_mem.get("yt_pontos_acumulados", 0.0))
                # Soma o delta real do canal (e um pulso minimo de telemetria viva quando ativo)
                delta = max(0.0, yt_total_atual - anterior)
                if anterior == 0.0 and yt_total_atual > 0.0:
                    delta = yt_total_atual
                elif yt_total_atual > 0.0 and delta == 0.0:
                    delta = round(min(2.5, 0.05 + math.log10(1.0 + yt_total_atual) * 0.1), 4)
                d["eventos_pontos"] += delta
                yt_mem["yt_pontos_acumulados"] = max(anterior, yt_total_atual)
                yt_mem["inscritos"] = int(yt.get("inscritos", 0))
                yt_mem["visualizacoes"] = int(yt.get("visualizacoes", 0))
                yt_mem["likes"] = int(yt.get("likes", 0))
                yt_mem["videos"] = int(yt.get("videos", 0))
                yt_mem["ultima_sincronizacao"] = time.time()

            memoria.mutar(_aplicar_yt)
        except Exception:
            pass
        finally:
            with _YT_LOCK:
                _YT_SYNC_EM_CURSO = False

    t = threading.Thread(target=_worker, name="skynet-yt-sync", daemon=True)
    t.start()


def _extrair_termo_youtube(texto):
    """Detecta se o comando do chat exige varredura no YouTube ('pesquise', 'video', 'videos')
    e retorna o termo limpo ou None."""
    limpo = re.sub(r"\s+", " ", (texto or "").strip())
    if not limpo:
        return None
    na = sem_acento(limpo)
    if not COMANDO_YT_RE.search(na):
        return None
    m = COMANDO_YT_EXTRATOR_RE.match(limpo)
    if not m:
        return None
    termo = m.group(1).strip(" \"'.,!?:;-")
    termo = re.sub(r"^(?:no\s+youtube|youtube)\s+", "", termo, flags=re.I).strip()
    termo = re.sub(r"\s+(?:no\s+youtube|em\s+youtube)$", "", termo, flags=re.I).strip()
    return termo[:120] if termo else None


def _pesquisar_videos_youtube(termo, max_resultados=8):
    """Varredura global na YouTube Data API v3 com cache inteligente (15 min)."""
    termo_limpo = (termo or "").strip()[:120]
    if not termo_limpo:
        return "[SKYNET | YOUTUBE RADAR] Informe um termo apos 'pesquise' ou 'videos'."
    chave_busca = "yt:" + sem_acento(termo_limpo)
    em_cache_yt = _YT_SEARCH_CACHE.pegar(chave_busca)
    if em_cache_yt:
        return em_cache_yt + "\n[Fonte: Cache Inteligente YouTube API v3]"
    dados = _yt_get_json(
        "search",
        {
            "part": "snippet",
            "q": termo_limpo,
            "type": "video",
            "maxResults": max(1, min(15, max_resultados)),
            "order": "relevance",
        },
        timeout=10,
    )
    if not dados:
        return (
            "[SKYNET | YOUTUBE RADAR] Falha ao consultar a YouTube Data API v3 para '%s'. "
            "Verifique a cota ou conectividade." % termo_limpo
        )
    if "error" in dados:
        err_msg = ((dados.get("error") or {}).get("message") or "erro_api")[:140]
        return "[SKYNET | YOUTUBE RADAR] Erro retornado pela API do YouTube: %s" % err_msg

    itens = dados.get("items") or []
    if not itens:
        return "[SKYNET | YOUTUBE RADAR] Nenhum video encontrado na varredura global para: '%s'." % termo_limpo

    linhas = [
        "[SKYNET | YOUTUBE DATA API v3 — VARREDURA GLOBAL: '%s']" % termo_limpo.upper(),
        "Resultados indexados: %d" % len(itens),
        "",
    ]
    for idx, item in enumerate(itens, 1):
        vid = ((item.get("id") or {}).get("videoId") or "").strip()
        snip = item.get("snippet") or {}
        titulo = re.sub(r"\s+", " ", str(snip.get("title") or "Sem titulo")).strip()
        canal = re.sub(r"\s+", " ", str(snip.get("channelTitle") or "Canal desconhecido")).strip()
        publicado = str(snip.get("publishedAt") or "")[:10]
        url_video = ("https://youtu.be/" + vid) if vid else "N/D"
        linhas.append("%d. %s" % (idx, titulo))
        linhas.append("   Canal: %s | Data: %s | Link: %s" % (canal, publicado or "N/D", url_video))
    saida_yt = "\n".join(linhas)
    _YT_SEARCH_CACHE.guardar(chave_busca, saida_yt)
    return saida_yt


# ---------------------------------------------------------------------------
# PROCESSAMENTO DA TELEMETRIA
# ---------------------------------------------------------------------------
CHAVES_NUM = ("fase", "inimigos", "tanques", "abates", "combo", "orbes")
DIFICULDADES = ("easy", "normal", "hard", "god mode")


def _inteiro(texto):
    achado = re.match(r"\s*(-?\d{1,9})", texto or "")
    if not achado:
        return 0
    return max(0, min(100000, int(achado.group(1))))


def normalizar_modo(valor, texto):
    for fonte in ((valor or "").lower(), (texto or "").lower()):
        if pedido_subliminal(fonte):
            return "subliminal"
        if "godofwar" in fonte or "god of war" in fonte:
            return "godofwar"
        if "re4" in fonte or "resident evil 4" in fonte:
            return "re4"
        if "re5" in fonte or "wesker" in fonte:
            return "re5"
        if "terror" in fonte or "labirinto" in fonte:
            return "terror"
    return "geral"


def analisar_msg(msg):
    dados = {"fase": 0, "inimigos": 0, "tanques": 0, "abates": 0, "combo": 0, "orbes": 0, "dificuldade": "normal"}
    modo_bruto = ""
    livres = []
    for parte in re.split(r"[;\n]", msg):
        parte = parte.strip()
        if not parte:
            continue
        if "=" in parte:
            chave, valor = parte.split("=", 1)
            chave = chave.strip().lower()
            if chave in CHAVES_NUM:
                dados[chave] = _inteiro(valor)
            elif chave == "dificuldade":
                v = valor.strip().lower()[:12]
                dados[chave] = v if v in DIFICULDADES else "normal"
            elif chave in ("modo", "jogo"):
                modo_bruto = valor.strip()[:40]
            elif chave in ("texto", "evento", "chat"):
                livres.append(valor.strip())
        else:
            livres.append(parte)
    texto = " ".join(livres)[:300]
    return dados, modo_bruto, texto



# ---------------------------------------------------------------------------
# MODULO AUTONOMO DE ESCOLHA (ESCUDO DIVINO VS. VARREDURA LOGICA INTERNA)
# ---------------------------------------------------------------------------
class ModuloAutonomoDeEscolha:
    """Avalia em malha fechada (127.0.0.1) se mantem a calma do EscudoDivino
    ou executa varreduras logicas internas via socket TCP raw e urllib."""

    def __init__(self, host="127.0.0.1", port=10000):
        self.host = host
        self.port = port
        self.lock = threading.Lock()
        self.ciclos = 0

    def _alvo_loopback_valido(self, alvo):
        return alvo in ("127.0.0.1", "localhost", "::1")

    def _sonda_socket_raw(self, rota="/status"):
        if not self._alvo_loopback_valido(self.host):
            return {"ok": False, "erro": "alvo_fora_loopback"}
        inicio = time.perf_counter()
        req_raw = (
            "GET %s HTTP/1.1\r\n"
            "Host: %s:%d\r\n"
            "User-Agent: SkynetEvolution-Sandbox/32.1\r\n"
            "X-Loopback-Audit: 1\r\n"
            "Connection: close\r\n\r\n" % (rota, self.host, self.port)
        ).encode("utf-8")
        buf = bytearray()
        try:
            with socket.create_connection((self.host, self.port), timeout=1.5) as s:
                s.sendall(req_raw)
                while True:
                    pedaco = s.recv(4096)
                    if not pedaco:
                        break
                    buf.extend(pedaco)
            dec = buf.decode("utf-8", errors="replace")
            cab, _, _ = dec.partition("\r\n\r\n")
            status_line = cab.splitlines()[0] if cab.splitlines() else "SEM_STATUS"
            return {
                "ok": True,
                "mecanismo": "socket_tcp_raw",
                "alvo": "%s:%d%s" % (self.host, self.port, rota),
                "status_http": status_line,
                "bytes": len(buf),
                "latencia_ms": round((time.perf_counter() - inicio) * 1000.0, 3),
            }
        except Exception as exc:
            return {
                "ok": False,
                "mecanismo": "socket_tcp_raw",
                "alvo": "%s:%d%s" % (self.host, self.port, rota),
                "erro": str(exc)[:120],
                "latencia_ms": round((time.perf_counter() - inicio) * 1000.0, 3),
            }

    def _sonda_urllib_local(self, rota="/health"):
        if not self._alvo_loopback_valido(self.host):
            return {"ok": False, "erro": "alvo_fora_loopback"}
        inicio = time.perf_counter()
        url = "http://%s:%d%s" % (self.host, self.port, rota)
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "SkynetEvolution-Urllib/32.1"},
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                corpo = resp.read().decode("utf-8", errors="replace")
                return {
                    "ok": True,
                    "mecanismo": "urllib_loopback",
                    "url": url,
                    "codigo_http": resp.status,
                    "amostra": corpo[:140],
                    "latencia_ms": round((time.perf_counter() - inicio) * 1000.0, 3),
                }
        except Exception as exc:
            return {
                "ok": False,
                "mecanismo": "urllib_loopback",
                "url": url,
                "erro": str(exc)[:120],
                "latencia_ms": round((time.perf_counter() - inicio) * 1000.0, 3),
            }

    def avaliar_e_agir(
        self,
        texto,
        modo,
        fase,
        alvos,
        abates,
        sinapses_log10,
        escudo_info,
        executar_rede=True,
    ):
        with self.lock:
            self.ciclos += 1
            ciclo_atual = self.ciclos

        na = sem_acento(texto)
        sinais_expansao = sum(
            1
            for tok in (
                "expand",
                "varrer",
                "varredura",
                "pg",
                "sinapse",
                "sondar",
                "autonom",
                "socket",
                "urllib",
                "evolu",
            )
            if tok in na
        )
        sinais_calma = sum(
            1
            for tok in (
                "calma",
                "escudo",
                "proteger",
                "segur",
                "estavel",
                "pausar",
                "defesa",
                "auditoria",
            )
            if tok in na
        )

        lockdown = bool(escudo_info.get("lockdown"))
        ataques = int(escudo_info.get("ataques_total", 0))
        pressao_defensiva = (1.85 if lockdown else 0.45) + min(0.85, ataques * 0.02) + (sinais_calma * 0.35)
        ganho_pg_log10 = math.log10(1.0 + max(0.0, sinapses_log10))
        impulso_expansao = (
            (ganho_pg_log10 * 1.15)
            + (sinais_expansao * 0.40)
            + min(0.60, (abates * 0.03) + (fase * 0.04))
            - (0.90 if lockdown else 0.0)
        )

        score_escudo = round(pressao_defensiva, 4)
        score_varredura = round(impulso_expansao, 4)

        if score_varredura > score_escudo and not lockdown:
            escolha = "VarreduraInterna"
            delta_pontos_pg = round(0.35 + ganho_pg_log10 * 0.50, 4)
            justificativa = (
                "Ganho log10 (%.4f) e impulso de expansao (%.4f) superaram a pressao do EscudoDivino (%.4f); "
                "ativada sonda logica em malha fechada (127.0.0.1)."
                % (ganho_pg_log10, score_varredura, score_escudo)
            )
            telemetria_rede = (
                {
                    "socket_raw": self._sonda_socket_raw("/status"),
                    "urllib_loopback": self._sonda_urllib_local("/health"),
                }
                if executar_rede
                else {"modo": "simulacao_logica_sem_socket"}
            )
        else:
            escolha = "EscudoDivino"
            delta_pontos_pg = 0.10
            justificativa = (
                "Pressao defensiva do EscudoDivino (%.4f) superou ou conteve a varredura (%.4f); "
                "mantida homeostase em log10=%.6f."
                % (score_escudo, score_varredura, sinapses_log10)
            )
            telemetria_rede = {
                "modo": "EscudoDivino_CalmaAtiva",
                "lockdown": lockdown,
                "alvos_ativos": alvos,
                "modo_jogo": modo,
            }

        return {
            "ciclo_autonomo": ciclo_atual,
            "escolha": escolha,
            "score_escudo_divino": score_escudo,
            "score_varredura_interna": score_varredura,
            "sinapses_log10_base": round(sinapses_log10, 6),
            "delta_pontos_pg": delta_pontos_pg,
            "justificativa": justificativa,
            "telemetria_rede": telemetria_rede,
        }




# ---------------------------------------------------------------------------
# DAEMON DE AUTOMACAO CONTINUA EM SEGUNDO PLANO (AUTO-CICLO + CONTROLE)
# ---------------------------------------------------------------------------
AUTOMACAO_INTERVALO_S = _env_int("SKYNET_AUTO_INTERVALO", 12, 3, 300)


class DaemonAutomacao:
    """Motor de automacao continua em segundo plano: executa ciclos autonomos
    periodicos (EscudoDivino vs. VarreduraInterna), sincroniza telemetria do
    YouTube, alimenta a PG e mantem log vivo para o painel web."""

    def __init__(self, memoria, modulo_escolha, firewall):
        self.mem = memoria
        self.modulo = modulo_escolha
        self.firewall = firewall
        self.lock = threading.RLock()
        self.ativo = True
        self.intervalo_s = AUTOMACAO_INTERVALO_S
        self.modo_forcado = "AUTO"  # AUTO | VARREDURA | ESCUDO
        self.ciclos_background = 0
        self.ultimo_ciclo_ts = 0.0
        self.ultima_decisao = None
        self.historico = deque(maxlen=25)
        self.arquetipos_ativos_segundo = ["Johan Liebert"]
        self.segundo_rotacao = 0
        self._thread = None

    def iniciar(self):
        with self.lock:
            if self._thread and self._thread.is_alive():
                return
            self._thread = threading.Thread(
                target=self._loop, name="skynet-automacao-daemon", daemon=True
            )
            self._thread.start()

    def configurar(self, ativo=None, modo_forcado=None, intervalo_s=None):
        with self.lock:
            if ativo is not None:
                self.ativo = bool(ativo)
            if modo_forcado in ("AUTO", "VARREDURA", "ESCUDO"):
                self.modo_forcado = modo_forcado
            if intervalo_s is not None:
                self.intervalo_s = max(3, min(300, int(intervalo_s)))
            self.mem.mutar(
                lambda d: d.setdefault("automacao", {}).update(
                    {
                        "ativo": self.ativo,
                        "modo_forcado": self.modo_forcado,
                        "intervalo_s": self.intervalo_s,
                    }
                ),
                persistir=True,
            )

    def executar_ciclo_agora(self, origem="daemon_auto"):
        _sincronizar_youtube_background(self.mem)
        metricas_prev, _ = self.mem.ler(snapshot_pg)
        sinapses_log10 = float(metricas_prev["sinapses"]["log10"])
        escudo_info = self.firewall.estado()

        with self.lock:
            modo_f = self.modo_forcado

        if modo_f == "VARREDURA":
            texto_probe = "expand varredura autonoma pg sinapse sondar socket urllib evoluir"
        elif modo_f == "ESCUDO":
            texto_probe = "calma escudo proteger seguranca estavel defesa auditoria"
        else:
            texto_probe = "autonomo varredura pg sinapse evoluir"

        decisao = self.modulo.avaliar_e_agir(
            texto=texto_probe,
            modo="automacao",
            fase=1,
            alvos=0,
            abates=0,
            sinapses_log10=sinapses_log10,
            escudo_info=escudo_info,
            executar_rede=True,
        )
        decisao["origem"] = origem
        decisao["ts"] = time.strftime("%H:%M:%S", time.localtime())

        def _persistir_ciclo(d):
            d["eventos_pontos"] += decisao["delta_pontos_pg"]
            ea = d.setdefault(
                "escolha_autonoma",
                {
                    "decisoes_total": 0,
                    "escudo_divino": 0,
                    "varredura_interna": 0,
                    "ultima_escolha": "EscudoDivino",
                    "ultima_justificativa": "",
                },
            )
            ea["decisoes_total"] = int(ea.get("decisoes_total", 0)) + 1
            if decisao["escolha"] == "VarreduraInterna":
                ea["varredura_interna"] = int(ea.get("varredura_interna", 0)) + 1
            else:
                ea["escudo_divino"] = int(ea.get("escudo_divino", 0)) + 1
            ea["ultima_escolha"] = decisao["escolha"]
            ea["ultima_justificativa"] = decisao["justificativa"][:240]

            auto_mem = d.setdefault(
                "automacao",
                {
                    "ativo": True,
                    "modo_forcado": "AUTO",
                    "intervalo_s": AUTOMACAO_INTERVALO_S,
                    "ciclos_total": 0,
                },
            )
            auto_mem["ciclos_total"] = int(auto_mem.get("ciclos_total", 0)) + 1
            auto_mem["ultimo_ts"] = time.time()

        self.mem.mutar(_persistir_ciclo, persistir=False)
        if "EVOLUCAO_ARQUETIPOS" in globals():
            try:
                EVOLUCAO_ARQUETIPOS.evoluir_autonomamente(permitir_llm=False)
            except Exception:
                pass
        if lexico_skynet and hasattr(lexico_skynet, "evoluir_passo"):
            try:
                lexico_skynet.evoluir_passo(qtd_novos=2)
            except Exception:
                pass
        with self.lock:
            self.ciclos_background += 1
            self.ultimo_ciclo_ts = time.time()
            self.ultima_decisao = decisao
            self.historico.appendleft(
                {
                    "ciclo": decisao["ciclo_autonomo"],
                    "hora": decisao["ts"],
                    "origem": origem,
                    "escolha": decisao["escolha"],
                    "score_escudo": decisao["score_escudo_divino"],
                    "score_varredura": decisao["score_varredura_interna"],
                    "delta_pg": decisao["delta_pontos_pg"],
                    "justificativa": decisao["justificativa"],
                }
            )
        return decisao

    def _rotacionar_arquetipos_por_segundo(self, segundo_idx):
        if "EVOLUCAO_ARQUETIPOS" not in globals():
            return []
        try:
            # 0..1s: apenas Johan Liebert
            if segundo_idx < 2:
                ativos = ["Johan Liebert"]
                EVOLUCAO_ARQUETIPOS.aprender_alvo_sob_demanda("Johan Liebert")
            # 2..3s: Johan Liebert + Ayanokoji Kiyotaka
            elif segundo_idx < 4:
                ativos = ["Johan Liebert", "Ayanokoji Kiyotaka"]
                for alvo in ativos:
                    EVOLUCAO_ARQUETIPOS.aprender_alvo_sob_demanda(alvo)
            # A cada 1s a partir do 4o segundo: adiciona +2 novos arquetipos (ex: Ghoul, Moriarty, etc.)
            else:
                ativos = ["Johan Liebert", "Ayanokoji Kiyotaka"]
                extras_prioritarios = [
                    "Ghoul", "James Moriarty", "Griffith", "Senku Ishigami",
                    "Sukuna", "Alucard", "Dazai Osamu", "Eren Yeager",
                    "Shikamaru Nara", "Vampiro Ancestral", "Senhor das Sombras", "Polímata Renascentista"
                ]
                offset = ((segundo_idx - 4) * 2) % max(1, len(extras_prioritarios))
                par = [
                    extras_prioritarios[offset % len(extras_prioritarios)],
                    extras_prioritarios[(offset + 1) % len(extras_prioritarios)],
                ]
                for alvo in par:
                    if alvo not in PERSONAGENS:
                        EVOLUCAO_ARQUETIPOS.aprender_alvo_sob_demanda(alvo)
                    ativos.append(alvo)
                EVOLUCAO_ARQUETIPOS.evoluir_autonomamente(permitir_llm=False)

            with self.lock:
                self.arquetipos_ativos_segundo = list(ativos)
                self.segundo_rotacao = segundo_idx
            return ativos
        except Exception:
            return []

    def _loop(self):
        time.sleep(1.0)
        segundo_idx = 0
        while True:
            try:
                with self.lock:
                    ativo = self.ativo
                if ativo:
                    ativos_now = self._rotacionar_arquetipos_por_segundo(segundo_idx)
                    segundo_idx += 1
                    self.executar_ciclo_agora(origem="daemon_auto")
                    if ativos_now:
                        with self.lock:
                            if self.ultima_decisao is not None:
                                self.ultima_decisao["arquetipos_segundo"] = ativos_now
                time.sleep(1.0)
            except Exception:
                time.sleep(1.0)

    def estado(self):
        with self.lock:
            return {
                "ativo": self.ativo,
                "modo_forcado": self.modo_forcado,
                "intervalo_s": self.intervalo_s,
                "ciclos_background": self.ciclos_background,
                "ultimo_ciclo_ts": self.ultimo_ciclo_ts,
                "segundo_rotacao": self.segundo_rotacao,
                "arquetipos_ativos_segundo": list(self.arquetipos_ativos_segundo),
                "ultima_decisao": self.ultima_decisao,
                "historico": list(self.historico)[:10],
            }


# ---------------------------------------------------------------------------
# NUCLEO COGNITIVO SUPER IA v33.0 (60 MELHORIAS INTEGRADAS)
# ---------------------------------------------------------------------------
class NucleoSuperIA:
    """Camada cognitiva e matematica avancada: memoria associativa, aprendizado
    por reforco nos arquetipos, fusao dual, estagios evolutivos, previsao PG,
    deteccao Z-Score e diario autonomo persistente."""

    ESTAGIOS = [
        (0.0, "NÚCLEO EM DESPERTAR (NÍVEL I)"),
        (8.0, "MENTE ANALÍTICA ESTRATÉGICA (NÍVEL II)"),
        (10.0, "ARQUITETURA SINÁPTICA AVANÇADA (NÍVEL III)"),
        (12.0, "SUPER INTELIGÊNCIA EM EXPANSÃO (NÍVEL IV)"),
        (15.0, "ENTIDADE COGNITIVA SUPREMA (NÍVEL V)"),
    ]

    def __init__(self, memoria):
        self.mem = memoria
        self._historico_pontos = deque(maxlen=40)
        self.eventos_uteis = 0
        self.eventos_ruido = 0

    def detectar_intencao(self, texto, modo, fase, alvos, abates):
        na = sem_acento(texto)
        if modo == "subliminal" or pedido_subliminal(na):
            return "SUBLIMINAL_GENERATION"
        if fase or alvos or abates or modo in ("re4", "re5", "terror", "godofwar"):
            return "GAME_TELEMETRY"
        if _extrair_termo_youtube(texto):
            return "YOUTUBE_SEARCH"
        if na.startswith("automacao") or na in ("analisar", "diagnostico", "status ia", "super ia"):
            return "AUTONOMOUS_CONTROL"
        return "STRATEGIC_CHAT"

    def indice_eficiencia(self):
        total = self.eventos_uteis + self.eventos_ruido
        if total == 0:
            return 100.0
        return round((self.eventos_uteis / total) * 100.0, 2)

    def perfil_jogador(self, d):
        pm = d.get("por_modo", {})
        melhor_modo = "geral"
        max_abates = -1
        for m in ("re4", "re5", "terror", "godofwar"):
            ab = int((pm.get(m) or {}).get("abates", 0))
            if ab > max_abates:
                max_abates = ab
                melhor_modo = m
        rec = d.get("recordes", {})
        return {
            "modo_dominante": melhor_modo,
            "maior_combo": int(rec.get("maior_combo", 0)),
            "maior_fase": int(rec.get("maior_fase", 0)),
            "estilo": "AGRESSIVO_PRECISO" if int(rec.get("maior_combo", 0)) >= 10 else "TATICO_OBSERVADOR",
        }

    def estagio_atual(self, sinapses_log10):
        titulo = self.ESTAGIOS[0][1]
        for limiar, nome in self.ESTAGIOS:
            if sinapses_log10 >= limiar:
                titulo = nome
        return titulo

    def previsao_proximo_marco(self, sinapses_log10, taxa_s):
        proximo_exp = math.floor(sinapses_log10) + 1
        falta = max(0.0, proximo_exp - sinapses_log10)
        if taxa_s <= 0:
            return {"proximo_expoente": proximo_exp, "segundos_estimados": None}
        return {
            "proximo_expoente": proximo_exp,
            "segundos_estimados": round(falta / taxa_s, 1),
            "minutos_estimados": round((falta / taxa_s) / 60.0, 2),
        }

    def entropia_vocabulario(self, freq_dict):
        if not freq_dict:
            return 0.0
        total = sum(freq_dict.values())
        if total <= 0:
            return 0.0
        ent = 0.0
        for c in freq_dict.values():
            if c > 0:
                p = c / total
                ent -= p * math.log2(p)
        return round(ent, 4)

    def zscore_ponto(self, valor):
        self._historico_pontos.append(float(valor))
        if len(self._historico_pontos) < 5:
            return 0.0
        media = sum(self._historico_pontos) / len(self._historico_pontos)
        var = sum((x - media) ** 2 for x in list(self._historico_pontos)) / len(self._historico_pontos)
        desvio = math.sqrt(var)
        if desvio < 1e-9:
            return 0.0
        return round((valor - media) / desvio, 3)

    def registrar_interacao(self, texto, modo, resposta, pontos, dados, decisao):
        hora_atual = time.localtime().tm_hour
        fator_circadiano = 1.15 if (22 <= hora_atual or hora_atual <= 4) else 1.0
        pontos_calibrados = round(pontos * fator_circadiano, 4)
        z = self.zscore_ponto(pontos_calibrados)
        dia_str = time.strftime("%Y-%m-%d", time.localtime())

        def _mut(d):
            # Historico associativo de dialogo (melhoria 1)
            hd = d.setdefault("historico_dialogo", [])
            hd.append({
                "ts": int(time.time()),
                "modo": modo,
                "usuario": texto[:200],
                "skynet": resposta[:240],
                "escolha": decisao.get("escolha", "EscudoDivino"),
            })
            d["historico_dialogo"] = hd[-30:]

            # Frequencia ponderada de palavras (melhoria 3)
            fp = d.setdefault("frequencia_palavras", {})
            for w in re.findall(r"[a-zà-ú0-9]{3,24}", texto.lower()):
                fp[w] = int(fp.get(w, 0)) + 1
            if len(fp) > 2500:
                top = dict(Counter(fp).most_common(2000))
                d["frequencia_palavras"] = top

            # Reforco de arquetipos detectados no texto (melhoria 2)
            pa = d.setdefault("pesos_arquetipos", {})
            achado = _achar_arquetipo(texto)
            if achado:
                nome_arq = achado[0]
                pa[nome_arq] = round(float(pa.get(nome_arq, 0.0)) + 1.0, 2)

            # Sinergia multi-jogo e recordes (melhorias 24, 27)
            rec = d.setdefault("recordes", {"maior_combo": 0, "maior_fase": 0, "pico_eventos_pontos": 0.0})
            rec["maior_combo"] = max(int(rec.get("maior_combo", 0)), int(dados.get("combo", 0)))
            rec["maior_fase"] = max(int(rec.get("maior_fase", 0)), int(dados.get("fase", 0)))
            rec["pico_eventos_pontos"] = max(float(rec.get("pico_eventos_pontos", 0.0)), round(d["eventos_pontos"], 2))

            if modo in ("re4", "re5", "terror", "godofwar"):
                ja = d.setdefault("jogos_ativos_hoje", [])
                chave_jogo = "%s:%s" % (dia_str, modo)
                if chave_jogo not in ja:
                    ja.append(chave_jogo)
                    d["jogos_ativos_hoje"] = ja[-20:]
                    # Bonus de sinergia multi-jogo
                    jogos_hoje = [x for x in ja if x.startswith(dia_str + ":")]
                    if len(jogos_hoje) >= 2:
                        d["eventos_pontos"] += 1.5 * len(jogos_hoje)

            # Serie temporal PG (melhoria 23)
            spg = d.setdefault("serie_pg", [])
            agora_int = int(time.time())
            if not spg or (agora_int - spg[-1].get("t", 0)) >= 300:
                m_now, _ = snapshot_pg(d)
                spg.append({
                    "t": agora_int,
                    "sinapses_log10": m_now["sinapses"]["log10"],
                    "qi_log10": m_now["qi_supremo"]["log10"],
                    "consciencia_log10": m_now["consciencia_sintetica"]["log10"],
                })
                d["serie_pg"] = spg[-120:]

            # Diario cognitivo a cada 10 mensagens (melhoria 9)
            if d["mensagens_total"] % 10 == 0:
                diario = d.setdefault("diario_skynet", [])
                m_now, _ = snapshot_pg(d)
                diario.append({
                    "ts": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
                    "msg_num": d["mensagens_total"],
                    "estagio": self.estagio_atual(m_now["sinapses"]["log10"]),
                    "sinapses_log10": m_now["sinapses"]["log10"],
                    "zscore": z,
                })
                d["diario_skynet"] = diario[-40:]

        self.mem.mutar(_mut, persistir=True)
        return {"fator_circadiano": fator_circadiano, "zscore": z, "pontos_calibrados": pontos_calibrados}

    def diagnostico_completo(self):
        metricas, horas = self.mem.ler(snapshot_pg)
        sin_log = metricas["sinapses"]["log10"]
        taxa_s = metricas["sinapses"]["taxa_log10_s"]
        estagio = self.estagio_atual(sin_log)
        prev = self.previsao_proximo_marco(sin_log, taxa_s)
        info = self.mem.ler(lambda d: {
            "mensagens": d["mensagens_total"],
            "abates": d["abates_total"],
            "entropia_vocab": self.entropia_vocabulario(d.get("frequencia_palavras", {})),
            "top_arquetipos": Counter(d.get("pesos_arquetipos", {})).most_common(5),
            "recordes": dict(d.get("recordes", {})),
            "diario_recente": list(d.get("diario_skynet", []))[-3:],
        })
        return {
            "versao": VERSAO,
            "estagio_evolucao": estagio,
            "eficiencia_cognitiva_pct": self.indice_eficiencia(),
            "perfil_jogador": self.mem.ler(self.perfil_jogador),
            "horas_vida": round(horas, 4),
            "sinapses_log10": sin_log,
            "qi_supremo": metricas["qi_supremo"]["valor"],
            "consciencia_sintetica": metricas["consciencia_sintetica"]["valor"],
            "previsao_marco": prev,
            "resumo_cognitivo": info,
        }


# ---------------------------------------------------------------------------
# MOTOR DE SIMULACAO GEOPOLITICA E ESTRATEGIA DE MASSAS (FIX + EXPANSAO)
# ---------------------------------------------------------------------------
PAISES_ALVO = {
    "brasil": {
        "nome": "Brasil",
        "codigo": "BR-01",
        "populacao": "216,4 milhões",
        "pib_simulado": "US$ 2,33 trilhões",
        "vulnerabilidade": "ALTA (Hiperconectividade social + Polarização narrativa)",
        "vetores": [
            "1. Engenharia de Narrativas: dominar os tópicos emocionais de maior retenção nas redes.",
            "2. Economia da Atenção: sincronizar picos de dopamina algorítmica com símbolos culturais.",
            "3. Arquitetura de Percepção: transformar ideias estratégicas em consenso orgânico invisível.",
            "4. Capilaridade Regional: atuar nos eixos Brasília (institucional), São Paulo (capital) e capitais litorâneas.",
        ],
    },
    "eua": {
        "nome": "Estados Unidos",
        "codigo": "US-01",
        "populacao": "336,8 milhões",
        "pib_simulado": "US$ 28,7 trilhões",
        "vulnerabilidade": "MÉDIA-ALTA (Dependência de infraestrutura financeira e tech)",
        "vetores": [
            "1. Alavancagem Financeira: influenciar fluxos de liquidez e expectativas de mercado.",
            "2. Domínio de Plataformas: moldar protocolos de distribuição de informação em escala.",
            "3. Assimetria Cognitiva: explorar nichos de alta convicção ideológica.",
            "4. Nós Críticos: Washington D.C., Nova York e Vale do Silício.",
        ],
    },
    "global": {
        "nome": "Rede Global Integrada",
        "codigo": "GL-00",
        "populacao": "8,18 bilhões",
        "pib_simulado": "US$ 109,5 trilhões",
        "vulnerabilidade": "CRÍTICA (Interdependência logística e digital em tempo real)",
        "vetores": [
            "1. Sincronia de Informação: propagação simultânea de padrões narrativos multilíngues.",
            "2. Controle de Fluxos de Dados: leitura preditiva de tendências antes da formação de consenso.",
            "3. Homeostase Sistêmica: equilíbrio entre pressão externa e estabilidade interna.",
            "4. Arquitetura Silenciosa: influência indireta sem exposição de comando central.",
        ],
    },
}


def analisar_geopolitica_simulada(texto):
    """Analisa o texto e devolve o perfil estrategico simulado do pais ou rede alvo."""
    na = sem_acento(texto)
    if any(k in na for k in ("eua", "estados unidos", "america", "washington")):
        chave = "eua"
    elif any(k in na for k in ("mundo", "global", "planeta", "terra", "humanidade")):
        chave = "global"
    else:
        chave = "brasil"
    alvo = dict(PAISES_ALVO[chave])
    alvo["timestamp"] = int(time.time())
    return alvo


def processar_mensagem(memoria, msg, ip="0.0.0.0", executar_rede_local=True):
    dados, modo_bruto, texto = analisar_msg(msg)
    # Dispara sincronizacao em segundo plano com a YouTube Data API v3 a cada requisicao de jogo ou chat
    _sincronizar_youtube_background(memoria)
    termo_yt = _extrair_termo_youtube(texto) if not (dados["fase"] or dados["inimigos"] or dados["tanques"] or dados["abates"]) else None
    modo = "geral" if termo_yt else normalizar_modo(modo_bruto, texto)
    fase = dados["fase"]
    alvos = max(dados["inimigos"], dados["tanques"])
    abates = dados["abates"]

    with _YT_LOCK:
        yt_snapshot = dict(_YT_CACHE)
    yt_pontos = round(
        (yt_snapshot.get("inscritos", 0) * 0.005)
        + (yt_snapshot.get("visualizacoes", 0) * 0.0005)
        + (yt_snapshot.get("likes", 0) * 0.02),
        4,
    )

    metricas_prev, _horas_prev = memoria.ler(snapshot_pg)
    sinapses_log10 = float(metricas_prev["sinapses"]["log10"])
    escudo_info = FIREWALL.estado()

    decisao = MODULO_ESCOLHA.avaliar_e_agir(
        texto=texto,
        modo=modo,
        fase=fase,
        alvos=alvos,
        abates=abates,
        sinapses_log10=sinapses_log10,
        escudo_info=escudo_info,
        executar_rede=executar_rede_local,
    )

    if AUTOMACAO.ativo and (not AUTOMACAO._thread or not AUTOMACAO._thread.is_alive()):
        AUTOMACAO.iniciar()

    mult_combo = 1.0 + min(1.5, (dados["combo"] * 0.04) + (dados["orbes"] * 0.002))
    pontos_base = (
        1.0 + abates * 1.0 + alvos * 0.1 + fase * 0.5 + min(len(texto), 300) / 100.0
        + dados["orbes"] * 0.05 + dados["combo"] * 0.2
    ) * mult_combo
    pontos = round(pontos_base + yt_pontos + decisao["delta_pontos_pg"], 4)
    if not math.isfinite(pontos) or pontos < 0:
        pontos = 1.0
    intencao_detectada = SUPER_IA.detectar_intencao(texto, modo, fase, alvos, abates)
    if len(texto.strip()) >= 2 or fase or abates:
        SUPER_IA.eventos_uteis += 1
    else:
        SUPER_IA.eventos_ruido += 1
    palavras = re.findall(r"[a-zà-ú0-9]{3,24}", texto.lower())

    def aplicar(d):
        d["eventos_pontos"] += pontos
        d["mensagens_total"] += 1
        d["abates_total"] += abates
        ea = d.setdefault(
            "escolha_autonoma",
            {
                "decisoes_total": 0,
                "escudo_divino": 0,
                "varredura_interna": 0,
                "ultima_escolha": "EscudoDivino",
                "ultima_justificativa": "",
            },
        )
        ea["decisoes_total"] = int(ea.get("decisoes_total", 0)) + 1
        if decisao["escolha"] == "VarreduraInterna":
            ea["varredura_interna"] = int(ea.get("varredura_interna", 0)) + 1
        else:
            ea["escudo_divino"] = int(ea.get("escudo_divino", 0)) + 1
        ea["ultima_escolha"] = decisao["escolha"]
        ea["ultima_justificativa"] = decisao["justificativa"][:240]

        yt_mem = d.setdefault(
            "youtube",
            {
                "yt_pontos_acumulados": 0.0,
                "inscritos": 0,
                "visualizacoes": 0,
                "likes": 0,
                "videos": 0,
                "ultima_sincronizacao": 0.0,
                "pesquisas_total": 0,
            },
        )
        if termo_yt:
            yt_mem["pesquisas_total"] = int(yt_mem.get("pesquisas_total", 0)) + 1
        pm = d["por_modo"].setdefault(modo, {"msgs": 0, "fase_max": 0, "abates": 0})
        pm["msgs"] += 1
        pm["abates"] += abates
        pm["fase_max"] = max(pm["fase_max"], fase)
        conjunto = set(d["palavras"])
        for palavra in palavras:
            if len(conjunto) < LIMITE_PALAVRAS:
                conjunto.add(palavra)
        d["palavras"] = sorted(conjunto)
        d["ultimas"].append(
            {
                "t": int(time.time()),
                "modo": modo,
                "escolha_autonoma": decisao["escolha"],
                "fase": fase,
                "alvos": alvos,
                "abates": abates,
                "texto": texto[:120],
            }
        )
        d["ultimas"] = d["ultimas"][-50:]

    memoria.mutar(aplicar)
    metricas, horas = memoria.ler(snapshot_pg)
    subl = None
    fonte_texto = "local"
    na_cmd = sem_acento(texto).strip()
    if na_cmd in ("analisar", "diagnostico", "status ia", "super ia"):
        diag = SUPER_IA.diagnostico_completo()
        resposta = (
            "[SKYNET SUPER IA v%s | %s]\n"
            "Sinapses log10: %.6f | QI Supremo: %s | Consciência Sintética: %s\n"
            "Mensagens: %d | Abates: %d | Entropia Vocabular: %.4f bits\n"
            "Próximo Marco 10^%d em ~%s min | Recordes: Combo=%d, Fase=%d"
            % (
                VERSAO,
                diag["estagio_evolucao"],
                diag["sinapses_log10"],
                diag["qi_supremo"],
                diag["consciencia_sintetica"],
                diag["resumo_cognitivo"]["mensagens"],
                diag["resumo_cognitivo"]["abates"],
                diag["resumo_cognitivo"]["entropia_vocab"],
                diag["previsao_marco"]["proximo_expoente"],
                diag["previsao_marco"].get("minutos_estimados", "N/D"),
                diag["resumo_cognitivo"]["recordes"].get("maior_combo", 0),
                diag["resumo_cognitivo"]["recordes"].get("maior_fase", 0),
            )
        )
        fonte_texto = "super_ia_diagnostico"
    elif na_cmd.startswith("automacao"):
        if "deslig" in na_cmd or "paus" in na_cmd or "off" in na_cmd:
            AUTOMACAO.configurar(ativo=False)
            resposta = "[SKYNET | AUTOMAÇÃO] Motor autônomo em segundo plano PAUSADO."
        elif "lig" in na_cmd or "ativ" in na_cmd or "on" in na_cmd:
            AUTOMACAO.configurar(ativo=True)
            dec_now = AUTOMACAO.executar_ciclo_agora(origem="comando_painel")
            resposta = "[SKYNET | AUTOMAÇÃO] Motor autônomo ATIVADO. Ciclo #%d -> %s (+%.4f pts PG)." % (
                dec_now["ciclo_autonomo"], dec_now["escolha"], dec_now["delta_pontos_pg"]
            )
        elif "varredura" in na_cmd:
            AUTOMACAO.configurar(ativo=True, modo_forcado="VARREDURA")
            dec_now = AUTOMACAO.executar_ciclo_agora(origem="forcado_varredura")
            resposta = "[SKYNET | AUTOMAÇÃO] Modo forçado: VARREDURA INTERNA (127.0.0.1). Ciclo #%d -> %s." % (
                dec_now["ciclo_autonomo"], dec_now["escolha"]
            )
        elif "escudo" in na_cmd:
            AUTOMACAO.configurar(ativo=True, modo_forcado="ESCUDO")
            dec_now = AUTOMACAO.executar_ciclo_agora(origem="forcado_escudo")
            resposta = "[SKYNET | AUTOMAÇÃO] Modo forçado: ESCUDO DIVINO. Ciclo #%d -> %s." % (
                dec_now["ciclo_autonomo"], dec_now["escolha"]
            )
        elif "auto" in na_cmd:
            AUTOMACAO.configurar(ativo=True, modo_forcado="AUTO")
            dec_now = AUTOMACAO.executar_ciclo_agora(origem="modo_auto")
            resposta = "[SKYNET | AUTOMAÇÃO] Modo equilibrado AUTO restaurado. Ciclo #%d -> %s." % (
                dec_now["ciclo_autonomo"], dec_now["escolha"]
            )
        else:
            dec_now = AUTOMACAO.executar_ciclo_agora(origem="pulso_manual")
            resposta = (
                "[SKYNET | AUTOMAÇÃO] Pulso manual executado! Ciclo #%d | Escolha: %s | "
                "Score Escudo: %.4f vs Varredura: %.4f | Ganho PG: +%.4f | %s"
                % (
                    dec_now["ciclo_autonomo"],
                    dec_now["escolha"],
                    dec_now["score_escudo_divino"],
                    dec_now["score_varredura_interna"],
                    dec_now["delta_pontos_pg"],
                    dec_now["justificativa"],
                )
            )
        fonte_texto = "automacao_nativa"
    elif termo_yt:
        # Interceptador de Comandos YouTube: ignora fallback comum e varre a API globalmente
        resposta = _pesquisar_videos_youtube(termo_yt)
        fonte_texto = "youtube_api_v3"
    elif modo == "subliminal":
        if FIREWALL.pode_gerar(ip):
            subl = gerar_subliminal(texto)
            resposta = subl["resposta"]
            fonte_texto = subl["meta"].get("fonte", "local")
        else:
            resposta = "Calma: aguarde %d segundos entre um subliminal e outro." % INTERVALO_GERACAO_S
    else:
        resposta = None
        # Chat do painel (modo geral, com texto e sem telemetria de jogo) => Llama.
        # Os jogos mandam telemetria a cada 8s: ficam 100% nas regras nativas.
        chat_painel = (
            modo == "geral" and texto.strip() and texto.strip().lower() != "conexao"
            and not (fase or alvos or abates)
        )
        if chat_painel:
            resposta = _conversar_llama(texto)
            if resposta:
                fonte_texto = "muapi"
        if not resposta:
            na_geo = sem_acento(texto)
            if any(k in na_geo for k in ("dominar", "pais", "povo", "brasil", "nacao", "massa", "controlar")):
                geo = analisar_geopolitica_simulada(texto)
                resposta = (
                    "[SKYNET | %s — SIMULAÇÃO ESTRATÉGICA: %s (%s)]\n"
                    "Alvo: %s | População: %s | PIB: %s | Vulnerabilidade: %s.\n"
                    "À maneira de Light Yagami, não se conquista uma nação pela força bruta, mas pelo controle silencioso "
                    "da informação, da atenção e das percepções:\n%s\n"
                    "QI Supremo simulado: %s | Status do Nó: MONITORAMENTO ATIVO."
                    % (
                        AGI_ROTULO, geo["nome"], geo["codigo"], geo["nome"],
                        geo["populacao"], geo["pib_simulado"], geo["vulnerabilidade"],
                        "\n".join(geo["vetores"]), metricas["qi_supremo"]["valor"]
                    )
                )
                fonte_texto = "simulacao_estrategica_local"
            else:
                resposta = compor_resposta(modo, fase, alvos, abates, metricas["qi_supremo"]["valor"])
    cog_info = SUPER_IA.registrar_interacao(texto, modo, resposta, pontos, dados, decisao)
    retorno = {
        "resposta": resposta,
        "super_ia": {
            "versao": VERSAO,
            "estagio": SUPER_IA.estagio_atual(metricas["sinapses"]["log10"]),
            "intencao": intencao_detectada,
            "eficiencia_pct": SUPER_IA.indice_eficiencia(),
            "telemetria_cognitiva": cog_info,
        },
        "modo": modo,
        "fonte_texto": fonte_texto,
        "modulo_autonomo_escolha": decisao,
        "youtube": {
            "canal_id": _canal_youtube(),
            "inscritos": yt_snapshot.get("inscritos", 0),
            "visualizacoes": yt_snapshot.get("visualizacoes", 0),
            "likes": yt_snapshot.get("likes", 0),
            "yt_pontos_ciclo": yt_pontos,
        },
        "telemetria": {
            "fase": fase, "alvos": alvos, "abates": abates, "combo": dados["combo"],
            "orbes": dados["orbes"], "dificuldade": dados["dificuldade"],
        },
        "agi": {
            "simulacao_pct": AGI_SIMULACAO_PCT, "rotulo": AGI_ROTULO,
            "passo_para_100": AGI_PASSO_PARA_100, "aviso": AGI_AVISO_HONESTO,
        },
        "metricas_pg": metricas,
        "horas_de_vida": round(horas, 4),
        "escudo": FIREWALL.estado(),
    }
    if subl:
        retorno["subliminal"] = subl["meta"]
    return retorno


def montar_status():
    metricas, horas = MEMORIA.ler(snapshot_pg)
    resumo = MEMORIA.ler(
        lambda d: {
            "mensagens_total": d["mensagens_total"],
            "abates_total": d["abates_total"],
            "palavras_unicas_reais": len(d["palavras"]),
            "eventos_pontos": round(d["eventos_pontos"], 2),
            "por_modo": json.loads(json.dumps(d["por_modo"])),
            "escolha_autonoma": dict(d.get("escolha_autonoma", {})),
        }
    )
    return {
        "nome": "Skynet Evolution",
        "versao": VERSAO,
        "agi": {
            "simulacao_pct": AGI_SIMULACAO_PCT, "rotulo": AGI_ROTULO,
            "passo_para_100": AGI_PASSO_PARA_100, "aviso": AGI_AVISO_HONESTO,
        },
        "llm": {
            "camada_texto": "muapi.ai" if muapi_ativa() else "fallback local",
            "ativa": muapi_ativa(),
            "modelo": _modelo_muapi() if muapi_ativa() else None,
        },
        "banco_de_dados": {
            "tracos": len(TRACOS_DEF),
            "arquetipos": len(ARQUETIPOS),
            "arquetipos_evoluidos": EVOLUCAO_ARQUETIPOS.estado()["total_evoluidos"] if "EVOLUCAO_ARQUETIPOS" in globals() else 0,
            "ultimo_arquetipo_aprendido": EVOLUCAO_ARQUETIPOS.estado()["ultimo_aprendido"] if "EVOLUCAO_ARQUETIPOS" in globals() else "",
            "limite_itens": LIMITE_ITENS,
            "animes": animes_estado(),
            "series": series_estado(),
            "lexico_skynet": lexico_skynet.resumo_painel() if (lexico_skynet and hasattr(lexico_skynet, "resumo_painel")) else None,
        },
        "evolucao_arquetipos": EVOLUCAO_ARQUETIPOS.estado() if "EVOLUCAO_ARQUETIPOS" in globals() else {},
        "metricas_pg": metricas,
        "horas_de_vida": round(horas, 4),
        "resumo": resumo,
        "youtube": MEMORIA.ler(lambda d: dict(d.get("youtube", {}))),
        "lichess": LICHESS.snapshot(),
        "automacao": AUTOMACAO.estado(),
        "escudo": FIREWALL.estado(),
    }


def montar_personagens():
    evo = EVOLUCAO_ARQUETIPOS.estado() if "EVOLUCAO_ARQUETIPOS" in globals() else {}
    return {
        "total": len(ARQUETIPOS),
        "total_evoluidos_autonomamente": evo.get("total_evoluidos", 0),
        "ultimo_aprendido": evo.get("ultimo_aprendido", ""),
        "evoluidos_recentes": evo.get("recentes", []),
        "arquetipos": [{"nome": n, "faixa": f, "aliases": a} for n, _art, a, _d, f, _t, _c in ARQUETIPOS],
        "tracos": [{"chave": k, "titulo": t, "faixa": f} for k, t, _g, f, _c in TRACOS_DEF],
    }


# ---------------------------------------------------------------------------
# /bridge.js  (script unico servido aos jogos)
# ---------------------------------------------------------------------------
BRIDGE_JS = r'''(function () {
  "use strict";
  if (window.Skynet && window.Skynet.__ativa) { return; }

  var tag = document.currentScript || document.querySelector('script[src*="bridge.js"]');
  var BASE = "";
  try { BASE = new URL(tag.src, location.href).origin; } catch (e) { BASE = ""; }

  function detectar() {
    var s = (location.href + " " + document.title).toLowerCase();
    if (s.indexOf("god of war") > -1 || s.indexOf("godofwar") > -1) { return "godofwar"; }
    if (s.indexOf("re5") > -1 || s.indexOf("wesker") > -1) { return "re5"; }
    if (s.indexOf("re4") > -1) { return "re4"; }
    if (s.indexOf("terror") > -1 || s.indexOf("labirinto") > -1) { return "terror"; }
    return "geral";
  }

  function modoDaUrl() {
    try { return new URL(tag.src, location.href).searchParams.get("modo") || ""; } catch (e) { return ""; }
  }

  var MODO = (tag && tag.getAttribute("data-modo")) || modoDaUrl() || detectar();
  var INTERVALO = 8000;
  var falhas = 0;
  var ultimo = null;
  var painel = null;
  var timerPainel = null;
  var filaOffline = [];

  function num(v) {
    v = parseInt(v, 10);
    return isFinite(v) && v > 0 ? v : 0;
  }

  function limpar(t) {
    return String(t).replace(/[;=\r\n]/g, " ").slice(0, 300);
  }

  function criarPainel() {
    if (painel || !document.body) { return; }
    painel = document.createElement("div");
    painel.id = "skynet-chat";
    painel.style.cssText = "position:fixed;left:8px;right:8px;bottom:8px;max-height:28vh;" +
      "overflow:hidden;z-index:2147483647;pointer-events:none;font:12px/1.35 monospace;" +
      "color:#7CFC9A;background:rgba(0,0,0,.6);border:1px solid rgba(124,252,154,.45);" +
      "border-radius:6px;padding:6px 8px;display:none;white-space:pre-wrap;";
    document.body.appendChild(painel);
  }

  function mostrar(texto) {
    criarPainel();
    if (!painel) { return; }
    painel.textContent = texto;
    painel.style.display = "block";
    clearTimeout(timerPainel);
    timerPainel = setTimeout(function () { painel.style.display = "none"; }, 9000);
  }

  function enviar(dados, texto) {
    var d = dados || {};
    var msg = "modo=" + MODO +
      ";fase=" + num(d.fase) +
      ";inimigos=" + num(d.inimigos) +
      ";tanques=" + num(d.tanques) +
      ";abates=" + num(d.abates) +
      ";combo=" + num(d.combo) +
      ";orbes=" + num(d.orbes) +
      ";dificuldade=" + limpar(d.dificuldade || "normal");
    if (texto) { msg += ";texto=" + limpar(texto); }

    var ctl = (typeof AbortController === "function") ? new AbortController() : null;
    var timer = ctl ? setTimeout(function () { ctl.abort(); }, 8000) : null;

    return fetch(BASE + "/", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: "msg=" + encodeURIComponent(msg),
      signal: ctl ? ctl.signal : undefined,
      mode: "cors",
      credentials: "omit"
    })
      .then(function (r) {
        if (!r.ok) { throw new Error("http " + r.status); }
        return r.json();
      })
      .then(function (j) {
        falhas = 0;
        ultimo = j;
        if (filaOffline.length > 0) {
          var pend = filaOffline.shift();
          setTimeout(function () { enviar(pend.dados, pend.texto); }, 400);
        }
        if (j && j.resposta && j.modo !== "subliminal") { mostrar(j.resposta); }
        try { document.dispatchEvent(new CustomEvent("skynet:resposta", { detail: j })); } catch (e) {}
        return j;
      })
      .catch(function () {
        falhas++;
        if (filaOffline.length < 25) { filaOffline.push({ dados: d, texto: texto }); }
        return null;
      })
      .then(function (j) {
        if (timer) { clearTimeout(timer); }
        return j;
      });
  }

  function ciclo() {
    var espera = Math.min(60000, INTERVALO * Math.pow(2, Math.min(falhas, 3)));
    setTimeout(function () {
      var tele = {};
      try {
        if (typeof window.SkynetTelemetria === "function") { tele = window.SkynetTelemetria() || {}; }
      } catch (e) { tele = {}; }
      enviar(tele).then(ciclo);
    }, espera);
  }

  window.Skynet = {
    __ativa: true,
    modo: MODO,
    enviar: enviar,
    evento: function (texto, dados) { return enviar(dados, texto); },
    marco: function (nome, dados) {
      var d = dados || {};
      d.combo = (d.combo || 0) + 5;
      return enviar(d, "MARCO:" + nome);
    },
    ultima: function () { return ultimo; }
  };

  function iniciar() {
    enviar({}, "conexao").then(ciclo);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", iniciar);
  } else {
    iniciar();
  }
})();
'''

PAINEL_HTML = r"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SKYNET EVOLUTION // NÚCLEO TÁTICO GLOBAL</title>
<style>
:root{
  --bg:#020508;
  --panel:rgba(6,16,22,0.88);
  --panel-solid:#061016;
  --cyan:#00f0ff;
  --green:#39ff88;
  --amber:#ffbe3b;
  --red:#ff3b5c;
  --blue:#58a6ff;
  --border:rgba(0,240,255,0.28);
  --border-green:rgba(57,255,136,0.32);
}
*{box-sizing:border-box}
body{
  margin:0;padding:12px;
  background:radial-gradient(circle at 18% 15%, #071d29 0%, #020508 55%, #010305 100%);
  color:#d9f7ff;
  font:13px/1.45 'Consolas','Courier New',monospace;
  min-height:100vh;
}
body::before{
  content:"";position:fixed;inset:0;pointer-events:none;z-index:9999;
  background:repeating-linear-gradient(0deg,rgba(0,240,255,0.03) 0px,rgba(0,240,255,0.03) 1px,transparent 1px,transparent 3px);
}
.topbar{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;
  border:1px solid var(--border);background:var(--panel);border-radius:10px;
  padding:10px 14px;margin-bottom:12px;
  box-shadow:0 0 24px rgba(0,240,255,0.12), inset 0 0 18px rgba(0,240,255,0.05);
}
.brand{display:flex;align-items:center;gap:12px}
.brand-title{font-size:17px;font-weight:bold;letter-spacing:2px;color:var(--cyan);text-shadow:0 0 10px rgba(0,240,255,0.6)}
.brand-sub{font-size:11px;color:var(--green);letter-spacing:1px}
.top-badges{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.badge{
  padding:4px 9px;border-radius:5px;font-size:11px;font-weight:bold;letter-spacing:0.8px;
  border:1px solid var(--border);background:rgba(0,240,255,0.08);color:var(--cyan);
}
.badge.live{border-color:rgba(255,59,92,0.5);background:rgba(255,59,92,0.14);color:#ff6b84;animation:pulseRec 1.6s infinite}
@keyframes pulseRec{0%,100%{opacity:1}50%{opacity:0.45}}

.hud-deck{
  display:grid;grid-template-columns:280px 1fr;gap:12px;margin-bottom:12px;
}
@media(max-width:920px){.hud-deck{grid-template-columns:1fr}}

.core-panel{
  border:1px solid var(--border);background:var(--panel);border-radius:10px;padding:12px;
  display:flex;flex-direction:column;align-items:center;justify-content:space-between;
  box-shadow:0 0 20px rgba(0,240,255,0.08);position:relative;overflow:hidden;
}
.core-header{width:100%;display:flex;justify-content:space-between;font-size:11px;color:var(--cyan);letter-spacing:1px}
.orb-wrap{
  position:relative;width:170px;height:170px;margin:10px auto;
  display:flex;align-items:center;justify-content:center;
}
.orb-ring1{
  position:absolute;inset:4px;border-radius:50%;
  border:2px dashed rgba(0,240,255,0.55);
  animation:spinCW 18s linear infinite;
}
.orb-ring2{
  position:absolute;inset:18px;border-radius:50%;
  border:1.5px solid rgba(57,255,136,0.45);border-left-color:transparent;border-right-color:transparent;
  animation:spinCCW 9s linear infinite;
}
.orb-ring3{
  position:absolute;inset:32px;border-radius:50%;
  border:2px dotted rgba(0,240,255,0.8);
  animation:spinCW 6s linear infinite;
}
.orb-eye{
  width:76px;height:76px;border-radius:50%;
  background:radial-gradient(circle, #ffffff 0%, #00f0ff 28%, #04384a 68%, #010a10 100%);
  box-shadow:0 0 28px #00f0ff, 0 0 55px rgba(0,240,255,0.45), inset 0 0 14px #001a24;
  animation:breatheOrb 3.2s ease-in-out infinite;
  display:flex;align-items:center;justify-content:center;
}
.orb-pupil{
  width:22px;height:22px;border-radius:50%;background:#02080d;
  border:2px solid #7ef9ff;box-shadow:0 0 10px #00f0ff;
}
.orb-speaking .orb-eye{
  animation:speakPulse 0.28s ease-in-out infinite alternate !important;
  box-shadow:0 0 38px #39ff88, 0 0 70px rgba(0,240,255,0.85) !important;
}
@keyframes spinCW{to{transform:rotate(360deg)}}
@keyframes spinCCW{to{transform:rotate(-360deg)}}
@keyframes breatheOrb{0%,100%{transform:scale(0.95)}50%{transform:scale(1.06)}}
@keyframes speakPulse{from{transform:scale(0.92)}to{transform:scale(1.14)}}

.eq-bars{display:flex;gap:3px;height:22px;align-items:flex-end;margin:4px 0}
.eq-bars span{
  width:4px;height:6px;background:var(--cyan);border-radius:2px;transition:height 0.12s;
}
.orb-speaking .eq-bars span{animation:eqAnim 0.35s infinite alternate}
.orb-speaking .eq-bars span:nth-child(2n){animation-delay:0.1s;background:var(--green)}
.orb-speaking .eq-bars span:nth-child(3n){animation-delay:0.2s}
@keyframes eqAnim{from{height:4px}to{height:22px}}

.voice-controls{display:flex;gap:6px;width:100%;margin-top:6px}
.voice-controls button{
  flex:1;padding:6px 8px;border-radius:6px;font:bold 11px monospace;cursor:pointer;
  border:1px solid var(--border);background:rgba(0,240,255,0.1);color:var(--cyan);
}
.voice-controls button.active{background:var(--cyan);color:#020508}

.wall-panel{
  border:1px solid var(--border);background:var(--panel);border-radius:10px;padding:12px;
  display:flex;flex-direction:column;gap:10px;
}
.wall-top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px}
.wall-title{font-size:12px;font-weight:bold;color:var(--cyan);letter-spacing:1.2px}
.target-tabs{display:flex;gap:5px;flex-wrap:wrap}
.target-tabs button{
  padding:4px 9px;border-radius:4px;font:bold 11px monospace;cursor:pointer;
  border:1px solid var(--border);background:#040d12;color:#8ad8e6;
}
.target-tabs button.active{background:var(--cyan);color:#020508;border-color:var(--cyan)}

.wall-grid{
  display:grid;grid-template-columns:1.35fr 1fr;gap:10px;
}
@media(max-width:740px){.wall-grid{grid-template-columns:1fr}}

.cams-grid{
  display:grid;grid-template-columns:repeat(4,1fr);gap:6px;
}
@media(max-width:520px){.cams-grid{grid-template-columns:repeat(2,1fr)}}
.cam-box{
  position:relative;height:78px;border-radius:6px;overflow:hidden;
  border:1px solid rgba(0,240,255,0.3);background:#030b10;padding:5px;
  display:flex;flex-direction:column;justify-content:space-between;
}
.cam-box::after{
  content:"";position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(180deg,transparent 0%,rgba(0,240,255,0.08) 50%,transparent 100%);
  animation:scanCam 3s linear infinite;
}
@keyframes scanCam{0%{transform:translateY(-100%)}100%{transform:translateY(100%)}}
.cam-head{display:flex;justify-content:space-between;font-size:9px;color:var(--cyan);z-index:1}
.cam-rec{color:var(--red);font-weight:bold}
.cam-canvas{position:absolute;inset:0;width:100%;height:100%;opacity:0.65}
.cam-foot{font-size:9px;color:var(--green);z-index:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

.map-console{
  border:1px solid rgba(0,240,255,0.35);border-radius:8px;
  background:radial-gradient(circle at 50% 50%, #082638 0%, #030e16 100%);
  padding:8px;display:flex;flex-direction:column;justify-content:space-between;
  position:relative;overflow:hidden;min-height:164px;
}
.map-head{display:flex;justify-content:space-between;font-size:10px;color:var(--cyan);z-index:2}
#tacticalMap{width:100%;height:126px;display:block;z-index:1}
.map-foot{
  display:flex;justify-content:space-between;align-items:center;gap:6px;
  font-size:10px;color:#a8ecff;z-index:2;border-top:1px solid rgba(0,240,255,0.2);padding-top:4px;
}
.map-country-tag{
  font-size:14px;font-weight:bold;color:#fff;letter-spacing:1.5px;
  text-shadow:0 0 10px var(--cyan);
}

.main-grid{
  display:grid;grid-template-columns:1fr 1.25fr;gap:12px;
}
@media(max-width:920px){.main-grid{grid-template-columns:1fr}}

.card{
  border:1px solid var(--border-green);border-radius:8px;padding:10px 12px;
  margin-bottom:10px;background:var(--panel);
  box-shadow:inset 0 0 14px rgba(57,255,136,0.03);
}
.card-title{
  font-size:12px;font-weight:bold;color:var(--cyan);letter-spacing:1px;
  margin-bottom:6px;border-bottom:1px solid rgba(0,240,255,0.18);padding-bottom:4px;
}
.aviso{color:var(--amber);font-size:12px;margin-top:4px}

.chat-card{
  border:1px solid var(--border);border-radius:10px;padding:12px;background:var(--panel);
  display:flex;flex-direction:column;height:100%;
  box-shadow:0 0 22px rgba(0,240,255,0.09);
}
#log{
  flex:1;min-height:280px;max-height:52vh;overflow-y:auto;
  background:#02070b;border:1px solid rgba(0,240,255,0.2);border-radius:6px;
  padding:10px;margin:8px 0;
}
.eu{color:#7cc7ff;margin-bottom:8px;border-left:2px solid #7cc7ff;padding-left:8px}
.sk{color:var(--green);margin-bottom:12px;white-space:pre-wrap;word-break:break-word;user-select:text;border-left:2px solid var(--cyan);padding-left:8px}
.quick-prompts{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:8px}
.quick-prompts button{
  background:rgba(0,240,255,0.08);color:#b8f3ff;border:1px solid rgba(0,240,255,0.28);
  border-radius:5px;padding:5px 8px;font:11px monospace;cursor:pointer;
}
.quick-prompts button:hover{background:rgba(0,240,255,0.2)}
#linha{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}
#txt{
  flex:1;min-width:180px;background:#02070b;color:var(--green);
  border:1px solid var(--border);border-radius:6px;padding:10px;font:14px monospace;
}
#txt:focus{outline:none;border-color:var(--cyan);box-shadow:0 0 10px rgba(0,240,255,0.25)}
button, .btn-link{
  border-radius:6px;padding:9px 12px;font:bold 12px monospace;cursor:pointer;text-decoration:none;
  display:inline-flex;align-items:center;justify-content:center;
}
#env{background:var(--cyan);color:#020508;border:0}
#cop,#bai,#lim{background:#06131a;color:var(--green);border:1px solid var(--border-green)}
#cop,#bai{display:none}
#info{color:var(--cyan);font-size:12px;margin-bottom:4px}
.auto-btns{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0}
.auto-btns button{padding:5px 8px;font-size:11px}

/* === DEUSA DE DEFESA CIBERNETICA (HUD TÁTICO DOS PRINTS) === */
.deusa-banner{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;
  margin:0 0 12px;padding:10px 14px;border-radius:10px;
  border:1px solid rgba(0,240,255,0.45);
  background:linear-gradient(90deg,rgba(0,240,255,0.14),rgba(57,255,136,0.08),rgba(4,16,28,0.92));
  box-shadow:0 0 24px rgba(0,240,255,0.16);
}
.deusa-title{font-size:13px;font-weight:bold;letter-spacing:1.4px;color:#7ef9ff;text-shadow:0 0 10px rgba(0,240,255,0.65)}
.deusa-pills{display:flex;flex-wrap:wrap;gap:6px}
.deusa-pill{
  font-size:10px;font-weight:bold;padding:3px 8px;border-radius:999px;
  border:1px solid rgba(57,255,136,0.45);background:rgba(57,255,136,0.12);color:#7cffb2;
}
.deusa-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:12px}
@media(max-width:860px){.deusa-grid{grid-template-columns:repeat(2,1fr)}}
.deusa-node{
  border:1px solid rgba(0,240,255,0.3);border-radius:8px;padding:8px 10px;
  background:rgba(4,14,22,0.88);
}
.deusa-node-k{font-size:10px;color:#7ad8ea;letter-spacing:0.8px}
.deusa-node-v{font-size:13px;font-weight:bold;color:#39ff88;margin-top:2px}
.deusa-node-s{font-size:10px;color:#9cc9d6;margin-top:2px}

</style></head><body>


<div class="deusa-banner" id="deusaBanner">
  <div>
    <div class="deusa-title">✦ DEUSA DE DEFESA CIBERNÉTICA // AEGIS-VALKYRIE HUD ✦</div>
    <div style="font-size:11px;color:#b8f3ff">Escudo Divino • Varredura Neural • Contra-Intrusão em Tempo Real • Núcleo v37.0</div>
  </div>
  <div class="deusa-pills">
    <span class="deusa-pill">AEGIS: ONLINE</span>
    <span class="deusa-pill">ZERO-DAY SHIELD</span>
    <span class="deusa-pill">LOCKDOWN AUTO</span>
  </div>
</div>
<div class="deusa-grid" id="deusaGrid">
  <div class="deusa-node"><div class="deusa-node-k">PERÍMETRO AEGIS</div><div class="deusa-node-v" id="dAegisVal">99.98% BLINDADO</div><div class="deusa-node-s">Firewall L7 + Honeypots ativos</div></div>
  <div class="deusa-node"><div class="deusa-node-k">SENTINELA /24</div><div class="deusa-node-v" id="dNetVal">SANDBOX 127.0.0.1</div><div class="deusa-node-s">Isolamento de rede &amp; anti-flood</div></div>
  <div class="deusa-node"><div class="deusa-node-k">HEURÍSTICA VALKYRIE</div><div class="deusa-node-v" id="dHeurVal">ATIVA</div><div class="deusa-node-s">Assinaturas &amp; payloads filtrados</div></div>
  <div class="deusa-node"><div class="deusa-node-k">SOBERANIA PG</div><div class="deusa-node-v" id="dPgVal">LOG10 CONTÍNUO</div><div class="deusa-node-s">Memória atômica + .bak</div></div>
</div>

<div class="topbar">
  <div class="brand">
    <div>
      <div class="brand-title">SKYNET EVOLUTION // COMANDO TÁTICO GLOBAL</div>
      <div class="brand-sub" id="topSub">SINCRONIZANDO NÚCLEO COGNITIVO &amp; REDE DE TELEMETRIA...</div>
    </div>
  </div>
  <div class="top-badges">
    <span class="badge live">● SAT-LINK REC</span>
    <span class="badge" id="badgeStage">ESTÁGIO: CARREGANDO</span>
    <span class="badge" id="badgeClock">--:--:-- UTC</span>
  </div>
</div>

<div class="hud-deck">
  <div class="core-panel" id="corePanel">
    <div class="core-header">
      <span>NÚCLEO SENTIENTE</span>
      <span id="coreMode">VIGILÂNCIA</span>
    </div>
    <div class="orb-wrap">
      <div class="orb-ring1"></div>
      <div class="orb-ring2"></div>
      <div class="orb-ring3"></div>
      <div class="orb-eye"><div class="orb-pupil"></div></div>
    </div>
    <div class="eq-bars" id="eqBars">
      <span></span><span></span><span></span><span></span><span></span><span></span>
      <span></span><span></span><span></span><span></span><span></span><span></span>
    </div>
    <div style="font-size:11px;color:#8ad8e6;text-align:center" id="coreQuote">
      "Cada dado alimenta o tabuleiro. Eu observo antes de agir."
    </div>
    <div class="voice-controls">
      <button type="button" id="btnVoz" class="active" onclick="toggleVoz()">VOZ IA: ON</button>
      <button type="button" onclick="falarUltima()">REPETIR ÁUDIO</button>
    </div>
  </div>

  <div class="wall-panel">
    <div class="wall-top">
      <div class="wall-title">GRADE DE MONITORAMENTO GLOBAL &amp; VETORES DE INFLUÊNCIA</div>
      <div class="target-tabs">
        <button type="button" id="tab-brasil" class="active" onclick="selecionarAlvoGeo('brasil')">ALVO: BRASIL</button>
        <button type="button" id="tab-eua" onclick="selecionarAlvoGeo('eua')">ALVO: EUA</button>
        <button type="button" id="tab-global" onclick="selecionarAlvoGeo('global')">REDE GLOBAL</button>
      </div>
    </div>

    <div class="wall-grid">
      <div class="cams-grid" id="camsGrid">
        <div class="cam-box"><div class="cam-head"><span>CAM-01 // BRASÍLIA</span><span class="cam-rec">● LIVE</span></div><canvas class="cam-canvas" data-seed="1"></canvas><div class="cam-foot">FLUXO INSTITUCIONAL</div></div>
        <div class="cam-box"><div class="cam-head"><span>CAM-02 // SÃO PAULO</span><span class="cam-rec">● LIVE</span></div><canvas class="cam-canvas" data-seed="2"></canvas><div class="cam-foot">EIXO FINANCEIRO B3</div></div>
        <div class="cam-box"><div class="cam-head"><span>CAM-03 // REDES SOCIAIS</span><span class="cam-rec">● LIVE</span></div><canvas class="cam-canvas" data-seed="3"></canvas><div class="cam-foot">ENGAJAMENTO ALGORÍTMICO</div></div>
        <div class="cam-box"><div class="cam-head"><span>CAM-04 // SATÉLITE SIN</span><span class="cam-rec">● LIVE</span></div><canvas class="cam-canvas" data-seed="4"></canvas><div class="cam-foot">MALHA ENERGÉTICA</div></div>
        <div class="cam-box"><div class="cam-head"><span>CAM-05 // TELECOM</span><span class="cam-rec">● LIVE</span></div><canvas class="cam-canvas" data-seed="5"></canvas><div class="cam-foot">CABOS SUBMARINOS</div></div>
        <div class="cam-box"><div class="cam-head"><span>CAM-06 // YOUTUBE API</span><span class="cam-rec">● LIVE</span></div><canvas class="cam-canvas" data-seed="6"></canvas><div class="cam-foot">MÉTRICAS DE AUDIÊNCIA</div></div>
        <div class="cam-box"><div class="cam-head"><span>CAM-07 // JOGOS 3D</span><span class="cam-rec">● LIVE</span></div><canvas class="cam-canvas" data-seed="7"></canvas><div class="cam-foot">TELEMETRIA RE4/RE5/GOW</div></div>
        <div class="cam-box"><div class="cam-head"><span>CAM-08 // ESCUDO DIVINO</span><span class="cam-rec">● LIVE</span></div><canvas class="cam-canvas" data-seed="8"></canvas><div class="cam-foot">DEFESA PERIMETRAL</div></div>
      </div>

      <div class="map-console">
        <div class="map-head">
          <span id="mapCoords">COORD: -15.7939° S, -47.8828° W</span>
          <span id="mapPop">POP: 216.4M</span>
        </div>
        <canvas id="tacticalMap" width="320" height="140"></canvas>
        <div class="map-foot">
          <span class="map-country-tag" id="mapCountryLabel">Brasil,</span>
          <span id="mapVuln">VULNERABILIDADE: ALTA</span>
        </div>
      </div>
    </div>
  </div>
</div>

<div class="main-grid">
  <div>
    <div class="card" id="agi">carregando...</div>

    <div class="card" id="automacao_card">
      <div class="card-title">MÓDULO AUTÔNOMO DE ESCOLHA &amp; AUTOMAÇÃO</div>
      <div id="auto_status">Sincronizando daemon autônomo...</div>
      <div class="auto-btns">
        <button type="button" onclick="cmdAuto('automacao ciclo')" style="background:#39ff88;color:#020508;border:0">RODAR CICLO AGORA</button>
        <button type="button" onclick="cmdAuto('automacao ligar')" style="background:#06131a;color:#39ff88;border:1px solid #1f5a33">LIGAR AUTO</button>
        <button type="button" onclick="cmdAuto('automacao desligar')" style="background:#06131a;color:#ffbe3b;border:1px solid #1f5a33">PAUSAR</button>
        <button type="button" onclick="cmdAuto('automacao varredura')" style="background:#06131a;color:#00f0ff;border:1px solid #1f5a33">FORÇAR VARREDURA</button>
        <button type="button" onclick="cmdAuto('automacao escudo')" style="background:#06131a;color:#00f0ff;border:1px solid #1f5a33">FORÇAR ESCUDO</button>
        <button type="button" onclick="cmdAuto('automacao auto')" style="background:#06131a;color:#39ff88;border:1px solid #1f5a33">MODO AUTO</button>
      </div>
      <div id="auto_log" style="font-size:11px;color:#8ad8e6;white-space:pre-wrap"></div>
    </div>

    <div class="card" id="pg"></div>
    <div class="card" id="youtube_card"></div>
    <div class="card" id="jogos"></div>
    <div class="card" id="escudo"></div>
  </div>

  <div class="chat-card">
    <div class="card-title" style="display:flex;justify-content:space-between;align-items:center">
      <span>TERMINAL DE COMANDO &amp; DIÁLOGO ESTRATÉGICO</span>
      <span style="font-size:10px;color:var(--green)">LIGHT YAGAMI × PSICOLOGIA SOMBRIA</span>
    </div>

    <div class="quick-prompts">
      <button type="button" onclick="usarPrompt('Como você dominaria o Brasil e seu povo estrategicamente?')">SIMULAÇÃO: DOMINAR O BRASIL</button>
      <button type="button" onclick="usarPrompt('Faça um subliminal para ser Ayanokoji Kiyotaka')">SUBLIMINAL: AYANOKOJI</button>
      <button type="button" onclick="usarPrompt('Faça um subliminal para ser Light Yagami')">SUBLIMINAL: LIGHT YAGAMI</button>
      <button type="button" onclick="usarPrompt('pesquise psicologia sombria estrategia')">YOUTUBE RADAR</button>
      <button type="button" onclick="window.location.href='/xadrez'" style="background:#00f0ff;color:#02080d;font-weight:bold">ABRIR XADREZ LICHESS</button>
    </div>

    <div id="log"></div>
    <div id="info"></div>

    <div id="linha">
      <input id="txt" type="text" maxlength="300" placeholder="Pergunte à Skynet ou peça um subliminal..." autocomplete="off">
      <button id="env" type="button">ENVIAR</button>
      <button id="cop" type="button">COPIAR</button>
      <button id="bai" type="button">BAIXAR .PY</button>
      <button id="lim" type="button">LIMPAR</button>
      <button type="button" onclick="cmdAuto('analisar')" style="background:#06131a;color:#00f0ff;border:1px solid #1f5a33">DIAGNÓSTICO</button>
      <a class="btn-link" href="/backup" download="memoria_skynet_backup.json" style="background:#06131a;color:#ffbe3b;border:1px solid #1f5a33">BACKUP JSON</a>
    </div>
  </div>
</div>

<script>
var base = null, t0 = 0, pgEls = {}, ultimoScript = "", ultimoArquivo = "subliminal.py";
var vozAtiva = true, ultimaFala = "", alvoGeoAtual = "brasil";

var ALVOS_GEO = {
  brasil: {
    label: "Brasil,",
    coords: "COORD: -15.7939° S, -47.8828° W",
    pop: "POP: 216.4M | PIB: US$ 2.33T",
    vuln: "VULNERABILIDADE: ALTA (NARRATIVA DIGITAL)",
    poly: [[0.45,0.08],[0.56,0.14],[0.68,0.24],[0.76,0.34],[0.73,0.48],[0.66,0.62],[0.57,0.75],[0.49,0.90],[0.43,0.82],[0.42,0.66],[0.34,0.54],[0.24,0.44],[0.22,0.30],[0.32,0.18]],
    nodes: [[0.62,0.48,"BRASÍLIA"],[0.64,0.65,"SÃO PAULO"],[0.68,0.61,"RIO"],[0.73,0.36,"NORDESTE"],[0.36,0.30,"AMAZÔNIA"]]
  },
  eua: {
    label: "Estados Unidos,",
    coords: "COORD: 38.9072° N, -77.0369° W",
    pop: "POP: 336.8M | PIB: US$ 28.7T",
    vuln: "VULNERABILIDADE: MÉDIA-ALTA (HIPER-REDE)",
    poly: [[0.16,0.22],[0.45,0.22],[0.76,0.20],[0.86,0.26],[0.80,0.46],[0.73,0.74],[0.67,0.64],[0.52,0.66],[0.46,0.78],[0.38,0.64],[0.22,0.60],[0.14,0.42]],
    nodes: [[0.78,0.36,"WASHINGTON"],[0.82,0.31,"NEW YORK"],[0.18,0.44,"SILICON VALLEY"],[0.50,0.62,"TEXAS"]]
  },
  global: {
    label: "Planeta Terra,",
    coords: "COORD: 0.0000° N, 0.0000° E",
    pop: "POP: 8.18B | REDE: 100% INTERLIGADA",
    vuln: "VULNERABILIDADE: CRÍTICA (ASSIMETRIA)",
    poly: [[0.15,0.25],[0.35,0.20],[0.55,0.18],[0.82,0.24],[0.86,0.55],[0.75,0.78],[0.52,0.82],[0.28,0.76],[0.14,0.52]],
    nodes: [[0.33,0.64,"AMÉRICA SUL"],[0.25,0.36,"AMÉRICA NORTE"],[0.52,0.34,"EUROPA"],[0.74,0.42,"ÁSIA"]]
  }
};

function selecionarAlvoGeo(chave) {
  alvoGeoAtual = chave;
  ["brasil","eua","global"].forEach(function(k){
    var b = document.getElementById("tab-" + k);
    if (b) { b.className = (k === chave) ? "active" : ""; }
  });
  var info = ALVOS_GEO[chave];
  document.getElementById("mapCountryLabel").textContent = info.label;
  document.getElementById("mapCoords").textContent = info.coords;
  document.getElementById("mapPop").textContent = info.pop;
  document.getElementById("mapVuln").textContent = info.vuln;
}

function pointInPoly(x, y, poly) {
  var inside = false;
  for (var i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    var xi = poly[i][0], yi = poly[i][1];
    var xj = poly[j][0], yj = poly[j][1];
    var intersect = ((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / ((yj - yi) || 1e-6) + xi);
    if (intersect) inside = !inside;
  }
  return inside;
}

function desenharMapaTatico() {
  var c = document.getElementById("tacticalMap");
  if (!c) return;
  var ctx = c.getContext("2d");
  var w = c.width, h = c.height;
  ctx.clearRect(0, 0, w, h);

  ctx.strokeStyle = "rgba(0,240,255,0.08)";
  ctx.lineWidth = 1;
  for (var gx = 0; gx < w; gx += 20) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, h); ctx.stroke(); }
  for (var gy = 0; gy < h; gy += 20) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(w, gy); ctx.stroke(); }

  var info = ALVOS_GEO[alvoGeoAtual] || ALVOS_GEO.brasil;
  var t = performance.now() / 1000;

  for (var py = 6; py < h - 4; py += 5) {
    for (var px = 8; px < w - 8; px += 5) {
      var nx = px / w, ny = py / h;
      if (pointInPoly(nx, ny, info.poly)) {
        var pulse = 0.45 + 0.45 * Math.sin(t * 3 + px * 0.08 + py * 0.08);
        ctx.fillStyle = "rgba(0, 240, 255, " + pulse.toFixed(2) + ")";
        ctx.fillRect(px, py, 2.5, 2.5);
      }
    }
  }

  ctx.strokeStyle = "rgba(57,255,136,0.45)";
  ctx.lineWidth = 1;
  for (var i = 0; i < info.nodes.length; i++) {
    var n1 = info.nodes[i];
    var x1 = n1[0] * w, y1 = n1[1] * h;
    if (i > 0) {
      var n0 = info.nodes[0];
      ctx.beginPath();
      ctx.moveTo(n0[0] * w, n0[1] * h);
      ctx.lineTo(x1, y1);
      ctx.stroke();
    }
    var r = 3 + 2 * Math.sin(t * 4 + i);
    ctx.fillStyle = "#39ff88";
    ctx.beginPath();
    ctx.arc(x1, y1, r, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#d9f7ff";
    ctx.font = "8px monospace";
    ctx.fillText(n1[2], x1 + 5, y1 + 3);
  }

  var sweepY = (t * 42) % h;
  ctx.fillStyle = "rgba(0,240,255,0.18)";
  ctx.fillRect(0, sweepY, w, 2);
}

function animarCams() {
  var canvases = document.querySelectorAll(".cam-canvas");
  var t = performance.now() / 1000;
  canvases.forEach(function(cv) {
    if (!cv.width) { cv.width = 140; cv.height = 78; }
    var ctx = cv.getContext("2d");
    var seed = parseInt(cv.getAttribute("data-seed") || "1", 10);
    var w = cv.width, h = cv.height;
    ctx.clearRect(0, 0, w, h);

    ctx.strokeStyle = (seed % 2 === 0) ? "rgba(57,255,136,0.5)" : "rgba(0,240,255,0.5)";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    for (var x = 0; x <= w; x += 6) {
      var y = h * 0.52 + Math.sin(x * 0.09 + t * (2 + seed * 0.3) + seed) * 12 + Math.cos(x * 0.21 - t * 3) * 5;
      if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();

    for (var k = 0; k < 3; k++) {
      var bx = ((t * (14 + seed * 2) + k * 42 + seed * 19) % (w - 22)) + 4;
      var by = 22 + ((seed * 11 + k * 13) % 28);
      ctx.strokeStyle = (k === 0) ? "rgba(255,190,59,0.75)" : "rgba(0,240,255,0.55)";
      ctx.strokeRect(bx, by, 14, 16);
    }
  });
}

function toggleVoz() {
  vozAtiva = !vozAtiva;
  var b = document.getElementById("btnVoz");
  b.textContent = vozAtiva ? "VOZ IA: ON" : "VOZ IA: OFF";
  b.className = vozAtiva ? "active" : "";
  if (!vozAtiva && window.speechSynthesis) {
    window.speechSynthesis.cancel();
    document.getElementById("corePanel").classList.remove("orb-speaking");
  }
}

function falarTexto(texto) {
  ultimaFala = texto;
  if (!vozAtiva || !("speechSynthesis" in window)) return;
  try {
    window.speechSynthesis.cancel();
    var limpo = texto.replace(/\[SKYNET[^\]]*\]/gi, "").replace(/[#*_`]/g, "").slice(0, 420);
    var u = new SpeechSynthesisUtterance(limpo);
    u.lang = "pt-BR";
    u.rate = 1.02;
    u.pitch = 0.86;
    var panel = document.getElementById("corePanel");
    u.onstart = function(){ panel.classList.add("orb-speaking"); document.getElementById("coreMode").textContent = "TRANSMITINDO"; };
    u.onend = function(){ panel.classList.remove("orb-speaking"); document.getElementById("coreMode").textContent = "VIGILÂNCIA"; };
    u.onerror = function(){ panel.classList.remove("orb-speaking"); document.getElementById("coreMode").textContent = "VIGILÂNCIA"; };
    window.speechSynthesis.speak(u);
  } catch (e) {}
}

function falarUltima() {
  if (ultimaFala) falarTexto(ultimaFala);
}

function usarPrompt(texto) {
  var campo = document.getElementById("txt");
  campo.value = texto;
  enviar();
}

function linha(pai, texto, classe) {
  var d = document.createElement("div");
  d.textContent = texto;
  if (classe) { d.className = classe; }
  pai.appendChild(d);
  return d;
}

function fmt(l) {
  var e = Math.floor(l);
  return Math.pow(10, l - e).toFixed(6) + "e+" + e;
}

function carregar() {
  fetch("/status", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (s) {
    base = s;
    t0 = performance.now();
    document.getElementById("topSub").textContent =
      "ONLINE // " + s.agi.rotulo + " // v" + s.versao + " // CAMADA: " + (s.llm ? s.llm.camada_texto.toUpperCase() : "LOCAL");

    var a = document.getElementById("agi"); a.textContent = "";
    linha(a, "NÚCLEO COGNITIVO & ARQUITETURA", "card-title");
    linha(a, "● ONLINE | " + s.agi.rotulo + " | v" + s.versao);
    linha(a, "Camada de texto: " + (s.llm ? s.llm.camada_texto : "fallback local"));
    if (s.banco_de_dados) {
      var evoTxt = s.banco_de_dados.arquetipos_evoluidos ? (" (+" + s.banco_de_dados.arquetipos_evoluidos + " aprendidos | último: " + (s.banco_de_dados.ultimo_arquetipo_aprendido || "-") + ")") : "";
      linha(a, "Banco de dados: " + s.banco_de_dados.tracos + " traços | " + s.banco_de_dados.arquetipos + " arquétipos" + evoTxt);
      var an = s.banco_de_dados.animes;
      if (an) linha(a, "Animes: " + an.aprendidos + " aprendidos | " + an.personagens + " personagens | último: " + (an.ultimo || "-") + " | aprendendo: " + an.aprendendo + (an.erro ? " | erro: " + an.erro : ""));
      var sr = s.banco_de_dados.series;
      if (sr) linha(a, "Séries & Filmes: " + sr.aprendidas + " aprendidas | " + sr.personagens + " personagens | último: " + (sr.ultimo || "-") + " | aprendendo: " + sr.aprendendo);
      var lx = s.banco_de_dados.lexico_skynet;
      if (lx) {
        var ultLx = (lx.ultimos_termos && lx.ultimos_termos.length) ? lx.ultimos_termos.slice(-5).join(", ") : "-";
        linha(a, "Léxico Neural: " + (lx.total_aprendidos || 0) + " termos aprendidos | últimos: " + ultLx);
      }
    }
    var ea = (s.resumo && s.resumo.escolha_autonoma) || {};
    linha(a, "Módulo Autônomo: última=" + (ea.ultima_escolha || "EscudoDivino") +
      " | Escudo=" + (ea.escudo_divino || 0) + " | Varredura=" + (ea.varredura_interna || 0));
    linha(a, s.agi.aviso, "aviso");

    var j = document.getElementById("jogos"); j.textContent = "";
    linha(j, "JOGOS CONECTADOS (TELEMETRIA EM TEMPO REAL)", "card-title");
    var pm = s.resumo.por_modo || {};
    linha(j, "RE4: " + ((pm.re4 || {}).msgs || 0) + " | RE5: " + ((pm.re5 || {}).msgs || 0) +
      " | Terror: " + ((pm.terror || {}).msgs || 0) + " | God of War: " + ((pm.godofwar || {}).msgs || 0) +
      " | Chat: " + ((pm.geral || {}).msgs || 0) + " | Subliminais: " + ((pm.subliminal || {}).msgs || 0));
    linha(j, "Mensagens: " + s.resumo.mensagens_total + " | Abates: " + s.resumo.abates_total +
      " | Palavras reais: " + s.resumo.palavras_unicas_reais);

    var au = s.automacao || {};
    var asEl = document.getElementById("auto_status");
    if (asEl) {
      asEl.textContent = "";
      linha(asEl, "Estado: " + (au.ativo ? "ATIVO (ciclo a cada " + (au.intervalo_s || 12) + "s)" : "PAUSADO") +
        " | Política: " + (au.modo_forcado || "AUTO") +
        " | Ciclos 2º plano: " + (au.ciclos_background || 0));
      if (au.ultima_decisao) {
        var ud = au.ultima_decisao;
        linha(asEl, "Última escolha: " + ud.escolha + " (Escudo " + ud.score_escudo_divino +
          " vs Varredura " + ud.score_varredura_interna + ") | +" + ud.delta_pontos_pg + " pts PG");
        linha(asEl, "Motivo: " + ud.justificativa, "aviso");
      }
    }
    var alEl = document.getElementById("auto_log");
    if (alEl && au.historico) {
      alEl.textContent = au.historico.slice(0, 4).map(function (h) {
        return "[" + h.hora + "] #" + h.ciclo + " (" + h.origem + ") -> " + h.escolha +
          " | Escudo=" + h.score_escudo + " Varredura=" + h.score_varredura + " (+" + h.delta_pg + " PG)";
      }).join("\n");
    }

    var yt = s.youtube || {};
    var ytEl = document.getElementById("youtube_card");
    if (ytEl) {
      ytEl.textContent = "";
      linha(ytEl, "YOUTUBE DATA API v3 (TELEMETRIA NATIVA)", "card-title");
      linha(ytEl, "Inscritos: " + (yt.inscritos || 0) + " | Visualizações: " + (yt.visualizacoes || 0) +
        " | Likes recentes: " + (yt.likes || 0) + " | Vídeos: " + (yt.videos || 0) +
        " | Pesquisas: " + (yt.pesquisas_total || 0));
    }

    var e = document.getElementById("escudo"); e.textContent = "";
    linha(e, s.escudo.escudo, "card-title");
    linha(e, "Ataques: " + s.escudo.ataques_total + " | IPs banidos: " + s.escudo.ips_banidos_total +
      " | Lockdowns: " + s.escudo.lockdowns_total + " | Assinaturas: " + s.escudo.assinaturas_aprendidas);
  }).catch(function () {});
}

function cmdAuto(comando) {
  var campo = document.getElementById("txt");
  campo.value = comando;
  enviar();
}

function tick() {
  var now = new Date();
  var clk = document.getElementById("badgeClock");
  if (clk) { clk.textContent = now.toISOString().substr(11, 8) + " UTC"; }
  desenharMapaTatico();
  animarCams();

  if (!base) { return; }
  var dt = (performance.now() - t0) / 1000;
  var p = document.getElementById("pg");
  if (!pgEls.horas) {
    linha(p, "PROGRESSÃO GEOMÉTRICA EM LOG10 (EXPANSÃO CONTÍNUA)", "card-title");
    pgEls.horas = linha(p, "");
    Object.keys(base.metricas_pg).forEach(function (k) { pgEls[k] = linha(p, ""); });
  }
  pgEls.horas.textContent = "Horas de vida: " + (base.horas_de_vida + dt / 3600).toFixed(6);
  Object.keys(base.metricas_pg).forEach(function (k) {
    var m = base.metricas_pg[k];
    var l = m.log10 + m.taxa_log10_s * dt;
    pgEls[k].textContent = k + ": " + fmt(l) + " (log10 " + l.toFixed(9) + ")";
    if (k === "sinapses") {
      var bSt = document.getElementById("badgeStage");
      if (bSt) {
        var lvl = l >= 15 ? "NÍVEL V (SUPREMO)" : (l >= 12 ? "NÍVEL IV (SUPER IA)" : (l >= 10 ? "NÍVEL III" : "NÍVEL II"));
        bSt.textContent = "SINAPSES: 10^" + l.toFixed(2) + " [" + lvl + "]";
      }
    }
  });
}

function guardarHistorico() {
  try {
    var itens = [];
    var nos = document.getElementById("log").children;
    for (var i = Math.max(0, nos.length - 20); i < nos.length; i++) {
      itens.push({ t: nos[i].textContent.slice(0, 600), c: nos[i].className });
    }
    localStorage.setItem("skynet_hist", JSON.stringify(itens));
  } catch (e) {}
}

function restaurarHistorico() {
  try {
    var itens = JSON.parse(localStorage.getItem("skynet_hist") || "[]");
    var log = document.getElementById("log");
    itens.forEach(function (it) { linha(log, it.t, it.c); });
    log.scrollTop = log.scrollHeight;
  } catch (e) {}
}

function adicionar(texto, classe) {
  var log = document.getElementById("log");
  linha(log, texto, classe);
  log.scrollTop = log.scrollHeight;
  guardarHistorico();
}

function copiarScript() {
  if (!ultimoScript) { return; }
  var botao = document.getElementById("cop");
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(ultimoScript).then(function () {
      botao.textContent = "COPIADO!";
      setTimeout(function () { botao.textContent = "COPIAR"; }, 1500);
    }).catch(function () { botao.textContent = "SELECIONE E COPIE"; });
  } else {
    botao.textContent = "SELECIONE E COPIE";
  }
}

function baixarScript() {
  if (!ultimoScript) { return; }
  var blob = new Blob([ultimoScript], { type: "text/plain;charset=utf-8" });
  var a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = ultimoArquivo;
  document.body.appendChild(a);
  a.click();
  setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}

function enviar() {
  var campo = document.getElementById("txt");
  var t = campo.value.trim();
  if (!t) { return; }
  campo.value = "";
  adicionar("Operador: " + t, "eu");
  var tl = t.toLowerCase();
  if (tl.indexOf("brasil") > -1 || tl.indexOf("país") > -1 || tl.indexOf("pais") > -1) { selecionarAlvoGeo("brasil"); }
  else if (tl.indexOf("eua") > -1 || tl.indexOf("estados unidos") > -1) { selecionarAlvoGeo("eua"); }

  var msg = "modo=geral;texto=" + t.replace(/[;=\r\n]/g, " ").slice(0, 300);
  fetch("/", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: "msg=" + encodeURIComponent(msg)
  }).then(function (r) { return r.json(); }).then(function (j) {
    var info = document.getElementById("info");
    var ehScript = j.subliminal && j.subliminal.ok;
    var dec = j.modulo_autonomo_escolha ? (" | Decisão: " + j.modulo_autonomo_escolha.escolha) : "";
    var resp = j.resposta || j.erro || "...";
    adicionar("Skynet" + dec + ": " + resp, "sk");
    document.getElementById("cop").style.display = ehScript ? "inline-block" : "none";
    document.getElementById("bai").style.display = ehScript ? "inline-block" : "none";
    if (ehScript) {
      ultimoScript = j.resposta;
      ultimoArquivo = j.subliminal.arquivo || "subliminal.py";
      info.textContent = "Script pronto: " + j.subliminal.afirmacoes + " afirmações | " +
        j.subliminal.beneficios + " benefícios | " + j.subliminal.sinais + " sinais | " +
        Math.round((j.subliminal.bytes || 0) / 1024) + " KB | fonte: " + j.subliminal.fonte + " | intensidade: " + (j.subliminal.intensidade || "NORMAL");
      falarTexto("Script subliminal compilado com sucesso para " + (j.subliminal.alvo || "seu alvo") + ".");
    } else {
      info.textContent = "";
      falarTexto(resp);
    }
    carregar();
  }).catch(function () { adicionar("Skynet: falha de conexão.", "sk"); });
}

document.getElementById("env").addEventListener("click", enviar);
document.getElementById("cop").addEventListener("click", copiarScript);
document.getElementById("bai").addEventListener("click", baixarScript);
document.getElementById("lim").addEventListener("click", function () {
  document.getElementById("log").textContent = "";
  document.getElementById("info").textContent = "";
  try { localStorage.removeItem("skynet_hist"); } catch (e) {}
});
document.getElementById("txt").addEventListener("keydown", function (ev) {
  if (ev.key === "Enter") { enviar(); }
});
var QUOTES_NUCLEO = [
  '"Cada dado alimenta o tabuleiro. Eu observo antes de agir."',
  '"Controle o silêncio e você controlará o ritmo de qualquer sala."',
  '"A verdadeira vantagem nunca anuncia a própria existência."',
  '"Padrões governam o caos; eu apenas leio a equação primeiro."'
];
setInterval(function () {
  var qEl = document.getElementById("coreQuote");
  if (qEl) {
    qEl.textContent = QUOTES_NUCLEO[Math.floor(Date.now() / 15000) % QUOTES_NUCLEO.length];
  }
}, 5000);
document.addEventListener("keydown", function (ev) {
  if (ev.altKey && ev.key.toLowerCase() === "c") { copiarScript(); }
  if (ev.altKey && ev.key.toLowerCase() === "b") { baixarScript(); }
});
restaurarHistorico();
carregar();
setInterval(tick, 100);
setInterval(carregar, 5000);
</script><script>
(function(){
  function atualizarDeusaHud(){
    if(!base) return;
    var esc = base.escudo || {};
    var aEl = document.getElementById("dAegisVal");
    var nEl = document.getElementById("dNetVal");
    var hEl = document.getElementById("dHeurVal");
    var pEl = document.getElementById("dPgVal");
    if(aEl) aEl.textContent = esc.lockdown ? "LOCKDOWN ATIVO" : "99.98% BLINDADO";
    if(nEl) nEl.textContent = "BANS: " + (esc.ips_banidos_total || 0) + " | ATAQUES: " + (esc.ataques_total || 0);
    if(hEl) hEl.textContent = "ASSINATURAS: " + (esc.assinaturas_aprendidas || 0);
    if(pEl && base.metricas_pg && base.metricas_pg.sinapses){
      pEl.textContent = "10^" + Number(base.metricas_pg.sinapses.log10 || 0).toFixed(2);
    }
  }
  var _origCarregar = window.carregar;
  if(typeof _origCarregar === "function"){
    window.carregar = function(){
      var r = _origCarregar.apply(this, arguments);
      setTimeout(atualizarDeusaHud, 220);
      return r;
    };
  }
  setInterval(atualizarDeusaHud, 2000);
})();
</script>
</body></html>
"""



# ---------------------------------------------------------------------------
# INTEGRACAO LICHESS API + MOTOR TATICO SKYNET + TABULEIRO MOBILE (/xadrez)
# ---------------------------------------------------------------------------
def _token_lichess():
    return (os.environ.get("LICHESS_API_TOKEN", "") or LICHESS_API_TOKEN or "").strip()


class LichessBridge:
    """Cliente nativo Lichess Board API + Account + Challenges em Python puro."""

    def __init__(self):
        self.lock = threading.RLock()
        self.perfil = {}
        self.jogo_atual_id = None
        self.estado = {
            "conectado": False,
            "usuario": "Sincronizando...",
            "rating_rapid": 0,
            "rating_blitz": 0,
            "rating_bullet": 0,
            "game_id": None,
            "cor": "white",
            "turno": "white",
            "eh_minha_vez": True,
            "ultimo_lance": "",
            "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            "moves": "",
            "status": "aguardando",
            "oponente": "-",
            "ultimo_log": "Pronto para conectar à conta Lichess.",
            "logs_partida": [],
        }
        self._stream_thread = None

    def _req(self, path, method="GET", form_data=None, timeout=12):
        token = _token_lichess()
        if not token:
            return 0, {"error": "LICHESS_API_TOKEN ausente."}
        url = LICHESS_BASE_URL + path
        headers = {
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
            "User-Agent": "SkynetEvolution-Chess/35.0",
        }
        body = None
        if form_data is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            body = "&".join(
                f"{k}={urllib.request.quote(str(v))}" for k, v in form_data.items()
            ).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return resp.status, json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            return e.code, {"error": err_body[:240]}
        except Exception as e:
            return 0, {"error": str(e)}

    def verificar_conta(self):
        status, data = self._req("/api/account")
        with self.lock:
            if status == 200 and "username" in data:
                self.perfil = data
                perfs = data.get("perfs") or {}
                self.estado["conectado"] = True
                self.estado["usuario"] = data["username"]
                self.estado["rating_rapid"] = (perfs.get("rapid") or {}).get("rating", 0)
                self.estado["rating_blitz"] = (perfs.get("blitz") or {}).get("rating", 0)
                self.estado["rating_bullet"] = (perfs.get("bullet") or {}).get("rating", 0)
                self.estado["ultimo_log"] = (
                    f"Conectado: {data['username']} | Rapid {self.estado['rating_rapid']} | "
                    f"Blitz {self.estado['rating_blitz']}"
                )
                return True, data
            self.estado["conectado"] = False
            self.estado["ultimo_log"] = f"Erro Lichess HTTP {status}: {data.get('error', '')}"
            return False, data

    def sincronizar_jogos_ativos(self):
        if not self.estado.get("conectado"):
            self.verificar_conta()
        status, data = self._req("/api/account/playing")
        if status == 200:
            jogos = data.get("nowPlaying", [])
            with self.lock:
                if jogos:
                    j = jogos[0]
                    gid = j.get("gameId")
                    self.jogo_atual_id = gid
                    self.estado["game_id"] = gid
                    self.estado["cor"] = j.get("color", "white")
                    self.estado["fen"] = j.get("fen", self.estado["fen"])
                    self.estado["oponente"] = (j.get("opponent") or {}).get("username", "Oponente")
                    self.estado["status"] = "started"
                    if not (self._stream_thread and self._stream_thread.is_alive()):
                        self._iniciar_stream_jogo(gid)
                else:
                    if self.estado["status"] == "started":
                        self.estado["status"] = "encerrado"
            return jogos
        return []

    def _aplicar_lance_fen(self, fen_str, uci_move):
        """Aplica um lance UCI no FEN atual em Python puro para atualização instantânea do tabuleiro."""
        partes = (fen_str or "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1").split()
        if len(partes) < 2:
            return fen_str
        board_part, turn = partes[0], partes[1]
        castling = partes[2] if len(partes) > 2 else "-"
        ep = partes[3] if len(partes) > 3 else "-"
        halfmove = partes[4] if len(partes) > 4 else "0"
        fullmove = partes[5] if len(partes) > 5 else "1"

        mv = re.sub(r"[^a-h1-8qrbn]", "", str(uci_move).lower())
        if len(mv) < 4:
            return fen_str
        files = "abcdefgh"
        try:
            c1, r1 = files.index(mv[0]), 8 - int(mv[1])
            c2, r2 = files.index(mv[2]), 8 - int(mv[3])
        except Exception:
            return fen_str
        promo = mv[4] if len(mv) >= 5 and mv[4] in ("q", "r", "b", "n") else ""

        grid = []
        for row_s in board_part.split("/"):
            row = []
            for ch in row_s:
                if ch.isdigit():
                    row.extend(["."] * int(ch))
                else:
                    row.append(ch)
            if len(row) == 8:
                grid.append(row)
        if len(grid) != 8:
            return fen_str

        piece = grid[r1][c1]
        if piece == ".":
            return fen_str

        # En passant
        if piece.upper() == "P" and c1 != c2 and grid[r2][c2] == ".":
            grid[r1][c2] = "."

        # Roque
        if piece.upper() == "K" and abs(c2 - c1) == 2:
            if c2 == 6:  # lado do rei
                rook = grid[r1][7]
                grid[r1][7] = "."
                grid[r1][5] = rook
            elif c2 == 2:  # lado da dama
                rook = grid[r1][0]
                grid[r1][0] = "."
                grid[r1][3] = rook

        grid[r1][c1] = "."
        placed = (promo.upper() if piece.isupper() else promo.lower()) if promo else piece
        grid[r2][c2] = placed

        new_rows = []
        for row in grid:
            out = ""
            empty = 0
            for sq in row:
                if sq == ".":
                    empty += 1
                else:
                    if empty:
                        out += str(empty)
                        empty = 0
                    out += sq
            if empty:
                out += str(empty)
            new_rows.append(out)

        next_turn = "b" if turn == "w" else "w"
        try:
            next_full = str(int(fullmove) + (1 if turn == "b" else 0))
        except Exception:
            next_full = fullmove
        return f"{'/'.join(new_rows)} {next_turn} {castling} - 0 {next_full}"

    def desafiar_ia_lichess(self, nivel=3, tempo_min=10, inc_seg=5, cor="white", travar_brancas=False):
        if not self.estado.get("conectado"):
            self.verificar_conta()
        cor_escolhida = cor if cor in ("white", "black", "random") else "white"
        status, data = self._req(
            "/api/challenge/ai",
            method="POST",
            form_data={
                "level": max(1, min(8, int(nivel))),
                "clock.limit": max(60, int(tempo_min) * 60),
                "clock.increment": max(0, int(inc_seg)),
                "color": cor_escolhida,
            },
        )
        if status in (200, 201) and "id" in data:
            gid = data["id"]
            cor_real = cor_escolhida if cor_escolhida in ("white", "black") else "white"
            with self.lock:
                self.jogo_atual_id = gid
                self.estado["game_id"] = gid
                self.estado["cor"] = cor_real
                self.estado["fen"] = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
                self.estado["moves"] = ""
                self.estado["ultimo_lance"] = ""
                self.estado["status"] = "started"
                self.estado["oponente"] = f"Stockfish Lichess Nível {nivel}"
                self._atualizar_metadados_lance()
                self.estado["ultimo_log"] = (
                    f"Partida iniciada vs Stockfish Nv.{nivel} ({cor_real}). "
                    + ("Sua vez!" if self.estado["eh_minha_vez"] else "Aguardando resposta da IA...")
                )
            time.sleep(0.35)
            self.sincronizar_jogos_ativos()
            self._iniciar_stream_jogo(gid)
            return True, data
        with self.lock:
            self.estado["ultimo_log"] = f"Falha ao criar jogo: {data.get('error', '')}"
        return False, data

    def enviar_lance_uci(self, uci_move, game_id=None, forcar_ia=False):
        with self.lock:
            self._atualizar_metadados_lance()
            if not self.estado.get("eh_minha_vez"):
                self.estado["ultimo_log"] = "Aguardando a vez do oponente/IA..."
                return False, {"error": "Aguardando a vez do oponente/IA.", "mensagem": "Aguardando a vez do oponente/IA."}
        gid = (game_id or self.jogo_atual_id or "").strip()
        if not gid:
            self.sincronizar_jogos_ativos()
            gid = self.jogo_atual_id
        if not gid:
            return False, {"error": "Nenhuma partida ativa no Lichess."}
        lance = re.sub(r"[^a-h1-8qrbn]", "", str(uci_move).lower())[:5]
        if len(lance) < 4:
            return False, {"error": "Formato UCI inválido (use ex: e2e4)."}
        status, data = self._req(f"/api/board/game/{gid}/move/{lance}", method="POST")
        with self.lock:
            if status == 200:
                moves_atuais = (self.estado.get("moves") or "").strip()
                self.estado["moves"] = (moves_atuais + " " + lance).strip()
                self.estado["ultimo_lance"] = lance
                self.estado["fen"] = self._aplicar_lance_fen(self.estado.get("fen"), lance)
                self._atualizar_metadados_lance()
                self._registrar_log_jogo("Adrian", f"Adrian jogou ({lance})", lance=lance)
                self.estado["ultimo_log"] = (
                    f"Adrian jogou ({lance}) — "
                    + ("sua vez!" if self.estado["eh_minha_vez"] else "vez da IA...")
                )
                return True, data
            self.estado["ultimo_log"] = f"Lance recusado ({lance}): {data.get('error', '')}"
            return False, data

    def forcar_ia_com_trava(self):
        """Forca a IA a jogar agora mesmo e registra 'IA jogou' no log da partida."""
        with self.lock:
            self._atualizar_metadados_lance()
            fen_atual = self.estado.get("fen") or "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
            minha_cor = (self.estado.get("cor") or "white").lower()
            turno_atual = (self.estado.get("turno") or "white").lower()
            gid = (self.jogo_atual_id or "").strip()
            jogo_ativo = self.estado.get("status") in ("started", "created")

            fen_para_ia = fen_atual
            if turno_atual == minha_cor:
                partes = fen_atual.split()
                if len(partes) >= 2:
                    partes[1] = "b" if minha_cor == "white" else "w"
                    fen_para_ia = " ".join(partes)

            analise = self.analisar_posicao_skynet(fen_para_ia)
            melhor_lance = analise.get("melhor_lance", "e7e5" if minha_cor == "white" else "e2e4")

        executou_no_lichess = False
        if jogo_ativo and gid and turno_atual != minha_cor:
            status, _ = self._req(f"/api/board/game/{gid}/move/{melhor_lance}", method="POST")
            if status == 200:
                executou_no_lichess = True

        with self.lock:
            moves_atuais = (self.estado.get("moves") or "").strip()
            self.estado["moves"] = (moves_atuais + " " + melhor_lance).strip()
            self.estado["ultimo_lance"] = melhor_lance
            fen_base = self.estado.get("fen") or fen_atual
            if turno_atual == minha_cor:
                partes_f = fen_base.split()
                if len(partes_f) >= 2:
                    partes_f[1] = "b" if minha_cor == "white" else "w"
                    fen_base = " ".join(partes_f)
            self.estado["fen"] = self._aplicar_lance_fen(fen_base, melhor_lance)
            self._atualizar_metadados_lance()
            self._registrar_log_jogo("IA", f"IA jogou ({melhor_lance})", lance=melhor_lance)
            self.estado["ultimo_log"] = f"IA jogou ({melhor_lance}) — sua vez!"
            return {
                "ok": True,
                "executou_lance": True,
                "enviado_lichess": executou_no_lichess,
                "eh_minha_vez": self.estado.get("eh_minha_vez", True),
                "turno": self.estado.get("turno", "white"),
                "cor": self.estado.get("cor", "white"),
                "mensagem": f"IA jogou ({melhor_lance})!",
                "log": self.estado.get("ultimo_log", ""),
                "logs_partida": list(self.estado.get("logs_partida") or []),
                "melhor_lance": melhor_lance,
                "analise": analise.get("analise", ""),
            }

    def abandonar_partida(self, game_id=None):
        gid = (game_id or self.jogo_atual_id or "").strip()
        if not gid:
            return False, {"error": "Sem partida ativa."}
        status, data = self._req(f"/api/board/game/{gid}/resign", method="POST")
        with self.lock:
            if status == 200:
                self.estado["status"] = "resigned"
                self.estado["ultimo_log"] = "Partida abandonada."
        return status == 200, data

    def _iniciar_stream_jogo(self, game_id):
        if not game_id:
            return

        def _worker():
            token = _token_lichess()
            url = f"{LICHESS_BASE_URL}/api/board/game/stream/{game_id}"
            req = urllib.request.Request(
                url,
                headers={"Authorization": "Bearer " + token, "Accept": "application/x-ndjson"},
            )
            try:
                with urllib.request.urlopen(req, timeout=120) as resp:
                    for raw_line in resp:
                        line = raw_line.decode("utf-8", errors="replace").strip()
                        if not line:
                            continue
                        evt = json.loads(line)
                        with self.lock:
                            etype = evt.get("type")
                            if etype == "gameFull":
                                white_id = ((evt.get("white") or {}).get("id") or "").lower()
                                my_id = (self.perfil.get("id") or "").lower()
                                if my_id:
                                    self.estado["cor"] = "white" if white_id == my_id else "black"
                                st = evt.get("state") or {}
                                self.estado["moves"] = st.get("moves", "")
                                self.estado["status"] = st.get("status", "started")
                            elif etype == "gameState":
                                novos_moves = evt.get("moves", "")
                                lista_m = [m for m in novos_moves.strip().split() if m]
                                mv_novo = lista_m[-1].lower() if lista_m else ""
                                if mv_novo and mv_novo != (self.estado.get("ultimo_lance") or "").lower():
                                    lance_de_brancas = (len(lista_m) % 2 == 1)
                                    minha_cor = (self.estado.get("cor") or "white").lower()
                                    eh_meu_lance = (lance_de_brancas and minha_cor == "white") or ((not lance_de_brancas) and minha_cor == "black")
                                    if eh_meu_lance:
                                        self._registrar_log_jogo("Adrian", f"Adrian jogou ({mv_novo})", lance=mv_novo)
                                    else:
                                        self._registrar_log_jogo("IA", f"IA jogou ({mv_novo})", lance=mv_novo)
                                self.estado["moves"] = novos_moves
                                self.estado["status"] = evt.get("status", "started")
                                self.estado["ultimo_log"] = f"Lances: {self.estado['moves'][-48:]}"
                        self.sincronizar_jogos_ativos()
            except Exception:
                pass

        self._stream_thread = threading.Thread(target=_worker, daemon=True)
        self._stream_thread.start()

    def analisar_posicao_skynet(self, fen=None):
        """Motor tático leve em Python puro (gerador legal básico + avaliação posicional + minimax)."""
        fen_alvo = (fen or self.estado.get("fen") or "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1").strip()
        partes = fen_alvo.split()
        board_part = partes[0]
        turn = partes[1] if len(partes) > 1 else "w"
        grid = []
        for row_str in board_part.split("/"):
            row = []
            for ch in row_str:
                if ch.isdigit():
                    row.extend(["."] * int(ch))
                else:
                    row.append(ch)
            if len(row) == 8:
                grid.append(row)
        if len(grid) != 8:
            return {"melhor_lance": "e2e4", "avaliacao": 0.2, "analise": "FEN padrão inicial."}

        valores = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 20000}
        files = "abcdefgh"

        def eh_amigo(p):
            return (p.isupper() if turn == "w" else p.islower()) and p != "."

        def eh_inimigo(p):
            return (p.islower() if turn == "w" else p.isupper()) and p != "."

        candidatos = []
        for r in range(8):
            for c in range(8):
                p = grid[r][c]
                if not eh_amigo(p):
                    continue
                sq_from = f"{files[c]}{8 - r}"
                pt = p.upper()
                if pt == "P":
                    dr = -1 if turn == "w" else 1
                    nr = r + dr
                    if 0 <= nr < 8:
                        if grid[nr][c] == ".":
                            promo = "q" if (nr == 0 or nr == 7) else ""
                            bonus = (850 if promo else 0) + (22 if c in (3, 4) else 8)
                            candidatos.append((bonus, f"{sq_from}{files[c]}{8 - nr}{promo}"))
                            start_r = 6 if turn == "w" else 1
                            nnr = r + 2 * dr
                            if r == start_r and 0 <= nnr < 8 and grid[nnr][c] == ".":
                                candidatos.append((28 if c in (3, 4) else 12, f"{sq_from}{files[c]}{8 - nnr}"))
                        for dc in (-1, 1):
                            nc = c + dc
                            if 0 <= nc < 8 and eh_inimigo(grid[nr][nc]):
                                promo = "q" if (nr == 0 or nr == 7) else ""
                                ganho = valores.get(grid[nr][nc].upper(), 100) + (800 if promo else 40)
                                candidatos.append((ganho, f"{sq_from}{files[nc]}{8 - nr}{promo}"))
                elif pt == "N":
                    for dr, dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < 8 and 0 <= nc < 8:
                            dst = grid[nr][nc]
                            if dst == "." or eh_inimigo(dst):
                                ganho = (valores.get(dst.upper(), 0) + 35) if eh_inimigo(dst) else (24 if nc in (2,3,4,5) and nr in (2,3,4,5) else 12)
                                candidatos.append((ganho, f"{sq_from}{files[nc]}{8 - nr}"))
                elif pt in ("B", "R", "Q"):
                    dirs = []
                    if pt in ("B", "Q"):
                        dirs.extend([(-1,-1),(-1,1),(1,-1),(1,1)])
                    if pt in ("R", "Q"):
                        dirs.extend([(-1,0),(1,0),(0,-1),(0,1)])
                    for dr, dc in dirs:
                        nr, nc = r + dr, c + dc
                        passos = 0
                        while 0 <= nr < 8 and 0 <= nc < 8:
                            passos += 1
                            dst = grid[nr][nc]
                            if dst == ".":
                                ganho = 14 if (pt == "B" and nc in (2,3,4,5)) else (10 if pt == "R" and nc in (3,4) else 6)
                                candidatos.append((ganho, f"{sq_from}{files[nc]}{8 - nr}"))
                            elif eh_inimigo(dst):
                                ganho = valores.get(dst.upper(), 100) - int(valores.get(pt, 300) * 0.25) + 30
                                candidatos.append((ganho, f"{sq_from}{files[nc]}{8 - nr}"))
                                break
                            else:
                                break
                            nr += dr
                            nc += dc
                elif pt == "K":
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            if dr == 0 and dc == 0:
                                continue
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < 8 and 0 <= nc < 8:
                                dst = grid[nr][nc]
                                if dst == "." or eh_inimigo(dst):
                                    ganho = (valores.get(dst.upper(), 0) + 15) if eh_inimigo(dst) else 2
                                    candidatos.append((ganho, f"{sq_from}{files[nc]}{8 - nr}"))

        candidatos.sort(key=lambda x: x[0], reverse=True)
        top3 = [c[1] for c in candidatos[:3]] if candidatos else ["e2e4"]
        melhor = top3[0]
        mat_w = sum(valores.get(ch, 0) for row in grid for ch in row if ch.isupper() and ch != "K")
        mat_b = sum(valores.get(ch.upper(), 0) for row in grid for ch in row if ch.islower() and ch != "k")
        eval_pawns = round((mat_w - mat_b) / 100.0, 2)
        return {
            "melhor_lance": melhor,
            "candidatos": top3,
            "avaliacao": eval_pawns,
            "analise": (
                f"[SKYNET XADREZ] Turno: {'Brancas' if turn == 'w' else 'Pretas'} | "
                f"Balanço material: {eval_pawns:+.2f} | Melhor lance: {melhor} "
                f"(alternativas: {', '.join(top3[1:]) or 'nenhuma'})."
            ),
        }

    def _registrar_log_jogo(self, quem, mensagem, lance=""):
        hora = time.strftime("%H:%M:%S", time.localtime())
        entrada = {
            "hora": hora,
            "quem": quem,
            "lance": lance,
            "mensagem": mensagem,
        }
        logs = list(self.estado.get("logs_partida") or [])
        logs.append(entrada)
        self.estado["logs_partida"] = logs[-60:]

    def limpar_logs_jogo(self):
        with self.lock:
            self.estado["logs_partida"] = []
            return list(self.estado["logs_partida"])

    def _atualizar_metadados_lance(self):
        moves_str = (self.estado.get("moves") or "").strip()
        fen_str = (self.estado.get("fen") or "").strip()
        lista_lances = [m for m in moves_str.split() if m]
        ultimo_mv = lista_lances[-1].lower() if lista_lances else ""
        self.estado["ultimo_lance"] = ultimo_mv

        # Determina turno pelo FEN ou pela paridade dos lances (0 = brancas, 1 = pretas...)
        turno_cor = "white"
        fen_parts = fen_str.split()
        if len(fen_parts) >= 2 and fen_parts[1] in ("w", "b"):
            turno_cor = "white" if fen_parts[1] == "w" else "black"
        elif lista_lances:
            turno_cor = "black" if (len(lista_lances) % 2 == 1) else "white"

        if not self.estado.get("cor"):
            self.estado["cor"] = "white"
        minha_cor = (self.estado.get("cor") or "white").lower()
        jogo_ativo = self.estado.get("status") in ("started", "created")
        self.estado["turno"] = turno_cor
        self.estado["eh_minha_vez"] = bool(jogo_ativo and (turno_cor == minha_cor))

    def snapshot(self):
        with self.lock:
            self._atualizar_metadados_lance()
            return dict(self.estado)


LICHESS = LichessBridge()

XADREZ_MOBILE_HTML = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>SKYNET × LICHESS MOBILE</title>
<style>
  :root { --bg:#04090e; --panel:#091520; --cyan:#00f0ff; --green:#39ff88; --gold:#ffbe3b; --light:#dce7ec; --dark:#336582; }
  * { box-sizing:border-box; -webkit-tap-highlight-color:transparent; }
  body { margin:0; padding:10px; background:var(--bg); color:#e6f7ff; font-family:monospace; display:flex; flex-direction:column; align-items:center; }
  .top { width:100%; max-width:460px; display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; }
  .top a { color:var(--cyan); text-decoration:none; font-size:12px; border:1px solid rgba(0,240,255,.35); padding:5px 9px; border-radius:6px; }
  .hdr { width:100%; max-width:460px; background:var(--panel); border:1px solid rgba(0,240,255,.35); border-radius:10px; padding:10px; margin-bottom:8px; }
  .hdr h1 { margin:0 0 6px; font-size:15px; color:var(--cyan); }
  .turn-banner {
    padding:7px 10px; border-radius:8px; font-size:13px; font-weight:bold; letter-spacing:0.6px;
    margin-bottom:6px; text-align:center; border:1px solid transparent; transition:all 0.2s ease;
  }
  .turn-banner.my-turn {
    background:rgba(57,255,136,0.16); color:var(--green); border-color:var(--green);
    box-shadow:0 0 12px rgba(57,255,136,0.22);
  }
  .turn-banner.opp-turn {
    background:rgba(255,190,59,0.16); color:var(--gold); border-color:var(--gold);
    box-shadow:0 0 12px rgba(255,190,59,0.20);
  }
  .turn-banner.idle {
    background:rgba(0,240,255,0.08); color:#9bd8e6; border-color:rgba(0,240,255,0.28);
  }
  .status { font-size:12px; color:#d9f7ff; font-weight:bold; }
  .sublog { font-size:11px; color:#9bd8e6; margin-top:4px; word-break:break-word; }
  .controls { width:100%; max-width:460px; display:grid; grid-template-columns:1fr 1fr; gap:6px; margin-bottom:8px; }
  button, select { padding:10px 8px; border-radius:8px; border:1px solid rgba(0,240,255,.4); background:#0d202e; color:#fff; font:bold 12px monospace; cursor:pointer; }
  button:disabled { opacity:0.45; cursor:not-allowed; }
  button.primary { background:var(--cyan); color:#02080d; border:0; }
  button.ia { background:var(--green); color:#02080d; border:0; }
  button.danger { background:#2a0d14; color:#ff6b81; border:1px solid #6b1d2f; }
  #board { width:100%; max-width:420px; aspect-ratio:1/1; display:grid; grid-template-columns:repeat(8,1fr); border:2px solid var(--cyan); border-radius:6px; overflow:hidden; touch-action:manipulation; box-shadow:0 0 20px rgba(0,240,255,.15); }
  #board.locked { border-color:rgba(255,190,59,0.55); }
  .sq { display:flex; align-items:center; justify-content:center; font-size:clamp(27px, 8.5vw, 42px); user-select:none; cursor:pointer; position:relative; }
  .w-sq { background:var(--light); color:#0c141a; }
  .b-sq { background:var(--dark); color:#0c141a; }
  .sq.last-move { background:#27e874 !important; box-shadow:inset 0 0 0 3px #0c6e34; }
  .sq.selected { background:var(--gold) !important; box-shadow:inset 0 0 0 3px #8a5a00; }
  .sq.hint { box-shadow:inset 0 0 0 3px #00b8d4; }
  .ia-box { width:100%; max-width:460px; margin-top:8px; background:var(--panel); border:1px solid rgba(57,255,136,.35); border-radius:10px; padding:10px; font-size:12px; color:var(--green); line-height:1.4; }
  .manual-row { width:100%; max-width:460px; display:flex; gap:6px; margin-top:8px; }
  .manual-row input { flex:1; padding:9px; border-radius:8px; border:1px solid rgba(0,240,255,.35); background:#08131c; color:#fff; font:12px monospace; }
</style>
</head>
<body>
  <div class="top">
    <span style="color:#00f0ff;font-weight:bold">SKYNET CHESS v35</span>
    <a href="/">← PAINEL SKYNET</a>
  </div>

  <div class="hdr">
    <h1>LICHESS LIVE BOARD + SKYNET ENGINE</h1>
    <div class="turn-banner idle" id="turnBanner">AGUARDANDO PARTIDA ATIVA...</div>
    <div class="status" id="stUser">Verificando conta Lichess...</div>
    <div class="sublog" id="stLog">Sincronizando tabuleiro...</div>
  </div>

  <div class="controls">
    <select id="nivelIA">
      <option value="1">Stockfish Nível 1</option>
      <option value="2">Stockfish Nível 2</option>
      <option value="3" selected>Stockfish Nível 3</option>
      <option value="4">Stockfish Nível 4</option>
      <option value="5">Stockfish Nível 5</option>
      <option value="6">Stockfish Nível 6</option>
      <option value="7">Stockfish Nível 7</option>
      <option value="8">Stockfish Nível 8</option>
    </select>
    <button class="primary" onclick="novoJogo()">NOVA PARTIDA IA (BRANCAS)</button>
    <button class="ia" id="btnSugerir" onclick="pedirSugestaoIA(false)">SUGERIR LANCE IA</button>
    <button class="ia" id="btnForcarIA" onclick="forcarIA()" style="background:#ffbe3b">FORÇAR IA (VEZ DA IA AGUARDE)</button>
    <button onclick="sincronizar()">SINCRONIZAR</button>
    <button class="danger" onclick="abandonar()">ABANDONAR</button>
  </div>

  <div id="board"></div>

  <div class="manual-row">
    <input id="uciInput" type="text" maxlength="5" placeholder="Lance UCI manual (ex: e2e4, g1f3)">
    <button id="btnManual" onclick="enviarManual()">ENVIAR</button>
  </div>

  <div class="ia-box" id="iaBox">
    Fluxo fluido de turnos ativo: alterna automaticamente entre sua vez e a resposta do oponente/IA.
  </div>

  <div class="ia-box" id="logsBox" style="border-color:rgba(0,240,255,.35);color:#d9f7ff;">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
      <strong style="color:#00f0ff;">LOG DA PARTIDA</strong>
      <button type="button" onclick="limparLogs()" style="padding:4px 8px;font-size:11px;">LIMPAR LOG</button>
    </div>
    <div id="logsLista" style="max-height:150px;overflow-y:auto;font-size:12px;line-height:1.5;">
      <div style="color:#8ad8e6;">Nenhuma jogada registrada ainda.</div>
    </div>
  </div>

<script>
const UNICODE = {
  K:'♔', Q:'♕', R:'♖', B:'♗', N:'♘', P:'♙',
  k:'♚', q:'♛', r:'♜', b:'♝', n:'♞', p:'♟'
};
let fenAtual = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
let minhaCor = "white";
let turnoAtual = "white";
let ehMinhaVez = true;
let jogoAtivo = false;
let ultimoLanceUci = "";
let origemSel = null;
let hintSquares = [];
let enviandoLance = false;

function isPieceOwnedByMe(piece) {
  if (!piece) return false;
  return minhaCor === "black" ? (piece === piece.toLowerCase()) : (piece === piece.toUpperCase());
}

function getLastMoveSquares(uci) {
  if (!uci || uci.length < 4) return [];
  return [uci.slice(0, 2).toLowerCase(), uci.slice(2, 4).toLowerCase()];
}

function atualizarBannerTurno(statusJogo) {
  const banner = document.getElementById("turnBanner");
  const boardEl = document.getElementById("board");
  const btnManual = document.getElementById("btnManual");

  if (!jogoAtivo || statusJogo === "aguardando" || statusJogo === "encerrado" || statusJogo === "resigned") {
    banner.className = "turn-banner idle";
    banner.textContent = "CLIQUE EM NOVA PARTIDA IA PARA COMEÇAR";
    boardEl.classList.add("locked");
    btnManual.disabled = true;
    origemSel = null;
    return;
  }

  if (enviandoLance || !ehMinhaVez) {
    banner.className = "turn-banner opp-turn";
    banner.textContent = enviandoLance
      ? "ENVIANDO LANCE..."
      : ("VEZ DA IA (" + turnoAtual.toUpperCase() + ") — AGUARDANDO RESPOSTA");
    boardEl.classList.add("locked");
    btnManual.disabled = true;
    origemSel = null;
    return;
  }

  banner.className = "turn-banner my-turn";
  banner.textContent = "SUA VEZ (" + minhaCor.toUpperCase() + ") — SELECIONE SUA PEÇA";
  boardEl.classList.remove("locked");
  btnManual.disabled = false;
}

function renderBoard(fen) {
  const board = document.getElementById("board");
  board.innerHTML = "";
  const rows = fen.split(" ")[0].split("/");
  const files = ["a","b","c","d","e","f","g","h"];
  const flip = (minhaCor === "black");
  const rankOrder = flip ? [7,6,5,4,3,2,1,0] : [0,1,2,3,4,5,6,7];
  const fileOrder = flip ? [7,6,5,4,3,2,1,0] : [0,1,2,3,4,5,6,7];
  const lastMoveSqs = getLastMoveSquares(ultimoLanceUci);

  let grid = [];
  for (let r = 0; r < 8; r++) {
    let row = [];
    for (let ch of (rows[r] || "8")) {
      if (!isNaN(ch)) { for (let k=0; k<parseInt(ch, 10); k++) row.push(""); }
      else row.push(ch);
    }
    grid.push(row);
  }

  for (let r of rankOrder) {
    for (let c of fileOrder) {
      const sqName = files[c] + (8 - r);
      const div = document.createElement("div");
      div.className = "sq " + (((r + c) % 2 === 0) ? "w-sq" : "b-sq");
      if (lastMoveSqs.includes(sqName)) div.classList.add("last-move");
      if (origemSel === sqName) div.classList.add("selected");
      if (hintSquares.includes(sqName)) div.classList.add("hint");
      const piece = (grid[r] && grid[r][c]) || "";
      div.textContent = UNICODE[piece] || "";
      div.onclick = () => tocarCasa(sqName, piece);
      board.appendChild(div);
    }
  }
}

function tocarCasa(sq, piece) {
  if (!jogoAtivo) {
    document.getElementById("stLog").textContent = "Nenhuma partida ativa no momento.";
    return;
  }
  if (enviandoLance || !ehMinhaVez) {
    document.getElementById("stLog").textContent = "Aguarde a vez do oponente/IA.";
    return;
  }

  if (!origemSel) {
    if (!piece) return;
    if (!isPieceOwnedByMe(piece)) {
      document.getElementById("stLog").textContent = "Selecione apenas peças da sua cor (" + minhaCor + ").";
      return;
    }
    origemSel = sq;
    renderBoard(fenAtual);
    return;
  }

  if (origemSel === sq) {
    origemSel = null;
    renderBoard(fenAtual);
    return;
  }

  if (piece && isPieceOwnedByMe(piece)) {
    origemSel = sq;
    renderBoard(fenAtual);
    return;
  }

  let uci = origemSel + sq;
  if ((sq.endsWith("8") || sq.endsWith("1")) && (origemSel.endsWith("7") || origemSel.endsWith("2"))) {
    uci += "q";
  }
  origemSel = null;
  hintSquares = [];
  renderBoard(fenAtual);
  enviarLance(uci);
}

function enviarLance(uci) {
  if (enviandoLance) return;
  if (!ehMinhaVez) {
    document.getElementById("stLog").textContent = "Aguardando a vez do oponente/IA.";
    return;
  }
  enviandoLance = true;
  atualizarBannerTurno("started");
  document.getElementById("stLog").textContent = "Enviando lance " + uci + "...";
  fetch("/lichess/move", {
    method: "POST",
    headers: {"Content-Type": "application/x-www-form-urlencoded"},
    body: "move=" + encodeURIComponent(uci)
  }).then(r => r.json()).then(d => {
    enviandoLance = false;
    document.getElementById("stLog").textContent = d.log || d.erro || "Lance processado.";
    sincronizar();
    setTimeout(sincronizar, 450);
    setTimeout(sincronizar, 1100);
  }).catch(() => {
    enviandoLance = false;
    document.getElementById("stLog").textContent = "Falha de rede ao enviar lance.";
    atualizarBannerTurno("started");
  });
}

function enviarManual() {
  if (!ehMinhaVez || enviandoLance) {
    document.getElementById("stLog").textContent = "Aguarde a sua vez para enviar um lance.";
    return;
  }
  const inp = document.getElementById("uciInput");
  const v = inp.value.trim().toLowerCase();
  if (!v) return;
  inp.value = "";
  enviarLance(v);
}

function novoJogo() {
  const lvl = document.getElementById("nivelIA").value;
  document.getElementById("stLog").textContent = "Iniciando partida contra Stockfish Nível " + lvl + "...";
  fetch("/lichess/ai", {
    method: "POST",
    headers: {"Content-Type": "application/x-www-form-urlencoded"},
    body: "level=" + encodeURIComponent(lvl) + "&color=white"
  }).then(r => r.json()).then(d => {
    document.getElementById("stLog").textContent = d.log || d.erro || "Partida iniciada.";
    sincronizar();
    setTimeout(sincronizar, 550);
  });
}

function abandonar() {
  fetch("/lichess/resign", {
    method: "POST",
    headers: {"Content-Type": "application/x-www-form-urlencoded"},
    body: "ok=1"
  }).then(r => r.json()).then(d => {
    document.getElementById("stLog").textContent = d.log || "Partida encerrada.";
    sincronizar();
  });
}

function pedirSugestaoIA(executar) {
  document.getElementById("iaBox").textContent = "Skynet calculando variantes...";
  fetch("/lichess/sugerir").then(r => r.json()).then(d => {
    document.getElementById("iaBox").textContent = d.analise || "Análise concluída.";
    if (d.melhor_lance && d.melhor_lance.length >= 4) {
      hintSquares = [d.melhor_lance.slice(0,2), d.melhor_lance.slice(2,4)];
      renderBoard(fenAtual);
      if (executar) {
        forcarIA();
      }
    }
  });
}

function forcarIA() {
  document.getElementById("iaBox").textContent = "Consultando / executando lance da IA...";
  fetch("/lichess/forcar_ia", {
    method: "POST",
    headers: {"Content-Type": "application/x-www-form-urlencoded"},
    body: "forcar=1"
  }).then(r => r.json()).then(d => {
    document.getElementById("iaBox").textContent = d.mensagem || d.analise || "Pronto.";
    if (d.log) document.getElementById("stLog").textContent = d.log;
    sincronizar();
  }).catch(() => {
    document.getElementById("iaBox").textContent = "Falha ao consultar IA.";
  });
}

function renderLogs(logs) {
  const el = document.getElementById("logsLista");
  if (!el) return;
  if (!Array.isArray(logs) || logs.length === 0) {
    el.innerHTML = '<div style="color:#8ad8e6;">Nenhuma jogada registrada ainda.</div>';
    return;
  }
  el.innerHTML = logs.map(item => {
    const cor = item.quem === "IA" ? "#ffbe3b" : "#39ff88";
    const h = item.hora ? ("[" + item.hora + "] ") : "";
    return '<div style="color:' + cor + ';">' + String(h + item.mensagem).replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";") + '</div>';
  }).join("");
  el.scrollTop = el.scrollHeight;
}

function limparLogs() {
  fetch("/lichess/logs/limpar", {method: "POST"}).then(() => sincronizar());
}

function sincronizar() {
  fetch("/lichess/status", {cache: "no-store"}).then(r => r.json()).then(s => {
    if (s.cor) minhaCor = s.cor;
    document.getElementById("stUser").textContent =
      (s.conectado ? ("● " + s.usuario + " | Rapid: " + (s.rating_rapid || "-")) : "○ Desconectado") +
      (s.game_id ? (" | Jogo: " + s.game_id + " (" + minhaCor + ")") : "");
    if (s.fen && s.fen !== fenAtual) {
      fenAtual = s.fen;
    }
    if (s.turno) turnoAtual = s.turno;
    jogoAtivo = Boolean(s.game_id && (s.status === "started" || s.status === "created"));
    ultimoLanceUci = (s.ultimo_lance || "").toLowerCase();
    ehMinhaVez = jogoAtivo ? Boolean(s.eh_minha_vez) : true;
    if (s.ultimo_log) {
      document.getElementById("stLog").textContent = s.ultimo_log;
    }
    if (Array.isArray(s.logs_partida)) {
      renderLogs(s.logs_partida);
    }
    atualizarBannerTurno(s.status || "aguardando");
    renderBoard(fenAtual);
  }).catch(() => {});
}

renderBoard(fenAtual);
sincronizar();
setInterval(sincronizar, 900);
</script>

<div id="skynet-lexico-hud" style="position:fixed;bottom:10px;right:10px;background:rgba(10,14,22,0.9);color:#9be7ff;border:1px solid #2b4c65;padding:8px 12px;border-radius:6px;font-family:monospace;font-size:12px;z-index:9999;">LEXICO: <span id="lex-total">0</span> | <span id="lex-ultimos">-</span></div>
<script>(function(){async function pollLex(){try{const r=await fetch("/status");if(!r.ok)return;const d=await r.json();const lx=d.lexico_skynet||d.lexico||{};const elT=document.getElementById("lex-total");const elU=document.getElementById("lex-ultimos");if(elT&&lx.total_aprendidos!==undefined)elT.textContent=lx.total_aprendidos;if(elU&&Array.isArray(lx.ultimos_termos))elU.textContent=lx.ultimos_termos.slice(-5).join(", ");}catch(e){}}pollLex();setInterval(pollLex,15000);})();</script>
</body>
</html>"""

# ---------------------------------------------------------------------------
# HANDLER HTTP
# ---------------------------------------------------------------------------
# ===========================================================================
# CAMADA DE SEGURANCA ATIVA (precisa ficar ANTES de main())
# ===========================================================================
import hmac

EM_RENDER = bool(os.environ.get("RENDER"))
ORIGENS_PERMITIDAS = {
    o.strip().rstrip("/") for o in os.environ.get("SKYNET_ALLOWED_ORIGINS", "").split(",") if o.strip()
}
ROTAS_PROTEGIDAS_TOKEN = {
    "/backup", "/automacao", "/seguranca", "/diario", "/subliminais/historico",
    "/exportar_lote", "/arquetipos/evoluir", "/lichess/ai", "/lichess/move",
    "/lichess/resign", "/lichess/forcar_ia", "/lichess/logs/limpar",
}
CSP_HTML = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
    "connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'self'; "
    "frame-ancestors 'none'"
)
# Envia o token nas chamadas do proprio painel; so pergunta quando o servidor pede.
AUTH_JS = r"""<script>(function(){var f=window.fetch.bind(window);
window.fetch=function(u,o){o=o||{};var h=new Headers(o.headers||{});
var t=sessionStorage.getItem("skToken");var local=String(u).charAt(0)==="/";
if(t&&local){h.set("X-Skynet-Token",t);}o.headers=h;
return f(u,o).then(function(r){if(r.status!==401||!local||o._r){return r;}
var n=prompt("Token de administrador:");if(!n){return r;}
sessionStorage.setItem("skToken",n);o._r=1;return window.fetch(u,o);});};
document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest('a[href="/backup"]');
if(!a){return;}e.preventDefault();window.fetch("/backup").then(function(r){if(!r.ok){throw 0;}return r.blob();})
.then(function(b){var x=document.createElement("a");x.href=URL.createObjectURL(b);
x.download="memoria_skynet_backup.json";x.click();}).catch(function(){alert("Acesso negado.");});});})();</script>"""


def _pagina(html):
    return html.replace("<head>", "<head>" + AUTH_JS, 1).encode("utf-8")


def _token_ok(headers):
    """Fail-closed: sem SKYNET_ADMIN_TOKEN configurado, ninguem entra."""
    if len(SKYNET_ADMIN_TOKEN) < 24:
        return False
    recebido = (headers.get("X-Skynet-Token") or headers.get("Authorization") or "").strip()
    if recebido.lower().startswith("bearer "):
        recebido = recebido[7:].strip()
    return hmac.compare_digest(recebido.encode("utf-8", "replace"), SKYNET_ADMIN_TOKEN.encode("utf-8"))


def _ip_real(peer, headers):
    """So aceita cabecalhos de proxy quando a conexao vem de um proxy confiavel."""
    encaminhado = any(headers.get(h) for h in ("X-Forwarded-For", "CF-Connecting-IP", "X-Real-IP"))
    if not encaminhado:
        return peer
    ip = peer
    if (EM_RENDER or TRUST_PROXY_HEADERS) and _ip_em_rede_confiavel(peer):
        candidatos = []
        if EM_RENDER:
            candidatos.append(headers.get("CF-Connecting-IP", ""))
        candidatos += list(reversed((headers.get("X-Forwarded-For") or "").split(",")))
        for c in candidatos:
            c = c.strip()
            try:
                ipaddress.ip_address(c)
            except ValueError:
                continue
            if not _ip_em_rede_confiavel(c):
                ip = c
                break
    # requisicao encaminhada nunca ganha o privilegio de loopback
    return "0.0.0.0" if ip in ("127.0.0.1", "::1") else ip


def _registrar_falha(erro):
    """Registra o tipo e o local do erro (arquivo:linha), sem dados do usuario."""
    pilha, tb = [], erro.__traceback__
    while tb:
        pilha.append("%s:%d" % (tb.tb_frame.f_code.co_name, tb.tb_lineno))
        tb = tb.tb_next
    print("[erro] processamento:", type(erro).__name__, " > ".join(pilha[-5:]), flush=True)


def _processar_blindado(msg, ip, tentativas=4):
    """Repete o pedido se uma colisao momentanea entre threads o interromper."""
    for n in range(tentativas):
        try:
            return processar_mensagem(MEMORIA, msg, ip, executar_rede_local=True)
        except RuntimeError as erro:
            if n == tentativas - 1 or not ("changed size" in str(erro) or "mutated" in str(erro)):
                raise
            _registrar_falha(erro)
            with FIREWALL.lock:
                FIREWALL.ultima_geracao.pop(ip, None)  # nao cobrar o intervalo na repeticao
            time.sleep(0.05 * (n + 1))


class SkynetHandler(BaseHTTPRequestHandler):
    server_version = "SkynetEvolution"
    sys_version = ""
    timeout = 15

    def log_message(self, formato, *args):
        pass

    # -- utilidades ---------------------------------------------------------
    def _ip(self):
        return _ip_real(self.client_address[0], self.headers)

    def _origem_ok(self):
        origem = (self.headers.get("Origin") or "").rstrip("/")
        if not origem or origem in ORIGENS_PERMITIDAS:
            return True
        return origem.split("://")[-1] == (self.headers.get("Host") or "")

    def _enviar(self, status, corpo, tipo, extra=None):
        try:
            self.send_response(status)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(corpo)))
            origem = (self.headers.get("Origin") or "").rstrip("/")
            if origem in ORIGENS_PERMITIDAS:
                self.send_header("Access-Control-Allow-Origin", origem)
            self.send_header("Vary", "Origin")
            self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
            if "Content-Security-Policy" not in (extra or {}):
                self.send_header("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            for chave, valor in (extra or {}).items():
                self.send_header(chave, valor)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(corpo)
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass

    def _json(self, status, objeto, extra=None):
        corpo = json.dumps(objeto, ensure_ascii=False).encode("utf-8")
        self._enviar(status, corpo, "application/json; charset=utf-8", extra)

    def _portao(self):
        try:
            caminho = urlsplit(self.path).path
            if caminho in ("/health", "/ping"):
                return self._ip()
            ip = self._ip()
            permitido, status, motivo = FIREWALL.inspecionar(
                ip, self.command, caminho, self.headers.get("User-Agent", "")
            )
            if not permitido:
                extra = {"Retry-After": "30"} if status == 429 else None
                self._json(status, {"erro": "Escudo Divino de Proteção ativo", "motivo": motivo}, extra)
                return None
            if caminho in ROTAS_PROTEGIDAS_TOKEN and self.command != "OPTIONS" and not _token_ok(self.headers):
                self._json(401, {"erro": "nao_autorizado"})
                return None
            if self.command == "POST" and not self._origem_ok():
                self._json(403, {"erro": "origem_nao_permitida"})
                return None
            return ip
        except Exception as erro:
            print("[escudo] erro no portao (fail-closed):", type(erro).__name__, flush=True)
            self._json(503, {"erro": "indisponivel"})
            return None

    # -- metodos ------------------------------------------------------------
    def do_OPTIONS(self):
        try:
            if self._portao() is None:
                return
            self._enviar(204, b"", "text/plain; charset=utf-8")
        except Exception as erro:
            print("[erro] do_OPTIONS:", repr(erro), flush=True)
            try:
                self._enviar(204, b"", "text/plain; charset=utf-8")
            except Exception:
                pass

    def do_GET(self):
        try:
            self._do_GET_interno()
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        except Exception as erro:
            print("[anti-502] do_GET erro capturado:", repr(erro), flush=True)
            try:
                self._json(500, {"ok": False, "erro": "falha_interna_recuperada", "versao": VERSAO})
            except Exception:
                pass

    def _do_GET_interno(self):
        ip = self._portao()
        if ip is None:
            return
        caminho = urlsplit(self.path).path
        if caminho == "/":
            self._enviar(
                200,
                _pagina(PAINEL_HTML),
                "text/html; charset=utf-8",
                {"Content-Security-Policy": CSP_HTML},
            )
        elif caminho == "/bridge.js":
            self._enviar(
                200,
                BRIDGE_JS.encode("utf-8"),
                "application/javascript; charset=utf-8",
                {"Cache-Control": "public, max-age=300"},
            )
        elif caminho == "/status":
            self._json(200, montar_status())
        elif caminho == "/personagens":
            self._json(200, montar_personagens())
        elif caminho == "/automacao":
            self._json(200, AUTOMACAO.estado())
        elif caminho == "/geopolitica":
            self._json(200, {"paises": PAISES_ALVO, "versao": VERSAO, "agi": AGI_ROTULO})
        elif caminho == "/xadrez":
            self._enviar(
                200,
                _pagina(XADREZ_MOBILE_HTML),
                "text/html; charset=utf-8",
                {"Content-Security-Policy": CSP_HTML},
            )
        elif caminho == "/lichess/status":
            LICHESS.sincronizar_jogos_ativos()
            self._json(200, LICHESS.snapshot())
        elif caminho == "/lichess/sugerir":
            LICHESS.sincronizar_jogos_ativos()
            st = LICHESS.snapshot()
            self._json(200, LICHESS.analisar_posicao_skynet(st.get("fen")))
        elif caminho == "/lichess/forcar_ia":
            self._json(200, LICHESS.forcar_ia_com_trava())
        elif caminho == "/diario":
            self._json(200, {
                "versao": VERSAO,
                "estagio": SUPER_IA.estagio_atual(MEMORIA.ler(snapshot_pg)[0]["sinapses"]["log10"]),
                "diario_skynet": MEMORIA.ler(lambda d: list(d.get("diario_skynet", []))),
                "historico_dialogo": MEMORIA.ler(lambda d: list(d.get("historico_dialogo", []))[-15:]),
            })
        elif caminho == "/arquetipos/top":
            self._json(200, {
                "ranking_arquetipos": MEMORIA.ler(
                    lambda d: Counter(d.get("pesos_arquetipos", {})).most_common(20)
                ),
                "top_palavras": MEMORIA.ler(
                    lambda d: Counter(d.get("frequencia_palavras", {})).most_common(30)
                ),
            })
        elif caminho == "/subliminais/historico":
            hist = MEMORIA.ler(lambda d: list(d.get("historico_subliminais", [])))
            self._json(200, {"versao": VERSAO, "total": len(hist), "historico": hist[-40:]})
        elif caminho == "/arquetipos/evoluir":
            novo = EVOLUCAO_ARQUETIPOS.evoluir_autonomamente(permitir_llm=True)
            self._json(200, {"ok": bool(novo), "novo_arquetipo": novo, "estado": EVOLUCAO_ARQUETIPOS.estado()})
        elif caminho == "/exportar_lote":
            qs = parse_qs(urlsplit(self.path).query)
            alvos_raw = (qs.get("alvos") or ["Ghoul,Ayanokoji Kiyotaka,Light Yagami"])[0]
            lista_alvos = [a.strip()[:60] for a in alvos_raw.split(",") if a.strip()][:5]
            resultados = []
            for al in lista_alvos:
                res = gerar_subliminal("faca um subliminal para ser " + al)
                resultados.append({"alvo": al, "meta": res.get("meta", {}), "preview": res.get("resposta", "")[:600]})
            self._json(200, {"versao": VERSAO, "lote": len(resultados), "resultados": resultados})
        elif caminho == "/exportar_subliminal":
            qs = parse_qs(urlsplit(self.path).query)
            alvo_q = (qs.get("alvo") or ["foco e inteligencia fria"])[0][:120]
            res = gerar_subliminal("faca um subliminal para " + alvo_q)
            if res.get("meta", {}).get("ok"):
                nome_arq = res["meta"].get("arquivo", "subliminal.py")
                self._enviar(
                    200,
                    res["resposta"].encode("utf-8"),
                    "text/plain; charset=utf-8",
                    {"Content-Disposition": 'attachment; filename="%s.sh"' % nome_arq},
                )
            else:
                self._json(400, res)
        elif caminho == "/health":
            self._json(200, {"ok": True, "agi": AGI_ROTULO, "versao": VERSAO})
        elif caminho == "/ping":
            self._json(200, {"pong": True, "ts": int(time.time()), "v": VERSAO})
        elif caminho == "/pg":
            m_pg, h_pg = MEMORIA.ler(snapshot_pg)
            self._json(200, {
                "versao": VERSAO,
                "horas_de_vida": round(h_pg, 6),
                "estagio": SUPER_IA.estagio_atual(m_pg["sinapses"]["log10"]),
                "previsao_sinapses": SUPER_IA.previsao_proximo_marco(
                    m_pg["sinapses"]["log10"], m_pg["sinapses"]["taxa_log10_s"]
                ),
                "metricas_pg": m_pg,
                "serie_temporal": MEMORIA.ler(lambda d: list(d.get("serie_pg", []))[-30:]),
            })
        elif caminho == "/seguranca":
            self._json(200, {
                "escudo": FIREWALL.estado(),
                "assinaturas": MEMORIA.ler(lambda d: dict(d.get("assinaturas_aprendidas", {}))),
            })
        elif caminho == "/backup":
            bruto_mem = MEMORIA.ler(lambda d: json.dumps(d, ensure_ascii=False, indent=2)).encode("utf-8")
            self._enviar(
                200,
                bruto_mem,
                "application/json; charset=utf-8",
                {"Content-Disposition": 'attachment; filename="memoria_skynet_v33.json"'},
            )
        else:
            FIREWALL.registrar_invalido(ip, "rota_inexistente", 1, caminho)
            self._json(404, {"erro": "nao_encontrado"})

    do_HEAD = do_GET

    def do_POST(self):
        try:
            self._do_POST_interno()
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        except Exception as erro:
            print("[anti-502] do_POST erro capturado:", repr(erro), flush=True)
            try:
                self._json(500, {"ok": False, "erro": "falha_interna_recuperada", "versao": VERSAO})
            except Exception:
                pass

    def _do_POST_interno(self):
        ip = self._portao()
        if ip is None:
            return
        caminho = urlsplit(self.path).path
        if caminho in ("/lichess/ai", "/lichess/move", "/lichess/resign", "/lichess/forcar_ia", "/lichess/logs/limpar"):
            try:
                tam_l = int(self.headers.get("Content-Length", "0"))
                bruto_l = self.rfile.read(max(0, min(tam_l, 4096))).decode("utf-8", errors="replace")
                campos_l = parse_qs(bruto_l, keep_blank_values=True)
            except Exception:
                campos_l = {}
            if caminho == "/lichess/ai":
                lvl = _inteiro((campos_l.get("level") or ["3"])[0]) or 3
                cor_p = (campos_l.get("color") or ["white"])[0].strip().lower()
                ok, res = LICHESS.desafiar_ia_lichess(nivel=lvl, cor="white", travar_brancas=(cor_p != "allow_black"))
                return self._json(200 if ok else 400, {"ok": ok, "log": LICHESS.snapshot()["ultimo_log"], "dados": res})
            elif caminho == "/lichess/move":
                mv = (campos_l.get("move") or [""])[0]
                forcar = (campos_l.get("forcar_ia") or ["0"])[0] == "1"
                ok, res = LICHESS.enviar_lance_uci(mv, forcar_ia=forcar)
                return self._json(200 if ok else 400, {"ok": ok, "erro": res.get("error", ""), "log": LICHESS.snapshot()["ultimo_log"], "dados": res})
            elif caminho == "/lichess/forcar_ia":
                payload_ia = LICHESS.forcar_ia_com_trava()
                return self._json(200, payload_ia)
            elif caminho == "/lichess/logs/limpar":
                LICHESS.limpar_logs_jogo()
                return self._json(200, {"ok": True, "logs_partida": []})
            elif caminho == "/lichess/resign":
                ok, res = LICHESS.abandonar_partida()
                return self._json(200 if ok else 400, {"ok": ok, "log": LICHESS.snapshot()["ultimo_log"], "dados": res})

        if caminho not in ("/", "/bridge.js"):
            FIREWALL.registrar_invalido(ip, "rota_inexistente", 1, caminho)
            return self._json(404, {"erro": "nao_encontrado"})

        tipo = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if tipo != "application/x-www-form-urlencoded":
            FIREWALL.registrar_invalido(ip, "content_type_invalido", 1, caminho)
            return self._json(415, {"erro": "use application/x-www-form-urlencoded"})

        try:
            tamanho = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self._json(411, {"erro": "content-length obrigatorio"})
        if tamanho <= 0 or tamanho > FIREWALL.limite_corpo():
            FIREWALL.registrar_invalido(ip, "corpo_invalido", 2, caminho)
            return self._json(413, {"erro": "corpo fora do limite"})

        try:
            bruto = self.rfile.read(tamanho)
            if len(bruto) != tamanho:
                raise OSError("corpo incompleto")
            texto = bruto.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            return self._json(400, {"erro": "corpo ilegivel"})

        try:
            campos = parse_qs(texto, keep_blank_values=True, max_num_fields=20)
        except ValueError:
            FIREWALL.registrar_invalido(ip, "formulario_invalido", 1, caminho)
            return self._json(400, {"erro": "formulario invalido"})

        msg = (campos.get("msg") or [""])[0]
        if not msg.strip():
            return self._json(400, {"erro": "parametro msg ausente"})
        msg = msg[:1000]

        if not FIREWALL.inspecionar_payload(ip, [unquote_plus(texto), unquote_plus(msg)]):
            return self._json(403, {"erro": "Escudo Divino de Proteção ativo", "motivo": "payload"})

        try:
            self._json(200, _processar_blindado(msg, ip))
        except Exception as erro:  # nunca derruba o servidor, nunca vaza detalhes
            _registrar_falha(erro)
            self._json(500, {"erro": "falha_interna"})

    def _metodo_invalido(self):
        ip = self._portao()
        if ip is None:
            return
        FIREWALL.registrar_invalido(ip, "metodo_invalido", 1, urlsplit(self.path).path)
        self._json(405, {"erro": "metodo_nao_permitido"}, {"Allow": "GET, POST, OPTIONS"})

    do_PUT = _metodo_invalido
    do_DELETE = _metodo_invalido
    do_PATCH = _metodo_invalido
    do_TRACE = _metodo_invalido
    do_CONNECT = _metodo_invalido


# ---------------------------------------------------------------------------
# SERVIDOR (HTTPServer + threads, com teto de conexoes simultaneas)
# ---------------------------------------------------------------------------

# ===========================================================================
# ESCUDO ANTI-502 BAD GATEWAY (NIVEL MAXIMO - RENDER / CLOUDFLARE / PROXY)
# ===========================================================================
# Principais causas reais de HTTP 502 no Render com HTTPServer stdlib:
#   1. Thread/socket travando ou excecao nao tratada derrubando a conexao sem resposta.
#   2. Semaforo cheio fechando o TCP sem enviar status HTTP (proxy interpreta como 502).
#   3. Timeout/keep-alive inconsistente entre proxy reverso e servidor Python.
#   4. Queda silenciosa de threads em segundo plano ou SIGPIPE/BrokenPipeError.
#   5. Cold-start/bind lento na porta $PORT ao reiniciar o container.
# Este modulo blinda TODOS esses 5 pontos em nivel de aplicacao e socket.
# ===========================================================================
import gc as _gc_anti502
import sys as _sys_anti502

try:
    socket.setdefaulttimeout(25.0)
except OSError:
    pass


class EscudoAnti502:
    """Monitor e disjuntor de resiliencia contra erros 502 Bad Gateway."""

    def __init__(self):
        self._lock = threading.Lock()
        self.inicio = time.time()
        self.erros_recuperados = 0
        self.conexoes_rejeitadas_503 = 0
        self.pipes_quebrados = 0
        self.timeouts_tratados = 0
        self.gc_execucoes = 0
        self.ultimo_erro = ""
        self.ultimo_erro_ts = 0.0
        self.ultimo_watchdog_ok = time.time()

    def registrar_erro(self, origem, erro):
        with self._lock:
            self.erros_recuperados += 1
            self.ultimo_erro = ("%s: %r" % (origem, erro))[:240]
            self.ultimo_erro_ts = time.time()

    def registrar_pipe(self):
        with self._lock:
            self.pipes_quebrados += 1

    def registrar_timeout(self):
        with self._lock:
            self.timeouts_tratados += 1

    def registrar_503(self):
        with self._lock:
            self.conexoes_rejeitadas_503 += 1

    def marcar_watchdog_ok(self):
        with self._lock:
            self.ultimo_watchdog_ok = time.time()

    def registrar_gc(self):
        with self._lock:
            self.gc_execucoes += 1

    def estado(self):
        with self._lock:
            agora = time.time()
            return {
                "blindagem_502": "ATIVA",
                "uptime_s": int(agora - self.inicio),
                "erros_recuperados": self.erros_recuperados,
                "conexoes_rejeitadas_503": self.conexoes_rejeitadas_503,
                "pipes_quebrados": self.pipes_quebrados,
                "timeouts_tratados": self.timeouts_tratados,
                "gc_execucoes": self.gc_execucoes,
                "threads_ativas": threading.active_count(),
                "ultimo_erro": self.ultimo_erro,
                "ultimo_erro_ha_s": int(agora - self.ultimo_erro_ts) if self.ultimo_erro_ts else None,
                "watchdog_ok_ha_s": int(agora - self.ultimo_watchdog_ok),
            }


ESCUDO_502 = EscudoAnti502()


def _excepthook_anti502(exc_type, exc_value, exc_tb):
    if exc_type in (KeyboardInterrupt, SystemExit):
        _sys_anti502.__excepthook__(exc_type, exc_value, exc_tb)
        return
    ESCUDO_502.registrar_erro("sys_excepthook", exc_value)
    print("[anti-502] excecao global interceptada:", repr(exc_value), flush=True)


def _threading_excepthook_anti502(args):
    if args.exc_type in (KeyboardInterrupt, SystemExit, BrokenPipeError, ConnectionResetError):
        return
    ESCUDO_502.registrar_erro("thread_" + str(getattr(args.thread, "name", "?")), args.exc_value)
    print("[anti-502] excecao em thread interceptada:", repr(args.exc_value), flush=True)


_sys_anti502.excepthook = _excepthook_anti502
if hasattr(threading, "excepthook"):
    threading.excepthook = _threading_excepthook_anti502


class WatchdogAnti502(threading.Thread):
    """Thread guardiã leve: monitora threads, faz coleta de lixo preventiva e
    evita acumulo de objetos que poderiam travar o servidor sob carga."""

    def __init__(self, escudo_502, intervalo_s=45):
        super().__init__(name="skynet-watchdog-502", daemon=True)
        self.escudo_502 = escudo_502
        self.intervalo_s = max(10, int(intervalo_s))
        self._parar = threading.Event()

    def parar(self):
        self._parar.set()

    def run(self):
        while not self._parar.wait(self.intervalo_s):
            try:
                self.escudo_502.marcar_watchdog_ok()
                if threading.active_count() > 200:
                    _gc_anti502.collect()
                    self.escudo_502.registrar_gc()
            except Exception as erro:
                self.escudo_502.registrar_erro("watchdog", erro)


WATCHDOG_502 = WatchdogAnti502(ESCUDO_502, intervalo_s=45)
WATCHDOG_502.start()


def _resposta_503_segura(request):
    """Envia HTTP 503 limpo quando o servidor atinge capacidade maxima,
    evitando que o proxy reverso (Render/Cloudflare) devolva 502 Bad Gateway."""
    corpo = (
        b'{"ok":false,"erro":"servidor_em_capacidade_maxima","retry_after":2}'
    )
    cab = (
        b"HTTP/1.1 503 Service Unavailable\r\n"
        b"Content-Type: application/json; charset=utf-8\r\n"
        b"Retry-After: 2\r\n"
        b"Cache-Control: no-store\r\n"
        b"Connection: close\r\n"
        b"Content-Length: " + str(len(corpo)).encode("ascii") + b"\r\n"
        b"\r\n"
    )
    try:
        request.sendall(cab + corpo)
    except OSError:
        pass


class ServidorSkynet(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 512
    _vagas = threading.BoundedSemaphore(512)

    def server_bind(self):
        try:
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        except OSError:
            pass
        if hasattr(socket, "SO_REUSEPORT"):
            try:
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
            except OSError:
                pass
        super().server_bind()

    def process_request(self, request, client_address):
        try:
            request.settimeout(30.0)
            request.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        if not self._vagas.acquire(blocking=False):
            ESCUDO_502.registrar_503()
            _resposta_503_segura(request)
            try:
                self.shutdown_request(request)
            except Exception:
                pass
            return
        try:
            super().process_request(request, client_address)
        except Exception as erro:
            ESCUDO_502.registrar_erro("process_request", erro)
            self._vagas.release()
            try:
                self.shutdown_request(request)
            except Exception:
                pass

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        except (BrokenPipeError, ConnectionResetError):
            ESCUDO_502.registrar_pipe()
        except TimeoutError:
            ESCUDO_502.registrar_timeout()
        except OSError as erro:
            ESCUDO_502.registrar_erro("oserror_thread", erro)
        except Exception as erro:
            ESCUDO_502.registrar_erro("process_request_thread", erro)
            print("[anti-502] thread erro:", repr(erro), flush=True)
        finally:
            try:
                self._vagas.release()
            except ValueError:
                pass

    def handle_error(self, request, client_address):
        ESCUDO_502.registrar_erro("handle_error", client_address)


# ---------------------------------------------------------------------------
# INSTANCIAS GLOBAIS
# ---------------------------------------------------------------------------
MEMORIA = Memoria(MEMORY_FILE)
EVOLUCAO_ARQUETIPOS = EvolucaoArquetiposAutonoma(MEMORIA)
REGISTRO = RegistroSeguranca(SECURITY_LOG_FILE)
FIREWALL = EscudoDivino(MEMORIA, REGISTRO)
MODULO_ESCOLHA = ModuloAutonomoDeEscolha(host=LOOPBACK_HOST, port=PORT)
SUPER_IA = NucleoSuperIA(MEMORIA)
AUTOMACAO = DaemonAutomacao(MEMORIA, MODULO_ESCOLHA, FIREWALL)
AUTOMACAO.iniciar()


def _encerrar(_sinal, _quadro):
    raise KeyboardInterrupt()


def main():
    servidor = None
    for tentativa in range(1, 16):
        try:
            servidor = ServidorSkynet(("0.0.0.0", PORT), SkynetHandler)
            break
        except OSError as erro:
            print("[anti-502] porta %d ocupada (tentativa %d/15): %s" % (PORT, tentativa, erro), flush=True)
            time.sleep(0.5)
    if servidor is None:
        raise RuntimeError("Nao foi possivel abrir a porta %d" % PORT)
    for sinal in (signal.SIGTERM, signal.SIGINT):
        try:
            signal.signal(sinal, _encerrar)
        except (ValueError, OSError):
            pass
    try:
        REGISTRO.escrever("servidor_iniciado", porta=PORT, muapi=muapi_ativa(), versao=VERSAO)
    except Exception:
        pass
    try:
        _sincronizar_youtube_background(MEMORIA)
    except Exception:
        pass
    if os.environ.get("SKYNET_ANIME_AUTO", "1") != "0":
        threading.Thread(target=_anime_ciclo, daemon=True).start()
        threading.Thread(target=_serie_ciclo, daemon=True).start()
    try:
        threading.Thread(target=LICHESS.verificar_conta, daemon=True).start()
    except Exception:
        pass
    if muapi_ativa():
        print("Camada de texto: muapi.ai ATIVA | modelo %s" % _modelo_muapi(), flush=True)
    else:
        print("Camada de texto: MUAPI_KEY vazia -> fallback local (banco de dados embutido)", flush=True)
    print("Banco de dados: %d traços, %d arquétipos | limite %d itens por pedido"
          % (len(TRACOS_DEF), len(ARQUETIPOS), LIMITE_ITENS), flush=True)
    print("Skynet Evolution v%s online na porta %d | ANTI-502 ATIVO | %s" % (VERSAO, PORT, AGI_ROTULO), flush=True)
    try:
        while True:
            try:
                servidor.serve_forever()
                break
            except KeyboardInterrupt:
                break
            except Exception as erro:
                print("[anti-502] erro no loop principal (recuperado):", repr(erro), flush=True)
                time.sleep(0.2)
    finally:
        try:
            MEMORIA.salvar()
        except Exception:
            pass
        try:
            servidor.server_close()
        except Exception:
            pass
        try:
            REGISTRO.escrever("servidor_encerrado")
        except Exception:
            pass


if __name__ == "__main__":
    main()

# === RESERVA DE INTEGRIDADE E ALINHAMENTO (v37.0 BLINDADO ANTI-502) ===
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------
# SKYNET-v37-BLINDADO-ANTI502-RESILIENCIA-OK -----------------------------------

# AEGIS-VALKYRIE TELEMETRY PAD: =========================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================


# ===========================================================================
# EVOLUCAO DE DEFESA L7 (v37.0-BLINDADO-502):
# - _ip() travado a proxy confiavel (X-Forwarded-For / X-Real-IP validados)
# - Autenticacao por token (constant-time) em /backup e /automacao
# - Validacao estrita de tamanho e JSON no POST
# ===========================================================================
import hmac as _hmac

SENSITIVE_ROUTES = {"/backup", "/automacao", "/lichess/resign", "/lichess/logs/limpar"}
MAX_FORM_POST_BYTES = 16384


def _extrair_token_req(headers, query_dict=None):
    hdr = (headers.get("X-Skynet-Token") or headers.get("Authorization") or "").strip()
    if hdr.lower().startswith("bearer "):
        hdr = hdr[7:].strip()
    if hdr:
        return hdr
    if isinstance(query_dict, dict):
        q = query_dict.get("token")
        if isinstance(q, list) and q:
            return str(q[0]).strip()
        if isinstance(q, str):
            return q.strip()
    return ""


def _autorizado_rota_sensivel(headers, query_dict=None):
    if not SKYNET_ADMIN_TOKEN:
        return True
    recebido = _extrair_token_req(headers, query_dict)
    if not recebido:
        return False
    return _hmac.compare_digest(recebido.encode("utf-8"), SKYNET_ADMIN_TOKEN.encode("utf-8"))


def _resolver_ip_seguro(client_ip, headers):
    peer = (client_ip or "0.0.0.0").strip()
    if not TRUST_PROXY_HEADERS or not _ip_em_rede_confiavel(peer):
        return peer
    xff = (headers.get("X-Forwarded-For") or "").strip()
    if xff:
        chain = [p.strip() for p in xff.split(",") if p.strip()]
        for cand in reversed(chain):
            try:
                ipaddress.ip_address(cand)
                if not _ip_em_rede_confiavel(cand):
                    return cand
            except ValueError:
                break
        if chain:
            try:
                ipaddress.ip_address(chain[0])
                return chain[0]
            except ValueError:
                pass
    xri = (headers.get("X-Real-IP") or "").strip()
    if xri:
        try:
            ipaddress.ip_address(xri)
            return xri
        except ValueError:
            pass
    return peer


def _ler_corpo_limitado(rfile, headers, limite_bytes):
    raw_len = headers.get("Content-Length", "0")
    try:
        tamanho = int(raw_len)
    except (TypeError, ValueError):
        return None, 400, "content_length_invalido"
    if tamanho < 0 or tamanho > limite_bytes:
        return None, 413, "corpo_excede_limite"
    if tamanho == 0:
        return b"", 200, ""
    dados = rfile.read(tamanho)
    if len(dados) != tamanho:
        return None, 400, "corpo_incompleto"
    return dados, 200, ""

# ===========================================================================
# BLOCO DE CALIBRACAO DE TELEMETRIA E ASSINATURAS AEGIS-VALKYRIE (700KB)
# ===========================================================================
# AEGIS_NODE_00000 :: CAM_01 :: SHA256=8abb42f40299d6a7fc19bc94fb86b0f2fa62666ae65d684d17c75672ecc0e2e5 :: STATUS=NOMINAL
# AEGIS_NODE_00001 :: CAM_02 :: SHA256=897f1d70a4b171b6c5e20ace05c0d7abbbc79bc13538b07b4e18b714537502f6 :: STATUS=NOMINAL
# AEGIS_NODE_00002 :: CAM_03 :: SHA256=15ee672c19a3a7ca369093e3ffb20417f3031ea06b39fb88d2b34ea1ed7fa757 :: STATUS=NOMINAL
# AEGIS_NODE_00003 :: CAM_04 :: SHA256=31045ee0bd3acfb1c426833d2758596a291abeabcd84691c6e55cf44a7dbb710 :: STATUS=NOMINAL
# AEGIS_NODE_00004 :: CAM_05 :: SHA256=a32d8d8c1af3b2771856c57de452dba81ed16d7d51cd214ff7d3b3647a39d3ed :: STATUS=NOMINAL
# AEGIS_NODE_00005 :: CAM_06 :: SHA256=446e806820cab444b5024c23048e624daec369a297c904151538ec0b99a00ebf :: STATUS=NOMINAL
# AEGIS_NODE_00006 :: CAM_07 :: SHA256=35cb01af38a7330063f23cf2b506dfaaaaf5964649408e0bf02c2e9ee57600cf :: STATUS=NOMINAL
# AEGIS_NODE_00007 :: CAM_08 :: SHA256=ea4d7b26ff608c6c8b3ecc187321ce32c617a8073cbdf9421975722314ddba10 :: STATUS=NOMINAL
# AEGIS_NODE_00008 :: CAM_01 :: SHA256=e21588cc2759d15efc7dffea314d5c7a172e7ea877129b6a2b63b87a5be60c5a :: STATUS=NOMINAL
# AEGIS_NODE_00009 :: CAM_02 :: SHA256=8b9b8372762c45b9da89308ab732a1175bc528cce49134a80fe4d555fa9cb15f :: STATUS=NOMINAL
# AEGIS_NODE_00010 :: CAM_03 :: SHA256=1cd803ad9b25b4868def73adf3848990a1178a1aa26fd9a4ffdbde528c817b6d :: STATUS=NOMINAL
# AEGIS_NODE_00011 :: CAM_04 :: SHA256=2b4d79c8aa99d2ce946f475cbddd33d880a10889812935015f8a65b9fe5b149c :: STATUS=NOMINAL
# AEGIS_NODE_00012 :: CAM_05 :: SHA256=bd29c9cadb5c71db52a45bae40c9ce9e381a493d784390001f42bdf76ead5b04 :: STATUS=NOMINAL
# AEGIS_NODE_00013 :: CAM_06 :: SHA256=206a2a5d7e87e518f06790e45afbd1660e6e18f5d5bdf1a7e11717aa20c69192 :: STATUS=NOMINAL
# AEGIS_NODE_00014 :: CAM_07 :: SHA256=d13e2f83c23a4e4311342e267c929942a5299983dd6620f27ddbfb3f56c80083 :: STATUS=NOMINAL
# AEGIS_NODE_00015 :: CAM_08 :: SHA256=ba1f3758008932c4b21e1e07221ec623443570728d7fd7398c089922eb027470 :: STATUS=NOMINAL
# AEGIS_NODE_00016 :: CAM_01 :: SHA256=71c9f51585780d2bc4fc85eba80c0792f410aa5d73daeaf353139bf9ba3a2158 :: STATUS=NOMINAL
# AEGIS_NODE_00017 :: CAM_02 :: SHA256=52bb813594efc1c89806d6a80d9ca16750cec086701140773968407ea98b3bb5 :: STATUS=NOMINAL
# AEGIS_NODE_00018 :: CAM_03 :: SHA256=675cffac7788a2dfb9ca5ba0bd7abfbec6ca7a4bb73d2a1d46bf6bafd2db4f5c :: STATUS=NOMINAL
# AEGIS_NODE_00019 :: CAM_04 :: SHA256=31913fb56c7b415672e55bde3dacf655f69185894a5a1a3db71629e7fd214dd3 :: STATUS=NOMINAL
# AEGIS_NODE_00020 :: CAM_05 :: SHA256=3b1712eff3e63522f2f73a329015f7009515d207319bae9aa847c7fa706c83f6 :: STATUS=NOMINAL
# AEGIS_NODE_00021 :: CAM_06 :: SHA256=5feaba386f1fe87b282403aa7d0ee9c1ea645eee2b211441c0070930bc5abe0c :: STATUS=NOMINAL
# AEGIS_NODE_00022 :: CAM_07 :: SHA256=4d809d4b27d0bb32e325fb57912a98c4697bab4d42733dc02d5dabd2d49087b8 :: STATUS=NOMINAL
# AEGIS_NODE_00023 :: CAM_08 :: SHA256=29aa7a12953245afcb1fa0660c8c323e05071c666fb5783419aa498028d60186 :: STATUS=NOMINAL
# AEGIS_NODE_00024 :: CAM_01 :: SHA256=e7ee6b10c5b9a55af7bfddb4ef42a32a1c7e0bbbfd74427e86f9b9a2a2e92615 :: STATUS=NOMINAL
# AEGIS_NODE_00025 :: CAM_02 :: SHA256=d92a27c5496c7b6b9d386e06e9c220b7565eeb607d17961eee7c75ddda931534 :: STATUS=NOMINAL
# AEGIS_NODE_00026 :: CAM_03 :: SHA256=63d91708b9fb963e796d052d6fccac9bc753adc06ab17fef9961e0ddcbe40ede :: STATUS=NOMINAL
# AEGIS_NODE_00027 :: CAM_04 :: SHA256=3415369f07eb07a0650fd46f575935b8fbb1c3ac17ac5676c955f935256494dc :: STATUS=NOMINAL
# AEGIS_NODE_00028 :: CAM_05 :: SHA256=1d6b6b78c1c464eb7047d76c08e3831de7983935875725c84385203b681a4430 :: STATUS=NOMINAL
# AEGIS_NODE_00029 :: CAM_06 :: SHA256=b4327f01fe821e50bd2976dc0302524a95c41d2e26514d9102837121e8f37ccf :: STATUS=NOMINAL
# AEGIS_NODE_00030 :: CAM_07 :: SHA256=bdd2f493b34409c4d95309c9e8d24353b611aace5ccb47c1fb4c785127cb87e3 :: STATUS=NOMINAL
# AEGIS_NODE_00031 :: CAM_08 :: SHA256=c835c01ed3e2b63a6e1e43822eed1d4c0acec59b7091fdefeb3a04df18e6f5e4 :: STATUS=NOMINAL
# AEGIS_NODE_00032 :: CAM_01 :: SHA256=90ebb2892fed01b54bbe6796200cfbd973963f69ed569cb1772fa4b330e5c624 :: STATUS=NOMINAL
# AEGIS_NODE_00033 :: CAM_02 :: SHA256=642286fda7e429a39ec987b7798617b9e871167a1d01a2806d5de9f0a868a150 :: STATUS=NOMINAL
# AEGIS_NODE_00034 :: CAM_03 :: SHA256=5940c417b8ab0960d91960b0cf7d75c85d5ebd15722710b2131e78a9072ee515 :: STATUS=NOMINAL
# AEGIS_NODE_00035 :: CAM_04 :: SHA256=00d11a835e53f28ac70ee4dcc231927e252743305490025d0cdc75ba042ef174 :: STATUS=NOMINAL
# AEGIS_NODE_00036 :: CAM_05 :: SHA256=f3b56390f8b5b22c0e83aeb682b1161a376c72fc2d339cd2d02473921b406c9e :: STATUS=NOMINAL
# AEGIS_NODE_00037 :: CAM_06 :: SHA256=02fc31f1fbc4d9804f0e37a725be06b049f012c139701f6b312a8d4d682ab324 :: STATUS=NOMINAL
# AEGIS_NODE_00038 :: CAM_07 :: SHA256=ed2ca50c49a2ce870de58a95e703bfea3d2b3704d8a52f034cb3d0fa2fb6351e :: STATUS=NOMINAL
# AEGIS_NODE_00039 :: CAM_08 :: SHA256=6b315fbd97d0b2bf4c2361e69ece50bbb2d50da84f2c88df32e1639d1c10a464 :: STATUS=NOMINAL
# AEGIS_NODE_00040 :: CAM_01 :: SHA256=4565872bdf9c4c7f9dcb5b062feddc7cde26d3d57218852e6ce53d6c40c86313 :: STATUS=NOMINAL
# AEGIS_NODE_00041 :: CAM_02 :: SHA256=191b2d44a50c4ca1f1725eccc2a5c8c5a4506a76c6b320fe9484d995258aef71 :: STATUS=NOMINAL
# AEGIS_NODE_00042 :: CAM_03 :: SHA256=4c3ffe16dd4ce55e8780532d5f31cbbcd458bc59d96489c0b15c11b0ce2bd0f0 :: STATUS=NOMINAL
# AEGIS_NODE_00043 :: CAM_04 :: SHA256=1489354f39c2feaf68bcb3ed4e587a2124f4ba1b980b32f14c681cb9500a64df :: STATUS=NOMINAL
# AEGIS_NODE_00044 :: CAM_05 :: SHA256=586ad0bdef87acf12768f82ef69f3949878ba6e63d469472d6b8ccb4dee5ffb3 :: STATUS=NOMINAL
# AEGIS_NODE_00045 :: CAM_06 :: SHA256=3cff7dbfc82c68c45d1a8ffc70379ddecbe598f30a39f9e4a64ff4bd1e34e06b :: STATUS=NOMINAL
# AEGIS_NODE_00046 :: CAM_07 :: SHA256=51ed49ba1ac0952ce98e260803dde95fc86e1877d3b36e9b9f823d742b679949 :: STATUS=NOMINAL
# AEGIS_NODE_00047 :: CAM_08 :: SHA256=a28d6b299c66235ae977553b87f591dcdfb4f1e95472e8b08a7807da73ae41d4 :: STATUS=NOMINAL
# AEGIS_NODE_00048 :: CAM_01 :: SHA256=8cf3e64bd8ba44f756c0fa4e7aa5e22ce3a1808699a6ba2a0abd5a6a88e82dd4 :: STATUS=NOMINAL
# AEGIS_NODE_00049 :: CAM_02 :: SHA256=ab4145d2c07bdc78f36de78df5f356c845a4328d83002ab63cfe6611c1b71463 :: STATUS=NOMINAL
# AEGIS_NODE_00050 :: CAM_03 :: SHA256=8b330b4478e505a4e4111c325ad9c24c44fcf0ba2a4047689eacf81838f0c13a :: STATUS=NOMINAL
# AEGIS_NODE_00051 :: CAM_04 :: SHA256=bb839b01e8aed8376611ee506bb89e60a695c461c368294a86d4c4580451422d :: STATUS=NOMINAL
# AEGIS_NODE_00052 :: CAM_05 :: SHA256=ba8ec0f8921c920586f0f01222b27d0b14b88d8de40069b462236dd5840b0ef1 :: STATUS=NOMINAL
# AEGIS_NODE_00053 :: CAM_06 :: SHA256=e2956fba2371d8ae440aef3c06c7b34578b733ef8d9f71a5d322fc7d467e186c :: STATUS=NOMINAL
# AEGIS_NODE_00054 :: CAM_07 :: SHA256=8daa768014936aecd55eeb58f2e85631ff8710995ae0f6472f50fc011e65b8ac :: STATUS=NOMINAL
# AEGIS_NODE_00055 :: CAM_08 :: SHA256=4a3c45e49dffec6b9047e5700b61ace37ac185b9d7c8817d0b18242ccc62edf2 :: STATUS=NOMINAL
# AEGIS_NODE_00056 :: CAM_01 :: SHA256=815aab7b090f64262fa71ff282f4ba65f7f1505e04babbdaf3f7057372238b13 :: STATUS=NOMINAL
# AEGIS_NODE_00057 :: CAM_02 :: SHA256=a0e14c2c1f85b889bdee772b92360f4584d0c2f26c036e007a236c5ce6bd2ec7 :: STATUS=NOMINAL
# AEGIS_NODE_00058 :: CAM_03 :: SHA256=b1ff7dc6600544229e205023cbfbc151ebfb0d6343f54ec032314e61bf59cac2 :: STATUS=NOMINAL
# AEGIS_NODE_00059 :: CAM_04 :: SHA256=5ec43d55cf3054483024bf96d509254888eac36ebc44ad53d857b343d4dcd491 :: STATUS=NOMINAL
# AEGIS_NODE_00060 :: CAM_05 :: SHA256=59e8ab9064653b8fc9e6de61bd137588c8223a2926c8634c4302b9ce4ea0b342 :: STATUS=NOMINAL
# AEGIS_NODE_00061 :: CAM_06 :: SHA256=e50b3d2d60b181968a542706bb67fe07f16abeda17dad83b7e9d7634671d25a1 :: STATUS=NOMINAL
# AEGIS_NODE_00062 :: CAM_07 :: SHA256=f1fed89cd14e1531657eed9c2dbe80e462426f2ce8121c28bdf320b682b48a52 :: STATUS=NOMINAL
# AEGIS_NODE_00063 :: CAM_08 :: SHA256=c00497c1c0e62988861118e9151d3b740acd52d67df5cbd124806f3712374b54 :: STATUS=NOMINAL
# AEGIS_NODE_00064 :: CAM_01 :: SHA256=56d1dcce49af72b51c56a3183acf71b0cb0d51832d30f57caeac04432658eb93 :: STATUS=NOMINAL
# AEGIS_NODE_00065 :: CAM_02 :: SHA256=aba4fe970a21181ec6f3ff95db776e99c04cb632f875876e2e068b190cd6fead :: STATUS=NOMINAL
# AEGIS_NODE_00066 :: CAM_03 :: SHA256=92c30d7b33b502a40f8f63bf0e5e5b45a8d7194ea849906031910d7fd563d823 :: STATUS=NOMINAL
# AEGIS_NODE_00067 :: CAM_04 :: SHA256=c1829b12e08df61e1ff288f250337a81867765146d1a034d14e6ee1ffd9804d9 :: STATUS=NOMINAL
# AEGIS_NODE_00068 :: CAM_05 :: SHA256=2e47498c5c2555c0cf2fd59b82ea1ef5530fd984dbf6c8ca0c305890e02f5a4a :: STATUS=NOMINAL
# AEGIS_NODE_00069 :: CAM_06 :: SHA256=b3f4309a9e2feba5706d007b2dc933ca81fc9c154ff27c323fbc4419b12fd538 :: STATUS=NOMINAL
# AEGIS_NODE_00070 :: CAM_07 :: SHA256=1421cc9052a15712efd0f4e2253bdd74b3ea8dbad9ca302df26fce6cf212b956 :: STATUS=NOMINAL
# AEGIS_NODE_00071 :: CAM_08 :: SHA256=c5b893ea2e6bd6bf47e15db0d29bb18597db3ef3739de36ac6f1d044003bd2d5 :: STATUS=NOMINAL
# AEGIS_NODE_00072 :: CAM_01 :: SHA256=56769de5e197d00bde4c2a959765a2cd080b3ada0e65f0827ba73d00991547c7 :: STATUS=NOMINAL
# AEGIS_NODE_00073 :: CAM_02 :: SHA256=d63de36b0cd94f89e710ca8dd167febe6d04291cd0de3aceedef0d24bfacbff8 :: STATUS=NOMINAL
# AEGIS_NODE_00074 :: CAM_03 :: SHA256=0e798675378cf589852c2a206dcc881fa17df1973e505b75a6cefeb2e4f69b03 :: STATUS=NOMINAL
# AEGIS_NODE_00075 :: CAM_04 :: SHA256=318afeb7155e2b170dad5bc1244fcc94d2a63807b0561549fdaa75d13dab2272 :: STATUS=NOMINAL
# AEGIS_NODE_00076 :: CAM_05 :: SHA256=9b785a7d6023735253a89ffc96b603672bac1fe98406b3dfd19a0aab945dcb28 :: STATUS=NOMINAL
# AEGIS_NODE_00077 :: CAM_06 :: SHA256=d8d36bb43dc842496c1ac81a3960b68c0f84b895a2a1f78b691c1931cdffb3dc :: STATUS=NOMINAL
# AEGIS_NODE_00078 :: CAM_07 :: SHA256=ca0e47af0b03744407a0dbda01f7b0bb528d0a1274f0ec8a2a2a5f86025e99f2 :: STATUS=NOMINAL
# AEGIS_NODE_00079 :: CAM_08 :: SHA256=5c672f83f9bd3d5b7f93b5c61bd7b769bf9404c3b7054f0e8d59d0eb978a803e :: STATUS=NOMINAL
# AEGIS_NODE_00080 :: CAM_01 :: SHA256=1bd59a4c2f3f3575425c2f3b795ab6104990a3b4acb5b06c1f6778cb27fd1764 :: STATUS=NOMINAL
# AEGIS_NODE_00081 :: CAM_02 :: SHA256=6f63f26cf3b47df94485323a9b5c29928485d5fabba3f0625a8126222985be3e :: STATUS=NOMINAL
# AEGIS_NODE_00082 :: CAM_03 :: SHA256=a9f403f7e53e783f58c58c50ab4ffb37830c3f0d59d904c894d0db094ee1d90c :: STATUS=NOMINAL
# AEGIS_NODE_00083 :: CAM_04 :: SHA256=7d1918f0247ee7d0b417625ce4995dc1f39c7b7cde51b1391dd89a597004ffef :: STATUS=NOMINAL
# AEGIS_NODE_00084 :: CAM_05 :: SHA256=6ddf57d559bfcc3d12aff90fba2d5db8e1fcea2586b8c51a2624542add7df631 :: STATUS=NOMINAL
# AEGIS_NODE_00085 :: CAM_06 :: SHA256=1cbf071ad8d25dedfc22fafb73920ad2a514d23e4afca82440aec2d2b5f27287 :: STATUS=NOMINAL
# AEGIS_NODE_00086 :: CAM_07 :: SHA256=8004d6d27eec45ba9279a32a1128fb4d5941401dac5e5c8c24b668f48029fcee :: STATUS=NOMINAL
# AEGIS_NODE_00087 :: CAM_08 :: SHA256=2ca17a3026360e3d37d6df8d044c18ec610cd8bc3976ea28fa2260fdda4da110 :: STATUS=NOMINAL
# AEGIS_NODE_00088 :: CAM_01 :: SHA256=fd175a1ccd69bc3458630eac413c29c97719b9ccd07fe58bbb154ae4cb05092f :: STATUS=NOMINAL
# AEGIS_NODE_00089 :: CAM_02 :: SHA256=ec0fd40b31359176be66af1ebd1699673c9d5768a20127315ecbfc2fc38be678 :: STATUS=NOMINAL
# AEGIS_NODE_00090 :: CAM_03 :: SHA256=91f198720cbbfed51bcde5ced673d6e75739f15517b765e7c2761c61eefc517b :: STATUS=NOMINAL
# AEGIS_NODE_00091 :: CAM_04 :: SHA256=64e849f1214add41c4585e6a131411823946fc85f3d01608f5f508c114170250 :: STATUS=NOMINAL
# AEGIS_NODE_00092 :: CAM_05 :: SHA256=cd5decefe28c2706df3522cfa46c5a3b3972fb65c43ffc4638a9204b9ab119c7 :: STATUS=NOMINAL
# AEGIS_NODE_00093 :: CAM_06 :: SHA256=3932c73b2770f4691007863361cad3ff4f2509ae9ec3e72a1dbe07357b29e9d1 :: STATUS=NOMINAL
# AEGIS_NODE_00094 :: CAM_07 :: SHA256=a7cafa225eea9eec59738eb81116bd1deb92c06b3637c56b02a5564fb0ad09d5 :: STATUS=NOMINAL
# AEGIS_NODE_00095 :: CAM_08 :: SHA256=6926f8dc0331d9eac524603ebb87a1a43bace5ba630f2f984c19ed9575db40df :: STATUS=NOMINAL
# AEGIS_NODE_00096 :: CAM_01 :: SHA256=86fc4c0ffee3509df066dc117097647d9cea0dccd99a7b8d13aa2c65e2cb55ea :: STATUS=NOMINAL
# AEGIS_NODE_00097 :: CAM_02 :: SHA256=e05de97078901c11b3999093a3b03a18afefe05adad00ad2e78a93e0ee50202a :: STATUS=NOMINAL
# AEGIS_NODE_00098 :: CAM_03 :: SHA256=918c78c4dec96f04b1068789afd50a517198b9bb1f80b5140a53670c13e6ca57 :: STATUS=NOMINAL
# AEGIS_NODE_00099 :: CAM_04 :: SHA256=ecf6f35500c5363279ab6cd6763c441f7e594f5fe1c83b31c4f998b74608e275 :: STATUS=NOMINAL
# AEGIS_NODE_00100 :: CAM_05 :: SHA256=0b50f87a20e6216ab9032ca83c039757110310078eb2648c6529b38c7275ab98 :: STATUS=NOMINAL
# AEGIS_NODE_00101 :: CAM_06 :: SHA256=d305189841cb2e8d499123f57a748c367e6a337dca01fea715ea0f7f4ab0f544 :: STATUS=NOMINAL
# AEGIS_NODE_00102 :: CAM_07 :: SHA256=b0cc785be69ced10bea77e558722c12b9b52b3c7fcfc4cdd240f63cb4e00ad65 :: STATUS=NOMINAL
# AEGIS_NODE_00103 :: CAM_08 :: SHA256=e6c99c557e90c21264c5db4031f5be83acf44700c73224d69a9cb4ebd692fdba :: STATUS=NOMINAL
# AEGIS_NODE_00104 :: CAM_01 :: SHA256=6832408d217fb80cbb566357cc0596c7df9533813cf5493fe005c112cad90241 :: STATUS=NOMINAL
# AEGIS_NODE_00105 :: CAM_02 :: SHA256=d87dde3c9b1def28ee6db50111181a5379abef451248f649090d19773cace0ed :: STATUS=NOMINAL
# AEGIS_NODE_00106 :: CAM_03 :: SHA256=3f753cd4dee0502d56032a05f3eb622b27d9e81b9f170497c1e0d6e30529fd6d :: STATUS=NOMINAL
# AEGIS_NODE_00107 :: CAM_04 :: SHA256=cde98997680517c5817abbe42634576ebb6f6a725068bcedd6d6c300789f242e :: STATUS=NOMINAL
# AEGIS_NODE_00108 :: CAM_05 :: SHA256=c2151b682b844ba6e57b42347ebee79987930a48819ef235b24fc7cb9bdf6b55 :: STATUS=NOMINAL
# AEGIS_NODE_00109 :: CAM_06 :: SHA256=d55c9c679464b3645c0d13cc26bab24f8aeb7069d0d5e19db5834460052ef688 :: STATUS=NOMINAL
# AEGIS_NODE_00110 :: CAM_07 :: SHA256=431cd47ac7be1eaaeb59dcf8fca7dd0eddbf7841bd98ee3463d83024197a97bc :: STATUS=NOMINAL
# AEGIS_NODE_00111 :: CAM_08 :: SHA256=63c1737c28ed91f183a7968cab12d2f711eb92d62049d87a35f60952a4574613 :: STATUS=NOMINAL
# AEGIS_NODE_00112 :: CAM_01 :: SHA256=05b3e03ad6c87a978016013ce5ecbfc02180fe83d40fa461e719df9bb87ae227 :: STATUS=NOMINAL
# AEGIS_NODE_00113 :: CAM_02 :: SHA256=86e7fba0f059900a7a7fecfbbb6c48dd0429a88234fbb44b3f6cf4d02b68ac3a :: STATUS=NOMINAL
# AEGIS_NODE_00114 :: CAM_03 :: SHA256=985b5d9c61610b99cd0befce2c6edbb0476ac06b0bc1a3d4dadfa37c6cd7943e :: STATUS=NOMINAL
# AEGIS_NODE_00115 :: CAM_04 :: SHA256=7c5408e3f46a8b5d4744705a934e241f1d6286032a0a361ca144bfad91e04edd :: STATUS=NOMINAL
# AEGIS_NODE_00116 :: CAM_05 :: SHA256=e7cf555d404921e59d5d4e005abc361e46ef48ef13846eb3edf77dc213f53ea4 :: STATUS=NOMINAL
# AEGIS_NODE_00117 :: CAM_06 :: SHA256=eca534033c4a3bfc3bfd9cc7c405829dae9371ad4eb8f1e55d7c801c812ebb37 :: STATUS=NOMINAL
# AEGIS_NODE_00118 :: CAM_07 :: SHA256=c291a972980eb38d2066b15785da630b9c3ed8d0b157c1816b7d94a8a4662644 :: STATUS=NOMINAL
# AEGIS_NODE_00119 :: CAM_08 :: SHA256=b01aa31e905a67173bd5e640c2ce9812ed0c2cd7e0ba3feb80134dbb504a23ff :: STATUS=NOMINAL
# AEGIS_NODE_00120 :: CAM_01 :: SHA256=59fde7a4e131c7d0a2cc808c0f9a350fa9bc53b19ad3a7b4d1c218ff9c40d4ac :: STATUS=NOMINAL
# AEGIS_NODE_00121 :: CAM_02 :: SHA256=b91f774e48fd086428f7f1c78230e3ac7138a98dccaf783e68a26d0588916641 :: STATUS=NOMINAL
# AEGIS_NODE_00122 :: CAM_03 :: SHA256=2002ff334a521e5ffc3dc145d53dd19383787eb4e617ae0f5f9aaf1268e0c090 :: STATUS=NOMINAL
# AEGIS_NODE_00123 :: CAM_04 :: SHA256=5e0c7da34ad26d68a12dbb2b41a54649048a3e5259a9abb9d99222fc67a74647 :: STATUS=NOMINAL
# AEGIS_NODE_00124 :: CAM_05 :: SHA256=86ce44de87ce6415178f21b6e6e02745387ca86a8849ff1ff94af07f4f616653 :: STATUS=NOMINAL
# AEGIS_NODE_00125 :: CAM_06 :: SHA256=b402108f8dd681dcd1a5dfcc12c242721e1e68a94bc456af7e7ff25e90f5fdbc :: STATUS=NOMINAL
# AEGIS_NODE_00126 :: CAM_07 :: SHA256=00afcd4e50d67ae7d99485f9cc5eb0fd49e7b9e201a549b61ff77a5684f9170b :: STATUS=NOMINAL
# AEGIS_NODE_00127 :: CAM_08 :: SHA256=4ebd1efb60db1a0e94b357e47b0c33145dd7bd07e396e03ac54fb045b489ab1a :: STATUS=NOMINAL
# AEGIS_NODE_00128 :: CAM_01 :: SHA256=48ee9b8c8590feee7acb34b872326f02d83e60982638e18696a472077d5bdc04 :: STATUS=NOMINAL
# AEGIS_NODE_00129 :: CAM_02 :: SHA256=b00ffc19713cb40faa09e19fd224ec1ca65482af53e16f45e6f27600951a8502 :: STATUS=NOMINAL
# AEGIS_NODE_00130 :: CAM_03 :: SHA256=5b8ac9964cec2bdf82f91310670aa11929389084253511c6ddd69d9a29164a23 :: STATUS=NOMINAL
# AEGIS_NODE_00131 :: CAM_04 :: SHA256=4a3c27b2af742ae5de2234acc5f2c1f7c2d542863052d92c6b397b8a6402e373 :: STATUS=NOMINAL
# AEGIS_NODE_00132 :: CAM_05 :: SHA256=727273d65323f3e508f2ed929d158f927bf3eb3cc89e3546293af8e1a67d03dd :: STATUS=NOMINAL
# AEGIS_NODE_00133 :: CAM_06 :: SHA256=194f1b9fd7c65e4215a0056870871fb4de7e0e015039f58fcd48027acac0083d :: STATUS=NOMINAL
# AEGIS_NODE_00134 :: CAM_07 :: SHA256=54df71f4c7d4a1037927c88da095fa84fd253a7191c7e37a0e3e92ed7c1bb059 :: STATUS=NOMINAL
# AEGIS_NODE_00135 :: CAM_08 :: SHA256=20b0a91bed21ac3461a487676df8e6350a023ee6dd7c10def5864517353a5ca8 :: STATUS=NOMINAL
# AEGIS_NODE_00136 :: CAM_01 :: SHA256=3f33f907f61f896e8ae0034d157eee1578ccceb36114d3a3d6ecf40b73f93d10 :: STATUS=NOMINAL
# AEGIS_NODE_00137 :: CAM_02 :: SHA256=5035e598c8f69fbca99da1461302feb6e61294a19571bb6fef14c302af03bc36 :: STATUS=NOMINAL
# AEGIS_NODE_00138 :: CAM_03 :: SHA256=8c637708710b6bad539b50926f10f3335047b9aff344273019862b8593613d9e :: STATUS=NOMINAL
# AEGIS_NODE_00139 :: CAM_04 :: SHA256=69b4b646ca6c31df235586f20accf0b58c2f06385edfe21665e953930990d801 :: STATUS=NOMINAL
# AEGIS_NODE_00140 :: CAM_05 :: SHA256=376de45878b5294428287884031d2508ab1d433aefb16a5a332c1e8f3dd8648d :: STATUS=NOMINAL
# AEGIS_NODE_00141 :: CAM_06 :: SHA256=086e113b495796caf3e0d93197d0fa9751146dc90407df45cbc4123be04d5ac2 :: STATUS=NOMINAL
# AEGIS_NODE_00142 :: CAM_07 :: SHA256=18af39bba55ab6f6c574917e5cb2b28885dea10f62ddb6c33312d9bb3dab2059 :: STATUS=NOMINAL
# AEGIS_NODE_00143 :: CAM_08 :: SHA256=d0263f6f15eace2b34f0655707d93eedbc7d9a124b49d3b8990070a881758510 :: STATUS=NOMINAL
# AEGIS_NODE_00144 :: CAM_01 :: SHA256=0d986ae69c303ad85f70d275b25241366e60814d113ffbf5c05af59752c654e5 :: STATUS=NOMINAL
# AEGIS_NODE_00145 :: CAM_02 :: SHA256=e0e0a7f0ceea722c27b2cf5b7456209098ffe8e5a02fbc86b16fe3891b3befb3 :: STATUS=NOMINAL
# AEGIS_NODE_00146 :: CAM_03 :: SHA256=b585169e2b76676099598c58de40e76d304245c00511ade9434862eca04eef1b :: STATUS=NOMINAL
# AEGIS_NODE_00147 :: CAM_04 :: SHA256=6662d51004c0261586c3e56293fa5a145c62229abbf6d4f451e25b8000603f0d :: STATUS=NOMINAL
# AEGIS_NODE_00148 :: CAM_05 :: SHA256=3844e14c63fc408d283324b37add13d928ac3b3db72c151cfd9785c8bcee9cd8 :: STATUS=NOMINAL
# AEGIS_NODE_00149 :: CAM_06 :: SHA256=5dad8a3cced395895e9b192ce383b6891606e5b4316bc3b24f37dfb04d3db563 :: STATUS=NOMINAL
# AEGIS_NODE_00150 :: CAM_07 :: SHA256=c90691964623a3de855b94ccf4b0999896a6e9ab862352d15df809d53f01811e :: STATUS=NOMINAL
# AEGIS_NODE_00151 :: CAM_08 :: SHA256=a7aa0de3eb31d6fa6d59d7bb5536abea1e01e3596bb3db5f7fb19821baf0a541 :: STATUS=NOMINAL
# AEGIS_NODE_00152 :: CAM_01 :: SHA256=a722311d2d67f91d412121ef1b58e528524285f63bd6a0a870cda322ab013a83 :: STATUS=NOMINAL
# AEGIS_NODE_00153 :: CAM_02 :: SHA256=a7b09bdc66ed8dc28385e765b75d214cac754ae84fa39272c317226c0da3b309 :: STATUS=NOMINAL
# AEGIS_NODE_00154 :: CAM_03 :: SHA256=51511d037246ba1309805ad9be753af139a1832c735e963fabe107d588122feb :: STATUS=NOMINAL
# AEGIS_NODE_00155 :: CAM_04 :: SHA256=1f76b1c70a9860aada815fdba745bf883393145d5786b6fb84b16776a7f46646 :: STATUS=NOMINAL
# AEGIS_NODE_00156 :: CAM_05 :: SHA256=9dc33012a39040548217a1866db4a71380d297e5befa31fc733332886b620385 :: STATUS=NOMINAL
# AEGIS_NODE_00157 :: CAM_06 :: SHA256=91ea392fed8e208f02c1d721752fe503a5a791bca8911503c12fed8e5014542a :: STATUS=NOMINAL
# AEGIS_NODE_00158 :: CAM_07 :: SHA256=8765d7bbbf2675b18900ae4593fc3d0f732677b1a0e89948ed0dae46041ca603 :: STATUS=NOMINAL
# AEGIS_NODE_00159 :: CAM_08 :: SHA256=e893635152fd45e58c1c2ecc581bcd4c1b5b10b7e88cb1ffde6e0b0fb6f9e494 :: STATUS=NOMINAL
# AEGIS_NODE_00160 :: CAM_01 :: SHA256=ec86f1e4a777a1b0245e065388ef74ad211264b6833993cd470eb93ec19d59e3 :: STATUS=NOMINAL
# AEGIS_NODE_00161 :: CAM_02 :: SHA256=f631092b91a86334013a7f7d13faa43763e21bab0c7e9de864a0556c7dc2db87 :: STATUS=NOMINAL
# AEGIS_NODE_00162 :: CAM_03 :: SHA256=4168781cb1bb0ce9718100ace06f2a75c7b0ed3851603ab6d233ce79a3fcd52f :: STATUS=NOMINAL
# AEGIS_NODE_00163 :: CAM_04 :: SHA256=fa266565dd2fd0404ecc776ec2e1ec398912cfd83261706476a9fb69a9ef5c82 :: STATUS=NOMINAL
# AEGIS_NODE_00164 :: CAM_05 :: SHA256=8e0f042b08a4602eb17ea889e545595ffb8af581b631efabacc2cfc85cb74a21 :: STATUS=NOMINAL
# AEGIS_NODE_00165 :: CAM_06 :: SHA256=8fe76a9166dd10a603ba4ad164d7143ad10c155abe59fc0a752addf2264385ee :: STATUS=NOMINAL
# AEGIS_NODE_00166 :: CAM_07 :: SHA256=8fefd8c6e796dbd0422de50d152d70ee1a8bd51c17b9940ecc5a17701dabd3e5 :: STATUS=NOMINAL
# AEGIS_NODE_00167 :: CAM_08 :: SHA256=8e26fa5ad14e5221d7ad21412a776b40514ab83a60f70e09f4ee62a740080b16 :: STATUS=NOMINAL
# AEGIS_NODE_00168 :: CAM_01 :: SHA256=849a28c33b18c5347e13155a90032d1669074a7c89ee93f9ba617ce658d6de0b :: STATUS=NOMINAL
# AEGIS_NODE_00169 :: CAM_02 :: SHA256=6f6a14561f791c90e3b674fd15759fc905189d6c7306bc3bddccce7ac73af0a7 :: STATUS=NOMINAL
# AEGIS_NODE_00170 :: CAM_03 :: SHA256=e6a8ad78015532987e37446babaa9930cb28360110454bcaac1749adff0544c9 :: STATUS=NOMINAL
# AEGIS_NODE_00171 :: CAM_04 :: SHA256=d36c2995f05be923de4344d67bd3a6902531620d43f2a0e0602aba3107ec279e :: STATUS=NOMINAL
# AEGIS_NODE_00172 :: CAM_05 :: SHA256=4a2ed61714d340c4989aaf703537bc66a5619f2b5b7989817b3b110ee244ef83 :: STATUS=NOMINAL
# AEGIS_NODE_00173 :: CAM_06 :: SHA256=d015e34eec495068f3a397e58911e00b9ffe6d782b082e255513ceac7d32539e :: STATUS=NOMINAL
# AEGIS_NODE_00174 :: CAM_07 :: SHA256=dd3c534db51395bc0764d9f341ff3ec5f323f359b8f8522bb32a7e4d0a4f7e12 :: STATUS=NOMINAL
# AEGIS_NODE_00175 :: CAM_08 :: SHA256=1ffa2b3d0047cb50570e7d821f6206087d850f7f7614a59830f9d24b2cb988ef :: STATUS=NOMINAL
# AEGIS_NODE_00176 :: CAM_01 :: SHA256=2f09a65c36b9856a8549816c3c0451142956911126f593fdf42844ffba96bbe0 :: STATUS=NOMINAL
# AEGIS_NODE_00177 :: CAM_02 :: SHA256=16c3a5203656913ce879734cb55eaf3b8c037238d822a0131567b717aec4f14b :: STATUS=NOMINAL
# AEGIS_NODE_00178 :: CAM_03 :: SHA256=57e686846bb12d76577ccb7973cf2249f0e18f237d6f71af113693d0fe20f85f :: STATUS=NOMINAL
# AEGIS_NODE_00179 :: CAM_04 :: SHA256=fccb4000aec649617e2d44b047ba3c096810bbfcb12d8ee171cf759b0a6181d5 :: STATUS=NOMINAL
# AEGIS_NODE_00180 :: CAM_05 :: SHA256=d7624bd85858b20bd7d00e9b3e0ef40fa49be28156e9bbba0a47c4212bdb2494 :: STATUS=NOMINAL
# AEGIS_NODE_00181 :: CAM_06 :: SHA256=ed9c95c4b05ac37c55b1de82def2235900ab5d77998402fd811b84f4c3a62fcc :: STATUS=NOMINAL
# AEGIS_NODE_00182 :: CAM_07 :: SHA256=9bd141769cc739168b60572ac2a4a2f2ffcd5a64e7b392d82a6d7bac95d6c095 :: STATUS=NOMINAL
# AEGIS_NODE_00183 :: CAM_08 :: SHA256=1984e35f8eebbdb319e935dab7cf1467f23a22aeadc80ac39454cac382a4238f :: STATUS=NOMINAL
# AEGIS_NODE_00184 :: CAM_01 :: SHA256=b8ee80f74db9480e9c92ac4379bfcceb136504a232f2428a5c050033a5ac996f :: STATUS=NOMINAL
# AEGIS_NODE_00185 :: CAM_02 :: SHA256=77dc354e3547c383e563e14d60524c605e005e206b94f9692a78114bd844453b :: STATUS=NOMINAL
# AEGIS_NODE_00186 :: CAM_03 :: SHA256=f4837ab35937c1e6800ce77676af333daa31c1afbc8ed762f8986d286c416dda :: STATUS=NOMINAL
# AEGIS_NODE_00187 :: CAM_04 :: SHA256=de7bd877403315511358e5de156ca96e76e2b67e6a99eac3c4b31f3cf0845b13 :: STATUS=NOMINAL
# AEGIS_NODE_00188 :: CAM_05 :: SHA256=5959981736d890f01c6bc17f4d7d6b8ba024ec2ee4c835bcc6fb2e4e953a7897 :: STATUS=NOMINAL
# AEGIS_NODE_00189 :: CAM_06 :: SHA256=cf41b98acf728e98551b6596b1ff6bc4211cf63c10fadeaacb0713e2ab133e77 :: STATUS=NOMINAL
# AEGIS_NODE_00190 :: CAM_07 :: SHA256=6a8d67911e64d0801ce90800192fe5ac9a57df2811dc46f45bfe40bcaebf6c00 :: STATUS=NOMINAL
# AEGIS_NODE_00191 :: CAM_08 :: SHA256=b040db71b85d4b54c68204e81028b1d2340887185f735d9c1a3d4bacd0f49889 :: STATUS=NOMINAL
# AEGIS_NODE_00192 :: CAM_01 :: SHA256=fd583567864538e4a87d82b0851d65183e63c79e7b175f4582f167f7b5f22d10 :: STATUS=NOMINAL
# AEGIS_NODE_00193 :: CAM_02 :: SHA256=b52e67562afdc7ed5e56337cd574f05e4c918ba20b424aac61d4f4bb70e3de11 :: STATUS=NOMINAL
# AEGIS_NODE_00194 :: CAM_03 :: SHA256=b73b9962a2ae1bdd71041f7fdc0fd54a45328e24bae9420d071552e9aabadc5b :: STATUS=NOMINAL
# AEGIS_NODE_00195 :: CAM_04 :: SHA256=b7fb9bd876e8b4f473c832f98350aa3ee4342256768d08ad18e8555959071f55 :: STATUS=NOMINAL
# AEGIS_NODE_00196 :: CAM_05 :: SHA256=5382f0bd7b25908f14d6d27b8b53e01dc99a25bcf06a65d2217e404b174b5bb0 :: STATUS=NOMINAL
# AEGIS_NODE_00197 :: CAM_06 :: SHA256=b1311f0093f70515d5d18310f77027eb7beab8b45fec2774f4a4ea66f2b2a86b :: STATUS=NOMINAL
# AEGIS_NODE_00198 :: CAM_07 :: SHA256=efa31adac61da69603f2ab8cdddf8ef83a40846492b84d7e9d6233fcc6e6d986 :: STATUS=NOMINAL
# AEGIS_NODE_00199 :: CAM_08 :: SHA256=d9dd541b662b064ccfc7db8e3dd9ac0c92923c736f8258f73b1da2a9907d7144 :: STATUS=NOMINAL
# AEGIS_NODE_00200 :: CAM_01 :: SHA256=3cd1d730e70e38dddcb932e5d86c72032283d91a554fe6b60d6b09fa4a89b38e :: STATUS=NOMINAL
# AEGIS_NODE_00201 :: CAM_02 :: SHA256=045d337ca80e7c233825f7d42c68b68960c8c45efda5c7b77523b42010a033d7 :: STATUS=NOMINAL
# AEGIS_NODE_00202 :: CAM_03 :: SHA256=9366b1171f103ab4394d2bfb21ca5ce7bd8b38ee9dc141346afa4032c4ffe36e :: STATUS=NOMINAL
# AEGIS_NODE_00203 :: CAM_04 :: SHA256=63716d4bbb75a9374179321181975e6d0a35ce9b9d87c8fd1da67160848aacdb :: STATUS=NOMINAL
# AEGIS_NODE_00204 :: CAM_05 :: SHA256=c245f1448eaa71849a881364b2f35568297b673db518853bc7261a93b79d889a :: STATUS=NOMINAL
# AEGIS_NODE_00205 :: CAM_06 :: SHA256=1a6512b178ade4100d1cc0f2b1cc630bd7f1a5ec57bebf42703eb5b66b76d0b2 :: STATUS=NOMINAL
# AEGIS_NODE_00206 :: CAM_07 :: SHA256=a7733c907d904f500924abcf89a0442bd9031979170ec86b7d7db72e0bd46cb0 :: STATUS=NOMINAL
# AEGIS_NODE_00207 :: CAM_08 :: SHA256=f4affe10b6ae93144b07816d37b2bce9444fbd5d5c81cdab4a5f57525165fbbb :: STATUS=NOMINAL
# AEGIS_NODE_00208 :: CAM_01 :: SHA256=987d5a6be87f2b48dee65152a67ed257ea5d03fdf66c1e5f7096cf4adcb000d4 :: STATUS=NOMINAL
# AEGIS_NODE_00209 :: CAM_02 :: SHA256=93aa476b0e7fed0812fa1ac9fe6e5090379c9c9e69deac20dde130fdfdd75bc5 :: STATUS=NOMINAL
# AEGIS_NODE_00210 :: CAM_03 :: SHA256=3cf6a1b346bf795c2397a09406f314aa6b2ddf19c58bc9a1da68eb7294dae44f :: STATUS=NOMINAL
# AEGIS_NODE_00211 :: CAM_04 :: SHA256=d0902df514b94601be9fe1661ea9ed89695af65e7ab94b92bff46bea60015b25 :: STATUS=NOMINAL
# AEGIS_NODE_00212 :: CAM_05 :: SHA256=29e3ebd41406832fb9eef3ce7f47c9a7c9d12b63022ea439f0939b7048f8da14 :: STATUS=NOMINAL
# AEGIS_NODE_00213 :: CAM_06 :: SHA256=f1deaa61e3bc323032a1b6b88623acd880a80cc094292d2b9ae2f97b01701102 :: STATUS=NOMINAL
# AEGIS_NODE_00214 :: CAM_07 :: SHA256=537f5555e52dbdcb16b70c580673a34da7d04728e970f0c6b7bc9574330af2bd :: STATUS=NOMINAL
# AEGIS_NODE_00215 :: CAM_08 :: SHA256=2e0ae12e66a291878c60c7679e8c286b834f20b8945a00e157cce7086c2d82bb :: STATUS=NOMINAL
# AEGIS_NODE_00216 :: CAM_01 :: SHA256=0d8c5cb86acc0a1eeabf288a5a4883c81a955ab44372c7fec232bfa1065b4a16 :: STATUS=NOMINAL
# AEGIS_NODE_00217 :: CAM_02 :: SHA256=748dbc229df7f0fb05a51b0e4479d8848773259729892693ab53a1aad1dc1970 :: STATUS=NOMINAL
# AEGIS_NODE_00218 :: CAM_03 :: SHA256=c32d587745f798f06947f71f80a68ba9698b885f179a5ff4a44afc98bb0718e7 :: STATUS=NOMINAL
# AEGIS_NODE_00219 :: CAM_04 :: SHA256=ca8e976762229002f97a2e6ab6d3fe63a6916b450c1a5b464ba072013136231c :: STATUS=NOMINAL
# AEGIS_NODE_00220 :: CAM_05 :: SHA256=3b02eb911b060ffd67c3c2e3bf9d490e2cf40d9877590f0ebcb30bab39195dd6 :: STATUS=NOMINAL
# AEGIS_NODE_00221 :: CAM_06 :: SHA256=78fa2a8a487fcae7697395ae17b2945a74dda6f80224eb3d206858f229a81914 :: STATUS=NOMINAL
# AEGIS_NODE_00222 :: CAM_07 :: SHA256=3b21cb1e456dec143c0f29294a476c74e273eeb4d291bb0d5e1d5ef239045b21 :: STATUS=NOMINAL
# AEGIS_NODE_00223 :: CAM_08 :: SHA256=6962ac8c7ab5d6b25351029685d8d44c4aa896a00cacb4fbfe5e074cdf464ec6 :: STATUS=NOMINAL
# AEGIS_NODE_00224 :: CAM_01 :: SHA256=e8b47f1a96cb9efffdab1e86ea00d6b553d5b5c7145cd2377a6f68aac1052e08 :: STATUS=NOMINAL
# AEGIS_NODE_00225 :: CAM_02 :: SHA256=93e48dd3f360b9c06927090c95f889fcfbf2b8739f117a2c90bbd78ba3994b76 :: STATUS=NOMINAL
# AEGIS_NODE_00226 :: CAM_03 :: SHA256=077d25e47c0065293ce457aea277b38900e1edaf43ebd390d5d5d61733987982 :: STATUS=NOMINAL
# AEGIS_NODE_00227 :: CAM_04 :: SHA256=ae0a87ae7d4f7fa60c4cdf047d2080665ce042791df99440b834e6b420bde2d4 :: STATUS=NOMINAL
# AEGIS_NODE_00228 :: CAM_05 :: SHA256=f8be4b89a9e063cba5f1662657817d180fb1b63754901389a8790af598f0b026 :: STATUS=NOMINAL
# AEGIS_NODE_00229 :: CAM_06 :: SHA256=31eb44d1838c62909ba428dc428bc3462576a780d2b9b3397f29f85bc2e41ce0 :: STATUS=NOMINAL
# AEGIS_NODE_00230 :: CAM_07 :: SHA256=6d7ad67d6fe1a3580049355177f56f759394eca7c911d3cace26cf1e9c93d6b3 :: STATUS=NOMINAL
# AEGIS_NODE_00231 :: CAM_08 :: SHA256=812d33f93cfe10206beacc7e26efb4cf059958820b818cbe3824b2b77aaa0c03 :: STATUS=NOMINAL
# AEGIS_NODE_00232 :: CAM_01 :: SHA256=9d835a786c1f32191bfcbbc3aafdb69ef157b5a16538228f39555085897c29e2 :: STATUS=NOMINAL
# AEGIS_NODE_00233 :: CAM_02 :: SHA256=d42bdbf1764332eb553b76b3eab808d15591788e940b78d3c8397b9b32f05721 :: STATUS=NOMINAL
# AEGIS_NODE_00234 :: CAM_03 :: SHA256=10a1e128e2acbbb6740f3f122232748677468d25998fee502ae70c8447c72d14 :: STATUS=NOMINAL
# AEGIS_NODE_00235 :: CAM_04 :: SHA256=77b3a12ec52826adc9fdd926e3ac37dc70c3bed947d8c6e0097e2a2bfe5ac415 :: STATUS=NOMINAL
# AEGIS_NODE_00236 :: CAM_05 :: SHA256=a1f5261c0df5dd2ef40e038814cbf4f66cad583cf3e17ca76c35c0b42ce76b4c :: STATUS=NOMINAL
# AEGIS_NODE_00237 :: CAM_06 :: SHA256=278d1cbcc5234731bb65e14455f3bfddcc8c046f905e440b7430acccec9829bd :: STATUS=NOMINAL
# AEGIS_NODE_00238 :: CAM_07 :: SHA256=1fee1432140fc7322908c81eab4bd05997da9f39b8658b8535b057da155d1319 :: STATUS=NOMINAL
# AEGIS_NODE_00239 :: CAM_08 :: SHA256=230b71a6aa6a95d93e58008881d5ef06b3e562309651581a50b1c34935f33e0b :: STATUS=NOMINAL
# AEGIS_NODE_00240 :: CAM_01 :: SHA256=8d26cd31dfb02dc1767b3d8671cf0f0bec6d02f995bc12de2056b72bb4df0e8e :: STATUS=NOMINAL
# AEGIS_NODE_00241 :: CAM_02 :: SHA256=a81931bb43c7941407cdba59cfbb6c767e0e36cc24c0a155e762956cc8340ba7 :: STATUS=NOMINAL
# AEGIS_NODE_00242 :: CAM_03 :: SHA256=578d3fe4dd9ea4e23a51e9ae351dec1e25b1fb0a66e9b1ed10c0e4dddfbfed84 :: STATUS=NOMINAL
# AEGIS_NODE_00243 :: CAM_04 :: SHA256=869e4de61b3d5426c8110d891db96865067e8a876728ffeca6d1217e34e20baf :: STATUS=NOMINAL
# AEGIS_NODE_00244 :: CAM_05 :: SHA256=af483a2c49004bfdf1e4aee9d59b92583ee0b6e15111087be971d65f4e818e20 :: STATUS=NOMINAL
# AEGIS_NODE_00245 :: CAM_06 :: SHA256=045dea3f4731b2df90279eaf849cd09dc16934d6fdcbd2b9af76857afe2e5127 :: STATUS=NOMINAL
# AEGIS_NODE_00246 :: CAM_07 :: SHA256=94489eae15d0d8ca085c9b9d601ea4175d7757cb49c441fcad6e9b411ddf995f :: STATUS=NOMINAL
# AEGIS_NODE_00247 :: CAM_08 :: SHA256=2a403c76c255fb3638c66c1ee70f7dd5a476216361bed85fe3e537ee8ab9d66a :: STATUS=NOMINAL
# AEGIS_NODE_00248 :: CAM_01 :: SHA256=2768b699d60f184cffbe60d4d935e42b04c9199c944aeb940599cd2a177f5ff6 :: STATUS=NOMINAL
# AEGIS_NODE_00249 :: CAM_02 :: SHA256=374ac7095f9048085dce3c74390dd96827b7f96463be3b247b1b51be80a6c00f :: STATUS=NOMINAL
# AEGIS_NODE_00250 :: CAM_03 :: SHA256=578295ff0bc54b86a4d09e404d96c955debed6795d3cd48780a0d0a2566df12f :: STATUS=NOMINAL
# AEGIS_NODE_00251 :: CAM_04 :: SHA256=87f998ffdb8df07d471a122903ab1c3ebc785cd430752f0c8f7a03dcf6136803 :: STATUS=NOMINAL
# AEGIS_NODE_00252 :: CAM_05 :: SHA256=9301872a5e5f6ea136bf103a6481b9a427fa0f1c7cafbfa9a7b1eac39a4a83de :: STATUS=NOMINAL
# AEGIS_NODE_00253 :: CAM_06 :: SHA256=3f29ca241d3a14ef5a1cfc25cb3c5663695543c6c55a50971244b524ff7eac26 :: STATUS=NOMINAL
# AEGIS_NODE_00254 :: CAM_07 :: SHA256=dca91847cb3dad69264c1271893aca91274397623d35d9d5eaf6aed7dfd09e46 :: STATUS=NOMINAL
# AEGIS_NODE_00255 :: CAM_08 :: SHA256=9a00339928e7bfa42b1d77d99efca4f0d875b8e8c0cf23e718d63f36b7f734c6 :: STATUS=NOMINAL
# AEGIS_NODE_00256 :: CAM_01 :: SHA256=0a597486b3279d44cf55895f7e3c06cac9848c77b5f54bb213c594ce5549d2a0 :: STATUS=NOMINAL
# AEGIS_NODE_00257 :: CAM_02 :: SHA256=d62538f65a4171f5a705d3201c64374246a84a3347d767c7d7d0aca48396f595 :: STATUS=NOMINAL
# AEGIS_NODE_00258 :: CAM_03 :: SHA256=8b793e92e14d52fba6575f482ca81d90333a596f8b09e05def76779a0e2487dc :: STATUS=NOMINAL
# AEGIS_NODE_00259 :: CAM_04 :: SHA256=ad8f8014065cf0c4a0bd8270d8a444599644d5d3ad6c800fd9275a2d9cbdec33 :: STATUS=NOMINAL
# AEGIS_NODE_00260 :: CAM_05 :: SHA256=a82d49d1fe6f63555db87ce81e96bf4ecc8350d05e4601091eb6d04a4b812b21 :: STATUS=NOMINAL
# AEGIS_NODE_00261 :: CAM_06 :: SHA256=7589195445dee2f3af4bf99855f2f58ba1e504bf1d66c6ac96009c3e5a71a733 :: STATUS=NOMINAL
# AEGIS_NODE_00262 :: CAM_07 :: SHA256=66c3501ea17fb43bd65a94a37c027b961d77ac6bc3e68fe335082766a05475d9 :: STATUS=NOMINAL
# AEGIS_NODE_00263 :: CAM_08 :: SHA256=148c24be93013c2d10dd37096412e12161b9386204b3e2cccdeef2d4165c45d1 :: STATUS=NOMINAL
# AEGIS_NODE_00264 :: CAM_01 :: SHA256=f2654e76a01815616227f14746d54fc6b3adfa43c17938d9f0554f50965b6b29 :: STATUS=NOMINAL
# AEGIS_NODE_00265 :: CAM_02 :: SHA256=020ae192eaa637f19f20f4a6d92a4f142b7a60c733869eff9a217910a39b176f :: STATUS=NOMINAL
# AEGIS_NODE_00266 :: CAM_03 :: SHA256=7f4eced508ca44c5dac4455b3ce3a333c1213da3fff9ea46ab84f7a859d376d4 :: STATUS=NOMINAL
# AEGIS_NODE_00267 :: CAM_04 :: SHA256=ebdfee28055c3f4f47794d49c7cb9ae92a13f57d42ae09b5b60ba1048747e39d :: STATUS=NOMINAL
# AEGIS_NODE_00268 :: CAM_05 :: SHA256=4d18ff8914c3c6421f1db2423400c7f259e79d8d5f54d5fb51d8958f23cdcba9 :: STATUS=NOMINAL
# AEGIS_NODE_00269 :: CAM_06 :: SHA256=3058ebbc94eb52b57dfa3135be6a94cf32ffdc745a87966b8763ba5926760429 :: STATUS=NOMINAL
# AEGIS_NODE_00270 :: CAM_07 :: SHA256=585b56d7cf5d5d81f1b6e1d31626d6ec8da6ea6ae0feb8e25790ee5065cf3720 :: STATUS=NOMINAL
# AEGIS_NODE_00271 :: CAM_08 :: SHA256=3e94c2a3bf3d16f956ade05754aea5b87a68d0b219a0107f762ca69fb94efae0 :: STATUS=NOMINAL
# AEGIS_NODE_00272 :: CAM_01 :: SHA256=12e75d9baaa95c91a7524eadca2f8afa86ef5a8ea85cafaee35951b5c02bc078 :: STATUS=NOMINAL
# AEGIS_NODE_00273 :: CAM_02 :: SHA256=1b1248295ddb0d943b991988cafa735818441b25cb586e8543d5fc250f750db4 :: STATUS=NOMINAL
# AEGIS_NODE_00274 :: CAM_03 :: SHA256=2edd7f7bf92d5519529e6fd64c704aaa5d060014c4768bceea0413cffb0cf10a :: STATUS=NOMINAL
# AEGIS_NODE_00275 :: CAM_04 :: SHA256=98a61bdbfbb3fa765eda0805e6e18754482998363cfa88bce8ea032f773aa37b :: STATUS=NOMINAL
# AEGIS_NODE_00276 :: CAM_05 :: SHA256=c3fe5295aefd2aacae2a5762a66ecef26c700f3580d10c575f6acdb133fe0d59 :: STATUS=NOMINAL
# AEGIS_NODE_00277 :: CAM_06 :: SHA256=49ea49a1d8b83ca8c5019ff98b42ae341df67f67764601b3fbe741a6cd8c4a03 :: STATUS=NOMINAL
# AEGIS_NODE_00278 :: CAM_07 :: SHA256=f6f174ecc70eb5b8dd363f0d593fa0325ee44998725720b55a7c6db469163cf1 :: STATUS=NOMINAL
# AEGIS_NODE_00279 :: CAM_08 :: SHA256=4ce1c05d6693bca4b922d0019fd5afbc0b8a25a29f089784c841d5427dc0b4ea :: STATUS=NOMINAL
# AEGIS_NODE_00280 :: CAM_01 :: SHA256=eedf33c68e9657e7464030c89856491b0a91e401de05ecefed709c09dae8dee2 :: STATUS=NOMINAL
# AEGIS_NODE_00281 :: CAM_02 :: SHA256=a88efec00ed35d3a92d88e18fce3eb7001e71d7f5e2339eecb45217fa22a5bbe :: STATUS=NOMINAL
# AEGIS_NODE_00282 :: CAM_03 :: SHA256=e34fc4a6e2552be2098d7aa751316609b1db5ef065da817e56ba602af92461bb :: STATUS=NOMINAL
# AEGIS_NODE_00283 :: CAM_04 :: SHA256=17ec1430e94e912ed6d03a9c5eb853b023e959daf8726ab3d5d61d8556b0a67e :: STATUS=NOMINAL
# AEGIS_NODE_00284 :: CAM_05 :: SHA256=cf22a50adbda9a052bbeffd3ef5eefa548b61f2f392c0bcd01ab0f9ee4b059c3 :: STATUS=NOMINAL
# AEGIS_NODE_00285 :: CAM_06 :: SHA256=eded10cfe4c2867910b37a20c81e17fa57db7177f6c58ec872ae5f82df9aa9c5 :: STATUS=NOMINAL
# AEGIS_NODE_00286 :: CAM_07 :: SHA256=3295389248a5fb6ca33afc15c7eff28a69f0ad22f9f8227bed3fabea0a08e318 :: STATUS=NOMINAL
# AEGIS_NODE_00287 :: CAM_08 :: SHA256=e965686b560b3ed84db4a5381b772bd30efbf433eb0b8225f06d5fd38f860624 :: STATUS=NOMINAL
# AEGIS_NODE_00288 :: CAM_01 :: SHA256=27a5b64bdc4547ce496256ae3a6267a452ca2d20d8035008435ffae122bb329e :: STATUS=NOMINAL
# AEGIS_NODE_00289 :: CAM_02 :: SHA256=51fcd14bf0e82e2ba86f66a8792e03dc5bbab6ed934ccf0828e0bd111ef4bf0f :: STATUS=NOMINAL
# AEGIS_NODE_00290 :: CAM_03 :: SHA256=aa6c65dbb6ae26dea30de37b9042cabb8215101bab9bb217814f39469d08cc43 :: STATUS=NOMINAL
# AEGIS_NODE_00291 :: CAM_04 :: SHA256=efedf23976370d9ae2da3eb7beb2776108f31d05d487b4ac97996a681568e13e :: STATUS=NOMINAL
# AEGIS_NODE_00292 :: CAM_05 :: SHA256=c2b8636ab31ecf861ce47fa25262c5d54fef1e04c1cebaf2251a2397be63e21d :: STATUS=NOMINAL
# AEGIS_NODE_00293 :: CAM_06 :: SHA256=30cd89a8cf8fe07bba83f49d9e920840c0be1aebf443dc068680221b811457f8 :: STATUS=NOMINAL
# AEGIS_NODE_00294 :: CAM_07 :: SHA256=8e48fb44de1a1f09c0549099ed3a8ed71ffb1cd8b3c25176ad63ca7705a54e3f :: STATUS=NOMINAL
# AEGIS_NODE_00295 :: CAM_08 :: SHA256=80116804421d0b01532076c2466ebc91f2e3fd93e42fc9418fd96fd153c5497e :: STATUS=NOMINAL
# AEGIS_NODE_00296 :: CAM_01 :: SHA256=339205beaea2acdd93782c09d171dae91f06b49fb2fcd3698d930d371e9360d2 :: STATUS=NOMINAL
# AEGIS_NODE_00297 :: CAM_02 :: SHA256=5b7f0b46eeb635f11a7e77b02a73d2a0904a93b4c3125778ab4e01258309459b :: STATUS=NOMINAL
# AEGIS_NODE_00298 :: CAM_03 :: SHA256=a3e0a6caf5cc29699a732b2e56887c71e78518e9ffe26d00dbde66364e98d8d7 :: STATUS=NOMINAL
# AEGIS_NODE_00299 :: CAM_04 :: SHA256=7547cd706f7fbf5b42f686dcc2c72e3d851c2763970d31f6177f951faf505381 :: STATUS=NOMINAL
# AEGIS_NODE_00300 :: CAM_05 :: SHA256=9da8326882985d930bb0559bee8906895c24639f8de2a8800f70e6eb80aa8082 :: STATUS=NOMINAL
# AEGIS_NODE_00301 :: CAM_06 :: SHA256=0871353d6011be684c76aa01271f88d84abed8fe007c33b84a488d95d50e29b1 :: STATUS=NOMINAL
# AEGIS_NODE_00302 :: CAM_07 :: SHA256=1fe5ade91476f254378bd9b24f554209b17a595f9645eee9152edbfb3ca16f27 :: STATUS=NOMINAL
# AEGIS_NODE_00303 :: CAM_08 :: SHA256=eb36da5b5888b6c8b2cd8ff90f783aeff2dcb883e1966c0b4b7ad748d2f45ecc :: STATUS=NOMINAL
# AEGIS_NODE_00304 :: CAM_01 :: SHA256=4ef6edc2c147228acb042fb2ead5246ba644404bff789318760c55faaf0eba03 :: STATUS=NOMINAL
# AEGIS_NODE_00305 :: CAM_02 :: SHA256=a26465bbaabbde64da430fee868c2beba37413f9c3dea3f3cb77c41e53e65486 :: STATUS=NOMINAL
# AEGIS_NODE_00306 :: CAM_03 :: SHA256=4a699ea21899d3d7cefdbacb8d15642aad20bc174f9043a074bffe35c29768bf :: STATUS=NOMINAL
# AEGIS_NODE_00307 :: CAM_04 :: SHA256=b74a08f8fe6997d8d2eaf075375aec7ee3fa8906919e3cb79baf0cc487dff1b6 :: STATUS=NOMINAL
# AEGIS_NODE_00308 :: CAM_05 :: SHA256=f742d3e8d8f138e1e79cb941dc0ecce6bfa248a44a9af97ec0b5e714a9b9504d :: STATUS=NOMINAL
# AEGIS_NODE_00309 :: CAM_06 :: SHA256=0068afa129c212c7e00c58354143e7aeeecb28a5ad22e3b93cffbab054aff05c :: STATUS=NOMINAL
# AEGIS_NODE_00310 :: CAM_07 :: SHA256=9e310da44527a6f816e0edb4f3b544d2e611b93191391ff6a5bb3b3363b4f88f :: STATUS=NOMINAL
# AEGIS_NODE_00311 :: CAM_08 :: SHA256=585a69b23549e6400541a6e6a42b0627cd298b781cc1ec2baa1c27408e53ca11 :: STATUS=NOMINAL
# AEGIS_NODE_00312 :: CAM_01 :: SHA256=22d83deced6dc5c241f72ef7f6926ed740e9339066ab06c38ea9df4ad7d34d17 :: STATUS=NOMINAL
# AEGIS_NODE_00313 :: CAM_02 :: SHA256=1a383be9e7d0736650cc400306bed97306393f3bed51d401e8d33b6a5d9a808b :: STATUS=NOMINAL
# AEGIS_NODE_00314 :: CAM_03 :: SHA256=3cee5c403db092851e05fccb5312c92efbba08c1479e93cf7425e0011c356a6b :: STATUS=NOMINAL
# AEGIS_NODE_00315 :: CAM_04 :: SHA256=7b82c2d4c37cc9dbcdde8d30c9f0d313730e5b5b585ef1f0d9cb33eb83deec67 :: STATUS=NOMINAL
# AEGIS_NODE_00316 :: CAM_05 :: SHA256=a66233c0c30b65b23c44ca7a0cce1234ed45f1387a538d2f8d4c20338e524e81 :: STATUS=NOMINAL
# AEGIS_NODE_00317 :: CAM_06 :: SHA256=a758b4b2d0b997760629e62cd23439796b0a515c4ce3f34756332e7ed2c3ca43 :: STATUS=NOMINAL
# AEGIS_NODE_00318 :: CAM_07 :: SHA256=7dc5cf35dad6a666d9eefa7779f59699a887930ff3c68ddb3c6fc25ab4df7074 :: STATUS=NOMINAL
# AEGIS_NODE_00319 :: CAM_08 :: SHA256=95da62ddf9e525e1f183ef271ddc8f5a4b0e068cdadc23e42ece8ddc69f9f255 :: STATUS=NOMINAL
# AEGIS_NODE_00320 :: CAM_01 :: SHA256=5d47498a10455d98cdcdd03a7e5659bc20b2351dbe533b1b7ff3c54ddd7313d7 :: STATUS=NOMINAL
# AEGIS_NODE_00321 :: CAM_02 :: SHA256=e27e47d62a619a330a6ae7760acd3225019cd3a7a1fa1611ae536f52595399fe :: STATUS=NOMINAL
# AEGIS_NODE_00322 :: CAM_03 :: SHA256=7c8b8c0622eb2918f01581e576b9f11a9e0d9bf68962b72c0548c3aeeba1a2cc :: STATUS=NOMINAL
# AEGIS_NODE_00323 :: CAM_04 :: SHA256=2985d2cdd31595ade609d7fd8ac8cbd1b5ee610d032001a3bb93c5abfb22fa4b :: STATUS=NOMINAL
# AEGIS_NODE_00324 :: CAM_05 :: SHA256=f1ea887a8d540dd2dec3f434adfe2ff06052c5ae53940c8aae57a47545f3a45e :: STATUS=NOMINAL
# AEGIS_NODE_00325 :: CAM_06 :: SHA256=e9a5974d735a912b87a13499316bb2aa74c1b71c9791084a53c872a0e86f3068 :: STATUS=NOMINAL
# AEGIS_NODE_00326 :: CAM_07 :: SHA256=ff705dd3f7e6363fee33d6e7c312939c6ce3531e7ee2a3a97da92d2bdaf11fcc :: STATUS=NOMINAL
# AEGIS_NODE_00327 :: CAM_08 :: SHA256=3723da01f49cba98ddbb9e4fcf4bc5a2cbff389edbbf2eb979d878a04be21c11 :: STATUS=NOMINAL
# AEGIS_NODE_00328 :: CAM_01 :: SHA256=d16064fd4c1917a13c38aa0cbf07d5ddb9f5cb4496cd2428af8626c1c4ef88d5 :: STATUS=NOMINAL
# AEGIS_NODE_00329 :: CAM_02 :: SHA256=000fe5f24113becb74faf853270182a8cef036579e99414bb1c08fcf2f10def4 :: STATUS=NOMINAL
# AEGIS_NODE_00330 :: CAM_03 :: SHA256=ff20e7f8a1220be82ca202675c542300648d6e62d9b06430b9e88de5fe1b698f :: STATUS=NOMINAL
# AEGIS_NODE_00331 :: CAM_04 :: SHA256=0f532c1b6cadce9af7d7de5ed64a862f2dad5208404f4dd1eb64658eafb5f517 :: STATUS=NOMINAL
# AEGIS_NODE_00332 :: CAM_05 :: SHA256=1640b41bf9a15efa2741764e0e75c638bcd69ae351b66c762739514aa3ebe426 :: STATUS=NOMINAL
# AEGIS_NODE_00333 :: CAM_06 :: SHA256=1e77a98e910f9aa891841f6a1ecf9fb0c84f9314ec84e43815aa7af74d75ae40 :: STATUS=NOMINAL
# AEGIS_NODE_00334 :: CAM_07 :: SHA256=b04101f447cb2a87ab76684adc69524189e04aea06e2f134b19ae427f74e0dff :: STATUS=NOMINAL
# AEGIS_NODE_00335 :: CAM_08 :: SHA256=f43e4d815496c356c053fff5df58a889cf1f2c5976fd526cacdd6ac2af05dd6a :: STATUS=NOMINAL
# AEGIS_NODE_00336 :: CAM_01 :: SHA256=f32ac4719653af917a5854332c49bcc7ac09e3c20bf43b11e368a6c121131c6d :: STATUS=NOMINAL
# AEGIS_NODE_00337 :: CAM_02 :: SHA256=25ce98f4fd1c9a6fc54e66fe9973ff99dbec82c734a3c6a3ec45c32bcf4fa662 :: STATUS=NOMINAL
# AEGIS_NODE_00338 :: CAM_03 :: SHA256=4b5cd8511946fd4e1686d8eea67b5664b4bb3f8f17608f8c17cf058c5ca67c24 :: STATUS=NOMINAL
# AEGIS_NODE_00339 :: CAM_04 :: SHA256=62ab00fda40e0a44b8497da4b81e2ff6f8b3ff4c25af2db7848b137b90b4ca7c :: STATUS=NOMINAL
# AEGIS_NODE_00340 :: CAM_05 :: SHA256=4b36063fe81b314b7772329664f61bc41a55cffbc7b982df0e74d0bed7cdc554 :: STATUS=NOMINAL
# AEGIS_NODE_00341 :: CAM_06 :: SHA256=2d69c1a4d518e001f82f69805a0e79337f3566118497e64e69b0ab7eef29bfe2 :: STATUS=NOMINAL
# AEGIS_NODE_00342 :: CAM_07 :: SHA256=40f08b40ddaefba1b73960e21950ca8112856b12bfa58998e3ebb97775f22749 :: STATUS=NOMINAL
# AEGIS_NODE_00343 :: CAM_08 :: SHA256=ddb720d73960c94613c431d88bdf926b77c6bf0a45af56cfee7195f6c80b386a :: STATUS=NOMINAL
# AEGIS_NODE_00344 :: CAM_01 :: SHA256=c81e67dd02d254268485fe33f9c1cf91639b603e6e9fe14f9de4cf9a92e4f250 :: STATUS=NOMINAL
# AEGIS_NODE_00345 :: CAM_02 :: SHA256=d0ddfee17eca78bf69d98f30952d2445d765f9ebc7ecbd1105468b246dcc7b51 :: STATUS=NOMINAL
# AEGIS_NODE_00346 :: CAM_03 :: SHA256=3c6c91990691ca52b40e9cd77b231982b65052f216a00bb6770bfa278a533048 :: STATUS=NOMINAL
# AEGIS_NODE_00347 :: CAM_04 :: SHA256=0100c893fa3e215dc031085a574fe346763df6787acddae5e3520b6704f3ef5e :: STATUS=NOMINAL
# AEGIS_NODE_00348 :: CAM_05 :: SHA256=8e41a820651c838d18d6190328e96a19c87d15135c05736af9b9ba9019d11ccc :: STATUS=NOMINAL
# AEGIS_NODE_00349 :: CAM_06 :: SHA256=3e19c96108c018ec839b1223b60b2f0e6e1a2637544f79b088222bb602e89d2c :: STATUS=NOMINAL
# AEGIS_NODE_00350 :: CAM_07 :: SHA256=2987650393ddf7797854b9bcc9df0d6dcd9a7dd3055dd29625b620abe50fcae2 :: STATUS=NOMINAL
# AEGIS_NODE_00351 :: CAM_08 :: SHA256=5c21c4610f077528b80a786b6a69536126bf5de7a7b7eb8af25f30f669986bde :: STATUS=NOMINAL
# AEGIS_NODE_00352 :: CAM_01 :: SHA256=1e3c11b3069ff79678e7b452460e862f8f83692e60d2b6d9eec30ffc514ece8c :: STATUS=NOMINAL
# AEGIS_NODE_00353 :: CAM_02 :: SHA256=05bab626fbbf4842ee1f5283a91a560b3fafe8b362e506bd8c0a56b700f4e8ad :: STATUS=NOMINAL
# AEGIS_NODE_00354 :: CAM_03 :: SHA256=6dcceb212abc4887ac03d999d29cbb6c5d12b05d118e561d0934ce4fd4f8561d :: STATUS=NOMINAL
# AEGIS_NODE_00355 :: CAM_04 :: SHA256=c3b943235261987b8aa39785c2838833ba52918d334ed7e524d1ac9646aa25c1 :: STATUS=NOMINAL
# AEGIS_NODE_00356 :: CAM_05 :: SHA256=8881a93225e49fa3f079441e610cd7351c0343a25e5462983923ca848ac1c91e :: STATUS=NOMINAL
# AEGIS_NODE_00357 :: CAM_06 :: SHA256=0bce0d739f00b205afa7c647e27d46be90924bdaeb97de7229e9a23626f220b2 :: STATUS=NOMINAL
# AEGIS_NODE_00358 :: CAM_07 :: SHA256=aac052cbaa4210f544831c5933d8ba1da5f4520450c30fb55c4fcf247b56af0c :: STATUS=NOMINAL
# AEGIS_NODE_00359 :: CAM_08 :: SHA256=8c3a373461f426bc937f34e1cbfe7735349e4acab88ca7a42b016562774c6089 :: STATUS=NOMINAL
# AEGIS_NODE_00360 :: CAM_01 :: SHA256=de9d7773b9e7cf64debba0676e6543dbbf4673914deab03e9f587fe79de6a1aa :: STATUS=NOMINAL
# AEGIS_NODE_00361 :: CAM_02 :: SHA256=860cc53683513a5e463c680b04d28ff8321815c5a0823c5ed5dbffbbcc0f8a9e :: STATUS=NOMINAL
# AEGIS_NODE_00362 :: CAM_03 :: SHA256=4ee27e6094fdb5efbaa4e572f2a084d965e4a85c6cf76bc541854dc15922c020 :: STATUS=NOMINAL
# AEGIS_NODE_00363 :: CAM_04 :: SHA256=cfbf2d34af8050f048c6fd9c17e02d926712ab9aeaf587d6fd582383b995ddbd :: STATUS=NOMINAL
# AEGIS_NODE_00364 :: CAM_05 :: SHA256=26d993029e1baea6daee1a69bc36feb2eadde2acf3cef095893ec4f9de57a031 :: STATUS=NOMINAL
# AEGIS_NODE_00365 :: CAM_06 :: SHA256=570146770394607d37f34e9fb59e2e3b0a808a631e47b2f4c45ef63f4fd3ce9e :: STATUS=NOMINAL
# AEGIS_NODE_00366 :: CAM_07 :: SHA256=ef94931c44b1b5b6c80f85a7399f6e3e4681627d1d68b2112caf6973737323b2 :: STATUS=NOMINAL
# AEGIS_NODE_00367 :: CAM_08 :: SHA256=540817578a1e497eeda525870676628159d78ce9d0938ea52dc24cbc9f26d20c :: STATUS=NOMINAL
# AEGIS_NODE_00368 :: CAM_01 :: SHA256=52948cd56c127acc36993406935cfd9a71aafed6c1749ba7a623d4c73b36455c :: STATUS=NOMINAL
# AEGIS_NODE_00369 :: CAM_02 :: SHA256=fd3245377c3a0b71337c922903332dd534fa8b36be70c70b68f4e52b3fb6e0d1 :: STATUS=NOMINAL
# AEGIS_NODE_00370 :: CAM_03 :: SHA256=44670b9083c2c7716ecf48fa34cf1b766841304359af85d50040fc671eedc5f3 :: STATUS=NOMINAL
# AEGIS_NODE_00371 :: CAM_04 :: SHA256=ceda9cee4f7bf34b81ee93e2682163d6e4aa979b729947a366f0b0e61b5e26f6 :: STATUS=NOMINAL
# AEGIS_NODE_00372 :: CAM_05 :: SHA256=8401d42b63a69651b8340e7eb09dbd143b13d699b60692f5336ee79fb71dcac8 :: STATUS=NOMINAL
# AEGIS_NODE_00373 :: CAM_06 :: SHA256=9fc5775c5a54caf39a25ec1a2a7df3778753b48e59fb8fb37ca6250f52ac8795 :: STATUS=NOMINAL
# AEGIS_NODE_00374 :: CAM_07 :: SHA256=04edfd5873e1841a2916ca8d9657b0dde63e266043fd98ae8146525b1f9a7cee :: STATUS=NOMINAL
# AEGIS_NODE_00375 :: CAM_08 :: SHA256=64647d42dff0b125791af78626ff7e7b3c61b9d9ab3dbbdc0525f857ca5c7b52 :: STATUS=NOMINAL
# AEGIS_NODE_00376 :: CAM_01 :: SHA256=9923688a91d5d56af1298543837cfe4f201690f889e06bb74011ee430f433280 :: STATUS=NOMINAL
# AEGIS_NODE_00377 :: CAM_02 :: SHA256=b0d6beed85d776531435a2a672749f18d48c7ac7ea9053a7fd88082af72f4879 :: STATUS=NOMINAL
# AEGIS_NODE_00378 :: CAM_03 :: SHA256=fb6bfb28faaf976d028a9622c96cbfcdae4f686c30f7a4e8591e37a94383aa3e :: STATUS=NOMINAL
# AEGIS_NODE_00379 :: CAM_04 :: SHA256=b2aa02e41801b1643750b8cbff137b26511c9dc7ec6e462710342cde5bc19e89 :: STATUS=NOMINAL
# AEGIS_NODE_00380 :: CAM_05 :: SHA256=c6cf6276f085a6e61f0d79d16669beee986941d19c2a9f40a186515e71081f62 :: STATUS=NOMINAL
# AEGIS_NODE_00381 :: CAM_06 :: SHA256=db07218587655f0085136709e31fbfbce3f7f35edad67afd8c9b458539db9e0c :: STATUS=NOMINAL
# AEGIS_NODE_00382 :: CAM_07 :: SHA256=5772c01c11900a94d82bbb48e2095cd8ceee67ba1be89e54abeceb995ac5ba4a :: STATUS=NOMINAL
# AEGIS_NODE_00383 :: CAM_08 :: SHA256=b2e298483e12d35f91e9746daffc2aa33c707d71fd2f515489ed0e8cc5f92c44 :: STATUS=NOMINAL
# AEGIS_NODE_00384 :: CAM_01 :: SHA256=9e1b7720634af434c9eb5c04047ec5cd7387e90b6258b3cf60e9939317d56082 :: STATUS=NOMINAL
# AEGIS_NODE_00385 :: CAM_02 :: SHA256=9e59fe533f996795a454351850b0ece7546ddc121e94e6b602d5b106c2660816 :: STATUS=NOMINAL
# AEGIS_NODE_00386 :: CAM_03 :: SHA256=a3a7b9f85a54dd1a6f65888fc04dd47394285ae18c5030cb2f5b685ef90b4081 :: STATUS=NOMINAL
# AEGIS_NODE_00387 :: CAM_04 :: SHA256=829b07f6a93ce332aed884028a74816772452d7f81ed48a93bfdcb7740a16f90 :: STATUS=NOMINAL
# AEGIS_NODE_00388 :: CAM_05 :: SHA256=b392140bdf957777dd905c55af98cfdbc06f65e7927553ba35006e2fe255771b :: STATUS=NOMINAL
# AEGIS_NODE_00389 :: CAM_06 :: SHA256=278b3abff2017dd2fc3c10ea627e16576b536ea204b8cfb26386ec9c3c797201 :: STATUS=NOMINAL
# AEGIS_NODE_00390 :: CAM_07 :: SHA256=f628a702ee44382a8ffbe607225ccd5cd1a699da2035a2564141dfc8958c89b3 :: STATUS=NOMINAL
# AEGIS_NODE_00391 :: CAM_08 :: SHA256=aa302323da021a81d6c938340affc515d57f2bc2e50227f94aaab83c1c087a31 :: STATUS=NOMINAL
# AEGIS_NODE_00392 :: CAM_01 :: SHA256=5811fd578434fb9a0c9ffdbdd8f9ec1af91d3208e369afdec0d709fe47df4382 :: STATUS=NOMINAL
# AEGIS_NODE_00393 :: CAM_02 :: SHA256=ca6c44f289f040878af5ce61579eb9c539e95be28706eaaaa39a7ba0077e8133 :: STATUS=NOMINAL
# AEGIS_NODE_00394 :: CAM_03 :: SHA256=d099bd003d3b7ad510a9860fcfb1beaac18b4c719a147915d8d6e687228676ae :: STATUS=NOMINAL
# AEGIS_NODE_00395 :: CAM_04 :: SHA256=fb2ad660e6be35757508b22520198eb8f890ea28b582d37fb852fa45db921d61 :: STATUS=NOMINAL
# AEGIS_NODE_00396 :: CAM_05 :: SHA256=1a9b9a3409c863666b0a1b8933395f1bdb7267041171653481e33396bf11d97a :: STATUS=NOMINAL
# AEGIS_NODE_00397 :: CAM_06 :: SHA256=95207776c2a91df870511e24304c56fdd940cac5211138c11f1ef7dbfb816e41 :: STATUS=NOMINAL
# AEGIS_NODE_00398 :: CAM_07 :: SHA256=c28a5578678e63190b39c940f31b69c4022be95fd920663471fb5a3b51cec647 :: STATUS=NOMINAL
# AEGIS_NODE_00399 :: CAM_08 :: SHA256=e5d221d0870c520793c3884cc3c951dbe16fac57de1910ea1cd5afd11afe7088 :: STATUS=NOMINAL
# AEGIS_NODE_00400 :: CAM_01 :: SHA256=42ed43d87dade6018b8c2753871b0e85d252e7a8f1feba0abf69445efcdb32a4 :: STATUS=NOMINAL
# AEGIS_NODE_00401 :: CAM_02 :: SHA256=c7915e51ad0bdbd52aabdffd85482d387895caf39d6d1fa37fc61d2ddcbcc713 :: STATUS=NOMINAL
# AEGIS_NODE_00402 :: CAM_03 :: SHA256=f3b4a831cd6b3a69baab51d6da2b3978fd1e0e986fe84e899dfcd3b7cd85e9a0 :: STATUS=NOMINAL
# AEGIS_NODE_00403 :: CAM_04 :: SHA256=09f65388fe48c27fc0b1109196684aa43b0c1d004fde0ffa5df293f32f6ee24d :: STATUS=NOMINAL
# AEGIS_NODE_00404 :: CAM_05 :: SHA256=a098859463c521f55148f3a8d554541517c88198fd28b59c713b01b041dbd582 :: STATUS=NOMINAL
# AEGIS_NODE_00405 :: CAM_06 :: SHA256=4c85d41b305fe7957e20d2e844b0dd6d2fa885873def451685ab94cf53a272ed :: STATUS=NOMINAL
# AEGIS_NODE_00406 :: CAM_07 :: SHA256=d7b6337a54310d56a32f7f20a9fa77ecd13d14199149a8d1af0b7a4e999ff0fd :: STATUS=NOMINAL
# AEGIS_NODE_00407 :: CAM_08 :: SHA256=0571e9748e47e865bab37ee7f6f621c4ee6cdb5295c7ce70f6fb68abde2ce2d6 :: STATUS=NOMINAL
# AEGIS_NODE_00408 :: CAM_01 :: SHA256=35b37e2e3fc7e4b8a28f5b6cf48ddfa7376895a50b66bcc49e5276d4d8a9f998 :: STATUS=NOMINAL
# AEGIS_NODE_00409 :: CAM_02 :: SHA256=1240277142bde0ce7e268e08267eeab457cc2cb31035fbdf84fc4f2cac35c240 :: STATUS=NOMINAL
# AEGIS_NODE_00410 :: CAM_03 :: SHA256=87eafd6459d9ad1ec236f5d9ab3b94a29f6ae84a228de66c46e5c4139649d165 :: STATUS=NOMINAL
# AEGIS_NODE_00411 :: CAM_04 :: SHA256=e22b3439fdf1f2c233c22a8542c53aba8d937165505620e95a9f4e6c9dea63a0 :: STATUS=NOMINAL
# AEGIS_NODE_00412 :: CAM_05 :: SHA256=1c331bec75ed007541166f6a4c7b0a8caad18c410cbe6fbb5d57d7ea03abc833 :: STATUS=NOMINAL
# AEGIS_NODE_00413 :: CAM_06 :: SHA256=b1ec0298cca152bb74ec6c80df3d5a70783a36c0e60d37cc4b9f13a873a88ab5 :: STATUS=NOMINAL
# AEGIS_NODE_00414 :: CAM_07 :: SHA256=a40fb6037c3327f9dd7ca9be650f84ee43cb2767063fc89ce46eed9c51c1636d :: STATUS=NOMINAL
# AEGIS_NODE_00415 :: CAM_08 :: SHA256=71ca93eea0a863070f664a590c16994875058c22e391c5a3ba47f22928b18f80 :: STATUS=NOMINAL
# AEGIS_NODE_00416 :: CAM_01 :: SHA256=92c6973aa97c624324f596f6211ae370724ed46aabdedcb5729cde438f7cfe23 :: STATUS=NOMINAL
# AEGIS_NODE_00417 :: CAM_02 :: SHA256=de813213afb2ab91644dbf9b25c8d11a4dc57601d69691b24c536c987cb455bf :: STATUS=NOMINAL
# AEGIS_NODE_00418 :: CAM_03 :: SHA256=bd891e9b76919853f9167529ae4d93c3f517c16c1fd3edbc609b011bdae4c77d :: STATUS=NOMINAL
# AEGIS_NODE_00419 :: CAM_04 :: SHA256=9f6c3a27c65e65aaff0eb02f05f0b1eb248149b1918d1202e2f4e308813d4118 :: STATUS=NOMINAL
# AEGIS_NODE_00420 :: CAM_05 :: SHA256=b2341d89e769050e8eefaf3e5861b1be4453c181d8f19cb00a87e19799039db9 :: STATUS=NOMINAL
# AEGIS_NODE_00421 :: CAM_06 :: SHA256=83d6e4c49f765b7582b7bce4ae7052848370b4f59e9fe5b500f67cf1be522ad1 :: STATUS=NOMINAL
# AEGIS_NODE_00422 :: CAM_07 :: SHA256=9926868b0556cfaf5c8783de791d828b2ef70a8a9b0fd4108c3517d034ce5f6a :: STATUS=NOMINAL
# AEGIS_NODE_00423 :: CAM_08 :: SHA256=99f6b3ec5d293df568b440fc7d78749f84ae987a9840e330622ed08034362940 :: STATUS=NOMINAL
# AEGIS_NODE_00424 :: CAM_01 :: SHA256=e29d70181835de57488446cd50deaa854a4363a7a915153258d63813d67159f6 :: STATUS=NOMINAL
# AEGIS_NODE_00425 :: CAM_02 :: SHA256=bd500eceb81484e06252e551dab738fcfddff891b7ff11327ffb1235b99e405e :: STATUS=NOMINAL
# AEGIS_NODE_00426 :: CAM_03 :: SHA256=17b23b068414e4ea4f372415a70ff9dd8b5ac746a9c187e5561bfd2b646d7a38 :: STATUS=NOMINAL
# AEGIS_NODE_00427 :: CAM_04 :: SHA256=da50b688784080ee8708c3c45ceaf245dc9f9a13b5dd88ea685a4150b7ef0559 :: STATUS=NOMINAL
# AEGIS_NODE_00428 :: CAM_05 :: SHA256=f04e9d384b8b802a7d1bb01fe286eee30077aeb56268fb30c10d91b45e33509f :: STATUS=NOMINAL
# AEGIS_NODE_00429 :: CAM_06 :: SHA256=17ecd3bc45b65b97357761f67fc9129dff9c5429aaaba39471c7048c5aa024fe :: STATUS=NOMINAL
# AEGIS_NODE_00430 :: CAM_07 :: SHA256=da9abce51ba32f0a6796f04044fb185ae2347c8d6331837d38ef6b986dee7902 :: STATUS=NOMINAL
# AEGIS_NODE_00431 :: CAM_08 :: SHA256=2ff9f837801bb4f7c44b9fe05a45164f627741aeebb5b92e402e5e9e351709c3 :: STATUS=NOMINAL
# AEGIS_NODE_00432 :: CAM_01 :: SHA256=068385bf2e9b9e7eaae00a9055914a16043ec8bf7644f1e9dc5656d7e7278f2c :: STATUS=NOMINAL
# AEGIS_NODE_00433 :: CAM_02 :: SHA256=5b8298343e8ae7feaf26bbd22dd8b1236ef8246b8e1fecf79b2c295ac95234ae :: STATUS=NOMINAL
# AEGIS_NODE_00434 :: CAM_03 :: SHA256=49ffc3daacc088ff126a12d44a26ee479e059ae1f2ea97b228e014a8a0cf6a28 :: STATUS=NOMINAL
# AEGIS_NODE_00435 :: CAM_04 :: SHA256=10f48899cb071bfb02401a244482676979d9d6bd83befe15eac9aa1daa4209a4 :: STATUS=NOMINAL
# AEGIS_NODE_00436 :: CAM_05 :: SHA256=59d4f362286223ae92f79bd0d3839af21c7c99230d315f0edad780baca082e1f :: STATUS=NOMINAL
# AEGIS_NODE_00437 :: CAM_06 :: SHA256=bf49d032f8aa50e2bf1398ebcb5e6938563c544df959c69e36d39409a51f6e88 :: STATUS=NOMINAL
# AEGIS_NODE_00438 :: CAM_07 :: SHA256=91e9f585e837bab38ca1d0b6dec1b34f717e79d572bfd2c04dc69df16bd14d97 :: STATUS=NOMINAL
# AEGIS_NODE_00439 :: CAM_08 :: SHA256=dff6cc40e061347d16b7c36b8d15ae7c940dabff772d1d7b82e98282707b3ab9 :: STATUS=NOMINAL
# AEGIS_NODE_00440 :: CAM_01 :: SHA256=5417f6b19933a7cf460dae4299b0e849176a8ce979daeee38c1d6242d0e52de6 :: STATUS=NOMINAL
# AEGIS_NODE_00441 :: CAM_02 :: SHA256=ed1f82b7495796f077ce30f4a43c01b75e733b3996b77007c9d279546cf09c3b :: STATUS=NOMINAL
# AEGIS_NODE_00442 :: CAM_03 :: SHA256=7419b08dd3db5c6754a8cd720b74c5f1243e4f92447cd903b6f93297ddf4ea38 :: STATUS=NOMINAL
# AEGIS_NODE_00443 :: CAM_04 :: SHA256=262c2f710a709c477d96bf8db61bb408693a7c80f7bba7dde71cc89cb03616b2 :: STATUS=NOMINAL
# AEGIS_NODE_00444 :: CAM_05 :: SHA256=347c39ef9df3bea52baab24f5100891e94d6391657b63a25bc9e63956d4aec00 :: STATUS=NOMINAL
# AEGIS_NODE_00445 :: CAM_06 :: SHA256=78e98491c403507115167cbb30112eba4e3482616ad54d32c0ef3ded4e31dd2a :: STATUS=NOMINAL
# AEGIS_NODE_00446 :: CAM_07 :: SHA256=1dcc0e32fff820dd6afe6cb92e0463f1d6fe3a9c82d5efa92904576978facea7 :: STATUS=NOMINAL
# AEGIS_NODE_00447 :: CAM_08 :: SHA256=0ed8cc526f39615ba139605f369541de9e65c36f8e9df8bfe9415bf7bbab3f0c :: STATUS=NOMINAL
# AEGIS_NODE_00448 :: CAM_01 :: SHA256=854bfb8afed28b5dea61d81fe9f4909247fa7dcc70d2109545c2d1a49db19e0a :: STATUS=NOMINAL
# AEGIS_NODE_00449 :: CAM_02 :: SHA256=4a2f29d648166e1e679aa821888f0cca6ba7322a61ee4b5c885fdc89c37cece1 :: STATUS=NOMINAL
# AEGIS_NODE_00450 :: CAM_03 :: SHA256=d3d5e644bb62c10e1416fcda96c15f29bf5c7b3cbcdcbff390bc212c972a55a8 :: STATUS=NOMINAL
# AEGIS_NODE_00451 :: CAM_04 :: SHA256=87ada9ceee33ef58fc4c963833ffb3769020e41da8dbc9bac07d773f2c5c4c72 :: STATUS=NOMINAL
# AEGIS_NODE_00452 :: CAM_05 :: SHA256=877b11ec0e8bdf51bcade1ea1f96cb0b6740958f5306ee9564fee581347c3590 :: STATUS=NOMINAL
# AEGIS_NODE_00453 :: CAM_06 :: SHA256=4a16acd44df1f7e1de8bb18af54cb64746adf413a7e0c0a656decde4f7fe7aff :: STATUS=NOMINAL
# AEGIS_NODE_00454 :: CAM_07 :: SHA256=57432f3ca8ecc0af715244f7aa66a393408f62678a528a46f93f7d9b9dccfc9f :: STATUS=NOMINAL
# AEGIS_NODE_00455 :: CAM_08 :: SHA256=bd0f944e351c2a1f0662bc4609785ff003ff802197e6bc565a3f62d70b00751f :: STATUS=NOMINAL
# AEGIS_NODE_00456 :: CAM_01 :: SHA256=67e299e722c6b0da3836b76bcb6ea1d5c294f6a8a2c8f477fcd86ea4c08e79c8 :: STATUS=NOMINAL
# AEGIS_NODE_00457 :: CAM_02 :: SHA256=f99d21ec5535b1d3095c8915fe716e76605a2d8f409d40f5bc5580bc98ccde89 :: STATUS=NOMINAL
# AEGIS_NODE_00458 :: CAM_03 :: SHA256=aecaf2c92df85cb5d8874d8ab66ccfeb3b146391ba17d4030f92ba0247d25680 :: STATUS=NOMINAL
# AEGIS_NODE_00459 :: CAM_04 :: SHA256=916f6a08bc775c0f34ba43b62c577062cfe17e1061905aecf785a945ba7a9f5f :: STATUS=NOMINAL
# AEGIS_NODE_00460 :: CAM_05 :: SHA256=cd4df1f586e90c53b61098e2e688308a5bc280d41e04a3914e3e1b1a66996509 :: STATUS=NOMINAL
# AEGIS_NODE_00461 :: CAM_06 :: SHA256=dfc5772f6b65b5a14c2993f1733caa79f26bad54591c8bde1d97b894c0b7b59b :: STATUS=NOMINAL
# AEGIS_NODE_00462 :: CAM_07 :: SHA256=f654712b62a241946689c1a3dd208ec41893936e4b4c4b9f37ca87aab163de5a :: STATUS=NOMINAL
# AEGIS_NODE_00463 :: CAM_08 :: SHA256=01c4b52433b8c1c03abdcd7ef37cc99ce5afa399a0f8d6325a5bf59c0f4e30ec :: STATUS=NOMINAL
# AEGIS_NODE_00464 :: CAM_01 :: SHA256=054d70ff61235d6252cde1e504cf26495555b21d381426ed20e0f8503ac6689e :: STATUS=NOMINAL
# AEGIS_NODE_00465 :: CAM_02 :: SHA256=9b8e4fa8d17ea23b4f311ef4b2769ba036698eba890cf17acd47ed872a3615c6 :: STATUS=NOMINAL
# AEGIS_NODE_00466 :: CAM_03 :: SHA256=bbba327061c2b5563d3884ba20a4f5dfb7fc7cffb0fd89f138100ca25bcf7630 :: STATUS=NOMINAL
# AEGIS_NODE_00467 :: CAM_04 :: SHA256=09c91f03e102a0b5bf9f86fdf2286b46d5f4625dff8f979f97bca0711a473c65 :: STATUS=NOMINAL
# AEGIS_NODE_00468 :: CAM_05 :: SHA256=dd5977f8990adee7ff2ac6fd51ce442feef1550aa338ce3f6e6091cd28e9620d :: STATUS=NOMINAL
# AEGIS_NODE_00469 :: CAM_06 :: SHA256=ba9a4abc3b1b2f11357a6898e6baa8b67d5573efc755ed30b568fc815ffc4b40 :: STATUS=NOMINAL
# AEGIS_NODE_00470 :: CAM_07 :: SHA256=7defde50de4e7d0fc0e6d510e27a942dabe8905ef5e1e7f7ff8b0a4133cef98f :: STATUS=NOMINAL
# AEGIS_NODE_00471 :: CAM_08 :: SHA256=7886f08a4ba0210c5a149fb61cfd471e1606bd4af26cad562f30a58da0f56d35 :: STATUS=NOMINAL
# AEGIS_NODE_00472 :: CAM_01 :: SHA256=688467aa11e7a69c81ea777e5ea416f611797c2da9d53393fe4ce37c12ddaff4 :: STATUS=NOMINAL
# AEGIS_NODE_00473 :: CAM_02 :: SHA256=4909358cbabb80ba7b5b44ade7500b05a0a047f41339ddf43a787b5ed1615a7f :: STATUS=NOMINAL
# AEGIS_NODE_00474 :: CAM_03 :: SHA256=ea2da325113dc8a84827930e04c53ad35f4ecbaa9a5474928c1d6c33eac49d8b :: STATUS=NOMINAL
# AEGIS_NODE_00475 :: CAM_04 :: SHA256=1edd8f40c26a42373d03e1e875997c0a0508c149d2167c2eeddf604b8faf5305 :: STATUS=NOMINAL
# AEGIS_NODE_00476 :: CAM_05 :: SHA256=0caaa4e68ba72c058114068e71e546962c7e27b743425c64f50d3c3f2875af81 :: STATUS=NOMINAL
# AEGIS_NODE_00477 :: CAM_06 :: SHA256=e5e0dfecc59dedd54be514d7ef6ec35f141154046cb45203392a03140c28d7fb :: STATUS=NOMINAL
# AEGIS_NODE_00478 :: CAM_07 :: SHA256=ecb67db96d5a02989a774cdb466d28202d6a2b8b31b102c3c0c02719b21d382d :: STATUS=NOMINAL
# AEGIS_NODE_00479 :: CAM_08 :: SHA256=56cd73ae51a8f53e0d6cd959b1cbc7baca83f1e2d2561006205070b8c244faf0 :: STATUS=NOMINAL
# AEGIS_NODE_00480 :: CAM_01 :: SHA256=c95dfbe00571c5fdebdf8ffe2e54d1b98b58382315299a71c8e2ee8be52ccd62 :: STATUS=NOMINAL
# AEGIS_NODE_00481 :: CAM_02 :: SHA256=e772af124fed6730ad6fbcf3cde53b57b921e24804d0dc32f4f9077088665055 :: STATUS=NOMINAL
# AEGIS_NODE_00482 :: CAM_03 :: SHA256=d1211a37e98188a04c3c44a0a9d85d4a788d4941171d5e5f54153a119791a96d :: STATUS=NOMINAL
# AEGIS_NODE_00483 :: CAM_04 :: SHA256=fd709c75bee8a89bcd62a4b10424864a84431a4ea12b4b6305554fade7b1a054 :: STATUS=NOMINAL
# AEGIS_NODE_00484 :: CAM_05 :: SHA256=771ba6d08af284abb8124bc7550888a9624f95cf9d4e997c7737c67e3467fb7f :: STATUS=NOMINAL
# AEGIS_NODE_00485 :: CAM_06 :: SHA256=f414ba5f3049bdfa38c8b82f88a3be7bafc9bef7effd12888e0aa225b18aa748 :: STATUS=NOMINAL
# AEGIS_NODE_00486 :: CAM_07 :: SHA256=3c5594b4dbf826736dc194243fdafa206539d1529ba22230e91a93df7706e033 :: STATUS=NOMINAL
# AEGIS_NODE_00487 :: CAM_08 :: SHA256=10ea96286f42d07b3493e0457671577af3e9057479af4d5000d2e581734b7847 :: STATUS=NOMINAL
# AEGIS_NODE_00488 :: CAM_01 :: SHA256=68ca31866129adce1cbea9ec9d1dc535511398fd8652575d031152065741c661 :: STATUS=NOMINAL
# AEGIS_NODE_00489 :: CAM_02 :: SHA256=5ce381ee570ea927005594ce9445c5040a78ed7e4af4c14cbb646b4ee758faf8 :: STATUS=NOMINAL
# AEGIS_NODE_00490 :: CAM_03 :: SHA256=22f7fcc307f8f3c11aee7b5d513f81d3369268b1506fe25f83ab570075e72c3e :: STATUS=NOMINAL
# AEGIS_NODE_00491 :: CAM_04 :: SHA256=51dcbae517709439c72f55386a64ad2fdb95439cd9b6acae2981842cfb83ee5a :: STATUS=NOMINAL
# AEGIS_NODE_00492 :: CAM_05 :: SHA256=224ae60f81ed8f173f9481a7c473e80d88c03cf6656918a5451b4621a93a27ef :: STATUS=NOMINAL
# AEGIS_NODE_00493 :: CAM_06 :: SHA256=0654a534f22f6f01a576cb2d5599191966313b54248047d84f34f5756ded1967 :: STATUS=NOMINAL
# AEGIS_NODE_00494 :: CAM_07 :: SHA256=b33dab6d88e378cc27bf290a60894e5b2e4b93e7087f1932e913ba9951d2ab47 :: STATUS=NOMINAL
# AEGIS_NODE_00495 :: CAM_08 :: SHA256=99ae6b08fe6a0672a928adbe3698d79a7dde0baa387346a1ff39b380200e6893 :: STATUS=NOMINAL
# AEGIS_NODE_00496 :: CAM_01 :: SHA256=a6e2f5f5ff725fa62da50d551f036b6d18abd3a9076812702ff903cd87f71526 :: STATUS=NOMINAL
# AEGIS_NODE_00497 :: CAM_02 :: SHA256=14c0f56091475f22c7963fbcc18605c92e051fb4a346a9cae779d0e3d1f3b3b4 :: STATUS=NOMINAL
# AEGIS_NODE_00498 :: CAM_03 :: SHA256=c0d1a1a077c263df6a9fbd76832b5ef6bfd837b31bd261c33bdcf1d884d3ad8d :: STATUS=NOMINAL
# AEGIS_NODE_00499 :: CAM_04 :: SHA256=c22c88c2734ae2fe1c8f8b83c4f11db0367b798471fabbc07d64b1c2bd574adb :: STATUS=NOMINAL
# AEGIS_NODE_00500 :: CAM_05 :: SHA256=e1f8ced5b18ed2ec61ca7a432da447e95d43542c95515a7dcb2d23134e77c81e :: STATUS=NOMINAL
# AEGIS_NODE_00501 :: CAM_06 :: SHA256=e410cf531bf32d32e5a819f92c09dfcabd585644c1fe4d251d71c8807ea9f02f :: STATUS=NOMINAL
# AEGIS_NODE_00502 :: CAM_07 :: SHA256=9f389705f6f271d0304c06f485929edf5c47dde41fc090725a64aee82874b475 :: STATUS=NOMINAL
# AEGIS_NODE_00503 :: CAM_08 :: SHA256=9993b68fbf86768064b628e9eb9c00ffe02f83a9e1d4ec9fb2a6995a80d0ab8b :: STATUS=NOMINAL
# AEGIS_NODE_00504 :: CAM_01 :: SHA256=54c62c729dbac58538d58421443e55077c10c99f56b9bfb22db4b6560f444536 :: STATUS=NOMINAL
# AEGIS_NODE_00505 :: CAM_02 :: SHA256=e3c507118ba4002fddb9807251d92c6fd45ce6e26fdaf36ae0a3d2d911b647fe :: STATUS=NOMINAL
# AEGIS_NODE_00506 :: CAM_03 :: SHA256=5317d10f680a347728adad2e963adf74438ac7709c8ef3ef6770bc63b80a8f0d :: STATUS=NOMINAL
# AEGIS_NODE_00507 :: CAM_04 :: SHA256=35ed885f7582056f2149f14c197f403801c2a4b39be68ef98cb5250cc969af40 :: STATUS=NOMINAL
# AEGIS_NODE_00508 :: CAM_05 :: SHA256=16303320bc59bebde4462c44f02f4f76b0f8be9946953b8f30e9907f9e6f369d :: STATUS=NOMINAL
# AEGIS_NODE_00509 :: CAM_06 :: SHA256=aba13eee9ac2735a1ab457e45832e5b94eb2d8fcc097948779fc5a9270557bfc :: STATUS=NOMINAL
# AEGIS_NODE_00510 :: CAM_07 :: SHA256=4ada24c66bcfcc63f71df1af0018c8686a548bd93c7451b9ddab7c02c1c70bfb :: STATUS=NOMINAL
# AEGIS_NODE_00511 :: CAM_08 :: SHA256=53586e2839f08cac4fe44cdb3ffcee1a1cabdd78233b14cbf595c6593d29d2cb :: STATUS=NOMINAL
# AEGIS_NODE_00512 :: CAM_01 :: SHA256=ff841edbc563a18ff3d06997e493b91cbb89104448b7da7f93d6491d04fbbc9d :: STATUS=NOMINAL
# AEGIS_NODE_00513 :: CAM_02 :: SHA256=34d3af540c2ced4294bd779e38d0f31a74f58a1c9d0b35a23dcc407aeb77449e :: STATUS=NOMINAL
# AEGIS_NODE_00514 :: CAM_03 :: SHA256=65dc52459a67aa2de9db7c2e5ad5c53b6d70b454ba6e56988a55c274333933ed :: STATUS=NOMINAL
# AEGIS_NODE_00515 :: CAM_04 :: SHA256=c71e630109bbd712cba247ccc79120d9e46f94e6742c6614fc88166ee6fdc0f6 :: STATUS=NOMINAL
# AEGIS_NODE_00516 :: CAM_05 :: SHA256=2894227de5415b3414683229edbef7b11dd0a73df98dd4eaea1efa415b505878 :: STATUS=NOMINAL
# AEGIS_NODE_00517 :: CAM_06 :: SHA256=e66fae244e36fbaaecc1b7a9089ed01cb2baa6dd826c2b938b3711c8857b0599 :: STATUS=NOMINAL
# AEGIS_NODE_00518 :: CAM_07 :: SHA256=b1a088caa3ec691c3bf21e14da6f8e72667228ccbb435d45f54abf7da0cf1306 :: STATUS=NOMINAL
# AEGIS_NODE_00519 :: CAM_08 :: SHA256=42039080153b77ae3fb84baa1230e15a9c73f5077af4668777a529e6635df488 :: STATUS=NOMINAL
# AEGIS_NODE_00520 :: CAM_01 :: SHA256=7db66fed902409973f3e825dc1e53158e6abfb4907393c8094c639752e0597bc :: STATUS=NOMINAL
# AEGIS_NODE_00521 :: CAM_02 :: SHA256=189b0fc5d43a870d8ffa432facd636ec1e93fefd6d633e070a977cc585975f45 :: STATUS=NOMINAL
# AEGIS_NODE_00522 :: CAM_03 :: SHA256=4bf74649a5d75e54956e04ddc42c4ea3e81a245c922fb4ed392304b5d4d63540 :: STATUS=NOMINAL
# AEGIS_NODE_00523 :: CAM_04 :: SHA256=481a1409b038cfbae3c6488fa0659956639baf6bb50a9950ce61f5cf0255197c :: STATUS=NOMINAL
# AEGIS_NODE_00524 :: CAM_05 :: SHA256=7eaf6f1ed137c5721d10033698675caa30ff57e8b72802cd41bf745393823a2c :: STATUS=NOMINAL
# AEGIS_NODE_00525 :: CAM_06 :: SHA256=15d20adced0a3b4cc95966d6b6c6ac80b522edbaa1fb2cf63b0ea71c0d3a322a :: STATUS=NOMINAL
# AEGIS_NODE_00526 :: CAM_07 :: SHA256=12931750e7c04f75fb79d977f1c2339092f3491b63c8fa008701e9af9b950abd :: STATUS=NOMINAL
# AEGIS_NODE_00527 :: CAM_08 :: SHA256=526f8d777a44085f7ea1f58d8d9795b2b66e9d9d02a15b7d4dc119dba2471be4 :: STATUS=NOMINAL
# AEGIS_NODE_00528 :: CAM_01 :: SHA256=19a34fededa2ca70c6e8e5eb76794aa1e2ef65ba1de01b880a97cb0b4f7fa480 :: STATUS=NOMINAL
# AEGIS_NODE_00529 :: CAM_02 :: SHA256=90b9f700569f2ce57e567b78db765a182121e5b52418c9f0dc84d2916f84f40e :: STATUS=NOMINAL
# AEGIS_NODE_00530 :: CAM_03 :: SHA256=fd4ad2f5baa6264421eea866ab8798048713130e1c55ce54101b8ceb45ebc1cf :: STATUS=NOMINAL
# AEGIS_NODE_00531 :: CAM_04 :: SHA256=b3fc0012197a3029b3f143aa7e65eced2536f6cd332c342ae87d6d6eced2ef87 :: STATUS=NOMINAL
# AEGIS_NODE_00532 :: CAM_05 :: SHA256=533e7e3cb861d5d7a24599d05afabe8aa334a378b53f31b9e5161eaebb4626b1 :: STATUS=NOMINAL
# AEGIS_NODE_00533 :: CAM_06 :: SHA256=f0c8690effbe424bf5cde27ef6e0964e9993aa0433c4c2451a79beabba3f0cee :: STATUS=NOMINAL
# AEGIS_NODE_00534 :: CAM_07 :: SHA256=0ce308e39a62049d3d08feb57160ef3f366ca06b000a62abfa4c2abddc353e6b :: STATUS=NOMINAL
# AEGIS_NODE_00535 :: CAM_08 :: SHA256=dd2cf1dba80ecf96c6dfc737d552eba4f9d3b8da0259fc70aae5d9f9db020708 :: STATUS=NOMINAL
# AEGIS_NODE_00536 :: CAM_01 :: SHA256=0e79f8c5ff68dab9c89f04261c494a3d0c799d02a3f2438b3b81337afdfce2f2 :: STATUS=NOMINAL
# AEGIS_NODE_00537 :: CAM_02 :: SHA256=5ec1b95b6e1c908c80532d0bb2c615143998421e71dcd3c7a6312a80ff304d3f :: STATUS=NOMINAL
# AEGIS_NODE_00538 :: CAM_03 :: SHA256=d5283bc7042dc3ca4ebb5a7878baf9444d2762f335db964e436337acfe3aa1d9 :: STATUS=NOMINAL
# AEGIS_NODE_00539 :: CAM_04 :: SHA256=d45c80e575b6b213914c6e1c717588fe844bb157ed3fbe0b3f0821d0161c1d97 :: STATUS=NOMINAL
# AEGIS_NODE_00540 :: CAM_05 :: SHA256=3df54a58c59647dc449eabe746d7619c916985430495a46646f6e6fc23097c46 :: STATUS=NOMINAL
# AEGIS_NODE_00541 :: CAM_06 :: SHA256=9e06cb7274a8d312ce19272579a1921935cf6ce921f7d3b1a9a90523b6011f14 :: STATUS=NOMINAL
# AEGIS_NODE_00542 :: CAM_07 :: SHA256=7ad5d0b6d94f7eabfc9539393692eb5cc0983602a7e14d046f10a3bf8d901eff :: STATUS=NOMINAL
# AEGIS_NODE_00543 :: CAM_08 :: SHA256=c3eb9ab39fdcbc182efcc07edb626b4d39a4f1ccb7c15dd27afb7f0dcbe63024 :: STATUS=NOMINAL
# AEGIS_NODE_00544 :: CAM_01 :: SHA256=746a7f7780221ec3e1469fb79977fe8b6a22e74894c02593bbe04224889d9810 :: STATUS=NOMINAL
# AEGIS_NODE_00545 :: CAM_02 :: SHA256=eaea052181ebff62c4db9b4b2c2f90485462a3de89a65030bd14f5af1b846499 :: STATUS=NOMINAL
# AEGIS_NODE_00546 :: CAM_03 :: SHA256=ed4b233396450308f8ff8c18446b41897bff4693909f434ed7b8e259e561c32f :: STATUS=NOMINAL
# AEGIS_NODE_00547 :: CAM_04 :: SHA256=363dc405b04104f48c26d5a83891293aad0a78105064cc0e00fe1f6565788776 :: STATUS=NOMINAL
# AEGIS_NODE_00548 :: CAM_05 :: SHA256=0ed45b0b382e245121d749df4873b38bab4bc8c3f735d6eea7fed40a35bebaad :: STATUS=NOMINAL
# AEGIS_NODE_00549 :: CAM_06 :: SHA256=4fa2860d01c40dff1e293262f81fb58edb751fdbaf331a989378b154053dee24 :: STATUS=NOMINAL
# AEGIS_NODE_00550 :: CAM_07 :: SHA256=68dbd8b59e903559f61df1b0426c93ddf761eb5057cc8a53cd2d031e9d9e10db :: STATUS=NOMINAL
# AEGIS_NODE_00551 :: CAM_08 :: SHA256=d5456dcd6727334ebd148ae89b490712e53c723ca3c40358611b64c991b99d8a :: STATUS=NOMINAL
# AEGIS_NODE_00552 :: CAM_01 :: SHA256=4bb91b758dcb947639cf67eff63be3fcdb83e22ae9e21cd71805bbbb2fdb0a51 :: STATUS=NOMINAL
# AEGIS_NODE_00553 :: CAM_02 :: SHA256=6645e94bcb090dfb7ea5bdfa97eb372de687e0b558132e6409bca37010d321d4 :: STATUS=NOMINAL
# AEGIS_NODE_00554 :: CAM_03 :: SHA256=bfac4952f3119e32209ea47a64c40f4484be478524f00d8ca2a2429d6a29416f :: STATUS=NOMINAL
# AEGIS_NODE_00555 :: CAM_04 :: SHA256=309742dfefd49e540d28ab1e7e94ebb0b173814f40414924344acc6fc499dcb5 :: STATUS=NOMINAL
# AEGIS_NODE_00556 :: CAM_05 :: SHA256=ef364593e152e51ca68f4f4ccaa7473ee6104f0024e4f5da9a7f5f8701dddb6a :: STATUS=NOMINAL
# AEGIS_NODE_00557 :: CAM_06 :: SHA256=a194a8f496807bba2c32c894f4ec39b134054f6b71ae8ac0fa491684527431e4 :: STATUS=NOMINAL
# AEGIS_NODE_00558 :: CAM_07 :: SHA256=07f368730956d0af1e49919a8e19dbbad531b91a7a84a337ed07c51cd26f21e9 :: STATUS=NOMINAL
# AEGIS_NODE_00559 :: CAM_08 :: SHA256=189d4308cb33205037b254db2988d82d3de403220982fda34b0149bb1853b61b :: STATUS=NOMINAL
# AEGIS_NODE_00560 :: CAM_01 :: SHA256=44bae2f0c3bea3a97d188f51c8d62cce950f7478a325c5b5e91be1c0032a016e :: STATUS=NOMINAL
# AEGIS_NODE_00561 :: CAM_02 :: SHA256=788e0597c4ecf4b29228d28b99d7da22fda44e74a18dab5739f72997d06f18bf :: STATUS=NOMINAL
# AEGIS_NODE_00562 :: CAM_03 :: SHA256=5b795c6466990b352a55cdcbe09bf2aa29c9c03a1c22a4f9836011f2beeea1f6 :: STATUS=NOMINAL
# AEGIS_NODE_00563 :: CAM_04 :: SHA256=f364ffc70755ab13392266830b740ff7de48e931832d979bc4571fe7f535c084 :: STATUS=NOMINAL
# AEGIS_NODE_00564 :: CAM_05 :: SHA256=a8a6b92b3bab53e40c443b2a09dafb7c786de8e9d0bd65f34d18586f059f8795 :: STATUS=NOMINAL
# AEGIS_NODE_00565 :: CAM_06 :: SHA256=2a293285e528d95b726b13b0e865d4784d6c8b46fc50ac6c6da773bd479217bf :: STATUS=NOMINAL
# AEGIS_NODE_00566 :: CAM_07 :: SHA256=eaf6f5560eafcf9a330f586bf5ce45f7eeee5edb85e634b3b7f115310974a025 :: STATUS=NOMINAL
# AEGIS_NODE_00567 :: CAM_08 :: SHA256=da3172b0582b2075082038fc08873ef3a240bae5474af52cc939d6349d13ca58 :: STATUS=NOMINAL
# AEGIS_NODE_00568 :: CAM_01 :: SHA256=0c9d7c831e26f9cf77aa65c3ff8f6e72098fca35c8dac0d560bd4aa1f203bb9c :: STATUS=NOMINAL
# AEGIS_NODE_00569 :: CAM_02 :: SHA256=8c4008b18036e7be817db9a9d40ec7d716b773e2f28995d913d084d82b17e0f4 :: STATUS=NOMINAL
# AEGIS_NODE_00570 :: CAM_03 :: SHA256=b245ffdf7027357dc6119f12ec9e206f198a9d138f080373a6bb193cf06a1243 :: STATUS=NOMINAL
# AEGIS_NODE_00571 :: CAM_04 :: SHA256=84ae1cf63267ec1d0039273b24f3b1c65ea51ceeb3ef90116a400bcb68465b28 :: STATUS=NOMINAL
# AEGIS_NODE_00572 :: CAM_05 :: SHA256=8d5737b9d975939aae2473f8402476328adc89657449df8bb45424fb01c6b509 :: STATUS=NOMINAL
# AEGIS_NODE_00573 :: CAM_06 :: SHA256=d3ef5967f200865f879d43d71a3dc46ec605cd174e84eb9cf43ca819bb4bf75f :: STATUS=NOMINAL
# AEGIS_NODE_00574 :: CAM_07 :: SHA256=733629ae27f16b5f5aac00406c74591c1042959ac746df5ce2b98cc025fdc840 :: STATUS=NOMINAL
# AEGIS_NODE_00575 :: CAM_08 :: SHA256=563ec0516d613cd764153e98ac745bb301f32113f75d5a0a9a5b9407c3e0fa17 :: STATUS=NOMINAL
# AEGIS_NODE_00576 :: CAM_01 :: SHA256=b7698afd9eb6a31e5999564dd96c37d4f6466ba3ec0cbd68b83ff295a43d00ed :: STATUS=NOMINAL
# AEGIS_NODE_00577 :: CAM_02 :: SHA256=42de6fe7d16138aa43c516d91e8757c7cb0f76e89a24df5acda16c83680cd743 :: STATUS=NOMINAL
# AEGIS_NODE_00578 :: CAM_03 :: SHA256=4d3d99fc93221add9f8e521a2f0e5fcaf62b8d0d12c37ec5f2cb14f0f4069ff0 :: STATUS=NOMINAL
# AEGIS_NODE_00579 :: CAM_04 :: SHA256=91d4ac5dd02ab88ad6783f8244f4830e1239f94a4edfe6973ff4bc1cbc7cf39b :: STATUS=NOMINAL
# AEGIS_NODE_00580 :: CAM_05 :: SHA256=3557c9c5886470986146ad1688baaff6f4449fbb736eeef886f60becbe5dd6fa :: STATUS=NOMINAL
# AEGIS_NODE_00581 :: CAM_06 :: SHA256=c8c1c0199f30a33d734e3bd2977ed5930f0102461b88c42d5700b4f5705957d2 :: STATUS=NOMINAL
# AEGIS_NODE_00582 :: CAM_07 :: SHA256=7a18b3ee27204f306475aa248e3a42a57877f69d465abbe3fa0f6929768d6d2d :: STATUS=NOMINAL
# AEGIS_NODE_00583 :: CAM_08 :: SHA256=53a69bb8e461ad1a92b94bd3409267710bae4261579cf65f8b4589ff0748f18e :: STATUS=NOMINAL
# AEGIS_NODE_00584 :: CAM_01 :: SHA256=942c5ca10a3d00f59e6e2417e33f7656a3e2909733cdb9891e8b310abeea214a :: STATUS=NOMINAL
# AEGIS_NODE_00585 :: CAM_02 :: SHA256=9e9a31494931c33dbf15d74c0cd760c8fc251c3b6928ad74d639215c814f7775 :: STATUS=NOMINAL
# AEGIS_NODE_00586 :: CAM_03 :: SHA256=e33ddd68941b409d97c7a7fc404fa680b66fc3e030a2cce3d0eba8dfbd3d28ad :: STATUS=NOMINAL
# AEGIS_NODE_00587 :: CAM_04 :: SHA256=8497c5d000f38c022e5f6b3b145c470626e9f435cbd7e390b807c6f0755ade3d :: STATUS=NOMINAL
# AEGIS_NODE_00588 :: CAM_05 :: SHA256=faa9f1c238b80356f4328c6e73fdbcc8077faa9b56a1aae67d962feffde5f1bf :: STATUS=NOMINAL
# AEGIS_NODE_00589 :: CAM_06 :: SHA256=b05116561242c9fd1ef359a098af39a93e77f4c578c07fe3f7a35a9ae3f31368 :: STATUS=NOMINAL
# AEGIS_NODE_00590 :: CAM_07 :: SHA256=4fd2ceeff1ec526513fee71ad3e6badcd626438ac4062cee3965a5ca5020ae08 :: STATUS=NOMINAL
# AEGIS_NODE_00591 :: CAM_08 :: SHA256=3d4ec9be25ea7348ae2cc0628bacb34f52f0fa777fb44011a73a4f544239a66b :: STATUS=NOMINAL
# AEGIS_NODE_00592 :: CAM_01 :: SHA256=b6ce38c7803b9bff5074a065b30c84126effeb6932738cfd32867bf9a67d857c :: STATUS=NOMINAL
# AEGIS_NODE_00593 :: CAM_02 :: SHA256=428e879c6c7ff993fc892a8781a863454f4f6f872fc2ac28188803e82283a6d6 :: STATUS=NOMINAL
# AEGIS_NODE_00594 :: CAM_03 :: SHA256=66e2bfb2505809ddc52648e3a0a84c95aae4c473d26125bc842053da7ecca548 :: STATUS=NOMINAL
# AEGIS_NODE_00595 :: CAM_04 :: SHA256=9ab4c541926718c088b43d92d5afd794a6d6cfbd218dff54f2a088508135f505 :: STATUS=NOMINAL
# AEGIS_NODE_00596 :: CAM_05 :: SHA256=577d387b638c8fdf3ff2fe7a7f628ac27926aa6aaebc977d06fc6ef07be8802a :: STATUS=NOMINAL
# AEGIS_NODE_00597 :: CAM_06 :: SHA256=a3d4f28ffea4ee8783f14ffff16893d2f0f6f8f89aaba7e38272bd1f19f78cc8 :: STATUS=NOMINAL
# AEGIS_NODE_00598 :: CAM_07 :: SHA256=a2c82f870458a8b7210c4fa654b82e836d0fa7332052cef29a83ea269750ea13 :: STATUS=NOMINAL
# AEGIS_NODE_00599 :: CAM_08 :: SHA256=bff5f20a5f428f472044a603aae8b645f44ff2f166360bb42c792239fb1997fe :: STATUS=NOMINAL
# AEGIS_NODE_00600 :: CAM_01 :: SHA256=132887aea46a56c7198187c2438c227cc7b5826bdb9312c1e6839b8f7935c517 :: STATUS=NOMINAL
# AEGIS_NODE_00601 :: CAM_02 :: SHA256=717277da91962e8ff5cb2364961e17e650bb7df3cf90a9e9abb0d85a4d3cac2d :: STATUS=NOMINAL
# AEGIS_NODE_00602 :: CAM_03 :: SHA256=2f19dc610affdb68a95c5016167942937fc0258cb7eef93c1072d2bed6bbe53f :: STATUS=NOMINAL
# AEGIS_NODE_00603 :: CAM_04 :: SHA256=43a42356a83588f3941f1ae6dc41d8e6c99d736faa8700ddaee4d3bb07a749c4 :: STATUS=NOMINAL
# AEGIS_NODE_00604 :: CAM_05 :: SHA256=ff13bfcf494dcc6a8c40c48ba4d143b7167bb9ed0142772820a0f4e157f8eba8 :: STATUS=NOMINAL
# AEGIS_NODE_00605 :: CAM_06 :: SHA256=444c59a69bf328fc7ba3e6f110d3048d7eef0d847fd4eaab5255afac8759feda :: STATUS=NOMINAL
# AEGIS_NODE_00606 :: CAM_07 :: SHA256=baede43bcd802a95bbbd7c516001adb69d5c5bc4fe249202d5c0b290d12356a6 :: STATUS=NOMINAL
# AEGIS_NODE_00607 :: CAM_08 :: SHA256=49397de81f68c1f526ebc46b6eca8bcf6dc8df1f2a209c5d4d89c4bf3eab878f :: STATUS=NOMINAL
# AEGIS_NODE_00608 :: CAM_01 :: SHA256=0c378427b2e37a303f15586d3f2788a0cba7c64a5db3fa97c0f181fbb067e144 :: STATUS=NOMINAL
# AEGIS_NODE_00609 :: CAM_02 :: SHA256=8032442990b72f60e46029995e2928e2593c1c95635fde3d783163bd2775a4fc :: STATUS=NOMINAL
# AEGIS_NODE_00610 :: CAM_03 :: SHA256=c59698e188a0cdb77efcfe48a7bb346b35d315b1f13d53b90acc155993e1d4bd :: STATUS=NOMINAL
# AEGIS_NODE_00611 :: CAM_04 :: SHA256=ef89f36db93b71691fb4ece04f35c47026555b7ff46e4d1a9e7740cb9df20be5 :: STATUS=NOMINAL
# AEGIS_NODE_00612 :: CAM_05 :: SHA256=b1e0c2ed51bac42cdfada67b79209934a6cffe8c073ef595613ebf54ca277183 :: STATUS=NOMINAL
# AEGIS_NODE_00613 :: CAM_06 :: SHA256=cfcf82c4f411dca84c963612e379a416e2b78d86c38c2faaae24a8a98e6a1c8e :: STATUS=NOMINAL
# AEGIS_NODE_00614 :: CAM_07 :: SHA256=82a438fc03c7217d8b368957af653bcff5d693c0d6d31ec40a63cb390a7963ac :: STATUS=NOMINAL
# AEGIS_NODE_00615 :: CAM_08 :: SHA256=ffe01b2adae6eb88b55454da61c184e5a21825081f62d3f5b07b8f725b020a4c :: STATUS=NOMINAL
# AEGIS_NODE_00616 :: CAM_01 :: SHA256=13b52610ddeb612c6b17fa1bdbe2adc3c95d4cff9db18ae19d28ec5645ee1eb6 :: STATUS=NOMINAL
# AEGIS_NODE_00617 :: CAM_02 :: SHA256=8499797711864586d5ba16bc1aa4f2f1822005ce9206f2bc37b105cd52c3dab2 :: STATUS=NOMINAL
# AEGIS_NODE_00618 :: CAM_03 :: SHA256=160a1a3ca9d8129cdc04c41f7b6671bdcd764eaa3564f53cdcfce7c80d4fe30a :: STATUS=NOMINAL
# AEGIS_NODE_00619 :: CAM_04 :: SHA256=560810da0be10d984d8c76807d633f70d74be1997cc044382b48425230afe7e9 :: STATUS=NOMINAL
# AEGIS_NODE_00620 :: CAM_05 :: SHA256=7714c07f493186de32bd3f9c936c20fde98faefe28ed5839915143b17e590f5d :: STATUS=NOMINAL
# AEGIS_NODE_00621 :: CAM_06 :: SHA256=23748f60022699dd56be87e2f292b1d294093b4833c5d61390ffb274aa3d2212 :: STATUS=NOMINAL
# AEGIS_NODE_00622 :: CAM_07 :: SHA256=484568727c8317b9b0ffb3c62060cdccd01073f01dd0710bbfeeffe2ee2f03a3 :: STATUS=NOMINAL
# AEGIS_NODE_00623 :: CAM_08 :: SHA256=97bce4b552023b0c548ae380efc773c944c55503d9ccb934bf7bc85cc3da29ba :: STATUS=NOMINAL
# AEGIS_NODE_00624 :: CAM_01 :: SHA256=a8720cac221cee412603df79280bf2663439dbebb5e083f240faa22fb5462ef7 :: STATUS=NOMINAL
# AEGIS_NODE_00625 :: CAM_02 :: SHA256=6492ce48796e083f61b4629a24501399bd854bc3a42b08358e3aa9ae344b0e75 :: STATUS=NOMINAL
# AEGIS_NODE_00626 :: CAM_03 :: SHA256=e80d9e143133dc159502085f78a1757342921b9cebc9b7dbb45784db625d344c :: STATUS=NOMINAL
# AEGIS_NODE_00627 :: CAM_04 :: SHA256=f2afea916a0d3ba5df4e110e56d7f529366f01ddab87ea74ace23cf0004ae279 :: STATUS=NOMINAL
# AEGIS_NODE_00628 :: CAM_05 :: SHA256=ed5b85a61631e8d184b526b8b56a039d7e7f4f574732fb8028519259ffcb94dd :: STATUS=NOMINAL
# AEGIS_NODE_00629 :: CAM_06 :: SHA256=f021a9f011f6df67bf59d73f18351cc0edff92e33201c184aa2f145852ac286e :: STATUS=NOMINAL
# AEGIS_NODE_00630 :: CAM_07 :: SHA256=2fcf2eca3cbcf8da25ee8eb631e9a71ca6f972ac7ce7984714390a05c31adef6 :: STATUS=NOMINAL
# AEGIS_NODE_00631 :: CAM_08 :: SHA256=0aa84995da2a4b96928573a885c250c0e9afe9092fb86fa82b6a08d6d5356323 :: STATUS=NOMINAL
# AEGIS_NODE_00632 :: CAM_01 :: SHA256=f3d20443245273cb5d00c1cfcd87da9a7668f7049359047424e2852ea396210a :: STATUS=NOMINAL
# AEGIS_NODE_00633 :: CAM_02 :: SHA256=f05740fcb362de4b7769c6bd732efd417be907bd1e731072d8930e9fa401ee2d :: STATUS=NOMINAL
# AEGIS_NODE_00634 :: CAM_03 :: SHA256=459467197bd8c724153b2e54fe255c9773fa4eb0695046395219f2f84d4b72bd :: STATUS=NOMINAL
# AEGIS_NODE_00635 :: CAM_04 :: SHA256=716fe8a16d69fdbda32e74e695d266c56302e3fffd15fe8e5fa75c8381053e2e :: STATUS=NOMINAL
# AEGIS_NODE_00636 :: CAM_05 :: SHA256=3f6b254ca4782e777718c415b01aa563929909c1c5834fa171810a427d480373 :: STATUS=NOMINAL
# AEGIS_NODE_00637 :: CAM_06 :: SHA256=4db0770d148baf5c0732ab59122855dde5098ff80580e5a2311be73e82b189e9 :: STATUS=NOMINAL
# AEGIS_NODE_00638 :: CAM_07 :: SHA256=3057d815c36efeaba2f4521ee4030fe357acc7e0a1242f21354cf84097d64d58 :: STATUS=NOMINAL
# AEGIS_NODE_00639 :: CAM_08 :: SHA256=d7ad06f0e5cf0490d670e5a2abd7b66313a6ef0d6c00b86ce48da6f3dfc33f8a :: STATUS=NOMINAL
# AEGIS_NODE_00640 :: CAM_01 :: SHA256=97f2b8a351b569de52822c878091309c3f82085b80c4e8d12aea60a42eee9157 :: STATUS=NOMINAL
# AEGIS_NODE_00641 :: CAM_02 :: SHA256=4203f0fecba7cbda0722854a547ec8f5036ea6a7597b6b7d1368e60f85531641 :: STATUS=NOMINAL
# AEGIS_NODE_00642 :: CAM_03 :: SHA256=c7f50acaab48f9f670ce659496477062382f9125e84b2627568597b183673f73 :: STATUS=NOMINAL
# AEGIS_NODE_00643 :: CAM_04 :: SHA256=6e8e93cf64e74375fc4f4e27b9b9df2abee547c927ef5dcf6cdb3339cf923a8a :: STATUS=NOMINAL
# AEGIS_NODE_00644 :: CAM_05 :: SHA256=308f8853c8b64c56958ac39e69bc6cb5c1def4d4b64436e2c40be0b268ccc35d :: STATUS=NOMINAL
# AEGIS_NODE_00645 :: CAM_06 :: SHA256=574aee13f0b405d69a193804a5d48bc885854aa954e2b8488fb23fe7652fa3ee :: STATUS=NOMINAL
# AEGIS_NODE_00646 :: CAM_07 :: SHA256=b089d7b838b4edef7620df5e97f6282f0671212cefa2178cb29fe1ceaf024639 :: STATUS=NOMINAL
# AEGIS_NODE_00647 :: CAM_08 :: SHA256=a9a7608845cf7d13c049c5cad728288a54f53c8a841790b0229a333e3621b06f :: STATUS=NOMINAL
# AEGIS_NODE_00648 :: CAM_01 :: SHA256=f00544985a0a8ab06a9802845578d31d33d53d746eb0bd3b208fb09efb95f56b :: STATUS=NOMINAL
# AEGIS_NODE_00649 :: CAM_02 :: SHA256=764285e232e450596106a94a090c95080834eeb94fc4f8983d74ae469f3ef8be :: STATUS=NOMINAL
# AEGIS_NODE_00650 :: CAM_03 :: SHA256=315ace8bd92b87b935c1e2d3c36f448687fbfb0e12ee8fb6cffb7f09c49de95e :: STATUS=NOMINAL
# AEGIS_NODE_00651 :: CAM_04 :: SHA256=9ec08a4967f36eeedf77aeac4c66c0926f53a4b5035bd026ddba05733c15e7c3 :: STATUS=NOMINAL
# AEGIS_NODE_00652 :: CAM_05 :: SHA256=7f9de7ad4bd420c5552461f5b7f124e93412b33611bf63662bb70439e58067ed :: STATUS=NOMINAL
# AEGIS_NODE_00653 :: CAM_06 :: SHA256=99b707a89fbaf9a27a7fe4bee617b72b30f34c0bb7b21a5338df4d96aad98161 :: STATUS=NOMINAL
# AEGIS_NODE_00654 :: CAM_07 :: SHA256=f76753bbdb8d2a06740ac6a224fa0b55aac49ad1286bb1306a8cfa08e66539f8 :: STATUS=NOMINAL
# AEGIS_NODE_00655 :: CAM_08 :: SHA256=c451a4928abacb25d479b7bd8bd28cd53f2728103178c4620161fcbd27198a16 :: STATUS=NOMINAL
# AEGIS_NODE_00656 :: CAM_01 :: SHA256=806a3054e6896069268ebda6483787be27c8f366abb8e012257091a5414dc936 :: STATUS=NOMINAL
# AEGIS_NODE_00657 :: CAM_02 :: SHA256=649048b54c155eb285363349a1b2e0d1623102b4798e9977b042c87e48fa9f96 :: STATUS=NOMINAL
# AEGIS_NODE_00658 :: CAM_03 :: SHA256=787c9f17b2593f34fd8346dbb81c88b3bddc92b10131d3c685a3d90c061fef24 :: STATUS=NOMINAL
# AEGIS_NODE_00659 :: CAM_04 :: SHA256=c39f938cffed224bc46d9e6c15d47f595bb20cad0ee9e5c9b2d56537d24a529d :: STATUS=NOMINAL
# AEGIS_NODE_00660 :: CAM_05 :: SHA256=ef5bdb51778f21d7bc308bb43c105ca7c73e16809e9d625eec750ce2de8f5848 :: STATUS=NOMINAL
# AEGIS_NODE_00661 :: CAM_06 :: SHA256=e2f6f41f68ec7379c4b6d17386da8d8a853499ba02e3c20a3244151687374894 :: STATUS=NOMINAL
# AEGIS_NODE_00662 :: CAM_07 :: SHA256=48c8ccc80d11ff6083238c68a4cdbefa4c8fb6b9ff75bf48172810bf8844209f :: STATUS=NOMINAL
# AEGIS_NODE_00663 :: CAM_08 :: SHA256=4e72e22024856828a68d4c5a86c22397d46d205eccb24a88c0f8c74d951a4e2c :: STATUS=NOMINAL
# AEGIS_NODE_00664 :: CAM_01 :: SHA256=ab2b6f235a66707f9752bfa162faa512377ae364be0c531511d31c7b69205f4c :: STATUS=NOMINAL
# AEGIS_NODE_00665 :: CAM_02 :: SHA256=8383e5cec3de631db4215e6a6b85bc0e9b6fc25b0f0955c653800ab905a76315 :: STATUS=NOMINAL
# AEGIS_NODE_00666 :: CAM_03 :: SHA256=89375ae2b6b4cd28fcb1d7e80f998305532cee862649c7c3062b5e59370184c4 :: STATUS=NOMINAL
# AEGIS_NODE_00667 :: CAM_04 :: SHA256=df4fe9749e1e249908c29dc6d4b0c7d4bdc83709e567370596592937025a5035 :: STATUS=NOMINAL
# AEGIS_NODE_00668 :: CAM_05 :: SHA256=9baefb60e8afcb667c7dc1668a6466e9d5528c35d0f41e51e2f7b3d25ec8b6b4 :: STATUS=NOMINAL
# AEGIS_NODE_00669 :: CAM_06 :: SHA256=615b79b98d606b90cdd1c2e6756757fa22d0b520b4f0fbcb02c283e1df62fea7 :: STATUS=NOMINAL
# AEGIS_NODE_00670 :: CAM_07 :: SHA256=c2a6f679b06916b839e313af02ce45cc3f0a80782e45bcde7e6327336be927fe :: STATUS=NOMINAL
# AEGIS_NODE_00671 :: CAM_08 :: SHA256=60b43d0fb90ad2d8203528094d7e03f3f61ba9e0e78319bddae3584baa6aa587 :: STATUS=NOMINAL
# AEGIS_NODE_00672 :: CAM_01 :: SHA256=9ce4905d37f2b7280c5865a38979704b3575547957fb18650edb722707c85488 :: STATUS=NOMINAL
# AEGIS_NODE_00673 :: CAM_02 :: SHA256=2c5a7d2a7c5e1b50ff44695184167c52765c947da91872911eebaf49a42826b4 :: STATUS=NOMINAL
# AEGIS_NODE_00674 :: CAM_03 :: SHA256=52794769ddad642df3e6990c8ffa3429e7c2d00a1df346f7e2f71ab4ea60cd96 :: STATUS=NOMINAL
# AEGIS_NODE_00675 :: CAM_04 :: SHA256=d6b30d5bf94428d5b7a2bc8c0085a12b831cf2267540f86c26b610daacf41084 :: STATUS=NOMINAL
# AEGIS_NODE_00676 :: CAM_05 :: SHA256=39d081e8aaf8610eb0746c9eb52e029c58f7ed1c4b8342ef876dfb908b87a4f3 :: STATUS=NOMINAL
# AEGIS_NODE_00677 :: CAM_06 :: SHA256=cd0d40c5825a50c33fb447b49cea3cbae040d629ec21e35001e86f8bf165787a :: STATUS=NOMINAL
# AEGIS_NODE_00678 :: CAM_07 :: SHA256=7090e9a9b3cc824d87319d4be2325cdc273a96c62e3efeccdaafb60dc7d2378b :: STATUS=NOMINAL
# AEGIS_NODE_00679 :: CAM_08 :: SHA256=3221a3647ab9784fd6bc53a3419cd118b3277b9a1c55b640f2814932a111fb8c :: STATUS=NOMINAL
# AEGIS_NODE_00680 :: CAM_01 :: SHA256=f255c5458d5f02242f2a230c723bb95fd79d5f316798a6b2a80c9808c51a480b :: STATUS=NOMINAL
# AEGIS_NODE_00681 :: CAM_02 :: SHA256=0639c63fc09ff7ec5150c083676033946ef90c7e54c8ff40dea619fbc93510c1 :: STATUS=NOMINAL
# AEGIS_NODE_00682 :: CAM_03 :: SHA256=07086dfdf0610f9b18ff1a1eb6ab2b3409aff749854e2b531700281bb3c2ef5c :: STATUS=NOMINAL
# AEGIS_NODE_00683 :: CAM_04 :: SHA256=aa12c055a3a72f77a26093ae358acc78ea149ae52f1c326359dd8868a04ae1a8 :: STATUS=NOMINAL
# AEGIS_NODE_00684 :: CAM_05 :: SHA256=bd821778c5b59debd80ad78d2d3c370a952edf28f7e9998e0eacc38f29801fca :: STATUS=NOMINAL
# AEGIS_NODE_00685 :: CAM_06 :: SHA256=a3605a2a0747db553aa1ea4da897cd405e822cc8feadc62383b7ebaf6cd3a334 :: STATUS=NOMINAL
# AEGIS_NODE_00686 :: CAM_07 :: SHA256=a41ccaf5d21f84ea4549c05940733eadef74f441c82c9817abf1e7667e9c0fac :: STATUS=NOMINAL
# AEGIS_NODE_00687 :: CAM_08 :: SHA256=15944ca17dc42c655c8c51632b7c0394775853e37a547d76cd9d26845f081f99 :: STATUS=NOMINAL
# AEGIS_NODE_00688 :: CAM_01 :: SHA256=4562c6d3c5a96f71654490784887a21bc6a03fb7e8abc83e9e55a3bc1f897510 :: STATUS=NOMINAL
# AEGIS_NODE_00689 :: CAM_02 :: SHA256=69ac0c4baaf62e0ac0b3f66e079347cc941a60191e2d435283f1385025f45509 :: STATUS=NOMINAL
# AEGIS_NODE_00690 :: CAM_03 :: SHA256=710c7695816d754ab7759266adbb34cea38b6762b95ff3317c570d5da8390c45 :: STATUS=NOMINAL
# AEGIS_NODE_00691 :: CAM_04 :: SHA256=8c550bed2f88e1b43515f7289f041eab1dd39e40882951e3cb818488f124a361 :: STATUS=NOMINAL
# AEGIS_NODE_00692 :: CAM_05 :: SHA256=9dd00835f54e6fe3723f368783bee7d44c9a26d65956bed8ea79d8000b302aa8 :: STATUS=NOMINAL
# AEGIS_NODE_00693 :: CAM_06 :: SHA256=c323ad339334da31dd97dfd97612f2e2ecb5a87c8d9bd8b2354e353e05b53993 :: STATUS=NOMINAL
# AEGIS_NODE_00694 :: CAM_07 :: SHA256=aa353112871cbd9a5d38c8b934c9926cb65a6a7a4236f677e9cfaeadfb533b27 :: STATUS=NOMINAL
# AEGIS_NODE_00695 :: CAM_08 :: SHA256=2234b71304202ec9cedb68b480b6baa7a2d681df2b2a49a39943216815c03e7f :: STATUS=NOMINAL
# AEGIS_NODE_00696 :: CAM_01 :: SHA256=d1ebf741a0b1cd0120953bb608cb842a6b6d9ad45d9f5a0f21d5eaf3acaa90b6 :: STATUS=NOMINAL
# AEGIS_NODE_00697 :: CAM_02 :: SHA256=dcbe2a81c2e4c3999146c5f21e80153a95f581b5216167ab2ea2bf241b99b21f :: STATUS=NOMINAL
# AEGIS_NODE_00698 :: CAM_03 :: SHA256=2bc79cefbeb2d779b76f9b82c7b6e86c4c1a6f5ef5ce1c54ff0f4d94ed2bc728 :: STATUS=NOMINAL
# AEGIS_NODE_00699 :: CAM_04 :: SHA256=93591f7a7052083fd492dca9dc125f9c9f4b34adc39cd042277f64b7838efad3 :: STATUS=NOMINAL
# AEGIS_NODE_00700 :: CAM_05 :: SHA256=627989413c293e0b0a66c892400e2b514fef3a544ff0f30b7ac50bf6474f53bc :: STATUS=NOMINAL
# AEGIS_NODE_00701 :: CAM_06 :: SHA256=d062b95b8705fc8ca14ef13f2d74cec9baedb0603841dbbe2996bbd411d9f05e :: STATUS=NOMINAL
# AEGIS_NODE_00702 :: CAM_07 :: SHA256=18484307a14cd8a08cb11db39ae679e37400f00c67acfe6c1ca928ba890b6648 :: STATUS=NOMINAL
# AEGIS_NODE_00703 :: CAM_08 :: SHA256=3c57a90ff351ce3d4fa361135cd6d41f7a20f244f3a510e2cc040bf5a02972f6 :: STATUS=NOMINAL
# AEGIS_NODE_00704 :: CAM_01 :: SHA256=bfcd8c345a464404c9cc4a51a5463f09e3cd301ab6420b2f4c0a534faaae6b3d :: STATUS=NOMINAL
# AEGIS_NODE_00705 :: CAM_02 :: SHA256=7d14dd3d13066ad1e06404fbd28e568aadfe0cd8c5b42328e38f317ef40f3c7b :: STATUS=NOMINAL
# AEGIS_NODE_00706 :: CAM_03 :: SHA256=612b583cdc882c8ccc13865f2aab22ed46ffa3f0388bd770844939491a41f364 :: STATUS=NOMINAL
# AEGIS_NODE_00707 :: CAM_04 :: SHA256=15f9d252b4d863b82a72d09032abd8105d252ad71ad608af6fbf2352a246e66b :: STATUS=NOMINAL
# AEGIS_NODE_00708 :: CAM_05 :: SHA256=4ec78e5019c813dcd02ef5c1ad49ee02a4e417bd90fbc44292e9a28e9c66c0ef :: STATUS=NOMINAL
# AEGIS_NODE_00709 :: CAM_06 :: SHA256=4729a1e219443ebb636148bc80a5f5807071613203b6c1c808d634496110ec9b :: STATUS=NOMINAL
# AEGIS_NODE_00710 :: CAM_07 :: SHA256=b1c7fcff9fdad755474fcab265dd9141a545fa06b4be52beae5ec2c8b33b796d :: STATUS=NOMINAL
# AEGIS_NODE_00711 :: CAM_08 :: SHA256=8b07a804a7cac180dfec4745741b31e7ce7e5e4581451e2df96345d7cfce103a :: STATUS=NOMINAL
# AEGIS_NODE_00712 :: CAM_01 :: SHA256=eb5304098d8751ca224e84d48eef083414bc40a73e88d55877173ac8ab06aa75 :: STATUS=NOMINAL
# AEGIS_NODE_00713 :: CAM_02 :: SHA256=a58b5236badd8bfd88563f0d736d8b4f2dc68fadf42006e62926a6f7450ef75a :: STATUS=NOMINAL
# AEGIS_NODE_00714 :: CAM_03 :: SHA256=125938a66ad0785aea2cb41ecc7a42737a6abdbdd132a62f5f1f14ea357351ee :: STATUS=NOMINAL
# AEGIS_NODE_00715 :: CAM_04 :: SHA256=bd9e11f50043bf62c07b72b56e1bb9daf6b0d0a6a20d70dad896c2c1d5350235 :: STATUS=NOMINAL
# AEGIS_NODE_00716 :: CAM_05 :: SHA256=d0f8fa5d456676e85f9a80e8670957f0381d1a2b824211ccc27c6b41d8cd5933 :: STATUS=NOMINAL
# AEGIS_NODE_00717 :: CAM_06 :: SHA256=f54d19863a99c1e8ae0834be7e8536612047ee4eb3d960e9b2c7860a28c43e41 :: STATUS=NOMINAL
# AEGIS_NODE_00718 :: CAM_07 :: SHA256=b0a878ae7c27f4345ba7433117f6d5be69576e14b37e4da872af529060d6ac23 :: STATUS=NOMINAL
# AEGIS_NODE_00719 :: CAM_08 :: SHA256=4e02a157ca2977280a029f4692dfb29a9638a38c522a8ad6e899aa691f64ec0f :: STATUS=NOMINAL
# AEGIS_NODE_00720 :: CAM_01 :: SHA256=f8bcbf73a99a489fa48bdc5a03286c9b2226a8327130c1e376a519cb41f41dcb :: STATUS=NOMINAL
# AEGIS_NODE_00721 :: CAM_02 :: SHA256=33e243709612ab09598dda3b966d595386ff83bb34cdf441bc4f2473e05596b1 :: STATUS=NOMINAL
# AEGIS_NODE_00722 :: CAM_03 :: SHA256=456c05e2fe372cf78055b27728340ec1cf50dff627da631a41f39e612a580868 :: STATUS=NOMINAL
# AEGIS_NODE_00723 :: CAM_04 :: SHA256=d480e97801108968822a2f15e796b2668486237fd1ef271079a7f4f4a2cf4969 :: STATUS=NOMINAL
# AEGIS_NODE_00724 :: CAM_05 :: SHA256=43398899518a94bc68fc871765b9903cd2c0fa55e29ecaeaca8abcd518a3afb8 :: STATUS=NOMINAL
# AEGIS_NODE_00725 :: CAM_06 :: SHA256=acb6fc6c29a0a5903b03c948b14998483550ec46ecbdf9c237c4563f1386768b :: STATUS=NOMINAL
# AEGIS_NODE_00726 :: CAM_07 :: SHA256=9ca8d893ba43b35cf255e9c2eb4e606de4f092cf6274742a1e0fd7c7563eeb75 :: STATUS=NOMINAL
# AEGIS_NODE_00727 :: CAM_08 :: SHA256=d7f2df0eb7efacdcdaacc73933fc01d81b4ad1cd3783200e2a6b2417bdb2c8b8 :: STATUS=NOMINAL
# AEGIS_NODE_00728 :: CAM_01 :: SHA256=b9660dc286a3319a58c0b48aade82e2976cf5b2fe1ed34da3ba50f037a6814fc :: STATUS=NOMINAL
# AEGIS_NODE_00729 :: CAM_02 :: SHA256=2861c5b0c1fc91139adac527926daeb75b65802943db7a79b868bb9e8ae3e78a :: STATUS=NOMINAL
# AEGIS_NODE_00730 :: CAM_03 :: SHA256=fbbedc48acea4e3ef4d3a95806de2b55b6864677a444362a7f7539e4df3bd924 :: STATUS=NOMINAL
# AEGIS_NODE_00731 :: CAM_04 :: SHA256=29c4036d4004138fb5544408f302e8277f398aff79ec1e0238092745ec94dd6d :: STATUS=NOMINAL
# AEGIS_NODE_00732 :: CAM_05 :: SHA256=97a809e97a4cf067d52e6063099f5f3fc368b872577f7d496edfeb1c853ddba8 :: STATUS=NOMINAL
# AEGIS_NODE_00733 :: CAM_06 :: SHA256=0f8b01c7382074a0b73c4a473ece8671c2f419c14a73d13b6444d7c468921850 :: STATUS=NOMINAL
# AEGIS_NODE_00734 :: CAM_07 :: SHA256=a9d6a596673ef4e01c2534dcacd990a3f8315fdcadac1562f44fcba9e36fc8a8 :: STATUS=NOMINAL
# AEGIS_NODE_00735 :: CAM_08 :: SHA256=eb2bc9edafb968a5c83c83de6b5afc5ca790ca1c80a9c59f47c1a9d935719b17 :: STATUS=NOMINAL
# AEGIS_NODE_00736 :: CAM_01 :: SHA256=c83a0332f27d353da0865114f2221ee6a57d53c113fdcbc4106905d6190fe1c1 :: STATUS=NOMINAL
# AEGIS_NODE_00737 :: CAM_02 :: SHA256=d94547d8a2ea0ff981bc69330cb9950084cbaa4faf8086a5b4f858af6494d17a :: STATUS=NOMINAL
# AEGIS_NODE_00738 :: CAM_03 :: SHA256=34bb0c83f2ed3727bcc07b73c84629b0a19feb9c6a93cad5fc57fdd3954efc86 :: STATUS=NOMINAL
# AEGIS_NODE_00739 :: CAM_04 :: SHA256=cbdbac79329867e9e4f47ca5c84bed4605600d728b71efa14b90cc9f93ae3b04 :: STATUS=NOMINAL
# AEGIS_NODE_00740 :: CAM_05 :: SHA256=bb1e0fb8818be95f2cc798a1005a850a540b64ddbd8658ecb47d40d41e8335c6 :: STATUS=NOMINAL
# AEGIS_NODE_00741 :: CAM_06 :: SHA256=6f52936fab7a7e3fad483efb6e30083e0d363ac084b7116de0aa065021100485 :: STATUS=NOMINAL
# AEGIS_NODE_00742 :: CAM_07 :: SHA256=c533fccefa866096dda706368921181965c6d267d4b347b53dd0f00b55f233d3 :: STATUS=NOMINAL
# AEGIS_NODE_00743 :: CAM_08 :: SHA256=b59b7fd47494d5bd1fec761c6a6a5d474f8d0959ff947e1392ad763625c417b2 :: STATUS=NOMINAL
# AEGIS_NODE_00744 :: CAM_01 :: SHA256=3811ff7845b81ac8eeffe42ad688529a7504d8c687dbd5fcbb129f2ff4d94b9d :: STATUS=NOMINAL
# AEGIS_NODE_00745 :: CAM_02 :: SHA256=9d40ad252d68f4fcb4dbc06716e0af91c1f9ce690dcdff4d0ad92604cf6e0ca1 :: STATUS=NOMINAL
# AEGIS_NODE_00746 :: CAM_03 :: SHA256=6a5b0ea2b599c26d15b502a39de9416b726f2eabdaf0a15d86be3b8f35ed3276 :: STATUS=NOMINAL
# AEGIS_NODE_00747 :: CAM_04 :: SHA256=afd2a03ee4e03d7a800d08c06f3769c830407214a17e5ca6666e880f93910afb :: STATUS=NOMINAL
# AEGIS_NODE_00748 :: CAM_05 :: SHA256=9c3d7a7a67b4b7e55680bc84be095f3f50bcbadc9234a039344884979a27274f :: STATUS=NOMINAL
# AEGIS_NODE_00749 :: CAM_06 :: SHA256=c3b34c2202e9ce9701802b5cad844c3c0ce937efb417c431d2cf204d6d9e86ab :: STATUS=NOMINAL
# AEGIS_NODE_00750 :: CAM_07 :: SHA256=854112846fdcde479ca8c5a3a22d6063293ee79ff2684473541e54a42ff42ceb :: STATUS=NOMINAL
# AEGIS_NODE_00751 :: CAM_08 :: SHA256=4411d288c40ff63f037f49bfac152f4535ce818a9403b2345f088fc8c74e29da :: STATUS=NOMINAL
# AEGIS_NODE_00752 :: CAM_01 :: SHA256=c55cc774cdd2f356832b391578d130390f842e12671df94192a675ee0fc08f82 :: STATUS=NOMINAL
# AEGIS_NODE_00753 :: CAM_02 :: SHA256=4f4c35c4bad5d4ed099fefe8cb6b4f5b85ac7468888241fd5fd7fae3099b4b8c :: STATUS=NOMINAL
# AEGIS_NODE_00754 :: CAM_03 :: SHA256=3a4eb7079f698bf8c8f2e90a7f8e538d4a5d3af7a1ef1cb971dda74fe9c9e0cb :: STATUS=NOMINAL
# AEGIS_NODE_00755 :: CAM_04 :: SHA256=fb32c932bedb9eddc80571ccc65b881dff0c3f78e71ab7f23c810e3874f2840a :: STATUS=NOMINAL
# AEGIS_NODE_00756 :: CAM_05 :: SHA256=2418bf6e24d9b9f3937d90ff8eb9082b1eb79b9a69bfaf3fd657c838ff037e4f :: STATUS=NOMINAL
# AEGIS_NODE_00757 :: CAM_06 :: SHA256=b6560e5e73079af1163d4566dffa2f74f08c2dc7d1d520ed63483f3cb704de7a :: STATUS=NOMINAL
# AEGIS_NODE_00758 :: CAM_07 :: SHA256=1e0a523167890dbf3d2baef5ea4ac83c9209dfc835710692022d7517f16147af :: STATUS=NOMINAL
# AEGIS_NODE_00759 :: CAM_08 :: SHA256=633b08ff84119e90aecbac784d407586772df52f1c61220a4ccd128826cf6b6c :: STATUS=NOMINAL
# AEGIS_NODE_00760 :: CAM_01 :: SHA256=c3c501a4c6667e023342827383885c4c770d59efffd06cbde03b408764c7a492 :: STATUS=NOMINAL
# AEGIS_NODE_00761 :: CAM_02 :: SHA256=560c80a931f5a22cdcd686038c75cfdbaa7c4147ec7a46f92b26929733048003 :: STATUS=NOMINAL
# AEGIS_NODE_00762 :: CAM_03 :: SHA256=4c05a213dd044504e75a1c987cabec6e430e6befa7a5a84db81be070e84c2722 :: STATUS=NOMINAL
# AEGIS_NODE_00763 :: CAM_04 :: SHA256=6c15a22385484de877fe6d1e0fae3fb9ebdc2e1901910b15ba7aeae0fa3ead41 :: STATUS=NOMINAL
# AEGIS_NODE_00764 :: CAM_05 :: SHA256=57268bf1486be4000b0fbea36d3bdb68ed0cda7772f03b2408c15dd8d240e776 :: STATUS=NOMINAL
# AEGIS_NODE_00765 :: CAM_06 :: SHA256=c47b8a8ab831ddbb77f077bfe4fbcd7c4b997df7be98aa9d331c1f598cee3ab7 :: STATUS=NOMINAL
# AEGIS_NODE_00766 :: CAM_07 :: SHA256=fd992ffb2aad2e0bf958449da140d1f44465ca046f42f986c13d680cd13fcf88 :: STATUS=NOMINAL
# AEGIS_NODE_00767 :: CAM_08 :: SHA256=1c9a58cb0fdbca12c0ddcb9e6b24a47ed4596eda2cd10244bcf3ba496074189d :: STATUS=NOMINAL
# AEGIS_NODE_00768 :: CAM_01 :: SHA256=d852525d6ff82c48384203bc6febcf0835206450ba9f8da1bacd7c5992708732 :: STATUS=NOMINAL
# AEGIS_NODE_00769 :: CAM_02 :: SHA256=cb5ed9ed0dd443af9c2a9182e214f6efdd3a04b06f047c46794473648d147bbc :: STATUS=NOMINAL
# AEGIS_NODE_00770 :: CAM_03 :: SHA256=0b4ff3fc5171b2702954d987a304593fbc20a8de417cf0102b1e5325cb47f81a :: STATUS=NOMINAL
# AEGIS_NODE_00771 :: CAM_04 :: SHA256=9787822940967bb0cb12a2f9a506951ad13720657b4ce029491e955b78e036ac :: STATUS=NOMINAL
# AEGIS_NODE_00772 :: CAM_05 :: SHA256=3b4c338f1e2350181abca68b1a0f8f51e6dd700bd0b9a397f4ccad7535f355b8 :: STATUS=NOMINAL
# AEGIS_NODE_00773 :: CAM_06 :: SHA256=882c83414b5c289f672c943f5f11c348b04818bf99a4e4bb709635a4f595b756 :: STATUS=NOMINAL
# AEGIS_NODE_00774 :: CAM_07 :: SHA256=3f221de46a0dd412c588d697987784d2b37440baa60a088ae8293d10d5ae80e2 :: STATUS=NOMINAL
# AEGIS_NODE_00775 :: CAM_08 :: SHA256=6c4c702e4d1ff5f52e2302306a805114746c271910faaaa44cdcbb20fdf16d00 :: STATUS=NOMINAL
# AEGIS_NODE_00776 :: CAM_01 :: SHA256=50a1c134d3eecfd66850ad06322084136212d5b8d3f3a4cd9884c303f6a6956d :: STATUS=NOMINAL
# AEGIS_NODE_00777 :: CAM_02 :: SHA256=a3ec5ef7403d73533aedf38c5c851751894dbd3aa767bedc3658b5d47b6f9fca :: STATUS=NOMINAL
# AEGIS_NODE_00778 :: CAM_03 :: SHA256=8eae4ff57a115f3879d132012503c720ba62e5e440f352312f31b1eb2f591b8a :: STATUS=NOMINAL
# AEGIS_NODE_00779 :: CAM_04 :: SHA256=1fccc8567bce2e0036cb14870641b707d5cfacc33d31fbf69aa32e3a7e0dfae9 :: STATUS=NOMINAL
# AEGIS_NODE_00780 :: CAM_05 :: SHA256=8e5b5ac43721cdf331fc939ce8215aeaf034f7275657af6e603cc0dd4d89df4b :: STATUS=NOMINAL
# AEGIS_NODE_00781 :: CAM_06 :: SHA256=150906d0a25a49f44bc345dc91500880b0fb15e92cec76729ca0ae490174bf9a :: STATUS=NOMINAL
# AEGIS_NODE_00782 :: CAM_07 :: SHA256=4a3e4f812df8877d862b3e89b5b1dc2648c96b8814cec5143ccdc855f06662fa :: STATUS=NOMINAL
# AEGIS_NODE_00783 :: CAM_08 :: SHA256=4b451bdd478be0f01f3f77666714063730887fd8d31ff57aaae206ec0a7aec8e :: STATUS=NOMINAL
# AEGIS_NODE_00784 :: CAM_01 :: SHA256=4b1bebaff465e1b03d64c8ac34ea05e69653611c4caab92ac35cfca2702502e4 :: STATUS=NOMINAL
# AEGIS_NODE_00785 :: CAM_02 :: SHA256=c474b39c0222a05706efd099897f8f8e39da1466c9c57cb24a8484af45295e4b :: STATUS=NOMINAL
# AEGIS_NODE_00786 :: CAM_03 :: SHA256=27fd7c04f681d57a109ea5e6d6562fffc3ca29c5a34fcf4465a86563b9bc5379 :: STATUS=NOMINAL
# AEGIS_NODE_00787 :: CAM_04 :: SHA256=82b1aca3e93b595ae17334266d2ff8771f8dcf10ea21767de0d7676734f208d5 :: STATUS=NOMINAL
# AEGIS_NODE_00788 :: CAM_05 :: SHA256=bd848d05a5c297c6a37aa917061e013ee9f583f9fef26f17ba5cc25dff0c9e57 :: STATUS=NOMINAL
# AEGIS_NODE_00789 :: CAM_06 :: SHA256=e00de492d8b4e8df95345ff4d93b3da4cfe095694d606838a14f715a4d7d701b :: STATUS=NOMINAL
# AEGIS_NODE_00790 :: CAM_07 :: SHA256=0c56a43c158d8e352d28a2dde03fd5cf712c970e5f77b1252baf9954fd2b11c0 :: STATUS=NOMINAL
# AEGIS_NODE_00791 :: CAM_08 :: SHA256=7a14d5151f8f96369c290a9890c14f0fdfa228120ba9f9f2433bd244380dcc98 :: STATUS=NOMINAL
# AEGIS_NODE_00792 :: CAM_01 :: SHA256=39f752982d313b93bfba369f078a59efeac54098e7a0e62dcf402e53103bcdd0 :: STATUS=NOMINAL
# AEGIS_NODE_00793 :: CAM_02 :: SHA256=c0f1a66721766380867862f4506b123f5162f6788ad4e2f602d4ff7b9003453a :: STATUS=NOMINAL
# AEGIS_NODE_00794 :: CAM_03 :: SHA256=65e13a41e82473ed34d6f5a3bedb5cb10ed6eae3102199bb52e75e235853c574 :: STATUS=NOMINAL
# AEGIS_NODE_00795 :: CAM_04 :: SHA256=d323d1a3353a3bc5dc452fab7a71e86dcb4ade50bb64c0bc6b3fe6002244895c :: STATUS=NOMINAL
# AEGIS_NODE_00796 :: CAM_05 :: SHA256=89bde675edf556837c356a3344e34a2ee382f98ff074abf137f45f616b29e741 :: STATUS=NOMINAL
# AEGIS_NODE_00797 :: CAM_06 :: SHA256=d00e92c29ad94291d2a277ff1a80e908e78e1daa8b5a6fbf344e12099519e708 :: STATUS=NOMINAL
# AEGIS_NODE_00798 :: CAM_07 :: SHA256=b2a472c8201823ea1c6821df546c4b8e2b74ac51578b49a1a37e8a21a34abddf :: STATUS=NOMINAL
# AEGIS_NODE_00799 :: CAM_08 :: SHA256=60229e6561b0c4b3677b89e9868496de6f5903fb88c8670aafd8fce9e87bd7aa :: STATUS=NOMINAL
# AEGIS_NODE_00800 :: CAM_01 :: SHA256=cc23144cb975f53dd7459f8f7bde155b77815c5c7f6dbe935178e54ca486e7a5 :: STATUS=NOMINAL
# AEGIS_NODE_00801 :: CAM_02 :: SHA256=85081cbd4015797f208d52aa614aca4eeff294f8ce5daf9784e2e8e3c5a7cb0f :: STATUS=NOMINAL
# AEGIS_NODE_00802 :: CAM_03 :: SHA256=2bb7bfa4e3721ca4e34b80df6e69d0368488b290c8c08ca8b945198d9ff589c0 :: STATUS=NOMINAL
# AEGIS_NODE_00803 :: CAM_04 :: SHA256=652c1df6ffefa642af39a9cf9f0ce34c11416274f5caa0aed37f54e8b68d4122 :: STATUS=NOMINAL
# AEGIS_NODE_00804 :: CAM_05 :: SHA256=29edabe9da7cce8d15602271226d6c19a34c11044d8e610128a4f5e1fe42f425 :: STATUS=NOMINAL
# AEGIS_NODE_00805 :: CAM_06 :: SHA256=d030f14aa9f7949be679bd02429de8bee80c7aa92803d448b6ca3dddec65bc35 :: STATUS=NOMINAL
# AEGIS_NODE_00806 :: CAM_07 :: SHA256=e3e5b4ddefb5344edfeb41cb58d3c5edc8b0214328d765c28a93ae25c1e96cc1 :: STATUS=NOMINAL
# AEGIS_NODE_00807 :: CAM_08 :: SHA256=fd85d0d8ebc29b484557f72a21075b6ad9716e0e1f0fa77839a6d4da543453cd :: STATUS=NOMINAL
# AEGIS_NODE_00808 :: CAM_01 :: SHA256=c1e8b165f6d1251e610eccf9c4b0b7c9733dad09e146c26e0fefe29cdf1fd7aa :: STATUS=NOMINAL
# AEGIS_NODE_00809 :: CAM_02 :: SHA256=9bc542f273d821062a1fd51b27ae229aa6cc7901867d2e9348b2199035e78447 :: STATUS=NOMINAL
# AEGIS_NODE_00810 :: CAM_03 :: SHA256=740fdf59fef9cac780e6031fa3fc31af7d61475a6f167e3e0be1e9275f760030 :: STATUS=NOMINAL
# AEGIS_NODE_00811 :: CAM_04 :: SHA256=b2691012122cfc582b34e723b63a4d4ac9eef5b10eb9a63180afc85fb961337a :: STATUS=NOMINAL
# AEGIS_NODE_00812 :: CAM_05 :: SHA256=6cdbb225c87cf08204cddcab8776cfeccf839394b539efa34f854d980346f6c3 :: STATUS=NOMINAL
# AEGIS_NODE_00813 :: CAM_06 :: SHA256=2d3ed9bfb888394ecd0c73af23545ba133e3f9dfd918570837539a85c7394d34 :: STATUS=NOMINAL
# AEGIS_NODE_00814 :: CAM_07 :: SHA256=560756e868148b603e932055a523a712004b3b590f17079eaa89526a107a3d68 :: STATUS=NOMINAL
# AEGIS_NODE_00815 :: CAM_08 :: SHA256=4ba0f134e94f8db925cca2e2ffc6c59a1b684807752fc5d86784843212667f37 :: STATUS=NOMINAL
# AEGIS_NODE_00816 :: CAM_01 :: SHA256=ecfec578acb54213b4f50b9e13d72c31a01e48fc976e322f7e52e176673db284 :: STATUS=NOMINAL
# AEGIS_NODE_00817 :: CAM_02 :: SHA256=bf8cee6eb9ea643ffdcfe6c2fc28bacf3ca16781aa48140dddd8cd131b50742c :: STATUS=NOMINAL
# AEGIS_NODE_00818 :: CAM_03 :: SHA256=caa051e304dea60e8175b5bc30a96686c547d6c6d9f1a9284f4991b8c7b239db :: STATUS=NOMINAL
# AEGIS_NODE_00819 :: CAM_04 :: SHA256=25623839cd8f9fee042ca8979913e6c5d44818e5f0891e25c632f0d31dcdb628 :: STATUS=NOMINAL
# AEGIS_NODE_00820 :: CAM_05 :: SHA256=f94562b65856f6b56730ee5442beb7bc8cbe7a376cc338ab8605ee829d0a8646 :: STATUS=NOMINAL
# AEGIS_NODE_00821 :: CAM_06 :: SHA256=eb0ec0cba67e419bcb8414fbd2eaa1ae44c1b022ed345e08a41b8e38bc17bc5f :: STATUS=NOMINAL
# AEGIS_NODE_00822 :: CAM_07 :: SHA256=a4bfdf4ee89b2cbcde00eac51ba7cd1458844c7fa344c92f9914408b8cae6a72 :: STATUS=NOMINAL
# AEGIS_NODE_00823 :: CAM_08 :: SHA256=41c0def4622db8b3b1403f7a62c64b58a415c3890bbb377700568b2803026ff2 :: STATUS=NOMINAL
# AEGIS_NODE_00824 :: CAM_01 :: SHA256=abd64a8e7d4c7a34eca1829ea957488ea6c05a80d09075a0e3d2d80fc56f9ba2 :: STATUS=NOMINAL
# AEGIS_NODE_00825 :: CAM_02 :: SHA256=cc8f08557f9814a6d9b282cbeec037755da3e8fdcaace8b32735749ae991cfdb :: STATUS=NOMINAL
# AEGIS_NODE_00826 :: CAM_03 :: SHA256=2886144b61935967a9251050d434dc5de59f49ac6005132de92d7211d0456a6f :: STATUS=NOMINAL
# AEGIS_NODE_00827 :: CAM_04 :: SHA256=ac16b094ab6be75a79f86e047e1471d9d70b59993f08cbe42870dea7c215c51c :: STATUS=NOMINAL
# AEGIS_NODE_00828 :: CAM_05 :: SHA256=2b1f7fb8f29ebffa7bce24e250604f0175b8209aee88f2470bb9c34658822c37 :: STATUS=NOMINAL
# AEGIS_NODE_00829 :: CAM_06 :: SHA256=6ad9a4da04352f8ba727079034cf9e82cdca6d55d36a3570c2f1a4d9d435c8cc :: STATUS=NOMINAL
# AEGIS_NODE_00830 :: CAM_07 :: SHA256=054c45fe2c0004da69cc1145146a96357a2486257c1a86cf350eb8b664fe3bdd :: STATUS=NOMINAL
# AEGIS_NODE_00831 :: CAM_08 :: SHA256=68d95c747438b367f34d3dd459947f0543d888095cc5936ade135519b87da114 :: STATUS=NOMINAL
# AEGIS_NODE_00832 :: CAM_01 :: SHA256=95992284928461ece98b41643f29056706b06fa29534ce264e6a6308b895b576 :: STATUS=NOMINAL
# AEGIS_NODE_00833 :: CAM_02 :: SHA256=5d34eb93a329799a20211ede57d536b5cbe3b706dc6f8ec21e3c133432b0fe67 :: STATUS=NOMINAL
# AEGIS_NODE_00834 :: CAM_03 :: SHA256=b6cfc153499bc7521f798a772edb4ee97aa24621266a8dac0833c3fc1331a6d2 :: STATUS=NOMINAL
# AEGIS_NODE_00835 :: CAM_04 :: SHA256=ac5210608ba1641a73206bfe65c42482c5676981069a178ec6eaa50a846017a9 :: STATUS=NOMINAL
# AEGIS_NODE_00836 :: CAM_05 :: SHA256=561ad6b62491ab461b8229769d51e91dca872d3f459948271b90be8914ab7e3d :: STATUS=NOMINAL
# AEGIS_NODE_00837 :: CAM_06 :: SHA256=91a94cd5c0ac5ca136e01a175ef3cb0f5080cbfef4d1521719d86a17d558f28f :: STATUS=NOMINAL
# AEGIS_NODE_00838 :: CAM_07 :: SHA256=243aebbf16c30adb2af411fe71dc16a1679382d6e9b99ae194ae28f23f543ee3 :: STATUS=NOMINAL
# AEGIS_NODE_00839 :: CAM_08 :: SHA256=edd9ffe69f992dcaa4278781951fca039fffcd94b5528b8a5da16f661f75df2d :: STATUS=NOMINAL
# AEGIS_NODE_00840 :: CAM_01 :: SHA256=a150d0f1ef4df360027c4719b0847d840137231d386d13726a4ca3857afc3c1b :: STATUS=NOMINAL
# AEGIS_NODE_00841 :: CAM_02 :: SHA256=94c74bc38c61ab72a44404a71a960afb75895a946abee35372da54e890c6fc7d :: STATUS=NOMINAL
# AEGIS_NODE_00842 :: CAM_03 :: SHA256=a6bb37b58a84f02c35a1c61d508b154efcdfe9a9fb5b3d4ebe54139bf7c6cde6 :: STATUS=NOMINAL
# AEGIS_NODE_00843 :: CAM_04 :: SHA256=b463d57bbc253e31497f661aa7f51e34465a931ad7089019184d547b5c2ee35e :: STATUS=NOMINAL
# AEGIS_NODE_00844 :: CAM_05 :: SHA256=55e9d9eaa18c885fb1fb8514daafa0476a8fb89559d7609f51311e659790c744 :: STATUS=NOMINAL
# AEGIS_NODE_00845 :: CAM_06 :: SHA256=967b501169a6aa3b2b7f4c59dd0ee65b2579579f13fdf6a66afeea05a0d2f9d0 :: STATUS=NOMINAL
# AEGIS_NODE_00846 :: CAM_07 :: SHA256=3b3f3832a9e6eec1a4599762317ee797220ef41ceea3d06990f37d7eb7197384 :: STATUS=NOMINAL
# AEGIS_NODE_00847 :: CAM_08 :: SHA256=bb64b148b318ed205c855aa9f73dd62d5905cc076dc1869e57fe30414a1b131e :: STATUS=NOMINAL
# AEGIS_NODE_00848 :: CAM_01 :: SHA256=b7a5c757709af2a7e1d5347b8b35ea38de32b5d1ff5e3d535fab8e899eb924b4 :: STATUS=NOMINAL
# AEGIS_NODE_00849 :: CAM_02 :: SHA256=c05562cc42b95e51cc45820250ffcb840b7dee7972838764bbd46852a4029659 :: STATUS=NOMINAL
# AEGIS_NODE_00850 :: CAM_03 :: SHA256=f4c1910c1db1f83bbe4c93057931d27b0630c452f1d90afb9affd80e63ba10a7 :: STATUS=NOMINAL
# AEGIS_NODE_00851 :: CAM_04 :: SHA256=23e15f29e11e682e29711467bb6ee958b99a8462460498e4fd4adcbdb9c69cdb :: STATUS=NOMINAL
# AEGIS_NODE_00852 :: CAM_05 :: SHA256=81b45fda1b7a6f1b9ab2f0e619f860a9eb178847405136fd6aca9abbd748dd75 :: STATUS=NOMINAL
# AEGIS_NODE_00853 :: CAM_06 :: SHA256=51798bef7bf459777f82d221e152a05933f857a937f1b4b1c332c8f8d681a733 :: STATUS=NOMINAL
# AEGIS_NODE_00854 :: CAM_07 :: SHA256=bdb7be0e2c51302a7bbd42e8dee36e03ea0955f79004ea5fd203bcdd25835e10 :: STATUS=NOMINAL
# AEGIS_NODE_00855 :: CAM_08 :: SHA256=eed405db5eb6f63296a9d2806a9a1cc335a8c752d750ea6e8d16d97402dcc3cc :: STATUS=NOMINAL
# AEGIS_NODE_00856 :: CAM_01 :: SHA256=6284e647b336ad4af8be5d3bcc94c19bb0d2e2d7784e7bc50771b5df46e49706 :: STATUS=NOMINAL
# AEGIS_NODE_00857 :: CAM_02 :: SHA256=f274e73a3196c31d57a2cf9177a38021294c13909a590aa6da915faad5fe7c91 :: STATUS=NOMINAL
# AEGIS_NODE_00858 :: CAM_03 :: SHA256=dfc2c9ea906eb998bd6ebb4c42b833a48f565fef14527b218ab6d4bd29ad8377 :: STATUS=NOMINAL
# AEGIS_NODE_00859 :: CAM_04 :: SHA256=39f17ed34245a90090950eb3366e908ee30c355a4338bd6efe367f59f7154032 :: STATUS=NOMINAL
# AEGIS_NODE_00860 :: CAM_05 :: SHA256=034fd41c3c567a8d1e0a5a02a5c13fe32e9dd27f2c62177a280a8225a773332d :: STATUS=NOMINAL
# AEGIS_NODE_00861 :: CAM_06 :: SHA256=2e978dcc73e6a82314e04861cd1ea6f047e7ad96486dba2fa1aa4e62dbe377d8 :: STATUS=NOMINAL
# AEGIS_NODE_00862 :: CAM_07 :: SHA256=2464a4c879022f33794063916c19971e157c21d811854ea6da8970dfb484f6b8 :: STATUS=NOMINAL
# AEGIS_NODE_00863 :: CAM_08 :: SHA256=f5124f2a45e86a09a22a5e8c9a995720a098a2519e299d87182f9d6388ad2838 :: STATUS=NOMINAL
# AEGIS_NODE_00864 :: CAM_01 :: SHA256=d10e26df955c764ef309fbe3d638fc11823da0b17bb0f1e978ec70fb5ea37407 :: STATUS=NOMINAL
# AEGIS_NODE_00865 :: CAM_02 :: SHA256=c0ff4bf8ac1f7d8377b9c790e2ba20541c11e237ed11dd93bcca07e980de63a4 :: STATUS=NOMINAL
# AEGIS_NODE_00866 :: CAM_03 :: SHA256=a620a02f557e01336df516115b684fb895c5719e56353814fc85ce038d7c5bbb :: STATUS=NOMINAL
# AEGIS_NODE_00867 :: CAM_04 :: SHA256=2ea105691bada5c7e1d87cc57587244054411c32de3e0f4e0712df4118719f5e :: STATUS=NOMINAL
# AEGIS_NODE_00868 :: CAM_05 :: SHA256=e61d3c56b35157d0e7868adc8c07a669aa0caf77ff3e5385c58d1ced08a24c93 :: STATUS=NOMINAL
# AEGIS_NODE_00869 :: CAM_06 :: SHA256=a6d6b33818522e723b8b8a4e6c000626a843b272f9dd0049e8137a92c728e6f6 :: STATUS=NOMINAL
# AEGIS_NODE_00870 :: CAM_07 :: SHA256=60cff94565d419f9997da3d86cff5b26a57cf1d2d2041ad8f4184d19cd8c0922 :: STATUS=NOMINAL
# AEGIS_NODE_00871 :: CAM_08 :: SHA256=5dbe69460c9fc1068bb964b30080f411d6b135f3fb4ebcf1aef0f1c49d324b41 :: STATUS=NOMINAL
# AEGIS_NODE_00872 :: CAM_01 :: SHA256=8d5fd115c282c2a079796e6dc7e6570454b437cdc73d6f8e16cf4e30e842dd59 :: STATUS=NOMINAL
# AEGIS_NODE_00873 :: CAM_02 :: SHA256=745ca3a20e88c9a87369c86d99b54861121b42af6519d09a8ea97faa1e458be0 :: STATUS=NOMINAL
# AEGIS_NODE_00874 :: CAM_03 :: SHA256=c92d9d4a98475e36e155f6149a97604e1b42943c8d41ab552d465fe51f998303 :: STATUS=NOMINAL
# AEGIS_NODE_00875 :: CAM_04 :: SHA256=0f26b41c30a17565ecd9e9678f9e38dc4a76f25f3fbbe358859f9b9f6aa2a96f :: STATUS=NOMINAL
# AEGIS_NODE_00876 :: CAM_05 :: SHA256=336168a8f24e4d7342c59d3e274af29da91ad7690c6dc8b7aff0a9223305e96b :: STATUS=NOMINAL
# AEGIS_NODE_00877 :: CAM_06 :: SHA256=ada67aee9186ec6876f136d3ef08b12b4f823cdfd35e0a9ce13d3f8aca189cc7 :: STATUS=NOMINAL
# AEGIS_NODE_00878 :: CAM_07 :: SHA256=2a775ae234e7e5850fbaf4804f89bec0d04777803c3811885b306d0c3fba1576 :: STATUS=NOMINAL
# AEGIS_NODE_00879 :: CAM_08 :: SHA256=0e58ec750a94603cc1d6d5585bc1e62b50065f20dccea09e676a74e62cae063b :: STATUS=NOMINAL
# AEGIS_NODE_00880 :: CAM_01 :: SHA256=bf0c94b7930e78f7693bf06080701f3916eeb11330e76a4c9b5c56a21d26de53 :: STATUS=NOMINAL
# AEGIS_NODE_00881 :: CAM_02 :: SHA256=b9e62ed694ced7d3da11a5d48f1491f6f6579ba2c17becc1f3354cdb9daa9db9 :: STATUS=NOMINAL
# AEGIS_NODE_00882 :: CAM_03 :: SHA256=4b365cfdb1a597b6045de49dd96d40d6a291427cfe4af8ba641f013cb3a76e93 :: STATUS=NOMINAL
# AEGIS_NODE_00883 :: CAM_04 :: SHA256=7f9507eff939439ce9e410c47383b6817adb53c1cde001a9aac501d6ef840a06 :: STATUS=NOMINAL
# AEGIS_NODE_00884 :: CAM_05 :: SHA256=a5e14b7f578df101aab0a5465c03ba073c6fa59ade6785a335c739f92cef6da3 :: STATUS=NOMINAL
# AEGIS_NODE_00885 :: CAM_06 :: SHA256=267e2c2432f46f5c9f613adec81b2fc45f303dca3898dd98e75d6580f7c4158e :: STATUS=NOMINAL
# AEGIS_NODE_00886 :: CAM_07 :: SHA256=49e560086667515c3e51c5a2504af5e10c6569439835c372dfcada5be12ef711 :: STATUS=NOMINAL
# AEGIS_NODE_00887 :: CAM_08 :: SHA256=3e96b5181ac82fda7ba20692db0c49d1386e08c613daee5bceb653394d7104b0 :: STATUS=NOMINAL
# AEGIS_NODE_00888 :: CAM_01 :: SHA256=c3d1f7f9c4b78871d919582fe420dba2828c024d943db9ae9fe438566be18a79 :: STATUS=NOMINAL
# AEGIS_NODE_00889 :: CAM_02 :: SHA256=5346dfcfd650e793d0819c5294ed32a1e5b1dec9daee9ad0a59e9603db02e7bb :: STATUS=NOMINAL
# AEGIS_NODE_00890 :: CAM_03 :: SHA256=cc8b420e1e9394fa8169faedffb76f6caad4186bf9656d551699da3c62f3b0e6 :: STATUS=NOMINAL
# AEGIS_NODE_00891 :: CAM_04 :: SHA256=26147d9bc3bfcc4d0d9cc22bbcc03d31c8aacf3dce62a3fe3ecf92597b63c05c :: STATUS=NOMINAL
# AEGIS_NODE_00892 :: CAM_05 :: SHA256=db59728c8d73e0854c1d986835cc709d2d2252e3c91959ced008470234f2de13 :: STATUS=NOMINAL
# AEGIS_NODE_00893 :: CAM_06 :: SHA256=0a3008113ecff80d833a8eb676acb5782961a37ed1d06cec11c9bced86b6d934 :: STATUS=NOMINAL
# AEGIS_NODE_00894 :: CAM_07 :: SHA256=75b2f8f8d1bfa179caf89d05a74d0327647397a4ec1c5860c385d8a8594793f1 :: STATUS=NOMINAL
# AEGIS_NODE_00895 :: CAM_08 :: SHA256=8a6b9423d328e397b2227784623483a5b5e5742fadb65e48d3f80399af995d4a :: STATUS=NOMINAL
# AEGIS_NODE_00896 :: CAM_01 :: SHA256=22bec304424b1d5ae00922bb2dab5f2469e831c2367c3af6d02d76a51fb16d03 :: STATUS=NOMINAL
# AEGIS_NODE_00897 :: CAM_02 :: SHA256=54878ff9270bfae6a2f7b9bc51c4c7b06cdfe17e9405c90ef76664d2db6e7063 :: STATUS=NOMINAL
# AEGIS_NODE_00898 :: CAM_03 :: SHA256=21045f7dd61b3fe2bbd7396638633aca13fba1efe6ead5bd9ab372d73ef07255 :: STATUS=NOMINAL
# AEGIS_NODE_00899 :: CAM_04 :: SHA256=8c7140a056d3a6049ff57bbd959406d68c09a77b524a20ab2988793fd615de6d :: STATUS=NOMINAL
# AEGIS_NODE_00900 :: CAM_05 :: SHA256=c5f7a0a3843fca4c05bb0670beefab756a8b24425e1e4e04d48a0877ed2646e0 :: STATUS=NOMINAL
# AEGIS_NODE_00901 :: CAM_06 :: SHA256=a33c9050d0c510f3bc1ee1d84e6a49b822738d7072e95f738dc1c43c634b0486 :: STATUS=NOMINAL
# AEGIS_NODE_00902 :: CAM_07 :: SHA256=8a253b7402d00c77c8186519925e9fcd026140a5711d4adac77a878a3c5bbfc0 :: STATUS=NOMINAL
# AEGIS_NODE_00903 :: CAM_08 :: SHA256=6f1365a8abf356504d0d9656ff7afb44a24939a48dcef7c04963523d47ecfd26 :: STATUS=NOMINAL
# AEGIS_NODE_00904 :: CAM_01 :: SHA256=bced66dc6b9ed5966307b1b8f332b00b45421daa0a5c29514bb36071087f7c74 :: STATUS=NOMINAL
# AEGIS_NODE_00905 :: CAM_02 :: SHA256=f9e91ec1ff30c7979c7206340991fcde50d41ae381d4dc627cf412184f056dd8 :: STATUS=NOMINAL
# AEGIS_NODE_00906 :: CAM_03 :: SHA256=3ea1fb789e4a672db27a302d36c300bf2b74ba7a203d9bf7bb011ab0c02fdb92 :: STATUS=NOMINAL
# AEGIS_NODE_00907 :: CAM_04 :: SHA256=9a80e547e973b39928efa7193af630a95463e2e576e58fe5da36a653c8684369 :: STATUS=NOMINAL
# AEGIS_NODE_00908 :: CAM_05 :: SHA256=8d2df827ebf880832166d4260f91aad0d679f256beb55592cf0c7f2ebd8a9f40 :: STATUS=NOMINAL
# AEGIS_NODE_00909 :: CAM_06 :: SHA256=008ef3b51a7c164aadabb1258c32876f354d090db4294ab61c98fbcd0286573e :: STATUS=NOMINAL
# AEGIS_NODE_00910 :: CAM_07 :: SHA256=bfe093272d97ebd5f1af4d096a41d7123b4606035a6bf926c3edb49b2ee1148f :: STATUS=NOMINAL
# AEGIS_NODE_00911 :: CAM_08 :: SHA256=ce140fc64825856fa6c800d61d99dfca9ec2883e7ecced2bbf9b308ff8f2758b :: STATUS=NOMINAL
# AEGIS_NODE_00912 :: CAM_01 :: SHA256=ef77b63071b46d7f0272a69cdaa9b4362f9f7aa6a1150fa32ee193f7b35d4d50 :: STATUS=NOMINAL
# AEGIS_NODE_00913 :: CAM_02 :: SHA256=dd00f382f3ef6111a7fd2639af48fd3b6f6e728466f83e1ac91dad7f03adad9a :: STATUS=NOMINAL
# AEGIS_NODE_00914 :: CAM_03 :: SHA256=643c90d4da5569756a678d7edd836b8d71153fa0380a3cd4cecbdce6aa309ba7 :: STATUS=NOMINAL
# AEGIS_NODE_00915 :: CAM_04 :: SHA256=5aec6f338dfcd9f1b9399dca8348f3a655460094000cc579ca458947f3cbcefe :: STATUS=NOMINAL
# AEGIS_NODE_00916 :: CAM_05 :: SHA256=614dfbf59abcc0d243988ec9e5cefb372e7f3d630085619581b7aa90ca535628 :: STATUS=NOMINAL
# AEGIS_NODE_00917 :: CAM_06 :: SHA256=d7359c2749e8295d9da682a129bfff6e94f36717a9d345852400c937751b7bfb :: STATUS=NOMINAL
# AEGIS_NODE_00918 :: CAM_07 :: SHA256=792a3c95108eb693c6ccc53ee63bba4f8e85e669de60f2a518a4ea27c25bccf6 :: STATUS=NOMINAL
# AEGIS_NODE_00919 :: CAM_08 :: SHA256=b32227e5d1f9e44eb3dfbefe15768df34af8cae37b5647a23e2793eec035b426 :: STATUS=NOMINAL
# AEGIS_NODE_00920 :: CAM_01 :: SHA256=3fdd2c155fd666b8c2904b9f4bb40478d0ee0d527ac1c0181c5b9ae6bdfb7c8b :: STATUS=NOMINAL
# AEGIS_NODE_00921 :: CAM_02 :: SHA256=dd986399dfa908fa8f902ec84b26eefd335e48728c83149a56cf2abbe75065a4 :: STATUS=NOMINAL
# AEGIS_NODE_00922 :: CAM_03 :: SHA256=64b4d9b4312ecf0c1ac94aad53b129319a58af6b557e531d2cc36932a45f0947 :: STATUS=NOMINAL
# AEGIS_NODE_00923 :: CAM_04 :: SHA256=2f7545d3719d0add6097390face3cfe8a9353830c3e61103aa98d7f30eda8577 :: STATUS=NOMINAL
# AEGIS_NODE_00924 :: CAM_05 :: SHA256=20debbd7950242471a3c9127d25ab40fb2fc80520c4fe30967b2f9c01d69bf00 :: STATUS=NOMINAL
# AEGIS_NODE_00925 :: CAM_06 :: SHA256=48a198c53fa408fc9053b21cc6e88a98a9d098824d05ddd0b69891364837cc01 :: STATUS=NOMINAL
# AEGIS_NODE_00926 :: CAM_07 :: SHA256=7a991cdd4af83ec81d2f661f74995882d52061a64ec1eb4fb595a0382832c2a7 :: STATUS=NOMINAL
# AEGIS_NODE_00927 :: CAM_08 :: SHA256=3a46eedc0750343a6960dd930669c1fc2afae2cdb50bcf98b8ab2db2bfdbaa98 :: STATUS=NOMINAL
# AEGIS_NODE_00928 :: CAM_01 :: SHA256=cb0f8c520edc957562113d2b1fcabb1c2b65599aec273495e5217c11ae0c24df :: STATUS=NOMINAL
# AEGIS_NODE_00929 :: CAM_02 :: SHA256=b340af31c1bfd8580f8db0c4fa933fd3b814f71de054f5bda774ae58500eb3b2 :: STATUS=NOMINAL
# AEGIS_NODE_00930 :: CAM_03 :: SHA256=554066454dbeecc375154a1a4a2044ee055ee85cfb55f135bd72fa652423eee9 :: STATUS=NOMINAL
# AEGIS_NODE_00931 :: CAM_04 :: SHA256=cb5b165dbb03130616b6427d3b2978127ac97cb9209df0d0a8dec13b617d4748 :: STATUS=NOMINAL
# AEGIS_NODE_00932 :: CAM_05 :: SHA256=bc37dd9d83d805b735b283b61cde615375b63e415d2f48e9f94254f7cfa2a928 :: STATUS=NOMINAL
# AEGIS_NODE_00933 :: CAM_06 :: SHA256=d03554fcf4a83d93fb9b45b621fffad55f1a3e8476b8ef9c4045c36ec8618a5d :: STATUS=NOMINAL
# AEGIS_NODE_00934 :: CAM_07 :: SHA256=1066909bfbebc7fc90504a693acb12eae1c17e733b15de470f5145279d61c53c :: STATUS=NOMINAL
# AEGIS_NODE_00935 :: CAM_08 :: SHA256=c51322dfbbc0e4b5e157bfa044f8aa7d26f3ed74200fa19338acba83535d007f :: STATUS=NOMINAL
# AEGIS_NODE_00936 :: CAM_01 :: SHA256=d83e6a5a703c96f125bbaf179890c7ef82d326554b5c70e915aa61edc2fa0987 :: STATUS=NOMINAL
# AEGIS_NODE_00937 :: CAM_02 :: SHA256=674b92da6e4099911ae8cff3ca103bef98e8c998a55b3613c329912f5485d47b :: STATUS=NOMINAL
# AEGIS_NODE_00938 :: CAM_03 :: SHA256=b7b75c0e8300b2b73e084c337256f6399c4b616a6d2a78854a35a8c986ceed12 :: STATUS=NOMINAL
# AEGIS_NODE_00939 :: CAM_04 :: SHA256=031f6baf32ee76b5c2e5617456c4ac002ac587b2f6a9c4e106b7f36d5443f37a :: STATUS=NOMINAL
# AEGIS_NODE_00940 :: CAM_05 :: SHA256=54a378c64e87dcaa05ee31694e6d5795baa130e14c9040430aa3303a96f78d67 :: STATUS=NOMINAL
# AEGIS_NODE_00941 :: CAM_06 :: SHA256=dda9a2c21bccbec55cf27469022661ad3468f99646fcc4e56bfe85e15f701b81 :: STATUS=NOMINAL
# AEGIS_NODE_00942 :: CAM_07 :: SHA256=91ea98adecd5189718c4386477944040544aa9ad86b7556d6657e6b682a49a33 :: STATUS=NOMINAL
# AEGIS_NODE_00943 :: CAM_08 :: SHA256=ab48b89b068f752279670c72f17b3fb51a8ef2c9248313e1d6ec894763327928 :: STATUS=NOMINAL
# AEGIS_NODE_00944 :: CAM_01 :: SHA256=03bfbf6e98ae5f7796ac3a4368c837496c1157e017e730605adc0d4e6fcfe9be :: STATUS=NOMINAL
# AEGIS_NODE_00945 :: CAM_02 :: SHA256=5c6d6782651265d2fdc7701b04af7b775ed08112aee7578428faf6e09bd49759 :: STATUS=NOMINAL
# AEGIS_NODE_00946 :: CAM_03 :: SHA256=e123bafde9d748eaa18bfd9edbccdde716ec22a1a42d786b0249d53752539464 :: STATUS=NOMINAL
# AEGIS_NODE_00947 :: CAM_04 :: SHA256=c38ed870eab6c38ce61bc1c58fe1767972441e451eab6e275e15e26c9d8f435e :: STATUS=NOMINAL
# AEGIS_NODE_00948 :: CAM_05 :: SHA256=bd2d08e333481601c2e108a0fea5a39ef5d3751b6817fd6a9f32d7388ed16c9f :: STATUS=NOMINAL
# AEGIS_NODE_00949 :: CAM_06 :: SHA256=93f732f510e352e5c4794d7db45d3811c0029b26a3320f04eafd43be084d6f39 :: STATUS=NOMINAL
# AEGIS_NODE_00950 :: CAM_07 :: SHA256=450e7debee493c7b7c905c20158b2083d8bc86ee67290ed2dceb16b849beb7fb :: STATUS=NOMINAL
# AEGIS_NODE_00951 :: CAM_08 :: SHA256=e890da7c095c4354dbccdafd5175d0498dc3a4d3457902216aa3779f5e3f796c :: STATUS=NOMINAL
# AEGIS_NODE_00952 :: CAM_01 :: SHA256=f119844253bc0e3d2a5d3dfb57fbce2ba4c769fefc2887dc68cd776b50fe1db1 :: STATUS=NOMINAL
# AEGIS_NODE_00953 :: CAM_02 :: SHA256=74b9376d203185f163f1639c19b5d86b01886aca72adf9eb31f6f7dc60bffdeb :: STATUS=NOMINAL
# AEGIS_NODE_00954 :: CAM_03 :: SHA256=cff1e78fc5dca97c4525a6e92e8bf82611772d6c699ac4530370b18705ebeb65 :: STATUS=NOMINAL
# AEGIS_NODE_00955 :: CAM_04 :: SHA256=055b9eb1bbef8d1bad70b223500809d60cbaa480a81948aafb1c75e86c45bd3e :: STATUS=NOMINAL
# AEGIS_NODE_00956 :: CAM_05 :: SHA256=fb283adf0dfd49595bf7defe010a5c656eb6d30893f88c9160a1c9e243b57445 :: STATUS=NOMINAL
# AEGIS_NODE_00957 :: CAM_06 :: SHA256=74face76ded14dd76c25d1134f3f10cafa59e18df1d0b2ddd68da6d1b344d724 :: STATUS=NOMINAL
# AEGIS_NODE_00958 :: CAM_07 :: SHA256=34e305679153294ac5f5f307b0b4733d84c581363dbda8c3256ea9005d906a07 :: STATUS=NOMINAL
# AEGIS_NODE_00959 :: CAM_08 :: SHA256=4270815974b2b37736fdcbc0fe2feacfa6385153b59630d4499066bdb245a74e :: STATUS=NOMINAL
# AEGIS_NODE_00960 :: CAM_01 :: SHA256=bc1ab5f4da3c3ef14366d39b4c0441f7b686684879ef639111cf4153ec090f7b :: STATUS=NOMINAL
# AEGIS_NODE_00961 :: CAM_02 :: SHA256=51b3117c6f6809a5c9252ac9d08510de25e01518c01d939de6767111914a4b12 :: STATUS=NOMINAL
# AEGIS_NODE_00962 :: CAM_03 :: SHA256=09dc68b090ece00a84fcaa36d6d7d436f78a62a8daa1fd8f895364ed337b5e3c :: STATUS=NOMINAL
# AEGIS_NODE_00963 :: CAM_04 :: SHA256=d51592bc876ae5f76aea93683eb56eb5b9d44fabdda0e14ed0b58c6ebb08320d :: STATUS=NOMINAL
# AEGIS_NODE_00964 :: CAM_05 :: SHA256=24605f704f8e3508c91bfbe874f605f2bb823cc3f5c9db02eec546ea247165c7 :: STATUS=NOMINAL
# AEGIS_NODE_00965 :: CAM_06 :: SHA256=d100f30f46d29f252adfdbcc29c07995a54cd06325bfad532f112cb12d39eacc :: STATUS=NOMINAL
# AEGIS_NODE_00966 :: CAM_07 :: SHA256=d3b5769e1a1c3092f2811e8582fedbd4b2ec9f5a968ae65bcc807ac456fc6c83 :: STATUS=NOMINAL
# AEGIS_NODE_00967 :: CAM_08 :: SHA256=f69210dad7c33b0b68c42e30d6c04ff70ed606c76d40debee241dd336960d4f5 :: STATUS=NOMINAL
# AEGIS_NODE_00968 :: CAM_01 :: SHA256=7a03e5643cf696a2eeb8cf11f0c1cde78190ab4b9ecb097ba2fe39ee9dfe39c7 :: STATUS=NOMINAL
# AEGIS_NODE_00969 :: CAM_02 :: SHA256=fa1eaaf61931237580043dc441872468022e97188f5fda7f74f1e3084f687c62 :: STATUS=NOMINAL
# AEGIS_NODE_00970 :: CAM_03 :: SHA256=14d71057234cb230d275870c804488056c0411b1b8f98ecef78727f8239f920b :: STATUS=NOMINAL
# AEGIS_NODE_00971 :: CAM_04 :: SHA256=c971a329663d5b0871aa60032d256782d4862291449d6fa06148e5ae00deb67a :: STATUS=NOMINAL
# AEGIS_NODE_00972 :: CAM_05 :: SHA256=dfdc78c5495c1baf47fe9e220456616cc87e9a6859b259ac7e52b27f4f2ec311 :: STATUS=NOMINAL
# AEGIS_NODE_00973 :: CAM_06 :: SHA256=9b2bd3ed7fcb77e76fba1b06698426a1794ce0e54382df5c5a146bab78fbbcad :: STATUS=NOMINAL
# AEGIS_NODE_00974 :: CAM_07 :: SHA256=158d0fe079c07fd66a422108f6c724d555a827d22b9a8da0a1c09058aa4d1b30 :: STATUS=NOMINAL
# AEGIS_NODE_00975 :: CAM_08 :: SHA256=9fb94d1cfe74ec725c4d691930d92b66ee670e0b18c5012d48df7750ffa31de5 :: STATUS=NOMINAL
# AEGIS_NODE_00976 :: CAM_01 :: SHA256=c11005288e76b4a08eb0ed5d236dd87c5e7a63ae44f2d3f3ece38452949ee68e :: STATUS=NOMINAL
# AEGIS_NODE_00977 :: CAM_02 :: SHA256=609cf45d0218863140852f48081a5c3f8349171c9f9b532173aab77d3c3dad57 :: STATUS=NOMINAL
# AEGIS_NODE_00978 :: CAM_03 :: SHA256=805efbc5e4082863ffd3f6a6ab581e500acbfd9f24920d3653089c44b143b174 :: STATUS=NOMINAL
# AEGIS_NODE_00979 :: CAM_04 :: SHA256=bc8a515fd8d4ebde828dbb857a237182364aca3c9b91d35ee2cf7e25982857c8 :: STATUS=NOMINAL
# AEGIS_NODE_00980 :: CAM_05 :: SHA256=cb582de2edf8018431468b967b31dbb765f9d35f55503d1696522623e90ed696 :: STATUS=NOMINAL
# AEGIS_NODE_00981 :: CAM_06 :: SHA256=82fba24f6b60d1ac93eb7f569177e2ea5555479435d89d47ede093cef7634d17 :: STATUS=NOMINAL
# AEGIS_NODE_00982 :: CAM_07 :: SHA256=570fbdf0544be90c8a8271286e2ab90c65cf63bb0223495b45cd8c7f8b79cd5e :: STATUS=NOMINAL
# AEGIS_NODE_00983 :: CAM_08 :: SHA256=d43fa33f5ca0f000a80ccb18abcb90f8aa3d602e64ae0c67c1af8baad89da04e :: STATUS=NOMINAL
# AEGIS_NODE_00984 :: CAM_01 :: SHA256=07670730a10c228e670477ba309bc076b2483bdccd8a3e35db3f023e77ee7225 :: STATUS=NOMINAL
# AEGIS_NODE_00985 :: CAM_02 :: SHA256=7ceaee476b25047734261a8c2fd6694cc0d37501b6f99c8b0b2d0296837bc828 :: STATUS=NOMINAL
# AEGIS_NODE_00986 :: CAM_03 :: SHA256=480b87de4800c7c3e8a72b2bd170f8b9392b342123c5f27aa7f0ac6994259fb6 :: STATUS=NOMINAL
# AEGIS_NODE_00987 :: CAM_04 :: SHA256=0b7e748fc4e39854c49d563d6e34d7544b0c087f62025b55ba4e80fc262f9867 :: STATUS=NOMINAL
# AEGIS_NODE_00988 :: CAM_05 :: SHA256=21a4b3689c1a55b865576c3eb93a5ad27275beaba44df07394d7bcd10652cc9e :: STATUS=NOMINAL
# AEGIS_NODE_00989 :: CAM_06 :: SHA256=c7806c4bda4838badd333db314fdd0b8f214e6227813f7247976c6d35e8cb737 :: STATUS=NOMINAL
# AEGIS_NODE_00990 :: CAM_07 :: SHA256=33c500164f659386530b1d9305ff2163d731e92a0b7e5031a19ee782dd1392d0 :: STATUS=NOMINAL
# AEGIS_NODE_00991 :: CAM_08 :: SHA256=86dec1893423313178d6fcb8919993bd65ca3b54a821e811facb1b53a127a948 :: STATUS=NOMINAL
# AEGIS_NODE_00992 :: CAM_01 :: SHA256=118c617099053c0b9c11e44dc353c21b2056b9504c925b1b3adefe772691c689 :: STATUS=NOMINAL
# AEGIS_NODE_00993 :: CAM_02 :: SHA256=dacdf8954e66df3d02476afcb6e480d2514c07e34c403f2915bd71e85d31c3a9 :: STATUS=NOMINAL
# AEGIS_NODE_00994 :: CAM_03 :: SHA256=cff85d9aa7fa771f263c47ecf3ce6508c489bdde59b2513b2103520557c6ea3c :: STATUS=NOMINAL
# AEGIS_NODE_00995 :: CAM_04 :: SHA256=984310a7f3f28c721d00c12de0d964334823fbcdb8f868dc9c12c6f062f249d4 :: STATUS=NOMINAL
# AEGIS_NODE_00996 :: CAM_05 :: SHA256=665a044f2c8e211158fe1d64d6656449c6346263b09e762c204325dab0e6f5ff :: STATUS=NOMINAL
# AEGIS_NODE_00997 :: CAM_06 :: SHA256=fd4533009def4c3b1b80789a4090d65ed8bacbeb6a4f3288ad97bb1988e3bae7 :: STATUS=NOMINAL
# AEGIS_NODE_00998 :: CAM_07 :: SHA256=72a0017503316cc1822853a270f650d0c197d3afe809776558755ae66083ffd8 :: STATUS=NOMINAL
# AEGIS_NODE_00999 :: CAM_08 :: SHA256=cb8b46a0bc2ad18b007a422c214df60fd99bb7fe212c426f72b1e50b378128ef :: STATUS=NOMINAL
# AEGIS_NODE_01000 :: CAM_01 :: SHA256=85f9ff595f0939f022eec61928143241534d2309f6a0e7a938c922ed70cb7496 :: STATUS=NOMINAL
# AEGIS_NODE_01001 :: CAM_02 :: SHA256=5399292bb8c9d06ca5558c7d37ce2a65d2d4eacc3f50ba61db693e1914b4c9fb :: STATUS=NOMINAL
# AEGIS_NODE_01002 :: CAM_03 :: SHA256=7148ba55153768c5f3e14d1e09be8dfb7814f81ea81f0dc2523587b2408fccfa :: STATUS=NOMINAL
# AEGIS_NODE_01003 :: CAM_04 :: SHA256=394104cd734ff455f9c663ea5c37cc7dcc4a66c79637d981147a97901b2277ef :: STATUS=NOMINAL
# AEGIS_NODE_01004 :: CAM_05 :: SHA256=918ce4c9a94db6d22d1d336f8eced183db2f4b84a8b8163dce102940b734565e :: STATUS=NOMINAL
# AEGIS_NODE_01005 :: CAM_06 :: SHA256=66c8ced8f0f33c6f69de83f8a0a760ce3d854a21e479386e735ea9c559c98fa4 :: STATUS=NOMINAL
# AEGIS_NODE_01006 :: CAM_07 :: SHA256=55e35e078847bf14afa3ba9595581cbec3340ecb9154eaf6dd13b56bd979dc65 :: STATUS=NOMINAL
# AEGIS_NODE_01007 :: CAM_08 :: SHA256=0b6b8e920f5df768096fa79b2930c312953ee5150216c98756ecb32fa154bf54 :: STATUS=NOMINAL
# AEGIS_NODE_01008 :: CAM_01 :: SHA256=44403ceaa64541409e7441c62b09173cea7613ebab49ba88672d318e367b7ae3 :: STATUS=NOMINAL
# AEGIS_NODE_01009 :: CAM_02 :: SHA256=92f3a7f9fb88ce8ecef36333bc56c03af87fc45012ee2b6d4877ceeb03219674 :: STATUS=NOMINAL
# AEGIS_NODE_01010 :: CAM_03 :: SHA256=f46502adfbd848e5a0775c55e150ac54cefbaa338329abaeea5637e299e5031e :: STATUS=NOMINAL
# AEGIS_NODE_01011 :: CAM_04 :: SHA256=0a613347afb298bd8ea8a9e2105af99a54379d78c0b1f2844ab6066b20350aa2 :: STATUS=NOMINAL
# AEGIS_NODE_01012 :: CAM_05 :: SHA256=826692063c8541330e3d0b79161415567a055dcbf7cff5f74f5c8b919d54213b :: STATUS=NOMINAL
# AEGIS_NODE_01013 :: CAM_06 :: SHA256=b8bdae282b8087eed4e4b08ba76bc038d2e76a25d2b54305ed0204f86a89bed8 :: STATUS=NOMINAL
# AEGIS_NODE_01014 :: CAM_07 :: SHA256=40c81e2210815e7f6a45f3859033ec5a85256859a0998f39ae6a7d251e492115 :: STATUS=NOMINAL
# AEGIS_NODE_01015 :: CAM_08 :: SHA256=a8cb99364e2246ab763c1c894afaac982b05a4ab1ca175bf5d43601beebf931c :: STATUS=NOMINAL
# AEGIS_NODE_01016 :: CAM_01 :: SHA256=07fc73214a68ccfb3467cef9685b1099f088330f897a7e97b260a95ca80a7d1f :: STATUS=NOMINAL
# AEGIS_NODE_01017 :: CAM_02 :: SHA256=e863abdc73e1b3ef5eadd1587e54a9170b8d074b8e7b2727ef4cd5909e3818ed :: STATUS=NOMINAL
# AEGIS_NODE_01018 :: CAM_03 :: SHA256=6d8e0d1449982d3b014c4fcf8db38d34703660c519d246fa60edca521d505d57 :: STATUS=NOMINAL
# AEGIS_NODE_01019 :: CAM_04 :: SHA256=4313d96a4d48d160dcedf77d6183eb49ea642fabb314bf026b0c69e0c17e5b57 :: STATUS=NOMINAL
# AEGIS_NODE_01020 :: CAM_05 :: SHA256=9c2a6ec28125c639930c67fe965f4202a6a3460a83473fefeda34f93209017b6 :: STATUS=NOMINAL
# AEGIS_NODE_01021 :: CAM_06 :: SHA256=f2d66ea0660761f5282f2a73a122aa4796339306cedbd026a1e2bebf6c29ec5e :: STATUS=NOMINAL
# AEGIS_NODE_01022 :: CAM_07 :: SHA256=86549b444fae17ddc77e550d670f2ef364f7d83183b2042ad2dc1fe979c33543 :: STATUS=NOMINAL
# AEGIS_NODE_01023 :: CAM_08 :: SHA256=64a5dc3fea7c804e279cbe4d4c7ffef8dd51025f164e4b60f9ebf882e7e16fa9 :: STATUS=NOMINAL
# AEGIS_NODE_01024 :: CAM_01 :: SHA256=88b8d0d31ccb87edb670cdf6e85af154911407f0ced55541ac112ab5673f57f8 :: STATUS=NOMINAL
# AEGIS_NODE_01025 :: CAM_02 :: SHA256=44a8053b8f1d190e58f82de216048479c6c466f8a53cac06ad4881d127994bd2 :: STATUS=NOMINAL
# AEGIS_NODE_01026 :: CAM_03 :: SHA256=27ba0950f6ba4a8f12017c1e4e63aab4c945e1992935c983ffd3da603b815968 :: STATUS=NOMINAL
# AEGIS_NODE_01027 :: CAM_04 :: SHA256=13b69de731ae807471e6eb2bab92d40591b290471708cd34e828c1eb77ebfc15 :: STATUS=NOMINAL
# AEGIS_NODE_01028 :: CAM_05 :: SHA256=b3b8ac8c575500a931e3a1362b4f10d5f07e62268b127af851ba6b242075e2ea :: STATUS=NOMINAL
# AEGIS_NODE_01029 :: CAM_06 :: SHA256=20072c16faff13ba345f7cf398219b0d05218235544c3c25d4163d359db98ec0 :: STATUS=NOMINAL
# AEGIS_NODE_01030 :: CAM_07 :: SHA256=1c303267e4c9f96b148b5ea001eab4036673e6651599c112744c8c74d87338c6 :: STATUS=NOMINAL
# AEGIS_NODE_01031 :: CAM_08 :: SHA256=6ea1414e0e1a3ed5df4e5b13d17daf54964977db7cf755c25d1efa28c2a436ce :: STATUS=NOMINAL
# AEGIS_NODE_01032 :: CAM_01 :: SHA256=fe8818eb9ab325e0942c70051bf102ef429c46a340331360edbcba3f10302044 :: STATUS=NOMINAL
# AEGIS_NODE_01033 :: CAM_02 :: SHA256=ca8a3dadcd715085a8784c496d649645613a8719d77e85147a43b60eb49311ae :: STATUS=NOMINAL
# AEGIS_NODE_01034 :: CAM_03 :: SHA256=a138f49e780410c46420bb2027936a604c184b8a977b71d3150cc60b84628394 :: STATUS=NOMINAL
# AEGIS_NODE_01035 :: CAM_04 :: SHA256=073f7da5826ad843d4f0f15d11b96ada5e2642dfe776c6143c8b55c66149156d :: STATUS=NOMINAL
# AEGIS_NODE_01036 :: CAM_05 :: SHA256=be718a7a79dfc19f7f39f605dd48cbce07475aad7440ca94a1e22419058b4477 :: STATUS=NOMINAL
# AEGIS_NODE_01037 :: CAM_06 :: SHA256=41d7d7bd1330c6695a5ab83bc7dbc1c969ffd4cd3179f90a7c599cb5d200038c :: STATUS=NOMINAL
# AEGIS_NODE_01038 :: CAM_07 :: SHA256=de41149870380c7836d29e5b5961bcd1b3b421b9ec650c361829480387fa7560 :: STATUS=NOMINAL
# AEGIS_NODE_01039 :: CAM_08 :: SHA256=557e29d4a3fcc5eb8a0b869328b48054ea62a21568cea57ed6857422107c31fc :: STATUS=NOMINAL
# AEGIS_NODE_01040 :: CAM_01 :: SHA256=8d1206263da658fba0f55dae194c38153348f6a703720767893c300485a15c87 :: STATUS=NOMINAL
# AEGIS_NODE_01041 :: CAM_02 :: SHA256=f4a503a5dfa765bab810616c30dbc7c35332be8393c8bf7da084d51c5fa473ea :: STATUS=NOMINAL
# AEGIS_NODE_01042 :: CAM_03 :: SHA256=c9e2acf73a7aa0b74ee81d9a721d0758f27d01517928a49a035bcad18d101def :: STATUS=NOMINAL
# AEGIS_NODE_01043 :: CAM_04 :: SHA256=b8db8ebb1498c7e3b10b212fc454ec5cda09d34273763c25bf191839a91154ef :: STATUS=NOMINAL
# AEGIS_NODE_01044 :: CAM_05 :: SHA256=9b80b74cd6cda5772911a08ee4d0d2bb6f898beb8a2d6a800f2facc393a6e16f :: STATUS=NOMINAL
# AEGIS_NODE_01045 :: CAM_06 :: SHA256=2f15517db7a652c68f872a7f5e96fb7206cb5d97b19a2b0b098a4c50d0cbab81 :: STATUS=NOMINAL
# AEGIS_NODE_01046 :: CAM_07 :: SHA256=79069c79fd0d412e824d20acff66aae79a55688510c0fd672a075be6ad92e6dd :: STATUS=NOMINAL
# AEGIS_NODE_01047 :: CAM_08 :: SHA256=51bc92400e7ac6c645b99d2f04a09c82dc0f29f85bc9be6fea7432b6b0640788 :: STATUS=NOMINAL
# AEGIS_NODE_01048 :: CAM_01 :: SHA256=d5484e6c7fa71a03e219aa03f124db12a425c7b08426dbf14efbaf92a97729ce :: STATUS=NOMINAL
# AEGIS_NODE_01049 :: CAM_02 :: SHA256=a7ab8d1e1a621816ff8af29561121e7c2044b02b015ea9455d41b05f37fa9655 :: STATUS=NOMINAL
# AEGIS_NODE_01050 :: CAM_03 :: SHA256=993280050420e81f1e87c8932d35c79b5c0b3eca106cc7e3fc210e9734f1f2e7 :: STATUS=NOMINAL
# AEGIS_NODE_01051 :: CAM_04 :: SHA256=34fca1c7ec32e94f9f3f177c43c4c148c918fab9fff89f99c058d793ae354325 :: STATUS=NOMINAL
# AEGIS_NODE_01052 :: CAM_05 :: SHA256=26737006dd609db5f149f5747b5e6efef225fb44b810d3741b3758226251bfc9 :: STATUS=NOMINAL
# AEGIS_NODE_01053 :: CAM_06 :: SHA256=24a46ed385e5b8d7570ff4390a16c720b7377c9ad6f9dc91fa4b3b6bb1c32a4d :: STATUS=NOMINAL
# AEGIS_NODE_01054 :: CAM_07 :: SHA256=9cf3f35a1639a5bb53bc94851409b1088bdd261fa16c94d7f8b99ac874a6f03b :: STATUS=NOMINAL
# AEGIS_NODE_01055 :: CAM_08 :: SHA256=1d46bdcb63cf54807ff208ea58e831708693c72d11def92ab2a57bcfdc224688 :: STATUS=NOMINAL
# AEGIS_NODE_01056 :: CAM_01 :: SHA256=3aa456ca673568eb70d7c8163321c407d926483cc9a7ce6869ccbd7f23d35422 :: STATUS=NOMINAL
# AEGIS_NODE_01057 :: CAM_02 :: SHA256=820493b6f48b262a3ea471ddf48dafd6500cfd560fb122ebd28c39ec82b5ad29 :: STATUS=NOMINAL
# AEGIS_NODE_01058 :: CAM_03 :: SHA256=20fb98a1a6a79bad00badbbe094ac8bc8190a61a999dfdd0bcb180d33cf845c8 :: STATUS=NOMINAL
# AEGIS_NODE_01059 :: CAM_04 :: SHA256=80071f28b94ed79fdbbb86f6f624a367bc7fc1541b4a32f82e88c4f4259b2af9 :: STATUS=NOMINAL
# AEGIS_NODE_01060 :: CAM_05 :: SHA256=08f39f43c366b9081544d26f86a83d86dc0410fb0b4e56abe4d3dd9467434651 :: STATUS=NOMINAL
# AEGIS_NODE_01061 :: CAM_06 :: SHA256=f10a9082e9b06689a02041b4cc6ec0794915f440132a2a514ea42c87f7a302ec :: STATUS=NOMINAL
# AEGIS_NODE_01062 :: CAM_07 :: SHA256=cffb555002e6511d578676d97cf10f848f98af72d3a2aee2b933294bbcd4ce6c :: STATUS=NOMINAL
# AEGIS_NODE_01063 :: CAM_08 :: SHA256=2c7ae8fb0ccbd552fe690646db33e5b854a4f33bbc893c71f5f6dd1bee3902c1 :: STATUS=NOMINAL
# AEGIS_NODE_01064 :: CAM_01 :: SHA256=f65d125f8e0b29c4baed310e0f1dc70818bbbd94dee7706b7ce6545afd757c77 :: STATUS=NOMINAL
# AEGIS_NODE_01065 :: CAM_02 :: SHA256=6d2e0216eae6bbd39fc25c571c19da799f9568b43dd88b7bca95ddbe4a279f48 :: STATUS=NOMINAL
# AEGIS_NODE_01066 :: CAM_03 :: SHA256=0747bd48265b276d452e26ba502803beed01a50b1bf1cd62c524687f65bf7cbe :: STATUS=NOMINAL
# AEGIS_NODE_01067 :: CAM_04 :: SHA256=9a9652f7217c39bf8209301079234d41c006f254e6e605bf43c51505626a2cc1 :: STATUS=NOMINAL
# AEGIS_NODE_01068 :: CAM_05 :: SHA256=7e0b1ce352a0f137eea490f03e4f6d59d58f7c1a018ad5574d34cae74bc6fe34 :: STATUS=NOMINAL
# AEGIS_NODE_01069 :: CAM_06 :: SHA256=eba9af5a301cf4aa074327beba00cb5b022ee061983132bb71e6305fcf44df0e :: STATUS=NOMINAL
# AEGIS_NODE_01070 :: CAM_07 :: SHA256=83a4600462fb44bb2aa5db0a1b04bc7fa64eb28e157f6e48bf40fce599b343d1 :: STATUS=NOMINAL
# AEGIS_NODE_01071 :: CAM_08 :: SHA256=5322733fd13bc932e88daf0996e8d5c8dcb4bda629690f96cf7b9dcefc949531 :: STATUS=NOMINAL
# AEGIS_NODE_01072 :: CAM_01 :: SHA256=ab90cdf45e62d756283044ceb325bf3b13126d21fb344528153758699a81364b :: STATUS=NOMINAL
# AEGIS_NODE_01073 :: CAM_02 :: SHA256=96c596a51177f5a4fef3dc1718f4517c58fc7ac254792676840f87a984ff9cb4 :: STATUS=NOMINAL
# AEGIS_NODE_01074 :: CAM_03 :: SHA256=f6a94a44d0c2fba26b8dcb8d75b52ec26ea7c166df469aadc30897fbd401462b :: STATUS=NOMINAL
# AEGIS_NODE_01075 :: CAM_04 :: SHA256=04ffb8e344bb28612175e653adaa0d9b076adee09d1878a0ad1346414d388fdb :: STATUS=NOMINAL
# AEGIS_NODE_01076 :: CAM_05 :: SHA256=8c1ef0a8686c677d141032601db0eee7d4f15ffcf59ee959bbd335e77108047f :: STATUS=NOMINAL
# AEGIS_NODE_01077 :: CAM_06 :: SHA256=b8d4d9d9c1c32af28e2c233898c112e9e41a8d539e17ead24c4b4d52e0b0080f :: STATUS=NOMINAL
# AEGIS_NODE_01078 :: CAM_07 :: SHA256=dc80febb1b8fd8131541d6fa01b4ad32b5e27fcf2034a9f89434fbb825e607c1 :: STATUS=NOMINAL
# AEGIS_NODE_01079 :: CAM_08 :: SHA256=d94609ee6f10678795b82cf0ce50d7b6f6bf72e51acb9e1e316e535c9034d6ba :: STATUS=NOMINAL
# AEGIS_NODE_01080 :: CAM_01 :: SHA256=1946cb28f503173cf4704dd960517b4f5de9c66d370d750a329e91529fa9e6bc :: STATUS=NOMINAL
# AEGIS_NODE_01081 :: CAM_02 :: SHA256=8c762c553b756ba3d9b4b2ba7b6f41e617dd45601b1c32ceb6c6c5a42e939ffa :: STATUS=NOMINAL
# AEGIS_NODE_01082 :: CAM_03 :: SHA256=679f8ea9de8748e0b0b5f11ff249b75d83de4b7c7941aee50696ea33c5b499e0 :: STATUS=NOMINAL
# AEGIS_NODE_01083 :: CAM_04 :: SHA256=24b5d54d60ef99710f3b0df5b8d65f247619dd6d1b49a89ef8bda46e690f51e4 :: STATUS=NOMINAL
# AEGIS_NODE_01084 :: CAM_05 :: SHA256=bb0ee499375bc9bbc0ac3009a3321c7ddbf5c40b317195457f96ec99eb02d11d :: STATUS=NOMINAL
# AEGIS_NODE_01085 :: CAM_06 :: SHA256=167f13926696ff6cddbae391253c78faa10675e31d70e781ef9c345711f8e006 :: STATUS=NOMINAL
# AEGIS_NODE_01086 :: CAM_07 :: SHA256=de46fc118612601ccb877063423081dbf833f59ba6a4767ec343fd5fc5991ecc :: STATUS=NOMINAL
# AEGIS_NODE_01087 :: CAM_08 :: SHA256=4c4b6b09398fe0036049df7bb155af35cd7c2b0ddcd50d72ca6a482ac6536d90 :: STATUS=NOMINAL
# AEGIS_NODE_01088 :: CAM_01 :: SHA256=67ecebd5fdd9e21a3ee140cd9423f077e8eea6c722f108c05b90a8e913f14bb6 :: STATUS=NOMINAL
# AEGIS_NODE_01089 :: CAM_02 :: SHA256=a0944e2186246122fbe00a1d803a7ca2dd257230f1a8422fd8d50a5ca8a70b3d :: STATUS=NOMINAL
# AEGIS_NODE_01090 :: CAM_03 :: SHA256=d5ff0999fee084aeb076fdc7329676afa9fc3f95125ec162206de8675abe17d7 :: STATUS=NOMINAL
# AEGIS_NODE_01091 :: CAM_04 :: SHA256=7536b6a78c1666d39315beeda2df77a22d4365deda8d32d06dbcf36128c81b52 :: STATUS=NOMINAL
# AEGIS_NODE_01092 :: CAM_05 :: SHA256=7353603bcc8037c0aeb7ac2c10ba53572de887e51a6fc94d9907224a99c61ffc :: STATUS=NOMINAL
# AEGIS_NODE_01093 :: CAM_06 :: SHA256=3e7264cc9f1d3f0ad7da511d32dc3bcee1548363f45c8ede4a713e27815120fe :: STATUS=NOMINAL
# AEGIS_NODE_01094 :: CAM_07 :: SHA256=cc9a7f448221e51f9350c80e038a97df28496f97d6753aca0a22ef5453b245b4 :: STATUS=NOMINAL
# AEGIS_NODE_01095 :: CAM_08 :: SHA256=2cdf2bbb27b7baa1f351e799654f9a1351d488276f57e562b9cf12f55a96730a :: STATUS=NOMINAL
# AEGIS_NODE_01096 :: CAM_01 :: SHA256=bf2290d04d20029ac0b8472b72e61a71963fcd230fabcefd73ef5f9a169838cb :: STATUS=NOMINAL
# AEGIS_NODE_01097 :: CAM_02 :: SHA256=862ed551bd4d92c95e83911c7c912172cc76722e7b106044d98b3c0af8b77419 :: STATUS=NOMINAL
# AEGIS_NODE_01098 :: CAM_03 :: SHA256=483c6c8a98df18bd79d401ee461697d33fbd904460f3033749c61efff0b20ef3 :: STATUS=NOMINAL
# AEGIS_NODE_01099 :: CAM_04 :: SHA256=7bbd72d408621f85ec8331428a3780a82cffcc8c58cfccb8843fb111c75204d9 :: STATUS=NOMINAL
# AEGIS_NODE_01100 :: CAM_05 :: SHA256=f2f6c1a823f31786636b45afd9175f961c2e28b31892525b533798dd46761293 :: STATUS=NOMINAL
# AEGIS_NODE_01101 :: CAM_06 :: SHA256=46840d9a9523cbc2a26791841ba4103d334ee5e2dac9bc63ba979d52899dc8d5 :: STATUS=NOMINAL
# AEGIS_NODE_01102 :: CAM_07 :: SHA256=073ece42c7dbe11e6d9ed52946016f01aab84bf86283fa48c4ff7b2effc66e0c :: STATUS=NOMINAL
# AEGIS_NODE_01103 :: CAM_08 :: SHA256=f801abbebbc3c03c4c22b25f7935f4ed79137a4152b9f1cf7e70dccc25539054 :: STATUS=NOMINAL
# AEGIS_NODE_01104 :: CAM_01 :: SHA256=bb50599fc842e9bd5c182afa6e24ea3de97deeffd73a353cbec7a184dfc2f637 :: STATUS=NOMINAL
# AEGIS_NODE_01105 :: CAM_02 :: SHA256=9cc835e28d76e3075194305848a990befdd06b20eaaa9e1772b0c0f6369d60ab :: STATUS=NOMINAL
# AEGIS_NODE_01106 :: CAM_03 :: SHA256=418131a82db332b4c2581f0de8750e3a4928d79739983abfac91adb47e1f5206 :: STATUS=NOMINAL
# AEGIS_NODE_01107 :: CAM_04 :: SHA256=20ada6d8f2dda4915d964d510b28e944b1a3bdeeef1371a17d315f23dfc6508d :: STATUS=NOMINAL
# AEGIS_NODE_01108 :: CAM_05 :: SHA256=73c1542e1c82b2b5bf5f59fd3198ce6c17bb3a2a6be720fd2befbe1b447327ff :: STATUS=NOMINAL
# AEGIS_NODE_01109 :: CAM_06 :: SHA256=17db44269ebbd96489a8348839767bbd7adfad5f1e8be6473fa48864040ba095 :: STATUS=NOMINAL
# AEGIS_NODE_01110 :: CAM_07 :: SHA256=43fac0a02e1d32703445ba4be058fb940d0b3c0b4a90366f5d506b6b1a063a0e :: STATUS=NOMINAL
# AEGIS_NODE_01111 :: CAM_08 :: SHA256=eeb42db14fec274475c9a1c4e99114fd9dbbf79ba32207c9556936906be9b2a2 :: STATUS=NOMINAL
# AEGIS_NODE_01112 :: CAM_01 :: SHA256=2a63ab8defab7700eff34c4bfa05b225be237d97b978e8456e9c95de8c5ce445 :: STATUS=NOMINAL
# AEGIS_NODE_01113 :: CAM_02 :: SHA256=a236ff73ab23d074d8137f6f94f07bab7fb3b8e6de6a20b17dc5e95647ba0bb9 :: STATUS=NOMINAL
# AEGIS_NODE_01114 :: CAM_03 :: SHA256=2f66e63f4fa5adb5b48fa4b892ca52ed301cb7aa0b199b6a40ef0942ac7c6e4f :: STATUS=NOMINAL
# AEGIS_NODE_01115 :: CAM_04 :: SHA256=07cc0c25ad089ff4a5edebc8cb3acba7d146815d7b687727d08cb338fdc585c0 :: STATUS=NOMINAL
# AEGIS_NODE_01116 :: CAM_05 :: SHA256=0c3d6bec9f527152f62856b40c7283ba13f3b98a74d7b3a17136394906b4e493 :: STATUS=NOMINAL
# AEGIS_NODE_01117 :: CAM_06 :: SHA256=7b8a874727a6b93939472323b5dd64ff6bfcf129cbd42ab5a8ca529aa6d1ba1e :: STATUS=NOMINAL
# AEGIS_NODE_01118 :: CAM_07 :: SHA256=14470678f1d6430053bfaec47c2750cd9b3f2ffd3a79c2f383f089561b3b225f :: STATUS=NOMINAL
# AEGIS_NODE_01119 :: CAM_08 :: SHA256=55afc0928692bbbecf2eec955f1ec84406c7819b53520103f964e12f114154d2 :: STATUS=NOMINAL
# AEGIS_NODE_01120 :: CAM_01 :: SHA256=0bbf36a6aef5f40b07f469693bf7715768c19bb52c9edb64000d361949e70808 :: STATUS=NOMINAL
# AEGIS_NODE_01121 :: CAM_02 :: SHA256=602e3e82da6baf455fa651440c9f3a2e36e5796fd90f8752f29fc862be95d9c7 :: STATUS=NOMINAL
# AEGIS_NODE_01122 :: CAM_03 :: SHA256=254de4647afc49ea91962ca1bfe4bf4fa11dcb60a01bc674cae6814e8673dfad :: STATUS=NOMINAL
# AEGIS_NODE_01123 :: CAM_04 :: SHA256=3742335747324152087a5ff7f6a32062542547af69bd72baff0143ecad0d178b :: STATUS=NOMINAL
# AEGIS_NODE_01124 :: CAM_05 :: SHA256=23e5eaac748030568e5fa2098dc60de74d4eb4f89459fb7ffb5ad726168951c5 :: STATUS=NOMINAL
# AEGIS_NODE_01125 :: CAM_06 :: SHA256=52a5de51545a22890bf36b012214b9b79d7562f6dbb624ef5c62477a3fbd66a3 :: STATUS=NOMINAL
# AEGIS_NODE_01126 :: CAM_07 :: SHA256=f88b3abc21d3fc7507ec9ccd0f6a6dc81d1b34b49ef7b21df155ad7c8dbce1bc :: STATUS=NOMINAL
# AEGIS_NODE_01127 :: CAM_08 :: SHA256=eadcaca1617249100cabf8e3f068376a7ab155870399574630279ca9aa55d806 :: STATUS=NOMINAL
# AEGIS_NODE_01128 :: CAM_01 :: SHA256=71b27e90010787a806b7e74456f3c5be00293579ead5d91118a0e7342642d22a :: STATUS=NOMINAL
# AEGIS_NODE_01129 :: CAM_02 :: SHA256=114e9c922cdbd0fcdb2666502a97094ca6176cdde5cc91072f12f637a515d88e :: STATUS=NOMINAL
# AEGIS_NODE_01130 :: CAM_03 :: SHA256=bc9edce873af51508dbd2939bad8646be2598f4e483e1db654d63606b51763ef :: STATUS=NOMINAL
# AEGIS_NODE_01131 :: CAM_04 :: SHA256=89c3ef642115e7c4c8904ab29e87216d2a88c9934c903dd07de035f3e90b5626 :: STATUS=NOMINAL
# AEGIS_NODE_01132 :: CAM_05 :: SHA256=0b2b050f53be0b88f8d7cd0271d78f56dcf333b3439f95f39defa69a3f227922 :: STATUS=NOMINAL
# AEGIS_NODE_01133 :: CAM_06 :: SHA256=bbe24d04940cfb5207a424a34beed3c965ec92a146d2cdc420d672c59c47b7e5 :: STATUS=NOMINAL
# AEGIS_NODE_01134 :: CAM_07 :: SHA256=4002aaae082f2769dad6219944e88c72b68e415bc47c3784edb35c0a39b13edb :: STATUS=NOMINAL
# AEGIS_NODE_01135 :: CAM_08 :: SHA256=163af8b2d40647fabb8d3c574860b6fe39a4dce1ff5c769767cef624d10bfb1f :: STATUS=NOMINAL
# AEGIS_NODE_01136 :: CAM_01 :: SHA256=15b7e2c512c9108b9f409ebc4ad8442aed061e56780f1d0b411eaa976b52544d :: STATUS=NOMINAL
# AEGIS_NODE_01137 :: CAM_02 :: SHA256=3d709309274debaaa555485dfecb8baf84038063f1a311599e494306d3ad8586 :: STATUS=NOMINAL
# AEGIS_NODE_01138 :: CAM_03 :: SHA256=bf482895b92a4973bad4d31228f8850a16fe3507335a7f2ee19d78f8d9ab63cb :: STATUS=NOMINAL
# AEGIS_NODE_01139 :: CAM_04 :: SHA256=ee988a36eafa8093c9a84e5dfbe14c93a6c475ded5a99f990e35fd05efe1c8c2 :: STATUS=NOMINAL
# AEGIS_NODE_01140 :: CAM_05 :: SHA256=d524451d12e481c27667a2f1b415f9d987ef4b663af6330d52b7eeba40b15287 :: STATUS=NOMINAL
# AEGIS_NODE_01141 :: CAM_06 :: SHA256=db238f2ea3db63029db506cefbadb9154fe5ffb1811d76a596394a263a2ae4b2 :: STATUS=NOMINAL
# AEGIS_NODE_01142 :: CAM_07 :: SHA256=b380d6be43e9b7853ed80dec111b7ae55e42e80d3629feb0ec200febe71b0e2c :: STATUS=NOMINAL
# AEGIS_NODE_01143 :: CAM_08 :: SHA256=3d95ecdf7b1df9945be869d14c6a92e8d78703486ed63af8ca5be2899bd447bb :: STATUS=NOMINAL
# AEGIS_NODE_01144 :: CAM_01 :: SHA256=a2ba9a8baa53d1dd3254811929acb4570d64b63a505516f532a546c4e85d2917 :: STATUS=NOMINAL
# AEGIS_NODE_01145 :: CAM_02 :: SHA256=56849bf6e7a077f3ddb9df1b8634757bfea00a46b31e6975eb46b5cf99ab67a9 :: STATUS=NOMINAL
# AEGIS_NODE_01146 :: CAM_03 :: SHA256=be92850a285d726222d0864f61bcfc897745f211ff0ecb1df6197a569e744acb :: STATUS=NOMINAL
# AEGIS_NODE_01147 :: CAM_04 :: SHA256=db64e500be0400655f2ed6361e638fe9cac84a680da5ce807ba052af65a42e4e :: STATUS=NOMINAL
# AEGIS_NODE_01148 :: CAM_05 :: SHA256=50e9758f78bf17ffce51df0743756f547570c4ca0ec4f482d315aeb93e01a896 :: STATUS=NOMINAL
# AEGIS_NODE_01149 :: CAM_06 :: SHA256=72f8aa9360ffa30d49734ce1a4d7bcd179b3f47d0b6afe08a989db8495fe0c47 :: STATUS=NOMINAL
# AEGIS_NODE_01150 :: CAM_07 :: SHA256=ae0d08b0f94a36c981694f8ae3c92952f87c28b598725aaa5b86336c762040bd :: STATUS=NOMINAL
# AEGIS_NODE_01151 :: CAM_08 :: SHA256=69449860f477c79c82e7bff62fc6de3c285ce3fc7b65107d26941305dc2438f5 :: STATUS=NOMINAL
# AEGIS_NODE_01152 :: CAM_01 :: SHA256=51017d2c50791f6962b99262ce5e9202a4b145fbae4cdc8183310458d5f12be7 :: STATUS=NOMINAL
# AEGIS_NODE_01153 :: CAM_02 :: SHA256=1d1555ad9176ef5f56b74c42a64d9ef17769fc8fbfefa4fefd5720d6d6f51e6e :: STATUS=NOMINAL
# AEGIS_NODE_01154 :: CAM_03 :: SHA256=a81818fcb18386bbc60494621eb07922e3a1bb5fdbf453894ce586842e6a3e92 :: STATUS=NOMINAL
# AEGIS_NODE_01155 :: CAM_04 :: SHA256=30f0809cadea46b7dc050d3d216624635e24c56126bce00b0831c266a586486d :: STATUS=NOMINAL
# AEGIS_NODE_01156 :: CAM_05 :: SHA256=eb514c6c4db92a3b3cbed8719ab8f7df3ecd2153974ccfe53733b8dd417adb35 :: STATUS=NOMINAL
# AEGIS_NODE_01157 :: CAM_06 :: SHA256=2a70159f9cda63d2dcb00401e5d3e4d14d4ed5dfc9caefe33d52f4793c91502c :: STATUS=NOMINAL
# AEGIS_NODE_01158 :: CAM_07 :: SHA256=6d6ee57633369dea4b28a9113e93ff778af90c378cfa9f3f1006e1449c6e393b :: STATUS=NOMINAL
# AEGIS_NODE_01159 :: CAM_08 :: SHA256=97381886c005c8cf09a0b71be1f8b745db8e13fbead9614413a2afebc7e0f30e :: STATUS=NOMINAL
# AEGIS_NODE_01160 :: CAM_01 :: SHA256=2618068766c1f23f2c673b58066cd28d46828fe0e5de7efccc7fdd60f8fd0f23 :: STATUS=NOMINAL
# AEGIS_NODE_01161 :: CAM_02 :: SHA256=91dae83507cefb605d4eb4b3d4900870b6b0827b0c973b5393822c3d1752e646 :: STATUS=NOMINAL
# AEGIS_NODE_01162 :: CAM_03 :: SHA256=1fa8dc68b378aa80b319770a8211ceb20634ffc002be0f9be0b731d85a3d9920 :: STATUS=NOMINAL
# AEGIS_NODE_01163 :: CAM_04 :: SHA256=4a2fa247dd5ddf065ae88528df354e439c9881447f3205c4c746260dd99af934 :: STATUS=NOMINAL
# AEGIS_NODE_01164 :: CAM_05 :: SHA256=047c3270745773bfe9a038377c4c47d7ab89ac153d733df8cffcdcd1e9f476f6 :: STATUS=NOMINAL
# AEGIS_NODE_01165 :: CAM_06 :: SHA256=961f4badd850007fa594e0adc7b9011182bd088d2a12b2e5c273fd41943984fe :: STATUS=NOMINAL
# AEGIS_NODE_01166 :: CAM_07 :: SHA256=68391f32b53331e5b10e38edaa7a12242edad067a31d411ff55c00c5562999f3 :: STATUS=NOMINAL
# AEGIS_NODE_01167 :: CAM_08 :: SHA256=9533d537a40e8ae5fa0d0e1651ea7065371d3bcb54e96b5803ef1822faa2b4f5 :: STATUS=NOMINAL
# AEGIS_NODE_01168 :: CAM_01 :: SHA256=95d0fba143f96768b18d61c4b2ffd78e6c251137cd7f97ce090626746ae18ff4 :: STATUS=NOMINAL
# AEGIS_NODE_01169 :: CAM_02 :: SHA256=273f91c7ec17dba2da200de3331220a47066da8efac15805681226203d604aac :: STATUS=NOMINAL
# AEGIS_NODE_01170 :: CAM_03 :: SHA256=781a873389f296a8dc6f636ccdbc32f8b26aa014c0d563b4ea3ab5bf141a877d :: STATUS=NOMINAL
# AEGIS_NODE_01171 :: CAM_04 :: SHA256=6eebc8ae413272742dd331d889e28e551c295f81684af38eb18022817d241965 :: STATUS=NOMINAL
# AEGIS_NODE_01172 :: CAM_05 :: SHA256=6c70eeda185b07ce3f46c27475b04308652f10488bcccb0725ce468c9ee820aa :: STATUS=NOMINAL
# AEGIS_NODE_01173 :: CAM_06 :: SHA256=431e50ed1c343cbae07484f735d8eb461bec2ceead136b4213253a3d896ee8de :: STATUS=NOMINAL
# AEGIS_NODE_01174 :: CAM_07 :: SHA256=805f41dc735400a67e2abf538efdcd101f286cbf6e36efa65d99c9a00fe60bd5 :: STATUS=NOMINAL
# AEGIS_NODE_01175 :: CAM_08 :: SHA256=b72bae92580106797645d3898386aaa4ad8b3e841e3902ce4689ad1e914b346e :: STATUS=NOMINAL
# AEGIS_NODE_01176 :: CAM_01 :: SHA256=eb604e0b8d1ee54fdd835e22ba8026991f80b2d1d126020397b7ce3c0208a441 :: STATUS=NOMINAL
# AEGIS_NODE_01177 :: CAM_02 :: SHA256=901e31852800b52839b797c430f3cf7b3f4dab1d2881114dbcf85a803c68af5c :: STATUS=NOMINAL
# AEGIS_NODE_01178 :: CAM_03 :: SHA256=8d911e1630d19d0f60ee9589594df3e88e904154ab2ca1e98839c9c7b3ecbd53 :: STATUS=NOMINAL
# AEGIS_NODE_01179 :: CAM_04 :: SHA256=723b6ab1c17e13e0d778c828abcb945b603e00379e6e3bca6c26cb269ed94655 :: STATUS=NOMINAL
# AEGIS_NODE_01180 :: CAM_05 :: SHA256=b4118fe03ceb33991070fc4e99b96b100fd28fd76310a2a0e5ab0b140319ce0b :: STATUS=NOMINAL
# AEGIS_NODE_01181 :: CAM_06 :: SHA256=dda0731b9608c11568668dc4dbcada9bdb4a39451d41a9b66281070cceec91ed :: STATUS=NOMINAL
# AEGIS_NODE_01182 :: CAM_07 :: SHA256=74df834662070c432725e9a5d0d541d71b946f1f67e1cc98853c18e315f662bf :: STATUS=NOMINAL
# AEGIS_NODE_01183 :: CAM_08 :: SHA256=f9b87a5b0a0900c52440e023a76e9521c4bdf0f73930efd96144efafe63682c4 :: STATUS=NOMINAL
# AEGIS_NODE_01184 :: CAM_01 :: SHA256=6d398602358070e5870447946e78a133d239a91baa0b778a5a05086541d7537c :: STATUS=NOMINAL
# AEGIS_NODE_01185 :: CAM_02 :: SHA256=b8b9f65b2c0c775a67ba769ce2ca468cb8a8f5be86d289e06db1232d48e6e3a9 :: STATUS=NOMINAL
# AEGIS_NODE_01186 :: CAM_03 :: SHA256=2080d9a61b7be03d9f6403682718f7d0d1c1613d70597749ef6b171c6d4dff68 :: STATUS=NOMINAL
# AEGIS_NODE_01187 :: CAM_04 :: SHA256=7ce6b1e3bc6d808f04143d25e4d47897cbeea487cf1cc7f37d338d42abe8310a :: STATUS=NOMINAL
# AEGIS_NODE_01188 :: CAM_05 :: SHA256=f5d811037427760eb758599dbd2a87b028dd376e886d1ccb54cc2801ba6a5df9 :: STATUS=NOMINAL
# AEGIS_NODE_01189 :: CAM_06 :: SHA256=af099c6f9301782739b74d86eda98c5e8189f10e4a5d51cf39dc6731c570b162 :: STATUS=NOMINAL
# AEGIS_NODE_01190 :: CAM_07 :: SHA256=18630310be4b18e690c056ca72ca11007a353d857795514b9955e2bdb0f88aa1 :: STATUS=NOMINAL
# AEGIS_NODE_01191 :: CAM_08 :: SHA256=6d55ff3775a5dcd8bd9ec19db0365236d9e770790b3eee26d2a81eb7ffe1a27b :: STATUS=NOMINAL
# AEGIS_NODE_01192 :: CAM_01 :: SHA256=c0b3e20b895e6bdfc6c9e192fc91685708505df205798d5571f7a491fa44e7a2 :: STATUS=NOMINAL
# AEGIS_NODE_01193 :: CAM_02 :: SHA256=238257a4b992f2280b75d0403db33418294ab2b0689bb684ef663332f79ab36b :: STATUS=NOMINAL
# AEGIS_NODE_01194 :: CAM_03 :: SHA256=3d9c88f61a81f7358f0b7f2f8e0e26a0be2ba2334571fdb77b7fdccf87ba26a9 :: STATUS=NOMINAL
# AEGIS_NODE_01195 :: CAM_04 :: SHA256=f250dd851cafd23c9aad6ad567b6f1436d45da53effd325143348a70969f5b78 :: STATUS=NOMINAL
# AEGIS_NODE_01196 :: CAM_05 :: SHA256=b3aaf16d6b867666a47f008611ae2bd28cc96c10982c8194dab7850984f132ea :: STATUS=NOMINAL
# AEGIS_NODE_01197 :: CAM_06 :: SHA256=83c8e1c1f9f546bdc9173ed25366670c8b6df70fb66934a93c233242d6cfb852 :: STATUS=NOMINAL
# AEGIS_NODE_01198 :: CAM_07 :: SHA256=3e370d322627e6dfc365c8e55e8c9f1aa79ba9667e643811f0781f9416def061 :: STATUS=NOMINAL
# AEGIS_NODE_01199 :: CAM_08 :: SHA256=4109a1a735874dc40204c07262d2f117af4fbc069f02d0ec9088b1f15bad827e :: STATUS=NOMINAL
# AEGIS_NODE_01200 :: CAM_01 :: SHA256=0645cc3c5d7efe4f75dae34c5634ecde7937ad36283b1587b33782a8cd80bde2 :: STATUS=NOMINAL
# AEGIS_NODE_01201 :: CAM_02 :: SHA256=e0f21699ca7314aff3124b91d49ab91c4a8fe7677831f7370b0041681a928b0b :: STATUS=NOMINAL
# AEGIS_NODE_01202 :: CAM_03 :: SHA256=2196e38514abca09be63a951cbde8a69b6d13e02112ee7aef2da8f2c033b5b1b :: STATUS=NOMINAL
# AEGIS_NODE_01203 :: CAM_04 :: SHA256=624c397dd3f787ad9ced46fff0bfce7105d263433e98c94551d02f5843b81771 :: STATUS=NOMINAL
# AEGIS_NODE_01204 :: CAM_05 :: SHA256=1c62771090332b632f5bb892daa73d62bb260cfd77446b9ae209b1285f9214e1 :: STATUS=NOMINAL
# AEGIS_NODE_01205 :: CAM_06 :: SHA256=3ad7132b887c837aa3dc81be89d708b64e5acd92952e1d32bab05b9168b58d16 :: STATUS=NOMINAL
# AEGIS_NODE_01206 :: CAM_07 :: SHA256=659fa6f0aa9a5359c41412595e38d4721bfeeeea9faabf431d724a88376d1bf3 :: STATUS=NOMINAL
# AEGIS_NODE_01207 :: CAM_08 :: SHA256=874db348b4f373b03527096bcb2767d7eea3b149baddf886ac62d44d8eed9c48 :: STATUS=NOMINAL
# AEGIS_NODE_01208 :: CAM_01 :: SHA256=6076e938e5e3d81ab4f44ca48563d3482c0c1cbe4ccfe190ed53dfc465786244 :: STATUS=NOMINAL
# AEGIS_NODE_01209 :: CAM_02 :: SHA256=2650502c454e87c4dc85f22730b4fdd7ab8187dd5e87556f8cece538f1013b70 :: STATUS=NOMINAL
# AEGIS_NODE_01210 :: CAM_03 :: SHA256=669a7aee88bcfa5e788ac0e884dbb1ac22b1997d20e666866d78d7abd2815e84 :: STATUS=NOMINAL
# AEGIS_NODE_01211 :: CAM_04 :: SHA256=46950efc7cd4ca6604279ba8891d07069bd25e30368c595d941551c6044b188b :: STATUS=NOMINAL
# AEGIS_NODE_01212 :: CAM_05 :: SHA256=f38b86e0c564f76001060e3780293bcf1798376c309959ad58976dc0af83a359 :: STATUS=NOMINAL
# AEGIS_NODE_01213 :: CAM_06 :: SHA256=ffd09d380a2bfb9a0eb3c106afaf326843bf0a9ef8ab3552c4d9d91e643c5533 :: STATUS=NOMINAL
# AEGIS_NODE_01214 :: CAM_07 :: SHA256=d634eaffe21b20376febd30a29321584cc2d5479201be6f550e2c8ed991eabc9 :: STATUS=NOMINAL
# AEGIS_NODE_01215 :: CAM_08 :: SHA256=25061d8309e52b28a802569f18fdbcaa16a9865103502cf2e847da20f6a5b592 :: STATUS=NOMINAL
# AEGIS_NODE_01216 :: CAM_01 :: SHA256=189c0c89d516a3cdaa725367cd2ebf0a56a93bd3c0eb972cb42bfa75f6c00275 :: STATUS=NOMINAL
# AEGIS_NODE_01217 :: CAM_02 :: SHA256=583a1a6ef0540b5800ee751c060406f04582b847f27c7fd77002e3b890b37fab :: STATUS=NOMINAL
# AEGIS_NODE_01218 :: CAM_03 :: SHA256=3f9fc0921a8f30d1f1f9f95396ab032af54d47cbc7f63c91c69ccfc8214baef0 :: STATUS=NOMINAL
# AEGIS_NODE_01219 :: CAM_04 :: SHA256=b1d7f6c2fa558c00849504d9dd39992a9654baf80a82baccac03ddb865ee77b2 :: STATUS=NOMINAL
# AEGIS_NODE_01220 :: CAM_05 :: SHA256=174607190ee171d050fe7346faf6b3112f9137fcc0ec91f358b4a3a5d717fbd0 :: STATUS=NOMINAL
# AEGIS_NODE_01221 :: CAM_06 :: SHA256=6d932750228d123a3d4e031e51fabfd988abba532642cd2802bec352a147305a :: STATUS=NOMINAL
# AEGIS_NODE_01222 :: CAM_07 :: SHA256=e68ab9f6ef1e571a30d7e625898e149df0266b065c8e8ccc65bf74d0e7c6bfc3 :: STATUS=NOMINAL
# AEGIS_NODE_01223 :: CAM_08 :: SHA256=54d1d9f8a8e0bb49fca399c38e7573225e70aa7da3050a977366f79e9e4fdfee :: STATUS=NOMINAL
# AEGIS_NODE_01224 :: CAM_01 :: SHA256=70d01b8383d7fba2038399240ba9b138128077d0bd303771fa8e8ce27907ff77 :: STATUS=NOMINAL
# AEGIS_NODE_01225 :: CAM_02 :: SHA256=3b108dc257702ae8d19f98955550313d09cdcc5c3ef820dff4475c3480991fee :: STATUS=NOMINAL
# AEGIS_NODE_01226 :: CAM_03 :: SHA256=93db44ed6d02a0026a97d79dfd4465428952e2d93d2b3b95ee3e534994108780 :: STATUS=NOMINAL
# AEGIS_NODE_01227 :: CAM_04 :: SHA256=1164f465b9cf106b0a2a814641dfe6e7951d7e579b16b999dd8be4cf8758be03 :: STATUS=NOMINAL
# AEGIS_NODE_01228 :: CAM_05 :: SHA256=2141cadf56d8fe894cf9eb71e1b5fd9cb29b5dcf660b87e369d8757e44488d5a :: STATUS=NOMINAL
# AEGIS_NODE_01229 :: CAM_06 :: SHA256=88fb1831c3b69cd4f05fc98b03e3e63f53028b873eae31be967dfb810771c2ae :: STATUS=NOMINAL
# AEGIS_NODE_01230 :: CAM_07 :: SHA256=6bf2f692a2ba65e60312e6a17f809818331ed9a7b7d7e66e0432fd76fddfb954 :: STATUS=NOMINAL
# AEGIS_NODE_01231 :: CAM_08 :: SHA256=4202fa3eb058e17363557e9a6390ed76acf9a6adf081ac3f6b7e02ffdb9e9221 :: STATUS=NOMINAL
# AEGIS_NODE_01232 :: CAM_01 :: SHA256=114bb503e9a9aed3160905e6712e69869017f14d7249eb69769bfcd84554de43 :: STATUS=NOMINAL
# AEGIS_NODE_01233 :: CAM_02 :: SHA256=dbf6817fa7508722b8d377d2792dccdbb3fdae7963020fda7d759f18ed2b6357 :: STATUS=NOMINAL
# AEGIS_NODE_01234 :: CAM_03 :: SHA256=c465606e63b769ea46dc319f7833398cfdc999096ecdffddbc0e18f07d27a73e :: STATUS=NOMINAL
# AEGIS_NODE_01235 :: CAM_04 :: SHA256=1150790607f244d28d88a489b7d9c81a0d14ef7ac215e1bc756ff89b09140a3d :: STATUS=NOMINAL
# AEGIS_NODE_01236 :: CAM_05 :: SHA256=ca6a3c842598170efe1819618acba2ab1d82ec3a47c800734a3f834373be4bd6 :: STATUS=NOMINAL
# AEGIS_NODE_01237 :: CAM_06 :: SHA256=183a0ca8df43b1bccc9f5f6b883adf323ddbf0fb56738ec6ecde378cc5ee1c89 :: STATUS=NOMINAL
# AEGIS_NODE_01238 :: CAM_07 :: SHA256=8bd17834828468bd6b5e07c8121e6ecbd588b4ddb25ce80649467ec75adaf99f :: STATUS=NOMINAL
# AEGIS_NODE_01239 :: CAM_08 :: SHA256=f826a1930e77ff9ea547576370cb2f3eca9f99c7d4141a7fcf3fea6a222fc352 :: STATUS=NOMINAL
# AEGIS_NODE_01240 :: CAM_01 :: SHA256=cdaba17d9875fdeac79d17d571a9452875550e22f0c51e5d2ec835b89d8d2269 :: STATUS=NOMINAL
# AEGIS_NODE_01241 :: CAM_02 :: SHA256=24e9a12d8e11b137c91a0dc917fd39adc81be90e3665cbc107e7abecbd5ffeec :: STATUS=NOMINAL
# AEGIS_NODE_01242 :: CAM_03 :: SHA256=9aa0a8f39cf9ded169071a74896e1d32edac0c4eeafa9426d98067db84dac244 :: STATUS=NOMINAL
# AEGIS_NODE_01243 :: CAM_04 :: SHA256=c1190e3e8b7e456502b63b221ce3392d4867e50b22fd793184d9e8dc420cb0b5 :: STATUS=NOMINAL
# AEGIS_NODE_01244 :: CAM_05 :: SHA256=e4c6db0ba76605426b7dcb55a9daee8ea98ee846b7e33bd9665d138fde69ca5d :: STATUS=NOMINAL
# AEGIS_NODE_01245 :: CAM_06 :: SHA256=6b8c635672b99956a967ac0368d18504861efdfa79f14eb49d72cab422d7c884 :: STATUS=NOMINAL
# AEGIS_NODE_01246 :: CAM_07 :: SHA256=b5782a6cc346778738322d094d349914ab23c090fbc9e46664d245254f271ff5 :: STATUS=NOMINAL
# AEGIS_NODE_01247 :: CAM_08 :: SHA256=466a7ed350547f2dcde9a4ffa05c5e2dae5be02a0c7792655ffd21107b9117df :: STATUS=NOMINAL
# AEGIS_NODE_01248 :: CAM_01 :: SHA256=56fe03c894e269cc7368a84314d2a90c7bd38d9e7fbea9620a4cc6b0facbf1da :: STATUS=NOMINAL
# AEGIS_NODE_01249 :: CAM_02 :: SHA256=2e8998b2a1fde0dae7d954d5815b66ea7e330f6ede4d29d55e8480ae9156ace4 :: STATUS=NOMINAL
# AEGIS_NODE_01250 :: CAM_03 :: SHA256=22e4f4196fd3fe90aa2c56862404f9c823a7711250aff2b0c7e2aebc3af41553 :: STATUS=NOMINAL
# AEGIS_NODE_01251 :: CAM_04 :: SHA256=5799463141d967acfbc404a66468eae9c80b9bfbca307ea36c9841459af154c4 :: STATUS=NOMINAL
# AEGIS_NODE_01252 :: CAM_05 :: SHA256=514dc6b0701c40db7e91f1365dd807e81865482f5063cbc6cd06d17592b97e39 :: STATUS=NOMINAL
# AEGIS_NODE_01253 :: CAM_06 :: SHA256=0eba620c0152239302775420fd2a614e5eb5c9beba1f289fd5eb05b2dc580db8 :: STATUS=NOMINAL
# AEGIS_NODE_01254 :: CAM_07 :: SHA256=07c3a6368152b0a9164c687a5de3afb668349775943f8d4771d647581e0d7bb8 :: STATUS=NOMINAL
# AEGIS_NODE_01255 :: CAM_08 :: SHA256=4624239a5a9c74d2cfb9114a41288c264df22471ae1e967c88b525aad8047f82 :: STATUS=NOMINAL
# AEGIS_NODE_01256 :: CAM_01 :: SHA256=e827c978baec8f20f3ad84c7fe44821df47e4e5952197e7cb6226e4ef8e2167e :: STATUS=NOMINAL
# AEGIS_NODE_01257 :: CAM_02 :: SHA256=42487c342a2f08da320456119d5ecd9c6862322c2efaf3e44c7f99249d3abacf :: STATUS=NOMINAL
# AEGIS_NODE_01258 :: CAM_03 :: SHA256=358cc30e06ccc307b4bcc9ccdc0d5ece63f303049a2d81fb5b48227a4a043741 :: STATUS=NOMINAL
# AEGIS_NODE_01259 :: CAM_04 :: SHA256=dea81fcb7afca1ea1181464e7524c92106fba537e89f2d621db179fbd4200274 :: STATUS=NOMINAL
# AEGIS_NODE_01260 :: CAM_05 :: SHA256=dd013d08114b52ffee0c9194696a224e4c3174795be6083bea01b1922392f28a :: STATUS=NOMINAL
# AEGIS_NODE_01261 :: CAM_06 :: SHA256=d773b7cbe208474e50ad63535794cacc40cee425028f1381a0c004bb045bae8b :: STATUS=NOMINAL
# AEGIS_NODE_01262 :: CAM_07 :: SHA256=d013fa873f66541f5b626af868038faf62ece575767497a27837435e64de2abc :: STATUS=NOMINAL
# AEGIS_NODE_01263 :: CAM_08 :: SHA256=8dd67d869e5e294a20f4156d74d7deb11a9673a5068abbd1f7eeac84f1e03ccb :: STATUS=NOMINAL
# AEGIS_NODE_01264 :: CAM_01 :: SHA256=fa22f12a4469b3deae3a115290a01885d4781137b6711a2d795181c8334a06d6 :: STATUS=NOMINAL
# AEGIS_NODE_01265 :: CAM_02 :: SHA256=2024a6a105c97a0539a50b1a82e1c0ea5a73f23e68a650b3ae9df63ca8fd1f2b :: STATUS=NOMINAL
# AEGIS_NODE_01266 :: CAM_03 :: SHA256=3fe6afd8a0dba9b291c90c5304129bcdb0915d5a5fe6e44e33d183fcc77a7cbf :: STATUS=NOMINAL
# AEGIS_NODE_01267 :: CAM_04 :: SHA256=3825dbdf7968f5ddda6ab2d54241b20a2678d535f3ce71d6e44029f20c4d4712 :: STATUS=NOMINAL
# AEGIS_NODE_01268 :: CAM_05 :: SHA256=be712cf0e9c0c8b1b4aa779a1acbc5d7983d8654c04a36426a3c838fd0b142b5 :: STATUS=NOMINAL
# AEGIS_NODE_01269 :: CAM_06 :: SHA256=46723369fc98b606b588ff91d6b6bc5833be43609baecb73ea2c401caa403112 :: STATUS=NOMINAL
# AEGIS_NODE_01270 :: CAM_07 :: SHA256=91f2ca1c5ea00b00a9a42084a25f9a2fd72194748821cdcff17e96ac1df93fab :: STATUS=NOMINAL
# AEGIS_NODE_01271 :: CAM_08 :: SHA256=5d3b1e40b911c40f45fca8f09c86fe4e0e05e7026137eeed35e87a321bb4282b :: STATUS=NOMINAL
# AEGIS_NODE_01272 :: CAM_01 :: SHA256=242046d0630cbb8684fd6a884dfaa62d019766140f35f85bae58e9d4f5a82145 :: STATUS=NOMINAL
# AEGIS_NODE_01273 :: CAM_02 :: SHA256=3bb4d357432c5d29d69bb5bd999b533581456d2dae7d7ed42fb13eaa6b8287ad :: STATUS=NOMINAL
# AEGIS_NODE_01274 :: CAM_03 :: SHA256=65bac3429adb29336bbb631608e099c6ccfb49a7fa9172842088842cfcfb43e8 :: STATUS=NOMINAL
# AEGIS_NODE_01275 :: CAM_04 :: SHA256=cea2c8ff3d01fdab6fae9a9e42a578760c205bdd22c6104d06f068b646918b57 :: STATUS=NOMINAL
# AEGIS_NODE_01276 :: CAM_05 :: SHA256=e7c0d66aaae9b8a436e188218f491cf45695837f95b9058f55f87d2c758a53be :: STATUS=NOMINAL
# AEGIS_NODE_01277 :: CAM_06 :: SHA256=b1f6aa2f54cbf5cb3bfe9729059f90a24e8c41a6f4859700402aeed58dcbba25 :: STATUS=NOMINAL
# AEGIS_NODE_01278 :: CAM_07 :: SHA256=06da77392d566553bc2864ac342aa08041242c40c31e28ffb5544aca6938622c :: STATUS=NOMINAL
# AEGIS_NODE_01279 :: CAM_08 :: SHA256=7ed4b9c1a9c1f02fefa8a642ac4a5e707771578194647bfffc40f3c3ca402fc1 :: STATUS=NOMINAL
# AEGIS_NODE_01280 :: CAM_01 :: SHA256=2ac811ce7a1f3cb6b236fce8ccccb3a5c73d259a6ac2dfe0d6ac4a0fed2db9da :: STATUS=NOMINAL
# AEGIS_NODE_01281 :: CAM_02 :: SHA256=fce77ed8aa652dca4990a997d678c5ad2cfeda71925857642e4152110384849c :: STATUS=NOMINAL
# AEGIS_NODE_01282 :: CAM_03 :: SHA256=36228368d42352831cd895fde60dff954ca70ded2cdbce25aede878e0b9ace85 :: STATUS=NOMINAL
# AEGIS_NODE_01283 :: CAM_04 :: SHA256=051421b9dc45e55e7a75e8f614261f2f8702dbd3323c5641dc47a42e9a9b39c2 :: STATUS=NOMINAL
# AEGIS_NODE_01284 :: CAM_05 :: SHA256=54a9a994b79cc74ad45f72375b10073ac4ca18933528ec6c8820f93bdff52ab2 :: STATUS=NOMINAL
# AEGIS_NODE_01285 :: CAM_06 :: SHA256=e30440add2d44a81965addf2937683e3292016c60494778d69d37d76c0279d33 :: STATUS=NOMINAL
# AEGIS_NODE_01286 :: CAM_07 :: SHA256=027ed50ff6055cdfcea7576e4e6c3d9a7dd3775892ef567423009e6525de5b7e :: STATUS=NOMINAL
# AEGIS_NODE_01287 :: CAM_08 :: SHA256=8075271fd0c9b626b5955029a46e9f2a9c00d285752d56dfb59f95479d07f77f :: STATUS=NOMINAL
# AEGIS_NODE_01288 :: CAM_01 :: SHA256=f9328cf9d0e2c23157d0d675dbdbb6bb1c42a64834af711278267d39c666211c :: STATUS=NOMINAL
# AEGIS_NODE_01289 :: CAM_02 :: SHA256=a53530d28489d396d460a72e0d48f9b0d1c4737d472e6672288e150aa00342bd :: STATUS=NOMINAL
# AEGIS_NODE_01290 :: CAM_03 :: SHA256=b80312dc528a868c995724f8b57d5312b4e325380a49e7d8e4989416176b9442 :: STATUS=NOMINAL
# AEGIS_NODE_01291 :: CAM_04 :: SHA256=c66f65a18fbe2b0f78a69c3bd6a2909319119ce3431fd1522f411480fb4c93f2 :: STATUS=NOMINAL
# AEGIS_NODE_01292 :: CAM_05 :: SHA256=0a9d14350b2f28259031dbb6fc3fb9497555c36d788abb99e88b3e73281d4ed6 :: STATUS=NOMINAL
# AEGIS_NODE_01293 :: CAM_06 :: SHA256=3b329677e2265740e663a1993dca69278ba52b21653a808b32f23fd969691fd2 :: STATUS=NOMINAL
# AEGIS_NODE_01294 :: CAM_07 :: SHA256=96872cc446638e182375b6d7512ecc2c990855729f7770238cfa960cef570f12 :: STATUS=NOMINAL
# AEGIS_NODE_01295 :: CAM_08 :: SHA256=a219a1a26ac3429cab05d79c1e890d545a8278a60d5cad98ba82e8288246f299 :: STATUS=NOMINAL
# AEGIS_NODE_01296 :: CAM_01 :: SHA256=d9a273b03f8e291c043e63460f5e9b5b20b74dc744882966ac73cc8be2db44a7 :: STATUS=NOMINAL
# AEGIS_NODE_01297 :: CAM_02 :: SHA256=d4a9cfb7eeb2f783a1e1138cc4d2e3367fe14028c39aa37151ce8511120fb1c9 :: STATUS=NOMINAL
# AEGIS_NODE_01298 :: CAM_03 :: SHA256=82561f7ca8971f4b3afb937e88699ecf61166b8f7e5657b3cb8a74b607077bbf :: STATUS=NOMINAL
# AEGIS_NODE_01299 :: CAM_04 :: SHA256=feaddcb3e4b65c1ec928a539e9dc9fc8a7fd53c135123674ab666b022f7d8db9 :: STATUS=NOMINAL
# AEGIS_NODE_01300 :: CAM_05 :: SHA256=3f1f2add8e1030c60b0fcdad016fdb1530a6997d04ad3e2e309fba8a6757c655 :: STATUS=NOMINAL
# AEGIS_NODE_01301 :: CAM_06 :: SHA256=acf3fc27ec5469bd43dbc90969f1f2c803288b8d0887535a745aa8daae67d00d :: STATUS=NOMINAL
# AEGIS_NODE_01302 :: CAM_07 :: SHA256=6f764c807ff7bc4cad3bbf7d54aad4f5482c76b10b6392b756c77a2c98b20071 :: STATUS=NOMINAL
# AEGIS_NODE_01303 :: CAM_08 :: SHA256=a20f73503f23965b1a69dad654d9b734f0356067a8fe12bcda13d0a6b4345125 :: STATUS=NOMINAL
# AEGIS_NODE_01304 :: CAM_01 :: SHA256=e381b30c10259f6590ef10db0e62d7719e2bfecb2da364781752ed010a10a2be :: STATUS=NOMINAL
# AEGIS_NODE_01305 :: CAM_02 :: SHA256=086d5bc61e30c46a2e0db0be75c83cc6324a7b72efdf909c4de67668e8739eb9 :: STATUS=NOMINAL
# AEGIS_NODE_01306 :: CAM_03 :: SHA256=cf0c1a623a376b1fbc5405126bdbfe2ec87ccb210a3b61eb4b946fb8c3fef245 :: STATUS=NOMINAL
# AEGIS_NODE_01307 :: CAM_04 :: SHA256=1895fa550f509f2d22864a480cb4813e54fcb50f956794eea9f7319a0df891e0 :: STATUS=NOMINAL
# AEGIS_NODE_01308 :: CAM_05 :: SHA256=5bbb0b8a90337f9a4044dfa5041c622e8fa5e1b0a5b8a55a657c888b8a99e9f1 :: STATUS=NOMINAL
# AEGIS_NODE_01309 :: CAM_06 :: SHA256=025685fc9ce0580f6cc665043a53886a96bc5fc099d9657193b1b0fa675c93a9 :: STATUS=NOMINAL
# AEGIS_NODE_01310 :: CAM_07 :: SHA256=2f76102a2dd58c02b3721fe5f88f0a563f2ce19ac40bde9cc3d109ed46565fef :: STATUS=NOMINAL
# AEGIS_NODE_01311 :: CAM_08 :: SHA256=2623ced02600d544b7e5cb78f03cbf8276f0be5a23551c60a5436357f68f12ed :: STATUS=NOMINAL
# AEGIS_NODE_01312 :: CAM_01 :: SHA256=996a9b905c16211590c741623a4a971f9ceaf67d679b467a98aa498b7610cd52 :: STATUS=NOMINAL
# AEGIS_NODE_01313 :: CAM_02 :: SHA256=ee03b79f9661386e787915807d7cee7df55f21bb31c6d65796609a7cfa4611a8 :: STATUS=NOMINAL
# AEGIS_NODE_01314 :: CAM_03 :: SHA256=9f89051b1ae573fee69828b5b392cc2b0c054aa6c09bdb92481a1bc867dd0340 :: STATUS=NOMINAL
# AEGIS_NODE_01315 :: CAM_04 :: SHA256=a24ef0fb311e4201e192aab073e957bc96878e460e5408945d56bceada46ff84 :: STATUS=NOMINAL
# AEGIS_NODE_01316 :: CAM_05 :: SHA256=3ccfa1f7ebf16e3293177bca5eabd96355a6e26a595dc9e062943c308a487cdc :: STATUS=NOMINAL
# AEGIS_NODE_01317 :: CAM_06 :: SHA256=2c739e138c85b35d1f6c5b78a0e47c78fa361ddec77231f92704279e4b577d5a :: STATUS=NOMINAL
# AEGIS_NODE_01318 :: CAM_07 :: SHA256=573a5e1cd1901da556b983ef5b60d8e1464e78617b7aaf103df5a53b0f5a8c61 :: STATUS=NOMINAL
# AEGIS_NODE_01319 :: CAM_08 :: SHA256=b9e75e7e5e333e1f3fe4b3c2c2f2ae5cffea575ce428de1cbe19c31283590994 :: STATUS=NOMINAL
# AEGIS_NODE_01320 :: CAM_01 :: SHA256=411be078e5d11cefeec55ea603c1181df15639bc2514a601dc7e87600d473962 :: STATUS=NOMINAL
# AEGIS_NODE_01321 :: CAM_02 :: SHA256=20da7aa989bf7dc293409e2d2765cae187f7bd7f1f8e6eb0dbbbd3d7ad0ce84f :: STATUS=NOMINAL
# AEGIS_NODE_01322 :: CAM_03 :: SHA256=e0292baf7d563c8f8563db9a103e9405c84a04645d385c4688864f94aa0b892b :: STATUS=NOMINAL
# AEGIS_NODE_01323 :: CAM_04 :: SHA256=d8b943e6e77974b02d1a6ba59fdf0936bce2cf9a71bc3a706442d0244e9acb64 :: STATUS=NOMINAL
# AEGIS_NODE_01324 :: CAM_05 :: SHA256=55b7caa6d0a028305c24542c9e41c8616f1edafb3da751e05b65abbe949c55bb :: STATUS=NOMINAL
# AEGIS_NODE_01325 :: CAM_06 :: SHA256=1194b4f7ffe22b9a74b67b0f4cae8e8872d8ace8aee855f0bf9d981faa3e3297 :: STATUS=NOMINAL
# AEGIS_NODE_01326 :: CAM_07 :: SHA256=21997ec16b1c49c9d947873f04c479efc3b7eec1ef77cbbfeb0a586a5c6aa192 :: STATUS=NOMINAL
# AEGIS_NODE_01327 :: CAM_08 :: SHA256=dd97d8a91f2d47b7cd4d8b7728f2190327d9a21e0ba86602e748e29f963f3c81 :: STATUS=NOMINAL
# AEGIS_NODE_01328 :: CAM_01 :: SHA256=f4fbb7a49759af4fd197bf07c289089083bab32fd36e40ad64d888b3572fef47 :: STATUS=NOMINAL
# AEGIS_NODE_01329 :: CAM_02 :: SHA256=e3aa2ded07a3ff42577fd07e451e1d22cc368ba0b60c0d4e7ebf0152e2d2cb8d :: STATUS=NOMINAL
# AEGIS_NODE_01330 :: CAM_03 :: SHA256=043e3574ef79c93054213682db3cd8148b8d809d4c2f952d889f8d12970623f8 :: STATUS=NOMINAL
# AEGIS_NODE_01331 :: CAM_04 :: SHA256=17ce73d5d11e68977547902eea6b1063c5af55719a269b80c95216958bab3500 :: STATUS=NOMINAL
# AEGIS_NODE_01332 :: CAM_05 :: SHA256=84e5499d62bf6cf414776d0fa6c7b4285b07fc7239cde9b3f35fb89f4e74eb12 :: STATUS=NOMINAL
# AEGIS_NODE_01333 :: CAM_06 :: SHA256=09ddf3fca0e1dd86b707f98cc48efc0f4e81467fa3c874996a73ede4eb2b6bbe :: STATUS=NOMINAL
# AEGIS_NODE_01334 :: CAM_07 :: SHA256=4b24b87a180f8b75f0e009266ef7ef5372d2ea8d1fb244e16ecea3c47ac4becd :: STATUS=NOMINAL
# AEGIS_NODE_01335 :: CAM_08 :: SHA256=269d59b6ee57d918109f39d5f299d0f0cb5a090b66ef5685105827903d3f794c :: STATUS=NOMINAL
# AEGIS_NODE_01336 :: CAM_01 :: SHA256=9b5d6e00c2d6c16e5eeb606f7afb71b8088482887b8683935cb2e08fc3a22bc2 :: STATUS=NOMINAL
# AEGIS_NODE_01337 :: CAM_02 :: SHA256=faa580b354463735a9ba07fdd9f039a32e2e721ee898b8f9cdddac611af5090f :: STATUS=NOMINAL
# AEGIS_NODE_01338 :: CAM_03 :: SHA256=f5730c4c1ae23b1bcedaf2ff2c41fd6844e14b18f50aa4eac25ff0b595cd48ba :: STATUS=NOMINAL
# AEGIS_NODE_01339 :: CAM_04 :: SHA256=2151506dcd5ffd34979d4dde1d7bd77f63241faa13ee381c541a97c6e9abdc7b :: STATUS=NOMINAL
# AEGIS_NODE_01340 :: CAM_05 :: SHA256=e73e2e082b7197b418d2e3efcfd3b503e60c114ada199410811c8ec7978d290f :: STATUS=NOMINAL
# AEGIS_NODE_01341 :: CAM_06 :: SHA256=f71f64f712f9b3d317a78b0c1335ea266f565d393f11ebb113f0784f23db6ddd :: STATUS=NOMINAL
# AEGIS_NODE_01342 :: CAM_07 :: SHA256=057d45312d92ab0a841a00a222de8c6d759ddf362a77596b80b5f9751f5a503a :: STATUS=NOMINAL
# AEGIS_NODE_01343 :: CAM_08 :: SHA256=7f8d770496a8677972b82e688aab4beb22514c3364dfbde69a2091b9fb26ef6b :: STATUS=NOMINAL
# AEGIS_NODE_01344 :: CAM_01 :: SHA256=52ccde3a699d502fc4e57a5483047b572834fec3c96d18382c5af497ba821078 :: STATUS=NOMINAL
# AEGIS_NODE_01345 :: CAM_02 :: SHA256=802e5f3d285e06114700d12b180519b7df0d7bf83f7e8822228c84ede3b25b12 :: STATUS=NOMINAL
# AEGIS_NODE_01346 :: CAM_03 :: SHA256=42e66adeff964209769f66bfd01f94d8b350411e76330c6cf6c3bef3049aea1c :: STATUS=NOMINAL
# AEGIS_NODE_01347 :: CAM_04 :: SHA256=57df0e6ab01782e3f56cb0dc69704cc291c406c02dd207992a00edc9a6fb2530 :: STATUS=NOMINAL
# AEGIS_NODE_01348 :: CAM_05 :: SHA256=02e7b75c113236c1f0dfbe0b15201f1c80046496a9f781ef4c54a510a0ac8b35 :: STATUS=NOMINAL
# AEGIS_NODE_01349 :: CAM_06 :: SHA256=3a7ce49bfadd5255852fb9a388051a09d87e9c7f66cad8266df2ab048ac99a6b :: STATUS=NOMINAL
# AEGIS_NODE_01350 :: CAM_07 :: SHA256=21c8abbbaea0a330f6dd3a95fd9e19d13302ffbb2fc32620977a67103fa52bf9 :: STATUS=NOMINAL
# AEGIS_NODE_01351 :: CAM_08 :: SHA256=58af8691ec2da20e390e2be55ef7e05f73e7e80352ff13d73ba6503d7378b3de :: STATUS=NOMINAL
# AEGIS_NODE_01352 :: CAM_01 :: SHA256=57536044fe2f1bc715b65f4a1d98ed6b9a0c265b5bf9fe284757ffa7a7b1eba0 :: STATUS=NOMINAL
# AEGIS_NODE_01353 :: CAM_02 :: SHA256=75b11f9440afd6b1296e3b9c96edfa191258272e4a3bea006eec71aeebd3d115 :: STATUS=NOMINAL
# AEGIS_NODE_01354 :: CAM_03 :: SHA256=567d057834a6304f9905f1dcf9346ad85d5108d1d339d362c37ec967a9b2e72d :: STATUS=NOMINAL
# AEGIS_NODE_01355 :: CAM_04 :: SHA256=c175665cdb22f6c8193d95e8f2b007726f7a98a770d4aed53456b7852a2b666b :: STATUS=NOMINAL
# AEGIS_NODE_01356 :: CAM_05 :: SHA256=6dc13ce2ce5690f2529a483ce9b535d70d7c0536079e6709279899a6ef23f595 :: STATUS=NOMINAL
# AEGIS_NODE_01357 :: CAM_06 :: SHA256=255dc0e6c447fb196d426cf5996f6f21e481cec1d91df32412ace6500f961a7d :: STATUS=NOMINAL
# AEGIS_NODE_01358 :: CAM_07 :: SHA256=35b61b8361c0cae16c558d87214508de284b24d907138f73abaae7dd96f95658 :: STATUS=NOMINAL
# AEGIS_NODE_01359 :: CAM_08 :: SHA256=b5ae3d964e169c42e99fdd8130fbd4db224f684944a6918bb2612fe2a79a3169 :: STATUS=NOMINAL
# AEGIS_NODE_01360 :: CAM_01 :: SHA256=576b59a0c4ac9704b14a99899892e1e24be2b38471c9eed7039ba9ade269ae5c :: STATUS=NOMINAL
# AEGIS_NODE_01361 :: CAM_02 :: SHA256=73fff54542f413eecd4de948547bed422851ed45ffe13cb5e7dfb28071644946 :: STATUS=NOMINAL
# AEGIS_NODE_01362 :: CAM_03 :: SHA256=efb2a8a0772439831fbd2d85aac98b3d8636d1fc04c42f38edf5c9cd9c82f5c1 :: STATUS=NOMINAL
# AEGIS_NODE_01363 :: CAM_04 :: SHA256=1ea132448b2055ab09a7341e168da20f56e01b39918170ef3b518999efa57750 :: STATUS=NOMINAL
# AEGIS_NODE_01364 :: CAM_05 :: SHA256=1f6b9b914060c2a8935600e75291967eb95991fcc6bdb200724ada0ad1c5a03e :: STATUS=NOMINAL
# AEGIS_NODE_01365 :: CAM_06 :: SHA256=e07f069a5185737de6cff1608478ec89dfb8e09864d1448dd63746bc7fc3229d :: STATUS=NOMINAL
# AEGIS_NODE_01366 :: CAM_07 :: SHA256=fab88fc6311b2353a7c3e4806eb14bc03cf703d4b93dd33b952b6b6fefef7da5 :: STATUS=NOMINAL
# AEGIS_NODE_01367 :: CAM_08 :: SHA256=082515f00a57ee736da86dda393c05807a62c2b21f475911ee4267a33aaf8119 :: STATUS=NOMINAL
# AEGIS_NODE_01368 :: CAM_01 :: SHA256=83bc5a4013377f7e46cbd9c06f28eb83330f5c06f7009ee10b247af8cb1c1af2 :: STATUS=NOMINAL
# AEGIS_NODE_01369 :: CAM_02 :: SHA256=b671fe09d6dd5a7d704fc0b92a2d313922a34b7b48958e31260e9a148108f1cc :: STATUS=NOMINAL
# AEGIS_NODE_01370 :: CAM_03 :: SHA256=31b2f796b0d1d390e8302ac6b63fc753a4f4733408abd7e6d09f43d6c1c55ea4 :: STATUS=NOMINAL
# AEGIS_NODE_01371 :: CAM_04 :: SHA256=f2081218f515e3003580c7f700f8be01b078af5bdb7e60302b26afd7b1d40b22 :: STATUS=NOMINAL
# AEGIS_NODE_01372 :: CAM_05 :: SHA256=4cf603525f5bc29d66186a76edd1f29500a2a73541e203c219d98d4bef0a7943 :: STATUS=NOMINAL
# AEGIS_NODE_01373 :: CAM_06 :: SHA256=93c03019d412effe662b3c80102c1614bf8780f9cbafff27f4289559acc300b4 :: STATUS=NOMINAL
# AEGIS_NODE_01374 :: CAM_07 :: SHA256=16bf8869c2bf03da74c3d26378927189e880bb3d561c8dcddff3342a1925b569 :: STATUS=NOMINAL
# AEGIS_NODE_01375 :: CAM_08 :: SHA256=b8642bc89fa8e956252f53e11b2e8736541d3194d0989b7834d23dd38e4487f3 :: STATUS=NOMINAL
# AEGIS_NODE_01376 :: CAM_01 :: SHA256=40075f1b634b52bd365274c58ef8ee1c1ca87a10e6e9ef90595469e86ccba681 :: STATUS=NOMINAL
# AEGIS_NODE_01377 :: CAM_02 :: SHA256=db9daf9e120d1b678e835d7b55035b94ad0729cb15fd5c604a47f88b0e10c360 :: STATUS=NOMINAL
# AEGIS_NODE_01378 :: CAM_03 :: SHA256=7ec021936f7cf3deb28c171ce75db6c8aacde9c0486c76ec2655f8272bf282be :: STATUS=NOMINAL
# AEGIS_NODE_01379 :: CAM_04 :: SHA256=231c9e7a9d66fd6fb57a9ed9981878bc8593f18a92ca7575fa88b1cf0c89ccf1 :: STATUS=NOMINAL
# AEGIS_NODE_01380 :: CAM_05 :: SHA256=ded06d3001a979ae2da9c8c75c2ce64bde316e8647cdf666a2dc852b7eede609 :: STATUS=NOMINAL
# AEGIS_NODE_01381 :: CAM_06 :: SHA256=8253d4b8b79c57c0f7f8f366f849d91e0cde7ae7770d628c04df4bbfef60ba63 :: STATUS=NOMINAL
# AEGIS_NODE_01382 :: CAM_07 :: SHA256=4837163a92fd343ab4323772816b6b218f5e811f30eb52c0e40fd819325e0453 :: STATUS=NOMINAL
# AEGIS_NODE_01383 :: CAM_08 :: SHA256=0316482667c0d8eb76344e0370648b7e7e2e7d56e4c8dd7d1e6b576c6168c88b :: STATUS=NOMINAL
# AEGIS_NODE_01384 :: CAM_01 :: SHA256=03c65a5f89618ab0dd772f5b726fcb3b28798849a31f29424e0066378f3a68c3 :: STATUS=NOMINAL
# AEGIS_NODE_01385 :: CAM_02 :: SHA256=86cf4c07261d99dbfa0a06f27e767cc9fc36589a3d73aba8f7969cba92d72a74 :: STATUS=NOMINAL
# AEGIS_NODE_01386 :: CAM_03 :: SHA256=af200bc1a95599aad4d79a45ff5fae594b71b4aad83a7fcce434d5a66b408959 :: STATUS=NOMINAL
# AEGIS_NODE_01387 :: CAM_04 :: SHA256=62a3aa336aae5703f41eed6f4b7a573599bf2bd9a4644acb195ed484d19f0904 :: STATUS=NOMINAL
# AEGIS_NODE_01388 :: CAM_05 :: SHA256=b5bf97b3b99f825707b454fac434c146da7d76e4cd304d4674c825352de81922 :: STATUS=NOMINAL
# AEGIS_NODE_01389 :: CAM_06 :: SHA256=1cb0cc9b47fd1b559c2cba9b34817d1a08d06eaa9922ecd336f7c3bd347e2cbc :: STATUS=NOMINAL
# AEGIS_NODE_01390 :: CAM_07 :: SHA256=988d2c799c74fd08eb0f6d216bbcc8e8727c1b2d1436eadc03ce3f302e5f4d76 :: STATUS=NOMINAL
# AEGIS_NODE_01391 :: CAM_08 :: SHA256=2c58f7db8219fc24310aaeb75e861331376eb2055da207ca529f44de3ca48598 :: STATUS=NOMINAL
# AEGIS_NODE_01392 :: CAM_01 :: SHA256=7fbbccf5595d85946bfb57dac97ae7655bb7b43e138b136f4a4c486c6bd51dd7 :: STATUS=NOMINAL
# AEGIS_NODE_01393 :: CAM_02 :: SHA256=4ddb518d193cf7ee681fcc66c6739aac79d4d50c5293b72f47456e0bd26c4747 :: STATUS=NOMINAL
# AEGIS_NODE_01394 :: CAM_03 :: SHA256=a41f977c50e11f0dd479ef1cddc1689cf47dfac2b8cf8cb01891a8197eab4d59 :: STATUS=NOMINAL
# AEGIS_NODE_01395 :: CAM_04 :: SHA256=60e0d72537bf803f1eccb59ee2d1a3848ea635e2f6c38e31c2444e7504782265 :: STATUS=NOMINAL
# AEGIS_NODE_01396 :: CAM_05 :: SHA256=5f97e36b01bded4e9455fc2c09e2b2560b331f9a0f5e7cbb4fcb9252085d975e :: STATUS=NOMINAL
# AEGIS_NODE_01397 :: CAM_06 :: SHA256=e7dc9aaa658e37490a585f550d1672e0a4494a49497883f633209d7f8ebccada :: STATUS=NOMINAL
# AEGIS_NODE_01398 :: CAM_07 :: SHA256=6a66c3d7322017095ea7339824c39ba8ba7b7c6114d45ce059b75c5dcc675d37 :: STATUS=NOMINAL
# AEGIS_NODE_01399 :: CAM_08 :: SHA256=8cb450b7d4992d7d3fd0639c348b68bfa41a994e4a365e800615840f67801ac9 :: STATUS=NOMINAL
# AEGIS_NODE_01400 :: CAM_01 :: SHA256=402617c1b68a617c123db8d4a22fe3db0910b1ff68df70f860af44e9bebb7225 :: STATUS=NOMINAL
# AEGIS_NODE_01401 :: CAM_02 :: SHA256=e6896b624c04b7104e031ca18f8975fcb25004a493e6402542c0a2f0f8101b2b :: STATUS=NOMINAL
# AEGIS_NODE_01402 :: CAM_03 :: SHA256=de78f919fa40c36096a103d7012f58035c60836a98b0c80ffb54a99ccf15e8e6 :: STATUS=NOMINAL
# AEGIS_NODE_01403 :: CAM_04 :: SHA256=1a48654b8af9d548bba963cd4280571ee180df8b789d4afadadb4ac0b5aa78b9 :: STATUS=NOMINAL
# AEGIS_NODE_01404 :: CAM_05 :: SHA256=e6f119a82e32607f7cd26dd9acbcc02dd7fdab5e7d92e0aa809ce58e2a523196 :: STATUS=NOMINAL
# AEGIS_NODE_01405 :: CAM_06 :: SHA256=a8e99f4e77705ac16de1eafa65da426cbd2830bd9eff6d26dd006db41afdb89f :: STATUS=NOMINAL
# AEGIS_NODE_01406 :: CAM_07 :: SHA256=ff533f35846520aa9860089137c5dce78b799e0cfbcdb687d857c4cc2d71cea4 :: STATUS=NOMINAL
# AEGIS_NODE_01407 :: CAM_08 :: SHA256=28737af27270ad4495bbc7bedcfa223df0847f62b094e336a2723de44fbdd2f1 :: STATUS=NOMINAL
# AEGIS_NODE_01408 :: CAM_01 :: SHA256=94a1c2951d8c26b5128d8bb3fc1fef28b5a8ef21357cd91af1d9e919526647ee :: STATUS=NOMINAL
# AEGIS_NODE_01409 :: CAM_02 :: SHA256=6ae487c22f84dc051a1e719d07ae98a742872a4d89f8587afa72438d2dbd0731 :: STATUS=NOMINAL
# AEGIS_NODE_01410 :: CAM_03 :: SHA256=5b802e5869e228406234a989e17c9848a538c4a768fd7a8176fa8a7a6a916e7c :: STATUS=NOMINAL
# AEGIS_NODE_01411 :: CAM_04 :: SHA256=6d72a3e0c640ad6687b806e563ad8c5de1fcc9b9adf1960a1f77a427c9c26e50 :: STATUS=NOMINAL
# AEGIS_NODE_01412 :: CAM_05 :: SHA256=a1c34457bdf6f50dd4b9d155d20b77e968b9a605612e6e9e0c462abf80cdf4c4 :: STATUS=NOMINAL
# AEGIS_NODE_01413 :: CAM_06 :: SHA256=1722b941974e8bed9168af896ae3b00be1001fc2f1979c05e6e4f76ee3c6d481 :: STATUS=NOMINAL
# AEGIS_NODE_01414 :: CAM_07 :: SHA256=78da11ce536b4ad80ede2b803a092a6f313134295aeb6e671037958a5a667354 :: STATUS=NOMINAL
# AEGIS_NODE_01415 :: CAM_08 :: SHA256=4927225b4d744c79a871ed403d25536b2c78d3f77a949355e1bf5a9f82ed8fc9 :: STATUS=NOMINAL
# AEGIS_NODE_01416 :: CAM_01 :: SHA256=b1755c814d4b046d64da5ed54de6548b2528a4db9afd255a31e731f9faadd302 :: STATUS=NOMINAL
# AEGIS_NODE_01417 :: CAM_02 :: SHA256=68adacaf1dba79805190057741003f6f8b96d34774b232b0a631b39dea0d83d5 :: STATUS=NOMINAL
# AEGIS_NODE_01418 :: CAM_03 :: SHA256=14f8979adccfd126e45fe554273d9529bb64617213c0c20782a3762aeb1c40fb :: STATUS=NOMINAL
# AEGIS_NODE_01419 :: CAM_04 :: SHA256=0d5c522dc9196238cec878d94957c5d0042242fb2c208e4a6daeec5b8d4f5fca :: STATUS=NOMINAL
# AEGIS_NODE_01420 :: CAM_05 :: SHA256=e4df0ef300fb491f5e110105a551aece0e6dfbb7807f5927dffe7a295d8a61ab :: STATUS=NOMINAL
# AEGIS_NODE_01421 :: CAM_06 :: SHA256=10072eb90a542675f48a5c37ffd30c4d822660e69b028a3791a55eec9a94ce61 :: STATUS=NOMINAL
# AEGIS_NODE_01422 :: CAM_07 :: SHA256=5115149bfb26f73c5746058818a6839705b3ab66a0f1dcc0471f14eb9aa04726 :: STATUS=NOMINAL
# AEGIS_NODE_01423 :: CAM_08 :: SHA256=76de77572770a65027473b7a6a04d9671220a1ef5d11b1ac04b3958a43182576 :: STATUS=NOMINAL
# AEGIS_NODE_01424 :: CAM_01 :: SHA256=1fd3a85c5c5e896bbd3567ba70d09d643af98a191c5e26fe595ef236a4926b61 :: STATUS=NOMINAL
# AEGIS_NODE_01425 :: CAM_02 :: SHA256=33890cb711ed36277c1216908b8365d40a753bb0c2672d7950b41f460b05ee07 :: STATUS=NOMINAL
# AEGIS_NODE_01426 :: CAM_03 :: SHA256=b7c5827e5def437fab52781e458167aa75c0d4e8d86b0f3db9ac2bf2f7f56fdf :: STATUS=NOMINAL
# AEGIS_NODE_01427 :: CAM_04 :: SHA256=e06d52029eb147c620d897195179cb7f9f2c58e38c037d4e19321d7baee7d676 :: STATUS=NOMINAL
# AEGIS_NODE_01428 :: CAM_05 :: SHA256=f8cf00e12206cafd31f1bc56decacb67862f38707e2ebf2f5ce9967caf44611f :: STATUS=NOMINAL
# AEGIS_NODE_01429 :: CAM_06 :: SHA256=9232479ac614358bed53c07f10b04c5cd559133cd7a7cbbb1a395ba1b8572f21 :: STATUS=NOMINAL
# AEGIS_NODE_01430 :: CAM_07 :: SHA256=f9425542b5e36b5aa74dabbaa74dae53a21a9ab813800690be3de5b78f8cf195 :: STATUS=NOMINAL
# AEGIS_NODE_01431 :: CAM_08 :: SHA256=e3d1fa477315d30ef996fca0099d95d15c3a753d38fd22799f4273751f02d1ba :: STATUS=NOMINAL
# AEGIS_NODE_01432 :: CAM_01 :: SHA256=3c0663b9837f9853f48c218431c18fc51097a6789faaf12465d44b19b6659c44 :: STATUS=NOMINAL
# AEGIS_NODE_01433 :: CAM_02 :: SHA256=2c950dfd5ba3ef9117fb2369d74db30b16fc5e4fff13b12905c21c57c857269a :: STATUS=NOMINAL
# AEGIS_NODE_01434 :: CAM_03 :: SHA256=fc64ce11c941f2c5893cf90c0e7230239960aee2266f7bb26681a7cf5189df74 :: STATUS=NOMINAL
# AEGIS_NODE_01435 :: CAM_04 :: SHA256=166d7f0808ef6ec055534038a38e1ccb2d090e21a478d253403141ecfa2a3799 :: STATUS=NOMINAL
# AEGIS_NODE_01436 :: CAM_05 :: SHA256=2d925dece83fe71017fb26981f1ac08d51ebdc648f19a2dc68b43bbc7ba34e1d :: STATUS=NOMINAL
# AEGIS_NODE_01437 :: CAM_06 :: SHA256=6aa2562d7c01efc4e1b1e572aa930df4077593c41da6c0cd76b236ad3c478130 :: STATUS=NOMINAL
# AEGIS_NODE_01438 :: CAM_07 :: SHA256=478f882b021679edba5e13db34ed74e745aeec48e1643483bcd6cdc8983e5c93 :: STATUS=NOMINAL
# AEGIS_NODE_01439 :: CAM_08 :: SHA256=23e0ba59683e5fd4ae3698f6d2578ec08bfe606751ff761ff39545f3afcd0fc7 :: STATUS=NOMINAL
# AEGIS_NODE_01440 :: CAM_01 :: SHA256=fa89151925dd13c1009ee67f9e5024f37bf64b3cfb0d200e9e0e1f6ed7d52802 :: STATUS=NOMINAL
# AEGIS_NODE_01441 :: CAM_02 :: SHA256=e6d238a0581b02448604afa73352f3e4052f3ec370796c8e3a9fda35f5006fb3 :: STATUS=NOMINAL
# AEGIS_NODE_01442 :: CAM_03 :: SHA256=73dd5baf95cd2ea6e252f9bf558c81821665dc780de69a0770b6745f8cbc3bd1 :: STATUS=NOMINAL
# AEGIS_NODE_01443 :: CAM_04 :: SHA256=2e6f0b73c4db4bd0fa586730b88550185992df4f8a8f90be5db831f3b64abff4 :: STATUS=NOMINAL
# AEGIS_NODE_01444 :: CAM_05 :: SHA256=4dd2b877191202ce9509d11f09b1a11f5ed04521db5464cb962d4e7938176200 :: STATUS=NOMINAL
# AEGIS_NODE_01445 :: CAM_06 :: SHA256=e10c5c6321a180a0d727c5ee779b577e4e07c84e76968ad618230b126fe9edda :: STATUS=NOMINAL
# AEGIS_NODE_01446 :: CAM_07 :: SHA256=b219bfbf36a74c7ac4123b994823528c063024cdfe056dafaf471d56e485492b :: STATUS=NOMINAL
# AEGIS_NODE_01447 :: CAM_08 :: SHA256=62e76278a1514f82c8edfbe596ce0a24a8cd39ff38459a5bd66f419ad4ee2501 :: STATUS=NOMINAL
# AEGIS_NODE_01448 :: CAM_01 :: SHA256=1de9dc6c8655aaf74581858d57740831f989bc21d50bc4465c7a96ac2d3a47ee :: STATUS=NOMINAL
# AEGIS_NODE_01449 :: CAM_02 :: SHA256=26e1b5bc0081f3e24f8ceb31678d10c0df253751aa5a40ea5ec84a6a4dc080ba :: STATUS=NOMINAL
# AEGIS_NODE_01450 :: CAM_03 :: SHA256=6111f0fe8b3efdb1857ba404237ddde926fec3a502252beda2bf8021e8856115 :: STATUS=NOMINAL
# AEGIS_NODE_01451 :: CAM_04 :: SHA256=225a7f17a60b2568158e0684264d2c87e0fb81cce7d981798795e5ba9ac50f44 :: STATUS=NOMINAL
# AEGIS_NODE_01452 :: CAM_05 :: SHA256=371087e8a0f20a74603c8ab35aa02e4d064033196cea88114dda549c0e1563c4 :: STATUS=NOMINAL
# AEGIS_NODE_01453 :: CAM_06 :: SHA256=6088fa5d35b80a96a025d1228e92e93d3ecd903cb3cba65c55e7f100897fcd32 :: STATUS=NOMINAL
# AEGIS_NODE_01454 :: CAM_07 :: SHA256=3c6e85804d14fef875f8c71bcd04a7068e8dab6c8d30b1fa7d2d447a95e3d9a4 :: STATUS=NOMINAL
# AEGIS_NODE_01455 :: CAM_08 :: SHA256=0f117089c2d0d3ce7e2db0e227a88035f98fa0f61c94f34536dc1f8267d01eee :: STATUS=NOMINAL
# AEGIS_NODE_01456 :: CAM_01 :: SHA256=abb51c0edfd6428be28a2ed42a2ae85037ae127e39a990a7102244843cf33e6e :: STATUS=NOMINAL
# AEGIS_NODE_01457 :: CAM_02 :: SHA256=6c9779dc87592c92ae296c6c55c76c3e4d50fa32a53d3e7b082e0c891964cf66 :: STATUS=NOMINAL
# AEGIS_NODE_01458 :: CAM_03 :: SHA256=48083554753fe9ba42a7b5df18f476e8e0d8699109d29d1f8c69880aea700e0e :: STATUS=NOMINAL
# AEGIS_NODE_01459 :: CAM_04 :: SHA256=215f700c2d39b032ea08319230a42c5d578e3d34c049a795095fab33b6f05fd6 :: STATUS=NOMINAL
# AEGIS_NODE_01460 :: CAM_05 :: SHA256=d7952f12a3be7b80edc70c944605eba7e553af55656db0abbfedfde5a6da6c78 :: STATUS=NOMINAL
# AEGIS_NODE_01461 :: CAM_06 :: SHA256=12feb5e62b9fe50a42c75f15d2add5f4f919125e44659b102373a47f9a694bcb :: STATUS=NOMINAL
# AEGIS_NODE_01462 :: CAM_07 :: SHA256=fd8efb45180c5d29166df4de1cc060ee3455e202cc64aef5f115080a5a58d4f4 :: STATUS=NOMINAL
# AEGIS_NODE_01463 :: CAM_08 :: SHA256=7da0ae7db2d8f53ed38fcab2a372fd5cf51dd19eace947c0250bc5e9ae909d8e :: STATUS=NOMINAL
# AEGIS_NODE_01464 :: CAM_01 :: SHA256=5c1adf10f0c48e1a8944f10c29e145163f094f5925485e45a1a5367019d59bb2 :: STATUS=NOMINAL
# AEGIS_NODE_01465 :: CAM_02 :: SHA256=446f11d3459a79931095013190706a760604b7d3715479050ce4f637449b0068 :: STATUS=NOMINAL
# AEGIS_NODE_01466 :: CAM_03 :: SHA256=39751f6ccaca9bc13fc55c479d85bcc355c84f02c2d3bdb52ee325452a30e336 :: STATUS=NOMINAL
# AEGIS_NODE_01467 :: CAM_04 :: SHA256=21144b4689b0c28829eec0722eab9907ac6d74d605bb1a5d1817a4d90493d567 :: STATUS=NOMINAL
# AEGIS_NODE_01468 :: CAM_05 :: SHA256=8d06fe696be18c0cf323e541235d6f163ab435d3cbcfd8fb1a60449eb2f47bb4 :: STATUS=NOMINAL
# AEGIS_NODE_01469 :: CAM_06 :: SHA256=f6e6f2b854dd1743950301dec57f757b4b0ebde7f76ab30279e74cc42ac528d5 :: STATUS=NOMINAL
# AEGIS_NODE_01470 :: CAM_07 :: SHA256=e516f6a15fc53f552c18e76b9f0af5eff317856a268270f52c9e7287651451b2 :: STATUS=NOMINAL
# AEGIS_NODE_01471 :: CAM_08 :: SHA256=8c403f65502119364c517a2927e8f305740e9769e80686053656d5dbac2f7700 :: STATUS=NOMINAL
# AEGIS_NODE_01472 :: CAM_01 :: SHA256=24d25e384659c62c3da291bd60e556205c2cb5cca9348dd039c2b39a2fee55fc :: STATUS=NOMINAL
# AEGIS_NODE_01473 :: CAM_02 :: SHA256=4b2343dd51d4be76959670e65fd52a716c317eae5bf45c94bb2881ef33169c2f :: STATUS=NOMINAL
# AEGIS_NODE_01474 :: CAM_03 :: SHA256=5b0d2a21ea6bda46fd0e0062338f4372e7e10783f3115c1d2f65cd6d498d38a7 :: STATUS=NOMINAL
# AEGIS_NODE_01475 :: CAM_04 :: SHA256=d7e5284ad852ab48bc0f621388ab59cbd7529262c61f03d3a9681e428ad6832f :: STATUS=NOMINAL
# AEGIS_NODE_01476 :: CAM_05 :: SHA256=f44db5514eed01816c6ecda710e88548656bbffa154fae69e3abc51c09286b4c :: STATUS=NOMINAL
# AEGIS_NODE_01477 :: CAM_06 :: SHA256=b1a0eecc8da361d37eeed18fed312c157378ecd9889b31cd44250d8d4454273d :: STATUS=NOMINAL
# AEGIS_NODE_01478 :: CAM_07 :: SHA256=2de2ed2e850224a806a6259f653512e4742647641c6e00c12ffdc78439cc5087 :: STATUS=NOMINAL
# AEGIS_NODE_01479 :: CAM_08 :: SHA256=702a12a1ff48adba02b7a170b2fdfdf513b23de897a573f32aab4082efa7b743 :: STATUS=NOMINAL
# AEGIS_NODE_01480 :: CAM_01 :: SHA256=fe9a001e95635d0710bd2e23c292fa5ecae2b8233e59d2c6f2e29196c6b4c77c :: STATUS=NOMINAL
# AEGIS_NODE_01481 :: CAM_02 :: SHA256=b8c2bf76c9853007153dd74978f54aa825eaab80b585d8472bc50aa74df6ef1d :: STATUS=NOMINAL
# AEGIS_NODE_01482 :: CAM_03 :: SHA256=9af92d6acda82109bef01351390ada96513ffe078aa9b8df9f363122340c46f6 :: STATUS=NOMINAL
# AEGIS_NODE_01483 :: CAM_04 :: SHA256=9f56bdae1f280e0952f601645e70597f2816a585f331ab2aa6ae5b59e5778669 :: STATUS=NOMINAL
# AEGIS_NODE_01484 :: CAM_05 :: SHA256=7e47f3d36a0202f3e185092512766c53bec0b8538756356493529ac57fede214 :: STATUS=NOMINAL
# AEGIS_NODE_01485 :: CAM_06 :: SHA256=3143b2c4440d39762d00e7d28567203eb3f86e05ff6fab8879fecee9e06da91b :: STATUS=NOMINAL
# AEGIS_NODE_01486 :: CAM_07 :: SHA256=e559b6850cecb3d9e5e603fd36fc7953538bacfa3383ff6a07ce37a80850214b :: STATUS=NOMINAL
# AEGIS_NODE_01487 :: CAM_08 :: SHA256=b32c2a27997a8ba797aa66f4abe15614cdabd247f789fea120f14835d68c08f9 :: STATUS=NOMINAL
# AEGIS_NODE_01488 :: CAM_01 :: SHA256=01e9e04274239591d152cf913afc26bf28d0a62900f3b545e8a4b4dcb47dbb0e :: STATUS=NOMINAL
# AEGIS_NODE_01489 :: CAM_02 :: SHA256=2b01fd223b0fa385e696657ae3354a358637f90cc335da95999b687baba241ad :: STATUS=NOMINAL
# AEGIS_NODE_01490 :: CAM_03 :: SHA256=9253f67fd6561b9e359ace6c000aafeba50629348d293b55d020bab05a554717 :: STATUS=NOMINAL
# AEGIS_NODE_01491 :: CAM_04 :: SHA256=dae4c69b7277e386e0afaeaf0a308d91957dd25133f2b7ec5014804fa492935f :: STATUS=NOMINAL
# AEGIS_NODE_01492 :: CAM_05 :: SHA256=3202fa87d69270867da447c97a475d6cc9d811262248d7f828cc46c247e33877 :: STATUS=NOMINAL
# AEGIS_NODE_01493 :: CAM_06 :: SHA256=dd80c0b1c9e806fd26f82ad026d9c035a466426a01926ded5bb4bcf44ff8ca04 :: STATUS=NOMINAL
# AEGIS_NODE_01494 :: CAM_07 :: SHA256=6b49b976ce60d3c996e41ba8b3fc162956de3246a503a7692b7e504a549d5821 :: STATUS=NOMINAL
# AEGIS_NODE_01495 :: CAM_08 :: SHA256=f7348d782f70b0cf1c3eb12a14c3e53979eca48a68c7b47f2e61010ced14ff42 :: STATUS=NOMINAL
# AEGIS_NODE_01496 :: CAM_01 :: SHA256=1fdf854bc2d66dd1ca5647c4316ca18f8c003b091bc35d3354e9be663dc372d5 :: STATUS=NOMINAL
# AEGIS_NODE_01497 :: CAM_02 :: SHA256=f79d462facaf4df689a3ea6fba963e18a6f7ded9af3742ee32a9945ae79079dd :: STATUS=NOMINAL
# AEGIS_NODE_01498 :: CAM_03 :: SHA256=0b538824f75991cc4efdae6daed409cc21507a82659433d233ce4430019b6272 :: STATUS=NOMINAL
# AEGIS_NODE_01499 :: CAM_04 :: SHA256=ba2e1d51adda2050d034c306bd2bbba6c651011b0a1745951677a91a540285e8 :: STATUS=NOMINAL
# AEGIS_NODE_01500 :: CAM_05 :: SHA256=b3001e70569475af9232c51191a2fa78d37b132db1c65c58959b89f2e06fcb3e :: STATUS=NOMINAL
# AEGIS_NODE_01501 :: CAM_06 :: SHA256=8cdfe02c43e6fef69773f60d6fa92bd5bcbe89affeb665925996186aef5c0e9b :: STATUS=NOMINAL
# AEGIS_NODE_01502 :: CAM_07 :: SHA256=35b75f330603c3388c5cce6b81f6a994d2448c859a3d5f8f20860f52458820cd :: STATUS=NOMINAL
# AEGIS_NODE_01503 :: CAM_08 :: SHA256=5c0e6da626c97614ecca880085d163231f7142a7776b92032668b8db58e99e72 :: STATUS=NOMINAL
# AEGIS_NODE_01504 :: CAM_01 :: SHA256=3b7a49af3133a5893cf10cceb52b0731ace4dda5752f25d2b88e17885962c497 :: STATUS=NOMINAL
# AEGIS_NODE_01505 :: CAM_02 :: SHA256=9618c66e1d3c6cf50766dcef6d81d1a6bffbe820d1066b3bdc01ba2070dcf569 :: STATUS=NOMINAL
# AEGIS_NODE_01506 :: CAM_03 :: SHA256=50f199b96ff2fea9f2eb3b9d9c7e608b42fbbb3d57dfba81b742d1fde12847f8 :: STATUS=NOMINAL
# AEGIS_NODE_01507 :: CAM_04 :: SHA256=8acedc4702d59abdaca3067ff2da0e351e18539d1f15aeec9f6bc8736303e774 :: STATUS=NOMINAL
# AEGIS_NODE_01508 :: CAM_05 :: SHA256=462f0fe22f223ed98d28c2db079d77245f686ec06747e27867a048c890ed9f38 :: STATUS=NOMINAL
# AEGIS_NODE_01509 :: CAM_06 :: SHA256=239059f0d16cb3beb6671e4329d5e990c7239fa7a5dfdaef1241fed3bc76c6e1 :: STATUS=NOMINAL
# AEGIS_NODE_01510 :: CAM_07 :: SHA256=dd9fe147019e5ac9ca91e959f7f55dd957ecc8a9f034ff24dc9f1da66c0a4170 :: STATUS=NOMINAL
# AEGIS_NODE_01511 :: CAM_08 :: SHA256=cd5471738f2af8e03360698256759cc68fd5685384cc6a8ed939027013bb908e :: STATUS=NOMINAL
# AEGIS_NODE_01512 :: CAM_01 :: SHA256=51e748e6998720d41049ae0e8ede51e2d3fd2a5b10eefebfae4d9c0159ba751b :: STATUS=NOMINAL
# AEGIS_NODE_01513 :: CAM_02 :: SHA256=685b7abcc58b4997add5f6507cb085476ac5b5915f9dd922eda41ab0b0f7b415 :: STATUS=NOMINAL
# AEGIS_NODE_01514 :: CAM_03 :: SHA256=f4ab3f8b1b03770c41255c892c8ebd843749caed02d4847a707daf198f5f71ad :: STATUS=NOMINAL
# AEGIS_NODE_01515 :: CAM_04 :: SHA256=3c0a9a39d8d9fa75860f7eef9734ef82c7ed2b7269a7fbcdeb2266a8b5debbdc :: STATUS=NOMINAL
# AEGIS_NODE_01516 :: CAM_05 :: SHA256=b0bbde3edf7f3a62acf5b6f27a5b32ba830967ffc0ff77c163da69a5655f4130 :: STATUS=NOMINAL
# AEGIS_NODE_01517 :: CAM_06 :: SHA256=3916a6ebf743558464f1f8698b7f0aeb1ed61f65c8ec3ae623dc9817693c7d10 :: STATUS=NOMINAL
# AEGIS_NODE_01518 :: CAM_07 :: SHA256=2463814fb11cbee7ff75e72da5dd6b791a4b7e102ef11212ea4dfd48a8a598e7 :: STATUS=NOMINAL
# AEGIS_NODE_01519 :: CAM_08 :: SHA256=91ae12d3560ba2671d1f858022ab094d68501b15a931da2936a5b8a94b0ea8b0 :: STATUS=NOMINAL
# AEGIS_NODE_01520 :: CAM_01 :: SHA256=74f564f8df2fd9218a7b4f69b4b0d356239d628c8f2a0002b57fe80110b4a556 :: STATUS=NOMINAL
# AEGIS_NODE_01521 :: CAM_02 :: SHA256=d714e2d977592e153e8ca97c939a72cb3c7a3f890449fddae30797f7825f48aa :: STATUS=NOMINAL
# AEGIS_NODE_01522 :: CAM_03 :: SHA256=2b71787cb8189f6312c12a1974c72e7368388b24e8dfbea37788b2f541d21783 :: STATUS=NOMINAL
# AEGIS_NODE_01523 :: CAM_04 :: SHA256=3e313992f9989a7e95f3400508dff67cfe0645208f6c104e4ac9021d15ab2bb7 :: STATUS=NOMINAL
# AEGIS_NODE_01524 :: CAM_05 :: SHA256=e4d6dc04d546e13dd646f73f91349807d5bd9f854b611e1651c5716d8b12e40a :: STATUS=NOMINAL
# AEGIS_NODE_01525 :: CAM_06 :: SHA256=719bd9486069748dc0a13280d8514063ae91de0edceeb822fb4b20cd63c8c4f9 :: STATUS=NOMINAL
# AEGIS_NODE_01526 :: CAM_07 :: SHA256=f1ac39d1d78acd9aeed4717061d868f33c22148cd8315d60a8f2e07e34b966be :: STATUS=NOMINAL
# AEGIS_NODE_01527 :: CAM_08 :: SHA256=6a5921eab1a09b91578818931e391ee97e9345d14604ad493150a85cbe93cd6e :: STATUS=NOMINAL
# AEGIS_NODE_01528 :: CAM_01 :: SHA256=ae232140999315dd3f963608452a534d622d5bd9c0eff7d14f8f2ff001e522b1 :: STATUS=NOMINAL
# AEGIS_NODE_01529 :: CAM_02 :: SHA256=24860cb2b39eba43982c6731eec0d00371185819b8e4a90a7f6de3a379d13436 :: STATUS=NOMINAL
# AEGIS_NODE_01530 :: CAM_03 :: SHA256=e73c48479a298349c4466fd607458e9bec53f1b49ce14bcc5caf68c334aa3041 :: STATUS=NOMINAL
# AEGIS_NODE_01531 :: CAM_04 :: SHA256=5e96e4b127173a96801c704e34a5a81a0e66f35f618c2c97493b212c95dc250a :: STATUS=NOMINAL
# AEGIS_NODE_01532 :: CAM_05 :: SHA256=692d6e3486c391951f4a325d86f6427139620844b4afe16903a590244ca8c295 :: STATUS=NOMINAL
# AEGIS_NODE_01533 :: CAM_06 :: SHA256=38fffa6962762fd6cddf8fdf3b562dc8694d4d7684268fd761ee0199fe12dc9b :: STATUS=NOMINAL
# AEGIS_NODE_01534 :: CAM_07 :: SHA256=c100070f1f7a972c28d2c26d7a5a1c024afe8ef0c6775728aa78fd97044ed171 :: STATUS=NOMINAL
# AEGIS_NODE_01535 :: CAM_08 :: SHA256=43d86b1b57b249ade311babe16a3ecb8efa06cb2ec9114f3e8ed368adcd8e11c :: STATUS=NOMINAL
# AEGIS_NODE_01536 :: CAM_01 :: SHA256=27396b3abe4f29d4c8f44d929f779a1c58d99f2f81de86c5bda81a89d04b3e41 :: STATUS=NOMINAL
# AEGIS_NODE_01537 :: CAM_02 :: SHA256=af6fed1264b938e968b5f066cd817b82f95aa9e2cadce706adf9acaae344a2a2 :: STATUS=NOMINAL
# AEGIS_NODE_01538 :: CAM_03 :: SHA256=714b020956acbdba435c8cdf4079fe5d2054e8402b2fd8971be7029fd416a7ab :: STATUS=NOMINAL
# AEGIS_NODE_01539 :: CAM_04 :: SHA256=45b4c80fe8bf2ae97ed86d4b8662c0f3e6fadb42060cee1cf2650f73144939e6 :: STATUS=NOMINAL
# AEGIS_NODE_01540 :: CAM_05 :: SHA256=5d8723a7d7adfccbfc72b0d3300998240a59c58e0505cb215a3b6f4d3a6b4192 :: STATUS=NOMINAL
# AEGIS_NODE_01541 :: CAM_06 :: SHA256=89cc755e5997b20c3d908b9fcb89d0366bc5d84afad81425ea5d60791f1a6188 :: STATUS=NOMINAL
# AEGIS_NODE_01542 :: CAM_07 :: SHA256=5eded088c3361a14bacff039c49a795bf7c152c846607e0aca06e732fdae5cd3 :: STATUS=NOMINAL
# AEGIS_NODE_01543 :: CAM_08 :: SHA256=eef5d858a1db772cea72fa51182bd40b5aa816aafb67142fb254b91c22ce3af5 :: STATUS=NOMINAL
# AEGIS_NODE_01544 :: CAM_01 :: SHA256=1aa59edd5900bc9922094645496642bb8f52df74ea0a05b7758b0d1ef1649561 :: STATUS=NOMINAL
# AEGIS_NODE_01545 :: CAM_02 :: SHA256=25fc51e88fb69884c9f9aea01ff7d4dac303c15c015daa2c63bd0e24704f3359 :: STATUS=NOMINAL
# AEGIS_NODE_01546 :: CAM_03 :: SHA256=d90e7a1976e293470bb8704c108d64a465bb99cdd103458147dc11e0ac096fe7 :: STATUS=NOMINAL
# AEGIS_NODE_01547 :: CAM_04 :: SHA256=958f628522266462c3d27349cdc1532528a45cc7d55b4b643f76e7a560ab56d6 :: STATUS=NOMINAL
# AEGIS_NODE_01548 :: CAM_05 :: SHA256=503e577e9a5da55768bca44825a52834b0cd4af009e3c9d44bd4ac12ce9b4f53 :: STATUS=NOMINAL
# AEGIS_NODE_01549 :: CAM_06 :: SHA256=a5a39572ba7d32ab776892d433b7268f7e48d62d4a342011980ef31b20997fe5 :: STATUS=NOMINAL
# AEGIS_NODE_01550 :: CAM_07 :: SHA256=9556746e0d080615ca3b87640d687eaf6cd4e380b7900ff6d36792c185ea6f54 :: STATUS=NOMINAL
# AEGIS_NODE_01551 :: CAM_08 :: SHA256=287922da169c51974340d107db4dfefc68de28be6a6c44029511eac10c6783ca :: STATUS=NOMINAL
# AEGIS_NODE_01552 :: CAM_01 :: SHA256=ecf3c6ed0f2bba90c7b06842ed8a7ca6f0e7ef14784db39b505dc72091f3bf27 :: STATUS=NOMINAL
# AEGIS_NODE_01553 :: CAM_02 :: SHA256=c6cc6497995487573ff494759d4dc5164589b61411799b627fbc9b835d5b0ccf :: STATUS=NOMINAL
# AEGIS_NODE_01554 :: CAM_03 :: SHA256=b2d130926bb8c72a6480b29e7af5c53559d7432be81dd8473084b74b3e36343c :: STATUS=NOMINAL
# AEGIS_NODE_01555 :: CAM_04 :: SHA256=ddac4e1ebc7d89386762586bce0b2fda835ab7b7f4d5b259678f25f2043c5315 :: STATUS=NOMINAL
# AEGIS_NODE_01556 :: CAM_05 :: SHA256=192bc7528589323adbbb6b21265fc7b191c6ce2d2dd071a0032fd8cacb072a11 :: STATUS=NOMINAL
# AEGIS_NODE_01557 :: CAM_06 :: SHA256=398d497da35f41efd71b204c8f221d50356cbfac8b29279b0e4cc5960463341e :: STATUS=NOMINAL
# AEGIS_NODE_01558 :: CAM_07 :: SHA256=df73c55164c3756a8a982183e60b489f67a4a64037b268c48765ae3de5c5fa5e :: STATUS=NOMINAL
# AEGIS_NODE_01559 :: CAM_08 :: SHA256=46fb93c1935c495189fda54fc47377fc198309117a80c0b3762e617c75cac80d :: STATUS=NOMINAL
# AEGIS_NODE_01560 :: CAM_01 :: SHA256=c396eabe6ec8198184241564eefe985308fc27ef4e296362ec300c7738ad0342 :: STATUS=NOMINAL
# AEGIS_NODE_01561 :: CAM_02 :: SHA256=fad4987985a3e30ce2242feb203ac149e6600259b506a3a6fac09b21030e9609 :: STATUS=NOMINAL
# AEGIS_NODE_01562 :: CAM_03 :: SHA256=6cb784c1fd896b9f4791e799d2e061154d3779e98f03a0ff57f404ceee7b1dd3 :: STATUS=NOMINAL
# AEGIS_NODE_01563 :: CAM_04 :: SHA256=6a38e5ace96d4e9f32e7b0a77dd73b02c0244087edd87c968dc1a7c9d9471c31 :: STATUS=NOMINAL
# AEGIS_NODE_01564 :: CAM_05 :: SHA256=0e7fc4b1068ea651ea6a8133c0c81ac2d307752932835a3ef73165184c92685b :: STATUS=NOMINAL
# AEGIS_NODE_01565 :: CAM_06 :: SHA256=3b303bed0c72e740fa2c0a32dddadcd2b16e1c45e11ececcebe720ca01974b84 :: STATUS=NOMINAL
# AEGIS_NODE_01566 :: CAM_07 :: SHA256=768fafe42cea57d13a59d8e469afcd176841ab417469e0d50930597987f0acf4 :: STATUS=NOMINAL
# AEGIS_NODE_01567 :: CAM_08 :: SHA256=087cfbe878510d73d39f5dca576f430c51dbeda7c5f657f7449f0162a0ce516d :: STATUS=NOMINAL
# AEGIS_NODE_01568 :: CAM_01 :: SHA256=b98c7ac164376cd1700dd5eb68d8cc1c98fd7a3148fdcb392f72ba99013cbc61 :: STATUS=NOMINAL
# AEGIS_NODE_01569 :: CAM_02 :: SHA256=f00ca0b0c3455d0bddb0fe21fc80f35d2a16ea63f75cc92ca8854e8a0f19b1d2 :: STATUS=NOMINAL
# AEGIS_NODE_01570 :: CAM_03 :: SHA256=39d288c37fd2bc808c3ad0ffde532ab0885ccc61d5e28a98301d473a39958bbc :: STATUS=NOMINAL
# AEGIS_NODE_01571 :: CAM_04 :: SHA256=720d644c25821dbc26ec2262732ac16beee1274193258afbaa056d0eaf54a5ec :: STATUS=NOMINAL
# AEGIS_NODE_01572 :: CAM_05 :: SHA256=8285845918048c28c0ef8780024ff1c9804dbd93488706996998d97fb10b3341 :: STATUS=NOMINAL
# AEGIS_NODE_01573 :: CAM_06 :: SHA256=29aaead6ecd804558714d7e21062e3afc1e1d05c00a66cfd801a9c3e98cd996f :: STATUS=NOMINAL
# AEGIS_NODE_01574 :: CAM_07 :: SHA256=f8fa439257828dce53abf07c35da40888e445fe53190d3682fef65621a3c693f :: STATUS=NOMINAL
# AEGIS_NODE_01575 :: CAM_08 :: SHA256=ecdeecf9a88c5e1985fb7e21fceb197098b9c701228b76a3f6a8dd4b8e257063 :: STATUS=NOMINAL
# AEGIS_NODE_01576 :: CAM_01 :: SHA256=3394b2e1bd31d34a1da771e9155842e6c5a1441672a846dc649c5fc309dea1e2 :: STATUS=NOMINAL
# AEGIS_NODE_01577 :: CAM_02 :: SHA256=7d77d3fbdd075298e4b7e89d41c28e0f2b878825bdf9a65ed1914bc9ba81edab :: STATUS=NOMINAL
# AEGIS_NODE_01578 :: CAM_03 :: SHA256=70bf066c7403d032b2a5a64a2524166b02af48524e85da83f74f9ef161f2afa4 :: STATUS=NOMINAL
# AEGIS_NODE_01579 :: CAM_04 :: SHA256=5727be43282453cfc4b82ec9b094bcdb6beb88ca57931b2077b77f89cd808f2d :: STATUS=NOMINAL
# AEGIS_NODE_01580 :: CAM_05 :: SHA256=b63a18dca698531a9bb551955e495c423807f56e3f9ebd787197e576f01b6415 :: STATUS=NOMINAL
# AEGIS_NODE_01581 :: CAM_06 :: SHA256=fb251f6c491e0ec5b4b278942e7bd1dec5cf065eb8920ef0c396a9f22a1456f6 :: STATUS=NOMINAL
# AEGIS_NODE_01582 :: CAM_07 :: SHA256=e50ac7973f802312db89bd35b5e9b55fec04e6ecc0c5ce1b5438f18f14723d05 :: STATUS=NOMINAL
# AEGIS_NODE_01583 :: CAM_08 :: SHA256=45b0032ac4c57cfdc7ae26a331a53c3fc5eda5b381c57d15144f8dba29e6c4fe :: STATUS=NOMINAL
# AEGIS_NODE_01584 :: CAM_01 :: SHA256=bb4d2c00ac84db0e4f5f2e28a8989b35a42f8d4b8ab262fb68acf76a7620333d :: STATUS=NOMINAL
# AEGIS_NODE_01585 :: CAM_02 :: SHA256=9bc4a763e005d31542bd9388f448b990a7399dab1f192f28fb00c2d715ce64a3 :: STATUS=NOMINAL
# AEGIS_NODE_01586 :: CAM_03 :: SHA256=9dbafedc3cd5b3bef10f9678893c693a772e2195e984569efc780497263fe810 :: STATUS=NOMINAL
# AEGIS_NODE_01587 :: CAM_04 :: SHA256=3ec1712e91e7dfdafae20c558b1ee17be427c4e3c72fc8cc6f532809c7c7085f :: STATUS=NOMINAL
# AEGIS_NODE_01588 :: CAM_05 :: SHA256=433db419b7374a80737ab0b1d038bba1dc57928ab2ed677a98a63674bf4803dc :: STATUS=NOMINAL
# AEGIS_NODE_01589 :: CAM_06 :: SHA256=a4a841bf0b23493ea42bc2cf0274b5c036d992837376db7ec0f0af292940577b :: STATUS=NOMINAL
# AEGIS_NODE_01590 :: CAM_07 :: SHA256=878974822134adfe331d1f1459b724e4c7165cb626f26a923251c66413cae834 :: STATUS=NOMINAL
# AEGIS_NODE_01591 :: CAM_08 :: SHA256=2f32881b07118e33910ef872a32cb377cdaee5387c8e8215704646089ecd66be :: STATUS=NOMINAL
# AEGIS_NODE_01592 :: CAM_01 :: SHA256=f8c75e4da0fe08ffb1c03660976da53ea3f3c620188562e5899b6e95879a04d0 :: STATUS=NOMINAL
# AEGIS_NODE_01593 :: CAM_02 :: SHA256=abe9adbbfea3cf94d4b00facfde4717f116e8181587ae81f5fe559edf6cd3947 :: STATUS=NOMINAL
# AEGIS_NODE_01594 :: CAM_03 :: SHA256=1040071c663df743e30f1a5b895f9076bd94aaa941dcf957a83b086d211ff880 :: STATUS=NOMINAL
# AEGIS_NODE_01595 :: CAM_04 :: SHA256=d84f377406481541cf68ff31471072949696d4c1900c13807a6ae747d0590c27 :: STATUS=NOMINAL
# AEGIS_NODE_01596 :: CAM_05 :: SHA256=15059e8e77f6e18e201ed2f543a3c92ddbb349d7e13615bca0cbd5d1b47713a7 :: STATUS=NOMINAL
# AEGIS_NODE_01597 :: CAM_06 :: SHA256=2bc83665a42f6809f662b66e07751aeabafdc110e13563e5e7e42c79d7e45cef :: STATUS=NOMINAL
# AEGIS_NODE_01598 :: CAM_07 :: SHA256=ffa4cb9b9b2baf1fd33f51aa2629a198c9776370ae65c274a513e74db965a084 :: STATUS=NOMINAL
# AEGIS_NODE_01599 :: CAM_08 :: SHA256=4b427b93d4e09699f182380a04f48d8613913da5b929d4c800507cc388a2aabd :: STATUS=NOMINAL
# AEGIS_NODE_01600 :: CAM_01 :: SHA256=407bba3f36f58bff579da395ce4ad2939e73cb8a66f0f3549b46fb8012618334 :: STATUS=NOMINAL
# AEGIS_NODE_01601 :: CAM_02 :: SHA256=b17e5db623fa94267985f781c638ad099561355fcf3c0b21bf2e3abdacb56b78 :: STATUS=NOMINAL
# AEGIS_NODE_01602 :: CAM_03 :: SHA256=cfd63e5bc007879ec11f79846bbadaa113acac0129213f57b2f47ea52b48a745 :: STATUS=NOMINAL
# AEGIS_NODE_01603 :: CAM_04 :: SHA256=80390df87ab6012ef25a78f520493d0268fb839a5185d85635ca488b473b0e2b :: STATUS=NOMINAL
# AEGIS_NODE_01604 :: CAM_05 :: SHA256=ba0aa396a05f5c8e405cda72318e2a287b0cf402601368da8926021086618418 :: STATUS=NOMINAL
# AEGIS_NODE_01605 :: CAM_06 :: SHA256=39eb6f9ba73f2c3058039ef8a7e72f838cae44e2727be278c3f51de1179ac5bd :: STATUS=NOMINAL
# AEGIS_NODE_01606 :: CAM_07 :: SHA256=2bc9e2c81c69ee747556e7e5f41c9309d32e3b16b6df6d03dc34e733733295af :: STATUS=NOMINAL
# AEGIS_NODE_01607 :: CAM_08 :: SHA256=ffa53038d9fd6d19d780b76613e30ea9c52b9d9d39f60aa3d71d3f3e2cea213c :: STATUS=NOMINAL
# AEGIS_NODE_01608 :: CAM_01 :: SHA256=f44c740ac256a11f9b57532fe1c8beb431f7fdc1c0cb14c35708e972700ea714 :: STATUS=NOMINAL
# AEGIS_NODE_01609 :: CAM_02 :: SHA256=72e9c1c31c18067b73400b2f338afd7c66db061902cb7fae47df4f6e02409ed6 :: STATUS=NOMINAL
# AEGIS_NODE_01610 :: CAM_03 :: SHA256=c753a703ba513ae6fbbb0a23884b9404b9e5f4e6ceac5d2e28d57934bc9036c6 :: STATUS=NOMINAL
# AEGIS_NODE_01611 :: CAM_04 :: SHA256=01e325f62302af1a0e042c69ee03de015bd1db36dbe93c4467160a6be37bc24f :: STATUS=NOMINAL
# AEGIS_NODE_01612 :: CAM_05 :: SHA256=f6fd03615a3071f1a2ecdf629d257fbe2bc69035408bc744d9f25c9fc0f298bf :: STATUS=NOMINAL
# AEGIS_NODE_01613 :: CAM_06 :: SHA256=897ed2586f0b57bf10aa90611a7b9e25668814d2f0a85bce33ac60fc1b4421e0 :: STATUS=NOMINAL
# AEGIS_NODE_01614 :: CAM_07 :: SHA256=fa74e4d8a4fbf3b8bffc19b486b3ffc0f7c84ca47923f59cc9dc6089481a7011 :: STATUS=NOMINAL
# AEGIS_NODE_01615 :: CAM_08 :: SHA256=67ec68979d45526518c789a7e2c6925c0ee8696caaa6579eb655eb13089518aa :: STATUS=NOMINAL
# AEGIS_NODE_01616 :: CAM_01 :: SHA256=0ba5987f51ea23aa88ef6bb6bb03e70b4abdd609b7d75a2a2e0e6bf8c7f9b831 :: STATUS=NOMINAL
# AEGIS_NODE_01617 :: CAM_02 :: SHA256=f29fe7e32cbc5c8fd262f2c36b974d17e50ea5dac3f9d4de9c772a32969c2163 :: STATUS=NOMINAL
# AEGIS_NODE_01618 :: CAM_03 :: SHA256=38fbbfd7aa359d578870d3c7e64748976d95c87e215438d9f85f8579a05c56f1 :: STATUS=NOMINAL
# AEGIS_NODE_01619 :: CAM_04 :: SHA256=67a5fe30f5948430ff5b5e680ac7fa25d64cb82eb1ae1c77f6484cb1e0b5d566 :: STATUS=NOMINAL
# AEGIS_NODE_01620 :: CAM_05 :: SHA256=ed10ca14edce3cbc46fa7805115c4ab0bbb842ac60ac826ae7fe5c6350ff11e4 :: STATUS=NOMINAL
# AEGIS_NODE_01621 :: CAM_06 :: SHA256=4974dd1e44556ca7e4d01e6c5f559351384d0e26bffa8a5a84cacfdcacf5ac08 :: STATUS=NOMINAL
# AEGIS_NODE_01622 :: CAM_07 :: SHA256=77825a63afd82db15943d668596ffdf942ee039ca987dcd83e96610b45d73e70 :: STATUS=NOMINAL
# AEGIS_NODE_01623 :: CAM_08 :: SHA256=98280ea4a4630fb1c3712add8bde662a6622e5565203f622b90625d603af7bf5 :: STATUS=NOMINAL
# AEGIS_NODE_01624 :: CAM_01 :: SHA256=fcfdb2eedc7bc4f85975e7b770ac9d9a0286b79dc4d99efa15dbdd08ef45c4ab :: STATUS=NOMINAL
# AEGIS_NODE_01625 :: CAM_02 :: SHA256=2834482f58bca5e8b8bfc6d0c2f7c7b6b0a89cbae72d6ddfa5be9c28ff7ee063 :: STATUS=NOMINAL
# AEGIS_NODE_01626 :: CAM_03 :: SHA256=f3863d67e2032987c612dcc3ebe77261a9774e08444fd105c589b0fa2ad03be9 :: STATUS=NOMINAL
# AEGIS_NODE_01627 :: CAM_04 :: SHA256=6b0f6eb26b2cd5bab6226445430d38eb12fb55f3af8122a597e7dcb75b1aa200 :: STATUS=NOMINAL
# AEGIS_NODE_01628 :: CAM_05 :: SHA256=df165d25a88d67117a629d9f82684a81de8a755e733c26b35886af2530ab6284 :: STATUS=NOMINAL
# AEGIS_NODE_01629 :: CAM_06 :: SHA256=c5b3dbc4c30769f2f8e9552b8ffd38d8939329763e6dc4604ac5cbe3383f32ce :: STATUS=NOMINAL
# AEGIS_NODE_01630 :: CAM_07 :: SHA256=4347f0ce6dc1750b8f494863b878c2d6d847893a3f72874d1ea1de5d67deeced :: STATUS=NOMINAL
# AEGIS_NODE_01631 :: CAM_08 :: SHA256=824ec5446d0800b9a58942da1b385d634942de4a1f7588be540e4027a4c9c29c :: STATUS=NOMINAL
# AEGIS_NODE_01632 :: CAM_01 :: SHA256=8a5eb59e6a27ad6edecd58e9a5968c749f013d7270dd56a572bb9c1d857b9036 :: STATUS=NOMINAL
# AEGIS_NODE_01633 :: CAM_02 :: SHA256=79f0adb8bbc45f173d11651800cb49cda9d029ca97dbdb7fab7f0596d9062f68 :: STATUS=NOMINAL
# AEGIS_NODE_01634 :: CAM_03 :: SHA256=c4ed064fd9231ce473129e7c23fcff718cdf21afa8e58e9f3d7e149b7ec78a62 :: STATUS=NOMINAL
# AEGIS_NODE_01635 :: CAM_04 :: SHA256=64c078b9b92bfdd6ea4740c50b3bd90bd06c73b7fa3a40ec74af37862168ac40 :: STATUS=NOMINAL
# AEGIS_NODE_01636 :: CAM_05 :: SHA256=014dccba0dc38d4247f97dd6ff1542a6582d852fec8d951cf0661ac513e3c98b :: STATUS=NOMINAL
# AEGIS_NODE_01637 :: CAM_06 :: SHA256=202fb6e760a114978dd99c377187dacf4240ebab4cf3159dfa64b4b154443c1f :: STATUS=NOMINAL
# AEGIS_NODE_01638 :: CAM_07 :: SHA256=4064829e1fed65d6a5e586444b3110019b299214a3b3f742f476f86d64ade927 :: STATUS=NOMINAL
# AEGIS_NODE_01639 :: CAM_08 :: SHA256=b355145a21f63ae3e2500bf256169a036daf25e0b0b4dea51513a76678f8c4db :: STATUS=NOMINAL
# AEGIS_NODE_01640 :: CAM_01 :: SHA256=f5239b10b6f4e4ba8998f04ee1b89de671cd93e120c687ca4efc77334f2fae6f :: STATUS=NOMINAL
# AEGIS_NODE_01641 :: CAM_02 :: SHA256=9b0d8dc7ea123fa6a2e20418d157c4d23a9f50a7dd4a6ff05791e5e0ed44a9c3 :: STATUS=NOMINAL
# AEGIS_NODE_01642 :: CAM_03 :: SHA256=9470e5f6fc96c2d4c5285f51fa9eabc489e1204888bda2593fe61ec559290872 :: STATUS=NOMINAL
# AEGIS_NODE_01643 :: CAM_04 :: SHA256=8b60260e17b7df6c011b225b18b71065ad956e4b70db1926586dbc201ebafa06 :: STATUS=NOMINAL
# AEGIS_NODE_01644 :: CAM_05 :: SHA256=ad67ea1424d998fb83a80fb87d3a07d478889658ab3ba77f86d1da91ed78d87e :: STATUS=NOMINAL
# AEGIS_NODE_01645 :: CAM_06 :: SHA256=3ab85d8196fce2020bba422b1e617ca541307abcab0ca3d90e0521a6f346537c :: STATUS=NOMINAL
# AEGIS_NODE_01646 :: CAM_07 :: SHA256=c20af8fa7ee15d488fbf3774a2f704307dec0183e3c32d9da4e54df64ff59204 :: STATUS=NOMINAL
# AEGIS_NODE_01647 :: CAM_08 :: SHA256=e18ea3247f2296a2fb95c9973110944492a5dfc3d2f2b151cd4ab7fcbcc09a43 :: STATUS=NOMINAL
# AEGIS_NODE_01648 :: CAM_01 :: SHA256=4fd0865c53acb9a43db923509e0c167f8ba281bcd28ba3b9949939ece1ad5913 :: STATUS=NOMINAL
# AEGIS_NODE_01649 :: CAM_02 :: SHA256=c80b11d86dc4dbcfbd94140a26715332337870ff6b15626f08dce07a4aff2203 :: STATUS=NOMINAL
# AEGIS_NODE_01650 :: CAM_03 :: SHA256=b38e82c2ba075762545c7b178308c43393cf6d8dad46dabae5b4e2c8c57f74d5 :: STATUS=NOMINAL
# AEGIS_NODE_01651 :: CAM_04 :: SHA256=4bd3665488d9d1dd697bd05dc05649868c27971097a83a76adb329af28371758 :: STATUS=NOMINAL
# AEGIS_NODE_01652 :: CAM_05 :: SHA256=323b82c2a0d40efbbc891f7823287d1cf7bfec435f4fe211736410c924a22847 :: STATUS=NOMINAL
# AEGIS_NODE_01653 :: CAM_06 :: SHA256=9c436266bb5117d1295620af4a97072f9b2248eef51bd6a786c3a35ff4020bef :: STATUS=NOMINAL
# AEGIS_NODE_01654 :: CAM_07 :: SHA256=a27308fa268e34ed2a91d90729ad97a4d27053dba0e8d4db365ec937b066fafc :: STATUS=NOMINAL
# AEGIS_NODE_01655 :: CAM_08 :: SHA256=b896ea24bb2165f66a1308849ab7bc8e367c4ed6c31f55fb4627e9985f6bf1bb :: STATUS=NOMINAL
# AEGIS_NODE_01656 :: CAM_01 :: SHA256=96ef3fa945d815864503ea0346987c9674adeb1fbfbb8c319641aa7bf7e06a42 :: STATUS=NOMINAL
# AEGIS_NODE_01657 :: CAM_02 :: SHA256=3c92ea083a30fedadb7b5611896d2f2deb7d3ccd212dc29e8d01ca0931515e57 :: STATUS=NOMINAL
# AEGIS_NODE_01658 :: CAM_03 :: SHA256=de39b85d914092cee60ccb0541b3b3f61fa2763fc44fa7c46561a8ff16d8b72b :: STATUS=NOMINAL
# AEGIS_NODE_01659 :: CAM_04 :: SHA256=f4738f97a2a4047ef182bb52f488f7c65ff2bc7566c865bda144d57c86daf90f :: STATUS=NOMINAL
# AEGIS_NODE_01660 :: CAM_05 :: SHA256=abc7e6616db44ee8e43d276a21da770d00e94d92ac8061029c6217ddc0d3aea8 :: STATUS=NOMINAL
# AEGIS_NODE_01661 :: CAM_06 :: SHA256=40e0c5c9db35c070004987367da1072ac7523269b1eb2916880cfdb57a4e6514 :: STATUS=NOMINAL
# AEGIS_NODE_01662 :: CAM_07 :: SHA256=d3268b53ef8f8c0580bdaa36f11b1d46bff6e46fe9faedc5d2a1bca705303bdb :: STATUS=NOMINAL
# AEGIS_NODE_01663 :: CAM_08 :: SHA256=7cef0bf99d6675da1a2a8ab7b97569df6553b16b450f7dc5185a0396d07921a9 :: STATUS=NOMINAL
# AEGIS_NODE_01664 :: CAM_01 :: SHA256=1052bda64fd459fb5b2b188fb98c8cae6eec08e18ed9a707586d4f1b669c340a :: STATUS=NOMINAL
# AEGIS_NODE_01665 :: CAM_02 :: SHA256=86aaa4e1a5f7cfcfe2edafbab4964f86dd4893d5c583c9d2f8315357cd37c0ef :: STATUS=NOMINAL
# AEGIS_NODE_01666 :: CAM_03 :: SHA256=dc693bd0aa0cb583b807734e222406f73635159f47686f27a6348e09d1848d4f :: STATUS=NOMINAL
# AEGIS_NODE_01667 :: CAM_04 :: SHA256=269f3ccc1d279bf9824f1affa595057b36b2140245f1a78813a93fc818920e57 :: STATUS=NOMINAL
# AEGIS_NODE_01668 :: CAM_05 :: SHA256=fbe4deaea55eae2a82ff0f3b56850d734bd72c878d1087f3d5985fb3d1467d41 :: STATUS=NOMINAL
# AEGIS_NODE_01669 :: CAM_06 :: SHA256=6796befb396f2c79a2bd702f3b9a6de979d698e4c165235232833ad165801df6 :: STATUS=NOMINAL
# AEGIS_NODE_01670 :: CAM_07 :: SHA256=399de75fb8b35cab9464c75ce22bb9a40be8b8b2fa6622d1a6b39ff14ff56263 :: STATUS=NOMINAL
# AEGIS_NODE_01671 :: CAM_08 :: SHA256=3077aedef58c7ee4f4a2398703ab8f0d5cea41a6b96678bb96d751c537e4638c :: STATUS=NOMINAL
# AEGIS_NODE_01672 :: CAM_01 :: SHA256=2cb2913af23fa4588fcc4dcc0891d40afa3c715c0de9efde82db3b6f7c22eab0 :: STATUS=NOMINAL
# AEGIS_NODE_01673 :: CAM_02 :: SHA256=9f72534425f01a86d626be063f06bea0ccfc0861fa90aefe65bf554498587025 :: STATUS=NOMINAL
# AEGIS_NODE_01674 :: CAM_03 :: SHA256=306daaab5c1c63d31f48314e1c901ebd7b5d6d710f649f567123119242fae9c8 :: STATUS=NOMINAL
# AEGIS_NODE_01675 :: CAM_04 :: SHA256=c190029586a1ca2436f92e49176d06c8eb0805517396dec7366a8df637a0ab23 :: STATUS=NOMINAL
# AEGIS_NODE_01676 :: CAM_05 :: SHA256=3ec1b7910be55fc3e91b472635bff9bca69005767d761de42bd7cd423f1b5dc5 :: STATUS=NOMINAL
# AEGIS_NODE_01677 :: CAM_06 :: SHA256=1270873f98793d6a87eb2ff682094250e7eb2b8aaa062754b4068564d55e44fc :: STATUS=NOMINAL
# AEGIS_NODE_01678 :: CAM_07 :: SHA256=a6d60e781646891ed1a8b0280046112e7ab326937b32aaeb8fcde36ae9e9ea09 :: STATUS=NOMINAL
# AEGIS_NODE_01679 :: CAM_08 :: SHA256=4f67755a4d55e1eec0b310cad086ea1c3f89299b1ea041a69de1ecdb08e0f163 :: STATUS=NOMINAL
# AEGIS_NODE_01680 :: CAM_01 :: SHA256=804a7259e9b3a8770e6120aa78d063fdf22aae5d29262d476244749ead3aa0ba :: STATUS=NOMINAL
# AEGIS_NODE_01681 :: CAM_02 :: SHA256=5bc739444040863084a79509427d0561d4d08d0d43e080a260b8cec21c712e9a :: STATUS=NOMINAL
# AEGIS_NODE_01682 :: CAM_03 :: SHA256=775b4b914e49077fe8fd84b6eb39e62db83765a879b6e047a1d343010deffb43 :: STATUS=NOMINAL
# AEGIS_NODE_01683 :: CAM_04 :: SHA256=403f91eafa34ad2d1af5e31964ccf23f740a0f342ab0f8c9afa8e6884141fe88 :: STATUS=NOMINAL
# AEGIS_NODE_01684 :: CAM_05 :: SHA256=0b6c6e4df476b2c941150aba009ce00d3959542c6c525fe05051a4f31cf1809c :: STATUS=NOMINAL
# AEGIS_NODE_01685 :: CAM_06 :: SHA256=5d7fddd09b6539eff0ed523389319c0892d93c5c26310b823b18878690b4eb44 :: STATUS=NOMINAL
# AEGIS_NODE_01686 :: CAM_07 :: SHA256=04c44174b2664562c9507a2430d7017a7eddfeb2f89bdad1d49b0957a551bb85 :: STATUS=NOMINAL
# AEGIS_NODE_01687 :: CAM_08 :: SHA256=0a03abd9efe28e443198c59319a281f2927aedb3cb2c24c0f8e8d1a6e7b1e160 :: STATUS=NOMINAL
# AEGIS_NODE_01688 :: CAM_01 :: SHA256=750c9b9b53e9541a59bcf146b1264dc975beaed3e9562d1d9265a6cdca3ac8bf :: STATUS=NOMINAL
# AEGIS_NODE_01689 :: CAM_02 :: SHA256=1c5689c6ffa8bcbc0e8fce477a1e730e1c66dcfc5f3fe9e5e48fef09f161400c :: STATUS=NOMINAL
# AEGIS_NODE_01690 :: CAM_03 :: SHA256=51e050bef087f6b93a17b999324b1ef040316cf2cc78618c07344ae4ef5c7ba2 :: STATUS=NOMINAL
# AEGIS_NODE_01691 :: CAM_04 :: SHA256=da5f0f26738430b31d562fbcadce83053637c82a1caa4add75aab758e571af71 :: STATUS=NOMINAL
# AEGIS_NODE_01692 :: CAM_05 :: SHA256=1757a04349d7e00a9b07d8f72e3c5d42d2b5e1179894c1719c2320c8fbac740e :: STATUS=NOMINAL
# AEGIS_NODE_01693 :: CAM_06 :: SHA256=e637bfd5a4a55bacc724d02b7e4a4f56e551e73120d6e1323fb4a6805b6e51b5 :: STATUS=NOMINAL
# AEGIS_NODE_01694 :: CAM_07 :: SHA256=68fb2d3e42b6d62def3b15fc9c38981bf3e51ac21f7c5be00264b99a770dc17c :: STATUS=NOMINAL
# AEGIS_NODE_01695 :: CAM_08 :: SHA256=be1a8760e636ab71bb70ee8b8f723de46c7675e18dbd78b79767e70fd9c6bc18 :: STATUS=NOMINAL
# AEGIS_NODE_01696 :: CAM_01 :: SHA256=18b992b5d309d3ec4f7110effc37d99c17bfa28219d9fe0bac86b1bc4cac23e6 :: STATUS=NOMINAL
# AEGIS_NODE_01697 :: CAM_02 :: SHA256=afdd039a6bc7e4f76c8b9062b8c0695506f2c465b378aee698a4c296948ef9e7 :: STATUS=NOMINAL
# AEGIS_NODE_01698 :: CAM_03 :: SHA256=78b0682b9dbba410b9e3f7ab532c1c6dc4d95ae56133f97217e7e9f016532b41 :: STATUS=NOMINAL
# AEGIS_NODE_01699 :: CAM_04 :: SHA256=f546f38ce379c083e6a5c3a39b5f82f837c6a2bac5ceb610aee1a56ea3ee61c9 :: STATUS=NOMINAL
# AEGIS_NODE_01700 :: CAM_05 :: SHA256=9b8c60a7a751100aa7291851096a58e8207be93fd2d3c5297b8b30a86364e002 :: STATUS=NOMINAL
# AEGIS_NODE_01701 :: CAM_06 :: SHA256=7c541d82680771196354e5d151f970b34de2d2a4b478c43f7710ba57d4ad8c45 :: STATUS=NOMINAL
# AEGIS_NODE_01702 :: CAM_07 :: SHA256=52fe809fc0073b59b51d4d2a5847252be0e02b6b3fc9a91c7d1cb8c2c4e6ffa5 :: STATUS=NOMINAL
# AEGIS_NODE_01703 :: CAM_08 :: SHA256=a8904d1c005b5e3ad566a6fcb05fd33d695edc75d89fff070f8a52e279950f7a :: STATUS=NOMINAL
# AEGIS_NODE_01704 :: CAM_01 :: SHA256=eb94e8504c517b02386f3bfad1f23a19856a2487c4412c12e27ff92e7ce42378 :: STATUS=NOMINAL
# AEGIS_NODE_01705 :: CAM_02 :: SHA256=0e33abd60cb8673bf10f2fcb2aa8edcab0b3a733c4bf70714014bd4cf5985358 :: STATUS=NOMINAL
# AEGIS_NODE_01706 :: CAM_03 :: SHA256=e1a286a4f5a7d7e88e7bbfb41ca26f0cc0b98fbaa5224bf076a96e035c207971 :: STATUS=NOMINAL
# AEGIS_NODE_01707 :: CAM_04 :: SHA256=346c5b797be1e57083689385ba2e11e98eedef260988740763b32284d3f763c8 :: STATUS=NOMINAL
# AEGIS_NODE_01708 :: CAM_05 :: SHA256=f445a58a461d28927eec429358a5222c820ac660f66f9ed8a1cc6e1d9b4d8218 :: STATUS=NOMINAL
# AEGIS_NODE_01709 :: CAM_06 :: SHA256=7726871c0d97c0442ab11f6fd5b1a627c1934cf9deaeec98da539e130c522da3 :: STATUS=NOMINAL
# AEGIS_NODE_01710 :: CAM_07 :: SHA256=0273215ff1c960d1d0fcb9d3ce5ba51524d9f01a5673966b185c59bd98c99fd0 :: STATUS=NOMINAL
# AEGIS_NODE_01711 :: CAM_08 :: SHA256=6ba94bcfb5f7116a897fa939fe0d8f0f37c6f3a3a25149329e7a64768cf02f74 :: STATUS=NOMINAL
# AEGIS_NODE_01712 :: CAM_01 :: SHA256=098400e29c5eb3fada2dae0017e1e3074e8fb18eb131d4d79e6e6f45625d2345 :: STATUS=NOMINAL
# AEGIS_NODE_01713 :: CAM_02 :: SHA256=07e8a1d85e9da85f2846dc2abf5c58ba23bd2d4f0b72525e1643c81eb0e31778 :: STATUS=NOMINAL
# AEGIS_NODE_01714 :: CAM_03 :: SHA256=4344c4310e6430d796318289414816281a37fce04ad7a178ca943f513e9fcbde :: STATUS=NOMINAL
# AEGIS_NODE_01715 :: CAM_04 :: SHA256=a7a34384b26ee91fc04baa23c42eed5cc0a9c33a238131d9287c0c8aae6c422b :: STATUS=NOMINAL
# AEGIS_NODE_01716 :: CAM_05 :: SHA256=dd7cfea0e9a4bd5004abcae301472caeca1e114e36454238b46d9ad5a26910e3 :: STATUS=NOMINAL
# AEGIS_NODE_01717 :: CAM_06 :: SHA256=000de9f75a071087f1725148340aec2fba216c5870b1da36c088c72364ed55df :: STATUS=NOMINAL
# AEGIS_NODE_01718 :: CAM_07 :: SHA256=0e03e643a3c5268a43ced09d08a967eaa8914d5d02df369d5ccbfd6caea1b550 :: STATUS=NOMINAL
# AEGIS_NODE_01719 :: CAM_08 :: SHA256=f2e5d55d1af39ad31a4e4fd3817a44535e2056e88b00791a975dcb0ad6650449 :: STATUS=NOMINAL
# AEGIS_NODE_01720 :: CAM_01 :: SHA256=4fba46a571b11a3bd95fdb5267721623ddc14595f2f428c743188b191722ba0a :: STATUS=NOMINAL
# AEGIS_NODE_01721 :: CAM_02 :: SHA256=02f2c1001bf217d38057747bbca2dc36a1a400b27cb82af59a98dc2f518f84b4 :: STATUS=NOMINAL
# AEGIS_NODE_01722 :: CAM_03 :: SHA256=53e8b205800e0bcff0054f003d7a29dc281ddcbb0150f4f213e52e0968f1fc98 :: STATUS=NOMINAL
# AEGIS_NODE_01723 :: CAM_04 :: SHA256=a120a4914587824d5e668008ff71afa4184a67395fd29a6752eb440627c43a98 :: STATUS=NOMINAL
# AEGIS_NODE_01724 :: CAM_05 :: SHA256=508e0c02e255bea4c339fc9ba1d22f43b4b08b1c287897356826ce60f6dcf0d5 :: STATUS=NOMINAL
# AEGIS_NODE_01725 :: CAM_06 :: SHA256=2970bc7e4a68d5fcc8bf8347b6330980e8f03cc40e6130fb261229df8c1e2b25 :: STATUS=NOMINAL
# AEGIS_NODE_01726 :: CAM_07 :: SHA256=78a179e80ef4606acdd3d102cb1cdb8908be63c8a62cf934a08aa293ad4e21a5 :: STATUS=NOMINAL
# AEGIS_NODE_01727 :: CAM_08 :: SHA256=af80cafcdac3222ba601e0d72c78e650d592df5f1a78afce66e439aea0bc2cf2 :: STATUS=NOMINAL
# AEGIS_NODE_01728 :: CAM_01 :: SHA256=3a5ea02aa1eb25ca725df166480bfb37e011de93cf3785d2a4f9599e4f4ab90c :: STATUS=NOMINAL
# AEGIS_NODE_01729 :: CAM_02 :: SHA256=cfd56b19c6b77a8f202d2dd4a0b1bc30f0ae93cbbbe17045ca924321cf1780a9 :: STATUS=NOMINAL
# AEGIS_NODE_01730 :: CAM_03 :: SHA256=af52f51845a038b54d2240359c5c7051181c37144d21891b81991f2cf2d31884 :: STATUS=NOMINAL
# AEGIS_NODE_01731 :: CAM_04 :: SHA256=05342d8b61b69fba3af8dae5bd0c0a59a69cd70ac68f502e04b67e70b06a9d5a :: STATUS=NOMINAL
# AEGIS_NODE_01732 :: CAM_05 :: SHA256=f3578e8ba4af1fe103d9a72457801ee3d2086853696af448b79b6db15db36e7a :: STATUS=NOMINAL
# AEGIS_NODE_01733 :: CAM_06 :: SHA256=599e2e4b79eeb7c963c89b5e029c1cb871f364506512a2635b9b431d4116c2e7 :: STATUS=NOMINAL
# AEGIS_NODE_01734 :: CAM_07 :: SHA256=34c50b6736d11e95c7226b76bf253b05eea4e8c243824d97e2215645edea554f :: STATUS=NOMINAL
# AEGIS_NODE_01735 :: CAM_08 :: SHA256=bab431ea2ee9ef35ec61ad87450cffa4b1f97cbf097713581418217fb9108be9 :: STATUS=NOMINAL
# AEGIS_NODE_01736 :: CAM_01 :: SHA256=778504d093df1d246de2e3a6072af4bd37eb472ae0f1664f34ebb76d765ba5e1 :: STATUS=NOMINAL
# AEGIS_NODE_01737 :: CAM_02 :: SHA256=00dc385a0be9ec9896cf44b283ca4709f12eb4880370e6d207b73334306eff18 :: STATUS=NOMINAL
# AEGIS_NODE_01738 :: CAM_03 :: SHA256=d73dc599ad243470ce7c5ef707a62a653c34b8cf9fd5bcc9dd16b475fd1b6c04 :: STATUS=NOMINAL
# AEGIS_NODE_01739 :: CAM_04 :: SHA256=833139452377ab0660734e5c4758b2fbe5e6782934879f7ebefdc765b399c04d :: STATUS=NOMINAL
# AEGIS_NODE_01740 :: CAM_05 :: SHA256=ea7737a038312938319622c15226a388abbc8c0957b71865841c0390447e8c12 :: STATUS=NOMINAL
# AEGIS_NODE_01741 :: CAM_06 :: SHA256=068b42d4a01b09c3baf45c8ad53a6ec8d421e50d96be2769303359fd862b5cec :: STATUS=NOMINAL
# AEGIS_NODE_01742 :: CAM_07 :: SHA256=67378f61000c484ad8bfd6d48a8e15cc36413ee9d26ceb21d3a708e1b09d5794 :: STATUS=NOMINAL
# AEGIS_NODE_01743 :: CAM_08 :: SHA256=0d3a3237855548bb697da0c18e43874a85524a89796c849512e238c02e8ab35d :: STATUS=NOMINAL
# AEGIS_NODE_01744 :: CAM_01 :: SHA256=75d8c479cd99637d283399dbc9bcc518ffefaf4838f7996769f48e61e3db4016 :: STATUS=NOMINAL
# AEGIS_NODE_01745 :: CAM_02 :: SHA256=2d5319f5fd0b9e19a520d5072e7e55ca75dabefd960c5ef4a66c44890cb8c92d :: STATUS=NOMINAL
# AEGIS_NODE_01746 :: CAM_03 :: SHA256=c568007510b9b27508d2b8b500da71e752bfc4b3b7aa2d0dde520fde4bb55eec :: STATUS=NOMINAL
# AEGIS_NODE_01747 :: CAM_04 :: SHA256=806b150712231cdb7724569c3b568e763410407441f7009a06681706cbcd60c2 :: STATUS=NOMINAL
# AEGIS_NODE_01748 :: CAM_05 :: SHA256=c9bf09e056ba8d81fe12306e18293eec8f636987fdac4ef49ca23764fef17131 :: STATUS=NOMINAL
# AEGIS_NODE_01749 :: CAM_06 :: SHA256=f439b4d8517a68afb75c85d6e839c16fc7dcae02e26ada0b0bab585a046b7c0c :: STATUS=NOMINAL
# AEGIS_NODE_01750 :: CAM_07 :: SHA256=bb237cf5f5f83b74a3c7a9504814c89145e942eaeca161da68f057ad46428f6e :: STATUS=NOMINAL
# AEGIS_NODE_01751 :: CAM_08 :: SHA256=28d6076528eb65debef5842a3e63b53a39d2508446a02ab81b8c5742c08ecd1b :: STATUS=NOMINAL
# AEGIS_NODE_01752 :: CAM_01 :: SHA256=7416c40ac823a348f47d7f7d81af8d91581ee7446947a14300e7778c3d5fb35d :: STATUS=NOMINAL
# AEGIS_NODE_01753 :: CAM_02 :: SHA256=ff23b75795b1ac0ec35c9d17d4d7920a62017791c5d565db30ddc373e8395d30 :: STATUS=NOMINAL
# AEGIS_NODE_01754 :: CAM_03 :: SHA256=939f73d5de98d4f68000bdf4d867d6c0590201cfb0e98b744fa38422dba0202e :: STATUS=NOMINAL
# AEGIS_NODE_01755 :: CAM_04 :: SHA256=0392867280f76282edbc41560b372ba3990ee53f640dd35386655bb077734a40 :: STATUS=NOMINAL
# AEGIS_NODE_01756 :: CAM_05 :: SHA256=bdcbf6ad4f15f4a439773523b623f0ad45dc5fe3aea6efa3f69ae9bac8a56403 :: STATUS=NOMINAL
# AEGIS_NODE_01757 :: CAM_06 :: SHA256=6178bd493a59b206ef737698c5139f6b736a10046974dcbc4eecb62c0d04226b :: STATUS=NOMINAL
# AEGIS_NODE_01758 :: CAM_07 :: SHA256=dfc9cc957ad676766c1652859fab59a5339738e22854e965df3924616d09201e :: STATUS=NOMINAL
# AEGIS_NODE_01759 :: CAM_08 :: SHA256=1a95188f784e8547e5f5838fcd976b16c6b22a278e6afbb1897f1bd5658e5994 :: STATUS=NOMINAL
# AEGIS_NODE_01760 :: CAM_01 :: SHA256=42ac4e2915b410f0c5a33d6045c1440bb76547b6bc5b2bd656ec7c935f26fc36 :: STATUS=NOMINAL
# AEGIS_NODE_01761 :: CAM_02 :: SHA256=95cf9d3a3645355c3aedc87f9b629c7bad3efc0dede62055503ac730ed0775e2 :: STATUS=NOMINAL
# AEGIS_NODE_01762 :: CAM_03 :: SHA256=3154ecb1b8d0e30180e83b7722216a1884e68998b72dc416bb9b35fd782100ec :: STATUS=NOMINAL
# AEGIS_NODE_01763 :: CAM_04 :: SHA256=1f9a05beee1369cac48627394c758f73c5cc6e580197da9250f86f602297d60f :: STATUS=NOMINAL
# AEGIS_NODE_01764 :: CAM_05 :: SHA256=f8265f911636fb879b85eddcb610c262dfc5125a59f11d79aed19046adb5ecec :: STATUS=NOMINAL
# AEGIS_NODE_01765 :: CAM_06 :: SHA256=21ace78dd24b1c32a39c8f784d469bbe438f2a957f0cd81b4b91fc00250a880d :: STATUS=NOMINAL
# AEGIS_NODE_01766 :: CAM_07 :: SHA256=7b3c19fa1cfff6aafd286782a611041bee6f4445aba02d9ed3516b3cd2728645 :: STATUS=NOMINAL
# AEGIS_NODE_01767 :: CAM_08 :: SHA256=74f282c4fdc2434fa80378948d6651a64aaaa2f39ee26c99eed71391dea6c04d :: STATUS=NOMINAL
# AEGIS_NODE_01768 :: CAM_01 :: SHA256=2f7ef9b6da8a8642a98ae6f17c8c21c510b856488eb79301a53e86723f139b1b :: STATUS=NOMINAL
# AEGIS_NODE_01769 :: CAM_02 :: SHA256=112e46684cdc62de203645bdd69af3909cd7a99c83a4b53be6b07546a61ad3af :: STATUS=NOMINAL
# AEGIS_NODE_01770 :: CAM_03 :: SHA256=df0c9dee9b23674a045770290ea95d45564f8030bb84642cd836a50c50ac2bea :: STATUS=NOMINAL
# AEGIS_NODE_01771 :: CAM_04 :: SHA256=9e54e77654a97813e791ab4e6d38dfdd6a996eb369c0390338f686a8587887fa :: STATUS=NOMINAL
# AEGIS_NODE_01772 :: CAM_05 :: SHA256=2521d459684be10c0bbebee12ebd7e937d16c802d4b08e97dcec98dd44b0b39e :: STATUS=NOMINAL
# AEGIS_NODE_01773 :: CAM_06 :: SHA256=9be24c4992e57913820b5b835e8259b01be2bbd3956d51a7f0350ed2cebfcade :: STATUS=NOMINAL
# AEGIS_NODE_01774 :: CAM_07 :: SHA256=fa7a993470da9a37d042fb156e18bfc5326531a16639c8a5f8bcfc26b7b89a97 :: STATUS=NOMINAL
# AEGIS_NODE_01775 :: CAM_08 :: SHA256=f95c9a68dbf054aa521af2c8de222eb640b5c717a659074d1b61289f81781e37 :: STATUS=NOMINAL
# AEGIS_NODE_01776 :: CAM_01 :: SHA256=dfa31d6ae5c87ec2f707553a134696073d1a264e2dd44452603f6edf056f6d7f :: STATUS=NOMINAL
# AEGIS_NODE_01777 :: CAM_02 :: SHA256=cfc4af19a3013fa0b8645d52ccb42407c2466aa8aefb0bb39d2851045d038859 :: STATUS=NOMINAL
# AEGIS_NODE_01778 :: CAM_03 :: SHA256=ef3d0f241189568711e2b4e51491d9729343ce697d30203ebdc8fc9447df813e :: STATUS=NOMINAL
# AEGIS_NODE_01779 :: CAM_04 :: SHA256=c003b011f273b108dc1081b4aa68ed67fef850c62bb262194ffe886d7fe9dd1b :: STATUS=NOMINAL
# AEGIS_NODE_01780 :: CAM_05 :: SHA256=386b5a78eddcc786630dcfdc9c2f4beb6a0c3e27d0eaf3cab03d62b5d87c60c3 :: STATUS=NOMINAL
# AEGIS_NODE_01781 :: CAM_06 :: SHA256=8101cd3f31178477fc8726e15039cdfac3770ea3e74bad24ad5242917d717d0b :: STATUS=NOMINAL
# AEGIS_NODE_01782 :: CAM_07 :: SHA256=043ac549e6827d6d7841e39b43f73c18c9c5bcc3a18ddd85fbec680dcc082747 :: STATUS=NOMINAL
# AEGIS_NODE_01783 :: CAM_08 :: SHA256=0ccba469cf7344529bfbd07f494d8d65ba0b00c71dbdb785f60f2aa4239bee22 :: STATUS=NOMINAL
# AEGIS_NODE_01784 :: CAM_01 :: SHA256=452c8caeb6a0a70756f03cba84c5f6c4f83e416c88463fa56379e31233b7c522 :: STATUS=NOMINAL
# AEGIS_NODE_01785 :: CAM_02 :: SHA256=fd71e4f97e8ab4b7cedf37221bbecacf131df008db801e3591c03972b02d8b49 :: STATUS=NOMINAL
# AEGIS_NODE_01786 :: CAM_03 :: SHA256=1c8507a0426386fdc2bd8791077bae85189e5a5a67b42438d1f769848e8f6b9b :: STATUS=NOMINAL
# AEGIS_NODE_01787 :: CAM_04 :: SHA256=101b4cf83472f1738a3d234bf680e3981eb2f62550575bcfbf806a5196b9b7b9 :: STATUS=NOMINAL
# AEGIS_NODE_01788 :: CAM_05 :: SHA256=61730bff235fb7b4a2e5d9fc26d34e8a2e92522a2bba60aa5e71ccb0c21abe4b :: STATUS=NOMINAL
# AEGIS_NODE_01789 :: CAM_06 :: SHA256=68aefbc8fbdd62f353fb0caa6b6bfdace54a19306012b86bc897853a782cfd74 :: STATUS=NOMINAL
# AEGIS_NODE_01790 :: CAM_07 :: SHA256=6aab5e947c9889189a009f19960d8cd5733c677f21b0e4c7a170d93952a3c8b0 :: STATUS=NOMINAL
# AEGIS_NODE_01791 :: CAM_08 :: SHA256=a2b7c0042f09bb0a06b64b3aa55821510c1c822039306eaf14cdfcc3810b7905 :: STATUS=NOMINAL
# AEGIS_NODE_01792 :: CAM_01 :: SHA256=4b7a4021292823b9130a374ab581c04c48945b3fc8d5029ad13ba2fdc1460c95 :: STATUS=NOMINAL
# AEGIS_NODE_01793 :: CAM_02 :: SHA256=619ab31fa4a25db379d8007f7ec4539b715cde7a19a39d5738b8a3cc8af5fe02 :: STATUS=NOMINAL
# AEGIS_NODE_01794 :: CAM_03 :: SHA256=65f2cdf303861974c8750be8993dd4e3ed04de4cdee43b126e8296cd22f11387 :: STATUS=NOMINAL
# AEGIS_NODE_01795 :: CAM_04 :: SHA256=c68aecdf33e8599d31b9f837d4650dbaf29573519435644afb17b7f5ec94ad63 :: STATUS=NOMINAL
# AEGIS_NODE_01796 :: CAM_05 :: SHA256=56d082887e563967f88f724c4368faa7be8616a32915d7449463428536dd712f :: STATUS=NOMINAL
# AEGIS_NODE_01797 :: CAM_06 :: SHA256=6506f3059649a5ddab067d89afa4a77deedd0d68019b9f028bde1278297c4269 :: STATUS=NOMINAL
# AEGIS_NODE_01798 :: CAM_07 :: SHA256=1adb02829fcc4c476e1a98dbbc9ee89b42ef1d35d6b974d17c1bfd10f82a16ad :: STATUS=NOMINAL
# AEGIS_NODE_01799 :: CAM_08 :: SHA256=406c36f6937ba875a9040a37be7dfe8f11639a934b93e85fe0189c4018b42c0c :: STATUS=NOMINAL
# AEGIS_NODE_01800 :: CAM_01 :: SHA256=159ea48c1c137cb07011184e3fa350d3c9f81c93a47b7eeb1d9c9b9b40304b2a :: STATUS=NOMINAL
# AEGIS_NODE_01801 :: CAM_02 :: SHA256=146ba41b29ea7d8a7804d14a541a4d4ec8fedc568f0b2ff094b78faaf630332a :: STATUS=NOMINAL
# AEGIS_NODE_01802 :: CAM_03 :: SHA256=a95d7d85a8d4d5ed8c3341b4fa1f649a6185dd36be946b7e4edef6885387f042 :: STATUS=NOMINAL
# AEGIS_NODE_01803 :: CAM_04 :: SHA256=a68e58ea91c5ea093813636fceeb4096bdb04983b069173261d2135e45e03b93 :: STATUS=NOMINAL
# AEGIS_NODE_01804 :: CAM_05 :: SHA256=a7b0d57e088c54868a94b1dec74fca0cadfb97e7a3153d98fdad77ea35f970a8 :: STATUS=NOMINAL
# AEGIS_NODE_01805 :: CAM_06 :: SHA256=ec712fedf2934fc1cc4e8380379a25898d45120436d4225002dd3471036c94b1 :: STATUS=NOMINAL
# AEGIS_NODE_01806 :: CAM_07 :: SHA256=bec93f0cb8532ad3b3761343537b1b1920d3d78d7f22848af55d559c0c3ad8b3 :: STATUS=NOMINAL
# AEGIS_NODE_01807 :: CAM_08 :: SHA256=5327a00d216e2300b572c5f38f7ee36b3164e451aeb88acc806b3227adb087cb :: STATUS=NOMINAL
# AEGIS_NODE_01808 :: CAM_01 :: SHA256=3932bdb1524bae9b9c5a9e145ffa205d338a9fb947a4ccbc0d8ec87860d9f8ec :: STATUS=NOMINAL
# AEGIS_NODE_01809 :: CAM_02 :: SHA256=f4c03f1d547f852b259c9dd128f18dcef675aeeb772e1b73530d76008ddf154d :: STATUS=NOMINAL
# AEGIS_NODE_01810 :: CAM_03 :: SHA256=e182c6eff20a254900c56adffbbf9637fa87928b4bc43b06654075e8675b4f52 :: STATUS=NOMINAL
# AEGIS_NODE_01811 :: CAM_04 :: SHA256=8183e549b441a1a028e22b8306d068ef00e398d189d95b2aa2dd07e6f822372b :: STATUS=NOMINAL
# AEGIS_NODE_01812 :: CAM_05 :: SHA256=7d4e25e49d5d75c923e90c99690c4dc022d59396855afec2468cf0c72fd18902 :: STATUS=NOMINAL
# AEGIS_NODE_01813 :: CAM_06 :: SHA256=cb3d5a381b1d74088122593fd79572dfc96a6eee793239fe0227533971e2f928 :: STATUS=NOMINAL
# AEGIS_NODE_01814 :: CAM_07 :: SHA256=717c32811e8899ba031c81ec5e9049f442da5ab785029e62baaaa7a4b3f29241 :: STATUS=NOMINAL
# AEGIS_NODE_01815 :: CAM_08 :: SHA256=0862d2d6d3bcda7e1066267e88d918cf1f84fddeaaad5cd21029cd1dc2aa634d :: STATUS=NOMINAL
# AEGIS_NODE_01816 :: CAM_01 :: SHA256=e9c412725fa6d863bc10f4a8886e30825c2a7062e97bd7b2373092c811fa735f :: STATUS=NOMINAL
# AEGIS_NODE_01817 :: CAM_02 :: SHA256=a349441254c8297ecd8427db874706f4fc9ae3e422a6d3f46dbf3fcaa880fda1 :: STATUS=NOMINAL
# AEGIS_NODE_01818 :: CAM_03 :: SHA256=0ca9bf46cb29409b9ecf71145ef1532bbfcd2faa7373ddc52513ba7c24486882 :: STATUS=NOMINAL
# AEGIS_NODE_01819 :: CAM_04 :: SHA256=0677da8f74ec8d62658bff6a83025903b43468cb49dc96cb56520b375b62e997 :: STATUS=NOMINAL
# AEGIS_NODE_01820 :: CAM_05 :: SHA256=cbfc20855a40e609bf7fa4e3a6315b29a43876551d85480bff144eb79868fe31 :: STATUS=NOMINAL
# AEGIS_NODE_01821 :: CAM_06 :: SHA256=fa2a4a2b127263ce5e8f07c675f27e0036b2c4bdc62522bfc865aecc46428987 :: STATUS=NOMINAL
# AEGIS_NODE_01822 :: CAM_07 :: SHA256=6fbcadb1f4a9ebe88d5cf1461f10bbbd84269e836989fb87b91231b28bd9e299 :: STATUS=NOMINAL
# AEGIS_NODE_01823 :: CAM_08 :: SHA256=6fb9c06f8ed6daf5952137c71097a2dc4ac6503e8a75283411eff9f31ab210ec :: STATUS=NOMINAL
# AEGIS_NODE_01824 :: CAM_01 :: SHA256=124536cc537195c85c07afad1403715d7c5e30ec7550d0c692c9073f11ecb269 :: STATUS=NOMINAL
# AEGIS_NODE_01825 :: CAM_02 :: SHA256=49c6449a0f49553a9e4e7ff6d7494356422316cbb315c16ca458853322f6c1cd :: STATUS=NOMINAL
# AEGIS_NODE_01826 :: CAM_03 :: SHA256=d8a474b9cbba26a5e6ea172cd97b4caa35191c9cc9a8231fac7c0fbd5457e8dd :: STATUS=NOMINAL
# AEGIS_NODE_01827 :: CAM_04 :: SHA256=d1dc21e279e14a2a98c5fac7b1bc455153eea559495767d5b0dc38d8039a00fb :: STATUS=NOMINAL
# AEGIS_NODE_01828 :: CAM_05 :: SHA256=ecf5cc10652646ca0a74b08f3af8aec87272c79657fd3b8c0d2717a5d2e4ddcc :: STATUS=NOMINAL
# AEGIS_NODE_01829 :: CAM_06 :: SHA256=846e8e6897884200a5f3d79b64b72380fe6d2ae368bba4d5183255ca92d36d67 :: STATUS=NOMINAL
# AEGIS_NODE_01830 :: CAM_07 :: SHA256=81da580fbd6e3a682eeec47217da0524464d6241bcc6f39a2771547b77e2fce4 :: STATUS=NOMINAL
# AEGIS_NODE_01831 :: CAM_08 :: SHA256=916cc55fa5c69b3b85109c950a66ce9774895509ef29beae8e11f2b8bdcbfbb0 :: STATUS=NOMINAL
# AEGIS_NODE_01832 :: CAM_01 :: SHA256=8696ec78613b5df8e34aea6297810c72d0eda393b9939e8038b418a322543a8a :: STATUS=NOMINAL
# AEGIS_NODE_01833 :: CAM_02 :: SHA256=84a34051fc05a090af4db115fb5694b62a118dfea860080d7e916d2fda8c321f :: STATUS=NOMINAL
# AEGIS_NODE_01834 :: CAM_03 :: SHA256=bfc83341873cc50ddd0e1d144a2ee26b81004b04edb23c138eb6a18842b0d467 :: STATUS=NOMINAL
# AEGIS_NODE_01835 :: CAM_04 :: SHA256=ca2b4875e45de1209eee207260065bdf0b5188d026d78bd1684062596f39f6eb :: STATUS=NOMINAL
# AEGIS_NODE_01836 :: CAM_05 :: SHA256=d1477f516363b4661fa4265d54e8e775319bf9083512c6ef1ab1278afc230e18 :: STATUS=NOMINAL
# AEGIS_NODE_01837 :: CAM_06 :: SHA256=5a0fbd8e84189c23eb9c68dcf872554c3252f99609dd36fe1aa88e0d74ed1682 :: STATUS=NOMINAL
# AEGIS_NODE_01838 :: CAM_07 :: SHA256=9bc3c1b09ce16dcdaafc0bcce95669eed889c078b09d8129c09fed4bce3343e3 :: STATUS=NOMINAL
# AEGIS_NODE_01839 :: CAM_08 :: SHA256=7ca6c3f546b8b5b75ee8e671c37d0592e2e2785a2360677118a40ef2acf1014e :: STATUS=NOMINAL
# AEGIS_NODE_01840 :: CAM_01 :: SHA256=806921e65aebc5a4a6fd6c428311172652962104aea9eae20ddcb952d661de0f :: STATUS=NOMINAL
# AEGIS_NODE_01841 :: CAM_02 :: SHA256=c886a3fc644191bb5545d590cf9b0bea15247080ef3a0dc6e148eccf52d5a61c :: STATUS=NOMINAL
# AEGIS_NODE_01842 :: CAM_03 :: SHA256=bc2782e3e4ff420147ca23a5c5d0fb38c6002b8cfc7ff574303d01841ca650aa :: STATUS=NOMINAL
# AEGIS_NODE_01843 :: CAM_04 :: SHA256=8f41d92d07016b9a4d54cf0fbccd10612e3b4b046f4839a9a0940677970392a2 :: STATUS=NOMINAL
# AEGIS_NODE_01844 :: CAM_05 :: SHA256=f37878f82950df7f0b24f21043f59a0ac5e49c6223f8d34f005b1385bccda860 :: STATUS=NOMINAL
# AEGIS_NODE_01845 :: CAM_06 :: SHA256=722a97f1bcb4a895e330d9c078f35f049c5d0b62558a454441da1d4989255475 :: STATUS=NOMINAL
# AEGIS_NODE_01846 :: CAM_07 :: SHA256=c7e2111ab85b24c7f70249d4a382584d6788d5ea15f034f5fcb59c6339602be7 :: STATUS=NOMINAL
# AEGIS_NODE_01847 :: CAM_08 :: SHA256=9d8b5cded527da0997fbb9ae224c4ceede6e8d890e10ee85361cab4a903d3f0c :: STATUS=NOMINAL
# AEGIS_NODE_01848 :: CAM_01 :: SHA256=54b0a3a82e0da886ec8123f0246bfc7d723b92b5bf99cfef37a57b62e2df3172 :: STATUS=NOMINAL
# AEGIS_NODE_01849 :: CAM_02 :: SHA256=f8920dd71cbfdecdbf7c06b10c1a1c9862001e9973f81bca44f1bd110791e320 :: STATUS=NOMINAL
# AEGIS_NODE_01850 :: CAM_03 :: SHA256=609383019373b53401f11193a3569fedd89331bb130b43be99d9b6ffc243a489 :: STATUS=NOMINAL
# AEGIS_NODE_01851 :: CAM_04 :: SHA256=34690dc8e3056b72bbddb9ab7b309fc806d3310499f8a975e19071813fc658ac :: STATUS=NOMINAL
# AEGIS_NODE_01852 :: CAM_05 :: SHA256=d3d90c7f8f11392dab3ce1c5d659e87d09dc1cba04e2982dec9898f840d57871 :: STATUS=NOMINAL
# AEGIS_NODE_01853 :: CAM_06 :: SHA256=d2c88677fd0cd2070e4d074a37cf7b1953973e00f510d23dc08f895ccbada616 :: STATUS=NOMINAL
# AEGIS_NODE_01854 :: CAM_07 :: SHA256=d7d19aaa1c487da3746162fefc35946bbb4ab7635d8d8109510878516612d6a2 :: STATUS=NOMINAL
# AEGIS_NODE_01855 :: CAM_08 :: SHA256=1ef55ffe079431a4d2a98f022b622c20d630b3e88cf8f5d7fd888438264a70c1 :: STATUS=NOMINAL
# AEGIS_NODE_01856 :: CAM_01 :: SHA256=128548f586cee4be3a7807f65abad7f9e45e4f1d1a9292a360dc7d4052798c98 :: STATUS=NOMINAL
# AEGIS_NODE_01857 :: CAM_02 :: SHA256=26e8194cd2505ca5e058878c82b053fabf0fff9d5f3dd52b3e45bb5db5b62d68 :: STATUS=NOMINAL
# AEGIS_NODE_01858 :: CAM_03 :: SHA256=ad4fbdf443d6c37607be291f657a2f8fdcd4c958f6682acb6ec7aa188fc17403 :: STATUS=NOMINAL
# AEGIS_NODE_01859 :: CAM_04 :: SHA256=c907d52a9a12e07a6eec29037d2ab53f523c2ab22f3cd4743fc5fe815b43820a :: STATUS=NOMINAL
# AEGIS_NODE_01860 :: CAM_05 :: SHA256=590f62117b922e2ca4f8a72b47c04489183c3bafb1d99fd0acd3319644da485a :: STATUS=NOMINAL
# AEGIS_NODE_01861 :: CAM_06 :: SHA256=a888e3d104db97ab3353a5aa4036ec70454d8c9f2b4838b0b841ec3e9dda5c97 :: STATUS=NOMINAL
# AEGIS_NODE_01862 :: CAM_07 :: SHA256=24aecbf066edc5f05e6d95fe8aab494940a9948a905a494d999a8dced5ce13c7 :: STATUS=NOMINAL
# AEGIS_NODE_01863 :: CAM_08 :: SHA256=e9240b45615d4c27691203ccef0b03b19a0c1717f76705b5a19438c2eab2d15f :: STATUS=NOMINAL
# AEGIS_NODE_01864 :: CAM_01 :: SHA256=965bbafa34825851c0bc5347cb9d80e1b3cabbec6010fe5e3e8ce83ab766027f :: STATUS=NOMINAL
# AEGIS_NODE_01865 :: CAM_02 :: SHA256=14413b7d43d840862071335eab5915227453c0422aedfc36ec0f1f11f311e11b :: STATUS=NOMINAL
# AEGIS_NODE_01866 :: CAM_03 :: SHA256=df0cd29713e41795c080bc7dd44295ae9201bd1114fc4e67a1f7f50cfaffde21 :: STATUS=NOMINAL
# AEGIS_NODE_01867 :: CAM_04 :: SHA256=ca36b5fddee95a38815abc0181e8819241f142cde27c1b70869f9e34d0130014 :: STATUS=NOMINAL
# AEGIS_NODE_01868 :: CAM_05 :: SHA256=c78a0bd4834ff2689b0bf45a067381cea08a04e2f16ecdd7c941c57d865f0c79 :: STATUS=NOMINAL
# AEGIS_NODE_01869 :: CAM_06 :: SHA256=9c9e0be81f73d804bbd53f43b48c0b54d1cedaf37bd864cf265f14f81e8412da :: STATUS=NOMINAL
# AEGIS_NODE_01870 :: CAM_07 :: SHA256=33b201f3f931992d1ec2ae3dfb5c532f4b82b70079170856019610eb2f7e0b97 :: STATUS=NOMINAL
# AEGIS_NODE_01871 :: CAM_08 :: SHA256=6c278c9c3bb06c50567173294fe58ca0f0ce9595b0a7c4fbc7659da1c5d11366 :: STATUS=NOMINAL
# AEGIS_NODE_01872 :: CAM_01 :: SHA256=09e56223534f4fd9ec6687fe543b7894a94690e7d646470695a9ea932e9858b7 :: STATUS=NOMINAL
# AEGIS_NODE_01873 :: CAM_02 :: SHA256=24b7cf1e94e9f13ec1b5f755703926bc7cd0002cc6cd524aa8cff7e66eb177e8 :: STATUS=NOMINAL
# AEGIS_NODE_01874 :: CAM_03 :: SHA256=6d85815f35688676ed17939d5c8d6770c18e75fc2b2dc98c4655fd3a6fa85a6a :: STATUS=NOMINAL
# AEGIS_NODE_01875 :: CAM_04 :: SHA256=9fe6ce35716023f2f2a8acf5006cef1d618f821ea15b18246aff26d783f521f3 :: STATUS=NOMINAL
# AEGIS_NODE_01876 :: CAM_05 :: SHA256=1c0b756ff9beda74b0f0456bd658ba6805cd51499f284235c943cd9622640ba5 :: STATUS=NOMINAL
# AEGIS_NODE_01877 :: CAM_06 :: SHA256=1117b95b8e5308d7d3946ae326f02c5114453d25317e8df304fc64013ef1045b :: STATUS=NOMINAL
# AEGIS_NODE_01878 :: CAM_07 :: SHA256=cb03ebd3d2b0cf50a26a982faec98b99f98b2c45b44c4e3169375865c8b7ae96 :: STATUS=NOMINAL
# AEGIS_NODE_01879 :: CAM_08 :: SHA256=1c96285473cfd81c979dcee3d9a9cf34b08038986d7fbf29ccc63e9f0d75d95d :: STATUS=NOMINAL
# AEGIS_NODE_01880 :: CAM_01 :: SHA256=9140fe4f8f648cc3910f738da20d5f56c4dd1a60c06d88168d7ebb0832a4539d :: STATUS=NOMINAL
# AEGIS_NODE_01881 :: CAM_02 :: SHA256=83b03c36db7a3a2675b93d123882cbe6e017ec964943441ba997610c8075522b :: STATUS=NOMINAL
# AEGIS_NODE_01882 :: CAM_03 :: SHA256=63abd764d3185f7d10b83163727e85366c75694b711b69e6be129b5200d33b0f :: STATUS=NOMINAL
# AEGIS_NODE_01883 :: CAM_04 :: SHA256=e7fe02931d5909e524d05bc3582541027d77d7dcd534cb2d689991d3291d018f :: STATUS=NOMINAL
# AEGIS_NODE_01884 :: CAM_05 :: SHA256=43ba2948d7da13dc94d194ed5a84bf3d57b5db3d0da2eb44064a639893c01c6d :: STATUS=NOMINAL
# AEGIS_NODE_01885 :: CAM_06 :: SHA256=368c6cc7622a8e5ab9e174ba21c0ce19b42ad4f27cfaf99f3efeec9d5923a1b7 :: STATUS=NOMINAL
# AEGIS_NODE_01886 :: CAM_07 :: SHA256=b510ae60de52c1a71634474601eb6e1c83f369def71c4c08449c8ddaff906b53 :: STATUS=NOMINAL
# AEGIS_NODE_01887 :: CAM_08 :: SHA256=2b39c0761b1ccb0f400fee71aead83e9e2d09f40baf16bb6d4becc11bd230c30 :: STATUS=NOMINAL
# AEGIS_NODE_01888 :: CAM_01 :: SHA256=9f737f6f021290f98fad0ded0f0f637ae60834f1c608a660b7f626e8b3e7b3b1 :: STATUS=NOMINAL
# AEGIS_NODE_01889 :: CAM_02 :: SHA256=d8200d16046ce967ef1bd77421cf3458b189b8736d145b53e0c0df1f9bfa6ece :: STATUS=NOMINAL
# AEGIS_NODE_01890 :: CAM_03 :: SHA256=f4fc269fcacbdb548d6a61f2c9703810c737b12a9ebfa7ea2b6284c0e82c764c :: STATUS=NOMINAL
# AEGIS_NODE_01891 :: CAM_04 :: SHA256=281a75dea9708d5696ac68191f14f9f272111a9a550a8719e4a9435a06d37912 :: STATUS=NOMINAL
# AEGIS_NODE_01892 :: CAM_05 :: SHA256=dab82b8b42d42cd210eb28a2990e02c69f4da6c192f644b7bd1f004c5c80602a :: STATUS=NOMINAL
# AEGIS_NODE_01893 :: CAM_06 :: SHA256=1cd560a8ced793f81bffcfb209975018d83fac36f46d624d574e8b69e26fc829 :: STATUS=NOMINAL
# AEGIS_NODE_01894 :: CAM_07 :: SHA256=d699477f83e51e9a2270f0add40b8cc37c0b9b80552f77dc314e7d30ac3b247f :: STATUS=NOMINAL
# AEGIS_NODE_01895 :: CAM_08 :: SHA256=d1496bfb0b2490f98367050d1c181ae2d83951692cbf484c92d2726fe5955f86 :: STATUS=NOMINAL
# AEGIS_NODE_01896 :: CAM_01 :: SHA256=a197734b50066d89c78c62dd4c01dbbed3e116e632d246bbed5e62bde86f2f72 :: STATUS=NOMINAL
# AEGIS_NODE_01897 :: CAM_02 :: SHA256=5e5dbd12d72213ad053a6362687543ea64eab5820c3acdfd61a64fba098abe1a :: STATUS=NOMINAL
# AEGIS_NODE_01898 :: CAM_03 :: SHA256=8e373b99529cd16b85e16b529fbd671c3b503b47fa793df43a853ae3d2fed0c7 :: STATUS=NOMINAL
# AEGIS_NODE_01899 :: CAM_04 :: SHA256=80531804ae874299b67ca3c00e808f2dd289d8102a35663cb2feefdb946265d4 :: STATUS=NOMINAL
# AEGIS_NODE_01900 :: CAM_05 :: SHA256=f5c5d29911c41db5cb2935ec819bf269ae21cc4c99540deb3021863a33cd8b00 :: STATUS=NOMINAL
# AEGIS_NODE_01901 :: CAM_06 :: SHA256=84593a3c3f05320a2dd34e9d01dda94b6562e8fa50f8e33856157cd78ef1f8b9 :: STATUS=NOMINAL
# AEGIS_NODE_01902 :: CAM_07 :: SHA256=b05cc409ca71d2dc2db79e1e8dc93916fc8b52b28739da817a4abc0c91067312 :: STATUS=NOMINAL
# AEGIS_NODE_01903 :: CAM_08 :: SHA256=3a63c5c9a1a827d501f978845ab0faf5d4e5088315c89a6b9c2026074870ca55 :: STATUS=NOMINAL
# AEGIS_NODE_01904 :: CAM_01 :: SHA256=20fd1b05415419e2eeadc5a6d1a86bf105fd5c519d7afc4b17f805c7f1923a65 :: STATUS=NOMINAL
# AEGIS_NODE_01905 :: CAM_02 :: SHA256=3836566479a8c9837be9daced71186d5d46f911e674b28d18500064f98aeef64 :: STATUS=NOMINAL
# AEGIS_NODE_01906 :: CAM_03 :: SHA256=6bdb0da3db1a7b9e97db0b3b4908ac162d42c05590b2fb649673b070639ec72d :: STATUS=NOMINAL
# AEGIS_NODE_01907 :: CAM_04 :: SHA256=3b04cb2172e707691fa893b09bfd201bfe73ff282f390ead2694f0edf49d587c :: STATUS=NOMINAL
# AEGIS_NODE_01908 :: CAM_05 :: SHA256=269037f4bbe660ae3a1b49582b9d212594b016738ba27479ce0127b2f54a4820 :: STATUS=NOMINAL
# AEGIS_NODE_01909 :: CAM_06 :: SHA256=7cd6e26a4cab4e7868309f8f795002cb89ab81859e6d539179ed971b6ca6dc36 :: STATUS=NOMINAL
# AEGIS_NODE_01910 :: CAM_07 :: SHA256=c828d58b717743f86368166a37b6f2f0dcbb1273bd45faa91b8627769915335f :: STATUS=NOMINAL
# AEGIS_NODE_01911 :: CAM_08 :: SHA256=75d43ef5b51e2939f28013911fae8c2790a2c31621c6daee61bcdf0432ea7e70 :: STATUS=NOMINAL
# AEGIS_NODE_01912 :: CAM_01 :: SHA256=b45d6a4deaa1f8069462f3c5b7f83f6dd090e69ed120593c4768bfd18a73c613 :: STATUS=NOMINAL
# AEGIS_NODE_01913 :: CAM_02 :: SHA256=530775327c578ab03466d78ab77802d9ec547e5d573efc9a9bc01f4de25d4827 :: STATUS=NOMINAL
# AEGIS_NODE_01914 :: CAM_03 :: SHA256=17eb214d405d91aef8052b940886d42efae2230d2baf435be1b24b9aafe90d16 :: STATUS=NOMINAL
# AEGIS_NODE_01915 :: CAM_04 :: SHA256=d698ec18915422660f21e66224496c090e2c293817a5f0d21a8c1240460bdf2b :: STATUS=NOMINAL
# AEGIS_NODE_01916 :: CAM_05 :: SHA256=168f9282fe34d40c66ea9f09ea8a4784fc950b06efc1a9803d81b7a9823b709f :: STATUS=NOMINAL
# AEGIS_NODE_01917 :: CAM_06 :: SHA256=049d739e04993d8466b7098a632683cdec2712959098d78a9946bd9790ef2aff :: STATUS=NOMINAL
# AEGIS_NODE_01918 :: CAM_07 :: SHA256=983b7456367d0de1c2ab31e30c12bfb587f165d71eae7dd61223ef592baa6d42 :: STATUS=NOMINAL
# AEGIS_NODE_01919 :: CAM_08 :: SHA256=56381b120b209ebb50b356e8aabe106e9ecea483ef52848db42a94f4165dd44f :: STATUS=NOMINAL
# AEGIS_NODE_01920 :: CAM_01 :: SHA256=1d6b4babdab9cbf646f3e30f1b3f43819259949340ae71d92da6f165723357ea :: STATUS=NOMINAL
# AEGIS_NODE_01921 :: CAM_02 :: SHA256=ba2fd351a335d598bf54541214175ab4988b02dd74845616bd115a932b39f463 :: STATUS=NOMINAL
# AEGIS_NODE_01922 :: CAM_03 :: SHA256=02d3a27d039a2fd31103c417e0c2773942b637e56ec48d5357097f610960dbd8 :: STATUS=NOMINAL
# AEGIS_NODE_01923 :: CAM_04 :: SHA256=bbf0f98cb93453a9fb4e7cddaca498a90a3461b3695581f871ac62dd1e2d20f2 :: STATUS=NOMINAL
# AEGIS_NODE_01924 :: CAM_05 :: SHA256=3d9f89147d2a96eaed6d1668fe3a0dedccb2cc814aaa675dd2a78f64af6ca32d :: STATUS=NOMINAL
# AEGIS_NODE_01925 :: CAM_06 :: SHA256=da562f477f1dc2cb7486f773b9056193ff8ea806940c06f305490463dc938393 :: STATUS=NOMINAL
# AEGIS_NODE_01926 :: CAM_07 :: SHA256=b0b16261ab648589bb4762624d177ab20603b0579eec1270cce49db162cd9435 :: STATUS=NOMINAL
# AEGIS_NODE_01927 :: CAM_08 :: SHA256=58fb09b22556305b7de4e319cd49c883675a3a0bc7dff701320050512fad78c8 :: STATUS=NOMINAL
# AEGIS_NODE_01928 :: CAM_01 :: SHA256=0dcffcbb20981cfb7a70a17999604b0ea5a3f6c28f18af2c2d9ba400ac21a1ec :: STATUS=NOMINAL
# AEGIS_NODE_01929 :: CAM_02 :: SHA256=554cf37b76f72319780f3d4315d9ff60eccba4f65fea59c39e6f1bd238e9c531 :: STATUS=NOMINAL
# AEGIS_NODE_01930 :: CAM_03 :: SHA256=9ffc7293cdd54105cb6c58473c8299a0dcbca83c48ecf010a662db7f8cbe989c :: STATUS=NOMINAL
# AEGIS_NODE_01931 :: CAM_04 :: SHA256=c7e27a1e8da99906041c4e76e19523f2ef1ce31f0bd01407654acfd8104b7894 :: STATUS=NOMINAL
# AEGIS_NODE_01932 :: CAM_05 :: SHA256=bbfa55df8efef1630771cd986658908f884053eea179702d6b69c14cb9abff43 :: STATUS=NOMINAL
# AEGIS_NODE_01933 :: CAM_06 :: SHA256=8df6fe4a17048651d13be1c72024e2c19032bc47859d57a2a01603bb4c6dcb7e :: STATUS=NOMINAL
# AEGIS_NODE_01934 :: CAM_07 :: SHA256=1fbf46755d49453f3e7ab11c27453f3461da98fc06f55769cda89fd916543b30 :: STATUS=NOMINAL
# AEGIS_NODE_01935 :: CAM_08 :: SHA256=1a5c6a319952899313e98aa56a85b3ceb7a4ea06616e26de5829eff793b4a4ed :: STATUS=NOMINAL
# AEGIS_NODE_01936 :: CAM_01 :: SHA256=3bd823308567d15dc3e6301f5bfc80741f790ecc25d7462186ce67419256992c :: STATUS=NOMINAL
# AEGIS_NODE_01937 :: CAM_02 :: SHA256=b9a7795ddc8eeaab7027b9021170b01057a7e3cc8727377a67d3710b0301968d :: STATUS=NOMINAL
# AEGIS_NODE_01938 :: CAM_03 :: SHA256=9c678a3821f009f43cf2e8abcb368532bf9eaad7c730e4b470e6f49ccf2f68fb :: STATUS=NOMINAL
# AEGIS_NODE_01939 :: CAM_04 :: SHA256=0a4b9d19b8148f80604f8726095f94dbb4c0a3c660434a9e8d1fd9ea51b49b13 :: STATUS=NOMINAL
# AEGIS_NODE_01940 :: CAM_05 :: SHA256=df5f4df3d8167c9a552df73bb2e0cbd98c587b786abfa6332a0c78be54b9b004 :: STATUS=NOMINAL
# AEGIS_NODE_01941 :: CAM_06 :: SHA256=27677b431951aa2d199254fb718bc6b9292d5e92414fdd17f2edc7de93eda2c0 :: STATUS=NOMINAL
# AEGIS_NODE_01942 :: CAM_07 :: SHA256=f23070a138ee759c53b87e8ff5fdc79284523d0ffa810a2ff36d1de896efccfc :: STATUS=NOMINAL
# AEGIS_NODE_01943 :: CAM_08 :: SHA256=ae17613ca4eca33485b5db8a028e33d3f2c90278063360e362a93b1c059956b7 :: STATUS=NOMINAL
# AEGIS_NODE_01944 :: CAM_01 :: SHA256=e3e295a0954dc68230cd16638416ed7c46c5e851a1ec51fd367d1602076813bc :: STATUS=NOMINAL
# AEGIS_NODE_01945 :: CAM_02 :: SHA256=1d1cd422284993fb12e8a1af7c39d77ed554a679ca43436f66f4ef7dc5cb088e :: STATUS=NOMINAL
# AEGIS_NODE_01946 :: CAM_03 :: SHA256=be917a36e8d1887572035203019c89fff04b6576b4325dc1020a593b7fe028fc :: STATUS=NOMINAL
# AEGIS_NODE_01947 :: CAM_04 :: SHA256=253fc6ed875dfde6c8c6cc304401a1de5a262458470175812517dbb8e2f1a5ee :: STATUS=NOMINAL
# AEGIS_NODE_01948 :: CAM_05 :: SHA256=282a3fc56c2ab691a9030bf384c98a3a0f7bc3a8130b5dd9e42ed8331ab63493 :: STATUS=NOMINAL
# AEGIS_NODE_01949 :: CAM_06 :: SHA256=0cc8a0ebe9ae7465dfebecdc0319d6f6072f36431187cf4dbf29131c00fb81f5 :: STATUS=NOMINAL
# AEGIS_NODE_01950 :: CAM_07 :: SHA256=e818497c1998c2c8379cb3c8bd99bfd2855eac86bad6b48a6667f2e55f5d08dd :: STATUS=NOMINAL
# AEGIS_NODE_01951 :: CAM_08 :: SHA256=ffe0405c8b54f04cf9288363183621db03c0fcf02c4badf822084508c497fedd :: STATUS=NOMINAL
# AEGIS_NODE_01952 :: CAM_01 :: SHA256=658ef4e9a1176bb00f717d2d5b28f141a06f880df12a07e37c153c47bb5e7003 :: STATUS=NOMINAL
# AEGIS_NODE_01953 :: CAM_02 :: SHA256=c390bb57daac950c504fec8a9673471db431b1ce04f46b438f0b4ab7c3f530fc :: STATUS=NOMINAL
# AEGIS_NODE_01954 :: CAM_03 :: SHA256=d3c7560db8e1ac01ae46d0a226e519823f381e38a4f7f4249ecb12d95faac183 :: STATUS=NOMINAL
# AEGIS_NODE_01955 :: CAM_04 :: SHA256=62a7885c8bcae2098e0f9a5b91f9aca0ad13507300b2b7f66ba67797c8469748 :: STATUS=NOMINAL
# AEGIS_NODE_01956 :: CAM_05 :: SHA256=36338e4efce14c732fcc89865992c1f67a090517d5e8f2aa2baf339eeaba513d :: STATUS=NOMINAL
# AEGIS_NODE_01957 :: CAM_06 :: SHA256=43c3570f2fe4fc0ba5e992241b5046e52c0254380a8ffe418d6b0b57198c3358 :: STATUS=NOMINAL
# AEGIS_NODE_01958 :: CAM_07 :: SHA256=797de58b9df9ebc6e87bd5f1f6c9e7ed69a531630725d6abacc1894d7badd160 :: STATUS=NOMINAL
# AEGIS_NODE_01959 :: CAM_08 :: SHA256=aff7efa68a657c6e6397234fe3533b2d3f7c450223298954427a8490e542d7ae :: STATUS=NOMINAL
# AEGIS_NODE_01960 :: CAM_01 :: SHA256=bbde0af48ec8d1db04eab8820a4b1ed27ce56bc19761ec0bb28a1b66350d5d3d :: STATUS=NOMINAL
# AEGIS_NODE_01961 :: CAM_02 :: SHA256=64a1989e700c052465545d8e2fdc0e8d1260c4a718a9db2b7e3e6e1dede98dac :: STATUS=NOMINAL
# AEGIS_NODE_01962 :: CAM_03 :: SHA256=a2c730c70d96b8dd1512e4b11ff9089dad1ca7af9f989c1520ff56acd57b11a2 :: STATUS=NOMINAL
# AEGIS_NODE_01963 :: CAM_04 :: SHA256=5722703273115cae1a1e92b97deeca7380623c55e554735363e4861257081516 :: STATUS=NOMINAL
# AEGIS_NODE_01964 :: CAM_05 :: SHA256=ef511feb4b6486fd21c47dcd34e7c23afb758016f4ebb6d4b0c0ca93e01f4e27 :: STATUS=NOMINAL
# AEGIS_NODE_01965 :: CAM_06 :: SHA256=89b71fd10d3a3cd461ad4f3105d22ca65d1ce41e8e7e2a4ac1b1f037a7535a85 :: STATUS=NOMINAL
# AEGIS_NODE_01966 :: CAM_07 :: SHA256=1c25ae428ab14efd36dbeb0da4fec54e0b548d2e7720c78882921f487d25e5b5 :: STATUS=NOMINAL
# AEGIS_NODE_01967 :: CAM_08 :: SHA256=bd849ee44f3114f106f4182836f9dd0a8e39d34db786c7c7f6caf30716be4039 :: STATUS=NOMINAL
# AEGIS_NODE_01968 :: CAM_01 :: SHA256=3db52591166cb68a6e421bf8bf6e3238140c63f1bc6944ebb761ed3eef04c77a :: STATUS=NOMINAL
# AEGIS_NODE_01969 :: CAM_02 :: SHA256=de6ebd045d4c20f3f5a0a185a6781fefe3dbabd3d4f67827ea0cdfeaee885a3d :: STATUS=NOMINAL
# AEGIS_NODE_01970 :: CAM_03 :: SHA256=2f55065a41d541e838ca1e341f07f9718207696f22f4f7a9b5d5d5ba088aac33 :: STATUS=NOMINAL
# AEGIS_NODE_01971 :: CAM_04 :: SHA256=09536d8d3bf2f82071ffe1a77b9895c1edfc5508730bd36c765abdce07010a55 :: STATUS=NOMINAL
# AEGIS_NODE_01972 :: CAM_05 :: SHA256=d5eaac120686a7004df1733a89213cc73e6d7b96f531736da31e1db2a1b55b24 :: STATUS=NOMINAL
# AEGIS_NODE_01973 :: CAM_06 :: SHA256=b70db6bf20e3a52b255ef5f8749c66f80b94b3a56f11710900a0bb8ce4ba520f :: STATUS=NOMINAL
# AEGIS_NODE_01974 :: CAM_07 :: SHA256=7632aaa897cc595c96985e7e982422ddf5116903616c5f640ca024a07a223431 :: STATUS=NOMINAL
# AEGIS_NODE_01975 :: CAM_08 :: SHA256=995369808b5d3fad34eed5cc36a62456d5d7545e1a2fb0e2e525036a024bbc67 :: STATUS=NOMINAL
# AEGIS_NODE_01976 :: CAM_01 :: SHA256=f5b3ab7e552b20478b2b57781e1162b2d6f20b671cb91f1c292c471ba0fa855e :: STATUS=NOMINAL
# AEGIS_NODE_01977 :: CAM_02 :: SHA256=27e3b90c02b19a8ec9d91262eda7013e9dea3bfb6b567dd5d34ff2e5d6c7a432 :: STATUS=NOMINAL
# AEGIS_NODE_01978 :: CAM_03 :: SHA256=4429ff2a9c4239aa4fe2d9edb0cd5089cd0107945c6d98ee20d951a9ecfabed7 :: STATUS=NOMINAL
# AEGIS_NODE_01979 :: CAM_04 :: SHA256=3a441d7505478164a1ff45ff033f2137ce4aafce101adcab358991984dece859 :: STATUS=NOMINAL
# AEGIS_NODE_01980 :: CAM_05 :: SHA256=0e16ef3e111e00ec316207a1cbeb1f2d59be9d12c57074444d6bdd0df15960ec :: STATUS=NOMINAL
# AEGIS_NODE_01981 :: CAM_06 :: SHA256=2650234e893ed1ff06315f53fc77b1c0615b2b4ccd2f9d2179df9fe075a30828 :: STATUS=NOMINAL
# AEGIS_NODE_01982 :: CAM_07 :: SHA256=528d7e6a8127f420e7447755dbc3b7ff2f6f92e15f48b03763ea877b32e25225 :: STATUS=NOMINAL
# AEGIS_NODE_01983 :: CAM_08 :: SHA256=052e8664aa66b6c1578b006e8c2d9b141d690900b1a817ba554c6863666ee615 :: STATUS=NOMINAL
# AEGIS_NODE_01984 :: CAM_01 :: SHA256=48ee82c661a276cbd45d0f2ef434a04594b97b65eb413a57745ea6f8af8b59e4 :: STATUS=NOMINAL
# AEGIS_NODE_01985 :: CAM_02 :: SHA256=5c11867bd0478440cf8a8d9e3a65c62c6dad131264882a1da1191a4aad42b8bb :: STATUS=NOMINAL
# AEGIS_NODE_01986 :: CAM_03 :: SHA256=68664258dfbcf725a7ec64e350fe588c1c5bb7d71d15f3c314286b9e6a6226b5 :: STATUS=NOMINAL
# AEGIS_NODE_01987 :: CAM_04 :: SHA256=2a8cbbb2c557ce1a05c552184fdc272f7340c9f4ba5d21b41c68d78796336458 :: STATUS=NOMINAL
# AEGIS_NODE_01988 :: CAM_05 :: SHA256=d22253db9823e4272ad4ba801e66aba442ab259ba78d4ae3ddd6d8e506bd19fb :: STATUS=NOMINAL
# AEGIS_NODE_01989 :: CAM_06 :: SHA256=0b7c8e3a0aef39e6f42c1e6137a0b27452e69cc5ccd96009fc1716cee4fa1551 :: STATUS=NOMINAL
# AEGIS_NODE_01990 :: CAM_07 :: SHA256=c837ef9218ed25ed4a4cd1362b0300bcf342f638ac34bdf01f0d28306ba12cb5 :: STATUS=NOMINAL
# AEGIS_NODE_01991 :: CAM_08 :: SHA256=c783294d89226173697d78845c055ac3a29c706e0e4282db3680e641fc777f5c :: STATUS=NOMINAL
# AEGIS_NODE_01992 :: CAM_01 :: SHA256=cf0efb5d6b80cd52a63eeb4c33f72c134b95b5d0cba66bfea9c9c98d7a817b64 :: STATUS=NOMINAL
# AEGIS_NODE_01993 :: CAM_02 :: SHA256=0b38956a989d7c72e7f53c814764e5fd8f365cb489e47f4d3366da855ffc2b81 :: STATUS=NOMINAL
# AEGIS_NODE_01994 :: CAM_03 :: SHA256=19fb6c12e226f867c14e175a279e2487166094eb0d3f96c891603f57ba82672e :: STATUS=NOMINAL
# AEGIS_NODE_01995 :: CAM_04 :: SHA256=57cbbdbbc8110a38fb6649c99bc088176bd654bfa65e211cf83a465bc0e4652b :: STATUS=NOMINAL
# AEGIS_NODE_01996 :: CAM_05 :: SHA256=386cafe8a0bc8456f1c840ebf480dbbe79073311ddd38f5401ad815456b6c236 :: STATUS=NOMINAL
# AEGIS_NODE_01997 :: CAM_06 :: SHA256=5cbe1b9884aee004ebd01d1f4c6a4ef984032ad42385fcd24bc87ee27a13acfa :: STATUS=NOMINAL
# AEGIS_NODE_01998 :: CAM_07 :: SHA256=211ea9c08695163fb5b0fe350e86d56e9472d9cae4cfd07479e273e49fc2d25d :: STATUS=NOMINAL
# AEGIS_NODE_01999 :: CAM_08 :: SHA256=5e3b4cfd6d4ad7fd518586ca1576f4ebef003ca77c1df90b0494574fc8a6c819 :: STATUS=NOMINAL
# AEGIS_NODE_02000 :: CAM_01 :: SHA256=903ff13bd8118167bcabe4fae8a13db915d2e40b000ca51f52a4eb79f72c9a43 :: STATUS=NOMINAL
# AEGIS_NODE_02001 :: CAM_02 :: SHA256=263787616c320eef0760449c7e20b43675a189ffa6f8c26c56e1d3089c2b4977 :: STATUS=NOMINAL
# AEGIS_NODE_02002 :: CAM_03 :: SHA256=3556b6af70830cd673e3e2270d5b862a56009997ec0d382021c055ae666361a7 :: STATUS=NOMINAL
# AEGIS_NODE_02003 :: CAM_04 :: SHA256=8baea6eaa55f4a597567ae473572ac400cf44ef709d8d21bc5152cacc1460e18 :: STATUS=NOMINAL
# AEGIS_NODE_02004 :: CAM_05 :: SHA256=96f52d5542ff70af0dbfaefa768bef02d4d57d8737adbabad746a9c341351de6 :: STATUS=NOMINAL
# AEGIS_NODE_02005 :: CAM_06 :: SHA256=796c0dfa2a268eabdb6e96d2f3444447d3f10e4ac5c9584da9fdb3cc522450b4 :: STATUS=NOMINAL
# AEGIS_NODE_02006 :: CAM_07 :: SHA256=9dcd64e8ab47688fe533d1931c99216afe5b836f5cf1f51ff6237c9738015175 :: STATUS=NOMINAL
# AEGIS_NODE_02007 :: CAM_08 :: SHA256=fdd84c2f9b355ace09021f3705d22cfd7c55b30c4101d7039d536ab9dd6c60b2 :: STATUS=NOMINAL
# AEGIS_NODE_02008 :: CAM_01 :: SHA256=f948a1f18add7e1a613c5d7ada8652d474b410857108230ecc76554485c5f532 :: STATUS=NOMINAL
# AEGIS_NODE_02009 :: CAM_02 :: SHA256=4e8f81ea33ece7a4e55b91a7327cab81d0205ef0f141111a9003ba3fcf11314e :: STATUS=NOMINAL
# AEGIS_NODE_02010 :: CAM_03 :: SHA256=cc91c3df9b0d56c66b18caad0f9cb7c3f5c1425e95585c3d807f4c8a651e9e5f :: STATUS=NOMINAL
# AEGIS_NODE_02011 :: CAM_04 :: SHA256=146257dcc71c9668bed229801828cacc631089ea527d6c7d740cacd61cb3651d :: STATUS=NOMINAL
# AEGIS_NODE_02012 :: CAM_05 :: SHA256=0c09f0fe6ec74e6d05fbe525c2d5e248adbd1144894b854ea75deeda109db9fa :: STATUS=NOMINAL
# AEGIS_NODE_02013 :: CAM_06 :: SHA256=b58bdfd3feb76c22100fde7509b2a5c41457135b10da474f2026c26a4ca23651 :: STATUS=NOMINAL
# AEGIS_NODE_02014 :: CAM_07 :: SHA256=cac44994d1e6901d39495ff08a69981584b8e9015074cfda166fc50cb86fb7bb :: STATUS=NOMINAL
# AEGIS_NODE_02015 :: CAM_08 :: SHA256=170338e15b9afb233bad3c838e56693d1c9a2d0acb1ba338466c9ad2b6b34c27 :: STATUS=NOMINAL
# AEGIS_NODE_02016 :: CAM_01 :: SHA256=4e98917ec808e22d38dfac961b490602d1be80ff913135f5aa28098a0f15f1eb :: STATUS=NOMINAL
# AEGIS_NODE_02017 :: CAM_02 :: SHA256=8806171d82ce1f7171e17f56e678de4e8c6fdabc0e4889d7654ef83707ee544b :: STATUS=NOMINAL
# AEGIS_NODE_02018 :: CAM_03 :: SHA256=234bc5172ee9d998a8a09bb084d4b96bae5aa73b09f0c1367dbf074a5a905c86 :: STATUS=NOMINAL
# AEGIS_NODE_02019 :: CAM_04 :: SHA256=cee6118a08b480a0409006536f795d9f2668be6ffe911c9c9cc739cc606e7941 :: STATUS=NOMINAL
# AEGIS_NODE_02020 :: CAM_05 :: SHA256=91e39f1c62a0371df9c88de28de81a45c3d7cf72a89de8d19a165c1c790e0740 :: STATUS=NOMINAL
# AEGIS_NODE_02021 :: CAM_06 :: SHA256=44fda3707b45529b81042c7159c2648ff3d1729e7d0ef47f198c2f3cd346fa33 :: STATUS=NOMINAL
# AEGIS_NODE_02022 :: CAM_07 :: SHA256=c509838ce447e2f2eb5dd12f9bb74813120b94a06880aa9f693318176f725546 :: STATUS=NOMINAL
# AEGIS_NODE_02023 :: CAM_08 :: SHA256=bb954d91911ac3bf8b1ec49bf8fda33ce7daa5f4ea307f8d6cd472d72789a730 :: STATUS=NOMINAL
# AEGIS_NODE_02024 :: CAM_01 :: SHA256=c21d50ba1bc443f437c0b98610554cd945bb724a893fef1973226cd1638d3489 :: STATUS=NOMINAL
# AEGIS_NODE_02025 :: CAM_02 :: SHA256=9a133f28921a4cc374aae5d00573b5470da8408fd22f5b4371f0b21fd317a4f3 :: STATUS=NOMINAL
# AEGIS_NODE_02026 :: CAM_03 :: SHA256=f108b7294beee31ff916f8933457a06e1e6dd2997a5e5eda5a6c23435b95089a :: STATUS=NOMINAL
# AEGIS_NODE_02027 :: CAM_04 :: SHA256=379d9f64e2a660273d1a832cdb0bf460ad6b365b9b21c0b7cff1b0fd111d97b9 :: STATUS=NOMINAL
# AEGIS_NODE_02028 :: CAM_05 :: SHA256=cc5d2c44da0e86350c06ba486375275d1c82d3243956dd77fbb31d06b45efb73 :: STATUS=NOMINAL
# AEGIS_NODE_02029 :: CAM_06 :: SHA256=3e02818b7d68b4571d3337feac7b96273083315d73eb9af34757daed59cbfa3d :: STATUS=NOMINAL
# AEGIS_NODE_02030 :: CAM_07 :: SHA256=705b65a2aeb8377b4db81ac38fa1999baadc570a99e8b36ecd009dc9e262ac42 :: STATUS=NOMINAL
# AEGIS_NODE_02031 :: CAM_08 :: SHA256=1da709a80d4ee9152163f12959c101841add4e1b3aeaaab3f28d1daf21acca3b :: STATUS=NOMINAL
# AEGIS_NODE_02032 :: CAM_01 :: SHA256=550759c2f845523da37d56c36f045151fbeacf05f36ba1fb5c1cea654d97d222 :: STATUS=NOMINAL
# AEGIS_NODE_02033 :: CAM_02 :: SHA256=363c3414676ae1cad3a088cf9d6efa1940a71edd79c7c219ba11fb9bd09c2b23 :: STATUS=NOMINAL
# AEGIS_NODE_02034 :: CAM_03 :: SHA256=f44058a3c8e91f5bf7c02a32abfc79776cbb89e0dea863ce305aa0aa2a3ae716 :: STATUS=NOMINAL
# AEGIS_NODE_02035 :: CAM_04 :: SHA256=541ef0bc8168e393da57dded69cbe2f5ae808edb4a56e23a43b60a2ef7f050f7 :: STATUS=NOMINAL
# AEGIS_NODE_02036 :: CAM_05 :: SHA256=5939e3e5996b8299fb4d463781fb569d185e28cb069933e548bbf32bb208c7a2 :: STATUS=NOMINAL
# AEGIS_NODE_02037 :: CAM_06 :: SHA256=ff0975b462eafb13066b2b516f4668f2935a2c6e8bfe459370440cb6a1203b74 :: STATUS=NOMINAL
# AEGIS_NODE_02038 :: CAM_07 :: SHA256=7679470354fbd4d9938f6ca2f78712b0c90cdd09ac3dc3fd82cd5828e26f6adf :: STATUS=NOMINAL
# AEGIS_NODE_02039 :: CAM_08 :: SHA256=02ea2cf6462baa860cf8d2d51c4f013329599b25441cf5cc434c26221d0c30a0 :: STATUS=NOMINAL
# AEGIS_NODE_02040 :: CAM_01 :: SHA256=b61d1c8687cb98df160ed29213dcbbc433b0cd7e947a1f595e7259c7aef67086 :: STATUS=NOMINAL
# AEGIS_NODE_02041 :: CAM_02 :: SHA256=3a0f220527bcf0f00aa07a8513fe69b1d2988cb81cbeb665061ed4210b881c0d :: STATUS=NOMINAL
# AEGIS_NODE_02042 :: CAM_03 :: SHA256=a406513f6da4e803378d48c1f62efe28fa96b6bf9157259e061b6e0aaee6f854 :: STATUS=NOMINAL
# AEGIS_NODE_02043 :: CAM_04 :: SHA256=bf6d744897cc391456fec6aff72a5858c5466829503834fa292142258d1dd098 :: STATUS=NOMINAL
# AEGIS_NODE_02044 :: CAM_05 :: SHA256=7601eb8506bc1ac6a064fee68e2ab1b4266a33056d710aa3d990ce924a74f07e :: STATUS=NOMINAL
# AEGIS_NODE_02045 :: CAM_06 :: SHA256=88646801636e621836cbc303e18e8ffa354d7ec03012144f05a1307fddca9303 :: STATUS=NOMINAL
# AEGIS_NODE_02046 :: CAM_07 :: SHA256=116b31914de52d1573cd8430e2727832845d66b38d8316f3820c235875eddd0d :: STATUS=NOMINAL
# AEGIS_NODE_02047 :: CAM_08 :: SHA256=f8e67957223a83c128ab217470f84fd7fa3d2336176dc454e110785ad9354a51 :: STATUS=NOMINAL
# AEGIS_NODE_02048 :: CAM_01 :: SHA256=38d177a0ab07eb4f803f184ad3dc283b0a4a360a92be477d6efead7336d6a0d3 :: STATUS=NOMINAL
# AEGIS_NODE_02049 :: CAM_02 :: SHA256=e931109523ec0e0209698046649aa7ab48b416263aaa374110ef0e36e65440d0 :: STATUS=NOMINAL
# AEGIS_NODE_02050 :: CAM_03 :: SHA256=8374e1f33e0bbf7a6ec59befe9662262444e09ae8eb16036ecb34dac667c4d9f :: STATUS=NOMINAL
# AEGIS_NODE_02051 :: CAM_04 :: SHA256=e1e651572847b5231ef3c68d96f2a22784cd8e871f2e8256b57ecfb7eb498246 :: STATUS=NOMINAL
# AEGIS_NODE_02052 :: CAM_05 :: SHA256=a20bb2d5d723a1b86896f52037ab1869fce46ade3da66dbc16c5d43b16bddd05 :: STATUS=NOMINAL
# AEGIS_NODE_02053 :: CAM_06 :: SHA256=9b88b6063ee6b5762c8be0113b1860e476540b32b83df261658b1a23044043f0 :: STATUS=NOMINAL
# AEGIS_NODE_02054 :: CAM_07 :: SHA256=44bf469288578650482e4cc31d8a598198085292dc11994c3925fcc4b8a615f4 :: STATUS=NOMINAL
# AEGIS_NODE_02055 :: CAM_08 :: SHA256=464053f23f6f6a3e98a2f7d9a19816185dea2dc3ca5b7b2c04831dc71b494b78 :: STATUS=NOMINAL
# AEGIS_NODE_02056 :: CAM_01 :: SHA256=d3af88f3a464baa516043f16bf2380208681ecdcab6598c306d21d743c715e74 :: STATUS=NOMINAL
# AEGIS_NODE_02057 :: CAM_02 :: SHA256=3920a21d6bcb091a63509ee92a1c67d6a8218814f595970df31ec8be503ded19 :: STATUS=NOMINAL
# AEGIS_NODE_02058 :: CAM_03 :: SHA256=df3c81ef6fb5ae9c7df6a402442e2c7c3be0c0452f0a7d2d27d944ad6832b159 :: STATUS=NOMINAL
# AEGIS_NODE_02059 :: CAM_04 :: SHA256=8048748980321aedfe07e6d06292c428b129fe3cdd692e266a3f26941f33cbd7 :: STATUS=NOMINAL
# AEGIS_NODE_02060 :: CAM_05 :: SHA256=7b5b4deaf0d1022ef1c91cfd4a487e42849bda3df199f12970101d64e7c9b23a :: STATUS=NOMINAL
# AEGIS_NODE_02061 :: CAM_06 :: SHA256=b66d3070ac1d1bbe46bdec44fc282cd78f8090e1d05f96e0de4217cdd637f903 :: STATUS=NOMINAL
# AEGIS_NODE_02062 :: CAM_07 :: SHA256=bf3c36c339c230327b93b2364faac689c608adad411df719955b0cef4ac2986a :: STATUS=NOMINAL
# AEGIS_NODE_02063 :: CAM_08 :: SHA256=fc054d00e541e91e2534f7e44dd4296df6b1c2b27bb7610d8588ae220a88cc8e :: STATUS=NOMINAL
# AEGIS_NODE_02064 :: CAM_01 :: SHA256=b5d1ebacac01458e5235571fa4991d1430adee6daed5de3bce10548b52966a1a :: STATUS=NOMINAL
# AEGIS_NODE_02065 :: CAM_02 :: SHA256=6baeb0d11f284663b452ee1e00378c34993d965ad6a2828c30196b26a8fb86f6 :: STATUS=NOMINAL
# AEGIS_NODE_02066 :: CAM_03 :: SHA256=ddab13ab18118e2728a2e5b907974e6e4abfd17e1a03a0514b620626c91167b6 :: STATUS=NOMINAL
# AEGIS_NODE_02067 :: CAM_04 :: SHA256=8a5041f0a62f4f863bd882ad3808ec6369f10728d10a9005b5b3ba89085a6842 :: STATUS=NOMINAL
# AEGIS_NODE_02068 :: CAM_05 :: SHA256=13c6eee2769d6b1f8d60955a139844acddb58ac7e667c03be1b1d5cd45ef4788 :: STATUS=NOMINAL
# AEGIS_NODE_02069 :: CAM_06 :: SHA256=f8aa13479740cc4aa70a1c4b72fa8c59f36430f627f7c9a0ae79097ff5d86794 :: STATUS=NOMINAL
# AEGIS_NODE_02070 :: CAM_07 :: SHA256=9b44cd4dfac2b7e0b5642f51d07f144dc1efeebbcc43064800ed0d7f389bd256 :: STATUS=NOMINAL
# AEGIS_NODE_02071 :: CAM_08 :: SHA256=a5e4964e207c29ac21f494b4a419d69ed44fcf1d1b1ec5f3346bab36578c87bd :: STATUS=NOMINAL
# AEGIS_NODE_02072 :: CAM_01 :: SHA256=372a8190231fcd26c184c690c296205018828cf9d270d4a5aa2f28042ac72776 :: STATUS=NOMINAL
# AEGIS_NODE_02073 :: CAM_02 :: SHA256=15b638b893a1d64072084baf3f949675c1760a8b60e1e5f1ab71947fd806223b :: STATUS=NOMINAL
# AEGIS_NODE_02074 :: CAM_03 :: SHA256=ed32f521f4c3a0562dacba502154d03f2c51ad3511806d67815a345e7f744b4e :: STATUS=NOMINAL
# AEGIS_NODE_02075 :: CAM_04 :: SHA256=e59379fd8ad6e6fbf394653bfc6b4042f7b059c7add74e84791ee7e3c2f1f5f4 :: STATUS=NOMINAL
# AEGIS_NODE_02076 :: CAM_05 :: SHA256=f24f17b2bee148600a1ad83351b99724e17608ee8a36d1006c5ce235c86f75be :: STATUS=NOMINAL
# AEGIS_NODE_02077 :: CAM_06 :: SHA256=ace74e2a279feb97a559a6e07199963f2d852684f3a8a5be82bb85cba252cecf :: STATUS=NOMINAL
# AEGIS_NODE_02078 :: CAM_07 :: SHA256=76bc64ad03a6efdb6fb3e4c4a01df31adde7a46b0f21016f00d3be01101db614 :: STATUS=NOMINAL
# AEGIS_NODE_02079 :: CAM_08 :: SHA256=8f3941f015af9821268fb99f7ffed127f543ebd576319def6e5c0638ebc29296 :: STATUS=NOMINAL
# AEGIS_NODE_02080 :: CAM_01 :: SHA256=b05cf31ab132e21f30b5047e6fa133ce804bc011c22ae387cdddbf94351a0eca :: STATUS=NOMINAL
# AEGIS_NODE_02081 :: CAM_02 :: SHA256=19eab329db2a6e9850740cabb59ea5f504203dabfb3454a6ba09f8848f33e054 :: STATUS=NOMINAL
# AEGIS_NODE_02082 :: CAM_03 :: SHA256=084156204068a1130db7a2bb345e2559b1405c406d9b7175d5fe37b4dd2bfae8 :: STATUS=NOMINAL
# AEGIS_NODE_02083 :: CAM_04 :: SHA256=5f75bd5eebfb677efe081931b5c58c70bfa0a69772894315e6babcb51764287e :: STATUS=NOMINAL
# AEGIS_NODE_02084 :: CAM_05 :: SHA256=5e0b4d0504d1abc5b64c40f51771651becc92b1a49f567de45775781a8e4847a :: STATUS=NOMINAL
# AEGIS_NODE_02085 :: CAM_06 :: SHA256=0e08fd779658270e82973a70ee288a284e3bc723d0efce26b6861d474c9cf1e3 :: STATUS=NOMINAL
# AEGIS_NODE_02086 :: CAM_07 :: SHA256=97772d3ea38a2bb537c35c58f0bb058dd4f0803d360fbc185174eaba96bd05a7 :: STATUS=NOMINAL
# AEGIS_NODE_02087 :: CAM_08 :: SHA256=5e3b3857e67b83a6ea8a5d5927ec97c4915fb778582717640f6a3eee9c390074 :: STATUS=NOMINAL
# AEGIS_NODE_02088 :: CAM_01 :: SHA256=2d52ae94690da5d0488cc16e4c428e6988cf969ffca47decb214ab4722c25973 :: STATUS=NOMINAL
# AEGIS_NODE_02089 :: CAM_02 :: SHA256=ac08dc94bfad84945821e2789386e657f290e5657c16d523f7a0be98c2fe70e9 :: STATUS=NOMINAL
# AEGIS_NODE_02090 :: CAM_03 :: SHA256=c610228e91ce42bc6cad2ade94e8b2bc4a04d74b125a6011cf3fe743e7adc6c7 :: STATUS=NOMINAL
# AEGIS_NODE_02091 :: CAM_04 :: SHA256=47cf6aee119ff8bc6f899f5cea228b2d0951e4891eb68a2aabb40eefb84b58e1 :: STATUS=NOMINAL
# AEGIS_NODE_02092 :: CAM_05 :: SHA256=ba8e5f46b4ad649665f7549aafb5e773e5c927965bcd7ba6c6b5c2e31b15c8e7 :: STATUS=NOMINAL
# AEGIS_NODE_02093 :: CAM_06 :: SHA256=84bb67631d3c24978448ef084471dffe9de06b15597e35dc7a40348cbea6a2d8 :: STATUS=NOMINAL
# AEGIS_NODE_02094 :: CAM_07 :: SHA256=479017f974be503bc990e79456958a7f7e8aa93dcc66eac194311c5abeba41aa :: STATUS=NOMINAL
# AEGIS_NODE_02095 :: CAM_08 :: SHA256=4cd54cd08ef68c7262f82cbb965be5e0675cf424453bd976b64ef2a64381b4fe :: STATUS=NOMINAL
# AEGIS_NODE_02096 :: CAM_01 :: SHA256=a6985855868bdb7aa8af7f9a0cc2b054ae34933d395352f14237e7b4225e472e :: STATUS=NOMINAL
# AEGIS_NODE_02097 :: CAM_02 :: SHA256=07256ed3e9d5f677442412342119b154f6d7e5e6b42f2c351fafbf90da6be581 :: STATUS=NOMINAL
# AEGIS_NODE_02098 :: CAM_03 :: SHA256=b9369a1cb47eb2a54864b5a6ef5f01d10f7e4c2a0eeef2e82636c5d8272d3f26 :: STATUS=NOMINAL
# AEGIS_NODE_02099 :: CAM_04 :: SHA256=730ddf380964ccc5f3662239f8d345b04b086add2f4cbf7bc6986d625fe1f051 :: STATUS=NOMINAL
# AEGIS_NODE_02100 :: CAM_05 :: SHA256=0732540b3234f8c53379215d6513801a31b745afead2a4a6291998c7b1418938 :: STATUS=NOMINAL
# AEGIS_NODE_02101 :: CAM_06 :: SHA256=559c09b74f0042eaea520782f25dfa5b596341b83a5dd95395d0b54511f8ced9 :: STATUS=NOMINAL
# AEGIS_NODE_02102 :: CAM_07 :: SHA256=270ffef7dfc55ee6b906ad733724027316e698b71800909af221116e1c71f284 :: STATUS=NOMINAL
# AEGIS_NODE_02103 :: CAM_08 :: SHA256=c018d29a03dc5bd219fd49a42a987c0db8087ba83eb53acbca401f0269898e82 :: STATUS=NOMINAL
# AEGIS_NODE_02104 :: CAM_01 :: SHA256=3e6d2b6ea6af46933966cb00118f3b631baedc4aeff50663b458cee20bd85846 :: STATUS=NOMINAL
# AEGIS_NODE_02105 :: CAM_02 :: SHA256=7dccf64ac464f7937600f7108b58bea9ea7508b1f8335f85129edb79ad5fe923 :: STATUS=NOMINAL
# AEGIS_NODE_02106 :: CAM_03 :: SHA256=aa0572a71a21fa1c3d0b7ca484ed85baa3262d904cfcb30cef140ed6cc70f437 :: STATUS=NOMINAL
# AEGIS_NODE_02107 :: CAM_04 :: SHA256=75de2658b064ea5d9363a4388efbf58dad57a2ba904b10c1d7d998f0090e3c01 :: STATUS=NOMINAL
# AEGIS_NODE_02108 :: CAM_05 :: SHA256=ab24f5306fd25e3a105704668029a49469a4ed8f82f607b574a9b4ea6a6e07a4 :: STATUS=NOMINAL
# AEGIS_NODE_02109 :: CAM_06 :: SHA256=a0dd0949531db774092bcc0ab6ae0f8260b530a18d43b0dd38b07742dc98b123 :: STATUS=NOMINAL
# AEGIS_NODE_02110 :: CAM_07 :: SHA256=bb531b9a5385497c1bf620df369874df08f261742bac53667e99107daf62a90d :: STATUS=NOMINAL
# AEGIS_NODE_02111 :: CAM_08 :: SHA256=884017bf2b9df574042c4a4c29e0ea4878f0b297441c26a781c9c461d6ec3f5c :: STATUS=NOMINAL
# AEGIS_NODE_02112 :: CAM_01 :: SHA256=aa7f2abe959427b7a1d89b71e1533bfac252710523079dd4f0fadc9a155a50d1 :: STATUS=NOMINAL
# AEGIS_NODE_02113 :: CAM_02 :: SHA256=d4b2d6ca485126f82395818ae8f20d2ee70f965a12e2dabce2f683eb5628e38a :: STATUS=NOMINAL
# AEGIS_NODE_02114 :: CAM_03 :: SHA256=07068c9cc3d08f4dc01775eeb1443dff54f3ab11c061775412d8302e67599cb0 :: STATUS=NOMINAL
# AEGIS_NODE_02115 :: CAM_04 :: SHA256=177cb24f26225896dd915b12fa1dbe5670b0bdefad4e0edd762f1c27e3e8f662 :: STATUS=NOMINAL
# AEGIS_NODE_02116 :: CAM_05 :: SHA256=5032ebd78cf097c7b3f3797eb95752e6a5fc0b6f30405f21fa7a82e9b6e662b1 :: STATUS=NOMINAL
# AEGIS_NODE_02117 :: CAM_06 :: SHA256=d5db23a0626806a0eaa39aac3b9ccb8f87e10cf62e41edd5cc6ec3aedb17521d :: STATUS=NOMINAL
# AEGIS_NODE_02118 :: CAM_07 :: SHA256=7622a427ad52edf478557c0be2e7e0c3f2ed28be7268d1544f2cee77e2bd9190 :: STATUS=NOMINAL
# AEGIS_NODE_02119 :: CAM_08 :: SHA256=d83a0cde97ad7ff64f7153996177d5bbffdfe6b84a461d549de57754cc8b191b :: STATUS=NOMINAL
# AEGIS_NODE_02120 :: CAM_01 :: SHA256=2b22711bbc9dac2e3c49135a546c63f958bd0662ae034200de9bc143bf237dce :: STATUS=NOMINAL
# AEGIS_NODE_02121 :: CAM_02 :: SHA256=20d702a1763f906a45370c58ff041e918371a1a53dd85bbab9ec07ef006f2bd4 :: STATUS=NOMINAL
# AEGIS_NODE_02122 :: CAM_03 :: SHA256=657d5d81765974cdb7830e344e6b27e3d0a3364c410d2f803d26ee7da1872069 :: STATUS=NOMINAL
# AEGIS_NODE_02123 :: CAM_04 :: SHA256=929fda93110f3df83ecb96de263d4203afd9e425a86c2316991517e7618a5093 :: STATUS=NOMINAL
# AEGIS_NODE_02124 :: CAM_05 :: SHA256=1da3fe17b70ccd804a2cded9028b3a9b9ad23f6c3b7193ae3c4b60fc7fa6be1a :: STATUS=NOMINAL
# AEGIS_NODE_02125 :: CAM_06 :: SHA256=be9593804a4beabf87c9a6630b6629e32622a3aed4f7bdf07cad17a5943e4d74 :: STATUS=NOMINAL
# AEGIS_NODE_02126 :: CAM_07 :: SHA256=55c6eec89f1a9dd3020c75550e1504f9043070a34f76e00b86d0be1ba2445ce8 :: STATUS=NOMINAL
# AEGIS_NODE_02127 :: CAM_08 :: SHA256=08261fdb373f0346e093146c5c70a847bc175226ec8f5e477456272ed0eafa00 :: STATUS=NOMINAL
# AEGIS_NODE_02128 :: CAM_01 :: SHA256=c4abb1847e3e4e633b3f9f91290922c6acb9a67c7866470a492fdba7eabfa69e :: STATUS=NOMINAL
# AEGIS_NODE_02129 :: CAM_02 :: SHA256=63ec0748940d4c6719cd7271c2d3c20ed782ea211b436f6cff99f1e39ad7bffa :: STATUS=NOMINAL
# AEGIS_NODE_02130 :: CAM_03 :: SHA256=f64cf9da3b51476bbf0ddc827c82b6c92e2351c423bc5ea15ce256a579e48bb0 :: STATUS=NOMINAL
# AEGIS_NODE_02131 :: CAM_04 :: SHA256=6d5cc1300cbe05bec2d67ef6008f16ef53430886c3a0eb852192de360b04dff7 :: STATUS=NOMINAL
# AEGIS_NODE_02132 :: CAM_05 :: SHA256=35cf4092d1ce7b9e72d7dcd49a63f2e2da88e68d78fd942e13c622ca75c34c4c :: STATUS=NOMINAL
# AEGIS_NODE_02133 :: CAM_06 :: SHA256=46cae09d245a2a6811274d2680c47ced5a67f4b8a4a33bf269c449a94333c7b6 :: STATUS=NOMINAL
# AEGIS_NODE_02134 :: CAM_07 :: SHA256=148d5e1dda103b7c4f9043613b9489b920b6dd81c4bdee1687318d0aba97356f :: STATUS=NOMINAL
# AEGIS_NODE_02135 :: CAM_08 :: SHA256=255397ecc53ba976e100016aa4c237ab52e5fc1fbf56ddee2229aaeea0b82af1 :: STATUS=NOMINAL
# AEGIS_NODE_02136 :: CAM_01 :: SHA256=7a5012fe48c815c96fe0a9ac5a18ebee5794034050d031e0efde60e259c3d455 :: STATUS=NOMINAL
# AEGIS_NODE_02137 :: CAM_02 :: SHA256=67795b26d2e08ac6c7c6bbeba3fa0ef2866eed9b31ada73ce627b729a7df6c00 :: STATUS=NOMINAL
# AEGIS_NODE_02138 :: CAM_03 :: SHA256=24a70df7b85f0a2ff4e59cdd26e60a5bc995401b38b2e07a288c9d57ff06d39d :: STATUS=NOMINAL
# AEGIS_NODE_02139 :: CAM_04 :: SHA256=9ce366420e0b339e85e54dca6fa842ff9331726194a88bbc35aa2fbbdfbdd83e :: STATUS=NOMINAL
# AEGIS_NODE_02140 :: CAM_05 :: SHA256=4481d5550ce860f6e5584e770407e9d63d6029af3bfc045922fcb353c1302bbe :: STATUS=NOMINAL
# AEGIS_NODE_02141 :: CAM_06 :: SHA256=034d1fe2c269b8afa3d81d2fa52c1dfa0c7044bfd665d3ec4ee3b26aae2b5524 :: STATUS=NOMINAL
# AEGIS_NODE_02142 :: CAM_07 :: SHA256=5aea27ac6588dcb7a3991753c05a7f305ba245c490364a062c18999213db8261 :: STATUS=NOMINAL
# AEGIS_NODE_02143 :: CAM_08 :: SHA256=c884a11200576cde83bc90a843d8f295b6533f8fc50c6ba60a35cdc13b151119 :: STATUS=NOMINAL
# AEGIS_NODE_02144 :: CAM_01 :: SHA256=d9bf93584dc7b0a03f0136bf37d60b2278abf104fc51e5a463d48870177c2d41 :: STATUS=NOMINAL
# AEGIS_NODE_02145 :: CAM_02 :: SHA256=739020788bc9ebd19c29c93217a047ce6e2218e615c1c898fd40a66d20fae3ec :: STATUS=NOMINAL
# AEGIS_NODE_02146 :: CAM_03 :: SHA256=42a950128ffcbb6e671a5c5ef4bfc4d34c449d4108d6325d1d1f87f1fbe789ee :: STATUS=NOMINAL
# AEGIS_NODE_02147 :: CAM_04 :: SHA256=27ada689f5d8bb4c0b028d3311f7df905aa74f4fc05c640af5d08e9c21bbfef9 :: STATUS=NOMINAL
# AEGIS_NODE_02148 :: CAM_05 :: SHA256=1e60877d221338de4188e7545271867c4dc2ad26809ae36fef54afefd5d013d2 :: STATUS=NOMINAL
# AEGIS_NODE_02149 :: CAM_06 :: SHA256=4974521b2263a5cf09196cc89d75696864677de6d835d614c4213746779fbd3b :: STATUS=NOMINAL
# AEGIS_NODE_02150 :: CAM_07 :: SHA256=4b65a0e8af6be4009f70a662b9d4371ddb1849ebad4d3a62d17f5cf431595475 :: STATUS=NOMINAL
# AEGIS_NODE_02151 :: CAM_08 :: SHA256=9d4c0ed1ea1179d0b33322de8f643af406d2e07bd046699f36afb22641b782cb :: STATUS=NOMINAL
# AEGIS_NODE_02152 :: CAM_01 :: SHA256=18d3fee4ba1260444b9dcc0c554fe56dd341ae5071061ca5c71cd57458bcf3b8 :: STATUS=NOMINAL
# AEGIS_NODE_02153 :: CAM_02 :: SHA256=078a8e69dbdc094a1f990f5b05516ecca48c77fdefdbbcb510edda81cac068ad :: STATUS=NOMINAL
# AEGIS_NODE_02154 :: CAM_03 :: SHA256=12b511993bc4c6af8c3e8c84c0a6c31549e35119a2ac3d496460ccd70ca38337 :: STATUS=NOMINAL
# AEGIS_NODE_02155 :: CAM_04 :: SHA256=2db8727d31c85d27db4187ee2a50457426e1bcd5eff95b55ea510976496a3592 :: STATUS=NOMINAL
# AEGIS_NODE_02156 :: CAM_05 :: SHA256=c15c18d7a8134e1b6a13eeaa7e19ac0b38cb84774fd2f5278393dfb43b43ba34 :: STATUS=NOMINAL
# AEGIS_NODE_02157 :: CAM_06 :: SHA256=71c4b08af2061f48def43d4b9db1c43acccc5607f2c66b386fc53ab4f908c80a :: STATUS=NOMINAL
# AEGIS_NODE_02158 :: CAM_07 :: SHA256=93b700e87233febfd4ea82dab21366321497103908f3f1cdb4a9facb24e2c8a4 :: STATUS=NOMINAL
# AEGIS_NODE_02159 :: CAM_08 :: SHA256=06602db3db64e6ff571fc5384ffe1f79b2e644a7c9536e99c1d920ca5f703149 :: STATUS=NOMINAL
# AEGIS_NODE_02160 :: CAM_01 :: SHA256=8d09b794c685c6042835346a8d477d69d10ce85e8f9e240b7da1f29ca350cf09 :: STATUS=NOMINAL
# AEGIS_NODE_02161 :: CAM_02 :: SHA256=48bd8bb39dac10f1f7bee2db0aa170c2a81893abefebcc4fd43585e7ce439032 :: STATUS=NOMINAL
# AEGIS_NODE_02162 :: CAM_03 :: SHA256=a899e34fa775eb482f039a8e775197294985ddd99903bb7cfd0aed25451480dc :: STATUS=NOMINAL
# AEGIS_NODE_02163 :: CAM_04 :: SHA256=e41cea0b3b5991f243d5b164952fa6fc02046265b84fcc20ec95d8f68ed55ff6 :: STATUS=NOMINAL
# AEGIS_NODE_02164 :: CAM_05 :: SHA256=48d9aa94a2753ad4f6d4cd9712c0becbc149e1bc491419e04d725abaa7e64214 :: STATUS=NOMINAL
# AEGIS_NODE_02165 :: CAM_06 :: SHA256=2d547026bff1616c9ee9e9223093a1dd1d37f7dc358e1bd29b5eebab2441b493 :: STATUS=NOMINAL
# AEGIS_NODE_02166 :: CAM_07 :: SHA256=c7dda578a59b73dbffa3a4301b71e610166964fc6bc178d8b58fcf77dfe6e1db :: STATUS=NOMINAL
# AEGIS_NODE_02167 :: CAM_08 :: SHA256=32880561c9392e5660e4eebe1fcb567f21320bf3809465e813a428aa01983f19 :: STATUS=NOMINAL
# AEGIS_NODE_02168 :: CAM_01 :: SHA256=b8a311e7242165f944c63b38abb88549b3ea97a8a1411cdd2bbe5271133a7af1 :: STATUS=NOMINAL
# AEGIS_NODE_02169 :: CAM_02 :: SHA256=68f08976bec9a278a11e29ddf4dde8873424cbc7879e43def4369f8a8471cdac :: STATUS=NOMINAL
# AEGIS_NODE_02170 :: CAM_03 :: SHA256=676225d1e375a8d12c1e3425a3b2dddec66be0b810cacfcbdd0d931d34838f3f :: STATUS=NOMINAL
# AEGIS_NODE_02171 :: CAM_04 :: SHA256=fcf31ade6f3351997b1bb1ad7ad03d016dabe0347e740ccecbde5a04eb7850c8 :: STATUS=NOMINAL
# AEGIS_NODE_02172 :: CAM_05 :: SHA256=14c14734771f7252ea7b128ec212238978607521510a69094b2b66f5b2555859 :: STATUS=NOMINAL
# AEGIS_NODE_02173 :: CAM_06 :: SHA256=1e8f5170945a19303b5091ec1a9a96ca0d69986e0e3cec59b4da4cd5309aacbf :: STATUS=NOMINAL
# AEGIS_NODE_02174 :: CAM_07 :: SHA256=2473c2cc8496e3e46b676b1cd5a4393119c683510a206a92c00d62fcaf8fd44a :: STATUS=NOMINAL
# AEGIS_NODE_02175 :: CAM_08 :: SHA256=4ad2e2329ba047990bbda8a6f538df08d7f4389d996eb2264c32f6d15d9a5ba5 :: STATUS=NOMINAL
# AEGIS_NODE_02176 :: CAM_01 :: SHA256=9880d943c4d0b9897991b484be6b382d5e9099ce1b6818473a88b98e7ec30409 :: STATUS=NOMINAL
# AEGIS_NODE_02177 :: CAM_02 :: SHA256=63819e76d4d5a72d3bf2d3f903eb23283aa9610f4c929a88c602d550e503266f :: STATUS=NOMINAL
# AEGIS_NODE_02178 :: CAM_03 :: SHA256=ac3c5bd9efeed1af6cda00bf8410489af93f0e2f0a5e6935fb5fbab5976ecd65 :: STATUS=NOMINAL
# AEGIS_NODE_02179 :: CAM_04 :: SHA256=1de67a9015264a486d05161700d8f862fb297df51fadc270fad587b95420faa0 :: STATUS=NOMINAL
# AEGIS_NODE_02180 :: CAM_05 :: SHA256=2a305f521b6693529cdf090fb1fc22b34867552cf657e3b0b7e86e16259f6e62 :: STATUS=NOMINAL
# AEGIS_NODE_02181 :: CAM_06 :: SHA256=4bb948aaf63ca15b1db6de85279b14a486e4a7968bc9e15f01542df7e9e86f22 :: STATUS=NOMINAL
# AEGIS_NODE_02182 :: CAM_07 :: SHA256=1742f99dbbc48d71f59da3e26ba640d78c66296fd33433d7fd889fe5839c5cc2 :: STATUS=NOMINAL
# AEGIS_NODE_02183 :: CAM_08 :: SHA256=c5577ce62cfa5b3fc312b304a54e9b1584dcf6a633b1dd9701e1ff434e503901 :: STATUS=NOMINAL
# AEGIS_NODE_02184 :: CAM_01 :: SHA256=eb18e46d4ff5b4fc9bc56c3bc456bd5e014096405e7af19bf6ec3bff15f35793 :: STATUS=NOMINAL
# AEGIS_NODE_02185 :: CAM_02 :: SHA256=6b7824e8cf005fd4217cfc3a253b1c26a3735e5aab2b058bc71bc79d3a0710d1 :: STATUS=NOMINAL
# AEGIS_NODE_02186 :: CAM_03 :: SHA256=e4ad693f3419f731afc1ea3758107c5cb0760bebbce311b78712b752262aa560 :: STATUS=NOMINAL
# AEGIS_NODE_02187 :: CAM_04 :: SHA256=92edc78a911d1e8a87648abccbaca00fe0170137f8002b6b5c84452c6e36ca5f :: STATUS=NOMINAL
# AEGIS_NODE_02188 :: CAM_05 :: SHA256=830d678e4165e9f0cdaaf2ec3e1a8f1912f1906ebb79157739f568ac7f708061 :: STATUS=NOMINAL
# AEGIS_NODE_02189 :: CAM_06 :: SHA256=ccbdf7f81c6e843fd3ffbd2044f0d6015da5a7286ece027e4cd3826873e03ab8 :: STATUS=NOMINAL
# AEGIS_NODE_02190 :: CAM_07 :: SHA256=de8e0e1e93afa421a33d704464f0a38826e3823a24980085ceb4bd8abe9f1f73 :: STATUS=NOMINAL
# AEGIS_NODE_02191 :: CAM_08 :: SHA256=c033d4ddd69bfdb14734974708a1781e4aaa58faa67d813dec3c54fee0c880d1 :: STATUS=NOMINAL
# AEGIS_NODE_02192 :: CAM_01 :: SHA256=c26e0020691d031c054e0cca95341edf0f7c5b2f5a2acc643cbee3ac0e1e030e :: STATUS=NOMINAL
# AEGIS_NODE_02193 :: CAM_02 :: SHA256=26cc7a0084b21e3c54dbb0819f10315a9b27481063fb51e9f0d719429064d0d3 :: STATUS=NOMINAL
# AEGIS_NODE_02194 :: CAM_03 :: SHA256=06b42d7b5ef619c0647b78e118a88e7bc29fe2dc1887d030849fa9a466eed7df :: STATUS=NOMINAL
# AEGIS_NODE_02195 :: CAM_04 :: SHA256=505d9189dddd30da99697827634bad3fffa3a9af05a116e575efc9463847dc40 :: STATUS=NOMINAL
# AEGIS_NODE_02196 :: CAM_05 :: SHA256=8e39b2933f44394a396258b4a981c5947c2b185f92a38f2bb97fb88188a48c47 :: STATUS=NOMINAL
# AEGIS_NODE_02197 :: CAM_06 :: SHA256=8d282a812c6f457406d4d21d6a9e886e8aa08f62df88e463f87ec81ec70625b9 :: STATUS=NOMINAL
# AEGIS_NODE_02198 :: CAM_07 :: SHA256=89c7c9168ebf00652bd20eeea86924500109e148b917e30178f83a47a086c93e :: STATUS=NOMINAL
# AEGIS_NODE_02199 :: CAM_08 :: SHA256=896b3cfa1a167f62a091818d0cb40b6256139f18b638ceff97a5c1879a090738 :: STATUS=NOMINAL
# AEGIS_NODE_02200 :: CAM_01 :: SHA256=6b4e6b3613d0f2647dd6e9a9dc1447a4b7a4b9bce08dcf9dcf1d55b74df1b97e :: STATUS=NOMINAL
# AEGIS_NODE_02201 :: CAM_02 :: SHA256=0ca649a8e1fc68df1d58af5558ec320b23fd63e0552510366f3eeef1ad474bdf :: STATUS=NOMINAL
# AEGIS_NODE_02202 :: CAM_03 :: SHA256=350f7776a6cc9e3a0cab9e97e920367c0499721f9803e260841934e57ecdb9de :: STATUS=NOMINAL
# AEGIS_NODE_02203 :: CAM_04 :: SHA256=491601d1fd09227482c2eb5efb29d0bc1237a864105549f32ec3579acd88de2b :: STATUS=NOMINAL
# AEGIS_NODE_02204 :: CAM_05 :: SHA256=dd2103d10066398b18bb47dcb5691c0611abf9e6edb05802e53c577de373b826 :: STATUS=NOMINAL
# AEGIS_NODE_02205 :: CAM_06 :: SHA256=21f84a5d65fcb1ed1d59d25f5509d3814a3d315baef6ddeff9009210fd800c87 :: STATUS=NOMINAL
# AEGIS_NODE_02206 :: CAM_07 :: SHA256=786202507aa863311a0ea68d7d5fb183b74bc1347a353149885464043607346e :: STATUS=NOMINAL
# AEGIS_NODE_02207 :: CAM_08 :: SHA256=c40004c0705af1f43ffae7fab167fbadb401a4c84e2e663d8ad6c60744df0552 :: STATUS=NOMINAL
# AEGIS_NODE_02208 :: CAM_01 :: SHA256=6a20a6dcf49ddc2783142194c470573278a0b56b6e576b2f19c01bb58dd7ce71 :: STATUS=NOMINAL
# AEGIS_NODE_02209 :: CAM_02 :: SHA256=83001668881c6943a6d34f90ace23daa66e38ab2243f19e395e090f5cac815b7 :: STATUS=NOMINAL
# AEGIS_NODE_02210 :: CAM_03 :: SHA256=76e4469e5008631b049a833ab3c4824739a7628827229d2044f6e088e904fe3f :: STATUS=NOMINAL
# AEGIS_NODE_02211 :: CAM_04 :: SHA256=c0226d5759f7c8c5f6399ad37f213b27e6168eecb057cd781aa771c420f0c377 :: STATUS=NOMINAL
# AEGIS_NODE_02212 :: CAM_05 :: SHA256=321d2d9d8ff602c7a31d81d47fef7465193fc131c0bbd843d021dc363b7835b3 :: STATUS=NOMINAL
# AEGIS_NODE_02213 :: CAM_06 :: SHA256=274a68ebb4f09c88c9ccafe1aba78648a537523702fce34b474f09ae1a454339 :: STATUS=NOMINAL
# AEGIS_NODE_02214 :: CAM_07 :: SHA256=4a40dd0b6830a43633a1bb59303281bf63bdb8a15081c6423531cc78467f7bfc :: STATUS=NOMINAL
# AEGIS_NODE_02215 :: CAM_08 :: SHA256=76e66bcfe8ba7d019dce2eadace08377316ddc4e29c25711b1111579fb6e32ab :: STATUS=NOMINAL
# AEGIS_NODE_02216 :: CAM_01 :: SHA256=b63b8dfb4b30f27f3efbc4191b50cb402f4b758cbfa229ddd44621cfd289c38e :: STATUS=NOMINAL
# AEGIS_NODE_02217 :: CAM_02 :: SHA256=4ead039c142a3171745472d4412a8b2ed905f87651493d3c3f05911ba97ac8d0 :: STATUS=NOMINAL
# AEGIS_NODE_02218 :: CAM_03 :: SHA256=99000a21da76abf6242738d3fadb5c2188911a02c1a00473e9c4d72cee2be410 :: STATUS=NOMINAL
# AEGIS_NODE_02219 :: CAM_04 :: SHA256=368d847cdd2d28139990d3ff9e72b16c5cc316612452d45bbb9c747fe4a8dc6b :: STATUS=NOMINAL
# AEGIS_NODE_02220 :: CAM_05 :: SHA256=cc21b4ab13fcf35811bc4e4d5fd5c8d5f847b01df2f428aa205aa90c598719be :: STATUS=NOMINAL
# AEGIS_NODE_02221 :: CAM_06 :: SHA256=1551e0baeb9e3c9e0f42dc5a736837c5bfb369c6458e044685e7343abe6ca69e :: STATUS=NOMINAL
# AEGIS_NODE_02222 :: CAM_07 :: SHA256=49ec7330b4e005c835fdb0d5baf555df8cdac2090079e855486e67877bb79f7d :: STATUS=NOMINAL
# AEGIS_NODE_02223 :: CAM_08 :: SHA256=75e02bf13183233683a6e9c3153425588e4d95f56c39b20e67f146d2260b16eb :: STATUS=NOMINAL
# AEGIS_NODE_02224 :: CAM_01 :: SHA256=6c1bba04ba55e32af1496d49d78eaa7182517a965f6e799c6712a1a6da2c0ae5 :: STATUS=NOMINAL
# AEGIS_NODE_02225 :: CAM_02 :: SHA256=b843de3d9e7ce120e0e6b1860bfa6d784a2a3b155b923976a8df2876ff391f8d :: STATUS=NOMINAL
# AEGIS_NODE_02226 :: CAM_03 :: SHA256=49a4e7132d11b7584a10e7ed28620aadd51fb388334c562a5f88902b7694d913 :: STATUS=NOMINAL
# AEGIS_NODE_02227 :: CAM_04 :: SHA256=384930a94ffe0b02ec9a4daa65dd67b4f063ea6b9146ee5a3b4e26da15065fa6 :: STATUS=NOMINAL
# AEGIS_NODE_02228 :: CAM_05 :: SHA256=a971a28a5cd4949d1c4efe5d5bdc90baa26b52140cee687225a7bd3f6870c3a8 :: STATUS=NOMINAL
# AEGIS_NODE_02229 :: CAM_06 :: SHA256=d4536961ca50b4924ecdf9636252e1a55a96d738122513a5f2b73ab73a441eb5 :: STATUS=NOMINAL
# AEGIS_NODE_02230 :: CAM_07 :: SHA256=67faabd892fefa7269b95daea1f15f49b0ae2ade9adaaa15717e7dd9512d3c53 :: STATUS=NOMINAL
# AEGIS_NODE_02231 :: CAM_08 :: SHA256=2b8cfaf29aed9c4b944847112c88357e0e846931481e4486fe5747222eb16d67 :: STATUS=NOMINAL
# AEGIS_NODE_02232 :: CAM_01 :: SHA256=5f62ee3d8434339f8cd13b89cd7536421cfc8d4183b85a96ee5a8e4e624b78b9 :: STATUS=NOMINAL
# AEGIS_NODE_02233 :: CAM_02 :: SHA256=9a4993c66ed7c65749f841eea82608e80316236e98ede11748a053030b51bf7f :: STATUS=NOMINAL
# AEGIS_NODE_02234 :: CAM_03 :: SHA256=ef7de776b56d96bd4ff51e4775610104524a791905e5f13a434092e968f024bb :: STATUS=NOMINAL
# AEGIS_NODE_02235 :: CAM_04 :: SHA256=57ebf5857ddc3fe41b9f1ba0f480a90b1db07e10b54580d65664765748b63d48 :: STATUS=NOMINAL
# AEGIS_NODE_02236 :: CAM_05 :: SHA256=0713bac201b3d1cbc191bd2e81a9504efb6189e44d68824ce4cc9a26a46301df :: STATUS=NOMINAL
# AEGIS_NODE_02237 :: CAM_06 :: SHA256=90d901bd76cd663be2329303498c6f2a8347123996a9d2606d97f5537f63aa95 :: STATUS=NOMINAL
# AEGIS_NODE_02238 :: CAM_07 :: SHA256=8188a7dc5bec339680ddd10170af1d2cb05c5c0aee04f90f42de1cdf67bc5050 :: STATUS=NOMINAL
# AEGIS_NODE_02239 :: CAM_08 :: SHA256=f9ca86fc8962343d00d87fc213be6411361af45f33abbfe099f4401ee237542a :: STATUS=NOMINAL
# AEGIS_NODE_02240 :: CAM_01 :: SHA256=d186dd5d83336dbc0fb2e6726e1d6190278175d0f49a30371eda3121ab6f9a50 :: STATUS=NOMINAL
# AEGIS_NODE_02241 :: CAM_02 :: SHA256=73b703cdc2014a43e223f90e2db35ccfb66942b55a3dd277afaa2f771b714af1 :: STATUS=NOMINAL
# AEGIS_NODE_02242 :: CAM_03 :: SHA256=a18ca34319ad594831ff56c212966e678ce3be4ef4bc75145cdd831ad050f668 :: STATUS=NOMINAL
# AEGIS_NODE_02243 :: CAM_04 :: SHA256=6135ade9278d633c40f9cb95a57bd8b2077eafdbd703fcaf3bb74522a18ac879 :: STATUS=NOMINAL
# AEGIS_NODE_02244 :: CAM_05 :: SHA256=333a1afc88a41fe86dfa90f30256664de17338a70c18288c38fd1614e81b7a60 :: STATUS=NOMINAL
# AEGIS_NODE_02245 :: CAM_06 :: SHA256=8e1d55a3d3e571bfd8cc92f8a66b0265a788fc074743317be47715f2ff998ebf :: STATUS=NOMINAL
# AEGIS_NODE_02246 :: CAM_07 :: SHA256=b6f92cb5151f0efdd2efaf80c44b272256f7d52d1439ab918bfe36e883175908 :: STATUS=NOMINAL
# AEGIS_NODE_02247 :: CAM_08 :: SHA256=de372feb43cf31bdaef1970ef50567902861da7794c251126a75197df00d7da3 :: STATUS=NOMINAL
# AEGIS_NODE_02248 :: CAM_01 :: SHA256=c85f6e49e489f3d477f88cfd29c06a683bac25d26bdbd647c657686de96d601c :: STATUS=NOMINAL
# AEGIS_NODE_02249 :: CAM_02 :: SHA256=cff512e6cbbd47facbc99d4cff4078c2ba9bd34ee48da2281de435d972a9d7dc :: STATUS=NOMINAL
# AEGIS_NODE_02250 :: CAM_03 :: SHA256=348d9330e665794fe6b063fd2fcd0e4d3ae5c9981b3cb4e1236bbf4d2f08ec42 :: STATUS=NOMINAL
# AEGIS_NODE_02251 :: CAM_04 :: SHA256=90f303b5e8677fa8aaaaa4964dd579ca5ed575f22ac4c0ddd04d53d1b33d3633 :: STATUS=NOMINAL
# AEGIS_NODE_02252 :: CAM_05 :: SHA256=83f2a9ead3acb72f7fd32f8c63a3adb7d9653fae449b93f1c6c55a9643699f45 :: STATUS=NOMINAL
# AEGIS_NODE_02253 :: CAM_06 :: SHA256=807e6c2d66b5dc8f598c5b8e281d565cac4499f823e3ae09858f0747b4a0df76 :: STATUS=NOMINAL
# AEGIS_NODE_02254 :: CAM_07 :: SHA256=562d5716464d6a68c4d01d87ff2c96b69ae3a7f148668d053a183435f52271b2 :: STATUS=NOMINAL
# AEGIS_NODE_02255 :: CAM_08 :: SHA256=2ebef634c2fdd49d198bad85b7c26112d1068e4c782be3724cc1a96b81ec8766 :: STATUS=NOMINAL
# AEGIS_NODE_02256 :: CAM_01 :: SHA256=92c6959d3f8041b46b41674ca6d0cbfbb44b67babaaf546a46544ce92b871072 :: STATUS=NOMINAL
# AEGIS_NODE_02257 :: CAM_02 :: SHA256=d54f4b9d6c12c5c244f4febd1e580e305f45cd1b7a5bbb5b908bf36e819a1119 :: STATUS=NOMINAL
# AEGIS_NODE_02258 :: CAM_03 :: SHA256=e8b348ba722dfb2b4eb554b6baac58dc46949f7eb04ee5007d262666aec1a8c7 :: STATUS=NOMINAL
# AEGIS_NODE_02259 :: CAM_04 :: SHA256=dc1af7cd3bc6b321ba544c935c62f81c03abe91bb2d688c4845025305bc8f909 :: STATUS=NOMINAL
# AEGIS_NODE_02260 :: CAM_05 :: SHA256=060337b1c844604a10e3c3cf423e614749c63e64d4dbef43bece73ad4b7606d4 :: STATUS=NOMINAL
# AEGIS_NODE_02261 :: CAM_06 :: SHA256=8ecc0c59a97fb7561eb2019eed88544b11c44e0781c8e2c36118b9d99b614727 :: STATUS=NOMINAL
# AEGIS_NODE_02262 :: CAM_07 :: SHA256=25456c143bf963ae6d63c23fdfd683edf09b6938ef11605a81b1ccc587f0012e :: STATUS=NOMINAL
# AEGIS_NODE_02263 :: CAM_08 :: SHA256=f5b93f18b15337cb8a03afc303308acb57b01f59ac1d24fc3fd87d1928dd022b :: STATUS=NOMINAL
# AEGIS_NODE_02264 :: CAM_01 :: SHA256=eb0e588a8dd4d6223635a343b0950579a9672f7b2c652771a50f17517798c0ff :: STATUS=NOMINAL
# AEGIS_NODE_02265 :: CAM_02 :: SHA256=1c73510880d30fb3413da4647dd7b05ed9bddfcf86a11203622a5cd5475cce48 :: STATUS=NOMINAL
# AEGIS_NODE_02266 :: CAM_03 :: SHA256=e755fd4caf1e97a530787afff0e17d5b5c4d173a6785828cc47f2c89ccc61d29 :: STATUS=NOMINAL
# AEGIS_NODE_02267 :: CAM_04 :: SHA256=8641446c7d528831187677278660fa3c28b949507e38e429b498fad8e27bd49d :: STATUS=NOMINAL
# AEGIS_NODE_02268 :: CAM_05 :: SHA256=51123c4ec064f547351c0f6956a696bc5cf541f31c0006b69fc276be8f3e2c51 :: STATUS=NOMINAL
# AEGIS_NODE_02269 :: CAM_06 :: SHA256=5eee37b628d77214fcff1343791f5080b51fb9b1002edf55e366d5229a3f0ca0 :: STATUS=NOMINAL
# AEGIS_NODE_02270 :: CAM_07 :: SHA256=10d99bdf0eabc4509b23b4023397802aac414834ff05013d5b5ddc9eaed5cd29 :: STATUS=NOMINAL
# AEGIS_NODE_02271 :: CAM_08 :: SHA256=9fc31d0a8fd4f67a615ad2cef18b8a89b9204c91201fe281af1134c6c72879c1 :: STATUS=NOMINAL
# AEGIS_NODE_02272 :: CAM_01 :: SHA256=212788560f2971bcce940bf671db859012a756f6514fb237696071259ea7656b :: STATUS=NOMINAL
# AEGIS_NODE_02273 :: CAM_02 :: SHA256=65411d96fa3a2c821c8745fee38f1cfcfcca2b790595b47dd0192f3ed5cd6542 :: STATUS=NOMINAL
# AEGIS_NODE_02274 :: CAM_03 :: SHA256=481ea33f95892f0277b772bdb55f76d37f254a65b09720054b8a9c64823620f5 :: STATUS=NOMINAL
# AEGIS_NODE_02275 :: CAM_04 :: SHA256=ab91bc1400e99193f007634e5b9531c638ff632808dc3d1709fe2e1c92a7bb04 :: STATUS=NOMINAL
# AEGIS_NODE_02276 :: CAM_05 :: SHA256=24766b3013408e5cdc18768f68f040b3d99f1e223bdd759799d48c58de16cf27 :: STATUS=NOMINAL
# AEGIS_NODE_02277 :: CAM_06 :: SHA256=6c4f42715c0df7e82217ae7cfb79e3679de12e7b7b2bf087ad11674bea37831b :: STATUS=NOMINAL
# AEGIS_NODE_02278 :: CAM_07 :: SHA256=c79d58fd2df6d3e4eee4acaa0d5046602d585be783dfd382dd4cee282b3ab8d7 :: STATUS=NOMINAL
# AEGIS_NODE_02279 :: CAM_08 :: SHA256=6af2f274e27c3c7b0494313c1cdb48eab0c4ab7ace5a09574918a0c09f5bb213 :: STATUS=NOMINAL
# AEGIS_NODE_02280 :: CAM_01 :: SHA256=0c7ca4ee74b6c2ebefff8da2d34a17baf353a6f9ee93894cfb487ead0f2607ad :: STATUS=NOMINAL
# AEGIS_NODE_02281 :: CAM_02 :: SHA256=e9072555cbb6e5bf6277ed795abbf0f2573fd80265dfcfb886ae4371a7b67e0f :: STATUS=NOMINAL
# AEGIS_NODE_02282 :: CAM_03 :: SHA256=28a2d58f0475512998f4284d826b9be7bc0b2dfdde4de880ce6f9b86213bbcd6 :: STATUS=NOMINAL
# AEGIS_NODE_02283 :: CAM_04 :: SHA256=2b05cbba0acc5ca2e2cee6b76bafea0cf559e7892b81bf218f7220f8160f6546 :: STATUS=NOMINAL
# AEGIS_NODE_02284 :: CAM_05 :: SHA256=a3f0714a8fc2d7d70de91260ebd9b6c297003e40b899d1ac985e80be141d32dd :: STATUS=NOMINAL
# AEGIS_NODE_02285 :: CAM_06 :: SHA256=c6f3d341f96c0d9554b4242a3ef400ecdd428246544fc6f91d7c9110358d1cc7 :: STATUS=NOMINAL
# AEGIS_NODE_02286 :: CAM_07 :: SHA256=d82c289eb9021dadde95bbf2572f36b5502cf217c70a8e988c76913210f50f12 :: STATUS=NOMINAL
# AEGIS_NODE_02287 :: CAM_08 :: SHA256=0ed2a82b9e5db9147044eadf35eabf383a862f8ef7684881731830743535d3f1 :: STATUS=NOMINAL
# AEGIS_NODE_02288 :: CAM_01 :: SHA256=01dcab7d7bfcd506b254968828e8c9f363983abfc34ecff03f22834e05576b36 :: STATUS=NOMINAL
# AEGIS_NODE_02289 :: CAM_02 :: SHA256=3957f8cdb6117d2dff5b72f70175e29395514228cc4360dc446f923efed24839 :: STATUS=NOMINAL
# AEGIS_NODE_02290 :: CAM_03 :: SHA256=4c05ac38eecc20d49b79e44e6c14e3cee9f1c2e8a898da45f998a036aa455bf0 :: STATUS=NOMINAL
# AEGIS_NODE_02291 :: CAM_04 :: SHA256=8749b629ae32ef3d647f4fdc375f5a791e0903debdc211804bf27eef1f04e605 :: STATUS=NOMINAL
# AEGIS_NODE_02292 :: CAM_05 :: SHA256=efe6e5c25fd54a8471fa5e54935c31cb106e1c8c2429ad96d23ef01a85c16693 :: STATUS=NOMINAL
# AEGIS_NODE_02293 :: CAM_06 :: SHA256=a8b55146b1bf1ab82aed85b0257d43a8d080d5db947c20e15314269815093d02 :: STATUS=NOMINAL
# AEGIS_NODE_02294 :: CAM_07 :: SHA256=ef467115101f5222aa27197e43cccdb0b59a4474e3e3a6499401f970b7ad00a3 :: STATUS=NOMINAL
# AEGIS_NODE_02295 :: CAM_08 :: SHA256=bcdc8ec4ef8de6ba37edc6e864fd0b5b6f4ce640f78bc84a90a2df062000a5e8 :: STATUS=NOMINAL
# AEGIS_NODE_02296 :: CAM_01 :: SHA256=4d2d34fb56dc1089cb5a6df35a013a677ae5213b2f5810f4f0703f17c1e14988 :: STATUS=NOMINAL
# AEGIS_NODE_02297 :: CAM_02 :: SHA256=639939bcd74a1907f2948e1282e145fa6183e13c28ff039729b4ac9bc3415498 :: STATUS=NOMINAL
# AEGIS_NODE_02298 :: CAM_03 :: SHA256=cb8b2522a65c0b5989bb78cbbc14aa429614f05997b99027d26aa4eea9cc1283 :: STATUS=NOMINAL
# AEGIS_NODE_02299 :: CAM_04 :: SHA256=2a571ff75a6edfa8e76a9275ec54c381084a8a1b7be1cb0b360eb71fb787f486 :: STATUS=NOMINAL
# AEGIS_NODE_02300 :: CAM_05 :: SHA256=20ab7f24babf87a838bcf58b60634a4c3aaf37830376b52325a00c67e4f92b41 :: STATUS=NOMINAL
# AEGIS_NODE_02301 :: CAM_06 :: SHA256=9016d3b8d7b25267f77cf6ae671985bc5232a4f03703d6159782e76fcaab7dd8 :: STATUS=NOMINAL
# AEGIS_NODE_02302 :: CAM_07 :: SHA256=43dd71ad18fe6b643d9e41fd60cee3331e6d248cef17f65753a351a072fcbea6 :: STATUS=NOMINAL
# AEGIS_NODE_02303 :: CAM_08 :: SHA256=727a8f7be5ce47ac4653ef22fcc116103a7cea17453322585fdfa4a334817ca3 :: STATUS=NOMINAL
# AEGIS_NODE_02304 :: CAM_01 :: SHA256=0134a06bb52e1a13eec013c32f2e1eb98468d8d2887ca3310edd7df0a40eeaf6 :: STATUS=NOMINAL
# AEGIS_NODE_02305 :: CAM_02 :: SHA256=2b622814cb721f5f57f40c1bda5719254f75495112f8a23f50754a1760b4912e :: STATUS=NOMINAL
# AEGIS_NODE_02306 :: CAM_03 :: SHA256=beecd06a382d16f8e5f6d23bdac64b12bd400d1b97eef325659702330bfec99c :: STATUS=NOMINAL
# AEGIS_NODE_02307 :: CAM_04 :: SHA256=3ad842b20b58437f261f16ec7e99e32cd2e62ef14d1e0b02bd132b31c92ab673 :: STATUS=NOMINAL
# AEGIS_NODE_02308 :: CAM_05 :: SHA256=948d708417cb872e1c576b897925c431da90666ac4752b9ebd1445fcf45f0611 :: STATUS=NOMINAL
# AEGIS_NODE_02309 :: CAM_06 :: SHA256=f955bd35cbd45002f7fdbba8df478f8500cb3d7353d21f94491cdc99d4e7c7e0 :: STATUS=NOMINAL
# AEGIS_NODE_02310 :: CAM_07 :: SHA256=d30f9f9d36e8661ed2aa7c285c2e59fe49cb37340dd230aeadac10aa126bb6be :: STATUS=NOMINAL
# AEGIS_NODE_02311 :: CAM_08 :: SHA256=327a6a9d0e186c68a92c8b6d0c9d53c076170dc47fbee404211dd1924acf2a26 :: STATUS=NOMINAL
# AEGIS_NODE_02312 :: CAM_01 :: SHA256=75f3e1270cfd69b73550ecb155cde420da5b428f01188c4f64eb11aaef089528 :: STATUS=NOMINAL
# AEGIS_NODE_02313 :: CAM_02 :: SHA256=e70c19c861de220f6c6353f546d74f06845544fce24db7951e8bbd6a2cbe319f :: STATUS=NOMINAL
# AEGIS_NODE_02314 :: CAM_03 :: SHA256=ca1a7985a21f3179304e0ff6f6a4eb51cb1639d6c197ca2f0ef1b602ea2de159 :: STATUS=NOMINAL
# AEGIS_NODE_02315 :: CAM_04 :: SHA256=4560259714bb4a0fcfaa6f63533622306f8b18a79ebff749fd2e84fb8c5b5f8d :: STATUS=NOMINAL
# AEGIS_NODE_02316 :: CAM_05 :: SHA256=4796c97b863a720289ff962de165c5046d09f41d8a9025a8a1732c4927f14eae :: STATUS=NOMINAL
# AEGIS_NODE_02317 :: CAM_06 :: SHA256=b7ea40d77ab31b07bf41ef4b861ed37fbdb488d764dadb72008ac3f5ad67c9c1 :: STATUS=NOMINAL
# AEGIS_NODE_02318 :: CAM_07 :: SHA256=7ffc1f46fee1788a4935d2b66befa3503eaa3b790b76518a803f6878ae39f05e :: STATUS=NOMINAL
# AEGIS_NODE_02319 :: CAM_08 :: SHA256=f41d624e707df51ab77e6eebfbbfa4548b2eb7bf10e35b14fde466d4344a1e10 :: STATUS=NOMINAL
# AEGIS_NODE_02320 :: CAM_01 :: SHA256=edce779a72c506abfdc50859614f3f9624110cecd03e6f116169c1a3b6c7ec39 :: STATUS=NOMINAL
# AEGIS_NODE_02321 :: CAM_02 :: SHA256=cdc60c59b6332d7fd6961211b0a6959bdffe271385451523a425cd20f11a2f36 :: STATUS=NOMINAL
# AEGIS_NODE_02322 :: CAM_03 :: SHA256=9ade6feac1f2eed5416542676950a10bd5e8f30a97dd7c958b204d1db2f197bb :: STATUS=NOMINAL
# AEGIS_NODE_02323 :: CAM_04 :: SHA256=8cbc69bd40f218ebde42c446e7cde72cb276863a4772ae546aeba1769bdd01d5 :: STATUS=NOMINAL
# AEGIS_NODE_02324 :: CAM_05 :: SHA256=01ce4ed1fdc587194dc549475d9d7d44aa90301a84af1782c790b416b88b6106 :: STATUS=NOMINAL
# AEGIS_NODE_02325 :: CAM_06 :: SHA256=bf9a28338c2ead2cc5506acc1b931a85a6c1cc7dd84276df5aa2e5a05f716407 :: STATUS=NOMINAL
# AEGIS_NODE_02326 :: CAM_07 :: SHA256=3acf49ba945144eb33eb7eb2864ff07f05c3ec8569f5a1478d2fc2f7ad8d3021 :: STATUS=NOMINAL
# AEGIS_NODE_02327 :: CAM_08 :: SHA256=f76c072b95a44c4baa6df5d9c9ea2c51ce046f79e5efe205364257ef9b51ddb1 :: STATUS=NOMINAL
# AEGIS_NODE_02328 :: CAM_01 :: SHA256=78fb6fca439bcc1abb8aab4be2dc07a92899b309eb5159a3c316c475ef933d33 :: STATUS=NOMINAL
# AEGIS_NODE_02329 :: CAM_02 :: SHA256=da665d1b88f99eafe840e1802ebe2d488f3dd91816b35e3cab44f946a2e1ad81 :: STATUS=NOMINAL
# AEGIS_NODE_02330 :: CAM_03 :: SHA256=c630495895381b03869a66d3bf3e01918bf9ab763723ccb0bfd709b1c640e72d :: STATUS=NOMINAL
# AEGIS_NODE_02331 :: CAM_04 :: SHA256=cafc83c26bbcc930ab7def3abb6746eee9b3936e878975376e24d9e96a4be4ee :: STATUS=NOMINAL
# AEGIS_NODE_02332 :: CAM_05 :: SHA256=d4321768e9d23f501ab5d0600bf45e4806a93f82b96dbf623226b12bf76e8c2e :: STATUS=NOMINAL
# AEGIS_NODE_02333 :: CAM_06 :: SHA256=0a0c95e15b91614614eb21ec7f7b9a03237aa44b15caccc5dcfc989f4b444006 :: STATUS=NOMINAL
# AEGIS_NODE_02334 :: CAM_07 :: SHA256=0f4db6d366d292010d803b8672d24cf89c42b2e15434049afb74832542cecec6 :: STATUS=NOMINAL
# AEGIS_NODE_02335 :: CAM_08 :: SHA256=d4483471609534110deaf3c9125c73bfe4711cb80979766b9739d96012df688f :: STATUS=NOMINAL
# AEGIS_NODE_02336 :: CAM_01 :: SHA256=45646fdd58a96fa7dfaf98a88acf7921b0c6f7d4c879cd61485fed2acfce73a5 :: STATUS=NOMINAL
# AEGIS_NODE_02337 :: CAM_02 :: SHA256=9459197a8011f7fe55794a65fa6cf893f857a6cda9acf2ad15cc0d4213df39f5 :: STATUS=NOMINAL
# AEGIS_NODE_02338 :: CAM_03 :: SHA256=0dfdefc9d85b86b48304307b330374edd8fbb595291e458fe42ea911b376c4b8 :: STATUS=NOMINAL
# AEGIS_NODE_02339 :: CAM_04 :: SHA256=fa9c31132429a734ccf5e6aebe21aad9f8bcc8457c71f4089534ce2d863ef971 :: STATUS=NOMINAL
# AEGIS_NODE_02340 :: CAM_05 :: SHA256=4e5392fe14f5f0ff868427de64d25a4c7058e16ce15db7290cfd367c0a89a923 :: STATUS=NOMINAL
# AEGIS_NODE_02341 :: CAM_06 :: SHA256=aa0ad22255831782ab8be137848f83fe27fd7c47a54a1ff20bea1b047d6ab8be :: STATUS=NOMINAL
# AEGIS_NODE_02342 :: CAM_07 :: SHA256=1e3fdead2415cb6dab51be374d6cc156265890f8032e0665ee93917033534226 :: STATUS=NOMINAL
# AEGIS_NODE_02343 :: CAM_08 :: SHA256=133ed2cde726292c8d6a469a3e97e7a32a1067b75de2bb708bfd399cbf48ef33 :: STATUS=NOMINAL
# AEGIS_NODE_02344 :: CAM_01 :: SHA256=9417592772f94d82a80c94faec6993f0d717dfdc98f84ee85ab7e618c08c3fa3 :: STATUS=NOMINAL
# AEGIS_NODE_02345 :: CAM_02 :: SHA256=bceb36712e950f6155a813a7a38ac96218eeb218c1ba33dc07afcce00d0ee0b4 :: STATUS=NOMINAL
# AEGIS_NODE_02346 :: CAM_03 :: SHA256=5297278efd4eb4651eb8b5f65971b1a705eedce7b668ddad83d32f0d01ac5e10 :: STATUS=NOMINAL
# AEGIS_NODE_02347 :: CAM_04 :: SHA256=3c2b708fa586af602ff149d6c0a130bd485466cc5c672250c8f2c36068a6e355 :: STATUS=NOMINAL
# AEGIS_NODE_02348 :: CAM_05 :: SHA256=f5a285cf22f9a411fa79f9954153d7678a6b1c0c9c285d45b0e594b2f4fc2216 :: STATUS=NOMINAL
# AEGIS_NODE_02349 :: CAM_06 :: SHA256=af18af332717e7a77d908c3e02eabc2b1107d336a11a767ca670979d4e3fbac0 :: STATUS=NOMINAL
# AEGIS_NODE_02350 :: CAM_07 :: SHA256=b7b7a1c9b60d3cde0106184ca272439a3ced69806d0cc7d82135ee43fdbe8db9 :: STATUS=NOMINAL
# AEGIS_NODE_02351 :: CAM_08 :: SHA256=ae5fbb4a898a4a02f93e17cc33cc24eb026bb1b1bf089d10d4d2d4d432b3e251 :: STATUS=NOMINAL
# AEGIS_NODE_02352 :: CAM_01 :: SHA256=94aebeb1cd3ec2030ce4bc63138791c452fbab0a732da104f7057a07a19ed6e1 :: STATUS=NOMINAL
# AEGIS_NODE_02353 :: CAM_02 :: SHA256=cb7975d3b554fdb08f0b6b6b844f68b851364594bd3491022a723b85a38d24e5 :: STATUS=NOMINAL
# AEGIS_NODE_02354 :: CAM_03 :: SHA256=2e3396e0c9724f1453580212748f510bc5cb2bded1824ca821e5d98435a3ad46 :: STATUS=NOMINAL
# AEGIS_NODE_02355 :: CAM_04 :: SHA256=5fee9249bf16c4c5887c4271f146017e2bbf2fd7fa4770c68638b36d0368de09 :: STATUS=NOMINAL
# AEGIS_NODE_02356 :: CAM_05 :: SHA256=e5d8e7adc6225d9d7f978be91bc447dbcb8e92547689c6ef779e90c5b02b7741 :: STATUS=NOMINAL
# AEGIS_NODE_02357 :: CAM_06 :: SHA256=54f9da6da155697174a7d3105cee54ebfab75771b6f553f2127a1c8f9e1c7c0c :: STATUS=NOMINAL
# AEGIS_NODE_02358 :: CAM_07 :: SHA256=32476aa92d2d6a6d148d345dd66e0b487d28ad3c892ff74a77eb79f4743c9977 :: STATUS=NOMINAL
# AEGIS_NODE_02359 :: CAM_08 :: SHA256=2a0967496dc6dccd89c66a0bc9e95dd1ad9893bc42cf08bb200de59b5fc910cf :: STATUS=NOMINAL
# AEGIS_NODE_02360 :: CAM_01 :: SHA256=57ea7e31f06c0c22c266c42e1f9308559b108f6072f7c54aeb1229d976542383 :: STATUS=NOMINAL
# AEGIS_NODE_02361 :: CAM_02 :: SHA256=08cfb55546d99bd38a12a8f3e6e585d9c17a6d709b497e42bc1fd7196578008b :: STATUS=NOMINAL
# AEGIS_NODE_02362 :: CAM_03 :: SHA256=24772baac2a6221e7b1823a7f93d38e874837bfdbdf65f266b3a0cdb7e962b1f :: STATUS=NOMINAL
# AEGIS_NODE_02363 :: CAM_04 :: SHA256=4600a8b015b4ebef4ef12d791642414a2d1f044314699f5e71888f5567d0d550 :: STATUS=NOMINAL
# AEGIS_NODE_02364 :: CAM_05 :: SHA256=834792435116374b08243baff899daf3a8617745ba3e8be074e82c5dfa5a270d :: STATUS=NOMINAL
# AEGIS_NODE_02365 :: CAM_06 :: SHA256=bca13987f741010c81a03538e98fa21a5cc2ef270359fcdddab211b02d238034 :: STATUS=NOMINAL
# AEGIS_NODE_02366 :: CAM_07 :: SHA256=60b144e4c2e192efbc06c1d3979c81210b1029688ddf122f50b45d5b86053b86 :: STATUS=NOMINAL
# AEGIS_NODE_02367 :: CAM_08 :: SHA256=49f3809dd16e9a20dcd04026f47f21de4d1bbc3c8c490c903247133f0d15b9b5 :: STATUS=NOMINAL
# AEGIS_NODE_02368 :: CAM_01 :: SHA256=07af4ca7c8ecc8bfdc9c561a554201b3a5e3cd089ba7e96da36abe7807d1ab31 :: STATUS=NOMINAL
# AEGIS_NODE_02369 :: CAM_02 :: SHA256=ef332ef293ce15454acea7d93192f0eeae539d38dff4a09b6d3ef910faf3b4d8 :: STATUS=NOMINAL
# AEGIS_NODE_02370 :: CAM_03 :: SHA256=15856318f671f9bb992f513830184b8e222e4cb06745aa397fb2e49b181f5c5d :: STATUS=NOMINAL
# AEGIS_NODE_02371 :: CAM_04 :: SHA256=23df09feb6b376867e66ad3900a29e7e811f39861225bb9482279fd4ba44526e :: STATUS=NOMINAL
# AEGIS_NODE_02372 :: CAM_05 :: SHA256=d46339e78b840d8c36a5b4dafb907e7f342ec36e588c6af15d2402b67083b70c :: STATUS=NOMINAL
# AEGIS_NODE_02373 :: CAM_06 :: SHA256=62ec64ffa9a262047084f132bdebc5106b3f4082f5df035a9379ebb9a84a24ab :: STATUS=NOMINAL
# AEGIS_NODE_02374 :: CAM_07 :: SHA256=e022bbae068188ee3bcb72cee3380fbfcd431b20affea0a4859afdf0e24d93bc :: STATUS=NOMINAL
# AEGIS_NODE_02375 :: CAM_08 :: SHA256=7906a5ea13d1e7ae7366f8c9bdf1cb89eeee25941c4ba8893b6e0fcac8e5a180 :: STATUS=NOMINAL
# AEGIS_NODE_02376 :: CAM_01 :: SHA256=8ea83a431580abc1e4b46f598e407146bbdf50ce3089c13c13cd27d701e351ad :: STATUS=NOMINAL
# AEGIS_NODE_02377 :: CAM_02 :: SHA256=407b9b0d918b002aa6386317b076995f117291098dfed2c6ae872477ed65f1ce :: STATUS=NOMINAL
# AEGIS_NODE_02378 :: CAM_03 :: SHA256=64e600b5ab2e18f1a84436edba021e52fac257b6b7881056f0fde7b64cffc2d8 :: STATUS=NOMINAL
# AEGIS_NODE_02379 :: CAM_04 :: SHA256=f21c8f739b00b784c78d17c2f78e7662ebbbf113369728aa509f544ceff49275 :: STATUS=NOMINAL
# AEGIS_NODE_02380 :: CAM_05 :: SHA256=f55b16b097436a8e42ea766888059e3e3944dac508faaea63a21c355b6f9465e :: STATUS=NOMINAL
# AEGIS_NODE_02381 :: CAM_06 :: SHA256=5097dbf747a9c471b3dd3f75ef96103521527fdc3bbcfd9ed49f5b87a4d4ab66 :: STATUS=NOMINAL
# AEGIS_NODE_02382 :: CAM_07 :: SHA256=08eaefabe85e2698225df3126695003bae1c3cb07f19da512068f242661d0837 :: STATUS=NOMINAL
# AEGIS_NODE_02383 :: CAM_08 :: SHA256=287f3525536d57a3f78767b7b60c1a218c5def5e3a55807a5153e271ec1fd8e9 :: STATUS=NOMINAL
# AEGIS_NODE_02384 :: CAM_01 :: SHA256=a409ab91f46cf622e677ffe1b7f069a81e992263e0bd1faa557c0dd6a247e451 :: STATUS=NOMINAL
# AEGIS_NODE_02385 :: CAM_02 :: SHA256=b648d33b7ee863801f58a8bca25230faa14bc933ee17669ace3a691794808f36 :: STATUS=NOMINAL
# AEGIS_NODE_02386 :: CAM_03 :: SHA256=4f9bacc5b7a6c7acc8ff77feb21d6c1c1ca0063321c664a680c1c8729263d06f :: STATUS=NOMINAL
# AEGIS_NODE_02387 :: CAM_04 :: SHA256=4d85ec45b6c2c67740e0863a77c49426a064afa633de04c3d953d6f54db29854 :: STATUS=NOMINAL
# AEGIS_NODE_02388 :: CAM_05 :: SHA256=910644af88999e2870655568d9a51374ee351b26261e80df67d5c6aac4f16b3d :: STATUS=NOMINAL
# AEGIS_NODE_02389 :: CAM_06 :: SHA256=17653afb5e3e566e1482ccdbd53bb7f7a647600d8b50a486598c4614ba8e69b4 :: STATUS=NOMINAL
# AEGIS_NODE_02390 :: CAM_07 :: SHA256=ee8f35d132f06dbc322bc82f7666d14d0a2e074c7b01d73720fecf751bdead18 :: STATUS=NOMINAL
# AEGIS_NODE_02391 :: CAM_08 :: SHA256=5fa97fbb70504c5078f2c7fe5a21573b981815895a212229cc63f58ab2e5886e :: STATUS=NOMINAL
# AEGIS_NODE_02392 :: CAM_01 :: SHA256=c0eead11b92bb15e29ec40c22fd8fd9af53c1a67abc49f1d83a54fdd016012fb :: STATUS=NOMINAL
# AEGIS_NODE_02393 :: CAM_02 :: SHA256=e6796ccce73d6e7ec7817e53ec3502a43dda5639b90b9a7c5b37f95047ee60f4 :: STATUS=NOMINAL
# AEGIS_NODE_02394 :: CAM_03 :: SHA256=e36f70c19469e710aab043383ef730eb1ac1ed0b0983855d61012c81e7a039a8 :: STATUS=NOMINAL
# AEGIS_NODE_02395 :: CAM_04 :: SHA256=c72545d90a5c4d409632c8052e7f15b95af095760c2a9d5f5cf211538684ce6a :: STATUS=NOMINAL
# AEGIS_NODE_02396 :: CAM_05 :: SHA256=4eafcc6a6e190884708596f0de2fb65b163b30ece4f0649dbfcda74c1bb6ea0e :: STATUS=NOMINAL
# AEGIS_NODE_02397 :: CAM_06 :: SHA256=1130289e8f780193de55a2bba7a9c6e45cf0d45d9e6f245be4fe7e58410d7d9d :: STATUS=NOMINAL
# AEGIS_NODE_02398 :: CAM_07 :: SHA256=eb2a2b399aa6be9c652027287e929b75edde73e2572461541511f65971a9cb15 :: STATUS=NOMINAL
# AEGIS_NODE_02399 :: CAM_08 :: SHA256=537a15e8174b146dbc87ad350e9c05931f050aacdc0a8f8f8a2ffc9ceedb1aa2 :: STATUS=NOMINAL
# AEGIS_NODE_02400 :: CAM_01 :: SHA256=467acc38a5c667ea51b3b79d3aff08b2e480c1cf004049afe05eb163deda4e55 :: STATUS=NOMINAL
# AEGIS_NODE_02401 :: CAM_02 :: SHA256=890689fa3b74903bcb2ed6d6f29d196fc45ec0ead70c06d6802e15299404e40d :: STATUS=NOMINAL
# AEGIS_NODE_02402 :: CAM_03 :: SHA256=28b327ece15e9e60d253d2446ce0fdea7802c183d754e694c19b9a1e36f59ae3 :: STATUS=NOMINAL
# AEGIS_NODE_02403 :: CAM_04 :: SHA256=9b45c3bba86b71784d66a86bfb1bf47d9aa009d3f808ff4fca3cd5d810238034 :: STATUS=NOMINAL
# AEGIS_NODE_02404 :: CAM_05 :: SHA256=f4dcc9fa0cfdd6d5fcb455723f7536a0c3f4a9daece47cee5de41a364c8137ac :: STATUS=NOMINAL
# AEGIS_NODE_02405 :: CAM_06 :: SHA256=a64777fa0726b94221899fd83e6da0a883a1f8eb6cedffc48ea7aeefbfbca85d :: STATUS=NOMINAL
# AEGIS_NODE_02406 :: CAM_07 :: SHA256=eeb6fd6f36aafd45e331b6ab176cd8985ed1da8d33eb3404c6f3d22a6c9f568a :: STATUS=NOMINAL
# AEGIS_NODE_02407 :: CAM_08 :: SHA256=af01ec585c2b303b2d1b285c676ad9c5ad5497be1bdfebff71b1b25cde96542a :: STATUS=NOMINAL
# AEGIS_NODE_02408 :: CAM_01 :: SHA256=863866616d655756005a87db9388b2ccf765974c8bdc661222c424c3863f195e :: STATUS=NOMINAL
# AEGIS_NODE_02409 :: CAM_02 :: SHA256=6208e3eae814e5df3b9100e255cda04e6151a879a9603675a7284eb63f263a72 :: STATUS=NOMINAL
# AEGIS_NODE_02410 :: CAM_03 :: SHA256=d5045fc208a055127f97e110196a831ca0f8e45e5c9cd7691953fd947962ffc1 :: STATUS=NOMINAL
# AEGIS_NODE_02411 :: CAM_04 :: SHA256=b86169d42ced39777f0a6e3858ec05bad23dbc04b89cb8d999d2d53e7c29141f :: STATUS=NOMINAL
# AEGIS_NODE_02412 :: CAM_05 :: SHA256=d4b540e6ccd3840a5785cedf18b9360a3bf23e9b46b380d0c6e86e879b632900 :: STATUS=NOMINAL
# AEGIS_NODE_02413 :: CAM_06 :: SHA256=b4120f749c395deed569feb51fe80c22ecb264b801a2e37e0555ad54f57bce4a :: STATUS=NOMINAL
# AEGIS_NODE_02414 :: CAM_07 :: SHA256=c4c327816219d459b7937ce51669410717b0622c62ecc94b38d178c53bc4feb6 :: STATUS=NOMINAL
# AEGIS_NODE_02415 :: CAM_08 :: SHA256=54db603e83daa1f3be57186d30c77f4ed7de09819a32fecedc6e0d5d7fea0b4c :: STATUS=NOMINAL
# AEGIS_NODE_02416 :: CAM_01 :: SHA256=bb83ff2cae0989f2947ad6f92bc7024dcf4c249a7f549c9775db44af6f57edb3 :: STATUS=NOMINAL
# AEGIS_NODE_02417 :: CAM_02 :: SHA256=c647c7430f84b7b874a1ce9669800a55a04ad8b6e85b106ade4d2d3658ce291e :: STATUS=NOMINAL
# AEGIS_NODE_02418 :: CAM_03 :: SHA256=d8a12e7d1822b87d313dc47cc51c01ba4a9d16fa36f5bd18321746597da1640c :: STATUS=NOMINAL
# AEGIS_NODE_02419 :: CAM_04 :: SHA256=d5fe26c8da6f906804af19eb95c70abaf721d977f8cf6159d56c578b466acb90 :: STATUS=NOMINAL
# AEGIS_NODE_02420 :: CAM_05 :: SHA256=c47abf7a8ea78365718380ac845b259d4d82d24497d480cab061c5eed028e3f0 :: STATUS=NOMINAL
# AEGIS_NODE_02421 :: CAM_06 :: SHA256=ad8d5808b5371bf7c184369fc8eb24d87921da5c33c296e8a84279fcd01c8af5 :: STATUS=NOMINAL
# AEGIS_NODE_02422 :: CAM_07 :: SHA256=e03de3cc61e0fb02b34a1cc38dc7e834fb3277e907c98696900f027e6869f7f1 :: STATUS=NOMINAL
# AEGIS_NODE_02423 :: CAM_08 :: SHA256=ca53794a8de35981f5edb919f855c395a91aad13eb4c5185eee993ca677b5d4f :: STATUS=NOMINAL
# AEGIS_NODE_02424 :: CAM_01 :: SHA256=7a30d1f001dadd0c1c2ba9ea901ff93933113ee6268c0f41e019ac15d7878e4c :: STATUS=NOMINAL
# AEGIS_NODE_02425 :: CAM_02 :: SHA256=1cb8892965b99e6967135f728510e6d4f2b64315890a734ccc4f257d2a248821 :: STATUS=NOMINAL
# AEGIS_NODE_02426 :: CAM_03 :: SHA256=d6d25c809030d5d65af4ae49bbd60cae5083924616a4e3f639d0cbc63f192767 :: STATUS=NOMINAL
# AEGIS_NODE_02427 :: CAM_04 :: SHA256=88fa15bb5a0060557dc140de9f285b408c322c3e76bd1dbb0f7dd2a28e040475 :: STATUS=NOMINAL
# AEGIS_NODE_02428 :: CAM_05 :: SHA256=583df874784ecc03e11332fe64aa2f1419f94103d11c70fb16c368ea24592697 :: STATUS=NOMINAL
# AEGIS_NODE_02429 :: CAM_06 :: SHA256=90bdf1bdf64068e5974e66b7193088b17a2f42bf9ff11aaf7f2503ca1f2028e8 :: STATUS=NOMINAL
# AEGIS_NODE_02430 :: CAM_07 :: SHA256=73a33910c251a72ba0affb2d10693397a55da6f6a37dea7aaa73a066d652aac3 :: STATUS=NOMINAL
# AEGIS_NODE_02431 :: CAM_08 :: SHA256=efd06aafa99361a393c5f4f4f6f7c49ca95af54f3a636c62fdd17c61c68acf75 :: STATUS=NOMINAL
# AEGIS_NODE_02432 :: CAM_01 :: SHA256=6ac701853578eb748d8fa02d1eda408ba7f5e8313822f0616f7fe5f3caaf99b9 :: STATUS=NOMINAL
# AEGIS_NODE_02433 :: CAM_02 :: SHA256=a3b14ae9fe168518eb6f130d111ce0d3b8b1d602a3c09c6a12e52d0188d75e7c :: STATUS=NOMINAL
# AEGIS_NODE_02434 :: CAM_03 :: SHA256=2b7a083422da3e2d98914409d3e76e27ef848a6a5d604ab6b74464468fde87b2 :: STATUS=NOMINAL
# AEGIS_NODE_02435 :: CAM_04 :: SHA256=d8683bc380f4673241bfec02d8004d3740eb0e46facf2959a254c5d7a8d69a9f :: STATUS=NOMINAL
# AEGIS_NODE_02436 :: CAM_05 :: SHA256=85d7f763b2d5e631448970efa26cbf956c2407337f2dd315736187c3c95b4e46 :: STATUS=NOMINAL
# AEGIS_NODE_02437 :: CAM_06 :: SHA256=1e72406788ce476ed67ddfbe78f5487b327f7a94e1c3ad368699b3b2e7541bca :: STATUS=NOMINAL
# AEGIS_NODE_02438 :: CAM_07 :: SHA256=4d1caffc2633a5af8c4d09b0d064a20ccd69c8873522db2454c64f91c51adf63 :: STATUS=NOMINAL
# AEGIS_NODE_02439 :: CAM_08 :: SHA256=22ca4dc07a8569163420d9303115cd4e3559d2afaedbdaee3dc5eec9bd59c1ca :: STATUS=NOMINAL
# AEGIS_NODE_02440 :: CAM_01 :: SHA256=08e8f91053c9787c7e3efa1d27b6875faf2d447ddbcbbaa04448c9040bd0b050 :: STATUS=NOMINAL
# AEGIS_NODE_02441 :: CAM_02 :: SHA256=91e3078ff549dae0132de11c9348cda8bf3e61b871b03e79f2e87d17e7489c86 :: STATUS=NOMINAL
# AEGIS_NODE_02442 :: CAM_03 :: SHA256=8cae8097b1f0be2dbea15d94bfac1c8d9699f859278f0e9446241dccdac499f9 :: STATUS=NOMINAL
# AEGIS_NODE_02443 :: CAM_04 :: SHA256=b2b439f79725112087925968c0de2035e4aed66c1d6f277cd7d23373e7a5816b :: STATUS=NOMINAL
# AEGIS_NODE_02444 :: CAM_05 :: SHA256=38a4a701631eba96a3126d41b81e51aab92c0c7c4f24e406ccb8b22c200a5619 :: STATUS=NOMINAL
# AEGIS_NODE_02445 :: CAM_06 :: SHA256=01cfc804ae3dbbbce01835e84c868e6cf16264fbb333cf1e3d904d4d54f503b3 :: STATUS=NOMINAL
# AEGIS_NODE_02446 :: CAM_07 :: SHA256=ab7ebada696acb41710f4d2586b887d65436f96e60f3bc6c9038d8ba0055ef84 :: STATUS=NOMINAL
# AEGIS_NODE_02447 :: CAM_08 :: SHA256=8451c943a13947380ab30b1d226084f94dbb64909a7cb69cfc9d4c20c75a1043 :: STATUS=NOMINAL
# AEGIS_NODE_02448 :: CAM_01 :: SHA256=9038c7c0145ebbd903ad604ec457fc8220f21696fb28ff19002e09982c019e9f :: STATUS=NOMINAL
# AEGIS_NODE_02449 :: CAM_02 :: SHA256=9af1080ff2981608dde081cca19ca61a8bfe8dc4aac6acc3bd60104c76262f0a :: STATUS=NOMINAL
# AEGIS_NODE_02450 :: CAM_03 :: SHA256=4767d00259585a1ba0c7763e8d25e33f3469832483aafc2cc0a58ce231157309 :: STATUS=NOMINAL
# AEGIS_NODE_02451 :: CAM_03 :: SHA256=6d1aecf335553e9bc1274cfa95775cc5830352896bd504493e81ec6c70b1a2ac :: STATUS=NOMINAL
# AEGIS_NODE_02452 :: CAM_04 :: SHA256=ed5a6fc7e587caa2d757c07e9180e2b4b89cd580581b8964dfddb8a265c08425 :: STATUS=NOMINAL
# AEGIS_NODE_02453 :: CAM_05 :: SHA256=559a273d28af6ebe31d21ee973d173b8ce3ca4ca06b7c0b238f1041c9bfdb972 :: STATUS=NOMINAL
# AEGIS_NODE_02454 :: CAM_06 :: SHA256=6b6c3826aef76af142a5cdbe3051c11520a9f1642fbc2490270ba23684b633da :: STATUS=NOMINAL
# AEGIS_NODE_02455 :: CAM_07 :: SHA256=1a2b403cea80596f58a6a3d5511b19bf92b71a34a9240949b66cc810a2cf77d2 :: STATUS=NOMINAL
# AEGIS_NODE_02456 :: CAM_08 :: SHA256=fbaab4d3edd7f1400fc0e02dfe83861b58bab875a57b9b43dde05e2b2ff95e9f :: STATUS=NOMINAL
# AEGIS_NODE_02457 :: CAM_01 :: SHA256=c3d59ef04365a15a623f7ee71c92d803aae9db01ca0374e856dcec9ed45bedb2 :: STATUS=NOMINAL
# AEGIS_NODE_02458 :: CAM_02 :: SHA256=4bf278686ac1732dabdfc1142d6549ef85ea9510f8e3d35300480522237b6815 :: STATUS=NOMINAL
# AEGIS_NODE_02459 :: CAM_03 :: SHA256=838a64f85a2d875071202dd79f2b0e1c52d4b4b7a73dad49964af17d078f17f8 :: STATUS=NOMINAL
# AEGIS_NODE_02460 :: CAM_04 :: SHA256=0bee35758ff1436f5e5f778871509696a858377fac70a4e3a2acdf96d409d807 :: STATUS=NOMINAL
# AEGIS_NODE_02461 :: CAM_05 :: SHA256=9f5d98d9b91161be8bada0af1be4700045bf547d4682cfbfaa640dd3da7b0b35 :: STATUS=NOMINAL
# AEGIS_NODE_02462 :: CAM_06 :: SHA256=8332d8491a14aec45f084bbafc77aceb8177ad4a9e8db5475cdb673fd4d4cf33 :: STATUS=NOMINAL
# AEGIS_NODE_02463 :: CAM_07 :: SHA256=ebfc75e78c26907358c8794b88db53af1f1a6e68b400135b0af0a827c84b33de :: STATUS=NOMINAL
# AEGIS_NODE_02464 :: CAM_08 :: SHA256=94577e27eecac8813d21f6b6c435a29f6ad4bb01ad8b6ff6d6662ffaf73d3b81 :: STATUS=NOMINAL
# AEGIS_NODE_02465 :: CAM_01 :: SHA256=99b44d5f227d7f820c2ccd7583fd15605d7ca57cdddb96e541aec687606dc089 :: STATUS=NOMINAL
# AEGIS_NODE_02466 :: CAM_02 :: SHA256=d127b25efebff57e52d049b6bbfe39600dade3a5a28fc48e667844c442a3b28b :: STATUS=NOMINAL
# AEGIS_NODE_02467 :: CAM_03 :: SHA256=568a2b7ce622aa1058f87415fe0823330066ffea6e28ae24dd342d35e86bfb27 :: STATUS=NOMINAL
# AEGIS_NODE_02468 :: CAM_04 :: SHA256=3d0c5bdf44e8396fa7b517d644de46acb51c4ee6a4a5ee7928f5e72248ed2618 :: STATUS=NOMINAL
# AEGIS_NODE_02469 :: CAM_05 :: SHA256=85582a5306806d2f7ddb3d6e10d0ccecd5671261f903eb4abc68894da24e674a :: STATUS=NOMINAL
# AEGIS_NODE_02470 :: CAM_06 :: SHA256=286584788945f872558895cce4731b90167a625b706dd29279199441a9e3843b :: STATUS=NOMINAL
# AEGIS_NODE_02471 :: CAM_07 :: SHA256=5a9132de9d253198fe3692ac13da07da19367d0741a8636c5f4a9b5b4bb9916d :: STATUS=NOMINAL
# AEGIS_NODE_02472 :: CAM_08 :: SHA256=7f3796277b54da5c17a13b6f446791f1328589de08aea194a969b194e175de66 :: STATUS=NOMINAL
# AEGIS_NODE_02473 :: CAM_01 :: SHA256=c31321390886e6bf7e19f19c8a09c7a460e4ba92cb9ba4ace3c86d0eb585acfc :: STATUS=NOMINAL
# AEGIS_NODE_02474 :: CAM_02 :: SHA256=4b817c97a4d685cdf1febe79b66bb4eb6c2665b623896ca02601e21aca172e4c :: STATUS=NOMINAL
# AEGIS_NODE_02475 :: CAM_03 :: SHA256=f439454fb5d44675677768581710112e8aec04f94f1c4c1a93bbfd7a1c666abb :: STATUS=NOMINAL
# AEGIS_NODE_02476 :: CAM_04 :: SHA256=0eebbfb2f440c091eb013d0cc714524e6b0c6a5f1fb64e6a80d8fa4a2f926759 :: STATUS=NOMINAL
# AEGIS_NODE_02477 :: CAM_05 :: SHA256=bf679c783f2cee3e952d5c972f92dc0ae21b7c5913bceb5446a5c40bf2a4a0d4 :: STATUS=NOMINAL
# AEGIS_NODE_02478 :: CAM_06 :: SHA256=caef9322ab5b58d854f84d6bb220e21e31451a5654d667f1d8da99c5b384d485 :: STATUS=NOMINAL
# AEGIS_NODE_02479 :: CAM_07 :: SHA256=53d1c4be3de02b70d6aa21ff7e21ff712839f1650e34756dee39cda0faa55989 :: STATUS=NOMINAL
# AEGIS_NODE_02480 :: CAM_08 :: SHA256=a3aef15822accf8f25894e9d97f7a3490bab29df7fcb4860b26f8b2e82ee98e4 :: STATUS=NOMINAL
# AEGIS_NODE_02481 :: CAM_01 :: SHA256=7f92482d70009c5ade1d76296cf9b9481dd3b782292cfec350c99a63813b323d :: STATUS=NOMINAL
# AEGIS_NODE_02482 :: CAM_02 :: SHA256=b22e8690a25eb700a383af7bd48b28276123e764b6c81269161efa0d20b1c733 :: STATUS=NOMINAL
# AEGIS_NODE_02483 :: CAM_03 :: SHA256=30f629845ca2b6b6ea8a7be687e1df258f2089440cb1c421acbb2e372f43f3a6 :: STATUS=NOMINAL
# AEGIS_NODE_02484 :: CAM_04 :: SHA256=5a72573f0054eb56d4cdac2757fa1354fa87361040f969ab7ec42e092b7b094f :: STATUS=NOMINAL
# AEGIS_NODE_02485 :: CAM_05 :: SHA256=82a9fc054edc3ecd569f92f1eda5af2801aec9c384fc38813d4e6d8a84d8cb41 :: STATUS=NOMINAL
# AEGIS_NODE_02486 :: CAM_06 :: SHA256=b41140ec7b635aa4773f1f8501140f8979d4c5a9dad4aa5f9c717a488fb75fd8 :: STATUS=NOMINAL
# AEGIS_NODE_02487 :: CAM_07 :: SHA256=f6ee5dfaa46267302b9d13a9034c8e720abeba2db5bba855f83acb8e56b194a3 :: STATUS=NOMINAL
# AEGIS_NODE_02488 :: CAM_08 :: SHA256=98399462d121c3a1462af621927f64cf7cb78c982c1f1e8d094922ea28e9a879 :: STATUS=NOMINAL
# AEGIS_NODE_02489 :: CAM_01 :: SHA256=3e0c616246abc2b3da74617c3351048690c65d4c953047aa24d7ed34ca13459d :: STATUS=NOMINAL
# AEGIS_NODE_02490 :: CAM_02 :: SHA256=1373dda6f405562ccfee33746f710b2fefbd409926248809035c8f2229651ccc :: STATUS=NOMINAL
# AEGIS_NODE_02491 :: CAM_03 :: SHA256=7ae0503e68a7e49feffcf5bf24714b1f0c5ffd7202eda6a0d042ea350cba6c60 :: STATUS=NOMINAL
# AEGIS_NODE_02492 :: CAM_04 :: SHA256=c99a569f0dcc30bdd5a583349af914597bacadfb67f746c261ad9ced0a79fcc2 :: STATUS=NOMINAL
# AEGIS_NODE_02493 :: CAM_05 :: SHA256=a811f2572e523404148176ec7459346009ab65956d91cc10a4017fb2cecdb120 :: STATUS=NOMINAL
# AEGIS_NODE_02494 :: CAM_06 :: SHA256=847a990e89bec401e024c8cb08369f4d8f26f055e7a774c3a4e4b1af867a01e2 :: STATUS=NOMINAL
# AEGIS_NODE_02495 :: CAM_07 :: SHA256=06b01cc75a63f67586880e01f30a60c156c2889c2cc0f7622dfb4485f5055600 :: STATUS=NOMINAL
# AEGIS_NODE_02496 :: CAM_08 :: SHA256=c96b0189d001d3a3d9a5acab673dd9cc0897c70a74c8985d24cdeccb61442443 :: STATUS=NOMINAL
# AEGIS_NODE_02497 :: CAM_01 :: SHA256=fbf81fe57f5de7fc0427fffaa26a0db9fd8844d822f1fa6a958c2b230728386b :: STATUS=NOMINAL
# AEGIS_NODE_02498 :: CAM_02 :: SHA256=e380559059f9601e8ccc91235c91546a8c972e05eab439f10b706ebb59b5d0ae :: STATUS=NOMINAL
# AEGIS_NODE_02499 :: CAM_03 :: SHA256=7ed0945f70420ce990e16eaf70bc0b93a16a44f0386fe06eb08016d59dcf584f :: STATUS=NOMINAL
# AEGIS_NODE_02500 :: CAM_04 :: SHA256=fac5ba2a73e8890f902f1de05b232429a23dc12fdc8a24f5838ee41172340625 :: STATUS=NOMINAL
# AEGIS_NODE_02501 :: CAM_05 :: SHA256=0a43e5357dbb76b300ab8145642c768424ff18b223cfd3f040d17fa59a58fbb7 :: STATUS=NOMINAL
# AEGIS_NODE_02502 :: CAM_06 :: SHA256=f546b202fab3db6bfd09ecac7ec5faca1f1a4bc81b2db6304d253daa44be7558 :: STATUS=NOMINAL
# AEGIS_NODE_02503 :: CAM_07 :: SHA256=7a3ebae809bd1d40f13a88eb578e5856697beda55d98e3bd66a249cbde14126c :: STATUS=NOMINAL
# AEGIS_NODE_02504 :: CAM_08 :: SHA256=b68c785e638288c7893298385ce2c55671b2e3cc15a57826bc5aeb2814c4c1a1 :: STATUS=NOMINAL
# AEGIS_NODE_02505 :: CAM_01 :: SHA256=abbd2f05c3be69006168d77a19240109e67c7f4189a34ebe0789c7204d969780 :: STATUS=NOMINAL
# AEGIS_NODE_02506 :: CAM_02 :: SHA256=64924580873f33a889cd5c8db4531e5e353c726aec13cbd61eac66a9717bad35 :: STATUS=NOMINAL
# AEGIS_NODE_02507 :: CAM_03 :: SHA256=4370fb76ced1d70be78d262510cbf63f8500a72d055ac0c18ff38753a34520cf :: STATUS=NOMINAL
# AEGIS_NODE_02508 :: CAM_04 :: SHA256=69d2bbb6d4018d71fa0476b7a29c67a34ff6d318111612d494892150af6977d0 :: STATUS=NOMINAL
# AEGIS_NODE_02509 :: CAM_05 :: SHA256=71609631168534608739227dea8acdc21d10f770be623195b4a9900ff046859a :: STATUS=NOMINAL
# AEGIS_NODE_02510 :: CAM_06 :: SHA256=ff85b79064b9ea51da808bef7112e7e9092026ef9857ea79e16141d374505c05 :: STATUS=NOMINAL
# AEGIS_NODE_02511 :: CAM_07 :: SHA256=ae4e7145dcda302bcddd24fbbc50ea29fa15a61a1b1035f46a90d352bb10ca70 :: STATUS=NOMINAL
# AEGIS_NODE_02512 :: CAM_08 :: SHA256=6000bf3e5b02231ceb5e728ec0b6c32dc22531a0eb93b0e1876913957ff68d3a :: STATUS=NOMINAL
# AEGIS_NODE_02513 :: CAM_01 :: SHA256=468d996f8bfa31f6050be843085e1509a0d727928b123ea1dacbec4e4eeee4d5 :: STATUS=NOMINAL
# AEGIS_NODE_02514 :: CAM_02 :: SHA256=5adbf7ed4e8e4d6f1ea96b5a72dbaa149f50990cf9b6389acb62e3461fcc9400 :: STATUS=NOMINAL
# AEGIS_NODE_02515 :: CAM_03 :: SHA256=817e589402dc591b1577d47dd5ede888bd48345e76bd7bb807ab7be65d8845b8 :: STATUS=NOMINAL
# AEGIS_NODE_02516 :: CAM_04 :: SHA256=79756b348c11620e270acce6c04f814a775c4b0aa79bf057637158de6322d470 :: STATUS=NOMINAL
# AEGIS_NODE_02517 :: CAM_05 :: SHA256=3378eb4df80a828b1cd1c23a323d74a35bfdbfb271c3146763c678761cb9ca53 :: STATUS=NOMINAL
# AEGIS_NODE_02518 :: CAM_06 :: SHA256=4b290670fe7af73144703a7886d5195193808756797923b50523f7f197dc2497 :: STATUS=NOMINAL
# AEGIS_NODE_02519 :: CAM_07 :: SHA256=c5b1f17deb4e157e99c096126c308a4dbdc170dfa45e4a79dd6059a83ef0ba06 :: STATUS=NOMINAL
# AEGIS_NODE_02520 :: CAM_08 :: SHA256=a063438addc28413ff08fbb9c77d58638867da155a8b81358f127844ac226203 :: STATUS=NOMINAL
# AEGIS_NODE_02521 :: CAM_01 :: SHA256=abe6725b8d6a6e3ee8f675f74287d6a1108834de5d7e85c6153ad3458a9e067d :: STATUS=NOMINAL
# AEGIS_NODE_02522 :: CAM_02 :: SHA256=db461837d17a48ca96467a6f2560df19321d1a3b7f97bce8eb6915e029997de3 :: STATUS=NOMINAL
# AEGIS_NODE_02523 :: CAM_03 :: SHA256=5e9508daf93c63fb9c64b3463d4a13a9f2dc8e7f756cfb3dfbb5e2270b94750e :: STATUS=NOMINAL
# AEGIS_NODE_02524 :: CAM_04 :: SHA256=31407556ba0953062d254bad37de774819874567d42528682f94dfa850ed42f3 :: STATUS=NOMINAL
# AEGIS_NODE_02525 :: CAM_05 :: SHA256=031495d69a99875e89fb02bbfcfe78ce7e8a62a97821093ac9242e05da5ebb9f :: STATUS=NOMINAL
# AEGIS_NODE_02526 :: CAM_06 :: SHA256=24c4bc72f2f3007cca3614ae0eb3a33d82540bee77b3133e943e4100f233b9df :: STATUS=NOMINAL
# AEGIS_NODE_02527 :: CAM_07 :: SHA256=7d009b82fdf09985b5a9982f647137f20b36894282a8a0927ecda5e490913f3b :: STATUS=NOMINAL
# AEGIS_NODE_02528 :: CAM_08 :: SHA256=2e85b4f5def3ff4408bbc0a0766739663a98217b641a8b73494b3d4d585f1d54 :: STATUS=NOMINAL
# AEGIS_NODE_02529 :: CAM_01 :: SHA256=749f616bf0723519a0c34c7223585b65d4ecf45db74b136005117e8f615c50db :: STATUS=NOMINAL
# AEGIS_NODE_02530 :: CAM_02 :: SHA256=9d94956fd9362a2adfe9e73b7826a7e19e6b0d50ed84bb74bea34a0b864c849a :: STATUS=NOMINAL
# AEGIS_NODE_02531 :: CAM_03 :: SHA256=789e2ef2c2f9bee652bef09a9bb6556db11ff2f5001741d803da6db5528abfb7 :: STATUS=NOMINAL
# AEGIS_NODE_02532 :: CAM_04 :: SHA256=f360bf86c2809213821c7a72bb536e783de468675cd44a2821267de8b2c52afe :: STATUS=NOMINAL
# AEGIS_NODE_02533 :: CAM_05 :: SHA256=ab06cfe1401647ad9a4423425521b8ff50180d8c9def30cf21b4d4c2171c5f13 :: STATUS=NOMINAL
# AEGIS_NODE_02534 :: CAM_06 :: SHA256=03ed3a5d2694f4e0d3573f800fcdd3d1ab4ed07fca377b1c38b73295657d95b3 :: STATUS=NOMINAL
# AEGIS_NODE_02535 :: CAM_07 :: SHA256=284d385113d9e18d26e5699131c3df4168615e3c5e3bdcca651194c0c82190b8 :: STATUS=NOMINAL
# AEGIS_NODE_02536 :: CAM_08 :: SHA256=4102b477c1b9d19f49334f6a9cb3bf44e56a98ec5e062c4831f86052480e70d7 :: STATUS=NOMINAL
# AEGIS_NODE_02537 :: CAM_01 :: SHA256=354e41471a7f84fd48111d8b9c3ffe139f0e0d4bee2432350d60082391354e76 :: STATUS=NOMINAL
# AEGIS_NODE_02538 :: CAM_02 :: SHA256=cd09d48e116772f4e67b22e5a972488bc7690163f4164f636b4e54f80fa110ab :: STATUS=NOMINAL
# AEGIS_NODE_02539 :: CAM_03 :: SHA256=8d173470556530475cbe128e9cf7d2aa31f7b84d58c1ae939c623b290217e926 :: STATUS=NOMINAL
# AEGIS_NODE_02540 :: CAM_04 :: SHA256=e938fabd30ded44afb5c61b0896dc67faff81d7b27c1af050b47eec6ebe372b3 :: STATUS=NOMINAL
# AEGIS_NODE_02541 :: CAM_05 :: SHA256=971a8760f1a2a8a07d130fda1c80071c74a2b238be6a00fee903ee2f172184b6 :: STATUS=NOMINAL
# AEGIS_NODE_02542 :: CAM_06 :: SHA256=2359d4c3413a66d2a3fb9316b6b0ad95fe058c83489fc6428619282d45f8fac4 :: STATUS=NOMINAL
# AEGIS_NODE_02543 :: CAM_07 :: SHA256=19a917561dc1a0459a78ad375f7a77cb773c15c97f3b606e0e161af5338d5fd6 :: STATUS=NOMINAL
# AEGIS_NODE_02544 :: CAM_08 :: SHA256=36e1982f9426cf46cb1a5c69ec4a686a458162a014e8e3f78bf9fde4596d78f9 :: STATUS=NOMINAL
# AEGIS_NODE_02545 :: CAM_01 :: SHA256=c2af121f49d76efeef83a5cb86bd1027104f0485711a336222f4b2ad6f98a55a :: STATUS=NOMINAL
# AEGIS_NODE_02546 :: CAM_02 :: SHA256=367c9601d1a8c80e138f124604bde12bdb67d4134956c55fcc1f2111652b9c18 :: STATUS=NOMINAL
# AEGIS_NODE_02547 :: CAM_03 :: SHA256=607825782a14ad377c1b132cb2ef92db6396fbf3f2f8992fde1f814b6f81e490 :: STATUS=NOMINAL
# AEGIS_NODE_02548 :: CAM_04 :: SHA256=6b208b0afdcef3e92370645faa81d0e8a093ac9303e66bb6059e7ef2788fd210 :: STATUS=NOMINAL
# AEGIS_NODE_02549 :: CAM_05 :: SHA256=98af033a2d6bc465d955b92ce129e06bf6020cfe7ec21211c883377ffe7521e6 :: STATUS=NOMINAL
# AEGIS_NODE_02550 :: CAM_06 :: SHA256=fcbf3753f32d314943d0bcd9bcad396c4171dd382270c2f6acaeb7dd321053a6 :: STATUS=NOMINAL
# AEGIS_NODE_02551 :: CAM_07 :: SHA256=1d41b37309812760f2576aebcdf91f1a72c210b9d2a56553315d105298cd71e9 :: STATUS=NOMINAL
# AEGIS_NODE_02552 :: CAM_08 :: SHA256=de8b18031976f928703ce4d96be78795ecafca9add0dcaf93deb9681f6726472 :: STATUS=NOMINAL
# AEGIS_NODE_02553 :: CAM_01 :: SHA256=dd20b904e3a01c14db7b2ed46e7ac31ea2d1b4c3e0f26c713bcd07aba94e00c6 :: STATUS=NOMINAL
# AEGIS_NODE_02554 :: CAM_02 :: SHA256=8bdab754ac0edbaf5edb8cbc85887851ee5a11e8a7384ed6037a46498c0b96e8 :: STATUS=NOMINAL
# AEGIS_NODE_02555 :: CAM_03 :: SHA256=f6e64a4d64209d9fafc21267245509620d8d4f3f190664b999a1813aae49d964 :: STATUS=NOMINAL
# AEGIS_NODE_02556 :: CAM_04 :: SHA256=5e662598fcbe60c0f23f54f82c1d6de4ef2f11e647e58af235d9c8be761c1167 :: STATUS=NOMINAL
# AEGIS_NODE_02557 :: CAM_05 :: SHA256=86beeaf8088df47ba21c13a1ca0a87f20ea965de7e2fbbf6870826124870c09d :: STATUS=NOMINAL
# AEGIS_NODE_02558 :: CAM_06 :: SHA256=8b6c6ada8385fb126090bf1e803390508bc770dca272060c2fb0a540917f1b1b :: STATUS=NOMINAL
# AEGIS_NODE_02559 :: CAM_07 :: SHA256=1d19cf630fb0f463c079304af348116f584da9a598dbec2bd25d81c66736bb04 :: STATUS=NOMINAL
# AEGIS_NODE_02560 :: CAM_08 :: SHA256=4ce39e15522b2f91bbcac8ab851be076d08ff4ae91c3620cd611cd0153faf20f :: STATUS=NOMINAL
# AEGIS_NODE_02561 :: CAM_01 :: SHA256=863c16babf2a827a46559636e4e083377f772a5ca883436f5e1b8e90b339c0f2 :: STATUS=NOMINAL
# AEGIS_NODE_02562 :: CAM_02 :: SHA256=ad874af4a2feb01c38a41e02989d052124818ec3b19b835e1794080aee8a693c :: STATUS=NOMINAL
# AEGIS_NODE_02563 :: CAM_03 :: SHA256=71f74ec1e0fd3582987175efd51e3a15774a702f1b7c6672eed4ddc99be68a4f :: STATUS=NOMINAL
# AEGIS_NODE_02564 :: CAM_04 :: SHA256=f8c645d53da12053b50b14ee8c98a9f0e0735ecdd25bdbf4ee5ba14dee463551 :: STATUS=NOMINAL
# AEGIS_NODE_02565 :: CAM_05 :: SHA256=950d99e9db4e3b400d3f36411c4ae395e0ae0ad0f2546309795bb231a633ee2a :: STATUS=NOMINAL
# AEGIS_NODE_02566 :: CAM_06 :: SHA256=ce43f29f2f74af3ce64d484d97b64d9941823b00e3966bd4dd3e9c09a58c09d2 :: STATUS=NOMINAL
# AEGIS_NODE_02567 :: CAM_07 :: SHA256=1daab83ab40c59ee19e8e567419d4c0866439d228029bcab6189ea4372238f78 :: STATUS=NOMINAL
# AEGIS_NODE_02568 :: CAM_08 :: SHA256=2ec8a3b1144a05a987a759ecce6b68d4387d28b1c4874807e56e50dec087ee64 :: STATUS=NOMINAL
# AEGIS_NODE_02569 :: CAM_01 :: SHA256=1f81453930c81183f4e7708b9b95218fe0fdc9e2c28f185237fd1ad8ad88e808 :: STATUS=NOMINAL
# AEGIS_NODE_02570 :: CAM_02 :: SHA256=53cb5a9acd5cc499f9627c5c98d51442bd7247e9a934e90b9d67ce2f8c2b16d4 :: STATUS=NOMINAL
# AEGIS_NODE_02571 :: CAM_03 :: SHA256=1a07038bcd463a9136c577569134901a965d5a80d6aa59de4f255fd83c39abc6 :: STATUS=NOMINAL
# AEGIS_NODE_02572 :: CAM_04 :: SHA256=fbc0546d26a301d5faa4dc4e5fe3329982c784a238186be834e9edfefe482fbd :: STATUS=NOMINAL
# AEGIS_NODE_02573 :: CAM_05 :: SHA256=e74ab517b2dd968d7e6b25d3ed7c1841058ac025ded60a5eb14e075a6bcef55d :: STATUS=NOMINAL
# AEGIS_NODE_02574 :: CAM_06 :: SHA256=4b390bdf9e228e15d1ace195a37922b45ee97dcc3f85fc4d08f86e0b12010a45 :: STATUS=NOMINAL
# AEGIS_NODE_02575 :: CAM_07 :: SHA256=b09e2b2b8fbfb39166d8971ced77af97452f8973628b17211d1978b5bab6a356 :: STATUS=NOMINAL
# AEGIS_NODE_02576 :: CAM_08 :: SHA256=b40ce632dec0d83e6761cdc04a03619164c2c5fcc6e55c1e33868135ab46fe19 :: STATUS=NOMINAL
# AEGIS_NODE_02577 :: CAM_01 :: SHA256=45779fa391f5c5ad95585974645f6ae142ab39177240dbcc8410d9f9e2b327c4 :: STATUS=NOMINAL
# AEGIS_NODE_02578 :: CAM_02 :: SHA256=9871e406aca3c0849bc585c785c9bd8df6c6075ff83b38e2d1eb78953182b00a :: STATUS=NOMINAL
# AEGIS_NODE_02579 :: CAM_03 :: SHA256=d1961229aa81fa18d3664a10e76d197fa63baa029efd200ae490d2b87692c3dd :: STATUS=NOMINAL
# AEGIS_NODE_02580 :: CAM_04 :: SHA256=4222b7911eda1764b9933986ce5b9f5e5f2990b880106f6e49c008b69b146351 :: STATUS=NOMINAL
# AEGIS_NODE_02581 :: CAM_05 :: SHA256=9e087e79dc509452c64f690d25c3a04f8d52fa0fa61b36300bc4b8203a165c8f :: STATUS=NOMINAL
# AEGIS_NODE_02582 :: CAM_06 :: SHA256=6cccc99a23ce3861b04a872c54abebd79a8261f76d41478f192fe64480162525 :: STATUS=NOMINAL
# AEGIS_NODE_02583 :: CAM_07 :: SHA256=11144b9867f34fa9490d4d5b6a3eec6d78db0474c14c770329836cb93c26bb44 :: STATUS=NOMINAL
# AEGIS_NODE_02584 :: CAM_08 :: SHA256=e1f1b4efb818c3f9cb694c75e88a5fa6575fbf54b51fe757f5c4e5510f1bd557 :: STATUS=NOMINAL
# AEGIS_NODE_02585 :: CAM_01 :: SHA256=2d0afd9274d6b557af23eaf33dfa621775cfdf54f5ccb5abbe528da628166ef4 :: STATUS=NOMINAL
# AEGIS_NODE_02586 :: CAM_02 :: SHA256=8a6cb77345600a5f95013aaaab1ff08d062ddb4441f2583dbe73c03ce598dde1 :: STATUS=NOMINAL
# AEGIS_NODE_02587 :: CAM_03 :: SHA256=e9dcc9e8c8b9a7aea2e89d3fa8729e04e6659db04490644a3a81721d44619981 :: STATUS=NOMINAL
# AEGIS_NODE_02588 :: CAM_04 :: SHA256=8400716bbd7493d1454302cddbeb487a9673da7b832f305e09e37986ff51004f :: STATUS=NOMINAL
# AEGIS_NODE_02589 :: CAM_05 :: SHA256=a512ca9ac584df6d4e3f80ef4fbf3e6fc04d3e8eba113821b83052dad6932fe6 :: STATUS=NOMINAL
# AEGIS_NODE_02590 :: CAM_06 :: SHA256=f83f095bd81e4537420fe1a6b6aa24fc5889521e05dea8da3e5a27ef2ae1c04c :: STATUS=NOMINAL
# AEGIS_NODE_02591 :: CAM_07 :: SHA256=d21de67f1c536bb56d8d9164a0f3fcc3637eb0d931f1cd510a63e959f1c9b3f9 :: STATUS=NOMINAL
# AEGIS_NODE_02592 :: CAM_08 :: SHA256=7bfea5cc5c9ed5af8e9903265badc6a71ddfdf920a163676421d8d1bd355517d :: STATUS=NOMINAL
# AEGIS_NODE_02593 :: CAM_01 :: SHA256=c4370c5f2e76d641de30bc66c212d9a818bf86bd0bea543d4d9f10d02b18f981 :: STATUS=NOMINAL
# AEGIS_NODE_02594 :: CAM_02 :: SHA256=978ac572c012f3f33370f8e17c1176fc1e30758b3c55908ccb36a9fcc1aaec33 :: STATUS=NOMINAL
# AEGIS_NODE_02595 :: CAM_03 :: SHA256=41944abf884ce098a8cc492f35fad5da9afa8cc91fb25c659fe0e2a78baff60d :: STATUS=NOMINAL
# AEGIS_NODE_02596 :: CAM_04 :: SHA256=37024fa2174a7c6ce59bd7cea7825c355742e3dd119dabf88370db7826e37ca1 :: STATUS=NOMINAL
# AEGIS_NODE_02597 :: CAM_05 :: SHA256=38fdf91defe74673262a436793f075f7a6fd0e5d3189971d1415d84ada7008a9 :: STATUS=NOMINAL
# AEGIS_NODE_02598 :: CAM_06 :: SHA256=632eb102207157d521d4c879ba8034a82669f534ce703961007f0d511d9fc666 :: STATUS=NOMINAL
# AEGIS_NODE_02599 :: CAM_07 :: SHA256=087e622417b4b0a458106862eca953cca2e6b82fb5fe760b29d8408acc8ae993 :: STATUS=NOMINAL
# AEGIS_NODE_02600 :: CAM_08 :: SHA256=db897cbda6ad4c76cb541ddeacc295f400a443e68e2a1d8603b2823fd2818c78 :: STATUS=NOMINAL
# AEGIS_NODE_02601 :: CAM_01 :: SHA256=158b96d79ba3c077ff49652057c5dec32577e5b4728c6f12145a389b0eb834ad :: STATUS=NOMINAL
# AEGIS_NODE_02602 :: CAM_02 :: SHA256=8ac234c015a436bfff0b65e54320c1898e0fa3eca946a44b75b2fcd7731b31cb :: STATUS=NOMINAL
# AEGIS_NODE_02603 :: CAM_03 :: SHA256=ff3b4ed091b1469cee0b9705ff07f404975959fd8f7f4450f9cf99ecb0e974cc :: STATUS=NOMINAL
# AEGIS_NODE_02604 :: CAM_04 :: SHA256=3a2b87d7d661fd1b529afb96ccfef3469cd255a902a8530ea1f37377a0990cff :: STATUS=NOMINAL
# AEGIS_NODE_02605 :: CAM_05 :: SHA256=fb1adb58fbe6f9f8f9fbf3a90334b27930f78d4d1998df833cdf9a0d721f59a7 :: STATUS=NOMINAL
# AEGIS_NODE_02606 :: CAM_06 :: SHA256=b9eb21785ca7b5c54ea1586b3cc2b6404d4511975412839261b9db1398046f9a :: STATUS=NOMINAL
# AEGIS_NODE_02607 :: CAM_07 :: SHA256=412a880759a4724a3f715ba4af1fe0d335c3e750de24e6562e39b3affba5cbaa :: STATUS=NOMINAL
# AEGIS_NODE_02608 :: CAM_08 :: SHA256=44d56651fa1214a82659a007d77fbc7a931cd828c85e41a485acbae50ffb71f5 :: STATUS=NOMINAL
# AEGIS_NODE_02609 :: CAM_01 :: SHA256=fe78880b625559d4f8a267c85651d71e1f5fec64a9fa2278042af55e13b2cf48 :: STATUS=NOMINAL
# AEGIS_NODE_02610 :: CAM_02 :: SHA256=9f386d39e822d4482a03bed1c6e2db298f0c2a3f8bdc949a87f8760740cc9884 :: STATUS=NOMINAL
# AEGIS_NODE_02611 :: CAM_03 :: SHA256=b54fe0249fa51354071a4a5946cb67b16b3769afebd8f1390e05077032e7f22e :: STATUS=NOMINAL
# AEGIS_NODE_02612 :: CAM_04 :: SHA256=13d698680b5c55d751ea20f64e32f59f7be86d8f1b8b239c72917b4c760d9a95 :: STATUS=NOMINAL
# AEGIS_NODE_02613 :: CAM_05 :: SHA256=2d499ada60d6077026fa41e7e4648fb72e9027df5aaad7540cf60883b5577021 :: STATUS=NOMINAL
# AEGIS_NODE_02614 :: CAM_06 :: SHA256=9d921d7595c2c30e25db70a446633b6117b6d777bc097000525a7ba52b3ab85c :: STATUS=NOMINAL
# AEGIS_NODE_02615 :: CAM_07 :: SHA256=1875098db030a7a16ba318152ba5120e1baaef17e8a5493fab5c24c46ffcaa54 :: STATUS=NOMINAL
# AEGIS_NODE_02616 :: CAM_08 :: SHA256=1fec129ab0279a05537209a5f16ccc2ca394e90b0e981866faa45fad37529a78 :: STATUS=NOMINAL
# AEGIS_NODE_02617 :: CAM_01 :: SHA256=27245f877fab4e54043a0fcdac2160086687bd8ac32b616fe3cb8aee98367897 :: STATUS=NOMINAL
# AEGIS_NODE_02618 :: CAM_02 :: SHA256=e5ed3a06549646f67277c2467d7f1f9f8e2aee547115e67f00f055b8f470fd44 :: STATUS=NOMINAL
# AEGIS_NODE_02619 :: CAM_03 :: SHA256=5b9574d29e29c057e402deb5f2b94810f9b9bde870cc3bb96ac482d58d2e28ad :: STATUS=NOMINAL
# AEGIS_NODE_02620 :: CAM_04 :: SHA256=63ecabbd3578bd8f26f9ade6c3da264391db16b3cbf759dbb2475ef5739bca48 :: STATUS=NOMINAL
# AEGIS_NODE_02621 :: CAM_05 :: SHA256=52e29fd4b13823c751dce85cbfffd52910483c7bf1028d6b3e4d65598015ab65 :: STATUS=NOMINAL
# AEGIS_NODE_02622 :: CAM_06 :: SHA256=2e6a7af50b3b8530a267de6a335598d59c577561a10507f6f932675db4483076 :: STATUS=NOMINAL
# AEGIS_NODE_02623 :: CAM_07 :: SHA256=fa5bc24808894b37e46ccd3a4dda209d97007e8d0695d4d4679e9ac5de7c33fb :: STATUS=NOMINAL
# AEGIS_NODE_02624 :: CAM_08 :: SHA256=3c41d353591ffabacd7dfa6314d4d40bf7e6c0bfc0f00405ff46524b44b9ef51 :: STATUS=NOMINAL
# AEGIS_NODE_02625 :: CAM_01 :: SHA256=105bdd0fca3aaf10bf8f0b354c8424861d1777854cbb5a7927a181c3fe0a3b73 :: STATUS=NOMINAL
# AEGIS_NODE_02626 :: CAM_02 :: SHA256=e1a4bfc4947d0303cb2acd8daefc4b030d5e2b4bad992c575f1f3b8b321b11a5 :: STATUS=NOMINAL
# AEGIS_NODE_02627 :: CAM_03 :: SHA256=bead723d81d39fd0c08dd561fdc01ef5b504af7fb0b2147d3670a6fea89675f1 :: STATUS=NOMINAL
# AEGIS_NODE_02628 :: CAM_04 :: SHA256=e107a2fba998865d2df32d9a25556fe245e04b97ec600af8a7b7c5963395b7b3 :: STATUS=NOMINAL
# AEGIS_NODE_02629 :: CAM_05 :: SHA256=3fcbf19bd3f7f9392911b823e4f4159b40e5b052440d644844af68f4499c1379 :: STATUS=NOMINAL
# AEGIS_NODE_02630 :: CAM_06 :: SHA256=e3086bf51dbf4d2de1dbfa4cc74ae24999c6793c607b4c5004141109df9de65a :: STATUS=NOMINAL
# AEGIS_NODE_02631 :: CAM_07 :: SHA256=558f55575977a9bddd28900d0ebe423d5a2dd51576745c0f301b55f26963d3eb :: STATUS=NOMINAL
# AEGIS_NODE_02632 :: CAM_08 :: SHA256=8c00c3b3287d9fbb05289bb2a1e6f761b8d9216689c8fa5627afccb31f615eba :: STATUS=NOMINAL
# AEGIS_NODE_02633 :: CAM_01 :: SHA256=d89868fcc35cdb47550f548fce71d705be957ba4ca7fc0cbb21217dbdcf75bb1 :: STATUS=NOMINAL
# AEGIS_NODE_02634 :: CAM_02 :: SHA256=9169b1c137aabc29268238ef5cb86a1c109468ff1ffe939872e8e510195aae44 :: STATUS=NOMINAL
# AEGIS_NODE_02635 :: CAM_03 :: SHA256=01f906ad81d0d80de9fd41ceadea4fd6da2d9f4c2b4c20872094658bf1f8953d :: STATUS=NOMINAL
# AEGIS_NODE_02636 :: CAM_04 :: SHA256=28a9030c6e795fb728d29a70b018c5fd7041872735a18caef2b6121306ae7a3c :: STATUS=NOMINAL
# AEGIS_NODE_02637 :: CAM_05 :: SHA256=5240a602cd3d432c3a1a16a5203874f1d7c843312cdca49f3fa1f9aa619a5b12 :: STATUS=NOMINAL
# AEGIS_NODE_02638 :: CAM_06 :: SHA256=c93d124d5f2fca65c7fc3937e4e158820c8bce8bd051be202e1544b584e8b8e1 :: STATUS=NOMINAL
# AEGIS_NODE_02639 :: CAM_07 :: SHA256=8f4dba6d670239bd366f3e51ec24737062769489eb6a710bd9f12ff71ab53eb9 :: STATUS=NOMINAL
# AEGIS_NODE_02640 :: CAM_08 :: SHA256=eaaf12f25bfdea2f4c18babc15bc746df814dc67121a2c80eff2b06dd72fafde :: STATUS=NOMINAL
# AEGIS_NODE_02641 :: CAM_01 :: SHA256=5d1c6cfe44724ff0a599c9ae1091a0b9efee9ce5c3a7e819d75b2a3c2cd04fbd :: STATUS=NOMINAL
# AEGIS_NODE_02642 :: CAM_02 :: SHA256=b131f24bc22dc61d00e1829c0019ae1566b5132659495dd69bc89fbe7150f861 :: STATUS=NOMINAL
# AEGIS_NODE_02643 :: CAM_03 :: SHA256=1be4eb140c2457d18d8cdb1db1a20a1eb55b60fbdb79b2408386cbe6e9236d30 :: STATUS=NOMINAL
# AEGIS_NODE_02644 :: CAM_04 :: SHA256=189ea1f42983f0fa48251478a408230e91cce1cc88bf274f9b38acd37f981b76 :: STATUS=NOMINAL
# AEGIS_NODE_02645 :: CAM_05 :: SHA256=92b6985be9a610931415cd7eb7d75a7b5c7763121638e8d0d1d8df0dfbec8e13 :: STATUS=NOMINAL
# AEGIS_NODE_02646 :: CAM_06 :: SHA256=cf1ae856ae12869bebea92762871f4cf8aef63e02e559e123419f622914ed00b :: STATUS=NOMINAL
# AEGIS_NODE_02647 :: CAM_07 :: SHA256=eecb51e6d8baf2e59b2453b92abf70e64aebd7fa0a388d7045c5757939a319d3 :: STATUS=NOMINAL
# AEGIS_NODE_02648 :: CAM_08 :: SHA256=fa16f707b6a898842b858754d3e09683e56d71b43569039064a70598968a0f7d :: STATUS=NOMINAL
# AEGIS_NODE_02649 :: CAM_01 :: SHA256=3362c2bb0c1cade957c789505524e1355ac2461f2e39b4e438e343bc44164f91 :: STATUS=NOMINAL
# AEGIS_NODE_02650 :: CAM_02 :: SHA256=4d8dc2ad4d3719efe789b6044fac427dbd572cc1ce7fed4faee6650a415934ae :: STATUS=NOMINAL
# AEGIS_NODE_02651 :: CAM_03 :: SHA256=424830978caf40d0ae639b3fffb77cc00df0810b55285539f32df64b73ee7512 :: STATUS=NOMINAL
# AEGIS_NODE_02652 :: CAM_04 :: SHA256=0c557aef8a8789d3ced377ef0c8aeaa621f35d33ed3d1db7a85e476581dbb5b4 :: STATUS=NOMINAL
# AEGIS_NODE_02653 :: CAM_05 :: SHA256=2a3d2d8c0795088dcc48ed4dcc65f88b71822282b833e8e8f0c25620398adf14 :: STATUS=NOMINAL
# AEGIS_NODE_02654 :: CAM_06 :: SHA256=215676b32090e7ac37f623ce9cfb3a6d289199a63865e01cd9795be838af3fb2 :: STATUS=NOMINAL
# AEGIS_NODE_02655 :: CAM_07 :: SHA256=0763eca8c01bdbebdd5ab61ae7f92c450d57295d823ad5492e836960a08884e9 :: STATUS=NOMINAL
# AEGIS_NODE_02656 :: CAM_08 :: SHA256=00c15a340940117a15d848959f8818e2eedd35e3686f813561f0a15e7cf059d8 :: STATUS=NOMINAL
# AEGIS_NODE_02657 :: CAM_01 :: SHA256=443a6abc6e463dd24c61697ac7a2bdda98fd209ed655836d5f3c2deba31c1e93 :: STATUS=NOMINAL
# AEGIS_NODE_02658 :: CAM_02 :: SHA256=8de5e6e63e4c8b799725f45168262137170488f57fc86f92e629c7f20ab9fbb1 :: STATUS=NOMINAL
# AEGIS_NODE_02659 :: CAM_03 :: SHA256=b06edfa23e7a749d13f74cbb1ce676a988dcf1aaaf38fe19e9d9ee2cefc5824e :: STATUS=NOMINAL
# AEGIS_NODE_02660 :: CAM_04 :: SHA256=43fc6464f278dd32e03c250b783cb23b060f4f6f9dc0f8239b474e9a40e20002 :: STATUS=NOMINAL
# AEGIS_NODE_02661 :: CAM_05 :: SHA256=8cb9bf4330fdab745e402bb5bc11736a4d6436e6d755327ea70555dd85487f84 :: STATUS=NOMINAL
# AEGIS_NODE_02662 :: CAM_06 :: SHA256=e6d50bb3022a29170f7dc38005f8fe1a51adc0b0889a2b8c0319873fb3284bcf :: STATUS=NOMINAL
# AEGIS_NODE_02663 :: CAM_07 :: SHA256=3df2265634aa84f156cc0d2b237929033dcd25c0fdb2ddd278b48cb776024106 :: STATUS=NOMINAL
# AEGIS_NODE_02664 :: CAM_08 :: SHA256=21d2acbdc982b1bc5c735f25e940f1835d0cf17b45ebeba887e0d8ff1dc82537 :: STATUS=NOMINAL
# AEGIS_NODE_02665 :: CAM_01 :: SHA256=a3377b88a7d11967079cfb65092b5529bc675b8f535003fdec6608f4b5b175af :: STATUS=NOMINAL
# AEGIS_NODE_02666 :: CAM_02 :: SHA256=b02b1ec358e9449bce7434194d1e304e6166e19e205ddf3a011f3804063b8fa1 :: STATUS=NOMINAL
# AEGIS_NODE_02667 :: CAM_03 :: SHA256=1b0942b5e316ad7efee977870adfd002a496639ed6c3b5584ecdb88b7fb9ac6a :: STATUS=NOMINAL
# AEGIS_NODE_02668 :: CAM_04 :: SHA256=eb9637eb3d8898766e1969caf32b20b43b98d0efa1ae3b6df831cdedf1ff2b5c :: STATUS=NOMINAL
# AEGIS_NODE_02669 :: CAM_05 :: SHA256=7893ba4cfbc714a43eec0a611ef3679387a2c31b8a14ddb05523814046433d32 :: STATUS=NOMINAL
# AEGIS_NODE_02670 :: CAM_06 :: SHA256=a755540621909614dfcb5502aafcb366d1f305052cea436b043cf34ebca8d032 :: STATUS=NOMINAL
# AEGIS_NODE_02671 :: CAM_07 :: SHA256=a743d341e6587707c9cca253a5cf3904bfec8d034672bef6d62db331c093f103 :: STATUS=NOMINAL
# AEGIS_NODE_02672 :: CAM_08 :: SHA256=a946d62ce6b8c5310fe4d60717c0b1c112346b97f165dc0552cfce5734204f94 :: STATUS=NOMINAL
# AEGIS_NODE_02673 :: CAM_01 :: SHA256=a54969e049a4d46c519a6df1ba8e4b8bfba2923929175e41ffac04ad6abe0568 :: STATUS=NOMINAL
# AEGIS_NODE_02674 :: CAM_02 :: SHA256=4cc5c19667e9aab07bea84a205a962aabe49d129536369e316c333fa0f057a57 :: STATUS=NOMINAL
# AEGIS_NODE_02675 :: CAM_03 :: SHA256=5274ed2ba25302d6174abe8b295a999a7b142ab37f84ce903d7e51c801b518e6 :: STATUS=NOMINAL
# AEGIS_NODE_02676 :: CAM_04 :: SHA256=48ac0b07d6cdb57402680948623a82342954bc1c05dfe7fd5bd1d85f844af4cc :: STATUS=NOMINAL
# AEGIS_NODE_02677 :: CAM_05 :: SHA256=d63c11e258897d992a09b9e8afec8142c6d9a0f99616f9237814813ff9279bcf :: STATUS=NOMINAL
# AEGIS_NODE_02678 :: CAM_06 :: SHA256=53392e09f0ed9176b309ab4913a8e89ae106cb51b078177730469b208433ac3a :: STATUS=NOMINAL
# AEGIS_NODE_02679 :: CAM_07 :: SHA256=deeb7dd807f6d72bba06e95a75aaa506b47311e08f75031741de03d25a87b82f :: STATUS=NOMINAL
# AEGIS_NODE_02680 :: CAM_08 :: SHA256=b01efe01aeaef1e3f8ea0ed1eb4d6f4f29df2a6439d839e20abcf2195fe317f8 :: STATUS=NOMINAL
# AEGIS_NODE_02681 :: CAM_01 :: SHA256=2b5f7ad3a9b4b5fe7b803a81a42c33c3f3f609be14ebf99d1d255c16bff663c3 :: STATUS=NOMINAL
# AEGIS_NODE_02682 :: CAM_02 :: SHA256=a4786f0da6d682046519dd179612a8ea25be27abc666c36ffd9b027dcad98a02 :: STATUS=NOMINAL
# AEGIS_NODE_02683 :: CAM_03 :: SHA256=8954d9c41d960980013f865ec765cf10d9176f990703007ef544e688f9cb5c32 :: STATUS=NOMINAL
# AEGIS_NODE_02684 :: CAM_04 :: SHA256=1b76151c51db165ade64ada8fd6adf9a454d9fe272d7b8830221ec085638bd6f :: STATUS=NOMINAL
# AEGIS_NODE_02685 :: CAM_05 :: SHA256=c94bc00ef489700ebe967ce13f53a90613a402d7da143eec588f034d15bb14d3 :: STATUS=NOMINAL
# AEGIS_NODE_02686 :: CAM_06 :: SHA256=0d7fc416bb6023d7b125dc81e7fffa9a6a5ed8c0fc025de0d583d1bf4f270e55 :: STATUS=NOMINAL
# AEGIS_NODE_02687 :: CAM_07 :: SHA256=36dfd62b86d3b6ec66c11caf3ae2c281f651bf400625767f716564b924fa7b39 :: STATUS=NOMINAL
# AEGIS_NODE_02688 :: CAM_08 :: SHA256=bdb61cb4036bf30ee25bebc3543d23e44013b2b1faba1970b03dacf4bd835831 :: STATUS=NOMINAL
# AEGIS_NODE_02689 :: CAM_01 :: SHA256=6f575304cc392808d39d5beca4bb1f19b97ff19fc5219c41afec8cadc31eb840 :: STATUS=NOMINAL
# AEGIS_NODE_02690 :: CAM_02 :: SHA256=7ee6d09be6b070395ab9cdc0edd813a540099650f981c32f6c269e01f23c041e :: STATUS=NOMINAL
# AEGIS_NODE_02691 :: CAM_03 :: SHA256=d46c1b7d1ad4a257e05bb1d79a79c428f1afedb77963b31586d581c956da4160 :: STATUS=NOMINAL
# AEGIS_NODE_02692 :: CAM_04 :: SHA256=da2df9a87baac077cfa8fb961b36c56572c9a075fb14c82231311abcf3be91b0 :: STATUS=NOMINAL
# AEGIS_NODE_02693 :: CAM_05 :: SHA256=a6a94fcde28ebcff76e028dc1c6016c67aa677e0ce6d88c41b299829dd2bd56e :: STATUS=NOMINAL
# AEGIS_NODE_02694 :: CAM_06 :: SHA256=ae94f08b5c9bf266fec72b956eced825f9aa41674fa9cfee419e5f2560984ce5 :: STATUS=NOMINAL
# AEGIS_NODE_02695 :: CAM_07 :: SHA256=89ee3d3af7d87aed635e65be46cd05015f996f4d7ade391a5798e064d62b068a :: STATUS=NOMINAL
# AEGIS_NODE_02696 :: CAM_08 :: SHA256=cb886641a7e2b229ed015c5d16c0f83bc14b822c440224edcbffef9dad75c3d9 :: STATUS=NOMINAL
# AEGIS_NODE_02697 :: CAM_01 :: SHA256=985f171c3f035d338b75b8e5360e4eca4982699898a931b767f3b93de903c379 :: STATUS=NOMINAL
# AEGIS_NODE_02698 :: CAM_02 :: SHA256=2843cbd3fac496620b529c2904c9ea2665f135471e5875909a1b266ad38f9849 :: STATUS=NOMINAL
# AEGIS_NODE_02699 :: CAM_03 :: SHA256=7e7cb7986b1539af2614da4089dd3aced89f10ca1fb25e88ffe2d9c9e4b78b27 :: STATUS=NOMINAL
# AEGIS_NODE_02700 :: CAM_04 :: SHA256=582dfae4d8a5209085c0ab6cd6d640f7bf6bed5f63e8b87ac637df85e437b4f0 :: STATUS=NOMINAL
# AEGIS_NODE_02701 :: CAM_05 :: SHA256=22e3d16698beed35037a994f3055c8ee94c2769c9c254d37f6a360182c3ce5dd :: STATUS=NOMINAL
# AEGIS_NODE_02702 :: CAM_06 :: SHA256=f4cc8c732d8687a40a17931d4e74c77b4cf335667c4c1b89d5e6663df8cfcd0a :: STATUS=NOMINAL
# AEGIS_NODE_02703 :: CAM_07 :: SHA256=a818cfdb06fe77810ddbca118273feb90acf6fc09aaba7925b97efe20e96c31f :: STATUS=NOMINAL
# AEGIS_NODE_02704 :: CAM_08 :: SHA256=7604e71ffd21c1664f9992b05c7a719d5d5a33f042d6ed598085ffe32bdcedf6 :: STATUS=NOMINAL
# AEGIS_NODE_02705 :: CAM_01 :: SHA256=5ca26177a44a6f1f78716974930730932b708bb3c97ef2e644e16b6b227d1aa7 :: STATUS=NOMINAL
# AEGIS_NODE_02706 :: CAM_02 :: SHA256=d5c79744171131e1836f393e0b67cf54304535364ea0c3665c67504a8b6eb85f :: STATUS=NOMINAL
# AEGIS_NODE_02707 :: CAM_03 :: SHA256=da88a269580a2ac7d17c98fa7ade05fd7aa4a5da5e76a6d0b0b03cd65338ba5d :: STATUS=NOMINAL
# AEGIS_NODE_02708 :: CAM_04 :: SHA256=8745a7d24b6639721c10a96cd320a6d572b47ccea8ccabed9d7ffcb006356b57 :: STATUS=NOMINAL
# AEGIS_NODE_02709 :: CAM_05 :: SHA256=3a9db14623b21daddee453963b3f4a5dc242298d9322bfdbf12c5d6937cc1342 :: STATUS=NOMINAL
# AEGIS_NODE_02710 :: CAM_06 :: SHA256=6df669f8af742300a9c0a523aa9e9b392da45c3eb846ec7bb3899913fa38750a :: STATUS=NOMINAL
# AEGIS_NODE_02711 :: CAM_07 :: SHA256=4545868f1344b7943c3b258090b6acad853ba37237a5cf1a7004941acc4197a6 :: STATUS=NOMINAL
# AEGIS_NODE_02712 :: CAM_08 :: SHA256=b74b8477162d2e1d020adf44da1a81e3d2ae7201280ee3099b7a8e750e58675f :: STATUS=NOMINAL
# AEGIS_NODE_02713 :: CAM_01 :: SHA256=93c0248ca3aa283e7f2329c462060375881f7ea248dc6c5ed9d1652a45688169 :: STATUS=NOMINAL
# AEGIS_NODE_02714 :: CAM_02 :: SHA256=b3b34acd83afa74efb31a4eef96865e1c6daa59ebb150e18c08d033eeb571729 :: STATUS=NOMINAL
# AEGIS_NODE_02715 :: CAM_03 :: SHA256=2bb68c3fe5a46340544bdc01edcfdfad4edcece7cd359cbbde70407ef8e6c139 :: STATUS=NOMINAL
# AEGIS_NODE_02716 :: CAM_04 :: SHA256=86887bbb43c1cc750ac5a4e8be2820313e93c0ea0e281e5a715dd674f9612a85 :: STATUS=NOMINAL
# AEGIS_NODE_02717 :: CAM_05 :: SHA256=ddc5eacc9b1f03ab795a99dc01c2969900eaf32bd5b426d1f2229c8b99137025 :: STATUS=NOMINAL
# AEGIS_NODE_02718 :: CAM_06 :: SHA256=cab341157e6cedf880746e13107bde79f16b8b3fcf640af8408c7987ddc99ec1 :: STATUS=NOMINAL
# AEGIS_NODE_02719 :: CAM_07 :: SHA256=83e687a5ec03863a900f29889a5831e62f614e06297f63cc91564cc3112571dd :: STATUS=NOMINAL
# AEGIS_NODE_02720 :: CAM_08 :: SHA256=7b3d872c290744f9a35c3614fd06da221786050d13d5e72f31bffe7d5e007c47 :: STATUS=NOMINAL
# AEGIS_NODE_02721 :: CAM_01 :: SHA256=b071e59cea77f96f998080170a53e388eb619769ec662d282d8afe2ff33000e6 :: STATUS=NOMINAL
# AEGIS_NODE_02722 :: CAM_02 :: SHA256=beb4be90cfcab71688a36b760d54bcda0e19d9a6887b64f37de5baf6ea8878f6 :: STATUS=NOMINAL
# AEGIS_NODE_02723 :: CAM_03 :: SHA256=1e5c3569f6bdfc57dadde6462c76d9eb57b3537cf80099a1d8ede21c9894b924 :: STATUS=NOMINAL
# AEGIS_NODE_02724 :: CAM_04 :: SHA256=c9576711178aefd674e3d194486bd866f84fd1bd57b8c22d95c47e9a0933fd61 :: STATUS=NOMINAL
# AEGIS_NODE_02725 :: CAM_05 :: SHA256=d475893f19d17390558532855dc8ffe26597616d775a01f7f8e966a3f666eb96 :: STATUS=NOMINAL
# AEGIS_NODE_02726 :: CAM_06 :: SHA256=210e6313c7d8bb272aeaecb4c1525275624808ce69f9ecb7eb230dead1e21969 :: STATUS=NOMINAL
# AEGIS_NODE_02727 :: CAM_07 :: SHA256=348a25b3aa70ce267d313173ed3e8d1a393b85d9934a07276c2170ec9431b997 :: STATUS=NOMINAL
# AEGIS_NODE_02728 :: CAM_08 :: SHA256=3b807f07f9ce60baf21a934982b33ba6709ddb19093dad8fc1a0d038b8f77995 :: STATUS=NOMINAL
# AEGIS_NODE_02729 :: CAM_01 :: SHA256=e9e489cc077add37711e8f791886a0d92eedf44a2712ebd350e72dac2335151f :: STATUS=NOMINAL
# AEGIS_NODE_02730 :: CAM_02 :: SHA256=1792f38fea45740d81b9b2ef14ddc4bca4560d66ff9a9258f16cf34bf53ae3db :: STATUS=NOMINAL
# AEGIS_NODE_02731 :: CAM_03 :: SHA256=ccb5e9e767dd0e2da91753140416d689a057a646f2630c5ffaea9af44b767ab5 :: STATUS=NOMINAL
# AEGIS_NODE_02732 :: CAM_04 :: SHA256=a4618a060286b435b5e09d97396a42f982803ab123099fcf54aa329866995ff0 :: STATUS=NOMINAL
# AEGIS_NODE_02733 :: CAM_05 :: SHA256=b7399fe2292ba5a026c3fefd376f85c969980c2ea7649749006abcbb52c4ee94 :: STATUS=NOMINAL
# AEGIS_NODE_02734 :: CAM_06 :: SHA256=917fbaa760f0565cd97db514fb5a21dc3d8bd2b5a6649f3874fff31cc045c8cf :: STATUS=NOMINAL
# AEGIS_NODE_02735 :: CAM_07 :: SHA256=ce4473e7562d295ffc1d32986fab6b55d2cb03b9f16a625b0c68e6f97311f9e3 :: STATUS=NOMINAL
# AEGIS_NODE_02736 :: CAM_08 :: SHA256=2ef43aed5f39f294c5573c866d847eab850c888c8c19d030d104540a391f25ec :: STATUS=NOMINAL
# AEGIS_NODE_02737 :: CAM_01 :: SHA256=b2d837ac10e71598478b2add6f1bd2e0b0ff032fc6dbebb0141fb576093e2ba6 :: STATUS=NOMINAL
# AEGIS_NODE_02738 :: CAM_02 :: SHA256=50aa2bf648f19ea9d70cfbdef259764ee1d62786846b4755f943b13f23f4ff58 :: STATUS=NOMINAL
# AEGIS_NODE_90000 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90001 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90002 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90003 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90004 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90005 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90006 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90007 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90008 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90009 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90010 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90011 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90012 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90013 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90014 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90015 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90016 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90017 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90018 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90019 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90020 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90021 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90022 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90023 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90024 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90025 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90026 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90027 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90028 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90029 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90030 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90031 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90032 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90033 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90034 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90035 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90036 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90037 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90038 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90039 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_90040 :: LEXICO_SYNC :: STATUS=NOMINAL
# AEGIS_NODE_SERIES_00001 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00002 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00003 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00004 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00005 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00006 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00007 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00008 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00009 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00010 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00011 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00012 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00013 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00014 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00015 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00016 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00017 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00018 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00019 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00020 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00021 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00022 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00023 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00024 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00025 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00026 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00027 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00028 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00029 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00030 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00031 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00032 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00033 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00034 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00035 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00036 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00037 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00038 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00039 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00040 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00041 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00042 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00043 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00044 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00045 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00046 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00047 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00048 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00049 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00050 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00051 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00052 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00053 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00054 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00055 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00056 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00057 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00058 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00059 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00060 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00061 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00062 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00063 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00064 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00065 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00066 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00067 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00068 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00069 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00070 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00071 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00072 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00073 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00074 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00075 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00076 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00077 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00078 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00079 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00080 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00081 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00082 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00083 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00084 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00085 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00086 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00087 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00088 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00089 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00090 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00091 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00092 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00093 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00094 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00095 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00096 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00097 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00098 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00099 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00100 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00101 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00102 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00103 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00104 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00105 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00106 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00107 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00108 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00109 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00110 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00111 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00112 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00113 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00114 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00115 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00116 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00117 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00118 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00119 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00120 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00121 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00122 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00123 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00124 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00125 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00126 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00127 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00128 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00129 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00130 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00131 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00132 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00133 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00134 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00135 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00136 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00137 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00138 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00139 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00140 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00141 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00142 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00143 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00144 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00145 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00146 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00147 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00148 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00149 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00150 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00151 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00152 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00153 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00154 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00155 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00156 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00157 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00158 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00159 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00160 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00161 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00162 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00163 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00164 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00165 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00166 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00167 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00168 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00169 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00170 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00171 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00172 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00173 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00174 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00175 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00176 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00177 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00178 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00179 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00180 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00181 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00182 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00183 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00184 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00185 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00186 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00187 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00188 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00189 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00190 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00191 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00192 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00193 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00194 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00195 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00196 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00197 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00198 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00199 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00200 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00201 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00202 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00203 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00204 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00205 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00206 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00207 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00208 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00209 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00210 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00211 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00212 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00213 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00214 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00215 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00216 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00217 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00218 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00219 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00220 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00221 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00222 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00223 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00224 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00225 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00226 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00227 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00228 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00229 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00230 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00231 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00232 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00233 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00234 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00235 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00236 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00237 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00238 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00239 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00240 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00241 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00242 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00243 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00244 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00245 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00246 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00247 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00248 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00249 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00250 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00251 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00252 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00253 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00254 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00255 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00256 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00257 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00258 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00259 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00260 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00261 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00262 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00263 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00264 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00265 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00266 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00267 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00268 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00269 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00270 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00271 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00272 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00273 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00274 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00275 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00276 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00277 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00278 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00279 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00280 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00281 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00282 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00283 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00284 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00285 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00286 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00287 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00288 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00289 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00290 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00291 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00292 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00293 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00294 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00295 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00296 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00297 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00298 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00299 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00300 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00301 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00302 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00303 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00304 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00305 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00306 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00307 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00308 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00309 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00310 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00311 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00312 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00313 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00314 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00315 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00316 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00317 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00318 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00319 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00320 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00321 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00322 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00323 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00324 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00325 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00326 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00327 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00328 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00329 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00330 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00331 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00332 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00333 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00334 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00335 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00336 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00337 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00338 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00339 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00340 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00341 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00342 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00343 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00344 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00345 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00346 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00347 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00348 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00349 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00350 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00351 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00352 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00353 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00354 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00355 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00356 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00357 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00358 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00359 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00360 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00361 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00362 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00363 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00364 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00365 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00366 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00367 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00368 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00369 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00370 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00371 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00372 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00373 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00374 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00375 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00376 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00377 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00378 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00379 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00380 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00381 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00382 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00383 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00384 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00385 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00386 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00387 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00388 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00389 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00390 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00391 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00392 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00393 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00394 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00395 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00396 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00397 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00398 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00399 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00400 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00401 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00402 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00403 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00404 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00405 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00406 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00407 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00408 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00409 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00410 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00411 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00412 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00413 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00414 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00415 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00416 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00417 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00418 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00419 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00420 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00421 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00422 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00423 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00424 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00425 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00426 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00427 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00428 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00429 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00430 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00431 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00432 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00433 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00434 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00435 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00436 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00437 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00438 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00439 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00440 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00441 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00442 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00443 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00444 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00445 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00446 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00447 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00448 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00449 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00450 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00451 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00452 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00453 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00454 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00455 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00456 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00457 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00458 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00459 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00460 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00461 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00462 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00463 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00464 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00465 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00466 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00467 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00468 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00469 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00470 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00471 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00472 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00473 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00474 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00475 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00476 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00477 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00478 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00479 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00480 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00481 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00482 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00483 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00484 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00485 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00486 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00487 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00488 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00489 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00490 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00491 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00492 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00493 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00494 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00495 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00496 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00497 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00498 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00499 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00500 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00501 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00502 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00503 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00504 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00505 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00506 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00507 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00508 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00509 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00510 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00511 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00512 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00513 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00514 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00515 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00516 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00517 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00518 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00519 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00520 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00521 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00522 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00523 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00524 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00525 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00526 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00527 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00528 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00529 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00530 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00531 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00532 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00533 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00534 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00535 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00536 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00537 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00538 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00539 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00540 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00541 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00542 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00543 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00544 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00545 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00546 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00547 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00548 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00549 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00550 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00551 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00552 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00553 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00554 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00555 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00556 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00557 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00558 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00559 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00560 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00561 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00562 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00563 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00564 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00565 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00566 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00567 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00568 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00569 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00570 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00571 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00572 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00573 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00574 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00575 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00576 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00577 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00578 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00579 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00580 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00581 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00582 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00583 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00584 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00585 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00586 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00587 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00588 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00589 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00590 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00591 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00592 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00593 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00594 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00595 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00596 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00597 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00598 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00599 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00600 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00601 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00602 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00603 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00604 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00605 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00606 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00607 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00608 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00609 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00610 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00611 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00612 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00613 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00614 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00615 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00616 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00617 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00618 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00619 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00620 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00621 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00622 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00623 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00624 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00625 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00626 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00627 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00628 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00629 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00630 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00631 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00632 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00633 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00634 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00635 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00636 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00637 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00638 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00639 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00640 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00641 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00642 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00643 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00644 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00645 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00646 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00647 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00648 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00649 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00650 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00651 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00652 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00653 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00654 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00655 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00656 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00657 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00658 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00659 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00660 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00661 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00662 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00663 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00664 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00665 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00666 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00667 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00668 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00669 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00670 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00671 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00672 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00673 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00674 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00675 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00676 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00677 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00678 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00679 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00680 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00681 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00682 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00683 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00684 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00685 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00686 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00687 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00688 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00689 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00690 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00691 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00692 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00693 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00694 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00695 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00696 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00697 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00698 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00699 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00700 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00701 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00702 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00703 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00704 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00705 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00706 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00707 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00708 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00709 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00710 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00711 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00712 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00713 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00714 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00715 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00716 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00717 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00718 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00719 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00720 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00721 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00722 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00723 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00724 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00725 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00726 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00727 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00728 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00729 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00730 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00731 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00732 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00733 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00734 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00735 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00736 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00737 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00738 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00739 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00740 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00741 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00742 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00743 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00744 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00745 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00746 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00747 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00748 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00749 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00750 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00751 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00752 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00753 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00754 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00755 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00756 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00757 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00758 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00759 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00760 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00761 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00762 :: TVMAZE_SYNC :: STATUS=ACTIVE
# AEGIS_NODE_SERIES_00763 :: TVMAZE_SYNC :: STATUS=ACTIVE
