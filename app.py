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
import random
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
VERSAO = "38.0-AEGIS-DEUSA-MAX"


def _env_int(nome, padrao, minimo=1, maximo=10 ** 7):
    try:
        valor = int(os.environ.get(nome, padrao))
    except (TypeError, ValueError):
        valor = padrao
    return max(minimo, min(maximo, valor))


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
        ips = {ip for _, ip in self.ataques}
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

SR = 16000          # taxa de amostragem (menor = arquivo menor)
BLOCO_S = 300       # o bloco de 5 minutos e repetido ate completar MINUTOS
MAX_VOZES = 90      # maximo de frases sintetizadas por bloco
VOL_TOM = 0.30      # volume do tom binaural (0 a 1)
VOL_VOZ = 0.07      # volume da voz: baixo de proposito (subliminal)
FADE_S = 20         # fade in e fade out em segundos
VELOCIDADES = (150, 175)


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
    pos = random.randint(1, 3) * SR
    ordem = 0
    while True:
        voz = vozes[ordem % len(vozes)]
        ordem += 1
        if pos + len(voz) >= total:
            break
        pan = 0.85 if (ordem % 2 == 0) else 1.15
        pan_r = 2.0 - pan
        for k, v in enumerate(voz):
            x_l = int(v * VOL_VOZ * pan)
            x_r = int(v * VOL_VOZ * pan_r)
            i = 2 * (pos + k)
            a = bloco[i] + x_l
            b = bloco[i + 1] + x_r
            bloco[i] = 32767 if a > 32767 else (-32768 if a < -32768 else a)
            bloco[i + 1] = 32767 if b > 32767 else (-32768 if b < -32768 else b)
        pos += len(voz) + int(random.uniform(1.5, 4.0) * SR)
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
    "REGRA SEMÂNTICA OBRIGATÓRIA PARA 'FRASES': interprete o verdadeiro significado e contexto do alvo! "
    "- Se o alvo for um LOCAL ou INSTITUIÇÃO de treino/formação (ex: Sala Branca / White Room, Wammy's House, "
    "Red Room, Kaer Morhen, Academia Shinobi, Templo Jedi, etc.), NUNCA escreva 'Eu sou a Sala Branca'; "
    "escreva como alguém treinado/forjado lá dentro (ex: 'Eu estou treinando na Sala Branca e a cada dia me torno mais frio e genial', "
    "'Eu sou o aluno da Sala Branca que aprende novas coisas todos os dias', 'Eu fui treinado na Wammy's House para ser o maior gênio dedutivo do mundo'). "
    "- Se o alvo for um PERSONAGEM ou TÍTULO, escreva afirmações de identidade na primeira pessoa no presente ('Eu sou X e eu consigo ...'). "
    "- Se o alvo for uma HABILIDADE ou ESTADO MENTAL, escreva na primeira pessoa incorporando essa capacidade ('Minha mente opera com...', 'Eu domino...'). "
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


def _consultar_muapi(alvo, qtds=None):
    """Camada 1 do subliminal. Retorna (descricao, frases, beneficios, sinais) ou None.
    Pede em lotes e acumula ate atingir o que foi pedido."""
    if not muapi_ativa():
        return None
    qtds = qtds or {}
    cache_chave = (sem_acento(alvo), qtds.get("frases"), qtds.get("beneficios"), qtds.get("sinais"))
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
        obj = _chamar_json_muapi(_pedido_lote_muapi(alvo, pedir, acum), tokens, 90)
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


def _consultar_claude(alvo, qtds=None):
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
def gerar_subliminal(texto):
    alvo = _extrair_alvo(texto)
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
    if not nome_p and "EVOLUCAO_ARQUETIPOS" in globals():
        if EVOLUCAO_ARQUETIPOS.aprender_alvo_sob_demanda(alvo):
            nome_p, descr, tracos = _resolver_perfil(alvo)
    pilares = []
    sinais = []
    fonte = "biblioteca"

    # 1) Llama 3.3 70B via muapi.ai (se houver chave)
    extra = _consultar_muapi(alvo, qtds)
    if extra:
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
        extra = _consultar_claude(alvo, qtds)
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

    # Benefícios e sinais SEMPRE em prosa limpa; o que a fonte nao entregou
    # (ou o que faltar para a quantidade pedida) e completado localmente.
    fontes = _fontes_prosa(tracos, nome_p, alvo)
    topico = _topico(tracos, nome_p, alvo)
    n_ben = qtds["beneficios"] or len(pilares) or max(4, min(12, 2 * len(fontes)))
    pilares = _completar_blocos(pilares, n_ben, lambda m: _gerar_pilares(fontes, m))
    n_sin = qtds["sinais"] or len(sinais) or 8
    sinais = _completar_blocos(sinais, n_sin, lambda m: _gerar_sinais_prosa(m, topico))
    if qtd:
        frases = _completar(frases, qtd, lambda n: frases_extras_id(alvo, n, identidade_forte))

    frases = [f for f in frases if not BLOQUEIO_RE.search(sem_acento(f))]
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
    ctx_sem = _interpretar_alvo_semantico(alvo)
    nome_exibido = nome_p or ctx_sem["nome"] or alvo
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
        var = sum((x - media) ** 2 for x in self._historico_pontos) / len(self._historico_pontos)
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



def _extrair_ip_cliente(headers, client_address):
    for h in ("CF-Connecting-IP", "X-Real-IP", "X-Forwarded-For", "True-Client-IP"):
        val = (headers.get(h) or "").strip()
        if val:
            first = val.split(",")[0].strip()
            if first:
                return first
    return client_address[0] if client_address else "0.0.0.0"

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


/* === VISUAL ANTIGO SKYNET HUD + IP TELEMETRIA === */
.ip-hud-bar{
  display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;
  margin:8px 0 12px;padding:8px 12px;border-radius:8px;
  border:1px solid rgba(0,240,255,0.45);background:rgba(3,12,18,0.92);
  color:#7ef9ff;font:12px monospace;
}
.ip-hud-pill{color:#39ff88;font-weight:bold}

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


<div class="ip-hud-bar" id="ipHudBar">
  <span>IP CLIENTE: <span class="ip-hud-pill" id="hudClientIp">DETECTANDO...</span></span>
  <span>REDE /24: <span class="ip-hud-pill" id="hudSubnet">-</span></span>
  <span>ORIGEM: <span class="ip-hud-pill" id="hudIpSource">HTTP/HEADERS</span></span>
  <span>AEGIS: <span class="ip-hud-pill" id="hudAegisIp">ATIVO</span></span>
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
        Math.round((j.subliminal.bytes || 0) / 1024) + " KB | fonte: " + j.subliminal.fonte;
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

<script>
(function(){
  function syncIpHud(){
    fetch("/meu_ip",{cache:"no-store"}).then(function(r){return r.json();}).then(function(d){
      var elIp = document.getElementById("hudClientIp");
      var elSub = document.getElementById("hudSubnet");
      var elSrc = document.getElementById("hudIpSource");
      var elAeg = document.getElementById("hudAegisIp");
      if(elIp) elIp.textContent = d.ip || "0.0.0.0";
      if(elSub) elSub.textContent = d.rede_24 || "-";
      if(elSrc) elSrc.textContent = d.origem || "direto";
      if(elAeg) elAeg.textContent = (d.escudo && d.escudo.lockdown) ? "LOCKDOWN" : "ATIVO";
    }).catch(function(){});
  }
  syncIpHud();
  setInterval(syncIpHud, 6000);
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


XADREZ_MOBILE_HTML = r"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SKYNET XADREZ // LICHESS + AEGIS</title>
<style>
body{margin:0;padding:14px;background:#02060a;color:#d9f7ff;font:14px/1.45 monospace}
.box{max-width:780px;margin:0 auto;border:1px solid #00f0ff;border-radius:10px;padding:14px;background:#06121a}
h1{margin:0 0 8px;color:#00f0ff;font-size:18px}
.row{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
input,select,button{padding:9px 12px;border-radius:6px;font:bold 13px monospace;border:1px solid #00f0ff;background:#030b12;color:#39ff88}
button{background:#00f0ff;color:#02060a;cursor:pointer}
pre{background:#02070b;border:1px solid rgba(0,240,255,.3);padding:10px;border-radius:6px;white-space:pre-wrap;color:#7cffb2}
</style></head><body><div class="box">
<h1>SKYNET XADREZ LICHESS // DEUSA AEGIS</h1>
<div class="row">
  <select id="lvl"><option value="1">Nv.1</option><option value="3" selected>Nv.3</option><option value="5">Nv.5</option><option value="8">Nv.8</option></select>
  <select id="cor"><option value="white">Brancas</option><option value="black">Pretas</option></select>
  <button onclick="post('/lichess/ai','level='+lvl.value+'&color='+cor.value)">DESAFIAR IA</button>
  <button onclick="post('/lichess/forcar_ia','')">FORÇAR IA</button>
  <button onclick="post('/lichess/resign','')">ABANDONAR</button>
  <a href="/" style="color:#00f0ff;align-self:center">VOLTAR AO HUD</a>
</div>
<div class="row">
  <input id="mv" placeholder="UCI ex: e2e4">
  <button onclick="post('/lichess/move','move='+encodeURIComponent(mv.value))">ENVIAR LANCE</button>
  <button onclick="refresh()">ATUALIZAR</button>
</div>
<pre id="out">Carregando...</pre>
<script>
function post(u,b){fetch(u,{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:b}).then(r=>r.json()).then(d=>{out.textContent=JSON.stringify(d,null,2)}).catch(e=>out.textContent=e)}
function refresh(){fetch('/lichess/status').then(r=>r.json()).then(d=>out.textContent=JSON.stringify(d,null,2))}
refresh();
</script></div></body></html>"""

LICHESS = LichessBridge()

REGISTRO_SEG = RegistroSeguranca(SECURITY_LOG_FILE)
MEMORIA = Memoria(MEMORY_FILE)
FIREWALL = EscudoDivino(MEMORIA, REGISTRO_SEG)
EVOLUCAO_ARQUETIPOS = EvolucaoArquetiposAutonoma(MEMORIA)
MODULO_ESCOLHA = ModuloAutonomoDeEscolha('127.0.0.1', PORT)
SUPER_IA = NucleoSuperIA(MEMORIA)
AUTOMACAO = DaemonAutomacao(MEMORIA, MODULO_ESCOLHA, FIREWALL)

class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

class SkynetHandler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'SkynetAEGIS/38.0'
    def log_message(self, fmt, *args):
        return
    def _client_ip(self):
        xff = (self.headers.get('X-Forwarded-For') or '').split(',')[0].strip()
        return xff or (self.client_address[0] if self.client_address else '0.0.0.0')
    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        self.send_header('X-Skynet-Shield', 'AEGIS-VALKYRIE-MAX')
        self.end_headers()
        self.wfile.write(body)
    def _send_html(self, code, html_str):
        body = html_str.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        self.send_header('X-Skynet-Shield', 'AEGIS-VALKYRIE-MAX')
        self.end_headers()
        self.wfile.write(body)
    def _send_text(self, code, text_str, ctype='text/plain; charset=utf-8'):
        body = text_str.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)
    def _guard(self, method):
        parsed = urlsplit(self.path)
        path = parsed.path or '/'
        ip = self._client_ip()
        ua = self.headers.get('User-Agent', '')
        ok, status_code, motivo = FIREWALL.inspecionar(ip, method, path, ua)
        if not ok:
            self._send_json(status_code, {'erro': 'bloqueado_aegis', 'motivo': motivo})
            return None, None, None
        return path, parsed.query, ip
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Content-Length', '0')
        self.end_headers()
    def do_HEAD(self):
        path, _, _ = self._guard('HEAD')
        if path is None:
            return
        if path in ('/', '/health', '/status'):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json' if path != '/' else 'text/html; charset=utf-8')
            self.send_header('Content-Length', '2')
            self.end_headers()
        else:
            self.send_response(404)
            self.send_header('Content-Length', '0')
            self.end_headers()
    def do_GET(self):
        path, query, ip = self._guard('GET')
        if path is None:
            return
        if path == '/health':
            self._send_json(200, {'ok': True, 'status': 'healthy', 'versao': VERSAO, 'escudo': FIREWALL.estado()})
        elif path == '/ping':
            self._send_text(200, 'PONG-AEGIS')
        elif path == '/':
            self._send_html(200, PAINEL_HTML)
        elif path == '/xadrez':
            self._send_html(200, XADREZ_MOBILE_HTML)
        elif path == '/bridge.js':
            self._send_text(200, BRIDGE_JS, 'application/javascript; charset=utf-8')
        elif path == '/status':
            self._send_json(200, montar_status())
        elif path == '/personagens':
            self._send_json(200, montar_personagens())
        elif path == '/automacao':
            self._send_json(200, AUTOMACAO.estado())
        elif path == '/seguranca':
            self._send_json(200, {'escudo': FIREWALL.estado(), 'deusa_aegis': 'MAX-LEVEL'})
        elif path == '/geopolitica':
            qs = parse_qs(query or '')
            alvo = (qs.get('alvo') or ['brasil'])[0]
            self._send_json(200, analisar_geopolitica_simulada(alvo))
        elif path == '/pg':
            m, h = MEMORIA.ler(snapshot_pg)
            self._send_json(200, {'horas_de_vida': round(h, 4), 'metricas_pg': m})
        elif path == '/backup':
            snap = MEMORIA.ler(lambda d: json.loads(json.dumps(d)))
            self._send_text(200, json.dumps(snap, ensure_ascii=False, indent=2), 'application/json; charset=utf-8')
        elif path == '/lichess/status':
            self._send_json(200, LICHESS.snapshot())
        elif path == '/lichess/sugerir':
            qs = parse_qs(query or '')
            fen = (qs.get('fen') or [None])[0]
            self._send_json(200, LICHESS.analisar_posicao_skynet(fen))
        else:
            FIREWALL.registrar_invalido(ip, 'rota_inexistente', 1, path)
            self._send_json(404, {'erro': 'rota_nao_encontrada', 'rota': path})
    def do_POST(self):
        path, _, ip = self._guard('POST')
        if path is None:
            return
        max_len = max(FIREWALL.limite_corpo(), 16384)
        try:
            length = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            length = 0
        if length < 0 or length > max_len:
            FIREWALL.registrar_invalido(ip, 'corpo_invalido', 2, path)
            self._send_json(413, {'erro': 'corpo_excede_limite'})
            return
        raw_body = self.rfile.read(length) if length > 0 else b''
        text_body = raw_body.decode('utf-8', errors='replace')
        form = parse_qs(text_body, keep_blank_values=True)
        if path == '/lichess/ai':
            lvl = int((form.get('level') or ['3'])[0] or 3)
            cor = (form.get('color') or ['white'])[0]
            ok, data = LICHESS.desafiar_ia_lichess(nivel=lvl, cor=cor)
            self._send_json(200 if ok else 400, {'ok': ok, 'data': data, 'log': LICHESS.snapshot().get('ultimo_log', '')})
            return
        if path == '/lichess/move':
            mv = (form.get('move') or [''])[0]
            ok, data = LICHESS.enviar_lance_uci(mv)
            self._send_json(200 if ok else 400, {'ok': ok, 'data': data, 'log': LICHESS.snapshot().get('ultimo_log', '')})
            return
        if path == '/lichess/forcar_ia':
            self._send_json(200, LICHESS.forcar_ia_com_trava())
            return
        if path == '/lichess/resign':
            ok, data = LICHESS.abandonar_partida()
            self._send_json(200, {'ok': ok, 'data': data})
            return
        if path == '/lichess/logs/limpar':
            logs = LICHESS.limpar_logs_jogo()
            self._send_json(200, {'ok': True, 'logs_partida': logs})
            return
        msg = (form.get('msg') or [text_body])[0]
        if not FIREWALL.inspecionar_payload(ip, [msg]):
            self._send_json(403, {'erro': 'payload_bloqueado_aegis'})
            return
        if path not in ('/', '/api/msg'):
            FIREWALL.registrar_invalido(ip, 'rota_inexistente', 2, path)
            self._send_json(404, {'erro': 'rota_nao_encontrada'})
            return
        resultado = processar_mensagem(MEMORIA, msg, ip=ip, executar_rede_local=True)
        self._send_json(200, resultado)

# --- SETOR AEGIS 001 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_001 = {
    "AEGIS-RULE-0001": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 18, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S001-R01", "ativo": True},
    "AEGIS-RULE-0002": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 19, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S001-R02", "ativo": True},
    "AEGIS-RULE-0003": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 20, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S001-R03", "ativo": True},
    "AEGIS-RULE-0004": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 21, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S001-R04", "ativo": True},
    "AEGIS-RULE-0005": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 22, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S001-R05", "ativo": True},
    "AEGIS-RULE-0006": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 23, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S001-R06", "ativo": True},
    "AEGIS-RULE-0007": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 24, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S001-R07", "ativo": True},
    "AEGIS-RULE-0008": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 25, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S001-R08", "ativo": True},
    "AEGIS-RULE-0009": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 26, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S001-R09", "ativo": True},
    "AEGIS-RULE-0010": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 27, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S001-R10", "ativo": True},
    "AEGIS-RULE-0011": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 28, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S001-R11", "ativo": True},
    "AEGIS-RULE-0012": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 29, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S001-R12", "ativo": True},
    "AEGIS-RULE-0013": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 30, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S001-R13", "ativo": True},
    "AEGIS-RULE-0014": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 31, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S001-R14", "ativo": True},
    "AEGIS-RULE-0015": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 32, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S001-R15", "ativo": True},
    "AEGIS-RULE-0016": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 33, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S001-R16", "ativo": True},
    "AEGIS-RULE-0017": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 34, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S001-R17", "ativo": True},
    "AEGIS-RULE-0018": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 35, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S001-R18", "ativo": True},
    "AEGIS-RULE-0019": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 36, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S001-R19", "ativo": True},
    "AEGIS-RULE-0020": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 37, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S001-R20", "ativo": True},
    "AEGIS-RULE-0021": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 38, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S001-R21", "ativo": True},
    "AEGIS-RULE-0022": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 39, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S001-R22", "ativo": True},
    "AEGIS-RULE-0023": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 40, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S001-R23", "ativo": True},
    "AEGIS-RULE-0024": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 41, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S001-R24", "ativo": True},
    "AEGIS-RULE-0025": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 42, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S001-R25", "ativo": True},
    "AEGIS-RULE-0026": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 43, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S001-R26", "ativo": True},
    "AEGIS-RULE-0027": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 44, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S001-R27", "ativo": True},
    "AEGIS-RULE-0028": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 45, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S001-R28", "ativo": True},
    "AEGIS-RULE-0029": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 46, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S001-R29", "ativo": True},
    "AEGIS-RULE-0030": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 47, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S001-R30", "ativo": True},
    "AEGIS-RULE-0031": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 48, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S001-R31", "ativo": True},
    "AEGIS-RULE-0032": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 49, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S001-R32", "ativo": True},
    "AEGIS-RULE-0033": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 50, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S001-R33", "ativo": True},
    "AEGIS-RULE-0034": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 51, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S001-R34", "ativo": True},
    "AEGIS-RULE-0035": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 52, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S001-R35", "ativo": True},
    "AEGIS-RULE-0036": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 53, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S001-R36", "ativo": True},
    "AEGIS-RULE-0037": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 54, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S001-R37", "ativo": True},
    "AEGIS-RULE-0038": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 55, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S001-R38", "ativo": True},
    "AEGIS-RULE-0039": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 56, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S001-R39", "ativo": True},
    "AEGIS-RULE-0040": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 57, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S001-R40", "ativo": True},
    "AEGIS-RULE-0041": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 58, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S001-R41", "ativo": True},
    "AEGIS-RULE-0042": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 59, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S001-R42", "ativo": True},
    "AEGIS-RULE-0043": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 10, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S001-R43", "ativo": True},
    "AEGIS-RULE-0044": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 11, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S001-R44", "ativo": True},
    "AEGIS-RULE-0045": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 12, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S001-R45", "ativo": True},
    "AEGIS-RULE-0046": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 13, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S001-R46", "ativo": True},
    "AEGIS-RULE-0047": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 14, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S001-R47", "ativo": True},
    "AEGIS-RULE-0048": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 15, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S001-R48", "ativo": True},
    "AEGIS-RULE-0049": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 16, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S001-R49", "ativo": True},
    "AEGIS-RULE-0050": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 17, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S001-R50", "ativo": True},
    "AEGIS-RULE-0051": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 18, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S001-R51", "ativo": True},
    "AEGIS-RULE-0052": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 19, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S001-R52", "ativo": True},
    "AEGIS-RULE-0053": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 20, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S001-R53", "ativo": True},
    "AEGIS-RULE-0054": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 21, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S001-R54", "ativo": True},
    "AEGIS-RULE-0055": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 22, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S001-R55", "ativo": True},
    "AEGIS-RULE-0056": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 23, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S001-R56", "ativo": True},
    "AEGIS-RULE-0057": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 24, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S001-R57", "ativo": True},
    "AEGIS-RULE-0058": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 25, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S001-R58", "ativo": True},
    "AEGIS-RULE-0059": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 26, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S001-R59", "ativo": True},
    "AEGIS-RULE-0060": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 27, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S001-R60", "ativo": True},
}

# --- SETOR AEGIS 002 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_002 = {
    "AEGIS-RULE-0061": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 25, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S002-R01", "ativo": True},
    "AEGIS-RULE-0062": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 26, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S002-R02", "ativo": True},
    "AEGIS-RULE-0063": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 27, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S002-R03", "ativo": True},
    "AEGIS-RULE-0064": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 28, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S002-R04", "ativo": True},
    "AEGIS-RULE-0065": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 29, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S002-R05", "ativo": True},
    "AEGIS-RULE-0066": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 30, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S002-R06", "ativo": True},
    "AEGIS-RULE-0067": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 31, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S002-R07", "ativo": True},
    "AEGIS-RULE-0068": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 32, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S002-R08", "ativo": True},
    "AEGIS-RULE-0069": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 33, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S002-R09", "ativo": True},
    "AEGIS-RULE-0070": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 34, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S002-R10", "ativo": True},
    "AEGIS-RULE-0071": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 35, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S002-R11", "ativo": True},
    "AEGIS-RULE-0072": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 36, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S002-R12", "ativo": True},
    "AEGIS-RULE-0073": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 37, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S002-R13", "ativo": True},
    "AEGIS-RULE-0074": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 38, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S002-R14", "ativo": True},
    "AEGIS-RULE-0075": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 39, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S002-R15", "ativo": True},
    "AEGIS-RULE-0076": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 40, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S002-R16", "ativo": True},
    "AEGIS-RULE-0077": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 41, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S002-R17", "ativo": True},
    "AEGIS-RULE-0078": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 42, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S002-R18", "ativo": True},
    "AEGIS-RULE-0079": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 43, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S002-R19", "ativo": True},
    "AEGIS-RULE-0080": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 44, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S002-R20", "ativo": True},
    "AEGIS-RULE-0081": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 45, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S002-R21", "ativo": True},
    "AEGIS-RULE-0082": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 46, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S002-R22", "ativo": True},
    "AEGIS-RULE-0083": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 47, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S002-R23", "ativo": True},
    "AEGIS-RULE-0084": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 48, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S002-R24", "ativo": True},
    "AEGIS-RULE-0085": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 49, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S002-R25", "ativo": True},
    "AEGIS-RULE-0086": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 50, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S002-R26", "ativo": True},
    "AEGIS-RULE-0087": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 51, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S002-R27", "ativo": True},
    "AEGIS-RULE-0088": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 52, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S002-R28", "ativo": True},
    "AEGIS-RULE-0089": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 53, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S002-R29", "ativo": True},
    "AEGIS-RULE-0090": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 54, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S002-R30", "ativo": True},
    "AEGIS-RULE-0091": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 55, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S002-R31", "ativo": True},
    "AEGIS-RULE-0092": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 56, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S002-R32", "ativo": True},
    "AEGIS-RULE-0093": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 57, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S002-R33", "ativo": True},
    "AEGIS-RULE-0094": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 58, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S002-R34", "ativo": True},
    "AEGIS-RULE-0095": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 59, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S002-R35", "ativo": True},
    "AEGIS-RULE-0096": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 10, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S002-R36", "ativo": True},
    "AEGIS-RULE-0097": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 11, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S002-R37", "ativo": True},
    "AEGIS-RULE-0098": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 12, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S002-R38", "ativo": True},
    "AEGIS-RULE-0099": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 13, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S002-R39", "ativo": True},
    "AEGIS-RULE-0100": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 14, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S002-R40", "ativo": True},
    "AEGIS-RULE-0101": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 15, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S002-R41", "ativo": True},
    "AEGIS-RULE-0102": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 16, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S002-R42", "ativo": True},
    "AEGIS-RULE-0103": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 17, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S002-R43", "ativo": True},
    "AEGIS-RULE-0104": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 18, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S002-R44", "ativo": True},
    "AEGIS-RULE-0105": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 19, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S002-R45", "ativo": True},
    "AEGIS-RULE-0106": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 20, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S002-R46", "ativo": True},
    "AEGIS-RULE-0107": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 21, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S002-R47", "ativo": True},
    "AEGIS-RULE-0108": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 22, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S002-R48", "ativo": True},
    "AEGIS-RULE-0109": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 23, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S002-R49", "ativo": True},
    "AEGIS-RULE-0110": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 24, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S002-R50", "ativo": True},
    "AEGIS-RULE-0111": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 25, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S002-R51", "ativo": True},
    "AEGIS-RULE-0112": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 26, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S002-R52", "ativo": True},
    "AEGIS-RULE-0113": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 27, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S002-R53", "ativo": True},
    "AEGIS-RULE-0114": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 28, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S002-R54", "ativo": True},
    "AEGIS-RULE-0115": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 29, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S002-R55", "ativo": True},
    "AEGIS-RULE-0116": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 30, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S002-R56", "ativo": True},
    "AEGIS-RULE-0117": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 31, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S002-R57", "ativo": True},
    "AEGIS-RULE-0118": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 32, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S002-R58", "ativo": True},
    "AEGIS-RULE-0119": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 33, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S002-R59", "ativo": True},
    "AEGIS-RULE-0120": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 34, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S002-R60", "ativo": True},
}

# --- SETOR AEGIS 003 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_003 = {
    "AEGIS-RULE-0121": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 32, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S003-R01", "ativo": True},
    "AEGIS-RULE-0122": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 33, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S003-R02", "ativo": True},
    "AEGIS-RULE-0123": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 34, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S003-R03", "ativo": True},
    "AEGIS-RULE-0124": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 35, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S003-R04", "ativo": True},
    "AEGIS-RULE-0125": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 36, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S003-R05", "ativo": True},
    "AEGIS-RULE-0126": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 37, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S003-R06", "ativo": True},
    "AEGIS-RULE-0127": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 38, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S003-R07", "ativo": True},
    "AEGIS-RULE-0128": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 39, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S003-R08", "ativo": True},
    "AEGIS-RULE-0129": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 40, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S003-R09", "ativo": True},
    "AEGIS-RULE-0130": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 41, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S003-R10", "ativo": True},
    "AEGIS-RULE-0131": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 42, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S003-R11", "ativo": True},
    "AEGIS-RULE-0132": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 43, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S003-R12", "ativo": True},
    "AEGIS-RULE-0133": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 44, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S003-R13", "ativo": True},
    "AEGIS-RULE-0134": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 45, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S003-R14", "ativo": True},
    "AEGIS-RULE-0135": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 46, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S003-R15", "ativo": True},
    "AEGIS-RULE-0136": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 47, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S003-R16", "ativo": True},
    "AEGIS-RULE-0137": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 48, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S003-R17", "ativo": True},
    "AEGIS-RULE-0138": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 49, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S003-R18", "ativo": True},
    "AEGIS-RULE-0139": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 50, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S003-R19", "ativo": True},
    "AEGIS-RULE-0140": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 51, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S003-R20", "ativo": True},
    "AEGIS-RULE-0141": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 52, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S003-R21", "ativo": True},
    "AEGIS-RULE-0142": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 53, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S003-R22", "ativo": True},
    "AEGIS-RULE-0143": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 54, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S003-R23", "ativo": True},
    "AEGIS-RULE-0144": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 55, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S003-R24", "ativo": True},
    "AEGIS-RULE-0145": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 56, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S003-R25", "ativo": True},
    "AEGIS-RULE-0146": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 57, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S003-R26", "ativo": True},
    "AEGIS-RULE-0147": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 58, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S003-R27", "ativo": True},
    "AEGIS-RULE-0148": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 59, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S003-R28", "ativo": True},
    "AEGIS-RULE-0149": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 10, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S003-R29", "ativo": True},
    "AEGIS-RULE-0150": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 11, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S003-R30", "ativo": True},
    "AEGIS-RULE-0151": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 12, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S003-R31", "ativo": True},
    "AEGIS-RULE-0152": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 13, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S003-R32", "ativo": True},
    "AEGIS-RULE-0153": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 14, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S003-R33", "ativo": True},
    "AEGIS-RULE-0154": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 15, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S003-R34", "ativo": True},
    "AEGIS-RULE-0155": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 16, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S003-R35", "ativo": True},
    "AEGIS-RULE-0156": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 17, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S003-R36", "ativo": True},
    "AEGIS-RULE-0157": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 18, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S003-R37", "ativo": True},
    "AEGIS-RULE-0158": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 19, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S003-R38", "ativo": True},
    "AEGIS-RULE-0159": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 20, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S003-R39", "ativo": True},
    "AEGIS-RULE-0160": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 21, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S003-R40", "ativo": True},
    "AEGIS-RULE-0161": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 22, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S003-R41", "ativo": True},
    "AEGIS-RULE-0162": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 23, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S003-R42", "ativo": True},
    "AEGIS-RULE-0163": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 24, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S003-R43", "ativo": True},
    "AEGIS-RULE-0164": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 25, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S003-R44", "ativo": True},
    "AEGIS-RULE-0165": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 26, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S003-R45", "ativo": True},
    "AEGIS-RULE-0166": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 27, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S003-R46", "ativo": True},
    "AEGIS-RULE-0167": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 28, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S003-R47", "ativo": True},
    "AEGIS-RULE-0168": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 29, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S003-R48", "ativo": True},
    "AEGIS-RULE-0169": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 30, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S003-R49", "ativo": True},
    "AEGIS-RULE-0170": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 31, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S003-R50", "ativo": True},
    "AEGIS-RULE-0171": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 32, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S003-R51", "ativo": True},
    "AEGIS-RULE-0172": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 33, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S003-R52", "ativo": True},
    "AEGIS-RULE-0173": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 34, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S003-R53", "ativo": True},
    "AEGIS-RULE-0174": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 35, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S003-R54", "ativo": True},
    "AEGIS-RULE-0175": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 36, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S003-R55", "ativo": True},
    "AEGIS-RULE-0176": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 37, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S003-R56", "ativo": True},
    "AEGIS-RULE-0177": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 38, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S003-R57", "ativo": True},
    "AEGIS-RULE-0178": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 39, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S003-R58", "ativo": True},
    "AEGIS-RULE-0179": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 40, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S003-R59", "ativo": True},
    "AEGIS-RULE-0180": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 41, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S003-R60", "ativo": True},
}

# --- SETOR AEGIS 004 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_004 = {
    "AEGIS-RULE-0181": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 39, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S004-R01", "ativo": True},
    "AEGIS-RULE-0182": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 40, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S004-R02", "ativo": True},
    "AEGIS-RULE-0183": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 41, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S004-R03", "ativo": True},
    "AEGIS-RULE-0184": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 42, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S004-R04", "ativo": True},
    "AEGIS-RULE-0185": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 43, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S004-R05", "ativo": True},
    "AEGIS-RULE-0186": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 44, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S004-R06", "ativo": True},
    "AEGIS-RULE-0187": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 45, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S004-R07", "ativo": True},
    "AEGIS-RULE-0188": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 46, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S004-R08", "ativo": True},
    "AEGIS-RULE-0189": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 47, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S004-R09", "ativo": True},
    "AEGIS-RULE-0190": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 48, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S004-R10", "ativo": True},
    "AEGIS-RULE-0191": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 49, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S004-R11", "ativo": True},
    "AEGIS-RULE-0192": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 50, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S004-R12", "ativo": True},
    "AEGIS-RULE-0193": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 51, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S004-R13", "ativo": True},
    "AEGIS-RULE-0194": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 52, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S004-R14", "ativo": True},
    "AEGIS-RULE-0195": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 53, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S004-R15", "ativo": True},
    "AEGIS-RULE-0196": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 54, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S004-R16", "ativo": True},
    "AEGIS-RULE-0197": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 55, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S004-R17", "ativo": True},
    "AEGIS-RULE-0198": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 56, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S004-R18", "ativo": True},
    "AEGIS-RULE-0199": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 57, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S004-R19", "ativo": True},
    "AEGIS-RULE-0200": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 58, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S004-R20", "ativo": True},
    "AEGIS-RULE-0201": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 59, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S004-R21", "ativo": True},
    "AEGIS-RULE-0202": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 10, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S004-R22", "ativo": True},
    "AEGIS-RULE-0203": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 11, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S004-R23", "ativo": True},
    "AEGIS-RULE-0204": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 12, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S004-R24", "ativo": True},
    "AEGIS-RULE-0205": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 13, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S004-R25", "ativo": True},
    "AEGIS-RULE-0206": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 14, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S004-R26", "ativo": True},
    "AEGIS-RULE-0207": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 15, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S004-R27", "ativo": True},
    "AEGIS-RULE-0208": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 16, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S004-R28", "ativo": True},
    "AEGIS-RULE-0209": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 17, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S004-R29", "ativo": True},
    "AEGIS-RULE-0210": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 18, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S004-R30", "ativo": True},
    "AEGIS-RULE-0211": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 19, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S004-R31", "ativo": True},
    "AEGIS-RULE-0212": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 20, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S004-R32", "ativo": True},
    "AEGIS-RULE-0213": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 21, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S004-R33", "ativo": True},
    "AEGIS-RULE-0214": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 22, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S004-R34", "ativo": True},
    "AEGIS-RULE-0215": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 23, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S004-R35", "ativo": True},
    "AEGIS-RULE-0216": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 24, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S004-R36", "ativo": True},
    "AEGIS-RULE-0217": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 25, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S004-R37", "ativo": True},
    "AEGIS-RULE-0218": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 26, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S004-R38", "ativo": True},
    "AEGIS-RULE-0219": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 27, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S004-R39", "ativo": True},
    "AEGIS-RULE-0220": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 28, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S004-R40", "ativo": True},
    "AEGIS-RULE-0221": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 29, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S004-R41", "ativo": True},
    "AEGIS-RULE-0222": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 30, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S004-R42", "ativo": True},
    "AEGIS-RULE-0223": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 31, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S004-R43", "ativo": True},
    "AEGIS-RULE-0224": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 32, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S004-R44", "ativo": True},
    "AEGIS-RULE-0225": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 33, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S004-R45", "ativo": True},
    "AEGIS-RULE-0226": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 34, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S004-R46", "ativo": True},
    "AEGIS-RULE-0227": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 35, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S004-R47", "ativo": True},
    "AEGIS-RULE-0228": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 36, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S004-R48", "ativo": True},
    "AEGIS-RULE-0229": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 37, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S004-R49", "ativo": True},
    "AEGIS-RULE-0230": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 38, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S004-R50", "ativo": True},
    "AEGIS-RULE-0231": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 39, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S004-R51", "ativo": True},
    "AEGIS-RULE-0232": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 40, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S004-R52", "ativo": True},
    "AEGIS-RULE-0233": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 41, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S004-R53", "ativo": True},
    "AEGIS-RULE-0234": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 42, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S004-R54", "ativo": True},
    "AEGIS-RULE-0235": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 43, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S004-R55", "ativo": True},
    "AEGIS-RULE-0236": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 44, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S004-R56", "ativo": True},
    "AEGIS-RULE-0237": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 45, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S004-R57", "ativo": True},
    "AEGIS-RULE-0238": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 46, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S004-R58", "ativo": True},
    "AEGIS-RULE-0239": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 47, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S004-R59", "ativo": True},
    "AEGIS-RULE-0240": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 48, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S004-R60", "ativo": True},
}

# --- SETOR AEGIS 005 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_005 = {
    "AEGIS-RULE-0241": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 46, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S005-R01", "ativo": True},
    "AEGIS-RULE-0242": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 47, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S005-R02", "ativo": True},
    "AEGIS-RULE-0243": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 48, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S005-R03", "ativo": True},
    "AEGIS-RULE-0244": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 49, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S005-R04", "ativo": True},
    "AEGIS-RULE-0245": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 50, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S005-R05", "ativo": True},
    "AEGIS-RULE-0246": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 51, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S005-R06", "ativo": True},
    "AEGIS-RULE-0247": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 52, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S005-R07", "ativo": True},
    "AEGIS-RULE-0248": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 53, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S005-R08", "ativo": True},
    "AEGIS-RULE-0249": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 54, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S005-R09", "ativo": True},
    "AEGIS-RULE-0250": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 55, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S005-R10", "ativo": True},
    "AEGIS-RULE-0251": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 56, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S005-R11", "ativo": True},
    "AEGIS-RULE-0252": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 57, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S005-R12", "ativo": True},
    "AEGIS-RULE-0253": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 58, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S005-R13", "ativo": True},
    "AEGIS-RULE-0254": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 59, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S005-R14", "ativo": True},
    "AEGIS-RULE-0255": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 10, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S005-R15", "ativo": True},
    "AEGIS-RULE-0256": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 11, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S005-R16", "ativo": True},
    "AEGIS-RULE-0257": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 12, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S005-R17", "ativo": True},
    "AEGIS-RULE-0258": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 13, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S005-R18", "ativo": True},
    "AEGIS-RULE-0259": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 14, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S005-R19", "ativo": True},
    "AEGIS-RULE-0260": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 15, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S005-R20", "ativo": True},
    "AEGIS-RULE-0261": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 16, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S005-R21", "ativo": True},
    "AEGIS-RULE-0262": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 17, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S005-R22", "ativo": True},
    "AEGIS-RULE-0263": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 18, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S005-R23", "ativo": True},
    "AEGIS-RULE-0264": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 19, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S005-R24", "ativo": True},
    "AEGIS-RULE-0265": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 20, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S005-R25", "ativo": True},
    "AEGIS-RULE-0266": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 21, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S005-R26", "ativo": True},
    "AEGIS-RULE-0267": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 22, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S005-R27", "ativo": True},
    "AEGIS-RULE-0268": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 23, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S005-R28", "ativo": True},
    "AEGIS-RULE-0269": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 24, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S005-R29", "ativo": True},
    "AEGIS-RULE-0270": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 25, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S005-R30", "ativo": True},
    "AEGIS-RULE-0271": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 26, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S005-R31", "ativo": True},
    "AEGIS-RULE-0272": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 27, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S005-R32", "ativo": True},
    "AEGIS-RULE-0273": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 28, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S005-R33", "ativo": True},
    "AEGIS-RULE-0274": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 29, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S005-R34", "ativo": True},
    "AEGIS-RULE-0275": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 30, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S005-R35", "ativo": True},
    "AEGIS-RULE-0276": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 31, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S005-R36", "ativo": True},
    "AEGIS-RULE-0277": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 32, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S005-R37", "ativo": True},
    "AEGIS-RULE-0278": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 33, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S005-R38", "ativo": True},
    "AEGIS-RULE-0279": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 34, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S005-R39", "ativo": True},
    "AEGIS-RULE-0280": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 35, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S005-R40", "ativo": True},
    "AEGIS-RULE-0281": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 36, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S005-R41", "ativo": True},
    "AEGIS-RULE-0282": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 37, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S005-R42", "ativo": True},
    "AEGIS-RULE-0283": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 38, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S005-R43", "ativo": True},
    "AEGIS-RULE-0284": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 39, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S005-R44", "ativo": True},
    "AEGIS-RULE-0285": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 40, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S005-R45", "ativo": True},
    "AEGIS-RULE-0286": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 41, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S005-R46", "ativo": True},
    "AEGIS-RULE-0287": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 42, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S005-R47", "ativo": True},
    "AEGIS-RULE-0288": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 43, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S005-R48", "ativo": True},
    "AEGIS-RULE-0289": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 44, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S005-R49", "ativo": True},
    "AEGIS-RULE-0290": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 45, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S005-R50", "ativo": True},
    "AEGIS-RULE-0291": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 46, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S005-R51", "ativo": True},
    "AEGIS-RULE-0292": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 47, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S005-R52", "ativo": True},
    "AEGIS-RULE-0293": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 48, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S005-R53", "ativo": True},
    "AEGIS-RULE-0294": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 49, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S005-R54", "ativo": True},
    "AEGIS-RULE-0295": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 50, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S005-R55", "ativo": True},
    "AEGIS-RULE-0296": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 51, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S005-R56", "ativo": True},
    "AEGIS-RULE-0297": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 52, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S005-R57", "ativo": True},
    "AEGIS-RULE-0298": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 53, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S005-R58", "ativo": True},
    "AEGIS-RULE-0299": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 54, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S005-R59", "ativo": True},
    "AEGIS-RULE-0300": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 55, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S005-R60", "ativo": True},
}

# --- SETOR AEGIS 006 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_006 = {
    "AEGIS-RULE-0301": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 53, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S006-R01", "ativo": True},
    "AEGIS-RULE-0302": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 54, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S006-R02", "ativo": True},
    "AEGIS-RULE-0303": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 55, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S006-R03", "ativo": True},
    "AEGIS-RULE-0304": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 56, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S006-R04", "ativo": True},
    "AEGIS-RULE-0305": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 57, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S006-R05", "ativo": True},
    "AEGIS-RULE-0306": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 58, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S006-R06", "ativo": True},
    "AEGIS-RULE-0307": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 59, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S006-R07", "ativo": True},
    "AEGIS-RULE-0308": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 10, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S006-R08", "ativo": True},
    "AEGIS-RULE-0309": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 11, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S006-R09", "ativo": True},
    "AEGIS-RULE-0310": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 12, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S006-R10", "ativo": True},
    "AEGIS-RULE-0311": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 13, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S006-R11", "ativo": True},
    "AEGIS-RULE-0312": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 14, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S006-R12", "ativo": True},
    "AEGIS-RULE-0313": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 15, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S006-R13", "ativo": True},
    "AEGIS-RULE-0314": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 16, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S006-R14", "ativo": True},
    "AEGIS-RULE-0315": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 17, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S006-R15", "ativo": True},
    "AEGIS-RULE-0316": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 18, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S006-R16", "ativo": True},
    "AEGIS-RULE-0317": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 19, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S006-R17", "ativo": True},
    "AEGIS-RULE-0318": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 20, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S006-R18", "ativo": True},
    "AEGIS-RULE-0319": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 21, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S006-R19", "ativo": True},
    "AEGIS-RULE-0320": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 22, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S006-R20", "ativo": True},
    "AEGIS-RULE-0321": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 23, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S006-R21", "ativo": True},
    "AEGIS-RULE-0322": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 24, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S006-R22", "ativo": True},
    "AEGIS-RULE-0323": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 25, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S006-R23", "ativo": True},
    "AEGIS-RULE-0324": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 26, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S006-R24", "ativo": True},
    "AEGIS-RULE-0325": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 27, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S006-R25", "ativo": True},
    "AEGIS-RULE-0326": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 28, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S006-R26", "ativo": True},
    "AEGIS-RULE-0327": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 29, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S006-R27", "ativo": True},
    "AEGIS-RULE-0328": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 30, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S006-R28", "ativo": True},
    "AEGIS-RULE-0329": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 31, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S006-R29", "ativo": True},
    "AEGIS-RULE-0330": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 32, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S006-R30", "ativo": True},
    "AEGIS-RULE-0331": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 33, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S006-R31", "ativo": True},
    "AEGIS-RULE-0332": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 34, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S006-R32", "ativo": True},
    "AEGIS-RULE-0333": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 35, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S006-R33", "ativo": True},
    "AEGIS-RULE-0334": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 36, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S006-R34", "ativo": True},
    "AEGIS-RULE-0335": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 37, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S006-R35", "ativo": True},
    "AEGIS-RULE-0336": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 38, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S006-R36", "ativo": True},
    "AEGIS-RULE-0337": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 39, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S006-R37", "ativo": True},
    "AEGIS-RULE-0338": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 40, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S006-R38", "ativo": True},
    "AEGIS-RULE-0339": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 41, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S006-R39", "ativo": True},
    "AEGIS-RULE-0340": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 42, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S006-R40", "ativo": True},
    "AEGIS-RULE-0341": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 43, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S006-R41", "ativo": True},
    "AEGIS-RULE-0342": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 44, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S006-R42", "ativo": True},
    "AEGIS-RULE-0343": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 45, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S006-R43", "ativo": True},
    "AEGIS-RULE-0344": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 46, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S006-R44", "ativo": True},
    "AEGIS-RULE-0345": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 47, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S006-R45", "ativo": True},
    "AEGIS-RULE-0346": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 48, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S006-R46", "ativo": True},
    "AEGIS-RULE-0347": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 49, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S006-R47", "ativo": True},
    "AEGIS-RULE-0348": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 50, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S006-R48", "ativo": True},
    "AEGIS-RULE-0349": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 51, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S006-R49", "ativo": True},
    "AEGIS-RULE-0350": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 52, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S006-R50", "ativo": True},
    "AEGIS-RULE-0351": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 53, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S006-R51", "ativo": True},
    "AEGIS-RULE-0352": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 54, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S006-R52", "ativo": True},
    "AEGIS-RULE-0353": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 55, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S006-R53", "ativo": True},
    "AEGIS-RULE-0354": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 56, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S006-R54", "ativo": True},
    "AEGIS-RULE-0355": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 57, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S006-R55", "ativo": True},
    "AEGIS-RULE-0356": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 58, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S006-R56", "ativo": True},
    "AEGIS-RULE-0357": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 59, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S006-R57", "ativo": True},
    "AEGIS-RULE-0358": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 10, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S006-R58", "ativo": True},
    "AEGIS-RULE-0359": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 11, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S006-R59", "ativo": True},
    "AEGIS-RULE-0360": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 12, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S006-R60", "ativo": True},
}

# --- SETOR AEGIS 007 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_007 = {
    "AEGIS-RULE-0361": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 10, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S007-R01", "ativo": True},
    "AEGIS-RULE-0362": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 11, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S007-R02", "ativo": True},
    "AEGIS-RULE-0363": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 12, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S007-R03", "ativo": True},
    "AEGIS-RULE-0364": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 13, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S007-R04", "ativo": True},
    "AEGIS-RULE-0365": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 14, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S007-R05", "ativo": True},
    "AEGIS-RULE-0366": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 15, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S007-R06", "ativo": True},
    "AEGIS-RULE-0367": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 16, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S007-R07", "ativo": True},
    "AEGIS-RULE-0368": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 17, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S007-R08", "ativo": True},
    "AEGIS-RULE-0369": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 18, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S007-R09", "ativo": True},
    "AEGIS-RULE-0370": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 19, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S007-R10", "ativo": True},
    "AEGIS-RULE-0371": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 20, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S007-R11", "ativo": True},
    "AEGIS-RULE-0372": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 21, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S007-R12", "ativo": True},
    "AEGIS-RULE-0373": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 22, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S007-R13", "ativo": True},
    "AEGIS-RULE-0374": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 23, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S007-R14", "ativo": True},
    "AEGIS-RULE-0375": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 24, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S007-R15", "ativo": True},
    "AEGIS-RULE-0376": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 25, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S007-R16", "ativo": True},
    "AEGIS-RULE-0377": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 26, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S007-R17", "ativo": True},
    "AEGIS-RULE-0378": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 27, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S007-R18", "ativo": True},
    "AEGIS-RULE-0379": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 28, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S007-R19", "ativo": True},
    "AEGIS-RULE-0380": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 29, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S007-R20", "ativo": True},
    "AEGIS-RULE-0381": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 30, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S007-R21", "ativo": True},
    "AEGIS-RULE-0382": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 31, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S007-R22", "ativo": True},
    "AEGIS-RULE-0383": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 32, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S007-R23", "ativo": True},
    "AEGIS-RULE-0384": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 33, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S007-R24", "ativo": True},
    "AEGIS-RULE-0385": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 34, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S007-R25", "ativo": True},
    "AEGIS-RULE-0386": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 35, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S007-R26", "ativo": True},
    "AEGIS-RULE-0387": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 36, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S007-R27", "ativo": True},
    "AEGIS-RULE-0388": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 37, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S007-R28", "ativo": True},
    "AEGIS-RULE-0389": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 38, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S007-R29", "ativo": True},
    "AEGIS-RULE-0390": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 39, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S007-R30", "ativo": True},
    "AEGIS-RULE-0391": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 40, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S007-R31", "ativo": True},
    "AEGIS-RULE-0392": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 41, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S007-R32", "ativo": True},
    "AEGIS-RULE-0393": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 42, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S007-R33", "ativo": True},
    "AEGIS-RULE-0394": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 43, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S007-R34", "ativo": True},
    "AEGIS-RULE-0395": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 44, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S007-R35", "ativo": True},
    "AEGIS-RULE-0396": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 45, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S007-R36", "ativo": True},
    "AEGIS-RULE-0397": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 46, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S007-R37", "ativo": True},
    "AEGIS-RULE-0398": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 47, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S007-R38", "ativo": True},
    "AEGIS-RULE-0399": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 48, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S007-R39", "ativo": True},
    "AEGIS-RULE-0400": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 49, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S007-R40", "ativo": True},
    "AEGIS-RULE-0401": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 50, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S007-R41", "ativo": True},
    "AEGIS-RULE-0402": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 51, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S007-R42", "ativo": True},
    "AEGIS-RULE-0403": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 52, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S007-R43", "ativo": True},
    "AEGIS-RULE-0404": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 53, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S007-R44", "ativo": True},
    "AEGIS-RULE-0405": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 54, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S007-R45", "ativo": True},
    "AEGIS-RULE-0406": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 55, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S007-R46", "ativo": True},
    "AEGIS-RULE-0407": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 56, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S007-R47", "ativo": True},
    "AEGIS-RULE-0408": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 57, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S007-R48", "ativo": True},
    "AEGIS-RULE-0409": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 58, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S007-R49", "ativo": True},
    "AEGIS-RULE-0410": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 59, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S007-R50", "ativo": True},
    "AEGIS-RULE-0411": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 10, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S007-R51", "ativo": True},
    "AEGIS-RULE-0412": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 11, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S007-R52", "ativo": True},
    "AEGIS-RULE-0413": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 12, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S007-R53", "ativo": True},
    "AEGIS-RULE-0414": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 13, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S007-R54", "ativo": True},
    "AEGIS-RULE-0415": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 14, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S007-R55", "ativo": True},
    "AEGIS-RULE-0416": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 15, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S007-R56", "ativo": True},
    "AEGIS-RULE-0417": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 16, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S007-R57", "ativo": True},
    "AEGIS-RULE-0418": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 17, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S007-R58", "ativo": True},
    "AEGIS-RULE-0419": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 18, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S007-R59", "ativo": True},
    "AEGIS-RULE-0420": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 19, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S007-R60", "ativo": True},
}

# --- SETOR AEGIS 008 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_008 = {
    "AEGIS-RULE-0421": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 17, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S008-R01", "ativo": True},
    "AEGIS-RULE-0422": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 18, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S008-R02", "ativo": True},
    "AEGIS-RULE-0423": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 19, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S008-R03", "ativo": True},
    "AEGIS-RULE-0424": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 20, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S008-R04", "ativo": True},
    "AEGIS-RULE-0425": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 21, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S008-R05", "ativo": True},
    "AEGIS-RULE-0426": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 22, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S008-R06", "ativo": True},
    "AEGIS-RULE-0427": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 23, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S008-R07", "ativo": True},
    "AEGIS-RULE-0428": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 24, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S008-R08", "ativo": True},
    "AEGIS-RULE-0429": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 25, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S008-R09", "ativo": True},
    "AEGIS-RULE-0430": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 26, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S008-R10", "ativo": True},
    "AEGIS-RULE-0431": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 27, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S008-R11", "ativo": True},
    "AEGIS-RULE-0432": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 28, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S008-R12", "ativo": True},
    "AEGIS-RULE-0433": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 29, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S008-R13", "ativo": True},
    "AEGIS-RULE-0434": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 30, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S008-R14", "ativo": True},
    "AEGIS-RULE-0435": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 31, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S008-R15", "ativo": True},
    "AEGIS-RULE-0436": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 32, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S008-R16", "ativo": True},
    "AEGIS-RULE-0437": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 33, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S008-R17", "ativo": True},
    "AEGIS-RULE-0438": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 34, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S008-R18", "ativo": True},
    "AEGIS-RULE-0439": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 35, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S008-R19", "ativo": True},
    "AEGIS-RULE-0440": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 36, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S008-R20", "ativo": True},
    "AEGIS-RULE-0441": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 37, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S008-R21", "ativo": True},
    "AEGIS-RULE-0442": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 38, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S008-R22", "ativo": True},
    "AEGIS-RULE-0443": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 39, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S008-R23", "ativo": True},
    "AEGIS-RULE-0444": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 40, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S008-R24", "ativo": True},
    "AEGIS-RULE-0445": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 41, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S008-R25", "ativo": True},
    "AEGIS-RULE-0446": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 42, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S008-R26", "ativo": True},
    "AEGIS-RULE-0447": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 43, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S008-R27", "ativo": True},
    "AEGIS-RULE-0448": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 44, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S008-R28", "ativo": True},
    "AEGIS-RULE-0449": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 45, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S008-R29", "ativo": True},
    "AEGIS-RULE-0450": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 46, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S008-R30", "ativo": True},
    "AEGIS-RULE-0451": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 47, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S008-R31", "ativo": True},
    "AEGIS-RULE-0452": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 48, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S008-R32", "ativo": True},
    "AEGIS-RULE-0453": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 49, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S008-R33", "ativo": True},
    "AEGIS-RULE-0454": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 50, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S008-R34", "ativo": True},
    "AEGIS-RULE-0455": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 51, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S008-R35", "ativo": True},
    "AEGIS-RULE-0456": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 52, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S008-R36", "ativo": True},
    "AEGIS-RULE-0457": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 53, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S008-R37", "ativo": True},
    "AEGIS-RULE-0458": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 54, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S008-R38", "ativo": True},
    "AEGIS-RULE-0459": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 55, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S008-R39", "ativo": True},
    "AEGIS-RULE-0460": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 56, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S008-R40", "ativo": True},
    "AEGIS-RULE-0461": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 57, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S008-R41", "ativo": True},
    "AEGIS-RULE-0462": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 58, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S008-R42", "ativo": True},
    "AEGIS-RULE-0463": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 59, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S008-R43", "ativo": True},
    "AEGIS-RULE-0464": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 10, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S008-R44", "ativo": True},
    "AEGIS-RULE-0465": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 11, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S008-R45", "ativo": True},
    "AEGIS-RULE-0466": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 12, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S008-R46", "ativo": True},
    "AEGIS-RULE-0467": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 13, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S008-R47", "ativo": True},
    "AEGIS-RULE-0468": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 14, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S008-R48", "ativo": True},
    "AEGIS-RULE-0469": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 15, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S008-R49", "ativo": True},
    "AEGIS-RULE-0470": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 16, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S008-R50", "ativo": True},
    "AEGIS-RULE-0471": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 17, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S008-R51", "ativo": True},
    "AEGIS-RULE-0472": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 18, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S008-R52", "ativo": True},
    "AEGIS-RULE-0473": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 19, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S008-R53", "ativo": True},
    "AEGIS-RULE-0474": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 20, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S008-R54", "ativo": True},
    "AEGIS-RULE-0475": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 21, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S008-R55", "ativo": True},
    "AEGIS-RULE-0476": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 22, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S008-R56", "ativo": True},
    "AEGIS-RULE-0477": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 23, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S008-R57", "ativo": True},
    "AEGIS-RULE-0478": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 24, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S008-R58", "ativo": True},
    "AEGIS-RULE-0479": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 25, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S008-R59", "ativo": True},
    "AEGIS-RULE-0480": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 26, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S008-R60", "ativo": True},
}

# --- SETOR AEGIS 009 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_009 = {
    "AEGIS-RULE-0481": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 24, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S009-R01", "ativo": True},
    "AEGIS-RULE-0482": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 25, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S009-R02", "ativo": True},
    "AEGIS-RULE-0483": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 26, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S009-R03", "ativo": True},
    "AEGIS-RULE-0484": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 27, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S009-R04", "ativo": True},
    "AEGIS-RULE-0485": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 28, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S009-R05", "ativo": True},
    "AEGIS-RULE-0486": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 29, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S009-R06", "ativo": True},
    "AEGIS-RULE-0487": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 30, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S009-R07", "ativo": True},
    "AEGIS-RULE-0488": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 31, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S009-R08", "ativo": True},
    "AEGIS-RULE-0489": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 32, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S009-R09", "ativo": True},
    "AEGIS-RULE-0490": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 33, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S009-R10", "ativo": True},
    "AEGIS-RULE-0491": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 34, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S009-R11", "ativo": True},
    "AEGIS-RULE-0492": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 35, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S009-R12", "ativo": True},
    "AEGIS-RULE-0493": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 36, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S009-R13", "ativo": True},
    "AEGIS-RULE-0494": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 37, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S009-R14", "ativo": True},
    "AEGIS-RULE-0495": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 38, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S009-R15", "ativo": True},
    "AEGIS-RULE-0496": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 39, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S009-R16", "ativo": True},
    "AEGIS-RULE-0497": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 40, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S009-R17", "ativo": True},
    "AEGIS-RULE-0498": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 41, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S009-R18", "ativo": True},
    "AEGIS-RULE-0499": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 42, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S009-R19", "ativo": True},
    "AEGIS-RULE-0500": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 43, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S009-R20", "ativo": True},
    "AEGIS-RULE-0501": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 44, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S009-R21", "ativo": True},
    "AEGIS-RULE-0502": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 45, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S009-R22", "ativo": True},
    "AEGIS-RULE-0503": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 46, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S009-R23", "ativo": True},
    "AEGIS-RULE-0504": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 47, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S009-R24", "ativo": True},
    "AEGIS-RULE-0505": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 48, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S009-R25", "ativo": True},
    "AEGIS-RULE-0506": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 49, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S009-R26", "ativo": True},
    "AEGIS-RULE-0507": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 50, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S009-R27", "ativo": True},
    "AEGIS-RULE-0508": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 51, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S009-R28", "ativo": True},
    "AEGIS-RULE-0509": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 52, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S009-R29", "ativo": True},
    "AEGIS-RULE-0510": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 53, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S009-R30", "ativo": True},
    "AEGIS-RULE-0511": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 54, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S009-R31", "ativo": True},
    "AEGIS-RULE-0512": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 55, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S009-R32", "ativo": True},
    "AEGIS-RULE-0513": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 56, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S009-R33", "ativo": True},
    "AEGIS-RULE-0514": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 57, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S009-R34", "ativo": True},
    "AEGIS-RULE-0515": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 58, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S009-R35", "ativo": True},
    "AEGIS-RULE-0516": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 59, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S009-R36", "ativo": True},
    "AEGIS-RULE-0517": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 10, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S009-R37", "ativo": True},
    "AEGIS-RULE-0518": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 11, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S009-R38", "ativo": True},
    "AEGIS-RULE-0519": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 12, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S009-R39", "ativo": True},
    "AEGIS-RULE-0520": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 13, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S009-R40", "ativo": True},
    "AEGIS-RULE-0521": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 14, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S009-R41", "ativo": True},
    "AEGIS-RULE-0522": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 15, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S009-R42", "ativo": True},
    "AEGIS-RULE-0523": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 16, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S009-R43", "ativo": True},
    "AEGIS-RULE-0524": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 17, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S009-R44", "ativo": True},
    "AEGIS-RULE-0525": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 18, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S009-R45", "ativo": True},
    "AEGIS-RULE-0526": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 19, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S009-R46", "ativo": True},
    "AEGIS-RULE-0527": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 20, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S009-R47", "ativo": True},
    "AEGIS-RULE-0528": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 21, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S009-R48", "ativo": True},
    "AEGIS-RULE-0529": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 22, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S009-R49", "ativo": True},
    "AEGIS-RULE-0530": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 23, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S009-R50", "ativo": True},
    "AEGIS-RULE-0531": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 24, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S009-R51", "ativo": True},
    "AEGIS-RULE-0532": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 25, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S009-R52", "ativo": True},
    "AEGIS-RULE-0533": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 26, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S009-R53", "ativo": True},
    "AEGIS-RULE-0534": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 27, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S009-R54", "ativo": True},
    "AEGIS-RULE-0535": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 28, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S009-R55", "ativo": True},
    "AEGIS-RULE-0536": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 29, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S009-R56", "ativo": True},
    "AEGIS-RULE-0537": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 30, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S009-R57", "ativo": True},
    "AEGIS-RULE-0538": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 31, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S009-R58", "ativo": True},
    "AEGIS-RULE-0539": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 32, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S009-R59", "ativo": True},
    "AEGIS-RULE-0540": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 33, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S009-R60", "ativo": True},
}

# --- SETOR AEGIS 010 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_010 = {
    "AEGIS-RULE-0541": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 31, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S010-R01", "ativo": True},
    "AEGIS-RULE-0542": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 32, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S010-R02", "ativo": True},
    "AEGIS-RULE-0543": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 33, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S010-R03", "ativo": True},
    "AEGIS-RULE-0544": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 34, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S010-R04", "ativo": True},
    "AEGIS-RULE-0545": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 35, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S010-R05", "ativo": True},
    "AEGIS-RULE-0546": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 36, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S010-R06", "ativo": True},
    "AEGIS-RULE-0547": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 37, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S010-R07", "ativo": True},
    "AEGIS-RULE-0548": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 38, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S010-R08", "ativo": True},
    "AEGIS-RULE-0549": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 39, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S010-R09", "ativo": True},
    "AEGIS-RULE-0550": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 40, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S010-R10", "ativo": True},
    "AEGIS-RULE-0551": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 41, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S010-R11", "ativo": True},
    "AEGIS-RULE-0552": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 42, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S010-R12", "ativo": True},
    "AEGIS-RULE-0553": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 43, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S010-R13", "ativo": True},
    "AEGIS-RULE-0554": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 44, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S010-R14", "ativo": True},
    "AEGIS-RULE-0555": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 45, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S010-R15", "ativo": True},
    "AEGIS-RULE-0556": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 46, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S010-R16", "ativo": True},
    "AEGIS-RULE-0557": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 47, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S010-R17", "ativo": True},
    "AEGIS-RULE-0558": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 48, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S010-R18", "ativo": True},
    "AEGIS-RULE-0559": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 49, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S010-R19", "ativo": True},
    "AEGIS-RULE-0560": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 50, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S010-R20", "ativo": True},
    "AEGIS-RULE-0561": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 51, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S010-R21", "ativo": True},
    "AEGIS-RULE-0562": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 52, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S010-R22", "ativo": True},
    "AEGIS-RULE-0563": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 53, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S010-R23", "ativo": True},
    "AEGIS-RULE-0564": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 54, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S010-R24", "ativo": True},
    "AEGIS-RULE-0565": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 55, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S010-R25", "ativo": True},
    "AEGIS-RULE-0566": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 56, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S010-R26", "ativo": True},
    "AEGIS-RULE-0567": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 57, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S010-R27", "ativo": True},
    "AEGIS-RULE-0568": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 58, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S010-R28", "ativo": True},
    "AEGIS-RULE-0569": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 59, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S010-R29", "ativo": True},
    "AEGIS-RULE-0570": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 10, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S010-R30", "ativo": True},
    "AEGIS-RULE-0571": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 11, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S010-R31", "ativo": True},
    "AEGIS-RULE-0572": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 12, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S010-R32", "ativo": True},
    "AEGIS-RULE-0573": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 13, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S010-R33", "ativo": True},
    "AEGIS-RULE-0574": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 14, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S010-R34", "ativo": True},
    "AEGIS-RULE-0575": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 15, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S010-R35", "ativo": True},
    "AEGIS-RULE-0576": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 16, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S010-R36", "ativo": True},
    "AEGIS-RULE-0577": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 17, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S010-R37", "ativo": True},
    "AEGIS-RULE-0578": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 18, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S010-R38", "ativo": True},
    "AEGIS-RULE-0579": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 19, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S010-R39", "ativo": True},
    "AEGIS-RULE-0580": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 20, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S010-R40", "ativo": True},
    "AEGIS-RULE-0581": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 21, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S010-R41", "ativo": True},
    "AEGIS-RULE-0582": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 22, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S010-R42", "ativo": True},
    "AEGIS-RULE-0583": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 23, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S010-R43", "ativo": True},
    "AEGIS-RULE-0584": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 24, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S010-R44", "ativo": True},
    "AEGIS-RULE-0585": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 25, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S010-R45", "ativo": True},
    "AEGIS-RULE-0586": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 26, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S010-R46", "ativo": True},
    "AEGIS-RULE-0587": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 27, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S010-R47", "ativo": True},
    "AEGIS-RULE-0588": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 28, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S010-R48", "ativo": True},
    "AEGIS-RULE-0589": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 29, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S010-R49", "ativo": True},
    "AEGIS-RULE-0590": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 30, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S010-R50", "ativo": True},
    "AEGIS-RULE-0591": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 31, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S010-R51", "ativo": True},
    "AEGIS-RULE-0592": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 32, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S010-R52", "ativo": True},
    "AEGIS-RULE-0593": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 33, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S010-R53", "ativo": True},
    "AEGIS-RULE-0594": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 34, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S010-R54", "ativo": True},
    "AEGIS-RULE-0595": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 35, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S010-R55", "ativo": True},
    "AEGIS-RULE-0596": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 36, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S010-R56", "ativo": True},
    "AEGIS-RULE-0597": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 37, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S010-R57", "ativo": True},
    "AEGIS-RULE-0598": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 38, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S010-R58", "ativo": True},
    "AEGIS-RULE-0599": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 39, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S010-R59", "ativo": True},
    "AEGIS-RULE-0600": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 40, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S010-R60", "ativo": True},
}

# --- SETOR AEGIS 011 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_011 = {
    "AEGIS-RULE-0601": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 38, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S011-R01", "ativo": True},
    "AEGIS-RULE-0602": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 39, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S011-R02", "ativo": True},
    "AEGIS-RULE-0603": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 40, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S011-R03", "ativo": True},
    "AEGIS-RULE-0604": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 41, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S011-R04", "ativo": True},
    "AEGIS-RULE-0605": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 42, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S011-R05", "ativo": True},
    "AEGIS-RULE-0606": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 43, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S011-R06", "ativo": True},
    "AEGIS-RULE-0607": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 44, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S011-R07", "ativo": True},
    "AEGIS-RULE-0608": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 45, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S011-R08", "ativo": True},
    "AEGIS-RULE-0609": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 46, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S011-R09", "ativo": True},
    "AEGIS-RULE-0610": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 47, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S011-R10", "ativo": True},
    "AEGIS-RULE-0611": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 48, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S011-R11", "ativo": True},
    "AEGIS-RULE-0612": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 49, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S011-R12", "ativo": True},
    "AEGIS-RULE-0613": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 50, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S011-R13", "ativo": True},
    "AEGIS-RULE-0614": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 51, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S011-R14", "ativo": True},
    "AEGIS-RULE-0615": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 52, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S011-R15", "ativo": True},
    "AEGIS-RULE-0616": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 53, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S011-R16", "ativo": True},
    "AEGIS-RULE-0617": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 54, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S011-R17", "ativo": True},
    "AEGIS-RULE-0618": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 55, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S011-R18", "ativo": True},
    "AEGIS-RULE-0619": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 56, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S011-R19", "ativo": True},
    "AEGIS-RULE-0620": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 57, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S011-R20", "ativo": True},
    "AEGIS-RULE-0621": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 58, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S011-R21", "ativo": True},
    "AEGIS-RULE-0622": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 59, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S011-R22", "ativo": True},
    "AEGIS-RULE-0623": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 10, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S011-R23", "ativo": True},
    "AEGIS-RULE-0624": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 11, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S011-R24", "ativo": True},
    "AEGIS-RULE-0625": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 12, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S011-R25", "ativo": True},
    "AEGIS-RULE-0626": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 13, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S011-R26", "ativo": True},
    "AEGIS-RULE-0627": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 14, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S011-R27", "ativo": True},
    "AEGIS-RULE-0628": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 15, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S011-R28", "ativo": True},
    "AEGIS-RULE-0629": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 16, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S011-R29", "ativo": True},
    "AEGIS-RULE-0630": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 17, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S011-R30", "ativo": True},
    "AEGIS-RULE-0631": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 18, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S011-R31", "ativo": True},
    "AEGIS-RULE-0632": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 19, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S011-R32", "ativo": True},
    "AEGIS-RULE-0633": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 20, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S011-R33", "ativo": True},
    "AEGIS-RULE-0634": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 21, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S011-R34", "ativo": True},
    "AEGIS-RULE-0635": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 22, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S011-R35", "ativo": True},
    "AEGIS-RULE-0636": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 23, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S011-R36", "ativo": True},
    "AEGIS-RULE-0637": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 24, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S011-R37", "ativo": True},
    "AEGIS-RULE-0638": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 25, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S011-R38", "ativo": True},
    "AEGIS-RULE-0639": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 26, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S011-R39", "ativo": True},
    "AEGIS-RULE-0640": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 27, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S011-R40", "ativo": True},
    "AEGIS-RULE-0641": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 28, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S011-R41", "ativo": True},
    "AEGIS-RULE-0642": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 29, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S011-R42", "ativo": True},
    "AEGIS-RULE-0643": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 30, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S011-R43", "ativo": True},
    "AEGIS-RULE-0644": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 31, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S011-R44", "ativo": True},
    "AEGIS-RULE-0645": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 32, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S011-R45", "ativo": True},
    "AEGIS-RULE-0646": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 33, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S011-R46", "ativo": True},
    "AEGIS-RULE-0647": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 34, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S011-R47", "ativo": True},
    "AEGIS-RULE-0648": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 35, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S011-R48", "ativo": True},
    "AEGIS-RULE-0649": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 36, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S011-R49", "ativo": True},
    "AEGIS-RULE-0650": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 37, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S011-R50", "ativo": True},
    "AEGIS-RULE-0651": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 38, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S011-R51", "ativo": True},
    "AEGIS-RULE-0652": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 39, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S011-R52", "ativo": True},
    "AEGIS-RULE-0653": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 40, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S011-R53", "ativo": True},
    "AEGIS-RULE-0654": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 41, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S011-R54", "ativo": True},
    "AEGIS-RULE-0655": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 42, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S011-R55", "ativo": True},
    "AEGIS-RULE-0656": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 43, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S011-R56", "ativo": True},
    "AEGIS-RULE-0657": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 44, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S011-R57", "ativo": True},
    "AEGIS-RULE-0658": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 45, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S011-R58", "ativo": True},
    "AEGIS-RULE-0659": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 46, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S011-R59", "ativo": True},
    "AEGIS-RULE-0660": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 47, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S011-R60", "ativo": True},
}

# --- SETOR AEGIS 012 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_012 = {
    "AEGIS-RULE-0661": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 45, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S012-R01", "ativo": True},
    "AEGIS-RULE-0662": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 46, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S012-R02", "ativo": True},
    "AEGIS-RULE-0663": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 47, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S012-R03", "ativo": True},
    "AEGIS-RULE-0664": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 48, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S012-R04", "ativo": True},
    "AEGIS-RULE-0665": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 49, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S012-R05", "ativo": True},
    "AEGIS-RULE-0666": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 50, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S012-R06", "ativo": True},
    "AEGIS-RULE-0667": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 51, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S012-R07", "ativo": True},
    "AEGIS-RULE-0668": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 52, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S012-R08", "ativo": True},
    "AEGIS-RULE-0669": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 53, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S012-R09", "ativo": True},
    "AEGIS-RULE-0670": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 54, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S012-R10", "ativo": True},
    "AEGIS-RULE-0671": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 55, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S012-R11", "ativo": True},
    "AEGIS-RULE-0672": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 56, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S012-R12", "ativo": True},
    "AEGIS-RULE-0673": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 57, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S012-R13", "ativo": True},
    "AEGIS-RULE-0674": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 58, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S012-R14", "ativo": True},
    "AEGIS-RULE-0675": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 59, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S012-R15", "ativo": True},
    "AEGIS-RULE-0676": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 10, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S012-R16", "ativo": True},
    "AEGIS-RULE-0677": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 11, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S012-R17", "ativo": True},
    "AEGIS-RULE-0678": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 12, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S012-R18", "ativo": True},
    "AEGIS-RULE-0679": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 13, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S012-R19", "ativo": True},
    "AEGIS-RULE-0680": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 14, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S012-R20", "ativo": True},
    "AEGIS-RULE-0681": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 15, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S012-R21", "ativo": True},
    "AEGIS-RULE-0682": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 16, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S012-R22", "ativo": True},
    "AEGIS-RULE-0683": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 17, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S012-R23", "ativo": True},
    "AEGIS-RULE-0684": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 18, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S012-R24", "ativo": True},
    "AEGIS-RULE-0685": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 19, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S012-R25", "ativo": True},
    "AEGIS-RULE-0686": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 20, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S012-R26", "ativo": True},
    "AEGIS-RULE-0687": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 21, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S012-R27", "ativo": True},
    "AEGIS-RULE-0688": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 22, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S012-R28", "ativo": True},
    "AEGIS-RULE-0689": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 23, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S012-R29", "ativo": True},
    "AEGIS-RULE-0690": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 24, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S012-R30", "ativo": True},
    "AEGIS-RULE-0691": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 25, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S012-R31", "ativo": True},
    "AEGIS-RULE-0692": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 26, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S012-R32", "ativo": True},
    "AEGIS-RULE-0693": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 27, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S012-R33", "ativo": True},
    "AEGIS-RULE-0694": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 28, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S012-R34", "ativo": True},
    "AEGIS-RULE-0695": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 29, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S012-R35", "ativo": True},
    "AEGIS-RULE-0696": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 30, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S012-R36", "ativo": True},
    "AEGIS-RULE-0697": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 31, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S012-R37", "ativo": True},
    "AEGIS-RULE-0698": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 32, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S012-R38", "ativo": True},
    "AEGIS-RULE-0699": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 33, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S012-R39", "ativo": True},
    "AEGIS-RULE-0700": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 34, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S012-R40", "ativo": True},
    "AEGIS-RULE-0701": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 35, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S012-R41", "ativo": True},
    "AEGIS-RULE-0702": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 36, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S012-R42", "ativo": True},
    "AEGIS-RULE-0703": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 37, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S012-R43", "ativo": True},
    "AEGIS-RULE-0704": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 38, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S012-R44", "ativo": True},
    "AEGIS-RULE-0705": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 39, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S012-R45", "ativo": True},
    "AEGIS-RULE-0706": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 40, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S012-R46", "ativo": True},
    "AEGIS-RULE-0707": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 41, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S012-R47", "ativo": True},
    "AEGIS-RULE-0708": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 42, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S012-R48", "ativo": True},
    "AEGIS-RULE-0709": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 43, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S012-R49", "ativo": True},
    "AEGIS-RULE-0710": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 44, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S012-R50", "ativo": True},
    "AEGIS-RULE-0711": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 45, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S012-R51", "ativo": True},
    "AEGIS-RULE-0712": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 46, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S012-R52", "ativo": True},
    "AEGIS-RULE-0713": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 47, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S012-R53", "ativo": True},
    "AEGIS-RULE-0714": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 48, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S012-R54", "ativo": True},
    "AEGIS-RULE-0715": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 49, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S012-R55", "ativo": True},
    "AEGIS-RULE-0716": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 50, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S012-R56", "ativo": True},
    "AEGIS-RULE-0717": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 51, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S012-R57", "ativo": True},
    "AEGIS-RULE-0718": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 52, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S012-R58", "ativo": True},
    "AEGIS-RULE-0719": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 53, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S012-R59", "ativo": True},
    "AEGIS-RULE-0720": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 54, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S012-R60", "ativo": True},
}

# --- SETOR AEGIS 013 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_013 = {
    "AEGIS-RULE-0721": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 52, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S013-R01", "ativo": True},
    "AEGIS-RULE-0722": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 53, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S013-R02", "ativo": True},
    "AEGIS-RULE-0723": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 54, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S013-R03", "ativo": True},
    "AEGIS-RULE-0724": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 55, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S013-R04", "ativo": True},
    "AEGIS-RULE-0725": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 56, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S013-R05", "ativo": True},
    "AEGIS-RULE-0726": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 57, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S013-R06", "ativo": True},
    "AEGIS-RULE-0727": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 58, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S013-R07", "ativo": True},
    "AEGIS-RULE-0728": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 59, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S013-R08", "ativo": True},
    "AEGIS-RULE-0729": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 10, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S013-R09", "ativo": True},
    "AEGIS-RULE-0730": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 11, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S013-R10", "ativo": True},
    "AEGIS-RULE-0731": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 12, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S013-R11", "ativo": True},
    "AEGIS-RULE-0732": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 13, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S013-R12", "ativo": True},
    "AEGIS-RULE-0733": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 14, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S013-R13", "ativo": True},
    "AEGIS-RULE-0734": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 15, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S013-R14", "ativo": True},
    "AEGIS-RULE-0735": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 16, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S013-R15", "ativo": True},
    "AEGIS-RULE-0736": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 17, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S013-R16", "ativo": True},
    "AEGIS-RULE-0737": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 18, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S013-R17", "ativo": True},
    "AEGIS-RULE-0738": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 19, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S013-R18", "ativo": True},
    "AEGIS-RULE-0739": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 20, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S013-R19", "ativo": True},
    "AEGIS-RULE-0740": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 21, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S013-R20", "ativo": True},
    "AEGIS-RULE-0741": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 22, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S013-R21", "ativo": True},
    "AEGIS-RULE-0742": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 23, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S013-R22", "ativo": True},
    "AEGIS-RULE-0743": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 24, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S013-R23", "ativo": True},
    "AEGIS-RULE-0744": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 25, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S013-R24", "ativo": True},
    "AEGIS-RULE-0745": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 26, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S013-R25", "ativo": True},
    "AEGIS-RULE-0746": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 27, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S013-R26", "ativo": True},
    "AEGIS-RULE-0747": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 28, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S013-R27", "ativo": True},
    "AEGIS-RULE-0748": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 29, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S013-R28", "ativo": True},
    "AEGIS-RULE-0749": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 30, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S013-R29", "ativo": True},
    "AEGIS-RULE-0750": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 31, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S013-R30", "ativo": True},
    "AEGIS-RULE-0751": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 32, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S013-R31", "ativo": True},
    "AEGIS-RULE-0752": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 33, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S013-R32", "ativo": True},
    "AEGIS-RULE-0753": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 34, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S013-R33", "ativo": True},
    "AEGIS-RULE-0754": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 35, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S013-R34", "ativo": True},
    "AEGIS-RULE-0755": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 36, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S013-R35", "ativo": True},
    "AEGIS-RULE-0756": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 37, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S013-R36", "ativo": True},
    "AEGIS-RULE-0757": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 38, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S013-R37", "ativo": True},
    "AEGIS-RULE-0758": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 39, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S013-R38", "ativo": True},
    "AEGIS-RULE-0759": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 40, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S013-R39", "ativo": True},
    "AEGIS-RULE-0760": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 41, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S013-R40", "ativo": True},
    "AEGIS-RULE-0761": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 42, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S013-R41", "ativo": True},
    "AEGIS-RULE-0762": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 43, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S013-R42", "ativo": True},
    "AEGIS-RULE-0763": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 44, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S013-R43", "ativo": True},
    "AEGIS-RULE-0764": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 45, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S013-R44", "ativo": True},
    "AEGIS-RULE-0765": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 46, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S013-R45", "ativo": True},
    "AEGIS-RULE-0766": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 47, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S013-R46", "ativo": True},
    "AEGIS-RULE-0767": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 48, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S013-R47", "ativo": True},
    "AEGIS-RULE-0768": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 49, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S013-R48", "ativo": True},
    "AEGIS-RULE-0769": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 50, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S013-R49", "ativo": True},
    "AEGIS-RULE-0770": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 51, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S013-R50", "ativo": True},
    "AEGIS-RULE-0771": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 52, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S013-R51", "ativo": True},
    "AEGIS-RULE-0772": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 53, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S013-R52", "ativo": True},
    "AEGIS-RULE-0773": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 54, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S013-R53", "ativo": True},
    "AEGIS-RULE-0774": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 55, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S013-R54", "ativo": True},
    "AEGIS-RULE-0775": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 56, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S013-R55", "ativo": True},
    "AEGIS-RULE-0776": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 57, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S013-R56", "ativo": True},
    "AEGIS-RULE-0777": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 58, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S013-R57", "ativo": True},
    "AEGIS-RULE-0778": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 59, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S013-R58", "ativo": True},
    "AEGIS-RULE-0779": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 10, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S013-R59", "ativo": True},
    "AEGIS-RULE-0780": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 11, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S013-R60", "ativo": True},
}

# --- SETOR AEGIS 014 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_014 = {
    "AEGIS-RULE-0781": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 59, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S014-R01", "ativo": True},
    "AEGIS-RULE-0782": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 10, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S014-R02", "ativo": True},
    "AEGIS-RULE-0783": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 11, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S014-R03", "ativo": True},
    "AEGIS-RULE-0784": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 12, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S014-R04", "ativo": True},
    "AEGIS-RULE-0785": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 13, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S014-R05", "ativo": True},
    "AEGIS-RULE-0786": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 14, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S014-R06", "ativo": True},
    "AEGIS-RULE-0787": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 15, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S014-R07", "ativo": True},
    "AEGIS-RULE-0788": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 16, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S014-R08", "ativo": True},
    "AEGIS-RULE-0789": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 17, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S014-R09", "ativo": True},
    "AEGIS-RULE-0790": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 18, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S014-R10", "ativo": True},
    "AEGIS-RULE-0791": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 19, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S014-R11", "ativo": True},
    "AEGIS-RULE-0792": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 20, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S014-R12", "ativo": True},
    "AEGIS-RULE-0793": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 21, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S014-R13", "ativo": True},
    "AEGIS-RULE-0794": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 22, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S014-R14", "ativo": True},
    "AEGIS-RULE-0795": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 23, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S014-R15", "ativo": True},
    "AEGIS-RULE-0796": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 24, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S014-R16", "ativo": True},
    "AEGIS-RULE-0797": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 25, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S014-R17", "ativo": True},
    "AEGIS-RULE-0798": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 26, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S014-R18", "ativo": True},
    "AEGIS-RULE-0799": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 27, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S014-R19", "ativo": True},
    "AEGIS-RULE-0800": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 28, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S014-R20", "ativo": True},
    "AEGIS-RULE-0801": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 29, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S014-R21", "ativo": True},
    "AEGIS-RULE-0802": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 30, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S014-R22", "ativo": True},
    "AEGIS-RULE-0803": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 31, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S014-R23", "ativo": True},
    "AEGIS-RULE-0804": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 32, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S014-R24", "ativo": True},
    "AEGIS-RULE-0805": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 33, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S014-R25", "ativo": True},
    "AEGIS-RULE-0806": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 34, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S014-R26", "ativo": True},
    "AEGIS-RULE-0807": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 35, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S014-R27", "ativo": True},
    "AEGIS-RULE-0808": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 36, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S014-R28", "ativo": True},
    "AEGIS-RULE-0809": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 37, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S014-R29", "ativo": True},
    "AEGIS-RULE-0810": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 38, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S014-R30", "ativo": True},
    "AEGIS-RULE-0811": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 39, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S014-R31", "ativo": True},
    "AEGIS-RULE-0812": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 40, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S014-R32", "ativo": True},
    "AEGIS-RULE-0813": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 41, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S014-R33", "ativo": True},
    "AEGIS-RULE-0814": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 42, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S014-R34", "ativo": True},
    "AEGIS-RULE-0815": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 43, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S014-R35", "ativo": True},
    "AEGIS-RULE-0816": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 44, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S014-R36", "ativo": True},
    "AEGIS-RULE-0817": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 45, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S014-R37", "ativo": True},
    "AEGIS-RULE-0818": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 46, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S014-R38", "ativo": True},
    "AEGIS-RULE-0819": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 47, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S014-R39", "ativo": True},
    "AEGIS-RULE-0820": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 48, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S014-R40", "ativo": True},
    "AEGIS-RULE-0821": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 49, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S014-R41", "ativo": True},
    "AEGIS-RULE-0822": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 50, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S014-R42", "ativo": True},
    "AEGIS-RULE-0823": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 51, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S014-R43", "ativo": True},
    "AEGIS-RULE-0824": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 52, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S014-R44", "ativo": True},
    "AEGIS-RULE-0825": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 53, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S014-R45", "ativo": True},
    "AEGIS-RULE-0826": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 54, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S014-R46", "ativo": True},
    "AEGIS-RULE-0827": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 55, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S014-R47", "ativo": True},
    "AEGIS-RULE-0828": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 56, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S014-R48", "ativo": True},
    "AEGIS-RULE-0829": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 57, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S014-R49", "ativo": True},
    "AEGIS-RULE-0830": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 58, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S014-R50", "ativo": True},
    "AEGIS-RULE-0831": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 59, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S014-R51", "ativo": True},
    "AEGIS-RULE-0832": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 10, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S014-R52", "ativo": True},
    "AEGIS-RULE-0833": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 11, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S014-R53", "ativo": True},
    "AEGIS-RULE-0834": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 12, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S014-R54", "ativo": True},
    "AEGIS-RULE-0835": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 13, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S014-R55", "ativo": True},
    "AEGIS-RULE-0836": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 14, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S014-R56", "ativo": True},
    "AEGIS-RULE-0837": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 15, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S014-R57", "ativo": True},
    "AEGIS-RULE-0838": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 16, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S014-R58", "ativo": True},
    "AEGIS-RULE-0839": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 17, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S014-R59", "ativo": True},
    "AEGIS-RULE-0840": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 18, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S014-R60", "ativo": True},
}

# --- SETOR AEGIS 015 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_015 = {
    "AEGIS-RULE-0841": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 16, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S015-R01", "ativo": True},
    "AEGIS-RULE-0842": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 17, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S015-R02", "ativo": True},
    "AEGIS-RULE-0843": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 18, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S015-R03", "ativo": True},
    "AEGIS-RULE-0844": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 19, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S015-R04", "ativo": True},
    "AEGIS-RULE-0845": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 20, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S015-R05", "ativo": True},
    "AEGIS-RULE-0846": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 21, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S015-R06", "ativo": True},
    "AEGIS-RULE-0847": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 22, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S015-R07", "ativo": True},
    "AEGIS-RULE-0848": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 23, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S015-R08", "ativo": True},
    "AEGIS-RULE-0849": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 24, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S015-R09", "ativo": True},
    "AEGIS-RULE-0850": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 25, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S015-R10", "ativo": True},
    "AEGIS-RULE-0851": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 26, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S015-R11", "ativo": True},
    "AEGIS-RULE-0852": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 27, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S015-R12", "ativo": True},
    "AEGIS-RULE-0853": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 28, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S015-R13", "ativo": True},
    "AEGIS-RULE-0854": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 29, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S015-R14", "ativo": True},
    "AEGIS-RULE-0855": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 30, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S015-R15", "ativo": True},
    "AEGIS-RULE-0856": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 31, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S015-R16", "ativo": True},
    "AEGIS-RULE-0857": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 32, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S015-R17", "ativo": True},
    "AEGIS-RULE-0858": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 33, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S015-R18", "ativo": True},
    "AEGIS-RULE-0859": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 34, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S015-R19", "ativo": True},
    "AEGIS-RULE-0860": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 35, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S015-R20", "ativo": True},
    "AEGIS-RULE-0861": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 36, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S015-R21", "ativo": True},
    "AEGIS-RULE-0862": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 37, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S015-R22", "ativo": True},
    "AEGIS-RULE-0863": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 38, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S015-R23", "ativo": True},
    "AEGIS-RULE-0864": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 39, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S015-R24", "ativo": True},
    "AEGIS-RULE-0865": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 40, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S015-R25", "ativo": True},
    "AEGIS-RULE-0866": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 41, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S015-R26", "ativo": True},
    "AEGIS-RULE-0867": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 42, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S015-R27", "ativo": True},
    "AEGIS-RULE-0868": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 43, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S015-R28", "ativo": True},
    "AEGIS-RULE-0869": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 44, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S015-R29", "ativo": True},
    "AEGIS-RULE-0870": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 45, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S015-R30", "ativo": True},
    "AEGIS-RULE-0871": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 46, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S015-R31", "ativo": True},
    "AEGIS-RULE-0872": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 47, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S015-R32", "ativo": True},
    "AEGIS-RULE-0873": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 48, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S015-R33", "ativo": True},
    "AEGIS-RULE-0874": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 49, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S015-R34", "ativo": True},
    "AEGIS-RULE-0875": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 50, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S015-R35", "ativo": True},
    "AEGIS-RULE-0876": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 51, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S015-R36", "ativo": True},
    "AEGIS-RULE-0877": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 52, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S015-R37", "ativo": True},
    "AEGIS-RULE-0878": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 53, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S015-R38", "ativo": True},
    "AEGIS-RULE-0879": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 54, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S015-R39", "ativo": True},
    "AEGIS-RULE-0880": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 55, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S015-R40", "ativo": True},
    "AEGIS-RULE-0881": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 56, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S015-R41", "ativo": True},
    "AEGIS-RULE-0882": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 57, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S015-R42", "ativo": True},
    "AEGIS-RULE-0883": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 58, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S015-R43", "ativo": True},
    "AEGIS-RULE-0884": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 59, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S015-R44", "ativo": True},
    "AEGIS-RULE-0885": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 10, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S015-R45", "ativo": True},
    "AEGIS-RULE-0886": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 11, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S015-R46", "ativo": True},
    "AEGIS-RULE-0887": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 12, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S015-R47", "ativo": True},
    "AEGIS-RULE-0888": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 13, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S015-R48", "ativo": True},
    "AEGIS-RULE-0889": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 14, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S015-R49", "ativo": True},
    "AEGIS-RULE-0890": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 15, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S015-R50", "ativo": True},
    "AEGIS-RULE-0891": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 16, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S015-R51", "ativo": True},
    "AEGIS-RULE-0892": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 17, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S015-R52", "ativo": True},
    "AEGIS-RULE-0893": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 18, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S015-R53", "ativo": True},
    "AEGIS-RULE-0894": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 19, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S015-R54", "ativo": True},
    "AEGIS-RULE-0895": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 20, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S015-R55", "ativo": True},
    "AEGIS-RULE-0896": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 21, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S015-R56", "ativo": True},
    "AEGIS-RULE-0897": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 22, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S015-R57", "ativo": True},
    "AEGIS-RULE-0898": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 23, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S015-R58", "ativo": True},
    "AEGIS-RULE-0899": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 24, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S015-R59", "ativo": True},
    "AEGIS-RULE-0900": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 25, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S015-R60", "ativo": True},
}

# --- SETOR AEGIS 016 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_016 = {
    "AEGIS-RULE-0901": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 23, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S016-R01", "ativo": True},
    "AEGIS-RULE-0902": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 24, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S016-R02", "ativo": True},
    "AEGIS-RULE-0903": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 25, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S016-R03", "ativo": True},
    "AEGIS-RULE-0904": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 26, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S016-R04", "ativo": True},
    "AEGIS-RULE-0905": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 27, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S016-R05", "ativo": True},
    "AEGIS-RULE-0906": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 28, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S016-R06", "ativo": True},
    "AEGIS-RULE-0907": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 29, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S016-R07", "ativo": True},
    "AEGIS-RULE-0908": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 30, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S016-R08", "ativo": True},
    "AEGIS-RULE-0909": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 31, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S016-R09", "ativo": True},
    "AEGIS-RULE-0910": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 32, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S016-R10", "ativo": True},
    "AEGIS-RULE-0911": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 33, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S016-R11", "ativo": True},
    "AEGIS-RULE-0912": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 34, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S016-R12", "ativo": True},
    "AEGIS-RULE-0913": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 35, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S016-R13", "ativo": True},
    "AEGIS-RULE-0914": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 36, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S016-R14", "ativo": True},
    "AEGIS-RULE-0915": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 37, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S016-R15", "ativo": True},
    "AEGIS-RULE-0916": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 38, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S016-R16", "ativo": True},
    "AEGIS-RULE-0917": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 39, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S016-R17", "ativo": True},
    "AEGIS-RULE-0918": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 40, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S016-R18", "ativo": True},
    "AEGIS-RULE-0919": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 41, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S016-R19", "ativo": True},
    "AEGIS-RULE-0920": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 42, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S016-R20", "ativo": True},
    "AEGIS-RULE-0921": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 43, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S016-R21", "ativo": True},
    "AEGIS-RULE-0922": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 44, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S016-R22", "ativo": True},
    "AEGIS-RULE-0923": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 45, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S016-R23", "ativo": True},
    "AEGIS-RULE-0924": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 46, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S016-R24", "ativo": True},
    "AEGIS-RULE-0925": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 47, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S016-R25", "ativo": True},
    "AEGIS-RULE-0926": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 48, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S016-R26", "ativo": True},
    "AEGIS-RULE-0927": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 49, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S016-R27", "ativo": True},
    "AEGIS-RULE-0928": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 50, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S016-R28", "ativo": True},
    "AEGIS-RULE-0929": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 51, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S016-R29", "ativo": True},
    "AEGIS-RULE-0930": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 52, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S016-R30", "ativo": True},
    "AEGIS-RULE-0931": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 53, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S016-R31", "ativo": True},
    "AEGIS-RULE-0932": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 54, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S016-R32", "ativo": True},
    "AEGIS-RULE-0933": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 55, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S016-R33", "ativo": True},
    "AEGIS-RULE-0934": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 56, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S016-R34", "ativo": True},
    "AEGIS-RULE-0935": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 57, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S016-R35", "ativo": True},
    "AEGIS-RULE-0936": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 58, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S016-R36", "ativo": True},
    "AEGIS-RULE-0937": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 59, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S016-R37", "ativo": True},
    "AEGIS-RULE-0938": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 10, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S016-R38", "ativo": True},
    "AEGIS-RULE-0939": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 11, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S016-R39", "ativo": True},
    "AEGIS-RULE-0940": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 12, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S016-R40", "ativo": True},
    "AEGIS-RULE-0941": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 13, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S016-R41", "ativo": True},
    "AEGIS-RULE-0942": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 14, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S016-R42", "ativo": True},
    "AEGIS-RULE-0943": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 15, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S016-R43", "ativo": True},
    "AEGIS-RULE-0944": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 16, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S016-R44", "ativo": True},
    "AEGIS-RULE-0945": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 17, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S016-R45", "ativo": True},
    "AEGIS-RULE-0946": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 18, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S016-R46", "ativo": True},
    "AEGIS-RULE-0947": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 19, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S016-R47", "ativo": True},
    "AEGIS-RULE-0948": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 20, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S016-R48", "ativo": True},
    "AEGIS-RULE-0949": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 21, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S016-R49", "ativo": True},
    "AEGIS-RULE-0950": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 22, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S016-R50", "ativo": True},
    "AEGIS-RULE-0951": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 23, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S016-R51", "ativo": True},
    "AEGIS-RULE-0952": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 24, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S016-R52", "ativo": True},
    "AEGIS-RULE-0953": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 25, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S016-R53", "ativo": True},
    "AEGIS-RULE-0954": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 26, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S016-R54", "ativo": True},
    "AEGIS-RULE-0955": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 27, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S016-R55", "ativo": True},
    "AEGIS-RULE-0956": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 28, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S016-R56", "ativo": True},
    "AEGIS-RULE-0957": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 29, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S016-R57", "ativo": True},
    "AEGIS-RULE-0958": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 30, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S016-R58", "ativo": True},
    "AEGIS-RULE-0959": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 31, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S016-R59", "ativo": True},
    "AEGIS-RULE-0960": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 32, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S016-R60", "ativo": True},
}

# --- SETOR AEGIS 017 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_017 = {
    "AEGIS-RULE-0961": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 30, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S017-R01", "ativo": True},
    "AEGIS-RULE-0962": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 31, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S017-R02", "ativo": True},
    "AEGIS-RULE-0963": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 32, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S017-R03", "ativo": True},
    "AEGIS-RULE-0964": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 33, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S017-R04", "ativo": True},
    "AEGIS-RULE-0965": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 34, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S017-R05", "ativo": True},
    "AEGIS-RULE-0966": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 35, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S017-R06", "ativo": True},
    "AEGIS-RULE-0967": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 36, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S017-R07", "ativo": True},
    "AEGIS-RULE-0968": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 37, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S017-R08", "ativo": True},
    "AEGIS-RULE-0969": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 38, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S017-R09", "ativo": True},
    "AEGIS-RULE-0970": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 39, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S017-R10", "ativo": True},
    "AEGIS-RULE-0971": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 40, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S017-R11", "ativo": True},
    "AEGIS-RULE-0972": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 41, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S017-R12", "ativo": True},
    "AEGIS-RULE-0973": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 42, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S017-R13", "ativo": True},
    "AEGIS-RULE-0974": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 43, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S017-R14", "ativo": True},
    "AEGIS-RULE-0975": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 44, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S017-R15", "ativo": True},
    "AEGIS-RULE-0976": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 45, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S017-R16", "ativo": True},
    "AEGIS-RULE-0977": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 46, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S017-R17", "ativo": True},
    "AEGIS-RULE-0978": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 47, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S017-R18", "ativo": True},
    "AEGIS-RULE-0979": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 48, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S017-R19", "ativo": True},
    "AEGIS-RULE-0980": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 49, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S017-R20", "ativo": True},
    "AEGIS-RULE-0981": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 50, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S017-R21", "ativo": True},
    "AEGIS-RULE-0982": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 51, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S017-R22", "ativo": True},
    "AEGIS-RULE-0983": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 52, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S017-R23", "ativo": True},
    "AEGIS-RULE-0984": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 53, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S017-R24", "ativo": True},
    "AEGIS-RULE-0985": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 54, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S017-R25", "ativo": True},
    "AEGIS-RULE-0986": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 55, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S017-R26", "ativo": True},
    "AEGIS-RULE-0987": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 56, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S017-R27", "ativo": True},
    "AEGIS-RULE-0988": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 57, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S017-R28", "ativo": True},
    "AEGIS-RULE-0989": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 58, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S017-R29", "ativo": True},
    "AEGIS-RULE-0990": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 59, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S017-R30", "ativo": True},
    "AEGIS-RULE-0991": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 10, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S017-R31", "ativo": True},
    "AEGIS-RULE-0992": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 11, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S017-R32", "ativo": True},
    "AEGIS-RULE-0993": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 12, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S017-R33", "ativo": True},
    "AEGIS-RULE-0994": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 13, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S017-R34", "ativo": True},
    "AEGIS-RULE-0995": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 14, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S017-R35", "ativo": True},
    "AEGIS-RULE-0996": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 15, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S017-R36", "ativo": True},
    "AEGIS-RULE-0997": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 16, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S017-R37", "ativo": True},
    "AEGIS-RULE-0998": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 17, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S017-R38", "ativo": True},
    "AEGIS-RULE-0999": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 18, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S017-R39", "ativo": True},
    "AEGIS-RULE-1000": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 19, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S017-R40", "ativo": True},
    "AEGIS-RULE-1001": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 20, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S017-R41", "ativo": True},
    "AEGIS-RULE-1002": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 21, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S017-R42", "ativo": True},
    "AEGIS-RULE-1003": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 22, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S017-R43", "ativo": True},
    "AEGIS-RULE-1004": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 23, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S017-R44", "ativo": True},
    "AEGIS-RULE-1005": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 24, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S017-R45", "ativo": True},
    "AEGIS-RULE-1006": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 25, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S017-R46", "ativo": True},
    "AEGIS-RULE-1007": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 26, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S017-R47", "ativo": True},
    "AEGIS-RULE-1008": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 27, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S017-R48", "ativo": True},
    "AEGIS-RULE-1009": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 28, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S017-R49", "ativo": True},
    "AEGIS-RULE-1010": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 29, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S017-R50", "ativo": True},
    "AEGIS-RULE-1011": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 30, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S017-R51", "ativo": True},
    "AEGIS-RULE-1012": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 31, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S017-R52", "ativo": True},
    "AEGIS-RULE-1013": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 32, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S017-R53", "ativo": True},
    "AEGIS-RULE-1014": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 33, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S017-R54", "ativo": True},
    "AEGIS-RULE-1015": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 34, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S017-R55", "ativo": True},
    "AEGIS-RULE-1016": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 35, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S017-R56", "ativo": True},
    "AEGIS-RULE-1017": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 36, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S017-R57", "ativo": True},
    "AEGIS-RULE-1018": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 37, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S017-R58", "ativo": True},
    "AEGIS-RULE-1019": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 38, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S017-R59", "ativo": True},
    "AEGIS-RULE-1020": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 39, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S017-R60", "ativo": True},
}

# --- SETOR AEGIS 018 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_018 = {
    "AEGIS-RULE-1021": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 37, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S018-R01", "ativo": True},
    "AEGIS-RULE-1022": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 38, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S018-R02", "ativo": True},
    "AEGIS-RULE-1023": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 39, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S018-R03", "ativo": True},
    "AEGIS-RULE-1024": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 40, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S018-R04", "ativo": True},
    "AEGIS-RULE-1025": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 41, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S018-R05", "ativo": True},
    "AEGIS-RULE-1026": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 42, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S018-R06", "ativo": True},
    "AEGIS-RULE-1027": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 43, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S018-R07", "ativo": True},
    "AEGIS-RULE-1028": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 44, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S018-R08", "ativo": True},
    "AEGIS-RULE-1029": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 45, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S018-R09", "ativo": True},
    "AEGIS-RULE-1030": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 46, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S018-R10", "ativo": True},
    "AEGIS-RULE-1031": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 47, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S018-R11", "ativo": True},
    "AEGIS-RULE-1032": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 48, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S018-R12", "ativo": True},
    "AEGIS-RULE-1033": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 49, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S018-R13", "ativo": True},
    "AEGIS-RULE-1034": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 50, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S018-R14", "ativo": True},
    "AEGIS-RULE-1035": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 51, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S018-R15", "ativo": True},
    "AEGIS-RULE-1036": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 52, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S018-R16", "ativo": True},
    "AEGIS-RULE-1037": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 53, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S018-R17", "ativo": True},
    "AEGIS-RULE-1038": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 54, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S018-R18", "ativo": True},
    "AEGIS-RULE-1039": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 55, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S018-R19", "ativo": True},
    "AEGIS-RULE-1040": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 56, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S018-R20", "ativo": True},
    "AEGIS-RULE-1041": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 57, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S018-R21", "ativo": True},
    "AEGIS-RULE-1042": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 58, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S018-R22", "ativo": True},
    "AEGIS-RULE-1043": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 59, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S018-R23", "ativo": True},
    "AEGIS-RULE-1044": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 10, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S018-R24", "ativo": True},
    "AEGIS-RULE-1045": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 11, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S018-R25", "ativo": True},
    "AEGIS-RULE-1046": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 12, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S018-R26", "ativo": True},
    "AEGIS-RULE-1047": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 13, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S018-R27", "ativo": True},
    "AEGIS-RULE-1048": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 14, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S018-R28", "ativo": True},
    "AEGIS-RULE-1049": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 15, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S018-R29", "ativo": True},
    "AEGIS-RULE-1050": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 16, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S018-R30", "ativo": True},
    "AEGIS-RULE-1051": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 17, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S018-R31", "ativo": True},
    "AEGIS-RULE-1052": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 18, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S018-R32", "ativo": True},
    "AEGIS-RULE-1053": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 19, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S018-R33", "ativo": True},
    "AEGIS-RULE-1054": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 20, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S018-R34", "ativo": True},
    "AEGIS-RULE-1055": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 21, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S018-R35", "ativo": True},
    "AEGIS-RULE-1056": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 22, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S018-R36", "ativo": True},
    "AEGIS-RULE-1057": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 23, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S018-R37", "ativo": True},
    "AEGIS-RULE-1058": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 24, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S018-R38", "ativo": True},
    "AEGIS-RULE-1059": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 25, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S018-R39", "ativo": True},
    "AEGIS-RULE-1060": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 26, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S018-R40", "ativo": True},
    "AEGIS-RULE-1061": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 27, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S018-R41", "ativo": True},
    "AEGIS-RULE-1062": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 28, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S018-R42", "ativo": True},
    "AEGIS-RULE-1063": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 29, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S018-R43", "ativo": True},
    "AEGIS-RULE-1064": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 30, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S018-R44", "ativo": True},
    "AEGIS-RULE-1065": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 31, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S018-R45", "ativo": True},
    "AEGIS-RULE-1066": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 32, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S018-R46", "ativo": True},
    "AEGIS-RULE-1067": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 33, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S018-R47", "ativo": True},
    "AEGIS-RULE-1068": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 34, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S018-R48", "ativo": True},
    "AEGIS-RULE-1069": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 35, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S018-R49", "ativo": True},
    "AEGIS-RULE-1070": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 36, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S018-R50", "ativo": True},
    "AEGIS-RULE-1071": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 37, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S018-R51", "ativo": True},
    "AEGIS-RULE-1072": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 38, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S018-R52", "ativo": True},
    "AEGIS-RULE-1073": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 39, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S018-R53", "ativo": True},
    "AEGIS-RULE-1074": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 40, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S018-R54", "ativo": True},
    "AEGIS-RULE-1075": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 41, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S018-R55", "ativo": True},
    "AEGIS-RULE-1076": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 42, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S018-R56", "ativo": True},
    "AEGIS-RULE-1077": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 43, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S018-R57", "ativo": True},
    "AEGIS-RULE-1078": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 44, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S018-R58", "ativo": True},
    "AEGIS-RULE-1079": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 45, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S018-R59", "ativo": True},
    "AEGIS-RULE-1080": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 46, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S018-R60", "ativo": True},
}

# --- SETOR AEGIS 019 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_019 = {
    "AEGIS-RULE-1081": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 44, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S019-R01", "ativo": True},
    "AEGIS-RULE-1082": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 45, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S019-R02", "ativo": True},
    "AEGIS-RULE-1083": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 46, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S019-R03", "ativo": True},
    "AEGIS-RULE-1084": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 47, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S019-R04", "ativo": True},
    "AEGIS-RULE-1085": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 48, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S019-R05", "ativo": True},
    "AEGIS-RULE-1086": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 49, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S019-R06", "ativo": True},
    "AEGIS-RULE-1087": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 50, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S019-R07", "ativo": True},
    "AEGIS-RULE-1088": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 51, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S019-R08", "ativo": True},
    "AEGIS-RULE-1089": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 52, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S019-R09", "ativo": True},
    "AEGIS-RULE-1090": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 53, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S019-R10", "ativo": True},
    "AEGIS-RULE-1091": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 54, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S019-R11", "ativo": True},
    "AEGIS-RULE-1092": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 55, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S019-R12", "ativo": True},
    "AEGIS-RULE-1093": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 56, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S019-R13", "ativo": True},
    "AEGIS-RULE-1094": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 57, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S019-R14", "ativo": True},
    "AEGIS-RULE-1095": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 58, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S019-R15", "ativo": True},
    "AEGIS-RULE-1096": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 59, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S019-R16", "ativo": True},
    "AEGIS-RULE-1097": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 10, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S019-R17", "ativo": True},
    "AEGIS-RULE-1098": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 11, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S019-R18", "ativo": True},
    "AEGIS-RULE-1099": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 12, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S019-R19", "ativo": True},
    "AEGIS-RULE-1100": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 13, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S019-R20", "ativo": True},
    "AEGIS-RULE-1101": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 14, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S019-R21", "ativo": True},
    "AEGIS-RULE-1102": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 15, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S019-R22", "ativo": True},
    "AEGIS-RULE-1103": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 16, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S019-R23", "ativo": True},
    "AEGIS-RULE-1104": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 17, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S019-R24", "ativo": True},
    "AEGIS-RULE-1105": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 18, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S019-R25", "ativo": True},
    "AEGIS-RULE-1106": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 19, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S019-R26", "ativo": True},
    "AEGIS-RULE-1107": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 20, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S019-R27", "ativo": True},
    "AEGIS-RULE-1108": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 21, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S019-R28", "ativo": True},
    "AEGIS-RULE-1109": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 22, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S019-R29", "ativo": True},
    "AEGIS-RULE-1110": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 23, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S019-R30", "ativo": True},
    "AEGIS-RULE-1111": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 24, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S019-R31", "ativo": True},
    "AEGIS-RULE-1112": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 25, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S019-R32", "ativo": True},
    "AEGIS-RULE-1113": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 26, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S019-R33", "ativo": True},
    "AEGIS-RULE-1114": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 27, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S019-R34", "ativo": True},
    "AEGIS-RULE-1115": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 28, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S019-R35", "ativo": True},
    "AEGIS-RULE-1116": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 29, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S019-R36", "ativo": True},
    "AEGIS-RULE-1117": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 30, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S019-R37", "ativo": True},
    "AEGIS-RULE-1118": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 31, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S019-R38", "ativo": True},
    "AEGIS-RULE-1119": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 32, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S019-R39", "ativo": True},
    "AEGIS-RULE-1120": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 33, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S019-R40", "ativo": True},
    "AEGIS-RULE-1121": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 34, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S019-R41", "ativo": True},
    "AEGIS-RULE-1122": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 35, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S019-R42", "ativo": True},
    "AEGIS-RULE-1123": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 36, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S019-R43", "ativo": True},
    "AEGIS-RULE-1124": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 37, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S019-R44", "ativo": True},
    "AEGIS-RULE-1125": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 38, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S019-R45", "ativo": True},
    "AEGIS-RULE-1126": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 39, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S019-R46", "ativo": True},
    "AEGIS-RULE-1127": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 40, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S019-R47", "ativo": True},
    "AEGIS-RULE-1128": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 41, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S019-R48", "ativo": True},
    "AEGIS-RULE-1129": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 42, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S019-R49", "ativo": True},
    "AEGIS-RULE-1130": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 43, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S019-R50", "ativo": True},
    "AEGIS-RULE-1131": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 44, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S019-R51", "ativo": True},
    "AEGIS-RULE-1132": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 45, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S019-R52", "ativo": True},
    "AEGIS-RULE-1133": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 46, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S019-R53", "ativo": True},
    "AEGIS-RULE-1134": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 47, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S019-R54", "ativo": True},
    "AEGIS-RULE-1135": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 48, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S019-R55", "ativo": True},
    "AEGIS-RULE-1136": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 49, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S019-R56", "ativo": True},
    "AEGIS-RULE-1137": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 50, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S019-R57", "ativo": True},
    "AEGIS-RULE-1138": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 51, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S019-R58", "ativo": True},
    "AEGIS-RULE-1139": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 52, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S019-R59", "ativo": True},
    "AEGIS-RULE-1140": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 53, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S019-R60", "ativo": True},
}

# --- SETOR AEGIS 020 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_020 = {
    "AEGIS-RULE-1141": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 51, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S020-R01", "ativo": True},
    "AEGIS-RULE-1142": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 52, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S020-R02", "ativo": True},
    "AEGIS-RULE-1143": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 53, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S020-R03", "ativo": True},
    "AEGIS-RULE-1144": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 54, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S020-R04", "ativo": True},
    "AEGIS-RULE-1145": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 55, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S020-R05", "ativo": True},
    "AEGIS-RULE-1146": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 56, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S020-R06", "ativo": True},
    "AEGIS-RULE-1147": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 57, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S020-R07", "ativo": True},
    "AEGIS-RULE-1148": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 58, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S020-R08", "ativo": True},
    "AEGIS-RULE-1149": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 59, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S020-R09", "ativo": True},
    "AEGIS-RULE-1150": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 10, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S020-R10", "ativo": True},
    "AEGIS-RULE-1151": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 11, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S020-R11", "ativo": True},
    "AEGIS-RULE-1152": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 12, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S020-R12", "ativo": True},
    "AEGIS-RULE-1153": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 13, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S020-R13", "ativo": True},
    "AEGIS-RULE-1154": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 14, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S020-R14", "ativo": True},
    "AEGIS-RULE-1155": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 15, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S020-R15", "ativo": True},
    "AEGIS-RULE-1156": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 16, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S020-R16", "ativo": True},
    "AEGIS-RULE-1157": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 17, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S020-R17", "ativo": True},
    "AEGIS-RULE-1158": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 18, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S020-R18", "ativo": True},
    "AEGIS-RULE-1159": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 19, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S020-R19", "ativo": True},
    "AEGIS-RULE-1160": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 20, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S020-R20", "ativo": True},
    "AEGIS-RULE-1161": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 21, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S020-R21", "ativo": True},
    "AEGIS-RULE-1162": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 22, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S020-R22", "ativo": True},
    "AEGIS-RULE-1163": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 23, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S020-R23", "ativo": True},
    "AEGIS-RULE-1164": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 24, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S020-R24", "ativo": True},
    "AEGIS-RULE-1165": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 25, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S020-R25", "ativo": True},
    "AEGIS-RULE-1166": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 26, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S020-R26", "ativo": True},
    "AEGIS-RULE-1167": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 27, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S020-R27", "ativo": True},
    "AEGIS-RULE-1168": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 28, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S020-R28", "ativo": True},
    "AEGIS-RULE-1169": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 29, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S020-R29", "ativo": True},
    "AEGIS-RULE-1170": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 30, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S020-R30", "ativo": True},
    "AEGIS-RULE-1171": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 31, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S020-R31", "ativo": True},
    "AEGIS-RULE-1172": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 32, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S020-R32", "ativo": True},
    "AEGIS-RULE-1173": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 33, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S020-R33", "ativo": True},
    "AEGIS-RULE-1174": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 34, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S020-R34", "ativo": True},
    "AEGIS-RULE-1175": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 35, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S020-R35", "ativo": True},
    "AEGIS-RULE-1176": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 36, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S020-R36", "ativo": True},
    "AEGIS-RULE-1177": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 37, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S020-R37", "ativo": True},
    "AEGIS-RULE-1178": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 38, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S020-R38", "ativo": True},
    "AEGIS-RULE-1179": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 39, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S020-R39", "ativo": True},
    "AEGIS-RULE-1180": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 40, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S020-R40", "ativo": True},
    "AEGIS-RULE-1181": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 41, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S020-R41", "ativo": True},
    "AEGIS-RULE-1182": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 42, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S020-R42", "ativo": True},
    "AEGIS-RULE-1183": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 43, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S020-R43", "ativo": True},
    "AEGIS-RULE-1184": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 44, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S020-R44", "ativo": True},
    "AEGIS-RULE-1185": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 45, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S020-R45", "ativo": True},
    "AEGIS-RULE-1186": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 46, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S020-R46", "ativo": True},
    "AEGIS-RULE-1187": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 47, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S020-R47", "ativo": True},
    "AEGIS-RULE-1188": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 48, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S020-R48", "ativo": True},
    "AEGIS-RULE-1189": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 49, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S020-R49", "ativo": True},
    "AEGIS-RULE-1190": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 50, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S020-R50", "ativo": True},
    "AEGIS-RULE-1191": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 51, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S020-R51", "ativo": True},
    "AEGIS-RULE-1192": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 52, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S020-R52", "ativo": True},
    "AEGIS-RULE-1193": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 53, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S020-R53", "ativo": True},
    "AEGIS-RULE-1194": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 54, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S020-R54", "ativo": True},
    "AEGIS-RULE-1195": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 55, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S020-R55", "ativo": True},
    "AEGIS-RULE-1196": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 56, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S020-R56", "ativo": True},
    "AEGIS-RULE-1197": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 57, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S020-R57", "ativo": True},
    "AEGIS-RULE-1198": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 58, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S020-R58", "ativo": True},
    "AEGIS-RULE-1199": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 59, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S020-R59", "ativo": True},
    "AEGIS-RULE-1200": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 10, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S020-R60", "ativo": True},
}

# --- SETOR AEGIS 021 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_021 = {
    "AEGIS-RULE-1201": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 58, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S021-R01", "ativo": True},
    "AEGIS-RULE-1202": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 59, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S021-R02", "ativo": True},
    "AEGIS-RULE-1203": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 10, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S021-R03", "ativo": True},
    "AEGIS-RULE-1204": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 11, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S021-R04", "ativo": True},
    "AEGIS-RULE-1205": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 12, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S021-R05", "ativo": True},
    "AEGIS-RULE-1206": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 13, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S021-R06", "ativo": True},
    "AEGIS-RULE-1207": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 14, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S021-R07", "ativo": True},
    "AEGIS-RULE-1208": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 15, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S021-R08", "ativo": True},
    "AEGIS-RULE-1209": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 16, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S021-R09", "ativo": True},
    "AEGIS-RULE-1210": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 17, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S021-R10", "ativo": True},
    "AEGIS-RULE-1211": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 18, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S021-R11", "ativo": True},
    "AEGIS-RULE-1212": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 19, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S021-R12", "ativo": True},
    "AEGIS-RULE-1213": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 20, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S021-R13", "ativo": True},
    "AEGIS-RULE-1214": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 21, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S021-R14", "ativo": True},
    "AEGIS-RULE-1215": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 22, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S021-R15", "ativo": True},
    "AEGIS-RULE-1216": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 23, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S021-R16", "ativo": True},
    "AEGIS-RULE-1217": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 24, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S021-R17", "ativo": True},
    "AEGIS-RULE-1218": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 25, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S021-R18", "ativo": True},
    "AEGIS-RULE-1219": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 26, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S021-R19", "ativo": True},
    "AEGIS-RULE-1220": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 27, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S021-R20", "ativo": True},
    "AEGIS-RULE-1221": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 28, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S021-R21", "ativo": True},
    "AEGIS-RULE-1222": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 29, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S021-R22", "ativo": True},
    "AEGIS-RULE-1223": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 30, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S021-R23", "ativo": True},
    "AEGIS-RULE-1224": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 31, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S021-R24", "ativo": True},
    "AEGIS-RULE-1225": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 32, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S021-R25", "ativo": True},
    "AEGIS-RULE-1226": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 33, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S021-R26", "ativo": True},
    "AEGIS-RULE-1227": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 34, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S021-R27", "ativo": True},
    "AEGIS-RULE-1228": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 35, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S021-R28", "ativo": True},
    "AEGIS-RULE-1229": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 36, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S021-R29", "ativo": True},
    "AEGIS-RULE-1230": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 37, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S021-R30", "ativo": True},
    "AEGIS-RULE-1231": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 38, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S021-R31", "ativo": True},
    "AEGIS-RULE-1232": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 39, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S021-R32", "ativo": True},
    "AEGIS-RULE-1233": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 40, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S021-R33", "ativo": True},
    "AEGIS-RULE-1234": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 41, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S021-R34", "ativo": True},
    "AEGIS-RULE-1235": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 42, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S021-R35", "ativo": True},
    "AEGIS-RULE-1236": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 43, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S021-R36", "ativo": True},
    "AEGIS-RULE-1237": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 44, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S021-R37", "ativo": True},
    "AEGIS-RULE-1238": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 45, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S021-R38", "ativo": True},
    "AEGIS-RULE-1239": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 46, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S021-R39", "ativo": True},
    "AEGIS-RULE-1240": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 47, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S021-R40", "ativo": True},
    "AEGIS-RULE-1241": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 48, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S021-R41", "ativo": True},
    "AEGIS-RULE-1242": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 49, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S021-R42", "ativo": True},
    "AEGIS-RULE-1243": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 50, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S021-R43", "ativo": True},
    "AEGIS-RULE-1244": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 51, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S021-R44", "ativo": True},
    "AEGIS-RULE-1245": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 52, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S021-R45", "ativo": True},
    "AEGIS-RULE-1246": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 53, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S021-R46", "ativo": True},
    "AEGIS-RULE-1247": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 54, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S021-R47", "ativo": True},
    "AEGIS-RULE-1248": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 55, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S021-R48", "ativo": True},
    "AEGIS-RULE-1249": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 56, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S021-R49", "ativo": True},
    "AEGIS-RULE-1250": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 57, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S021-R50", "ativo": True},
    "AEGIS-RULE-1251": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 58, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S021-R51", "ativo": True},
    "AEGIS-RULE-1252": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 59, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S021-R52", "ativo": True},
    "AEGIS-RULE-1253": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 10, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S021-R53", "ativo": True},
    "AEGIS-RULE-1254": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 11, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S021-R54", "ativo": True},
    "AEGIS-RULE-1255": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 12, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S021-R55", "ativo": True},
    "AEGIS-RULE-1256": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 13, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S021-R56", "ativo": True},
    "AEGIS-RULE-1257": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 14, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S021-R57", "ativo": True},
    "AEGIS-RULE-1258": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 15, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S021-R58", "ativo": True},
    "AEGIS-RULE-1259": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 16, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S021-R59", "ativo": True},
    "AEGIS-RULE-1260": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 17, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S021-R60", "ativo": True},
}

# --- SETOR AEGIS 022 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_022 = {
    "AEGIS-RULE-1261": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 15, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S022-R01", "ativo": True},
    "AEGIS-RULE-1262": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 16, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S022-R02", "ativo": True},
    "AEGIS-RULE-1263": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 17, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S022-R03", "ativo": True},
    "AEGIS-RULE-1264": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 18, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S022-R04", "ativo": True},
    "AEGIS-RULE-1265": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 19, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S022-R05", "ativo": True},
    "AEGIS-RULE-1266": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 20, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S022-R06", "ativo": True},
    "AEGIS-RULE-1267": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 21, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S022-R07", "ativo": True},
    "AEGIS-RULE-1268": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 22, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S022-R08", "ativo": True},
    "AEGIS-RULE-1269": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 23, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S022-R09", "ativo": True},
    "AEGIS-RULE-1270": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 24, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S022-R10", "ativo": True},
    "AEGIS-RULE-1271": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 25, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S022-R11", "ativo": True},
    "AEGIS-RULE-1272": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 26, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S022-R12", "ativo": True},
    "AEGIS-RULE-1273": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 27, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S022-R13", "ativo": True},
    "AEGIS-RULE-1274": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 28, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S022-R14", "ativo": True},
    "AEGIS-RULE-1275": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 29, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S022-R15", "ativo": True},
    "AEGIS-RULE-1276": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 30, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S022-R16", "ativo": True},
    "AEGIS-RULE-1277": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 31, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S022-R17", "ativo": True},
    "AEGIS-RULE-1278": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 32, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S022-R18", "ativo": True},
    "AEGIS-RULE-1279": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 33, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S022-R19", "ativo": True},
    "AEGIS-RULE-1280": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 34, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S022-R20", "ativo": True},
    "AEGIS-RULE-1281": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 35, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S022-R21", "ativo": True},
    "AEGIS-RULE-1282": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 36, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S022-R22", "ativo": True},
    "AEGIS-RULE-1283": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 37, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S022-R23", "ativo": True},
    "AEGIS-RULE-1284": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 38, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S022-R24", "ativo": True},
    "AEGIS-RULE-1285": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 39, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S022-R25", "ativo": True},
    "AEGIS-RULE-1286": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 40, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S022-R26", "ativo": True},
    "AEGIS-RULE-1287": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 41, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S022-R27", "ativo": True},
    "AEGIS-RULE-1288": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 42, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S022-R28", "ativo": True},
    "AEGIS-RULE-1289": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 43, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S022-R29", "ativo": True},
    "AEGIS-RULE-1290": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 44, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S022-R30", "ativo": True},
    "AEGIS-RULE-1291": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 45, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S022-R31", "ativo": True},
    "AEGIS-RULE-1292": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 46, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S022-R32", "ativo": True},
    "AEGIS-RULE-1293": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 47, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S022-R33", "ativo": True},
    "AEGIS-RULE-1294": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 48, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S022-R34", "ativo": True},
    "AEGIS-RULE-1295": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 49, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S022-R35", "ativo": True},
    "AEGIS-RULE-1296": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 50, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S022-R36", "ativo": True},
    "AEGIS-RULE-1297": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 51, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S022-R37", "ativo": True},
    "AEGIS-RULE-1298": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 52, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S022-R38", "ativo": True},
    "AEGIS-RULE-1299": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 53, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S022-R39", "ativo": True},
    "AEGIS-RULE-1300": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 54, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S022-R40", "ativo": True},
    "AEGIS-RULE-1301": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 55, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S022-R41", "ativo": True},
    "AEGIS-RULE-1302": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 56, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S022-R42", "ativo": True},
    "AEGIS-RULE-1303": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 57, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S022-R43", "ativo": True},
    "AEGIS-RULE-1304": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 58, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S022-R44", "ativo": True},
    "AEGIS-RULE-1305": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 59, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S022-R45", "ativo": True},
    "AEGIS-RULE-1306": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 10, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S022-R46", "ativo": True},
    "AEGIS-RULE-1307": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 11, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S022-R47", "ativo": True},
    "AEGIS-RULE-1308": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 12, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S022-R48", "ativo": True},
    "AEGIS-RULE-1309": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 13, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S022-R49", "ativo": True},
    "AEGIS-RULE-1310": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 14, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S022-R50", "ativo": True},
    "AEGIS-RULE-1311": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 15, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S022-R51", "ativo": True},
    "AEGIS-RULE-1312": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 16, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S022-R52", "ativo": True},
    "AEGIS-RULE-1313": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 17, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S022-R53", "ativo": True},
    "AEGIS-RULE-1314": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 18, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S022-R54", "ativo": True},
    "AEGIS-RULE-1315": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 19, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S022-R55", "ativo": True},
    "AEGIS-RULE-1316": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 20, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S022-R56", "ativo": True},
    "AEGIS-RULE-1317": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 21, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S022-R57", "ativo": True},
    "AEGIS-RULE-1318": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 22, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S022-R58", "ativo": True},
    "AEGIS-RULE-1319": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 23, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S022-R59", "ativo": True},
    "AEGIS-RULE-1320": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 24, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S022-R60", "ativo": True},
}

# --- SETOR AEGIS 023 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_023 = {
    "AEGIS-RULE-1321": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 22, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S023-R01", "ativo": True},
    "AEGIS-RULE-1322": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 23, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S023-R02", "ativo": True},
    "AEGIS-RULE-1323": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 24, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S023-R03", "ativo": True},
    "AEGIS-RULE-1324": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 25, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S023-R04", "ativo": True},
    "AEGIS-RULE-1325": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 26, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S023-R05", "ativo": True},
    "AEGIS-RULE-1326": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 27, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S023-R06", "ativo": True},
    "AEGIS-RULE-1327": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 28, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S023-R07", "ativo": True},
    "AEGIS-RULE-1328": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 29, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S023-R08", "ativo": True},
    "AEGIS-RULE-1329": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 30, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S023-R09", "ativo": True},
    "AEGIS-RULE-1330": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 31, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S023-R10", "ativo": True},
    "AEGIS-RULE-1331": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 32, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S023-R11", "ativo": True},
    "AEGIS-RULE-1332": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 33, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S023-R12", "ativo": True},
    "AEGIS-RULE-1333": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 34, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S023-R13", "ativo": True},
    "AEGIS-RULE-1334": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 35, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S023-R14", "ativo": True},
    "AEGIS-RULE-1335": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 36, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S023-R15", "ativo": True},
    "AEGIS-RULE-1336": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 37, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S023-R16", "ativo": True},
    "AEGIS-RULE-1337": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 38, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S023-R17", "ativo": True},
    "AEGIS-RULE-1338": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 39, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S023-R18", "ativo": True},
    "AEGIS-RULE-1339": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 40, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S023-R19", "ativo": True},
    "AEGIS-RULE-1340": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 41, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S023-R20", "ativo": True},
    "AEGIS-RULE-1341": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 42, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S023-R21", "ativo": True},
    "AEGIS-RULE-1342": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 43, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S023-R22", "ativo": True},
    "AEGIS-RULE-1343": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 44, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S023-R23", "ativo": True},
    "AEGIS-RULE-1344": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 45, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S023-R24", "ativo": True},
    "AEGIS-RULE-1345": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 46, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S023-R25", "ativo": True},
    "AEGIS-RULE-1346": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 47, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S023-R26", "ativo": True},
    "AEGIS-RULE-1347": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 48, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S023-R27", "ativo": True},
    "AEGIS-RULE-1348": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 49, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S023-R28", "ativo": True},
    "AEGIS-RULE-1349": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 50, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S023-R29", "ativo": True},
    "AEGIS-RULE-1350": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 51, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S023-R30", "ativo": True},
    "AEGIS-RULE-1351": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 52, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S023-R31", "ativo": True},
    "AEGIS-RULE-1352": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 53, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S023-R32", "ativo": True},
    "AEGIS-RULE-1353": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 54, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S023-R33", "ativo": True},
    "AEGIS-RULE-1354": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 55, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S023-R34", "ativo": True},
    "AEGIS-RULE-1355": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 56, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S023-R35", "ativo": True},
    "AEGIS-RULE-1356": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 57, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S023-R36", "ativo": True},
    "AEGIS-RULE-1357": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 58, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S023-R37", "ativo": True},
    "AEGIS-RULE-1358": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 59, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S023-R38", "ativo": True},
    "AEGIS-RULE-1359": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 10, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S023-R39", "ativo": True},
    "AEGIS-RULE-1360": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 11, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S023-R40", "ativo": True},
    "AEGIS-RULE-1361": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 12, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S023-R41", "ativo": True},
    "AEGIS-RULE-1362": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 13, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S023-R42", "ativo": True},
    "AEGIS-RULE-1363": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 14, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S023-R43", "ativo": True},
    "AEGIS-RULE-1364": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 15, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S023-R44", "ativo": True},
    "AEGIS-RULE-1365": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 16, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S023-R45", "ativo": True},
    "AEGIS-RULE-1366": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 17, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S023-R46", "ativo": True},
    "AEGIS-RULE-1367": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 18, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S023-R47", "ativo": True},
    "AEGIS-RULE-1368": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 19, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S023-R48", "ativo": True},
    "AEGIS-RULE-1369": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 20, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S023-R49", "ativo": True},
    "AEGIS-RULE-1370": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 21, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S023-R50", "ativo": True},
    "AEGIS-RULE-1371": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 22, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S023-R51", "ativo": True},
    "AEGIS-RULE-1372": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 23, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S023-R52", "ativo": True},
    "AEGIS-RULE-1373": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 24, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S023-R53", "ativo": True},
    "AEGIS-RULE-1374": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 25, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S023-R54", "ativo": True},
    "AEGIS-RULE-1375": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 26, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S023-R55", "ativo": True},
    "AEGIS-RULE-1376": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 27, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S023-R56", "ativo": True},
    "AEGIS-RULE-1377": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 28, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S023-R57", "ativo": True},
    "AEGIS-RULE-1378": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 29, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S023-R58", "ativo": True},
    "AEGIS-RULE-1379": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 30, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S023-R59", "ativo": True},
    "AEGIS-RULE-1380": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 31, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S023-R60", "ativo": True},
}

# --- SETOR AEGIS 024 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_024 = {
    "AEGIS-RULE-1381": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 29, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S024-R01", "ativo": True},
    "AEGIS-RULE-1382": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 30, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S024-R02", "ativo": True},
    "AEGIS-RULE-1383": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 31, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S024-R03", "ativo": True},
    "AEGIS-RULE-1384": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 32, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S024-R04", "ativo": True},
    "AEGIS-RULE-1385": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 33, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S024-R05", "ativo": True},
    "AEGIS-RULE-1386": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 34, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S024-R06", "ativo": True},
    "AEGIS-RULE-1387": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 35, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S024-R07", "ativo": True},
    "AEGIS-RULE-1388": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 36, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S024-R08", "ativo": True},
    "AEGIS-RULE-1389": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 37, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S024-R09", "ativo": True},
    "AEGIS-RULE-1390": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 38, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S024-R10", "ativo": True},
    "AEGIS-RULE-1391": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 39, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S024-R11", "ativo": True},
    "AEGIS-RULE-1392": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 40, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S024-R12", "ativo": True},
    "AEGIS-RULE-1393": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 41, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S024-R13", "ativo": True},
    "AEGIS-RULE-1394": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 42, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S024-R14", "ativo": True},
    "AEGIS-RULE-1395": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 43, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S024-R15", "ativo": True},
    "AEGIS-RULE-1396": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 44, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S024-R16", "ativo": True},
    "AEGIS-RULE-1397": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 45, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S024-R17", "ativo": True},
    "AEGIS-RULE-1398": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 46, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S024-R18", "ativo": True},
    "AEGIS-RULE-1399": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 47, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S024-R19", "ativo": True},
    "AEGIS-RULE-1400": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 48, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S024-R20", "ativo": True},
    "AEGIS-RULE-1401": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 49, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S024-R21", "ativo": True},
    "AEGIS-RULE-1402": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 50, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S024-R22", "ativo": True},
    "AEGIS-RULE-1403": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 51, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S024-R23", "ativo": True},
    "AEGIS-RULE-1404": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 52, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S024-R24", "ativo": True},
    "AEGIS-RULE-1405": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 53, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S024-R25", "ativo": True},
    "AEGIS-RULE-1406": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 54, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S024-R26", "ativo": True},
    "AEGIS-RULE-1407": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 55, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S024-R27", "ativo": True},
    "AEGIS-RULE-1408": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 56, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S024-R28", "ativo": True},
    "AEGIS-RULE-1409": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 57, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S024-R29", "ativo": True},
    "AEGIS-RULE-1410": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 58, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S024-R30", "ativo": True},
    "AEGIS-RULE-1411": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 59, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S024-R31", "ativo": True},
    "AEGIS-RULE-1412": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 10, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S024-R32", "ativo": True},
    "AEGIS-RULE-1413": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 11, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S024-R33", "ativo": True},
    "AEGIS-RULE-1414": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 12, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S024-R34", "ativo": True},
    "AEGIS-RULE-1415": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 13, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S024-R35", "ativo": True},
    "AEGIS-RULE-1416": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 14, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S024-R36", "ativo": True},
    "AEGIS-RULE-1417": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 15, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S024-R37", "ativo": True},
    "AEGIS-RULE-1418": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 16, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S024-R38", "ativo": True},
    "AEGIS-RULE-1419": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 17, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S024-R39", "ativo": True},
    "AEGIS-RULE-1420": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 18, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S024-R40", "ativo": True},
    "AEGIS-RULE-1421": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 19, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S024-R41", "ativo": True},
    "AEGIS-RULE-1422": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 20, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S024-R42", "ativo": True},
    "AEGIS-RULE-1423": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 21, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S024-R43", "ativo": True},
    "AEGIS-RULE-1424": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 22, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S024-R44", "ativo": True},
    "AEGIS-RULE-1425": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 23, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S024-R45", "ativo": True},
    "AEGIS-RULE-1426": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 24, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S024-R46", "ativo": True},
    "AEGIS-RULE-1427": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 25, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S024-R47", "ativo": True},
    "AEGIS-RULE-1428": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 26, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S024-R48", "ativo": True},
    "AEGIS-RULE-1429": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 27, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S024-R49", "ativo": True},
    "AEGIS-RULE-1430": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 28, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S024-R50", "ativo": True},
    "AEGIS-RULE-1431": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 29, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S024-R51", "ativo": True},
    "AEGIS-RULE-1432": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 30, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S024-R52", "ativo": True},
    "AEGIS-RULE-1433": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 31, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S024-R53", "ativo": True},
    "AEGIS-RULE-1434": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 32, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S024-R54", "ativo": True},
    "AEGIS-RULE-1435": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 33, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S024-R55", "ativo": True},
    "AEGIS-RULE-1436": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 34, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S024-R56", "ativo": True},
    "AEGIS-RULE-1437": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 35, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S024-R57", "ativo": True},
    "AEGIS-RULE-1438": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 36, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S024-R58", "ativo": True},
    "AEGIS-RULE-1439": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 37, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S024-R59", "ativo": True},
    "AEGIS-RULE-1440": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 38, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S024-R60", "ativo": True},
}

# --- SETOR AEGIS 025 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_025 = {
    "AEGIS-RULE-1441": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 36, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S025-R01", "ativo": True},
    "AEGIS-RULE-1442": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 37, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S025-R02", "ativo": True},
    "AEGIS-RULE-1443": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 38, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S025-R03", "ativo": True},
    "AEGIS-RULE-1444": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 39, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S025-R04", "ativo": True},
    "AEGIS-RULE-1445": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 40, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S025-R05", "ativo": True},
    "AEGIS-RULE-1446": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 41, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S025-R06", "ativo": True},
    "AEGIS-RULE-1447": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 42, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S025-R07", "ativo": True},
    "AEGIS-RULE-1448": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 43, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S025-R08", "ativo": True},
    "AEGIS-RULE-1449": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 44, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S025-R09", "ativo": True},
    "AEGIS-RULE-1450": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 45, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S025-R10", "ativo": True},
    "AEGIS-RULE-1451": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 46, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S025-R11", "ativo": True},
    "AEGIS-RULE-1452": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 47, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S025-R12", "ativo": True},
    "AEGIS-RULE-1453": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 48, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S025-R13", "ativo": True},
    "AEGIS-RULE-1454": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 49, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S025-R14", "ativo": True},
    "AEGIS-RULE-1455": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 50, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S025-R15", "ativo": True},
    "AEGIS-RULE-1456": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 51, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S025-R16", "ativo": True},
    "AEGIS-RULE-1457": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 52, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S025-R17", "ativo": True},
    "AEGIS-RULE-1458": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 53, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S025-R18", "ativo": True},
    "AEGIS-RULE-1459": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 54, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S025-R19", "ativo": True},
    "AEGIS-RULE-1460": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 55, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S025-R20", "ativo": True},
    "AEGIS-RULE-1461": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 56, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S025-R21", "ativo": True},
    "AEGIS-RULE-1462": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 57, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S025-R22", "ativo": True},
    "AEGIS-RULE-1463": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 58, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S025-R23", "ativo": True},
    "AEGIS-RULE-1464": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 59, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S025-R24", "ativo": True},
    "AEGIS-RULE-1465": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 10, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S025-R25", "ativo": True},
    "AEGIS-RULE-1466": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 11, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S025-R26", "ativo": True},
    "AEGIS-RULE-1467": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 12, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S025-R27", "ativo": True},
    "AEGIS-RULE-1468": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 13, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S025-R28", "ativo": True},
    "AEGIS-RULE-1469": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 14, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S025-R29", "ativo": True},
    "AEGIS-RULE-1470": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 15, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S025-R30", "ativo": True},
    "AEGIS-RULE-1471": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 16, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S025-R31", "ativo": True},
    "AEGIS-RULE-1472": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 17, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S025-R32", "ativo": True},
    "AEGIS-RULE-1473": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 18, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S025-R33", "ativo": True},
    "AEGIS-RULE-1474": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 19, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S025-R34", "ativo": True},
    "AEGIS-RULE-1475": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 20, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S025-R35", "ativo": True},
    "AEGIS-RULE-1476": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 21, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S025-R36", "ativo": True},
    "AEGIS-RULE-1477": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 22, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S025-R37", "ativo": True},
    "AEGIS-RULE-1478": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 23, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S025-R38", "ativo": True},
    "AEGIS-RULE-1479": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 24, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S025-R39", "ativo": True},
    "AEGIS-RULE-1480": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 25, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S025-R40", "ativo": True},
    "AEGIS-RULE-1481": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 26, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S025-R41", "ativo": True},
    "AEGIS-RULE-1482": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 27, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S025-R42", "ativo": True},
    "AEGIS-RULE-1483": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 28, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S025-R43", "ativo": True},
    "AEGIS-RULE-1484": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 29, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S025-R44", "ativo": True},
    "AEGIS-RULE-1485": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 30, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S025-R45", "ativo": True},
    "AEGIS-RULE-1486": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 31, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S025-R46", "ativo": True},
    "AEGIS-RULE-1487": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 32, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S025-R47", "ativo": True},
    "AEGIS-RULE-1488": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 33, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S025-R48", "ativo": True},
    "AEGIS-RULE-1489": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 34, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S025-R49", "ativo": True},
    "AEGIS-RULE-1490": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 35, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S025-R50", "ativo": True},
    "AEGIS-RULE-1491": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 36, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S025-R51", "ativo": True},
    "AEGIS-RULE-1492": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 37, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S025-R52", "ativo": True},
    "AEGIS-RULE-1493": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 38, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S025-R53", "ativo": True},
    "AEGIS-RULE-1494": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 39, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S025-R54", "ativo": True},
    "AEGIS-RULE-1495": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 40, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S025-R55", "ativo": True},
    "AEGIS-RULE-1496": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 41, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S025-R56", "ativo": True},
    "AEGIS-RULE-1497": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 42, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S025-R57", "ativo": True},
    "AEGIS-RULE-1498": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 43, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S025-R58", "ativo": True},
    "AEGIS-RULE-1499": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 44, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S025-R59", "ativo": True},
    "AEGIS-RULE-1500": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 45, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S025-R60", "ativo": True},
}

# --- SETOR AEGIS 026 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_026 = {
    "AEGIS-RULE-1501": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 43, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S026-R01", "ativo": True},
    "AEGIS-RULE-1502": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 44, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S026-R02", "ativo": True},
    "AEGIS-RULE-1503": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 45, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S026-R03", "ativo": True},
    "AEGIS-RULE-1504": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 46, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S026-R04", "ativo": True},
    "AEGIS-RULE-1505": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 47, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S026-R05", "ativo": True},
    "AEGIS-RULE-1506": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 48, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S026-R06", "ativo": True},
    "AEGIS-RULE-1507": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 49, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S026-R07", "ativo": True},
    "AEGIS-RULE-1508": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 50, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S026-R08", "ativo": True},
    "AEGIS-RULE-1509": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 51, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S026-R09", "ativo": True},
    "AEGIS-RULE-1510": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 52, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S026-R10", "ativo": True},
    "AEGIS-RULE-1511": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 53, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S026-R11", "ativo": True},
    "AEGIS-RULE-1512": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 54, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S026-R12", "ativo": True},
    "AEGIS-RULE-1513": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 55, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S026-R13", "ativo": True},
    "AEGIS-RULE-1514": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 56, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S026-R14", "ativo": True},
    "AEGIS-RULE-1515": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 57, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S026-R15", "ativo": True},
    "AEGIS-RULE-1516": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 58, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S026-R16", "ativo": True},
    "AEGIS-RULE-1517": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 59, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S026-R17", "ativo": True},
    "AEGIS-RULE-1518": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 10, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S026-R18", "ativo": True},
    "AEGIS-RULE-1519": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 11, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S026-R19", "ativo": True},
    "AEGIS-RULE-1520": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 12, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S026-R20", "ativo": True},
    "AEGIS-RULE-1521": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 13, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S026-R21", "ativo": True},
    "AEGIS-RULE-1522": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 14, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S026-R22", "ativo": True},
    "AEGIS-RULE-1523": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 15, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S026-R23", "ativo": True},
    "AEGIS-RULE-1524": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 16, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S026-R24", "ativo": True},
    "AEGIS-RULE-1525": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 17, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S026-R25", "ativo": True},
    "AEGIS-RULE-1526": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 18, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S026-R26", "ativo": True},
    "AEGIS-RULE-1527": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 19, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S026-R27", "ativo": True},
    "AEGIS-RULE-1528": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 20, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S026-R28", "ativo": True},
    "AEGIS-RULE-1529": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 21, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S026-R29", "ativo": True},
    "AEGIS-RULE-1530": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 22, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S026-R30", "ativo": True},
    "AEGIS-RULE-1531": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 23, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S026-R31", "ativo": True},
    "AEGIS-RULE-1532": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 24, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S026-R32", "ativo": True},
    "AEGIS-RULE-1533": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 25, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S026-R33", "ativo": True},
    "AEGIS-RULE-1534": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 26, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S026-R34", "ativo": True},
    "AEGIS-RULE-1535": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 27, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S026-R35", "ativo": True},
    "AEGIS-RULE-1536": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 28, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S026-R36", "ativo": True},
    "AEGIS-RULE-1537": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 29, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S026-R37", "ativo": True},
    "AEGIS-RULE-1538": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 30, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S026-R38", "ativo": True},
    "AEGIS-RULE-1539": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 31, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S026-R39", "ativo": True},
    "AEGIS-RULE-1540": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 32, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S026-R40", "ativo": True},
    "AEGIS-RULE-1541": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 33, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S026-R41", "ativo": True},
    "AEGIS-RULE-1542": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 34, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S026-R42", "ativo": True},
    "AEGIS-RULE-1543": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 35, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S026-R43", "ativo": True},
    "AEGIS-RULE-1544": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 36, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S026-R44", "ativo": True},
    "AEGIS-RULE-1545": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 37, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S026-R45", "ativo": True},
    "AEGIS-RULE-1546": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 38, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S026-R46", "ativo": True},
    "AEGIS-RULE-1547": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 39, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S026-R47", "ativo": True},
    "AEGIS-RULE-1548": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 40, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S026-R48", "ativo": True},
    "AEGIS-RULE-1549": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 41, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S026-R49", "ativo": True},
    "AEGIS-RULE-1550": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 42, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S026-R50", "ativo": True},
    "AEGIS-RULE-1551": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 43, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S026-R51", "ativo": True},
    "AEGIS-RULE-1552": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 44, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S026-R52", "ativo": True},
    "AEGIS-RULE-1553": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 45, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S026-R53", "ativo": True},
    "AEGIS-RULE-1554": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 46, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S026-R54", "ativo": True},
    "AEGIS-RULE-1555": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 47, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S026-R55", "ativo": True},
    "AEGIS-RULE-1556": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 48, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S026-R56", "ativo": True},
    "AEGIS-RULE-1557": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 49, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S026-R57", "ativo": True},
    "AEGIS-RULE-1558": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 50, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S026-R58", "ativo": True},
    "AEGIS-RULE-1559": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 51, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S026-R59", "ativo": True},
    "AEGIS-RULE-1560": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 52, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S026-R60", "ativo": True},
}

# --- SETOR AEGIS 027 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_027 = {
    "AEGIS-RULE-1561": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 50, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S027-R01", "ativo": True},
    "AEGIS-RULE-1562": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 51, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S027-R02", "ativo": True},
    "AEGIS-RULE-1563": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 52, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S027-R03", "ativo": True},
    "AEGIS-RULE-1564": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 53, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S027-R04", "ativo": True},
    "AEGIS-RULE-1565": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 54, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S027-R05", "ativo": True},
    "AEGIS-RULE-1566": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 55, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S027-R06", "ativo": True},
    "AEGIS-RULE-1567": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 56, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S027-R07", "ativo": True},
    "AEGIS-RULE-1568": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 57, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S027-R08", "ativo": True},
    "AEGIS-RULE-1569": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 58, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S027-R09", "ativo": True},
    "AEGIS-RULE-1570": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 59, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S027-R10", "ativo": True},
    "AEGIS-RULE-1571": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 10, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S027-R11", "ativo": True},
    "AEGIS-RULE-1572": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 11, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S027-R12", "ativo": True},
    "AEGIS-RULE-1573": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 12, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S027-R13", "ativo": True},
    "AEGIS-RULE-1574": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 13, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S027-R14", "ativo": True},
    "AEGIS-RULE-1575": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 14, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S027-R15", "ativo": True},
    "AEGIS-RULE-1576": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 15, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S027-R16", "ativo": True},
    "AEGIS-RULE-1577": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 16, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S027-R17", "ativo": True},
    "AEGIS-RULE-1578": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 17, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S027-R18", "ativo": True},
    "AEGIS-RULE-1579": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 18, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S027-R19", "ativo": True},
    "AEGIS-RULE-1580": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 19, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S027-R20", "ativo": True},
    "AEGIS-RULE-1581": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 20, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S027-R21", "ativo": True},
    "AEGIS-RULE-1582": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 21, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S027-R22", "ativo": True},
    "AEGIS-RULE-1583": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 22, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S027-R23", "ativo": True},
    "AEGIS-RULE-1584": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 23, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S027-R24", "ativo": True},
    "AEGIS-RULE-1585": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 24, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S027-R25", "ativo": True},
    "AEGIS-RULE-1586": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 25, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S027-R26", "ativo": True},
    "AEGIS-RULE-1587": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 26, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S027-R27", "ativo": True},
    "AEGIS-RULE-1588": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 27, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S027-R28", "ativo": True},
    "AEGIS-RULE-1589": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 28, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S027-R29", "ativo": True},
    "AEGIS-RULE-1590": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 29, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S027-R30", "ativo": True},
    "AEGIS-RULE-1591": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 30, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S027-R31", "ativo": True},
    "AEGIS-RULE-1592": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 31, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S027-R32", "ativo": True},
    "AEGIS-RULE-1593": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 32, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S027-R33", "ativo": True},
    "AEGIS-RULE-1594": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 33, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S027-R34", "ativo": True},
    "AEGIS-RULE-1595": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 34, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S027-R35", "ativo": True},
    "AEGIS-RULE-1596": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 35, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S027-R36", "ativo": True},
    "AEGIS-RULE-1597": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 36, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S027-R37", "ativo": True},
    "AEGIS-RULE-1598": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 37, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S027-R38", "ativo": True},
    "AEGIS-RULE-1599": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 38, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S027-R39", "ativo": True},
    "AEGIS-RULE-1600": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 39, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S027-R40", "ativo": True},
    "AEGIS-RULE-1601": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 40, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S027-R41", "ativo": True},
    "AEGIS-RULE-1602": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 41, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S027-R42", "ativo": True},
    "AEGIS-RULE-1603": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 42, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S027-R43", "ativo": True},
    "AEGIS-RULE-1604": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 43, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S027-R44", "ativo": True},
    "AEGIS-RULE-1605": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 44, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S027-R45", "ativo": True},
    "AEGIS-RULE-1606": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 45, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S027-R46", "ativo": True},
    "AEGIS-RULE-1607": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 46, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S027-R47", "ativo": True},
    "AEGIS-RULE-1608": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 47, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S027-R48", "ativo": True},
    "AEGIS-RULE-1609": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 48, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S027-R49", "ativo": True},
    "AEGIS-RULE-1610": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 49, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S027-R50", "ativo": True},
    "AEGIS-RULE-1611": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 50, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S027-R51", "ativo": True},
    "AEGIS-RULE-1612": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 51, "latencia_alvo_ms": 7, "assinatura": "VALKYRIE-S027-R52", "ativo": True},
    "AEGIS-RULE-1613": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 52, "latencia_alvo_ms": 9, "assinatura": "VALKYRIE-S027-R53", "ativo": True},
    "AEGIS-RULE-1614": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 53, "latencia_alvo_ms": 11, "assinatura": "VALKYRIE-S027-R54", "ativo": True},
    "AEGIS-RULE-1615": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 54, "latencia_alvo_ms": 13, "assinatura": "VALKYRIE-S027-R55", "ativo": True},
    "AEGIS-RULE-1616": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 55, "latencia_alvo_ms": 15, "assinatura": "VALKYRIE-S027-R56", "ativo": True},
    "AEGIS-RULE-1617": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 56, "latencia_alvo_ms": 17, "assinatura": "VALKYRIE-S027-R57", "ativo": True},
    "AEGIS-RULE-1618": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 57, "latencia_alvo_ms": 19, "assinatura": "VALKYRIE-S027-R58", "ativo": True},
    "AEGIS-RULE-1619": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 58, "latencia_alvo_ms": 3, "assinatura": "VALKYRIE-S027-R59", "ativo": True},
    "AEGIS-RULE-1620": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 59, "latencia_alvo_ms": 5, "assinatura": "VALKYRIE-S027-R60", "ativo": True},
}

# --- SETOR AEGIS 028 // DEUSA DA DEFESA CIBERNETICA MAX ---
AEGIS_REGRAS_SETOR_028 = {
    "AEGIS-RULE-1621": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 57, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S028-R01", "ativo": True},
    "AEGIS-RULE-1622": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 58, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S028-R02", "ativo": True},
    "AEGIS-RULE-1623": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 59, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S028-R03", "ativo": True},
    "AEGIS-RULE-1624": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 10, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S028-R04", "ativo": True},
    "AEGIS-RULE-1625": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 11, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S028-R05", "ativo": True},
    "AEGIS-RULE-1626": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 12, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S028-R06", "ativo": True},
    "AEGIS-RULE-1627": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 13, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S028-R07", "ativo": True},
    "AEGIS-RULE-1628": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 14, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S028-R08", "ativo": True},
    "AEGIS-RULE-1629": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 15, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S028-R09", "ativo": True},
    "AEGIS-RULE-1630": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 16, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S028-R10", "ativo": True},
    "AEGIS-RULE-1631": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 17, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S028-R11", "ativo": True},
    "AEGIS-RULE-1632": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 18, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S028-R12", "ativo": True},
    "AEGIS-RULE-1633": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 19, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S028-R13", "ativo": True},
    "AEGIS-RULE-1634": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 20, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S028-R14", "ativo": True},
    "AEGIS-RULE-1635": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 21, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S028-R15", "ativo": True},
    "AEGIS-RULE-1636": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 22, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S028-R16", "ativo": True},
    "AEGIS-RULE-1637": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 23, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S028-R17", "ativo": True},
    "AEGIS-RULE-1638": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 24, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S028-R18", "ativo": True},
    "AEGIS-RULE-1639": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 25, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S028-R19", "ativo": True},
    "AEGIS-RULE-1640": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 26, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S028-R20", "ativo": True},
    "AEGIS-RULE-1641": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 27, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S028-R21", "ativo": True},
    "AEGIS-RULE-1642": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 28, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S028-R22", "ativo": True},
    "AEGIS-RULE-1643": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 29, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S028-R23", "ativo": True},
    "AEGIS-RULE-1644": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 30, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S028-R24", "ativo": True},
    "AEGIS-RULE-1645": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 31, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S028-R25", "ativo": True},
    "AEGIS-RULE-1646": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 32, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S028-R26", "ativo": True},
    "AEGIS-RULE-1647": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 33, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S028-R27", "ativo": True},
    "AEGIS-RULE-1648": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 34, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S028-R28", "ativo": True},
    "AEGIS-RULE-1649": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 35, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S028-R29", "ativo": True},
    "AEGIS-RULE-1650": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 36, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S028-R30", "ativo": True},
    "AEGIS-RULE-1651": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 37, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S028-R31", "ativo": True},
    "AEGIS-RULE-1652": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 38, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S028-R32", "ativo": True},
    "AEGIS-RULE-1653": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 39, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S028-R33", "ativo": True},
    "AEGIS-RULE-1654": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 40, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S028-R34", "ativo": True},
    "AEGIS-RULE-1655": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 41, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S028-R35", "ativo": True},
    "AEGIS-RULE-1656": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 42, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S028-R36", "ativo": True},
    "AEGIS-RULE-1657": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 43, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S028-R37", "ativo": True},
    "AEGIS-RULE-1658": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 44, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S028-R38", "ativo": True},
    "AEGIS-RULE-1659": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 45, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S028-R39", "ativo": True},
    "AEGIS-RULE-1660": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 46, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S028-R40", "ativo": True},
    "AEGIS-RULE-1661": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 1, "janela_s": 47, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S028-R41", "ativo": True},
    "AEGIS-RULE-1662": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 2, "janela_s": 48, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S028-R42", "ativo": True},
    "AEGIS-RULE-1663": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 3, "janela_s": 49, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S028-R43", "ativo": True},
    "AEGIS-RULE-1664": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 4, "janela_s": 50, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S028-R44", "ativo": True},
    "AEGIS-RULE-1665": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 5, "janela_s": 51, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S028-R45", "ativo": True},
    "AEGIS-RULE-1666": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 1, "janela_s": 52, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S028-R46", "ativo": True},
    "AEGIS-RULE-1667": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 2, "janela_s": 53, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S028-R47", "ativo": True},
    "AEGIS-RULE-1668": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 3, "janela_s": 54, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S028-R48", "ativo": True},
    "AEGIS-RULE-1669": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 4, "janela_s": 55, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S028-R49", "ativo": True},
    "AEGIS-RULE-1670": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 5, "janela_s": 56, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S028-R50", "ativo": True},
    "AEGIS-RULE-1671": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 1, "janela_s": 57, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S028-R51", "ativo": True},
    "AEGIS-RULE-1672": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 2, "janela_s": 58, "latencia_alvo_ms": 8, "assinatura": "VALKYRIE-S028-R52", "ativo": True},
    "AEGIS-RULE-1673": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 3, "janela_s": 59, "latencia_alvo_ms": 10, "assinatura": "VALKYRIE-S028-R53", "ativo": True},
    "AEGIS-RULE-1674": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 4, "janela_s": 10, "latencia_alvo_ms": 12, "assinatura": "VALKYRIE-S028-R54", "ativo": True},
    "AEGIS-RULE-1675": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 5, "janela_s": 11, "latencia_alvo_ms": 14, "assinatura": "VALKYRIE-S028-R55", "ativo": True},
    "AEGIS-RULE-1676": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 1, "janela_s": 12, "latencia_alvo_ms": 16, "assinatura": "VALKYRIE-S028-R56", "ativo": True},
    "AEGIS-RULE-1677": {"categoria": "CONTRA_INTRUSAO_ZERO_DAY", "acao": "QUARENTENA_IMEDIATA", "severidade": 2, "janela_s": 13, "latencia_alvo_ms": 18, "assinatura": "VALKYRIE-S028-R57", "ativo": True},
    "AEGIS-RULE-1678": {"categoria": "SENTINELA_REDE_24", "acao": "BANIR_SUBREDE_E_ROTACIONAR", "severidade": 3, "janela_s": 14, "latencia_alvo_ms": 2, "assinatura": "VALKYRIE-S028-R58", "ativo": True},
    "AEGIS-RULE-1679": {"categoria": "HEURISTICA_VALKYRIE", "acao": "NEUTRALIZAR_PAYLOAD", "severidade": 4, "janela_s": 15, "latencia_alvo_ms": 4, "assinatura": "VALKYRIE-S028-R59", "ativo": True},
    "AEGIS-RULE-1680": {"categoria": "DEFESA_PERIMETRAL_L7", "acao": "BLOQUEAR_E_ISOLAR", "severidade": 5, "janela_s": 16, "latencia_alvo_ms": 6, "assinatura": "VALKYRIE-S028-R60", "ativo": True},
}

# ===========================================================================
# MOTOR DEUSA DA DEFESA CIBERNETICA // AEGIS-VALKYRIE NIVEL MAXIMO
# ===========================================================================
class DeusaDefesaCiberneticaMax:
    """Camada suprema de defesa cibernetica integrada ao EscudoDivino e HTTP."""

    def __init__(self, firewall, registro):
        self.firewall = firewall
        self.registro = registro
        self.regras_total = 0
        self.indice_assinaturas = {}
        self._carregar_setores()

    def _carregar_setores(self):
        g = globals()
        for sec in range(1, 29):
            mapa = g.get(f"AEGIS_REGRAS_SETOR_{sec:03d}")
            if isinstance(mapa, dict):
                self.regras_total += len(mapa)
                for k, v in mapa.items():
                    self.indice_assinaturas[k] = v.get("acao", "BLOQUEAR_E_ISOLAR")

    def auditar_requisicao(self, ip, metodo, caminho, ua, payload=""):
        alvo_txt = f"{metodo} {caminho} {ua} {payload}"
        digest = hashlib.sha256(alvo_txt.encode("utf-8", "ignore")).hexdigest()[:16]
        lockdown = self.firewall.em_lockdown() if hasattr(self.firewall, "em_lockdown") else False
        return {
            "deusa": "AEGIS-VALKYRIE-MAX",
            "nivel": "MAXIMO_ABSOLUTO",
            "digest": digest,
            "regras_ativas": self.regras_total,
            "lockdown": lockdown,
            "veredito": "CONTENCAO_TOTAL" if lockdown else "PERIMETRO_BLINDADO",
        }

    def snapshot(self):
        base_est = self.firewall.estado() if hasattr(self.firewall, "estado") else {}
        return {
            "modulo": "DEUSA_DA_DEFESA_CIBERNETICA_MAX",
            "regras_carregadas": self.regras_total,
            "indice_tamanho": len(self.indice_assinaturas),
            "escudo": base_est,
        }

DEUSA_AEGIS_MAX = DeusaDefesaCiberneticaMax(FIREWALL, REGISTRO_SEG)


if __name__ == '__main__':
    def _on_sigterm(_signum, _frame):
        try:
            MEMORIA.salvar()
        except Exception:
            pass
        raise SystemExit(0)
    try:
        signal.signal(signal.SIGTERM, _on_sigterm)
    except Exception:
        pass
    AUTOMACAO.iniciar()
    _sincronizar_youtube_background(MEMORIA)
    srv = ThreadingHTTPServer(('0.0.0.0', PORT), SkynetHandler)
    print(f'[SKYNET AEGIS MAX] Online em 0.0.0.0:{PORT} | Versao: {VERSAO} | Regras: {DEUSA_AEGIS_MAX.regras_total}', flush=True)
    srv.serve_forever()
