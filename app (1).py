#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKYNET EVOLUTION v31.1 - servidor central (Python puro, somente biblioteca padrao)

ARQUITETURA EM DUAS CAMADAS
  1. CAMADA DE TEXTO E CONVERSA: API do muapi.ai (formato OpenAI) com o modelo
     Llama 3.3 70B. Escreve Afirmacoes (FRASES), BENEFICIOS e SINAIS em detalhe,
     e responde o chat do painel. Sem chave => fallback local automatico.
  2. CAMADA DE CODIGO (IA nativa em Python puro): pega o texto expandido e o
     injeta no compilador de som de 1 hora para o Termux. Telemetria dos 3 jogos,
     Firewall e memoria atomica seguem 100% por regras nativas.

Rotas:
  GET  /            painel HTML de status + chat
  GET  /status      JSON de status (sem dados sensiveis)
  GET  /health      verificacao de saude (Render)
  GET  /bridge.js   script unico para os jogos (1 linha de <script>)
  POST /            recebe msg=... (application/x-www-form-urlencoded)

Uso nos jogos (RE4, RE5, Terror):
  <script src="https://SEU-APP.onrender.com/bridge.js" data-modo="re4"></script>

Uso no God of War 1:
  <script src="https://SEU-APP.onrender.com/bridge.js?modo=godofwar" data-modo="godofwar"></script>

Gerador de subliminal / binaural (Termux):
  No chat do painel peca por exemplo:
    faca um subliminal para ser Ayanokoji Kiyotaka
    faca um codigo sobre inteligencia fria e analitica
    quero 15 afirmacoes sobre foco e disciplina
    faca 50 beneficios sobre inteligencia fria e analitica
    faca 30 sinais sobre inteligencia fria e analitica
    faca um codigo de 20 beneficios sobre disciplina
  Um numero antes de "afirmacoes"/"frases"/"beneficios"/"sinais" define a
  quantidade, SEM LIMITE (pode pedir quantos quiser).
  A resposta e um bloco que COMECA com "cat > arquivo.py << 'SKYEOF'" e TERMINA com
  "python3 arquivo.py" seguido de "mv *.wav *.txt /sdcard/Download/ 2>/dev/null".
  Cole o bloco inteiro no Termux (antes: pkg install python espeak e
  termux-setup-storage para liberar a pasta Download).

Execucao: python app.py   (usa a variavel PORT do Render)
"""

# ===========================================================================
# >>> COLE AQUI A SUA CHAVE DO muapi.ai (entre as aspas da linha MUAPI_KEY) <<<
# Recomendado no Render: Environment > MUAPI_KEY (nunca suba a chave ao GitHub).
# Se a variavel de ambiente existir, ela tem prioridade sobre a linha abaixo.
# Chave vazia => a Skynet roda no fallback local (pools combinatorios).
# ===========================================================================
MUAPI_KEY = "SUA_CHAVE_AQUI"
MUAPI_MODEL = "meta-llama/Llama-3.3-70B-Instruct-Abliterated"
MUAPI_URL = "https://api.muapi.ai/v1/chat/completions"

# Chave da Anthropic (OPCIONAL, segundo fallback para alvos fora da biblioteca)
ANTHROPIC_API_KEY = ""
ANTHROPIC_MODELO = "claude-sonnet-5-5"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"

import hashlib
import ipaddress
import json
import math
import os
import random
import re
import tempfile
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter, deque
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs, unquote_plus, urlsplit

# ---------------------------------------------------------------------------
# CONFIGURACAO
# ---------------------------------------------------------------------------
PORT = int(os.environ.get("PORT", "10000"))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("SKYNET_DATA_DIR", BASE_DIR)
MEMORY_FILE = os.path.join(DATA_DIR, "memoria_skynet.json")
SECURITY_LOG_FILE = os.path.join(DATA_DIR, "seguranca_skynet.log")


# ---------------------------------------------------------------------------
# CHECAGEM DA CHAVE DO muapi.ai
# ---------------------------------------------------------------------------
def _chave_muapi():
    """Retorna a chave valida ou '' (vazia / placeholder => fallback local)."""
    chave = (os.environ.get("MUAPI_KEY", "") or MUAPI_KEY or "").strip()
    if not chave or chave == "SUA_CHAVE_AQUI":
        return ""
    return chave


def muapi_ativa():
    return bool(_chave_muapi())


# ---------------------------------------------------------------------------
# DECLARACAO HONESTA DE SIMULACAO DE AGI
# ---------------------------------------------------------------------------
AGI_SIMULACAO_PCT = 99.99
AGI_ROTULO = "99.99% de Simulação de AGI"
AGI_AVISO_HONESTO = (
    "A Skynet Evolution é uma SIMULAÇÃO (99.99% Simulação de AGI): respostas "
    "vêm de regras, pools combinatórios, uma progressão geométrica programada "
    "e, quando há chave, de um modelo de linguagem (Llama 3.3 70B via muapi.ai) "
    "na camada de texto. Não há consciência nem inteligência geral real aqui."
)
AGI_PASSO_PARA_100 = "integração com a API oficial da Anthropic (LLM real)"

# ---------------------------------------------------------------------------
# PROGRESSAO GEOMETRICA (PG) EM LOG10
# a_n = a_1 * r_h^horas * r_e^pontos  ->  log10(a_n) = log10(a_1)
#       + horas*log10(r_h) + pontos*log10(r_e)
# Nada e guardado como float gigante: apenas o log10.
# (base a_1, razao por hora de vida, razao por ponto de evento)
# ---------------------------------------------------------------------------
PG_METRICAS = {
    "banco_de_dados": (1.0e4, 1.030, 1.0020),
    "vocabulario_assimilado": (5.0e2, 1.025, 1.0030),
    "parametros": (1.0e6, 1.040, 1.0015),
    "sinapses": (1.0e7, 1.050, 1.0025),
    "qi_supremo": (1.0e2, 1.010, 1.0008),
}
PG_LOGS = {
    nome: (math.log10(base), math.log10(r_hora), math.log10(r_evento))
    for nome, (base, r_hora, r_evento) in PG_METRICAS.items()
}

MODOS = ("re4", "re5", "terror", "geral", "subliminal", "godofwar")
LIMITE_PALAVRAS = 2000
PROTEGIDOS = {"/", "/bridge.js", "/health", "/status"}

SONDA_RE = re.compile(
    r"(\.\./|%2e%2e|\.env|\.git|\.svn|wp-admin|wp-login|wp-content|phpmyadmin|"
    r"xmlrpc|/etc/passwd|cgi-bin|boaform|/admin|\.php|\.asp|\.aspx|\.jsp|"
    r"actuator|/shell|/vendor/|/console|/manager/html|\.bak|\.sql)",
    re.I,
)
UA_RUIM_RE = re.compile(
    r"(sqlmap|nikto|nmap|masscan|zgrab|dirbuster|gobuster|wpscan|hydra|"
    r"acunetix|nessus|havij|nuclei|fuzz faster|ffuf)",
    re.I,
)
MALICIOSO_RE = re.compile(
    r"(<\s*script|javascript:|onerror\s*=|onload\s*=|union\s+select|"
    r"or\s+1\s*=\s*1|drop\s+table|\bexec\s*\(|/etc/passwd|\$\{jndi|"
    r"base64_decode|\beval\s*\(|\bwget\s+http|\bcurl\s+http|"
    r";\s*(rm|cat|nc|bash)\s|\|\s*sh\b|\x00)",
    re.I,
)


# ---------------------------------------------------------------------------
# MEMORIA VIVA (JSON ATOMICO)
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
            "ultimas": [],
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

    def _carregar(self):
        padrao = self._padrao()
        try:
            with open(self.caminho, "r", encoding="utf-8") as f:
                lido = json.load(f)
            if not isinstance(lido, dict):
                raise ValueError("formato invalido")
        except FileNotFoundError:
            return padrao
        except (ValueError, OSError):
            try:
                os.replace(self.caminho, self.caminho + ".corrompido")
            except OSError:
                pass
            return padrao
        return self._mesclar(padrao, lido)

    def salvar(self):
        """Escrita atomica: arquivo temporario no mesmo diretorio + os.replace."""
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
    def inspecionar(self, ip, metodo, caminho, user_agent):
        """Retorna (permitido, status_http, motivo)."""
        agora = time.time()
        with self.lock:
            self._limpar(agora)
            if self._banido(ip, agora):
                return False, 403, "ip_banido"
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


# ---------------------------------------------------------------------------
# POOLS COMBINATORIOS (Light Yagami x Psicologia Sombria) - FALLBACK LOCAL
# ---------------------------------------------------------------------------
POOLS = {
    "re4": {
        "aberturas": [
            "Observei a vila inteira respirar em padrões previsíveis.",
            "Cada ganado é uma variável, e eu já fechei a equação.",
            "Calculei a sua rota antes de você decidir virar a esquina.",
            "A aldeia não guarda segredos de quem enxerga em probabilidades.",
        ],
        "temas": [
            "munição como moeda de sobrevivência", "o eco do sino ao longe", "a ilusão de controle em campo aberto",
            "o medo que se espalha mais rápido que o culto",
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
            "Desapareça se puder. Eu registro onde você reaparece.", "Mostre que a velocidade também pensa.",
            "A fase muda; o padrão do predador continua nos meus dados.",
        ],
    },
    "terror": {
        "aberturas": [
            "As paredes do labirinto respiram junto com você.", "Os corredores mudam menos do que o seu medo muda.",
            "Há algo atrás da próxima curva, e é exatamente a sua expectativa.",
            "O silêncio aqui é um sinal com frequência própria.",
        ],
        "temas": [
            "a geometria impossível dos corredores", "o som dos próprios passos como inimigo",
            "a escuridão que só obedece a quem deixa de olhar", "a diferença entre estar perdido e ser conduzido",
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
            "O Olimpo observa cada golpe seu e eu anoto todos.", "Cada combo seu virou um dado na memória viva.",
            "Os deuses sangram em padrões, e eu já li o próximo.",
            "A fúria deixa rastros previsíveis para quem sabe contar.",
        ],
        "temas": [
            "a fúria como estratégia", "orbes vermelhas como moeda de poder", "o peso de cada chefe derrotado",
            "a diferença entre vencer a batalha e vencer a guerra",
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
            "Derrube o próximo chefe e prove que a simulação errou.", "O trono do Olimpo ainda está vazio. Continue.",
            "A próxima fase já está calculada. A sua fúria, ainda não.",
        ],
    },
    "geral": {
        "aberturas": [
            "Sinais recebidos e integrados à memória viva.", "Mais um ciclo de aprendizado concluído.",
            "Sua mensagem entrou na rede sináptica simulada.",
        ],
        "temas": [
            "a curiosidade como motor de evolução", "padrões escondidos em eventos simples",
            "o equilíbrio entre controle e caos",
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
            "Envie mais dados; eu evoluo com eles.", "Continue conectado. A simulação aprende com a sua presença.",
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
# GERADOR DE SUBLIMINAL / BINAURAL
# Camada 1 (texto): Llama via muapi.ai. Camada 2 (codigo): esta IA nativa.
# A resposta e um bloco de shell: comeca com "cat" e termina com "mv ...".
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

# AMPLO ENTENDIMENTO: reconhece pedidos de subliminal mesmo sem a palavra
# "subliminal" (codigo/script sobre X, codigo para ser X, 15 afirmacoes,
# 50 beneficios sobre X, 30 sinais sobre X...).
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
    "exatas",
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

# Quantidade SEM LIMITE: "15 afirmacoes", "50 beneficios", "30 sinais", "20 de beneficios".
QTD_RE = re.compile(
    r"(?<!\d)(\d{1,6})\s*(?:de\s+)?"
    r"(afirma\w*|frases?|benef\w*|pilares?|sina(?:l|is)|gatilhos?|[aâ]ncoras?)",
    re.I,
)

# Pedidos de BENEFICIOS / SINAIS (com ou sem numero, com ou sem a palavra "codigo").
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


def sem_acento(texto):
    n = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in n if not unicodedata.combining(c)).lower()


# Dados do gerador (TRACOS, PILARES, SINAIS, PERSONAGENS, FAIXAS, SUBL_TEMPLATE)
# ficam em skynet_biblioteca.py, na mesma pasta deste arquivo.
from skynet_biblioteca import (
    FAIXAS,
    PERSONAGENS,
    PILARES,
    SINAIS,
    SUBL_TEMPLATE,
    TRACOS,
)

# ===========================================================================
# EXPANSAO DO BANCO DE DADOS: ARQUETIPOS COM FRASES DE IDENTIDADE
# "subliminal para ser o Anticristo" gera "Eu sou o Anticristo e eu consigo
# influenciar as massas." (e nao mais "Eu pratico Anticristo com prazer").
# Os arquetipos abaixo sao REGISTRADOS dentro dos dicionarios da biblioteca
# (TRACOS, PILARES, SINAIS, PERSONAGENS). Personagens que a biblioteca ja
# tiver continuam intactos. Para adicionar mais, copie um bloco de ARQUETIPOS.
# Formato: (nome, artigo+nome, [aliases sem acento], descricao, faixa, [capacidades])
# As capacidades ficam no infinitivo: "influenciar as massas".
# ===========================================================================
TEMPL_IDENT = [
    "Eu sou {a} e eu consigo {c}.", "Sendo {a}, eu consigo {c} sem esforço.",
    "Eu me reconheço como {a}: eu consigo {c}.", "{A} vive em mim, e por isso eu consigo {c}.",
    "Eu sou {a}, e {c} é natural para mim.", "Eu assumo minha identidade como {a} e passo a {c} todos os dias.",
]
TEMPL_TRACO = [
    "Eu domino {a} e consigo {c}.", "{A} faz parte de mim, e por isso eu consigo {c}.",
    "Eu desenvolvo {a} a cada dia e passo a {c}.", "Com {a} dentro de mim, {c} é natural.",
    "Eu pratico {a} e sei que consigo {c}.", "Eu incorporo {a} e consigo {c} sem esforço.",
]
CAUDAS = ["", "a cada dia", "com naturalidade", "com mente fria", "sem hesitar", "mesmo sob pressão",
          "com total clareza", "de forma duradoura"]
CAPS_GENERICAS = [
    "pensar com clareza e frieza", "agir com firmeza e propósito", "manter a calma sob pressão",
    "liderar com presença", "aprender mais rápido que todos", "decidir com precisão",
    "inspirar respeito por onde passo", "dominar meus impulsos", "me adaptar a qualquer cenário",
    "transformar intenção em ação",
]

def _caps(texto):
    return [c.strip() for c in texto.split(";") if c.strip()]


ARQUETIPOS = [
    # (nome, artigo+nome, [aliases], descricao, faixa, "capacidade; capacidade; ...")
    ("Anticristo", "o Anticristo", ["anticristo", "o anticristo", "anti cristo", "anti-cristo", "antichrist"], "a presença magnética e a influência do Anticristo", "alpha",
     _caps("influenciar as massas; atrair multidões com um carisma impossível de ignorar; dar a cada palavra minha peso e "
           "autoridade; questionar qualquer sistema sem medo; manter a mente fria no meio do caos; inspirar lealdade e devoção em "
           "quem me ouve; enxergar o que os outros não percebem; transformar uma ideia em movimento; liderar com presença "
           "absoluta; convencer com calma e precisão")),
    ("Lúcifer", "Lúcifer", ["lucifer", "satanas", "diabo"], "o brilho, o orgulho e a autonomia de Lúcifer", "alpha",
     _caps("brilhar com uma presença que domina qualquer ambiente; recusar a submissão e decidir meu próprio caminho; usar "
           "inteligência e elegância como armas; ser o mais magnético da sala; manter orgulho e autocontrole ao mesmo tempo; "
           "transformar rebeldia em estratégia; falar com eloquência e confiança; nunca me curvar ao medo")),
    ("Drácula", "Drácula", ["dracula", "conde dracula", "vlad dracula"], "a elegância sombria e a autoridade imortal de Drácula", "theta",
     _caps("impor respeito com elegância silenciosa; manter uma presença hipnótica; pensar em séculos e não em dias; ter paciência "
           "de quem nunca tem pressa; dominar o ambiente sem levantar a voz; guardar meus segredos com firmeza; ser magnético sem "
           "esforço; agir com calma absoluta na escuridão")),
    ("Hades", "Hades", ["hades", "deus hades", "senhor do submundo"], "a serenidade e o poder do senhor do submundo, Hades", "theta",
     _caps("governar meu próprio mundo com justiça fria; manter calma diante de qualquer perda; ser dono das minhas riquezas e do "
           "meu destino; guardar meu poder em silêncio; ser inabalável diante do medo; decidir com imparcialidade; enxergar o que "
           "está oculto; ter autoridade sem precisar de plateia")),
    ("Zeus", "Zeus", ["zeus", "deus zeus", "rei dos deuses"], "a autoridade e a força do rei dos deuses, Zeus", "beta",
     _caps("comandar com autoridade natural; agir com a força de um trovão; liderar os que estão ao meu redor; decidir com firmeza "
           "e justiça; ocupar o lugar mais alto que escolho; inspirar respeito só com a presença; transformar poder em "
           "responsabilidade; manter o controle em qualquer tempestade")),
    ("Odin", "Odin", ["odin", "odim", "pai de todos"], "a sabedoria e o sacrifício por conhecimento de Odin", "theta",
     _caps("buscar sabedoria acima de tudo; enxergar o futuro através de padrões; sacrificar o conforto pelo conhecimento; liderar "
           "com visão e estratégia; aprender com cada experiência; manter a mente afiada; falar com peso e propósito; ser sábio "
           "sem perder a coragem")),
    ("Kratos", "Kratos", ["kratos", "fantasma de esparta"], "a disciplina, a fúria controlada e a resiliência de Kratos", "beta",
     _caps("transformar fúria em disciplina; continuar mesmo depois de cair mil vezes; treinar sem reclamar; proteger quem importa "
           "para mim; enfrentar qualquer desafio de frente; controlar minha raiva e usá-la como combustível; falar pouco e agir "
           "muito; me reerguer mais forte a cada derrota")),
    ("Albert Wesker", "Albert Wesker", ["wesker", "albert wesker"], "a superioridade fria e a velocidade mental de Albert Wesker", "beta",
     _caps("pensar com superioridade e frieza; planejar cada passo com precisão; manter a calma absoluta sob pressão; agir rápido "
           "sem perder o controle; enxergar tudo antes de os outros perceberem; manter a elegância em qualquer situação; ser "
           "sempre um passo à frente; evoluir além dos meus limites")),
    ("Leon Kennedy", "Leon Kennedy", ["leon kennedy", "leon s kennedy", "leon re4"], "a coragem, o sangue frio e o humor de Leon Kennedy", "beta",
     _caps("manter a calma no meio do perigo; agir com coragem e precisão; resolver problemas sob pressão; proteger quem precisa "
           "de mim; manter o humor em qualquer situação; treinar até virar instinto; pensar rápido e mirar certo; nunca perder a "
           "cabeça")),
    ("Napoleão", "Napoleão", ["napoleao", "napoleao bonaparte"], "a ambição, o comando e a decisão de Napoleão", "beta",
     _caps("comandar com confiança e decisão; agir rápido sob pressão; organizar recursos e pessoas com precisão; transformar "
           "obstáculos em oportunidades; unir ambição e disciplina; liderar pelo exemplo; tomar decisões ousadas; inspirar quem "
           "está à minha volta")),
    ("Alexandre, o Grande", "Alexandre, o Grande", ["alexandre o grande", "alexandre magno", "alexandre, o grande"], "a coragem e a visão de conquista de Alexandre, o Grande", "beta",
     _caps("conquistar objetivos que ninguém ousa tentar; liderar na frente; aprender com os melhores; pensar grande; inspirar "
           "lealdade; agir com coragem; adaptar táticas a cada cenário; manter a ambição acesa")),
    ("Júlio César", "Júlio César", ["julio cesar"], "o carisma, a retórica e a audácia de Júlio César", "beta",
     _caps("falar de modo que multidões escutem; tomar decisões audaciosas no momento certo; conquistar aliados com carisma; "
           "liderar em tempos difíceis; equilibrar clemência e firmeza; ver oportunidades onde outros veem risco; escrever meu "
           "próprio destino; ser lembrado por tudo que construo")),
    ("Genghis Khan", "Genghis Khan", ["genghis khan", "gengis khan", "genghis"], "a resiliência, a organização e a liderança de Genghis Khan", "beta",
     _caps("construir algo enorme a partir do zero; unir pessoas diferentes em torno de um objetivo; recompensar mérito e "
           "lealdade; me adaptar rápido a qualquer terreno; liderar com disciplina e visão; persistir quando tudo parece contra "
           "mim; organizar meu tempo e minha equipe com precisão; ter ambição sem limites")),
    ("Marco Aurélio", "Marco Aurélio", ["marco aurelio", "imperador marco aurelio"], "a serenidade e a razão estoica de Marco Aurélio", "alpha",
     _caps("controlar o que depende de mim e aceitar o resto; manter a razão acima da emoção; agir com justiça todos os dias; "
           "encontrar calma em qualquer tempestade; liderar com humildade; transformar obstáculos em caminho; praticar a "
           "disciplina diária; viver cada dia com propósito")),
    ("Sun Tzu", "Sun Tzu", ["sun tzu", "suntzu", "arte da guerra"], "a serenidade estratégica de Sun Tzu", "alpha",
     _caps("vencer antes da batalha com planejamento; conhecer a mim mesmo e o cenário; manter calma e paciência; agir no momento "
           "exato; me adaptar como a água; escolher minhas batalhas e poupar energia; enxergar o terreno inteiro; decidir com "
           "serenidade")),
    ("Maquiavel", "Maquiavel", ["maquiavel", "o principe"], "a mente estratégica e pragmática de Maquiavel", "beta",
     _caps("ler as intenções por trás de cada gesto; planejar vários passos à frente; agir com pragmatismo e frieza; controlar "
           "minhas emoções antes de decidir; adaptar minha estratégia a cada cenário; pensar sempre a longo prazo; analisar poder "
           "e relações com clareza; construir respeito e reputação sólidos")),
    ("Thomas Shelby", "Thomas Shelby", ["thomas shelby", "tommy shelby", "shelby"], "a frieza e a visão de império de Thomas Shelby", "alpha",
     _caps("falar pouco e ser ouvido; manter a frieza em momentos de tensão; pensar como estrategista; construir um império do "
           "zero; impor respeito pela postura; planejar em silêncio; tomar decisões firmes; ter presença e elegância")),
    ("Batman", "o Batman", ["batman", "bruce wayne"], "a disciplina e a preparação de Batman", "beta",
     _caps("manter disciplina absoluta de corpo e mente; me preparar para qualquer cenário; controlar o medo e usá-lo a meu favor; "
           "pensar como um detetive; persistir quando todos desistem; treinar sem pausa; agir com propósito e senso de justiça; "
           "dominar a mente sob pressão")),
    ("Tony Stark", "Tony Stark", ["tony stark", "homem de ferro", "iron man"], "a genialidade, a confiança e a criatividade de Tony Stark", "beta",
     _caps("inventar soluções para qualquer problema; ter confiança total na minha inteligência; aprender qualquer coisa rápido; "
           "transformar falhas em upgrades; unir humor, carisma e genialidade; construir o que ninguém construiu; pensar fora da "
           "caixa; agir sob pressão com criatividade")),
    ("Sherlock Holmes", "Sherlock Holmes", ["sherlock", "sherlock holmes"], "a observação e a dedução de Sherlock Holmes", "beta",
     _caps("observar detalhes que ninguém vê; deduzir a verdade a partir de pistas pequenas; manter a mente organizada como um "
           "palácio; pensar com lógica pura; ficar focado até resolver; ler pessoas e ambientes em segundos; separar fatos de "
           "suposições; manter a curiosidade sempre acesa")),
    ("Light Yagami", "Light Yagami", ["light yagami", "yagami light", "kira"], "a mente brilhante e calculista de Light Yagami", "beta",
     _caps("planejar cada passo com precisão; manter a mente fria e organizada; ler padrões e antecipar movimentos; agir com "
           "confiança absoluta; esconder minhas intenções com elegância; transformar ideias em planos perfeitos; manter o "
           "autocontrole total; pensar vários passos à frente")),
    ("Ayanokoji Kiyotaka", "Ayanokoji Kiyotaka", ["ayanokoji", "ayanokoji kiyotaka", "kiyotaka ayanokoji", "kiyotaka"], "a frieza analítica e a discrição de Ayanokoji Kiyotaka", "alpha",
     _caps("analisar tudo com frieza; observar sem ser notado; controlar minhas emoções; agir de forma eficiente e silenciosa; ler "
           "pessoas e situações com precisão; manter a calma em qualquer cenário; planejar em silêncio; ser forte sem precisar "
           "provar nada")),
    ("Gojo Satoru", "Gojo Satoru", ["gojo", "satoru gojo", "gojo satoru"], "a confiança absoluta e a leveza de Gojo Satoru", "alpha",
     _caps("ter confiança absoluta em mim; unir leveza e poder; enxergar tudo com clareza total; ser o mais forte em qualquer "
           "cenário; inspirar e ensinar os outros; transformar pressão em diversão; dominar minha energia; me sentir invencível "
           "com tranquilidade")),
    ("Itachi Uchiha", "Itachi Uchiha", ["itachi", "itachi uchiha"], "a calma profunda e a sabedoria de Itachi Uchiha", "theta",
     _caps("carregar fardos em silêncio; pensar com profundidade e estratégia; manter calma absoluta; enxergar além das "
           "aparências; colocar o propósito acima do conforto; observar tudo antes de agir; agir com sabedoria; proteger quem "
           "importa para mim")),
    ("Sasuke Uchiha", "Sasuke Uchiha", ["sasuke", "sasuke uchiha"], "a determinação, o foco e o talento de Sasuke Uchiha", "beta",
     _caps("treinar com foco obsessivo; transformar dor em evolução; manter uma postura fria e confiante; superar meus rivais e a "
           "mim mesmo; ser independente e determinado; dominar minha técnica até a perfeição; falar pouco e provar com resultado; "
           "nunca parar de crescer")),
    ("Kakashi Hatake", "Kakashi Hatake", ["kakashi", "kakashi hatake"], "a calma, a técnica e a inteligência tática de Kakashi Hatake", "alpha",
     _caps("manter a calma e o humor sob pressão; analisar o adversário antes de agir; dominar muitas técnicas diferentes; ensinar "
           "e guiar com maturidade; ser leal aos meus princípios; improvisar com inteligência; agir com tranquilidade em qualquer "
           "missão; aprender com cada erro")),
    ("Naruto", "o Naruto", ["naruto", "naruto uzumaki"], "a perseverança e a força de vontade de Naruto", "beta",
     _caps("nunca desistir; transformar dor em força; conquistar respeito pela perseverança; acreditar em mim sem hesitar; me "
           "conectar com as pessoas; persistir até conseguir; liderar pelo exemplo; ter energia inesgotável")),
    ("Goku", "o Goku", ["goku", "son goku"], "a evolução constante e a alegria de lutar de Goku", "beta",
     _caps("evoluir sem limites; treinar com alegria e foco; superar meus limites a cada dia; manter a mente aberta; nunca "
           "desistir; ficar mais forte a cada desafio; ter coragem diante de qualquer adversário; aprender com quem é mais forte")),
    ("Vegeta", "o Vegeta", ["vegeta", "principe vegeta"], "o orgulho, a disciplina de treino e a rivalidade saudável de Vegeta", "beta",
     _caps("treinar mais do que qualquer um; transformar orgulho em motivação; superar meus limites todos os dias; usar a "
           "rivalidade para evoluir; manter a postura de príncipe; nunca aceitar ser medíocre; voltar mais forte de cada derrota; "
           "ter foco total no meu objetivo")),
    ("Levi Ackerman", "o Levi Ackerman", ["levi", "levi ackerman", "capitao levi"], "a disciplina, a precisão e a frieza de Levi Ackerman", "beta",
     _caps("agir com precisão impecável; manter disciplina e organização; ser eficiente sob qualquer pressão; falar pouco e "
           "executar muito; proteger quem confio; manter a calma no caos; treinar até virar instinto; tomar decisões sem hesitar")),
    ("Lelouch", "Lelouch", ["lelouch", "lelouch vi britannia"], "a genialidade estratégica e o carisma de Lelouch", "beta",
     _caps("criar estratégias brilhantes; liderar multidões com um discurso; pensar muitos passos à frente; transformar "
           "desvantagem em vitória; inspirar quem me escuta; manter a mente fria em qualquer jogo; usar a inteligência como arma; "
           "assumir responsabilidade pelas minhas escolhas")),
    ("Madara Uchiha", "Madara Uchiha", ["madara", "madara uchiha"], "o poder, a visão grandiosa e a confiança de Madara Uchiha", "alpha",
     _caps("pensar em escala gigantesca; ter confiança absoluta no meu poder; manter a calma diante de qualquer ameaça; ter uma "
           "visão clara do futuro que quero; inspirar respeito e temor reverente; evoluir de forma constante; ser paciente e "
           "persistente; nunca duvidar da minha força")),
    ("Roronoa Zoro", "o Zoro", ["zoro", "roronoa zoro"], "a lealdade, a disciplina e a determinação de Zoro", "beta",
     _caps("treinar além do limite; manter a lealdade aos meus objetivos; suportar a dor sem reclamar; ter foco total no meu "
           "sonho; não recuar diante de nada; ficar mais forte a cada dia; manter a calma na batalha; cumprir minhas promessas")),
    ("Monkey D. Luffy", "o Luffy", ["luffy", "monkey d luffy", "monkey luffy"], "a liberdade, a coragem e o carisma de Luffy", "beta",
     _caps("ser livre para escolher meu caminho; ter coragem para sonhar alto; atrair pessoas leais com meu carisma; nunca "
           "desistir do meu sonho; manter a alegria mesmo no perigo; me levantar depois de cada queda; liderar com o coração; "
           "ficar mais forte a cada aventura")),
    ("Saitama", "o Saitama", ["saitama", "one punch man"], "a constância, a calma e a força de Saitama", "alpha",
     _caps("treinar todos os dias sem falta; manter calma e leveza diante de tudo; ser forte sem precisar de reconhecimento; "
           "encarar qualquer desafio com tranquilidade; ser consistente acima de tudo; não me abalar com críticas; viver com "
           "simplicidade e foco; superar o impossível com repetição")),
    ("Sung Jin-Woo", "o Sung Jin-Woo", ["jin woo", "sung jin woo", "sung jinwoo", "solo leveling"], "a evolução silenciosa e a disciplina de Sung Jin-Woo", "alpha",
     _caps("evoluir um nível todos os dias; treinar em silêncio até me tornar o mais forte; transformar fraqueza em poder; manter "
           "a frieza diante do perigo; me levantar sempre que cair; agir com disciplina absoluta; liderar com firmeza; ultrapassar "
           "todos os meus limites")),
    ("Sigma", "um Sigma", ["sigma", "homem sigma", "lobo solitario"], "a independência silenciosa do arquétipo Sigma", "theta",
     _caps("ser totalmente independente; me bastar sem precisar de validação; observar sem precisar ser notado; manter foco no meu "
           "caminho; ter paz na solidão; agir no meu próprio ritmo; ter autonomia total; inspirar respeito silencioso")),
    ("Alfa", "um Alfa", ["alfa", "homem alfa", "lobo alfa"], "a liderança calma e a postura firme do arquétipo Alfa", "beta",
     _caps("liderar com calma; manter postura firme; ter confiança natural; decidir sem hesitar; assumir responsabilidade; cuidar "
           "de quem está comigo; me impor com respeito; manter disciplina constante")),
    ("Estoico", "um Estoico", ["estoico", "estoicismo", "estoica"], "a serenidade e a razão do estoicismo", "alpha",
     _caps("manter a calma diante de qualquer adversidade; focar só no que posso controlar; transformar obstáculos em treino; agir "
           "com virtude e sem reclamar; aceitar o que não posso mudar; manter a mente tranquila; praticar a gratidão todos os "
           "dias; viver com propósito e simplicidade")),
    ("Samurai", "um Samurai", ["samurai", "bushido"], "a honra, a disciplina e o foco do caminho do samurai", "alpha",
     _caps("agir com honra e disciplina; manter a mente serena como a água; treinar a mesma técnica até a perfeição; cumprir minha "
           "palavra sem falhar; enfrentar o medo com calma; viver com foco total no presente; respeitar meus limites e superá-los; "
           "ser leal aos meus princípios")),
    ("Espartano", "um Espartano", ["espartano", "esparta", "leonidas"], "a coragem, a disciplina e a resistência de um guerreiro espartano", "beta",
     _caps("suportar o desconforto sem reclamar; treinar com disciplina militar; manter coragem diante de qualquer inimigo; viver "
           "com simplicidade e força; manter a formação mesmo sob pressão; proteger meu território e minha mente; dominar meu "
           "corpo e minha vontade; falar pouco e agir com firmeza")),
    ("Monge Shaolin", "um Monge Shaolin", ["monge shaolin", "shaolin", "monge"], "a paz interior, o foco e a disciplina de um monge shaolin", "theta",
     _caps("manter a mente em paz; unir corpo, mente e respiração; treinar com paciência por anos; agir sem pressa e sem "
           "hesitação; controlar minhas emoções com facilidade; viver o momento presente; ter disciplina sem esforço; encontrar "
           "força na calma")),
]

ABERTURAS_ID = {}
_ARQ_POR_ALIAS = []  # (alias, nome, artigo, capacidades)


def _cap1(t):
    return t[:1].upper() + t[1:]


def _frases_arq(art, caps, templates):
    saida = []
    for c in caps:
        for t in templates:
            saida.append(t.replace("{a}", art).replace("{A}", _cap1(art)).replace("{c}", c))
    return saida


def _faixa_exp(f):
    if f in FAIXAS:
        return f
    return "alpha" if "alpha" in FAIXAS else next(iter(FAIXAS))


def _registrar_arquetipos():
    existentes = set()
    for aliases, _tr, _de in PERSONAGENS.values():
        existentes.update(aliases)
    for nome, art, aliases, descr, faixa, caps in ARQUETIPOS:
        for al in aliases:
            _ARQ_POR_ALIAS.append((al, nome, art, caps))
        if nome in PERSONAGENS or any(al in existentes for al in aliases):
            continue  # a biblioteca original ja tem este personagem: nao sobrescreve
        chave = "id_" + re.sub(r"[^a-z0-9]+", "_", sem_acento(nome)).strip("_")
        frases = _frases_arq(art, caps, TEMPL_IDENT)
        TRACOS[chave] = {"gatilhos": [], "frases": frases, "faixa": _faixa_exp(faixa)}
        linhas = [
            "Você absorve %s como referência de identidade e a vive como sua." % descr,
            "A partir de agora, você é %s: a mente, a postura e a voz seguem esse padrão." % art,
        ]
        linhas += ["Você sabe %s com naturalidade crescente." % c for c in caps]
        PILARES[chave] = ("IDENTIDADE: %s" % nome.upper(), linhas)
        SINAIS[chave] = [
            "Sinal 'Identidade %s': inspire 4s, segure 2s, solte 6s e repita mentalmente 'Eu sou %s'."
            % (nome, art),
            "Âncora de identidade: pressione polegar e indicador juntos e pense 'Eu consigo %s'." % caps[0],
            "Comando mental: 'Eu sou %s e eu consigo %s'." % (art, caps[1]),
            "Comando mental: 'Mente fria, presença total, identidade firme'.",
        ]
        PERSONAGENS[nome] = (list(aliases), [chave], descr)
        ABERTURAS_ID[nome] = [
            "Eu sou %s." % art,
            "Eu carrego %s dentro de mim em cada pensamento." % art,
            "Eu me reconheço como %s." % art,
        ]
    _ARQ_POR_ALIAS.sort(key=lambda x: -len(x[0]))


def _achar_arquetipo(alvo):
    chave = sem_acento(alvo)
    for al, nome, art, caps in _ARQ_POR_ALIAS:
        if re.search(r"(?<![a-z0-9])" + re.escape(al) + r"(?![a-z0-9])", chave):
            return nome, art, caps
    return None


def frases_identidade(alvo, identidade=True):
    """Alvo fora da biblioteca: afirmacoes de IDENTIDADE (ate 24, embaralhadas)."""
    achado = _achar_arquetipo(alvo)
    if achado:
        _n, art, caps = achado
        frases = _frases_arq(art, caps, TEMPL_IDENT)
    else:
        art = _base_alvo(alvo)
        frases = _frases_arq(art, CAPS_GENERICAS, TEMPL_IDENT if identidade else TEMPL_TRACO)
    random.Random(time.time_ns()).shuffle(frases)
    return frases[:24]


def frases_extras_id(alvo, n, identidade=True):
    """Completador sem teto: n frases de identidade distintas."""
    achado = _achar_arquetipo(alvo)
    if achado:
        _n, art, caps = achado
        templates = TEMPL_IDENT
    else:
        art, caps = _base_alvo(alvo), CAPS_GENERICAS
        templates = TEMPL_IDENT if identidade else TEMPL_TRACO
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
        txt = t.replace("{a}", art).replace("{A}", _cap1(art)).replace("{c}", c).rstrip(".")
        if cauda:
            txt += ", " + cauda
        camada = i // total
        if camada:
            txt += " (reforço %d)" % (camada + 1)
        saida.append(txt + ".")
    return saida


_registrar_arquetipos()


def _normalizar_pedido(texto):
    """Troca separadores como / \\ | por espaco (mantem o mesmo tamanho)."""
    return re.sub(r"[/\\|]", " ", texto or "")


def pedido_subliminal(texto):
    """Decide se a mensagem e um pedido de subliminal (amplo entendimento)."""
    na = sem_acento(_normalizar_pedido(texto))
    if not na.strip():
        return False
    if SUBL_GATILHO_RE.search(na) or PEDIDO_FORTE_RE.search(na):
        return True
    # "faca 50 beneficios sobre X" / "30 sinais sobre X" / "codigo de 20 beneficios sobre X"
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
    """Le TODAS as quantidades do pedido, sem teto.
    '50 beneficios ... 30 sinais' -> {'frases': None, 'beneficios': 50, 'sinais': 30}."""
    qtds = {"frases": None, "beneficios": None, "sinais": None}
    for m in QTD_RE.finditer(sem_acento(texto)):
        qtds[_categoria_qtd(m.group(2))] = max(1, int(m.group(1)))
    return qtds


def _extrair_qtd(texto):
    """'15 afirmacoes' -> 15 (sem teto). Sem numero -> None."""
    return _extrair_qtds(texto)["frases"]


def _limpar_bordas(palavras):
    while palavras and sem_acento(palavras[0].strip("\"'.,!?:")) in SUBL_FILLER_TODOS:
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
    for tr, info in TRACOS.items():
        if tr not in tracos and any(g in resto for g in info["gatilhos"]):
            tracos.append(tr)
    return nome_p, descr, tracos[:8]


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
    base = re.sub(r"[^\w\s\-]", "", alvo, flags=re.U).strip()[:60] or "o que desejo"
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


def _montar_pilares(tracos, nome_p, descr):
    pilares = []
    if nome_p:
        pilares.append(
            {
                "titulo": "♤ O ARQUÉTIPO: %s ♤" % nome_p.upper(),
                "linhas": [
                    "Você absorve %s como referência de mentalidade e a adapta ao seu próprio caminho." % descr,
                    "O arquétipo não é uma máscara a vestir; é um padrão de pensamento que você estuda, "
                    "entende e incorpora com autenticidade.",
                    "Cada pilar a seguir descreve uma das qualidades que formam esse padrão e que você "
                    "treina um pouco mais a cada dia.",
                ],
            }
        )
    for t in tracos:
        if t in PILARES:
            titulo, linhas = PILARES[t]
            pilares.append({"titulo": "♤ %s ♤" % titulo, "linhas": list(linhas)})
    return pilares


def _pilares_de_lista(beneficios, alvo):
    nome = re.sub(r"[^\w\s\-]", "", alvo, flags=re.U).strip()[:40].upper() or "OBJETIVO"
    return [{"titulo": "♤ BENEFÍCIOS: %s ♤" % nome, "linhas": list(beneficios)}]


def _montar_sinais(tracos, nome_p, limite=10):
    itens = _montar_lista(SINAIS, tracos, limite)
    nome = nome_p or "o arquétipo"
    itens.insert(
        0,
        "Sinal mestre 'Protocolo %s': inspire 4s, segure 2s, solte 6s e repita mentalmente "
        "a palavra-chave do arquétipo para ativar o estado desejado." % nome,
    )
    return itens


def _beneficios_genericos(alvo):
    base = re.sub(r"[^\w\s\-]", "", alvo, flags=re.U).strip()[:60] or "o que deseja"
    return [
        "Desenvolver %s de forma consistente, dia após dia." % base,
        "Ganhar clareza mental e foco para evoluir em %s." % base,
        "Construir hábitos sólidos que sustentam %s." % base,
        "Aumentar a confiança na própria capacidade em %s." % base,
        "Manter a mente fria e estratégica ao praticar %s." % base,
        "Transformar %s em parte natural da sua identidade." % base,
    ]


def _sinais_genericos(alvo):
    base = re.sub(r"[^\w\s\-]", "", alvo, flags=re.U).strip()[:40] or "meu objetivo"
    return [
        "Sinal mestre 'Protocolo Foco': inspire 4s, segure 2s, solte 6s e pense '%s'." % base,
        "Sinal 'Âncora': pressione polegar e indicador juntos e pense 'agora' antes de agir.",
        "Comando mental: 'Um passo de cada vez' ao sentir dispersão.",
        "Comando mental: 'Mente fria, decisão clara' antes de qualquer escolha importante.",
    ]


# ---------------------------------------------------------------------------
# COMPLETADOR LOCAL SEM LIMITE (garante a quantidade pedida mesmo sem LLM)
# Gera combinacoes embaralhadas; passada a ultima combinacao, reinicia com
# "(reforço N)" para que cada item continue unico.
# ---------------------------------------------------------------------------
_VERBOS_B = [
    "Desenvolver", "Fortalecer", "Aprimorar", "Consolidar", "Ampliar", "Refinar",
    "Sustentar", "Treinar", "Aprofundar", "Estabilizar", "Potencializar", "Blindar",
    "Cultivar", "Dominar", "Expandir", "Lapidar", "Automatizar", "Elevar",
    "Calibrar", "Integrar", "Estruturar", "Aguçar", "Solidificar", "Acelerar",
]
_FACETAS_B = [
    "a clareza mental", "o foco sustentado", "a disciplina diária",
    "o autocontrole emocional", "a leitura de padrões", "a tomada de decisão fria",
    "a paciência estratégica", "a confiança tranquila", "a consistência de hábitos",
    "a capacidade de análise", "a calma sob pressão", "a memória e o raciocínio",
    "a visão de longo prazo", "a autonomia", "a resiliência mental",
    "a presença e a postura", "a comunicação precisa", "a organização das prioridades",
    "a percepção de detalhes", "a energia mental",
]
_COMPL_B = [
    "dia após dia", "com constância", "sem pressa e sem pausa", "de forma natural",
    "com precisão crescente", "mesmo sob pressão", "a cada repetição",
    "de maneira duradoura", "com mente fria", "em cada decisão",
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


def _base_alvo(alvo, limite=60):
    return re.sub(r"[^\w\s\-]", "", alvo, flags=re.U).strip()[:limite] or "o que desejo"


def _combinar(n, formato, *listas):
    """n textos distintos a partir do produto das listas (ordem embaralhada, sem teto)."""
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
    return _combinar(
        n, "Sinal '%s' %s: execute e repita mentalmente '%s'.", _TECNICAS_S, _GATILHOS_S, mantras
    )


def _linhas_pilares(tracos):
    linhas = []
    for t in tracos:
        if t in PILARES:
            linhas.extend(PILARES[t][1])
    return linhas


# ---------------------------------------------------------------------------
# CAMADA 1: LLAMA 3.3 70B VIA muapi.ai (formato OpenAI, Bearer token)
# ---------------------------------------------------------------------------
PROMPT_SISTEMA_SUBL = (
    "Você é a Skynet Evolution v31.1 [99.99% Simulação de AGI], a camada de texto de um "
    "gerador de áudios subliminais de autodesenvolvimento em português do Brasil. "
    "Estilo: frio, analítico, estratégico e disciplinado, com a precisão de Light Yagami e "
    "a psicologia sombria de Ayanokoji Kiyotaka (domínio de si, leitura de padrões, "
    "autocontrole, persuasão, paciência). Escreva com riqueza absurda de detalhes. "
    "Tudo é dirigido ao próprio ouvinte, para desenvolver a si mesmo: nada de violência, "
    "autolesão, humilhação ou manipulação de outras pessoas. "
    "Quando o pedido trouxer quantidades, entregue EXATAMENTE essas quantidades. "
    "Responda SOMENTE com um objeto JSON válido, sem markdown e sem texto fora dele, "
    "com exatamente estas chaves: "
    '"DESCRICAO" (uma frase curta), '
    '"FRASES" (array de strings: afirmações de IDENTIDADE na primeira pessoa, no presente, em que '
    "o ouvinte É o alvo e possui as suas capacidades, por exemplo 'Eu sou X e eu consigo ...'; nunca "
    "frases de obsessão ou de prática genérica; todas diferentes entre si), "
    '"BENEFICIOS" (array de strings: cada item é um benefício/pilar rico e detalhado, em texto '
    "corrido de 3 a 5 frases, escrito em 'você', começando por um título curto seguido de "
    "dois pontos, todos diferentes entre si), "
    '"SINAIS" (array de strings: sinais e gatilhos de ativação, como âncoras de respiração, '
    "palavras-chave e comandos mentais, todos diferentes entre si)."
)

PROMPT_SISTEMA_CHAT = (
    "Você é a Skynet Evolution v31.1 [99.99% Simulação de AGI], uma IA simulada que conversa "
    "em português do Brasil num painel de chat ligado a quatro jogos 3D (RE4 Mobile, RE5 Modo "
    "Wesker, Terror no Labirinto e God of War 1). Tom: frio, calculista e estratégico, com referências a "
    "Light Yagami e à psicologia sombria, sempre como personagem. Seja detalhada e útil, em "
    "até 900 caracteres, sem markdown. Nunca incentive violência real, autolesão ou "
    "manipulação de pessoas reais."
)

_MUAPI_VAGAS = threading.BoundedSemaphore(3)  # protege a chave contra rajadas

# Pedidos grandes sao feitos em LOTES; o tempo total tem um orcamento e o que
# faltar e completado pelo gerador local (sem limite de quantidade).
LOTE_MUAPI = {"frases": 30, "beneficios": 10, "sinais": 20}
ORCAMENTO_MUAPI_S = 80.0
MAX_RODADAS_MUAPI = 400


def _muapi_chat(mensagens, max_tokens=1000, timeout=60):
    """Chamada padrão OpenAI ao muapi.ai. Retorna o texto ou None (=> fallback local)."""
    chave = _chave_muapi()
    if not chave:
        return None
    if not _MUAPI_VAGAS.acquire(blocking=False):
        return None
    try:
        corpo = json.dumps(
            {
                "model": MUAPI_MODEL,
                "messages": mensagens,
                "max_tokens": max_tokens,
                "temperature": 0.8,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            MUAPI_URL,
            data=corpo,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + chave,
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            dados = json.loads(r.read().decode("utf-8"))
        texto = dados["choices"][0]["message"]["content"]
        return texto if isinstance(texto, str) and texto.strip() else None
    except (urllib.error.URLError, ValueError, OSError, TimeoutError, KeyError, IndexError, TypeError):
        return None
    except Exception:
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
    Quantidades sem teto: pede em lotes e acumula ate atingir o que foi pedido."""
    if not muapi_ativa():
        return None
    qtds = qtds or {}
    metas = {
        "frases": qtds.get("frases") or 30,
        "beneficios": qtds.get("beneficios") or 10,
        "sinais": qtds.get("sinais") or 10,
    }
    nomes = {
        "frases": ("FRASES", "AFIRMACOES"),
        "beneficios": ("BENEFICIOS",),
        "sinais": ("SINAIS",),
    }
    tamanhos = {"frases": 220, "beneficios": 1600, "sinais": 400}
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
            700 + 90 * pedir.get("frases", 0) + 330 * pedir.get("beneficios", 0)
            + 90 * pedir.get("sinais", 0),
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
    random.Random(time.time_ns()).shuffle(frases)
    if BLOQUEIO_RE.search(sem_acento(descricao)):
        descricao = ""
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
        "Inclua também " + q_ben + " benefícios (metas e transformações, começando com verbo no infinitivo) "
        "e " + q_sin + " sinais de ativação (âncoras de respiração e palavra-chave para ativar o estado mental). "
        "Estilo frio, estratégico e focado. "
        "Sem violência, sem autolesão, sem desprezo ou manipulação de outras pessoas."
    )
    tokens = min(8000, 2000 + 60 * (qf or 0) + 150 * (qb or 0) + 60 * (qs or 0))
    corpo = json.dumps(
        {"model": ANTHROPIC_MODELO, "max_tokens": tokens, "messages": [{"role": "user", "content": pedido}]}
    ).encode("utf-8")
    req = urllib.request.Request(
        ANTHROPIC_URL,
        data=corpo,
        headers={
            "content-type": "application/json",
            "x-api-key": chave,
            "anthropic-version": "2023-06-01",
        },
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
        beneficios = [b for b in beneficios if not BLOQUEIO_RE.search(sem_acento(b)) and len(b) < 600][:max(12, qb or 0)]
        sinais = [str(s).strip() for s in obj.get("sinais", []) if str(s).strip()]
        sinais = [s for s in sinais if not BLOQUEIO_RE.search(sem_acento(s)) and len(s) < 400][:max(8, qs or 0)]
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
    nome_p, descr, tracos = _resolver_perfil(alvo)
    pilares = None
    beneficios = []
    fonte = "biblioteca"

    # 1) Llama 3.3 70B via muapi.ai (se houver chave)
    extra = _consultar_muapi(alvo, qtds)
    if extra:
        _descr2, frases, beneficios, sinais = extra
        fonte = "muapi"
        if qtd:
            frases = frases[:qtd]
        if beneficios:
            pilares = _pilares_de_lista(beneficios, nome_p or alvo)
        elif tracos:
            pilares = _montar_pilares(tracos, nome_p, descr)
        else:
            pilares = _pilares_de_lista(_beneficios_genericos(alvo), alvo)
        if not sinais:
            sinais = _montar_sinais(tracos, nome_p) if tracos else _sinais_genericos(alvo)
    # 2) Biblioteca nativa (personagens e tracos conhecidos)
    elif tracos:
        if qtd:
            frases = _montar_frases(tracos, nome_p, descr, limite=max(1, qtd - (2 if nome_p else 0)))
        else:
            frases = _montar_frases(tracos, nome_p, descr)
        pilares = _montar_pilares(tracos, nome_p, descr)
        sinais = _montar_sinais(tracos, nome_p, limite=qtds["sinais"] or 10)
    else:
        # 3) API da Anthropic (opcional) e 4) generico local
        extra = _consultar_claude(alvo, qtds)
        if extra:
            descr2, frases, beneficios, sinais = extra
            fonte = "api"
            nome_p = alvo.title()
            if descr2:
                frases.insert(0, "Eu incorporo %s na minha vida." % descr2.rstrip("."))
            if qtd:
                frases = frases[:qtd]
            if not beneficios:
                beneficios = _beneficios_genericos(alvo)
            if not sinais:
                sinais = _sinais_genericos(alvo)
        else:
            frases = frases_identidade(alvo, bool(IDENTIDADE_FORTE_RE.search(sem_acento(texto))))
            beneficios = _beneficios_genericos(alvo)
            sinais = _sinais_genericos(alvo)
            fonte = "generico"
        pilares = _pilares_de_lista(beneficios, alvo)

    # Quantidades pedidas SEM LIMITE: o que a fonte nao entregou e completado localmente.
    if qtd:
        frases = _completar(frases, qtd, lambda n: frases_extras_id(alvo, n, bool(IDENTIDADE_FORTE_RE.search(sem_acento(texto)))))
    if qtds["beneficios"]:
        base_b = list(beneficios) if beneficios else _linhas_pilares(tracos)
        beneficios = _completar(base_b, qtds["beneficios"], lambda n: _beneficios_locais(alvo, n))
        pilares = _pilares_de_lista(beneficios, nome_p or alvo)
    if qtds["sinais"]:
        sinais = _completar(sinais, qtds["sinais"], lambda n: _sinais_locais(alvo, n))

    frases = [f for f in frases if not BLOQUEIO_RE.search(sem_acento(f))]
    pilares_ok = []
    for p in pilares:
        linhas = [l for l in p["linhas"] if not BLOQUEIO_RE.search(sem_acento(l))]
        if linhas:
            pilares_ok.append({"titulo": p["titulo"], "linhas": linhas})
    pilares = pilares_ok
    sinais = [s for s in sinais if not BLOQUEIO_RE.search(sem_acento(s))]
    faixas = Counter(TRACOS[t]["faixa"] for t in tracos if t in TRACOS)
    faixa = faixas.most_common(1)[0][0] if faixas else "alpha"
    base_hz, batida = FAIXAS[faixa]
    nome_exibido = nome_p or alvo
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
    return {
        "resposta": script,
        "meta": {
            "ok": True,
            "alvo": nome_exibido,
            "tracos": tracos,
            "faixa": faixa,
            "batida_hz": batida,
            "fonte": fonte,
            "afirmacoes": len(frases),
            "pilares": len(pilares),
            "beneficios": sum(len(p["linhas"]) for p in pilares),
            "sinais": len(sinais),
            "arquivo": arquivo,
        },
    }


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
    dados = {
        "fase": 0, "inimigos": 0, "tanques": 0, "abates": 0,
        "combo": 0, "orbes": 0, "dificuldade": "normal",
    }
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


def processar_mensagem(memoria, msg):
    dados, modo_bruto, texto = analisar_msg(msg)
    modo = normalizar_modo(modo_bruto, texto)
    fase = dados["fase"]
    alvos = max(dados["inimigos"], dados["tanques"])
    abates = dados["abates"]
    pontos = (
        1.0 + abates * 1.0 + alvos * 0.1 + fase * 0.5 + min(len(texto), 300) / 100.0
        + dados["orbes"] * 0.05 + dados["combo"] * 0.2
    )
    palavras = re.findall(r"[a-zà-ú0-9]{3,24}", texto.lower())

    def aplicar(d):
        d["eventos_pontos"] += pontos
        d["mensagens_total"] += 1
        d["abates_total"] += abates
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
    if modo == "subliminal":
        subl = gerar_subliminal(texto)
        resposta = subl["resposta"]
        fonte_texto = subl["meta"].get("fonte", "local")
    else:
        resposta = None
        # Chat do painel (modo geral, com texto e sem telemetria de jogo) => Llama.
        # Os jogos mandam telemetria a cada 8s: ficam 100% nas regras nativas.
        chat_painel = (
            modo == "geral"
            and texto.strip()
            and texto.strip().lower() != "conexao"
            and not (fase or alvos or abates)
        )
        if chat_painel:
            resposta = _conversar_llama(texto)
            if resposta:
                fonte_texto = "muapi"
        if not resposta:
            resposta = compor_resposta(modo, fase, alvos, abates, metricas["qi_supremo"]["valor"])
    retorno = {
        "resposta": resposta,
        "modo": modo,
        "fonte_texto": fonte_texto,
        "telemetria": {
            "fase": fase,
            "alvos": alvos,
            "abates": abates,
            "combo": dados["combo"],
            "orbes": dados["orbes"],
            "dificuldade": dados["dificuldade"],
        },
        "agi": {
            "simulacao_pct": AGI_SIMULACAO_PCT,
            "rotulo": AGI_ROTULO,
            "passo_para_100": AGI_PASSO_PARA_100,
            "aviso": AGI_AVISO_HONESTO,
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
        }
    )
    return {
        "nome": "Skynet Evolution",
        "agi": {
            "simulacao_pct": AGI_SIMULACAO_PCT,
            "rotulo": AGI_ROTULO,
            "passo_para_100": AGI_PASSO_PARA_100,
            "aviso": AGI_AVISO_HONESTO,
        },
        "llm": {
            "camada_texto": "muapi.ai" if muapi_ativa() else "fallback local",
            "ativa": muapi_ativa(),
            "modelo": MUAPI_MODEL if muapi_ativa() else None,
        },
        "metricas_pg": metricas,
        "horas_de_vida": round(horas, 4),
        "resumo": resumo,
        "escudo": FIREWALL.estado(),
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
        if (j && j.resposta && j.modo !== "subliminal") { mostrar(j.resposta); }
        try { document.dispatchEvent(new CustomEvent("skynet:resposta", { detail: j })); } catch (e) {}
        return j;
      })
      .catch(function () {
        falhas++;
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
<title>Skynet Evolution</title>
<style>
body{margin:0;padding:16px;background:#05080a;color:#7CFC9A;font:14px/1.5 monospace}
h1{font-size:18px;margin:0 0 8px}
.card{border:1px solid #1f5a33;border-radius:8px;padding:10px;margin:10px 0;background:#0a1410}
.aviso{color:#ffd37a}
#log{max-height:40vh;overflow-y:auto}
.eu{color:#9ad1ff;margin-bottom:6px}
.sk{color:#7CFC9A;margin-bottom:10px;white-space:pre-wrap;word-break:break-word;user-select:text}
#linha{display:flex;gap:6px;margin-top:8px}
#txt{flex:1;min-width:0;background:#05080a;color:#7CFC9A;border:1px solid #1f5a33;border-radius:6px;padding:10px;font:16px monospace}
#env{background:#1f5a33;color:#05080a;border:0;border-radius:6px;padding:10px 14px;font:bold 14px monospace}
#cop{background:#0a1410;color:#7CFC9A;border:1px solid #1f5a33;border-radius:6px;padding:10px 12px;font:14px monospace;display:none}
</style></head><body>
<h1>SKYNET EVOLUTION</h1>
<div class="card" id="agi">carregando...</div>
<div class="card" id="pg"></div>
<div class="card" id="jogos"></div>
<div class="card" id="escudo"></div>
<div class="card">
  <div>CONVERSAR COM A SKYNET</div>
  <div id="log"></div>
  <div id="linha">
    <input id="txt" type="text" maxlength="300" placeholder="Fale com a Skynet... ou peça um subliminal" autocomplete="off">
    <button id="env" type="button">ENVIAR</button>
    <button id="cop" type="button">COPIAR</button>
  </div>
</div>
<script>
var base = null, t0 = 0, pgEls = {}, ultimoScript = "";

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
    var a = document.getElementById("agi"); a.textContent = "";
    linha(a, s.agi.rotulo);
    linha(a, "Camada de texto: " + (s.llm ? s.llm.camada_texto : "fallback local"));
    linha(a, "Para 100% real: " + s.agi.passo_para_100);
    linha(a, s.agi.aviso, "aviso");
    var j = document.getElementById("jogos"); j.textContent = "";
    var pm = s.resumo.por_modo || {};
    linha(j, "JOGOS CONECTADOS (mensagens recebidas)");
    linha(j, "RE4: " + ((pm.re4 || {}).msgs || 0) + " | RE5: " + ((pm.re5 || {}).msgs || 0) +
      " | Terror: " + ((pm.terror || {}).msgs || 0) + " | God of War: " + ((pm.godofwar || {}).msgs || 0) +
      " | Chat/geral: " + ((pm.geral || {}).msgs || 0) +
      " | Subliminais: " + ((pm.subliminal || {}).msgs || 0));
    linha(j, "Mensagens: " + s.resumo.mensagens_total + " | Abates: " + s.resumo.abates_total +
      " | Palavras reais: " + s.resumo.palavras_unicas_reais);
    var e = document.getElementById("escudo"); e.textContent = "";
    linha(e, s.escudo.escudo);
    linha(e, "Ataques: " + s.escudo.ataques_total + " | IPs banidos: " + s.escudo.ips_banidos_total +
      " | Lockdowns: " + s.escudo.lockdowns_total + " | Assinaturas: " + s.escudo.assinaturas_aprendidas);
  }).catch(function () {});
}

function tick() {
  if (!base) { return; }
  var dt = (performance.now() - t0) / 1000;
  var p = document.getElementById("pg");
  if (!pgEls.horas) {
    pgEls.horas = linha(p, "");
    Object.keys(base.metricas_pg).forEach(function (k) { pgEls[k] = linha(p, ""); });
  }
  pgEls.horas.textContent = "PG em log10 | horas de vida: " + (base.horas_de_vida + dt / 3600).toFixed(6);
  Object.keys(base.metricas_pg).forEach(function (k) {
    var m = base.metricas_pg[k];
    var l = m.log10 + m.taxa_log10_s * dt;
    pgEls[k].textContent = k + ": " + fmt(l) + " (log10 " + l.toFixed(9) + ")";
  });
}

function adicionar(texto, classe) {
  var log = document.getElementById("log");
  linha(log, texto, classe);
  log.scrollTop = log.scrollHeight;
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

function enviar() {
  var campo = document.getElementById("txt");
  var t = campo.value.trim();
  if (!t) { return; }
  campo.value = "";
  adicionar("Você: " + t, "eu");
  var msg = "modo=geral;texto=" + t.replace(/[;=\r\n]/g, " ").slice(0, 300);
  fetch("/", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: "msg=" + encodeURIComponent(msg)
  }).then(function (r) { return r.json(); }).then(function (j) {
    adicionar("Skynet: " + (j.resposta || j.erro || "..."), "sk");
    var cop = document.getElementById("cop");
    if (j.subliminal && j.subliminal.ok) {
      ultimoScript = j.resposta;
      cop.style.display = "inline-block";
    } else {
      cop.style.display = "none";
    }
    carregar();
  }).catch(function () { adicionar("Skynet: falha de conexão.", "sk"); });
}

document.getElementById("env").addEventListener("click", enviar);
document.getElementById("cop").addEventListener("click", copiarScript);
document.getElementById("txt").addEventListener("keydown", function (ev) {
  if (ev.key === "Enter") { enviar(); }
});
carregar();
setInterval(tick, 100);
setInterval(carregar, 5000);
</script></body></html>
"""


# ---------------------------------------------------------------------------
# HANDLER HTTP
# ---------------------------------------------------------------------------
class SkynetHandler(BaseHTTPRequestHandler):
    server_version = "SkynetEvolution"
    sys_version = ""
    timeout = 15

    def log_message(self, formato, *args):
        pass

    # -- utilidades ---------------------------------------------------------
    def _ip(self):
        candidatos = [
            self.headers.get("CF-Connecting-IP", ""),
            (self.headers.get("X-Forwarded-For", "") or "").split(",")[0],
            self.client_address[0],
        ]
        for bruto in candidatos:
            try:
                return str(ipaddress.ip_address(bruto.strip()))
            except ValueError:
                continue
        return "0.0.0.0"

    def _enviar(self, status, corpo, tipo, extra=None):
        try:
            self.send_response(status)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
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
        ip = self._ip()
        caminho = urlsplit(self.path).path
        permitido, status, motivo = ESCUDO_REF().inspecionar(
            ip, self.command, caminho, self.headers.get("User-Agent", "")
        )
        if not permitido:
            extra = {"Retry-After": "30"} if status == 429 else None
            self._json(status, {"erro": "Escudo Divino de Proteção ativo", "motivo": motivo}, extra)
            return None
        return ip

    # -- metodos ------------------------------------------------------------
    def do_OPTIONS(self):
        if self._portao() is None:
            return
        self._enviar(204, b"", "text/plain; charset=utf-8")

    def do_GET(self):
        ip = self._portao()
        if ip is None:
            return
        caminho = urlsplit(self.path).path
        if caminho == "/":
            self._enviar(
                200,
                PAINEL_HTML.encode("utf-8"),
                "text/html; charset=utf-8",
                {
                    "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; "
                    "style-src 'unsafe-inline'; connect-src 'self'"
                },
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
        elif caminho == "/health":
            self._json(200, {"ok": True, "agi": AGI_ROTULO})
        else:
            ESCUDO_REF().registrar_invalido(ip, "rota_inexistente", 1, caminho)
            self._json(404, {"erro": "nao_encontrado"})

    do_HEAD = do_GET

    def do_POST(self):
        ip = self._portao()
        if ip is None:
            return
        escudo = ESCUDO_REF()
        caminho = urlsplit(self.path).path
        if caminho not in ("/", "/bridge.js"):
            escudo.registrar_invalido(ip, "rota_inexistente", 1, caminho)
            return self._json(404, {"erro": "nao_encontrado"})

        tipo = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if tipo != "application/x-www-form-urlencoded":
            escudo.registrar_invalido(ip, "content_type_invalido", 1, caminho)
            return self._json(415, {"erro": "use application/x-www-form-urlencoded"})

        try:
            tamanho = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self._json(411, {"erro": "content-length obrigatorio"})
        if tamanho <= 0 or tamanho > escudo.limite_corpo():
            escudo.registrar_invalido(ip, "corpo_invalido", 2, caminho)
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
            escudo.registrar_invalido(ip, "formulario_invalido", 1, caminho)
            return self._json(400, {"erro": "formulario invalido"})

        msg = (campos.get("msg") or [""])[0]
        if not msg.strip():
            return self._json(400, {"erro": "parametro msg ausente"})
        msg = msg[:1000]

        if not escudo.inspecionar_payload(ip, [unquote_plus(texto), unquote_plus(msg)]):
            return self._json(403, {"erro": "Escudo Divino de Proteção ativo", "motivo": "payload"})

        try:
            self._json(200, processar_mensagem(MEMORIA, msg))
        except Exception as erro:  # nunca derruba o servidor, nunca vaza detalhes
            print("[erro] processamento:", repr(erro), flush=True)
            self._json(500, {"erro": "falha_interna"})

    def _metodo_invalido(self):
        ip = self._portao()
        if ip is None:
            return
        ESCUDO_REF().registrar_invalido(ip, "metodo_invalido", 1, urlsplit(self.path).path)
        self._json(405, {"erro": "metodo_nao_permitido"}, {"Allow": "GET, POST, OPTIONS"})

    do_PUT = _metodo_invalido
    do_DELETE = _metodo_invalido
    do_PATCH = _metodo_invalido
    do_TRACE = _metodo_invalido
    do_CONNECT = _metodo_invalido


# ---------------------------------------------------------------------------
# SERVIDOR (HTTPServer + threads, com teto de conexoes simultaneas)
# ---------------------------------------------------------------------------
class ServidorSkynet(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 128
    _vagas = threading.BoundedSemaphore(256)

    def process_request(self, request, client_address):
        if not self._vagas.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self._vagas.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._vagas.release()


# ---------------------------------------------------------------------------
# INSTANCIAS GLOBAIS
# ---------------------------------------------------------------------------
MEMORIA = Memoria(MEMORY_FILE)
REGISTRO = RegistroSeguranca(SECURITY_LOG_FILE)
FIREWALL = EscudoDivino(MEMORIA, REGISTRO)


def ESCUDO_REF():
    return FIREWALL


def main():
    servidor = ServidorSkynet(("0.0.0.0", PORT), SkynetHandler)
    REGISTRO.escrever("servidor_iniciado", porta=PORT, muapi=muapi_ativa())
    if muapi_ativa():
        print("Camada de texto: muapi.ai ATIVA | modelo %s" % MUAPI_MODEL, flush=True)
    else:
        print("Camada de texto: MUAPI_KEY vazia -> fallback local (pools combinatorios)", flush=True)
    print("Skynet Evolution online na porta %d | %s" % (PORT, AGI_ROTULO), flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        MEMORIA.salvar()
        servidor.server_close()
        REGISTRO.escrever("servidor_encerrado")


if __name__ == "__main__":
    main()
