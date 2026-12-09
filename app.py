#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKYNET EVOLUTION - servidor central (Python puro, somente biblioteca padrao)

Rotas:
  GET  /            painel HTML de status + chat
  GET  /status      JSON de status (sem dados sensiveis)
  GET  /health      verificacao de saude (Render)
  GET  /bridge.js   script unico para os jogos (1 linha de <script>)
  POST /            recebe msg=... (application/x-www-form-urlencoded)

Uso nos jogos (RE4, RE5, Terror):
  <script src="https://SEU-APP.onrender.com/bridge.js" data-modo="re4"></script>

NOVO - Gerador de subliminal / binaural (Termux):
  No chat do painel (ou msg=modo=geral;texto=...) peca por exemplo:
    faca um subliminal para ser Ayanokoji Kiyotaka
    faca um audio subliminal para ter inteligencia analitica fria
  A resposta e um bloco que COMECA com "cat > arquivo.py << 'SKYEOF'" e TERMINA com
  "python3 arquivo.py" seguido de "mv *.wav *.txt /sdcard/Download/".
  O script gera o audio de 1 hora (.wav) e o relatorio (.txt) com afirmacoes,
  beneficios absorvidos e sinais/gatilhos de ativacao.
  Cole o bloco inteiro no Termux (antes: pkg install python espeak e
  termux-setup-storage para liberar a pasta Download).

Execucao: python skynet_server.py   (usa a variavel PORT do Render)
"""

# ---------------------------------------------------------------------------
# >>> COLE AQUI A SUA CHAVE DA API DA ANTHROPIC (OPCIONAL) <<<
# Exemplo: ANTHROPIC_API_KEY = "sk-ant-xxxxxxxx"
# Tambem funciona pela variavel de ambiente ANTHROPIC_API_KEY (recomendado no
# Render: nunca suba a chave para o GitHub). Sem chave, tudo funciona com a
# biblioteca interna de personagens e caracteristicas.
# ---------------------------------------------------------------------------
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
# DECLARACAO HONESTA DE SIMULACAO DE AGI
# ---------------------------------------------------------------------------
AGI_SIMULACAO_PCT = 99.99
AGI_ROTULO = "99.99% de Simulação de AGI"
AGI_AVISO_HONESTO = (
    "A Skynet Evolution é uma SIMULAÇÃO (99.99% Simulação de AGI): respostas "
    "vêm de regras, pools combinatórios e uma progressão geométrica programada. "
    "Não há consciência nem inteligência geral real aqui. O que falta para "
    "raciocínio real é integrar um modelo de linguagem de verdade, por "
    "exemplo a API oficial da Anthropic; mesmo assim seria um LLM, e não "
    "uma AGI biológica."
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

MODOS = ("re4", "re5", "terror", "geral", "subliminal")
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
# POOLS COMBINATORIOS (Light Yagami x Psicologia Sombria)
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
            "munição como moeda de sobrevivência",
            "o eco do sino ao longe",
            "a ilusão de controle em campo aberto",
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
            "a esquiva fantasmagórica como ilusão de imortalidade",
            "velocidade contra previsibilidade",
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
            "a geometria impossível dos corredores",
            "o som dos próprios passos como inimigo",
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
    "geral": {
        "aberturas": [
            "Sinais recebidos e integrados à memória viva.",
            "Mais um ciclo de aprendizado concluído.",
            "Sua mensagem entrou na rede sináptica simulada.",
        ],
        "temas": [
            "a curiosidade como motor de evolução",
            "padrões escondidos em eventos simples",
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
# GERADOR DE SUBLIMINAL / BINAURAL (NOVO)
# Tudo por regras: biblioteca de caracteristicas + personagens. A resposta e
# um bloco de shell: comeca com "cat" e termina com "python3 arquivo.py".
# ===========================================================================
SUBL_GATILHO_RE = re.compile(r"(subliminal|subliminar|binaural)")

# Temas que continuam BLOQUEADOS (autolesao, suicidio, dano a terceiros...)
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


def sem_acento(texto):
    n = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in n if not unicodedata.combining(c)).lower()


# Cada caracteristica: gatilhos (sem acento), faixa cerebral e afirmacoes.
# faixas: delta=sono, theta=calma profunda, alpha=relaxado/criativo, beta=foco
TRACOS = {
    "analitico": {
        "gatilhos": ["analit", "logic", "racioc", "inteligen", "aguc", "genio", "mente brilhante"],
        "faixa": "beta",
        "frases": [
            "Eu tenho uma inteligência analítica aguçada.",
            "Eu enxergo padrões que os outros não percebem.",
            "Minha mente decompõe qualquer problema em partes claras.",
            "Eu penso com lógica antes de agir.",
            "Eu aprendo rápido e conecto ideias com facilidade.",
            "Minha capacidade de raciocínio cresce todos os dias.",
        ],
    },
    "frieza": {
        "gatilhos": ["frie", "frio", "imperturb", "impass", "sangue frio", "insensivel"],
        "faixa": "theta",
        "frases": [
            "Eu mantenho a mente fria em qualquer situação.",
            "Minhas emoções não comandam as minhas decisões.",
            "Diante de problemas, eu respiro fundo e penso com clareza.",
            "Eu sou imperturbável sob pressão.",
            "Eu decido com calma, mesmo quando tudo ao redor está agitado.",
            "Eu separo o que sinto do que preciso fazer.",
        ],
    },
    "estrategia": {
        "gatilhos": ["estrateg", "calcul", "planej", "tatic", "xadrez", "previs"],
        "faixa": "beta",
        "frases": [
            "Eu sou calculista e sempre penso vários passos à frente.",
            "Eu planejo cada movimento com precisão.",
            "Eu antecipo cenários antes que eles aconteçam.",
            "Eu escolho a melhor jogada com paciência.",
            "Eu transformo informação em estratégia.",
            "Eu vejo o tabuleiro inteiro, não apenas a próxima peça.",
        ],
    },
    "foco": {
        "gatilhos": ["foco", "concentr", "atencao", "focad"],
        "faixa": "beta",
        "frases": [
            "Eu tenho foco total no que estou fazendo.",
            "Minha concentração é profunda e duradoura.",
            "Eu ignoro distrações com facilidade.",
            "Eu termino o que começo.",
            "Minha atenção obedece à minha vontade.",
            "Eu entro em estado de foco com rapidez.",
        ],
    },
    "disciplina": {
        "gatilhos": ["disciplin", "rotina", "constanc", "habito", "metodic"],
        "faixa": "beta",
        "frases": [
            "Eu sou disciplinado todos os dias.",
            "Eu cumpro o que prometo a mim mesmo.",
            "Minha rotina me deixa mais forte.",
            "Eu faço o necessário, mesmo sem vontade.",
            "Constância é a minha marca.",
            "Eu construo hábitos que me elevam.",
        ],
    },
    "confianca": {
        "gatilhos": ["confian", "seguranca", "autoconf", "autoestima", "seguro de si"],
        "faixa": "alpha",
        "frases": [
            "Eu confio plenamente em mim mesmo.",
            "Eu me sinto seguro em qualquer ambiente.",
            "Minha presença transmite firmeza.",
            "Eu mereço ocupar o meu espaço.",
            "Eu acredito na minha capacidade.",
            "Eu falo e ajo com segurança.",
        ],
    },
    "carisma": {
        "gatilhos": ["carism", "magnet", "charme", "presenca", "atraente"],
        "faixa": "alpha",
        "frases": [
            "Eu tenho um carisma natural.",
            "As pessoas se sentem bem ao meu lado.",
            "Minha presença é marcante.",
            "Eu me comunico com charme e naturalidade.",
            "Eu atraio conversas e oportunidades boas.",
            "Meu olhar e minha voz transmitem confiança.",
        ],
    },
    "observacao": {
        "gatilhos": ["observ", "percep", "detalh", "atento", "perspicaz"],
        "faixa": "beta",
        "frases": [
            "Eu observo detalhes que passam despercebidos.",
            "Minha percepção é afiada.",
            "Eu leio o ambiente com facilidade.",
            "Eu escuto mais do que falo e aprendo com isso.",
            "Nada importante escapa do meu olhar.",
            "Eu noto pequenos sinais e entendo o que significam.",
        ],
    },
    "calma": {
        "gatilhos": ["calm", "tranquil", "paz", "serenid", "relax"],
        "faixa": "alpha",
        "frases": [
            "Eu estou calmo e em paz.",
            "Minha respiração acalma a minha mente.",
            "Eu solto a tensão do meu corpo.",
            "A serenidade faz parte de mim.",
            "Eu respondo ao caos com tranquilidade.",
            "Eu me sinto leve e equilibrado.",
        ],
    },
    "memoria": {
        "gatilhos": ["memor", "lembr", "estudo", "estudar", "aprend"],
        "faixa": "alpha",
        "frases": [
            "Eu tenho uma memória excelente.",
            "Eu guardo informações com facilidade.",
            "Eu aprendo rápido e retenho por muito tempo.",
            "Eu recordo o que preciso na hora certa.",
            "Estudar é fácil e prazeroso para mim.",
            "Minha mente organiza o conhecimento com clareza.",
        ],
    },
    "lideranca": {
        "gatilhos": ["lider", "comando", "autoridade"],
        "faixa": "beta",
        "frases": [
            "Eu sou um líder natural.",
            "As pessoas confiam nas minhas decisões.",
            "Eu assumo responsabilidade com firmeza.",
            "Eu inspiro quem está ao meu redor.",
            "Eu conduzo situações difíceis com autoridade serena.",
            "Eu lidero pelo exemplo.",
        ],
    },
    "resiliencia": {
        "gatilhos": ["resili", "persist", "forca mental", "mentalmente forte", "superacao", "nunca desisto"],
        "faixa": "beta",
        "frases": [
            "Eu sou resiliente e me levanto sempre.",
            "Cada obstáculo me deixa mais forte.",
            "Eu não desisto diante das dificuldades.",
            "Minha força mental é inabalável.",
            "Eu aprendo com cada queda.",
            "Eu persisto até conseguir.",
        ],
    },
    "criatividade": {
        "gatilhos": ["criativ", "ideia", "imagin", "inovad"],
        "faixa": "alpha",
        "frases": [
            "Eu sou criativo e cheio de ideias.",
            "Minha imaginação não tem limites.",
            "Eu encontro soluções originais.",
            "Ideias novas surgem com facilidade.",
            "Eu conecto conceitos de formas inesperadas.",
            "Minha mente é um laboratório de possibilidades.",
        ],
    },
    "autocontrole": {
        "gatilhos": ["autocontrol", "controle emocional", "controle", "compostura", "dominio de si"],
        "faixa": "theta",
        "frases": [
            "Eu tenho autocontrole total.",
            "Eu escolho como reagir a cada situação.",
            "Eu domino meus impulsos.",
            "Eu mantenho a compostura sob pressão.",
            "Eu respiro antes de responder.",
            "Eu sou dono das minhas ações.",
        ],
    },
    "discricao": {
        "gatilhos": ["discre", "misterio", "reservad", "low profile", "enigm", "sutil"],
        "faixa": "theta",
        "frases": [
            "Eu sou discreto e reservado.",
            "Eu não preciso provar nada a ninguém.",
            "Eu revelo só o que é necessário.",
            "Minha presença é silenciosa e poderosa.",
            "Eu observo antes de me expor.",
            "Eu mantenho minha vida em equilíbrio e longe do ruído.",
        ],
    },
    "independencia": {
        "gatilhos": ["independ", "autossufic", "solitar", "lobo solitario", "sozinho"],
        "faixa": "theta",
        "frases": [
            "Eu sou independente e autossuficiente.",
            "Eu me sinto bem na minha própria companhia.",
            "Eu confio nos meus próprios julgamentos.",
            "Eu não dependo de aprovação externa.",
            "Eu construo meu caminho com as minhas mãos.",
            "Minha paz vem de dentro.",
        ],
    },
    "persuasao": {
        "gatilhos": ["persuas", "comunica", "oratoria", "eloquen", "convenc", "labia", "falar bem"],
        "faixa": "alpha",
        "frases": [
            "Eu me comunico com clareza e impacto.",
            "Minhas palavras são convincentes.",
            "Eu sei exatamente o que dizer e quando dizer.",
            "Eu escuto com atenção e respondo com precisão.",
            "Eu falo em público com firmeza.",
            "Minha voz transmite segurança.",
        ],
    },
    "intuicao": {
        "gatilhos": ["intuic", "ler pessoas", "leitura de pessoas", "mentalis", "empatia cognitiva", "psicolog"],
        "faixa": "alpha",
        "frases": [
            "Eu leio as pessoas com facilidade.",
            "Minha intuição é precisa.",
            "Eu percebo intenções por trás das palavras.",
            "Eu confio nos meus instintos bem treinados.",
            "Eu entendo o que as pessoas sentem e precisam.",
            "Linguagem corporal não tem segredos para mim.",
        ],
    },
    "coragem": {
        "gatilhos": ["corag", "ousad", "destemid", "sem medo", "audaci", "valente"],
        "faixa": "beta",
        "frases": [
            "Eu sou corajoso e enfrento desafios de frente.",
            "Eu ajo apesar do medo.",
            "Eu me arrisco com inteligência.",
            "Eu saio da zona de conforto com firmeza.",
            "Minha coragem cresce a cada passo.",
            "Eu encaro o desconhecido com confiança.",
        ],
    },
    "energia": {
        "gatilhos": ["energia", "motiv", "disposic", "vitalidade", "animad"],
        "faixa": "beta",
        "frases": [
            "Eu tenho muita energia e disposição.",
            "Eu acordo motivado todos os dias.",
            "Minha vitalidade aumenta a cada dia.",
            "Eu transformo vontade em ação.",
            "Eu me sinto vivo e cheio de força.",
            "Minha motivação é constante.",
        ],
    },
    "produtividade": {
        "gatilhos": ["produtiv", "organiz", "eficien", "procrastin"],
        "faixa": "beta",
        "frases": [
            "Eu sou altamente produtivo.",
            "Eu organizo meu tempo com eficiência.",
            "Eu começo as tarefas sem adiar.",
            "Eu priorizo o que realmente importa.",
            "Eu entrego resultados com qualidade.",
            "Eu uso meu tempo com sabedoria.",
        ],
    },
    "humor": {
        "gatilhos": ["humor", "descontra", "sarcas", "piada", "engracad"],
        "faixa": "alpha",
        "frases": [
            "Eu tenho um ótimo senso de humor.",
            "Eu levo a vida com leveza.",
            "Eu faço as pessoas sorrirem com naturalidade.",
            "Eu sou espirituoso e rápido nas respostas.",
            "Eu uso o humor para criar conexão.",
            "Eu rio de mim mesmo sem perder minha força.",
        ],
    },
    "sabedoria": {
        "gatilhos": ["sabed", "filosof", "maturid", "sabio"],
        "faixa": "theta",
        "frases": [
            "Eu sou sábio e maduro nas minhas escolhas.",
            "Eu aprendo com a experiência e com a reflexão.",
            "Eu enxergo o quadro maior.",
            "Eu penso antes de falar.",
            "Eu busco entendimento antes de julgar.",
            "A sabedoria cresce em mim todos os dias.",
        ],
    },
    "paciencia": {
        "gatilhos": ["pacien", "esperar", "tolerancia"],
        "faixa": "theta",
        "frases": [
            "Eu sou paciente e sei esperar o momento certo.",
            "Eu confio no processo.",
            "Eu não me apresso nas decisões importantes.",
            "O tempo trabalha a meu favor.",
            "Eu mantenho a calma enquanto os resultados amadurecem.",
            "Eu avanço com firmeza e sem pressa.",
        ],
    },
    "ambicao": {
        "gatilhos": ["ambic", "sucesso", "dinheiro", "riqueza", "prosper", "determin", "conquist"],
        "faixa": "beta",
        "frases": [
            "Eu sou ambicioso e determinado.",
            "Eu construo o sucesso com trabalho inteligente.",
            "Eu atraio e crio oportunidades.",
            "Eu persigo meus objetivos com disciplina.",
            "Eu mereço prosperar.",
            "Eu transformo metas em conquistas.",
        ],
    },
    "adaptabilidade": {
        "gatilhos": ["adapt", "flexib", "camaleao"],
        "faixa": "alpha",
        "frases": [
            "Eu me adapto a qualquer situação.",
            "Mudanças são oportunidades para mim.",
            "Eu aprendo rápido em ambientes novos.",
            "Eu sou flexível e esperto.",
            "Eu encontro o meu caminho em qualquer cenário.",
            "Eu me reinvento quando preciso.",
        ],
    },
    "resolucao": {
        "gatilhos": ["problema", "solucao", "resolv", "dedu", "investig"],
        "faixa": "beta",
        "frases": [
            "Eu resolvo problemas com rapidez e clareza.",
            "Eu encontro soluções onde outros veem obstáculos.",
            "Eu investigo até chegar à raiz.",
            "Eu uso a dedução para chegar à resposta certa.",
            "Eu mantenho a cabeça fria diante de qualquer desafio.",
            "Todo problema tem solução e eu a encontro.",
        ],
    },
    "sono": {
        "gatilhos": ["dormir", "sono", "insonia", "descansar"],
        "faixa": "delta",
        "frases": [
            "Meu corpo relaxa profundamente a cada respiração.",
            "Eu adormeço com facilidade.",
            "Meu sono é profundo e reparador.",
            "Eu solto os pensamentos do dia.",
            "Eu acordo descansado e disposto.",
            "Minha mente desacelera e se acalma.",
        ],
    },
    "ansiedade": {
        "gatilhos": ["ansied", "estresse", "nervos", "preocup"],
        "faixa": "alpha",
        "frases": [
            "Eu me sinto seguro e tranquilo.",
            "Eu solto as preocupações que não posso controlar.",
            "Minha mente está leve e calma.",
            "Eu respiro fundo e relaxo.",
            "Eu lido bem com a pressão.",
            "Eu estou em paz com o momento presente.",
        ],
    },
    "fisico": {
        "gatilhos": ["treino", "fisic", "academia", "musculo", "atlet", "forca"],
        "faixa": "beta",
        "frases": [
            "Eu tenho um corpo forte e saudável.",
            "Eu amo treinar e evoluir.",
            "Minha resistência aumenta a cada dia.",
            "Eu cuido do meu corpo com disciplina.",
            "Eu me recupero rápido e fico mais forte.",
            "Eu sou ágil, forte e determinado.",
        ],
    },
    "reflexos": {
        "gatilhos": ["reflex", "velocid", "agil", "rapid"],
        "faixa": "beta",
        "frases": [
            "Meus reflexos são rápidos e precisos.",
            "Eu reajo com agilidade.",
            "Meu corpo e minha mente trabalham em sincronia.",
            "Eu percebo e decido em frações de segundo.",
            "Eu me movo com precisão e leveza.",
            "Minha velocidade de reação aumenta a cada dia.",
        ],
    },
}

# Beneficios absorvidos (metas e transformacoes) por caracteristica.
BENEFICIOS = {
    "analitico": [
        "Decompor problemas complexos em partes simples e resolver uma por uma.",
        "Enxergar padrões e relações de causa e efeito antes dos outros.",
        "Decidir com base em dados e lógica, não em impulso.",
    ],
    "frieza": [
        "Manter a cabeça fria quando o ambiente esquenta.",
        "Separar emoção de decisão e agir pelo que é útil.",
        "Não reagir a provocações e preservar a própria energia.",
    ],
    "estrategia": [
        "Pensar vários passos à frente em qualquer situação.",
        "Antecipar cenários e preparar respostas antes de precisar delas.",
        "Escolher batalhas com inteligência e poupar recursos.",
    ],
    "foco": [
        "Entrar em estado de concentração profunda com rapidez.",
        "Resistir a distrações e terminar o que começou.",
        "Render mais em menos tempo de trabalho.",
    ],
    "disciplina": [
        "Cumprir a rotina mesmo sem motivação.",
        "Construir hábitos sólidos que sustentam as metas.",
        "Confiar em si mesmo porque cumpre o que promete.",
    ],
    "confianca": [
        "Falar e agir com segurança em ambientes novos.",
        "Ocupar o próprio espaço sem pedir permissão.",
        "Reduzir a dependência de aprovação externa.",
    ],
    "carisma": [
        "Gerar boa impressão com naturalidade.",
        "Facilitar conversas e abrir portas para oportunidades.",
        "Transmitir presença marcante sem esforço forçado.",
    ],
    "observacao": [
        "Notar detalhes e sinais que passam despercebidos.",
        "Ler o ambiente antes de agir ou falar.",
        "Aprender mais ouvindo e observando do que falando.",
    ],
    "calma": [
        "Reduzir a tensão do corpo e desacelerar a mente.",
        "Responder ao caos com serenidade.",
        "Recuperar o equilíbrio rapidamente depois de um dia difícil.",
    ],
    "memoria": [
        "Reter informações por mais tempo com menos esforço.",
        "Organizar o conhecimento de forma clara na mente.",
        "Estudar com mais prazer e eficiência.",
    ],
    "lideranca": [
        "Assumir responsabilidade com firmeza serena.",
        "Inspirar confiança em quem está ao redor.",
        "Conduzir situações difíceis pelo exemplo.",
    ],
    "resiliencia": [
        "Levantar mais rápido depois de falhas e derrotas.",
        "Transformar obstáculos em aprendizado.",
        "Persistir quando a maioria desiste.",
    ],
    "criatividade": [
        "Gerar ideias originais com mais facilidade.",
        "Conectar conceitos distantes em soluções novas.",
        "Enxergar possibilidades onde outros veem limites.",
    ],
    "autocontrole": [
        "Dominar impulsos e escolher a reação certa.",
        "Manter a compostura sob pressão.",
        "Agir de forma deliberada, não reativa.",
    ],
    "discricao": [
        "Revelar apenas o necessário e manter o próprio ritmo.",
        "Operar com presença silenciosa e eficiente.",
        "Preservar a privacidade e a energia mental.",
    ],
    "independencia": [
        "Sentir-se bem na própria companhia.",
        "Confiar no próprio julgamento antes de buscar opiniões.",
        "Construir o próprio caminho com autonomia.",
    ],
    "persuasao": [
        "Comunicar ideias com clareza e impacto.",
        "Escolher as palavras certas para cada contexto.",
        "Falar em público com firmeza e segurança.",
    ],
    "intuicao": [
        "Perceber intenções por trás de palavras e gestos.",
        "Confiar em instintos treinados pela experiência.",
        "Compreender melhor o que as pessoas sentem e precisam.",
    ],
    "coragem": [
        "Agir apesar do medo, com inteligência.",
        "Sair da zona de conforto com firmeza.",
        "Encarar desafios novos sem paralisia.",
    ],
    "energia": [
        "Acordar com mais disposição e motivação.",
        "Converter vontade em ação consistente.",
        "Manter a vitalidade ao longo do dia.",
    ],
    "produtividade": [
        "Priorizar o que realmente importa.",
        "Começar tarefas sem adiar.",
        "Entregar resultados com qualidade e no prazo.",
    ],
    "humor": [
        "Levar a vida com leveza sem perder a firmeza.",
        "Criar conexão com as pessoas usando bom humor.",
        "Rir de si mesmo sem se diminuir.",
    ],
    "sabedoria": [
        "Pensar antes de falar e antes de agir.",
        "Enxergar o quadro maior em cada situação.",
        "Aprender com a reflexão e com a experiência.",
    ],
    "paciencia": [
        "Esperar o momento certo sem ansiedade.",
        "Confiar no processo enquanto os resultados amadurecem.",
        "Não se apressar em decisões importantes.",
    ],
    "ambicao": [
        "Perseguir metas grandes com trabalho inteligente.",
        "Criar e reconhecer oportunidades.",
        "Transformar objetivos em conquistas concretas.",
    ],
    "adaptabilidade": [
        "Ajustar-se rápido a mudanças e ambientes novos.",
        "Ver mudanças como oportunidades.",
        "Reinventar-se quando necessário.",
    ],
    "resolucao": [
        "Resolver problemas com rapidez e clareza.",
        "Investigar até encontrar a causa raiz.",
        "Encontrar soluções onde outros veem obstáculos.",
    ],
    "sono": [
        "Adormecer com mais facilidade.",
        "Ter um sono mais profundo e reparador.",
        "Acordar descansado e disposto.",
    ],
    "ansiedade": [
        "Reduzir a sensação de pressão e preocupação.",
        "Soltar o que não pode ser controlado.",
        "Viver o momento presente com mais paz.",
    ],
    "fisico": [
        "Aumentar a motivação para treinar com constância.",
        "Melhorar a resistência e a recuperação.",
        "Cuidar do corpo com disciplina.",
    ],
    "reflexos": [
        "Reagir com mais agilidade e precisão.",
        "Sincronizar mente e corpo em movimento.",
        "Decidir rápido em situações de pressão.",
    ],
}

# Sinais / gatilhos de ativacao mental rapida (ancoras de respiracao e palavra-chave).
SINAIS = {
    "analitico": [
        "Sinal 'Lente Fria': toque o indicador na testa e pense 'padrão' para ativar o modo analítico.",
        "Comando mental: 'Dividir e resolver' ao iniciar qualquer problema difícil.",
    ],
    "frieza": [
        "Sinal 'Mente de Gelo': inspire 4s, solte em 6s e pense 'cabeça fria'.",
        "Comando mental: 'Emoção pausada' antes de responder qualquer provocação.",
    ],
    "estrategia": [
        "Sinal 'Tabuleiro': feche os olhos por 3s e visualize três jogadas à frente.",
        "Comando mental: 'Próximo passo, depois o outro' antes de decidir.",
    ],
    "foco": [
        "Sinal 'Túnel': pressione o polegar e o indicador juntos e pense 'foco total'.",
        "Comando mental: 'Só isto agora' ao começar uma tarefa.",
    ],
    "disciplina": [
        "Sinal 'Rotina Viva': bata duas vezes na mesa e diga mentalmente 'fazer agora'.",
        "Comando mental: 'Sem negociar' quando a preguiça aparecer.",
    ],
    "confianca": [
        "Sinal 'Postura Firme': ombros abertos, queixo reto e pense 'eu pertenço aqui'.",
        "Comando mental: 'Presença' antes de entrar em qualquer ambiente.",
    ],
    "carisma": [
        "Sinal 'Sorriso Calmo': respire fundo, sorria de leve e pense 'presença'.",
        "Comando mental: 'Escutar e brilhar' ao iniciar uma conversa.",
    ],
    "observacao": [
        "Sinal 'Olhar Largo': relaxe a visão por 3s e perceba três detalhes do ambiente.",
        "Comando mental: 'Notar antes de falar'.",
    ],
    "calma": [
        "Sinal 'Maré': solte os ombros, inspire 4s, solte 8s e pense 'calma'.",
        "Comando mental: 'Soltar' ao sentir tensão no corpo.",
    ],
    "memoria": [
        "Sinal 'Arquivo': toque a têmpora e pense 'guardar' ao ler algo importante.",
        "Comando mental: 'Recordar' antes de uma prova ou conversa chave.",
    ],
    "lideranca": [
        "Sinal 'Comando Sereno': respire fundo, fale devagar e pense 'eu conduzo'.",
        "Comando mental: 'Responsabilidade' ao assumir uma decisão.",
    ],
    "resiliencia": [
        "Sinal 'Levantar': pressione os pés no chão e pense 'de novo'.",
        "Comando mental: 'Aprender e seguir' após qualquer erro.",
    ],
    "criatividade": [
        "Sinal 'Faísca': estale os dedos uma vez e pense 'e se...?'.",
        "Comando mental: 'Conectar' quando precisar de uma ideia nova.",
    ],
    "autocontrole": [
        "Sinal 'Pausa de Três': conte até três respirando antes de responder.",
        "Comando mental: 'Eu escolho' diante de qualquer impulso.",
    ],
    "discricao": [
        "Sinal 'Sombra Calma': respire em silêncio por 3s e pense 'só o necessário'.",
        "Comando mental: 'Observar primeiro'.",
    ],
    "independencia": [
        "Sinal 'Raiz': mão no peito e pense 'minha paz vem de dentro'.",
        "Comando mental: 'Decido por mim' ao precisar escolher.",
    ],
    "persuasao": [
        "Sinal 'Voz Firme': inspire fundo e pense 'clareza' antes de falar.",
        "Comando mental: 'Dizer o essencial' em reuniões e apresentações.",
    ],
    "intuicao": [
        "Sinal 'Radar': desacelere a respiração e pense 'perceber' ao conversar.",
        "Comando mental: 'Ouvir o que não foi dito'.",
    ],
    "coragem": [
        "Sinal 'Primeiro Passo': feche o punho, respire e pense 'agora'.",
        "Comando mental: 'Apesar do medo' antes de agir.",
    ],
    "energia": [
        "Sinal 'Ignição': três respirações rápidas pelo nariz e pense 'acordar'.",
        "Comando mental: 'Mover' quando a energia cair.",
    ],
    "produtividade": [
        "Sinal 'Lista Zero': escolha uma tarefa e pense 'começar já'.",
        "Comando mental: 'Primeiro o essencial'.",
    ],
    "humor": [
        "Sinal 'Leveza': sorria de canto e pense 'leve e firme'.",
        "Comando mental: 'Rir e seguir' diante de pequenos erros.",
    ],
    "sabedoria": [
        "Sinal 'Altura': respire fundo, olhe para o horizonte e pense 'quadro maior'.",
        "Comando mental: 'Pensar antes' em decisões importantes.",
    ],
    "paciencia": [
        "Sinal 'Relógio Lento': respire em 5s para dentro e 5s para fora e pense 'no tempo certo'.",
        "Comando mental: 'Confiar no processo'.",
    ],
    "ambicao": [
        "Sinal 'Horizonte': olhe para cima, respire fundo e pense 'meta'.",
        "Comando mental: 'Construir hoje' ao planejar o dia.",
    ],
    "adaptabilidade": [
        "Sinal 'Água': solte o corpo, respire fundo e pense 'fluir'.",
        "Comando mental: 'Ajustar' diante de mudanças.",
    ],
    "resolucao": [
        "Sinal 'Raiz do Problema': pense 'qual é a causa?' e respire fundo.",
        "Comando mental: 'Solução existe' ao travar.",
    ],
    "sono": [
        "Sinal 'Descer': inspire 4s, solte 8s e relaxe uma parte do corpo a cada respiração.",
        "Comando mental: 'Soltar o dia' ao deitar.",
    ],
    "ansiedade": [
        "Sinal 'Chão': sinta os pés no chão e pense 'estou seguro agora'.",
        "Comando mental: 'Um momento de cada vez'.",
    ],
    "fisico": [
        "Sinal 'Aquecer': alongue os braços e pense 'corpo forte' antes de treinar.",
        "Comando mental: 'Constância' quando faltar vontade.",
    ],
    "reflexos": [
        "Sinal 'Alerta Leve': relaxe os ombros, pés firmes e pense 'pronto'.",
        "Comando mental: 'Perceber e agir'.",
    ],
}

# Personagens: nome -> (aliases sem acento, caracteristicas, descricao)
PERSONAGENS = {
    "Ayanokoji Kiyotaka": (["ayanokoji", "ayanokouji", "kiyotaka"],
        ["analitico", "frieza", "discricao", "estrategia", "observacao", "independencia"],
        "a mente fria, analítica e discreta de Ayanokoji"),
    "Light Yagami": (["light yagami", "yagami"],
        ["estrategia", "analitico", "carisma", "persuasao", "ambicao", "autocontrole"],
        "a mente estratégica e o carisma de Light Yagami"),
    "Brian Moser": (["brian moser"],
        ["frieza", "observacao", "discricao", "autocontrole", "criatividade", "analitico"],
        "a frieza controlada, a observação e a precisão criativa de Brian Moser"),
    "L Lawliet": (["l lawliet", "lawliet", "ryuzaki"],
        ["analitico", "observacao", "intuicao", "foco", "criatividade", "independencia"],
        "a dedução e a intuição brilhantes de L"),
    "Dexter Morgan": (["dexter morgan", "dexter"],
        ["autocontrole", "observacao", "discricao", "disciplina", "calma", "frieza"],
        "o autocontrole, a observação e a calma metódica de Dexter Morgan"),
    "Patrick Jane": (["patrick jane"],
        ["intuicao", "carisma", "observacao", "persuasao", "humor", "memoria"],
        "a leitura de pessoas e o carisma de Patrick Jane"),
    "Sherlock Holmes": (["sherlock"],
        ["observacao", "analitico", "memoria", "foco", "intuicao", "independencia"],
        "a observação e a dedução de Sherlock Holmes"),
    "Thomas Shelby": (["thomas shelby", "tommy shelby", "shelby"],
        ["lideranca", "estrategia", "frieza", "ambicao", "resiliencia", "carisma"],
        "a liderança fria e a ambição de Thomas Shelby"),
    "Walter White": (["walter white", "heisenberg"],
        ["analitico", "ambicao", "estrategia", "resolucao", "confianca"],
        "a inteligência e a determinação de Walter White"),
    "Tony Stark": (["tony stark", "homem de ferro", "iron man"],
        ["analitico", "criatividade", "carisma", "humor", "confianca", "resolucao"],
        "o gênio criativo e a confiança de Tony Stark"),
    "Batman": (["batman", "bruce wayne"],
        ["disciplina", "estrategia", "resiliencia", "foco", "fisico", "analitico"],
        "a disciplina e a estratégia de Bruce Wayne"),
    "Itachi Uchiha": (["itachi"],
        ["calma", "estrategia", "sabedoria", "autocontrole", "discricao", "observacao"],
        "a calma estratégica e a sabedoria de Itachi"),
    "Goku": (["goku"],
        ["energia", "resiliencia", "coragem", "fisico", "disciplina"],
        "a energia e a determinação de Goku"),
    "Levi Ackerman": (["levi ackerman", "capitao levi"],
        ["disciplina", "fisico", "frieza", "reflexos", "coragem", "foco"],
        "a disciplina e os reflexos do capitão Levi"),
    "Lelouch": (["lelouch", "lelouch vi britannia"],
        ["estrategia", "carisma", "lideranca", "persuasao", "analitico", "ambicao"],
        "o brilhantismo estratégico de Lelouch"),
    "Johan Liebert": (["johan liebert", "johan"],
        ["carisma", "calma", "persuasao", "intuicao", "discricao"],
        "o carisma sereno e a presença de Johan Liebert"),
    "Satoru Gojo": (["satoru gojo", "gojo"],
        ["confianca", "carisma", "humor", "reflexos", "calma"],
        "a confiança e o humor de Gojo"),
    "Sung Jinwoo": (["sung jinwoo", "jinwoo"],
        ["disciplina", "resiliencia", "lideranca", "fisico", "frieza"],
        "a disciplina e a evolução constante de Sung Jinwoo"),
    "Harvey Specter": (["harvey specter", "harvey"],
        ["confianca", "persuasao", "carisma", "estrategia", "ambicao"],
        "a confiança e a persuasão de Harvey Specter"),
    "Mike Ross": (["mike ross"],
        ["memoria", "analitico", "foco", "resolucao"],
        "a memória e o raciocínio rápido de Mike Ross"),
    "Elliot Alderson": (["elliot alderson", "mr robot", "mr. robot"],
        ["analitico", "observacao", "independencia", "resolucao", "foco"],
        "a mente analítica e independente de Elliot"),
    "Dr. House": (["dr house", "dr. house", "gregory house", "doutor house"],
        ["analitico", "intuicao", "humor", "resolucao", "independencia"],
        "o raciocínio diagnóstico e o humor de House"),
    "Michael Corleone": (["michael corleone", "corleone"],
        ["calma", "estrategia", "lideranca", "autocontrole", "discricao", "frieza"],
        "a calma estratégica e a liderança de Michael Corleone"),
    "Gus Fring": (["gus fring", "gustavo fring"],
        ["autocontrole", "discricao", "disciplina", "estrategia", "paciencia"],
        "o autocontrole e a paciência de Gus Fring"),
    "Tyler Durden": (["tyler durden"],
        ["confianca", "coragem", "carisma", "independencia"],
        "a confiança e a independência de Tyler Durden"),
    "Saul Goodman": (["saul goodman"],
        ["persuasao", "humor", "adaptabilidade", "criatividade"],
        "a lábia e a adaptabilidade de Saul Goodman"),
    "Rengoku": (["rengoku", "kyojuro"],
        ["coragem", "energia", "lideranca", "confianca"],
        "a coragem e a energia de Rengoku"),
    "Naruto Uzumaki": (["naruto"],
        ["resiliencia", "energia", "coragem", "lideranca", "paciencia"],
        "a persistência e o coração de Naruto"),
    "Vegeta": (["vegeta"],
        ["disciplina", "ambicao", "resiliencia", "fisico", "coragem"],
        "a disciplina e a ambição de Vegeta"),
    "Loki": (["loki"],
        ["criatividade", "persuasao", "carisma", "adaptabilidade", "humor"],
        "a astúcia e o carisma de Loki"),
    "Doutor Estranho": (["doutor estranho", "doctor strange"],
        ["sabedoria", "foco", "resolucao", "estrategia"],
        "o foco e a sabedoria do Doutor Estranho"),
    "Spock": (["spock"],
        ["analitico", "frieza", "autocontrole", "foco"],
        "a lógica e o autocontrole de Spock"),
    "Geralt de Rívia": (["geralt"],
        ["calma", "disciplina", "fisico", "independencia", "reflexos"],
        "a calma e os reflexos de Geralt"),
    "John Wick": (["john wick"],
        ["foco", "disciplina", "resiliencia", "frieza", "fisico"],
        "o foco e a disciplina de John Wick"),
    "Hermione Granger": (["hermione"],
        ["memoria", "analitico", "disciplina", "resolucao", "coragem"],
        "a inteligência e a dedicação de Hermione"),
    "Monkey D. Luffy": (["luffy"],
        ["coragem", "energia", "lideranca", "adaptabilidade", "resiliencia"],
        "a coragem e a liberdade de Luffy"),
}

FAIXAS = {
    "delta": (150, 2.0),
    "theta": (200, 6.0),
    "alpha": (200, 10.0),
    "beta": (220, 15.0),
}

SUBL_TEMPLATE = r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Subliminal binaural gerado pela Skynet Evolution (@@SLUG@@)
# Requisitos no Termux: pkg install python espeak
# Sem espeak o script ainda gera a faixa binaural (use fones de ouvido).
import array
import math
import os
import shutil
import subprocess
import sys
import tempfile
import wave

NOME = @@NOME_JSON@@
FRASES = @@FRASES_JSON@@
BENEFICIOS = @@BENEF_JSON@@
SINAIS = @@SINAIS_JSON@@
BASE_HZ = @@BASE@@
BATIDA_HZ = @@BEAT@@
MINUTOS = @@MIN@@
SAIDA = "subliminal_@@SLUG@@.wav"
SR = 22050
VOL_TOM = 0.22
VOL_VOZ = 0.09
PAUSA = 3.0


def limitar(v):
    if v > 32767:
        return 32767
    if v < -32768:
        return -32768
    return int(v)


def tabela_tom():
    n = SR * 2
    tab = array.array("h")
    k = 2.0 * math.pi / SR
    fl = BASE_HZ
    fr = BASE_HZ + BATIDA_HZ
    for i in range(n):
        pad = 0.5 * math.sin(k * (BASE_HZ * 0.5) * i) + 0.25 * math.sin(k * (BASE_HZ * 1.5) * i)
        env = 0.85 + 0.15 * math.sin(k * 0.5 * i)
        esq = (0.7 * math.sin(k * fl * i) + 0.3 * pad) * env
        dir_ = (0.7 * math.sin(k * fr * i) + 0.3 * pad) * env
        tab.append(limitar(esq * VOL_TOM * 32767))
        tab.append(limitar(dir_ * VOL_TOM * 32767))
    return tab


def achar_espeak():
    for nome in ("espeak-ng", "espeak"):
        caminho = shutil.which(nome)
        if caminho:
            return caminho
    return None


def falar(exe, frase, destino):
    for voz in ("pt-br", "pt"):
        try:
            r = subprocess.run(
                [exe, "-v", voz, "-s", "150", "-w", destino, frase],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=60,
            )
        except Exception:
            return False
        if r.returncode == 0 and os.path.exists(destino) and os.path.getsize(destino) > 1000:
            return True
    return False


def ler_wav(caminho):
    try:
        with wave.open(caminho, "rb") as w:
            canais = w.getnchannels()
            largura = w.getsampwidth()
            taxa = w.getframerate()
            bruto = w.readframes(w.getnframes())
    except Exception:
        return None
    if largura != 2:
        return None
    amostras = array.array("h")
    amostras.frombytes(bruto)
    if sys.byteorder == "big":
        amostras.byteswap()
    if canais == 2:
        amostras = amostras[::2]
    if taxa != SR:
        novo = array.array("h")
        passo = taxa / float(SR)
        total = int(len(amostras) / passo)
        for i in range(total):
            p = i * passo
            j = int(p)
            f = p - j
            a = amostras[j]
            b = amostras[j + 1] if j + 1 < len(amostras) else a
            novo.append(int(a + (b - a) * f))
        amostras = novo
    return amostras


def aplicar_fade(saida, total, segundos=4):
    n = int(segundos * SR)
    n = min(n, total // 2)
    for i in range(n):
        g = i / float(n)
        for c in (0, 1):
            a = i * 2 + c
            b = (total - 1 - i) * 2 + c
            saida[a] = int(saida[a] * g)
            saida[b] = int(saida[b] * g)


def escrever_relatorio():
    caminho = SAIDA.replace(".wav", ".txt")
    linhas = []
    linhas.append("SKYNET EVOLUTION - RELATORIO DO SUBLIMINAL")
    linhas.append("=" * 60)
    linhas.append("")
    linhas.append("1) NOME DO ARQUIVO")
    linhas.append("   Audio: " + SAIDA)
    linhas.append("   Relatorio: " + caminho)
    linhas.append("   Arquetipo: " + NOME)
    linhas.append("   Duracao: %d minutos | Binaural: base %s Hz, batida %s Hz" % (MINUTOS, BASE_HZ, BATIDA_HZ))
    linhas.append("")
    linhas.append("2) AFIRMACOES")
    for i, frase in enumerate(FRASES, 1):
        linhas.append("   %02d. %s" % (i, frase))
    linhas.append("")
    linhas.append("3) BENEFICIOS ABSORVIDOS")
    for i, item in enumerate(BENEFICIOS, 1):
        linhas.append("   %02d. %s" % (i, item))
    linhas.append("")
    linhas.append("4) SINAIS / GATILHOS DE ATIVACAO")
    for i, item in enumerate(SINAIS, 1):
        linhas.append("   %02d. %s" % (i, item))
    linhas.append("")
    linhas.append("Uso: ouca com fones de ouvido, em volume baixo, de forma regular.")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")
    print("Relatorio gerado: %s" % caminho)


def montar():
    total = int(MINUTOS * 60 * SR)
    escrever_relatorio()
    print("Gerando faixa binaural (%.1f Hz de batida)..." % BATIDA_HZ)
    tab = tabela_tom()
    reps = (total * 2) // len(tab) + 1
    saida = tab * reps
    del saida[total * 2:]

    vozes = []
    exe = achar_espeak()
    if exe:
        print("Sintetizando %d afirmacoes com %s..." % (len(FRASES), os.path.basename(exe)))
        pasta = tempfile.mkdtemp(prefix="subl_")
        for i, frase in enumerate(FRASES):
            destino = os.path.join(pasta, "f%d.wav" % i)
            if falar(exe, frase, destino):
                v = ler_wav(destino)
                if v:
                    vozes.append(v)
        shutil.rmtree(pasta, ignore_errors=True)
    else:
        print("espeak nao encontrado: rode  pkg install espeak  para incluir a voz.")

    if vozes:
        print("Misturando afirmacoes em volume subliminar...")
        pos = int(1.5 * SR)
        idx = 0
        limite = total - int(2 * SR)
        while True:
            v = vozes[idx % len(vozes)]
            idx += 1
            if pos + len(v) >= limite:
                break
            for i, s in enumerate(v):
                a = (pos + i) * 2
                d = int(s * VOL_VOZ)
                saida[a] = limitar(saida[a] + d)
                saida[a + 1] = limitar(saida[a + 1] + d)
            pos += len(v) + int(PAUSA * SR)

    aplicar_fade(saida, total)
    if sys.byteorder == "big":
        saida.byteswap()
    with wave.open(SAIDA, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(saida.tobytes())
    print("Pronto: %s (%d min). Use fones de ouvido." % (SAIDA, MINUTOS))
    print("Dica: termux-media-player play %s" % SAIDA)


if __name__ == "__main__":
    montar()
'''


def _extrair_alvo(texto):
    na = sem_acento(texto)
    m = SUBL_GATILHO_RE.search(na)
    if not m:
        return ""
    resto = texto[m.end():] if len(na) == len(texto) else na[m.end():]
    palavras = resto.split()
    while palavras and sem_acento(palavras[0].strip("\"'.,!?:")) in SUBL_FILLER:
        palavras.pop(0)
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
    if nome_p:
        frases.insert(0, "Eu incorporo %s na minha vida." % descr)
        frases.insert(1, "Eu cultivo as qualidades de %s do meu jeito." % nome_p)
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


def _montar_beneficios(tracos, nome_p, descr, limite=14):
    itens = _montar_lista(BENEFICIOS, tracos, limite)
    if nome_p:
        itens.insert(0, "Absorver %s como arquétipo de referência, adaptado ao seu próprio caminho." % descr)
    return itens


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


def _consultar_claude(alvo):
    """Usa a API da Anthropic (se houver chave) para alvos fora da biblioteca."""
    chave = (ANTHROPIC_API_KEY or os.environ.get("ANTHROPIC_API_KEY", "")).strip()
    if not chave:
        return None
    pedido = (
        "Responda SOMENTE com JSON no formato "
        '{"descricao": "frase curta", "afirmacoes": ["...", "..."], '
        '"beneficios": ["...", "..."], "sinais": ["...", "..."]}. '
        "Escreva de 14 a 20 afirmações em português do Brasil, na primeira pessoa e no presente, "
        "positivas, sobre as qualidades de mentalidade e caráter de: " + alvo[:80] + ". "
        "Inclua também de 6 a 10 benefícios (metas e transformações, começando com verbo no infinitivo) "
        "e de 4 a 6 sinais de ativação (âncoras de respiração e palavra-chave para ativar o estado mental). "
        "Estilo frio, estratégico e focado. "
        "Sem violência, sem autolesão, sem desprezo ou manipulação de outras pessoas."
    )
    corpo = json.dumps(
        {"model": ANTHROPIC_MODELO, "max_tokens": 1000, "messages": [{"role": "user", "content": pedido}]}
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
        with urllib.request.urlopen(req, timeout=25) as r:
            dados = json.loads(r.read().decode("utf-8"))
        texto = "".join(b.get("text", "") for b in dados.get("content", []) if b.get("type") == "text")
        ini, fim = texto.find("{"), texto.rfind("}")
        obj = json.loads(texto[ini:fim + 1])
        frases = [str(f).strip() for f in obj.get("afirmacoes", []) if str(f).strip()]
        frases = [f for f in frases if not BLOQUEIO_RE.search(sem_acento(f)) and len(f) < 200][:24]
        if len(frases) < 4:
            return None
        beneficios = [str(b).strip() for b in obj.get("beneficios", []) if str(b).strip()]
        beneficios = [b for b in beneficios if not BLOQUEIO_RE.search(sem_acento(b)) and len(b) < 220][:12]
        sinais = [str(s).strip() for s in obj.get("sinais", []) if str(s).strip()]
        sinais = [s for s in sinais if not BLOQUEIO_RE.search(sem_acento(s)) and len(s) < 220][:8]
        return str(obj.get("descricao", ""))[:120], frases, beneficios, sinais
    except (urllib.error.URLError, ValueError, OSError, TimeoutError):
        return None
    except Exception:
        return None


def gerar_subliminal(texto):
    alvo = _extrair_alvo(texto)
    if not alvo:
        return {
            "resposta": "Diga para quem ou para qual característica. Exemplo: faça um subliminal para ser "
            "Ayanokoji Kiyotaka  |  faça um áudio subliminal para ter inteligência analítica fria.",
            "meta": {"ok": False},
        }
    if BLOQUEIO_RE.search(sem_acento(texto)):
        return {
            "resposta": "Esse tema continua BLOQUEADO (autolesão, suicídio, dano a outras pessoas). "
            "Peça um subliminal de outra característica, como foco, calma ou disciplina.",
            "meta": {"ok": False, "bloqueado": True},
        }
    nome_p, descr, tracos = _resolver_perfil(alvo)
    fonte = "biblioteca"
    if tracos:
        frases = _montar_frases(tracos, nome_p, descr)
        beneficios = _montar_beneficios(tracos, nome_p, descr)
        sinais = _montar_sinais(tracos, nome_p)
    else:
        extra = _consultar_claude(alvo)
        if extra:
            descr2, frases, beneficios, sinais = extra
            fonte = "api"
            nome_p = alvo.title()
            if descr2:
                frases.insert(0, "Eu incorporo %s na minha vida." % descr2.rstrip("."))
            if not beneficios:
                beneficios = _beneficios_genericos(alvo)
            if not sinais:
                sinais = _sinais_genericos(alvo)
        else:
            frases = _frases_genericas(alvo)
            beneficios = _beneficios_genericos(alvo)
            sinais = _sinais_genericos(alvo)
            fonte = "generico"
    frases = [f for f in frases if not BLOQUEIO_RE.search(sem_acento(f))]
    beneficios = [b for b in beneficios if not BLOQUEIO_RE.search(sem_acento(b))]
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
        .replace("@@BENEF_JSON@@", json.dumps(beneficios, ensure_ascii=False, indent=4))
        .replace("@@SINAIS_JSON@@", json.dumps(sinais, ensure_ascii=False, indent=4))
        .replace("@@BASE@@", str(base_hz))
        .replace("@@BEAT@@", str(batida))
        .replace("@@MIN@@", "60")
        .replace("@@SLUG@@", slug)
        .rstrip("\n")
    )
    script = "cat > %s << 'SKYEOF'\n%s\nSKYEOF\npython3 %s\nmv *.wav *.txt /sdcard/Download/" % (
        arquivo,
        corpo,
        arquivo,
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
            "beneficios": len(beneficios),
            "sinais": len(sinais),
            "arquivo": arquivo,
        },
    }


# ---------------------------------------------------------------------------
# PROCESSAMENTO DA TELEMETRIA
# ---------------------------------------------------------------------------
CHAVES_NUM = ("fase", "inimigos", "tanques", "abates")


def _inteiro(texto):
    achado = re.match(r"\s*(-?\d{1,9})", texto or "")
    if not achado:
        return 0
    return max(0, min(100000, int(achado.group(1))))


def normalizar_modo(valor, texto):
    for fonte in ((valor or "").lower(), (texto or "").lower()):
        if SUBL_GATILHO_RE.search(sem_acento(fonte)):
            return "subliminal"
        if "re4" in fonte or "resident evil 4" in fonte:
            return "re4"
        if "re5" in fonte or "wesker" in fonte:
            return "re5"
        if "terror" in fonte or "labirinto" in fonte:
            return "terror"
    return "geral"


def analisar_msg(msg):
    dados = {"fase": 0, "inimigos": 0, "tanques": 0, "abates": 0}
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
    pontos = 1.0 + abates * 1.0 + alvos * 0.1 + fase * 0.5 + min(len(texto), 300) / 100.0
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
    if modo == "subliminal":
        subl = gerar_subliminal(texto)
        resposta = subl["resposta"]
    else:
        resposta = compor_resposta(modo, fase, alvos, abates, metricas["qi_supremo"]["valor"])
    retorno = {
        "resposta": resposta,
        "modo": modo,
        "telemetria": {"fase": fase, "alvos": alvos, "abates": abates},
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
        "metricas_pg": metricas,
        "horas_de_vida": round(horas, 4),
        "resumo": resumo,
        "escudo": FIREWALL.estado(),
    }


# ---------------------------------------------------------------------------
# /bridge.js  (script unico servido aos 3 jogos)
# ---------------------------------------------------------------------------
BRIDGE_JS = r'''(function () {
  "use strict";
  if (window.Skynet && window.Skynet.__ativa) { return; }

  var tag = document.currentScript || document.querySelector('script[src*="bridge.js"]');
  var BASE = "";
  try { BASE = new URL(tag.src, location.href).origin; } catch (e) { BASE = ""; }

  function detectar() {
    var s = (location.href + " " + document.title).toLowerCase();
    if (s.indexOf("re5") > -1 || s.indexOf("wesker") > -1) { return "re5"; }
    if (s.indexOf("re4") > -1) { return "re4"; }
    if (s.indexOf("terror") > -1 || s.indexOf("labirinto") > -1) { return "terror"; }
    return "geral";
  }

  var MODO = (tag && tag.getAttribute("data-modo")) || detectar();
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
      ";abates=" + num(d.abates);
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
    linha(a, "Para 100% real: " + s.agi.passo_para_100);
    linha(a, s.agi.aviso, "aviso");
    var j = document.getElementById("jogos"); j.textContent = "";
    var pm = s.resumo.por_modo || {};
    linha(j, "JOGOS CONECTADOS (mensagens recebidas)");
    linha(j, "RE4: " + ((pm.re4 || {}).msgs || 0) + " | RE5: " + ((pm.re5 || {}).msgs || 0) +
      " | Terror: " + ((pm.terror || {}).msgs || 0) + " | Chat/geral: " + ((pm.geral || {}).msgs || 0) +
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
    REGISTRO.escrever("servidor_iniciado", porta=PORT)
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
