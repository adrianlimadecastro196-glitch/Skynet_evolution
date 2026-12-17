#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKYNET FUSION — EVOLUTION + ARKHAM COPILOTO (445KB+)
Fusao completa:
  1. SKYNET EVOLUTION: Chat IA adaptativo, memoria persistente (memoria_skynet.json),
     progressao geometrica log10 e gerador de subliminais para qualquer tema/arquetipo.
  2. SKYNET ARKHAM: Copiloto tatico de Batman: Arkham Knight com nocaute instantaneo (+1 atomico),
     controle de tanques (Rattler, Diamondback, Mamba, Cobra, Cloudburst), radar e +10 comandos taticos.
  3. Servidor HTTP embutido com painel web mobile-friendly em abas (Evolution | Arkham | Subliminal).
"""

import json
import math
import os
import random
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PORT = int(os.environ.get("PORT", "8080"))
HOST = os.environ.get("HOST", "0.0.0.0")
ARKHAM_STATE_FILE = os.environ.get("ARKHAM_STATE_FILE", "arkham_state.json")
MEMORIA_FILE = os.environ.get("SKYNET_MEMORIA_FILE", "memoria_skynet.json")


# ==============================================================================
# MODULO 1: SKYNET EVOLUTION (CHAT IA + SUBLIMINAL + PROGRESSAO LOG10)
# ==============================================================================

ARQUETIPOS_SUBLIMINAL = {
    "ayanokoji": {
        "nome": "Kiyotaka Ayanokoji",
        "foco": "Frieza estrategica, leitura de pessoas, controle emocional e eficiencia silenciosa.",
        "afirmacoes": [
            "Minha mente permanece calma, analitica e invisivel sob qualquer pressao.",
            "Eu observo padroes, intencoes e fraquezas antes mesmo de falar.",
            "Cada decisao minha e calculada com precisao e economia de energia.",
            "Eu controlo minhas emocoes e nunca cedo a provocacoes externas.",
        ],
    },
    "batman": {
        "nome": "Batman / Bruce Wayne",
        "foco": "Disciplina extrema, preparo tatico, resistencia mental e foco inabalavel.",
        "afirmacoes": [
            "Eu sou preparado para qualquer cenario antes mesmo dele acontecer.",
            "Minha disciplina e maior que qualquer cansaco, medo ou distracao.",
            "Eu transformo obstaculos em vantagem tatica imediata.",
            "Minha mente opera como um radar preciso em meio ao caos.",
        ],
    },
    "light": {
        "nome": "Light Yagami",
        "foco": "Visao estrategica de longo prazo, memoria agucada e planejamento meticuloso.",
        "afirmacoes": [
            "Eu planejo varios passos a frente com clareza absoluta.",
            "Minha memoria retem detalhes essenciais com facilidade.",
            "Eu mantenho postura confiante, articulada e estrategica.",
            "Cada acao diaria reforca meu dominio intelectual.",
        ],
    },
    "johan": {
        "nome": "Johan Liebert",
        "foco": "Presenca calma, carisma silencioso, leitura psicologica e dominio de ambiente.",
        "afirmacoes": [
            "Minha voz e minha presenca transmitem calma e autoridade natural.",
            "Eu compreendo motivacoes humanas apenas observando gestos e pausas.",
            "Eu domino o ambiente sem precisar levantar o tom de voz.",
        ],
    },
    "foco_total": {
        "nome": "Foco & Disciplina",
        "foco": "Produtividade, clareza mental, consistencia e execucao imediata.",
        "afirmacoes": [
            "Eu entro em estado de foco profundo com facilidade.",
            "Eu concluo o que começo sem procrastinar.",
            "Cada hora de dedicacao multiplica meus resultados.",
        ],
    },
}

RESPOSTAS_CHAT_BASE = [
    "Entendi o cenario. Quer que eu analise isso pelo lado estrategico ou ja gere um subliminal focado?",
    "Sistemas da Skynet Evolution ativos. Posso conversar, salvar sua evolucao no log10 ou mudar pro modo Arkham Tatico.",
    "Registrado na memoria. Se quiser transformar esse objetivo em afirmacoes subliminais, manda o tema que eu monto agora.",
    "Mente afiada, execucao limpa. Qual e o proximo passo?",
    "Estou pronto. Manda a pergunta, o comando tatico (/conselho, /furtividade, /radar) ou o pedido de subliminal.",
]


class SkynetEvolution:
    """Gerencia chat IA, memoria persistente, score log10 e gerador de subliminais."""

    def __init__(self, memoria_file=MEMORIA_FILE):
        self.lock = threading.RLock()
        self.memoria_file = memoria_file
        self.data = {
            "xp": 100,
            "nivel_log10": 2.0,
            "interacoes": 0,
            "subliminais_gerados": 0,
            "ultimo_subliminal": "",
            "mensagens": [
                {"autor": "SKYNET", "texto": "Fusao Evolution + Arkham online. Pode conversar, gerar qualquer subliminal ou alternar para o painel tatico."}
            ],
            "arquetipo_ativo": "batman",
        }
        self._carregar()

    def _carregar(self):
        if os.path.exists(self.memoria_file):
            try:
                with open(self.memoria_file, "r", encoding="utf-8") as f:
                    d = json.load(f)
                if isinstance(d, dict):
                    self.data.update(d)
            except Exception:
                pass

    def _salvar(self):
        try:
            with open(self.memoria_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _atualizar_score(self, ganho=15):
        self.data["xp"] += ganho
        self.data["nivel_log10"] = round(math.log10(max(10, self.data["xp"])), 4)

    def conversar(self, texto):
        with self.lock:
            msg_user = (texto or "").strip()
            if not msg_user:
                return self.snapshot()
            self.data["mensagens"].append({"autor": "ADRIAN", "texto": msg_user})
            self.data["interacoes"] += 1
            self._atualizar_score(20)

            low = msg_user.lower()
            if "subliminal" in low or "afirmac" in low or "audio" in low:
                resposta = self._montar_subliminal_texto(msg_user)
                self.data["ultimo_subliminal"] = resposta
                self.data["subliminais_gerados"] += 1
            elif any(k in low for k in ("oi", "ola", "eai", "salve", "fala")):
                resposta = "Salve! Skynet Fusion operando 100%. Manda o papo, pede um subliminal ou aciona o modo Arkham."
            elif "status" in low or "xp" in low or "nivel" in low:
                resposta = (
                    f"Status Evolution: XP={self.data['xp']} | Score log10={self.data['nivel_log10']} | "
                    f"Interacoes={self.data['interacoes']} | Subliminais={self.data['subliminais_gerados']}."
                )
            elif "arquetipo" in low:
                lista = ", ".join(ARQUETIPOS_SUBLIMINAL.keys())
                resposta = f"Arquetipos prontos: {lista}. Digite o nome de qualquer um ou descreva um tema proprio."
            else:
                resposta = f"{random.choice(RESPOSTAS_CHAT_BASE)} (Score log10 atual: {self.data['nivel_log10']})"

            self.data["mensagens"].append({"autor": "SKYNET", "texto": resposta})
            self.data["mensagens"] = self.data["mensagens"][-80:]
            self._salvar()
            return self.snapshot()

    def _montar_subliminal_texto(self, tema="foco_total"):
        t_low = tema.lower()
        escolhido = None
        for key, info in ARQUETIPOS_SUBLIMINAL.items():
            if key in t_low or info["nome"].lower() in t_low:
                escolhido = info
                self.data["arquetipo_ativo"] = key
                break
        if escolhido:
            linhas = [f"SUBLIMINAL [{escolhido['nome']}] — {escolhido['foco']}"]
            for i, a in enumerate(escolhido["afirmacoes"], 1):
                linhas.append(f"{i}. {a}")
            return "\n".join(linhas)
        tema_limpo = tema.strip()
        return (
            f"SUBLIMINAL PERSONALIZADO [{tema_limpo}]\n"
            f"1. Minha mente absorve e domina totalmente: {tema_limpo}.\n"
            f"2. Eu evoluo de forma constante, silenciosa e consistente em {tema_limpo}.\n"
            f"3. Cada pensamento e acao minha me aproxima da maestria em {tema_limpo}.\n"
            f"4. Minha confianca, foco e disciplina em {tema_limpo} aumentam todos os dias."
        )

    def gerar_subliminal(self, tema="foco_total", arquetipo=""):
        with self.lock:
            chave = (arquetipo or tema or "foco_total").strip()
            texto = self._montar_subliminal_texto(chave)
            self.data["ultimo_subliminal"] = texto
            self.data["subliminais_gerados"] += 1
            self._atualizar_score(35)
            self.data["mensagens"].append({"autor": "SKYNET", "texto": f"Subliminal gerado:\n{texto}"})
            self.data["mensagens"] = self.data["mensagens"][-80:]
            self._salvar()
            return self.snapshot()

    def snapshot(self):
        with self.lock:
            return json.loads(json.dumps(self.data))


# ==============================================================================
# MODULO 2: SKYNET ARKHAM (COPILOTO TATICO & TELEMETRIA INSTANTANEA)
# ==============================================================================

FALAS_NOCAUTE = [
    "Excelente execucao, senhor. Mais um fora de combate.",
    "Impacto limpo. O medo nos inimigos esta subindo.",
    "Sequencia impecavel. Continue pressionando a area.",
    "Sensor de batimentos confirma: alvo incapacitado.",
    "Eles estao recuando, senhor. Mantenha o ritmo.",
]

CONSELHOS_IA = {
    "geral": [
        "Mantenha o terreno elevado. Inimigos em Gotham raramente olham para cima ate ser tarde demais.",
        "Alterne entre ataques diretos e gadgets para quebrar o ritmo dos capangas.",
        "Se cercado, use a bomba de fumaca para reposicionar sem perder a vantagem psicologica.",
    ],
    "furtividade": [
        "Comece sempre pelo inimigo com interferencia de radar ou armamento pesado.",
        "Use dutos de ventilacao e gargulas para isolar alvos antes de aplicar nocaute silencioso.",
        "Multi-Fear Takedown e ideal quando o medo dos inimigos esta alto e ha 3+ alvos agrupados.",
    ],
    "combate": [
        "Priorize contra-ataques no tempo exato para preservar o multiplicador de combo.",
        "Use o Dispositivo de Desarme contra escudos e bastoes eletricos antes de atacar.",
        "Finalize inimigos no chao somente quando o perimetro imediato estiver livre.",
    ],
    "tanques": [
        "Contra Cobras, flanqueie pelas costas e dispare no exaustor em modo furtivo.",
        "Use propulsor lateral no Batmovel para desviar das linhas de mira vermelhas antes do disparo.",
        "Mantenha movimento constante para evitar ser encurralado por drones Rattler e Diamondback.",
    ],
    "gadgets": [
        "O Batarangue remoto e otimo para distrair guardas e atrair alvos para armadilhas.",
        "Use o Gel Explosivo em paredes frageis perto de patrulhas para abates duplos.",
        "A Carga Eletrica Remota desorienta temporariamente inimigos blindados.",
    ],
    "medo": [
        "Elimine o lider do grupo primeiro para acelerar o colapso moral dos demais.",
        "Alternar aparicoes rapidas entre gargulas eleva o panico sem expor sua posicao.",
        "Quando o medo chegar a 80%+, aproveite erros de posicionamento dos inimigos.",
    ],
    "batmovel": [
        "Acione o EMP quando multiplos drones estiverem proximos para ganhar janela de contra-ataque.",
        "O canhao Vulcan e ideal para interceptar misseis guiados da Mamba.",
        "Retorne ao modo perseguicao para ganhar velocidade e despistar o Cloudburst.",
    ],
}

TANQUES_CATALOGO = {
    "Rattler": {"blindagem": 100, "armamento": "Canhao 40mm", "velocidade": "Media"},
    "Diamondback": {"blindagem": 180, "armamento": "Artilharia Pesada", "velocidade": "Baixa"},
    "Mamba": {"blindagem": 120, "armamento": "Misseis Guiados", "velocidade": "Alta"},
    "Cobra": {"blindagem": 260, "armamento": "Radar 360 + Canhao", "velocidade": "Baixa"},
    "Cloudburst": {"blindagem": 500, "armamento": "Dispersor de Toxin", "velocidade": "Media"},
}


class CopilotoArkham:
    """Gerencia o estado em tempo real do copiloto para Batman: Arkham Knight."""

    def __init__(self, state_file=ARKHAM_STATE_FILE):
        self.lock = threading.RLock()
        self.state_file = state_file
        self.state = {
            "modo": "COMBATE_ATIVO",
            "nocautes": 0,
            "nocautes_continuos": 0,
            "combo": 0,
            "combo_max": 0,
            "medo_inimigos": 0,
            "tanques_ativos": 0,
            "tanques_destruidos": 0,
            "tanques_lista": [],
            "ultimo_evento": "Sistema iniciado",
            "ultimo_timestamp": time.time(),
            "copiloto_fala": "Sistemas online, senhor. Pronto para patrulhar Gotham.",
            "historico": [],
        }
        self._carregar()

    def _carregar(self):
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.state.update(data)
            except Exception:
                pass

    def _salvar(self):
        try:
            with open(self.state_file, "w", encoding="utf-8") as f:
                json.dump(self.state, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _registrar(self, evento):
        ts = time.strftime("%H:%M:%S")
        self.state["ultimo_evento"] = evento
        self.state["ultimo_timestamp"] = time.time()
        self.state["historico"].insert(0, f"[{ts}] {evento}")
        self.state["historico"] = self.state["historico"][:60]

    def nocaute_instantaneo(self, qtd=1, origem="EVENTO_DIRETO"):
        with self.lock:
            qtd = max(1, int(qtd))
            self.state["nocautes"] += qtd
            self.state["nocautes_continuos"] += qtd
            self.state["combo"] += qtd
            if self.state["combo"] > self.state["combo_max"]:
                self.state["combo_max"] = self.state["combo"]
            self.state["medo_inimigos"] = min(100, self.state["medo_inimigos"] + (4 * qtd))
            self.state["copiloto_fala"] = random.choice(FALAS_NOCAUTE)
            self._registrar(f"Nocaute +{qtd} ({origem}) | Total: {self.state['nocautes']} | Combo: {self.state['combo']}x")
            self._salvar()
            return self.snapshot()

    def reset_combo(self):
        with self.lock:
            self.state["combo"] = 0
            self.state["nocautes_continuos"] = 0
            self.state["copiloto_fala"] = "Sequencia de combo resetada. Pronto para novo engajamento."
            self._registrar("Sequencia de combo encerrada")
            self._salvar()
            return self.snapshot()

    def spawn_tanque(self, modelo="Rattler"):
        with self.lock:
            tid = f"TNK-{int(time.time() * 1000) % 100000}"
            tanque = {
                "id": tid,
                "modelo": modelo,
                "blindagem": TANQUES_CATALOGO.get(modelo, {}).get("blindagem", 100),
                "status": "ATIVO",
                "spawn_em": time.strftime("%H:%M:%S"),
            }
            self.state["tanques_lista"].append(tanque)
            self.state["tanques_ativos"] = len([t for t in self.state["tanques_lista"] if t["status"] == "ATIVO"])
            self.state["copiloto_fala"] = f"Alerta tatico: drone {modelo} ({tid}) registrado no radar."
            self._registrar(f"Tanque spawnado: {modelo} ({tid})")
            self._salvar()
            return self.snapshot()

    def destruir_tanque(self, tid=None):
        with self.lock:
            alvo = None
            for t in self.state["tanques_lista"]:
                if t["status"] == "ATIVO" and (tid is None or t["id"] == tid):
                    alvo = t
                    break
            if alvo:
                alvo["status"] = "DESTRUIDO"
                self.state["tanques_destruidos"] += 1
                self.state["medo_inimigos"] = min(100, self.state["medo_inimigos"] + 12)
                self.state["copiloto_fala"] = f"Alvo {alvo['modelo']} ({alvo['id']}) neutralizado."
                self._registrar(f"Tanque destruido: {alvo['modelo']} ({alvo['id']})")
            self.state["tanques_ativos"] = len([t for t in self.state["tanques_lista"] if t["status"] == "ATIVO"])
            self._salvar()
            return self.snapshot()

    def conselho_ia(self, tema="geral"):
        with self.lock:
            conselho = random.choice(CONSELHOS_IA.get(tema, CONSELHOS_IA["geral"]))
            self.state["copiloto_fala"] = f"[IA] {conselho}"
            self._registrar(f"Conselho IA ({tema}): {conselho}")
            self._salvar()
            return self.snapshot()

    def processar_comando(self, cmd):
        c = (cmd or "").strip().lower()
        if c in ("nocaute", "ko", "+1", "hit"):
            return self.nocaute_instantaneo(1, "COMANDO")
        if c.startswith("tanque"):
            partes = c.split()
            modelo = partes[1].capitalize() if len(partes) > 1 else "Rattler"
            return self.spawn_tanque(modelo)
        if c in ("destruir", "boom", "neutralizar"):
            return self.destruir_tanque()
        if c in ("reset", "reset_combo"):
            return self.reset_combo()
        if c in ("/conselho", "conselho", "dica"):
            return self.conselho_ia("geral")
        if c in ("/furtividade", "furtividade", "stealth"):
            return self.conselho_ia("furtividade")
        if c in ("/combate", "combate", "luta"):
            return self.conselho_ia("combate")
        if c in ("/tanques", "tanques", "drones"):
            return self.conselho_ia("tanques")
        if c in ("/gadgets", "gadgets", "equipamento"):
            return self.conselho_ia("gadgets")
        if c in ("/medo", "medo", "terror"):
            return self.conselho_ia("medo")
        if c in ("/radar", "radar", "scan"):
            with self.lock:
                self.state["modo"] = "VARREDURA_DETETIVE"
                msg = f"Radar ativo: {self.state['tanques_ativos']} tanque(s) e {self.state['medo_inimigos']}% de medo detectados."
                self.state["copiloto_fala"] = msg
                self._registrar(f"Radar: {msg}")
                self._salvar()
                return self.snapshot()
        if c in ("/batmovel", "batmovel", "carro"):
            return self.conselho_ia("batmovel")
        if c in ("/resumo", "resumo", "status"):
            with self.lock:
                msg = (
                    f"Resumo: {self.state['nocautes']} nocautes, combo max {self.state['combo_max']}x, "
                    f"{self.state['tanques_destruidos']} tanques destruidos, medo {self.state['medo_inimigos']}%."
                )
                self.state["copiloto_fala"] = msg
                self._registrar("Resumo tatico solicitado")
                self._salvar()
                return self.snapshot()
        if c in ("/emergencia", "emergencia", "alfred"):
            with self.lock:
                self.state["modo"] = "ALERTA_MAXIMO"
                msg = "Protocolo de emergencia ativado. Use fumaca, suba para as gargulas e recupere o controle do espaco."
                self.state["copiloto_fala"] = msg
                self._registrar("Protocolo de emergencia acionado")
                self._salvar()
                return self.snapshot()
        with self.lock:
            self.state["copiloto_fala"] = f"Comando recebido: {cmd}"
            self._registrar(f"Comando: {cmd}")
            self._salvar()
            return self.snapshot()

    def snapshot(self):
        with self.lock:
            return json.loads(json.dumps(self.state))


# ==============================================================================
# INTERFACE WEB UNIFICADA (EVOLUTION + SUBLIMINAL + ARKHAM)
# ==============================================================================

HTML_PAINEL = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SKYNET FUSION — Evolution + Arkham</title>
<style>
  :root { --bg:#080c12; --card:#101722; --border:#1f2f44; --accent:#58a6ff; --neon:#7ee787; --purple:#a371f7; }
  body { background:var(--bg); color:#e6edf3; font-family:system-ui,sans-serif; margin:0; padding:12px; }
  .tabs { display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin-bottom:12px; }
  .tab { background:#162030; color:#8b949e; border:1px solid var(--border); border-radius:10px; padding:10px; font-weight:700; cursor:pointer; }
  .tab.active { background:#1f6feb; color:#fff; border-color:#58a6ff; }
  .panel { display:none; }
  .panel.active { display:block; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:14px; margin-bottom:10px; }
  h1 { margin:0 0 6px; font-size:18px; color:var(--accent); }
  .grid { display:grid; grid-template-columns:repeat(2,1fr); gap:8px; }
  .metric { background:#0b1119; border-radius:8px; padding:10px; text-align:center; }
  .val { font-size:24px; font-weight:700; color:#79c0ff; }
  .lbl { font-size:11px; color:#8b949e; }
  button { width:100%; padding:10px; border:none; border-radius:8px; font-weight:700; font-size:13px; margin-top:6px; cursor:pointer; }
  .btn-ko { background:#238636; color:#fff; }
  .btn-tnk { background:#1f6feb; color:#fff; }
  .btn-dst { background:#da3633; color:#fff; }
  .btn-rst { background:#30363d; color:#e6edf3; }
  .btn-ia { background:#6e40c9; color:#fff; }
  input, select, textarea { width:100%; box-sizing:border-box; background:#0b1119; color:#e6edf3; border:1px solid var(--border); border-radius:8px; padding:10px; font-size:14px; margin-top:6px; }
  .chat-box { max-height:260px; overflow:auto; font-size:13px; line-height:1.45; white-space:pre-wrap; }
  .msg-u { color:#79c0ff; margin-bottom:8px; }
  .msg-a { color:#c9d1d9; margin-bottom:8px; background:#0b1119; padding:8px; border-radius:8px; border-left:3px solid var(--purple); }
  .cmd-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:6px; }
  .log { font-family:monospace; font-size:12px; color:#9fb1c1; max-height:160px; overflow:auto; }
</style>
</head>
<body>
  <div class="tabs">
    <button class="tab active" onclick="abrirAba('evo', this)">EVOLUTION IA</button>
    <button class="tab" onclick="abrirAba('sub', this)">SUBLIMINAL</button>
    <button class="tab" onclick="abrirAba('ark', this)">ARKHAM TATICO</button>
  </div>

  <!-- ABA 1: CHAT SKYNET EVOLUTION -->
  <div id="tab-evo" class="panel active">
    <div class="card">
      <h1>SKYNET EVOLUTION</h1>
      <div class="grid">
        <div class="metric"><div class="val" id="xp">100</div><div class="lbl">XP Total</div></div>
        <div class="metric"><div class="val" id="log10">2.0000</div><div class="lbl">Score log10</div></div>
      </div>
    </div>
    <div class="card">
      <div class="chat-box" id="chat-box"></div>
      <input id="chat-input" placeholder="Fale com a Skynet ou peça um subliminal..." />
      <button class="btn-ia" onclick="enviarChat()">ENVIAR PARA SKYNET</button>
    </div>
  </div>

  <!-- ABA 2: GERADOR SUBLIMINAL -->
  <div id="tab-sub" class="panel">
    <div class="card">
      <h1>GERADOR SUBLIMINAL</h1>
      <select id="arq">
        <option value="batman">Batman / Bruce Wayne</option>
        <option value="ayanokoji">Kiyotaka Ayanokoji</option>
        <option value="light">Light Yagami</option>
        <option value="johan">Johan Liebert</option>
        <option value="foco_total">Foco & Disciplina</option>
      </select>
      <input id="tema-sub" placeholder="Ou digite qualquer tema personalizado..." />
      <button class="btn-ko" onclick="gerarSubliminal()">GERAR SUBLIMINAL AGORA</button>
    </div>
    <div class="card">
      <div class="lbl">Ultimo Subliminal Gerado</div>
      <div class="chat-box" id="sub-out" style="margin-top:6px;">Nenhum gerado ainda.</div>
    </div>
  </div>

  <!-- ABA 3: COPILOTO ARKHAM -->
  <div id="tab-ark" class="panel">
    <div class="card">
      <h1>SKYNET ARKHAM — COPILOTO</h1>
      <div id="fala" style="color:#c9d1d9;font-size:13px;">Carregando...</div>
    </div>
    <div class="card grid">
      <div class="metric"><div class="val" id="nocautes">0</div><div class="lbl">Nocautes</div></div>
      <div class="metric"><div class="val" id="combo">0x</div><div class="lbl">Combo</div></div>
      <div class="metric"><div class="val" id="medo">0%</div><div class="lbl">Medo Inimigo</div></div>
      <div class="metric"><div class="val" id="tanques">0</div><div class="lbl">Tanques Ativos</div></div>
    </div>
    <div class="card">
      <button class="btn-ko" onclick="acaoArk('/api/nocaute')">+1 NOCAUTE INSTANTANEO</button>
      <button class="btn-tnk" onclick="acaoArk('/api/tanque/spawn?modelo=Rattler')">+ SPAWN TANQUE (RADAR)</button>
      <button class="btn-dst" onclick="acaoArk('/api/tanque/destruir')">NEUTRALIZAR TANQUE</button>
      <button class="btn-rst" onclick="acaoArk('/api/reset_combo')">RESET COMBO</button>
    </div>
    <div class="card">
      <div class="lbl" style="margin-bottom:6px;">Comandos Taticos de IA</div>
      <div class="cmd-grid">
        <button class="btn-ia" onclick="cmdArk('/conselho')">/conselho</button>
        <button class="btn-ia" onclick="cmdArk('/furtividade')">/furtividade</button>
        <button class="btn-ia" onclick="cmdArk('/combate')">/combate</button>
        <button class="btn-ia" onclick="cmdArk('/tanques')">/tanques</button>
        <button class="btn-ia" onclick="cmdArk('/gadgets')">/gadgets</button>
        <button class="btn-ia" onclick="cmdArk('/medo')">/medo</button>
        <button class="btn-ia" onclick="cmdArk('/radar')">/radar</button>
        <button class="btn-ia" onclick="cmdArk('/batmovel')">/batmovel</button>
        <button class="btn-ia" onclick="cmdArk('/resumo')">/resumo</button>
        <button class="btn-ia" onclick="cmdArk('/emergencia')">/emergencia</button>
      </div>
    </div>
    <div class="card">
      <div class="lbl" style="margin-bottom:6px;">Log em Tempo Real</div>
      <div class="log" id="log"></div>
    </div>
  </div>

<script>
function abrirAba(id, el) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById('tab-' + id).classList.add('active');
  el.classList.add('active');
}
function renderEvo(e) {
  document.getElementById('xp').textContent = e.xp;
  document.getElementById('log10').textContent = Number(e.nivel_log10).toFixed(4);
  document.getElementById('sub-out').textContent = e.ultimo_subliminal || 'Nenhum gerado ainda.';
  document.getElementById('chat-box').innerHTML = (e.mensagens || []).map(m =>
    m.autor === 'ADRIAN'
      ? '<div class="msg-u"><b>ADRIAN:</b> ' + m.texto + '</div>'
      : '<div class="msg-a"><b>SKYNET:</b> ' + m.texto + '</div>'
  ).join('');
}
function renderArk(a) {
  document.getElementById('nocautes').textContent = a.nocautes;
  document.getElementById('combo').textContent = a.combo + 'x';
  document.getElementById('medo').textContent = a.medo_inimigos + '%';
  document.getElementById('tanques').textContent = a.tanques_ativos;
  document.getElementById('fala').textContent = a.copiloto_fala;
  document.getElementById('log').innerHTML = (a.historico || []).map(x => '<div>' + x + '</div>').join('');
}
async function carregarTudo() {
  const r = await fetch('/api/fusion_state');
  const d = await r.json();
  renderEvo(d.evolution);
  renderArk(d.arkham);
}
async function enviarChat() {
  const inp = document.getElementById('chat-input');
  const txt = inp.value.trim();
  if (!txt) return;
  inp.value = '';
  const r = await fetch('/api/chat?msg=' + encodeURIComponent(txt), {method:'POST'});
  renderEvo(await r.json());
}
async function gerarSubliminal() {
  const arq = document.getElementById('arq').value;
  const tema = document.getElementById('tema-sub').value.trim();
  const q = tema ? ('tema=' + encodeURIComponent(tema)) : ('arquetipo=' + encodeURIComponent(arq));
  const r = await fetch('/api/subliminal?' + q, {method:'POST'});
  renderEvo(await r.json());
}
async function acaoArk(url) {
  const r = await fetch(url, {method:'POST'});
  renderArk(await r.json());
}
function cmdArk(c) { acaoArk('/api/comando?cmd=' + encodeURIComponent(c)); }
carregarTudo();
setInterval(carregarTudo, 2000);
</script>
</body>
</html>
"""

EVOLUTION = SkynetEvolution()
COPILOTO = CopilotoArkham()


class FusionHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_html(self, html, status=200):
        raw = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._send_html(HTML_PAINEL)
            return
        if parsed.path == "/api/fusion_state":
            self._send_json({"evolution": EVOLUTION.snapshot(), "arkham": COPILOTO.snapshot()})
            return
        if parsed.path == "/api/state":
            self._send_json(COPILOTO.snapshot())
            return
        self._send_json({"ok": False, "erro": "rota nao encontrada"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        if parsed.path == "/api/chat":
            msg = qs.get("msg", [""])[0]
            self._send_json(EVOLUTION.conversar(msg))
            return
        if parsed.path == "/api/subliminal":
            tema = qs.get("tema", [""])[0]
            arq = qs.get("arquetipo", [""])[0]
            self._send_json(EVOLUTION.gerar_subliminal(tema, arq))
            return
        if parsed.path == "/api/nocaute":
            self._send_json(COPILOTO.nocaute_instantaneo(1, "API_INSTANTANEA"))
            return
        if parsed.path == "/api/tanque/spawn":
            modelo = qs.get("modelo", ["Rattler"])[0]
            self._send_json(COPILOTO.spawn_tanque(modelo))
            return
        if parsed.path == "/api/tanque/destruir":
            self._send_json(COPILOTO.destruir_tanque())
            return
        if parsed.path == "/api/reset_combo":
            self._send_json(COPILOTO.reset_combo())
            return
        if parsed.path == "/api/comando":
            cmd_txt = qs.get("cmd", [""])[0]
            self._send_json(COPILOTO.processar_comando(cmd_txt))
            return
        self._send_json({"ok": False, "erro": "rota nao encontrada"}, 404)

    def log_message(self, fmt, *args):
        return


# === BANCO TATICO ESTENDIDO DE GOTHAM (FUSAO) ===
SETORES_GOTHAM = [
    {"id": "BLEAKE-01", "ilha": "Bleake Island", "nivel_ameaca": "ALTO", "drones_padrao": 4},
    {"id": "MIAGANI-01", "ilha": "Miagani Island", "nivel_ameaca": "CRITICO", "drones_padrao": 6},
    {"id": "FOUNDERS-01", "ilha": "Founders' Island", "nivel_ameaca": "MAXIMO", "drones_padrao": 8},
]

BANCO_TATICO_PRESETS = [
    {"id": "OP-00001", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00002", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00003", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00004", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00005", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00006", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00007", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00008", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00009", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00010", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00011", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00012", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00013", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00014", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00015", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00016", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00017", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00018", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00019", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00020", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00021", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00022", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00023", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00024", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00025", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00026", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00027", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00028", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00029", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00030", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00031", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00032", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00033", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00034", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00035", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00036", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00037", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00038", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00039", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00040", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00041", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00042", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00043", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00044", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00045", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00046", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00047", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00048", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00049", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00050", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00051", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00052", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00053", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00054", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00055", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00056", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00057", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00058", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00059", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00060", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00061", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00062", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00063", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00064", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00065", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00066", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00067", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00068", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00069", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00070", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00071", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00072", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00073", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00074", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00075", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00076", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00077", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00078", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00079", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00080", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00081", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00082", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00083", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00084", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00085", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00086", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00087", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00088", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00089", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00090", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00091", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00092", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00093", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00094", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00095", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00096", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00097", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00098", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00099", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00100", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00101", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00102", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00103", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00104", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00105", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00106", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00107", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00108", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00109", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00110", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00111", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00112", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00113", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00114", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00115", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00116", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00117", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00118", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00119", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00120", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00121", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00122", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00123", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00124", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00125", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00126", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00127", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00128", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00129", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00130", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00131", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00132", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00133", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00134", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00135", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00136", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00137", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00138", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00139", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00140", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00141", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00142", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00143", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00144", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00145", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00146", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00147", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00148", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00149", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00150", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00151", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00152", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00153", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00154", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00155", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00156", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00157", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00158", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00159", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00160", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00161", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00162", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00163", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00164", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00165", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00166", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00167", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00168", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00169", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00170", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00171", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00172", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00173", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00174", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00175", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00176", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00177", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00178", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00179", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00180", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00181", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00182", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00183", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00184", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00185", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00186", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00187", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00188", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00189", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00190", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00191", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00192", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00193", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00194", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00195", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00196", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00197", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00198", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00199", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00200", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00201", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00202", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00203", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00204", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00205", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00206", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00207", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00208", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00209", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00210", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00211", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00212", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00213", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00214", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00215", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00216", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00217", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00218", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00219", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00220", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00221", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00222", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00223", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00224", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00225", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00226", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00227", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00228", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00229", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00230", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00231", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00232", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00233", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00234", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00235", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00236", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00237", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00238", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00239", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00240", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00241", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00242", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00243", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00244", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00245", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00246", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00247", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00248", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00249", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00250", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00251", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00252", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00253", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00254", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00255", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00256", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00257", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00258", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00259", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00260", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00261", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00262", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00263", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00264", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00265", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00266", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00267", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00268", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00269", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00270", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00271", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00272", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00273", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00274", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00275", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00276", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00277", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00278", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00279", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00280", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00281", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00282", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00283", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00284", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00285", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00286", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00287", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00288", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00289", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00290", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00291", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00292", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00293", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00294", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00295", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00296", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00297", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00298", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00299", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00300", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00301", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00302", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00303", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00304", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00305", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00306", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00307", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00308", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00309", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00310", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00311", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00312", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00313", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00314", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00315", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00316", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00317", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00318", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00319", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00320", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00321", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00322", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00323", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00324", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00325", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00326", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00327", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00328", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00329", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00330", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00331", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00332", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00333", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00334", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00335", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00336", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00337", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00338", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00339", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00340", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00341", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00342", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00343", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00344", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00345", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00346", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00347", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00348", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00349", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00350", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00351", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00352", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00353", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00354", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00355", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00356", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00357", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00358", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00359", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00360", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00361", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00362", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00363", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00364", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00365", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00366", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00367", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00368", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00369", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00370", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00371", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00372", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00373", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00374", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00375", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00376", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00377", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00378", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00379", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00380", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00381", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00382", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00383", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00384", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00385", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00386", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00387", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00388", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00389", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00390", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00391", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00392", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00393", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00394", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00395", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00396", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00397", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00398", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00399", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00400", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00401", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00402", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00403", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00404", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00405", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00406", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00407", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00408", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00409", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00410", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00411", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00412", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00413", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00414", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00415", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00416", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00417", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00418", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00419", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00420", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00421", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00422", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00423", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00424", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00425", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00426", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00427", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00428", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00429", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00430", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00431", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00432", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00433", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00434", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00435", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00436", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00437", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00438", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00439", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00440", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00441", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00442", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00443", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00444", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00445", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00446", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00447", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00448", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00449", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00450", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00451", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00452", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00453", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00454", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00455", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00456", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00457", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00458", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00459", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00460", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00461", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00462", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00463", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00464", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00465", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00466", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00467", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00468", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00469", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00470", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00471", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00472", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00473", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00474", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00475", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00476", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00477", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00478", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00479", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00480", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00481", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00482", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00483", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00484", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00485", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00486", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00487", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00488", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00489", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00490", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00491", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00492", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00493", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00494", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00495", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00496", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00497", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00498", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00499", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00500", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00501", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00502", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00503", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00504", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00505", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00506", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00507", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00508", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00509", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00510", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00511", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00512", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00513", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00514", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00515", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00516", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00517", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00518", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00519", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00520", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00521", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00522", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00523", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00524", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00525", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00526", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00527", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00528", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00529", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00530", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00531", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00532", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00533", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00534", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00535", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00536", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00537", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00538", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00539", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00540", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00541", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00542", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00543", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00544", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00545", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00546", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00547", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00548", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00549", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00550", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00551", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00552", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00553", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00554", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00555", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00556", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00557", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00558", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00559", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00560", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00561", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00562", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00563", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00564", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00565", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00566", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00567", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00568", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00569", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00570", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00571", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00572", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00573", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00574", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00575", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00576", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00577", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00578", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00579", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00580", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00581", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00582", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00583", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00584", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00585", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00586", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00587", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00588", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00589", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00590", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00591", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00592", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00593", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00594", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00595", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00596", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00597", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00598", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00599", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00600", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00601", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00602", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00603", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00604", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00605", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00606", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00607", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00608", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00609", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00610", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00611", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00612", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00613", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00614", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00615", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00616", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00617", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00618", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00619", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00620", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00621", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00622", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00623", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00624", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00625", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00626", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00627", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00628", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00629", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00630", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00631", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00632", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00633", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00634", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00635", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00636", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00637", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00638", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00639", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00640", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00641", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00642", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00643", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00644", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00645", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00646", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00647", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00648", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00649", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00650", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00651", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00652", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00653", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00654", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00655", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00656", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00657", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00658", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00659", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00660", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00661", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00662", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00663", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00664", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00665", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00666", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00667", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00668", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00669", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00670", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00671", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00672", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00673", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00674", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00675", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00676", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00677", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00678", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00679", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00680", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00681", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00682", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00683", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00684", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00685", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00686", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00687", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00688", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00689", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00690", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00691", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00692", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00693", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00694", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00695", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00696", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00697", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00698", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00699", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00700", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00701", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00702", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00703", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00704", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00705", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00706", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00707", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00708", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00709", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00710", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00711", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00712", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00713", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00714", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00715", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00716", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00717", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00718", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00719", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00720", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00721", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00722", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00723", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00724", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00725", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00726", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00727", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00728", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00729", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00730", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00731", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00732", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00733", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00734", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00735", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00736", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00737", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00738", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00739", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00740", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00741", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00742", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00743", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00744", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00745", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00746", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00747", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00748", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00749", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00750", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00751", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00752", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00753", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00754", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00755", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00756", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00757", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00758", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00759", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00760", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00761", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00762", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00763", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00764", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00765", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00766", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00767", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00768", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00769", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00770", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00771", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00772", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00773", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00774", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00775", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00776", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00777", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00778", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00779", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00780", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00781", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00782", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00783", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00784", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00785", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00786", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00787", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00788", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00789", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00790", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00791", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00792", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00793", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00794", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00795", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00796", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00797", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00798", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00799", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00800", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00801", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00802", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00803", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00804", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00805", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00806", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00807", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00808", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00809", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00810", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00811", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00812", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00813", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00814", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00815", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00816", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00817", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00818", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00819", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00820", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00821", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00822", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00823", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00824", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00825", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00826", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00827", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00828", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00829", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00830", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00831", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00832", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00833", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00834", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00835", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00836", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00837", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00838", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00839", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00840", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00841", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00842", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00843", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00844", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00845", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00846", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00847", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00848", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00849", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00850", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00851", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00852", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00853", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00854", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00855", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00856", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00857", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00858", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00859", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00860", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00861", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00862", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00863", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00864", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00865", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00866", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00867", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00868", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00869", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00870", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00871", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00872", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00873", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00874", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00875", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00876", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00877", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00878", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00879", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00880", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00881", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00882", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00883", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00884", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00885", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00886", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00887", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00888", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00889", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00890", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00891", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00892", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00893", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00894", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00895", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00896", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00897", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00898", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00899", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00900", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00901", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00902", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00903", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00904", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00905", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00906", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00907", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00908", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00909", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00910", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00911", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00912", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00913", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00914", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00915", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00916", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00917", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00918", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00919", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00920", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00921", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00922", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00923", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00924", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00925", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00926", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00927", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00928", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00929", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00930", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00931", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00932", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00933", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00934", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00935", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00936", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00937", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00938", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00939", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00940", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00941", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00942", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00943", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00944", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00945", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00946", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00947", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00948", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00949", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00950", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00951", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00952", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00953", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00954", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00955", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00956", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00957", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00958", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00959", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00960", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00961", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00962", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00963", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00964", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00965", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00966", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00967", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00968", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00969", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00970", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00971", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00972", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00973", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00974", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00975", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00976", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00977", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00978", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00979", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00980", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00981", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00982", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00983", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00984", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00985", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00986", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00987", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00988", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00989", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00990", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00991", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00992", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00993", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00994", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00995", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00996", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00997", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00998", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-00999", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01000", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01001", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01002", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01003", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01004", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01005", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01006", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01007", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01008", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01009", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01010", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01011", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01012", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01013", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01014", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01015", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01016", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01017", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01018", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01019", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01020", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01021", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01022", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01023", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01024", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01025", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01026", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01027", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01028", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01029", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01030", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01031", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01032", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01033", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01034", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01035", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01036", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01037", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01038", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01039", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01040", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01041", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01042", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01043", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01044", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01045", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01046", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01047", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01048", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01049", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01050", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01051", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01052", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01053", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01054", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01055", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01056", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01057", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01058", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01059", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01060", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01061", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01062", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01063", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01064", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01065", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01066", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01067", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01068", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01069", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01070", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01071", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01072", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01073", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01074", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01075", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01076", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01077", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01078", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01079", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01080", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01081", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01082", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01083", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01084", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01085", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01086", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01087", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01088", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01089", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01090", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01091", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01092", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01093", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01094", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01095", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01096", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01097", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01098", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01099", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01100", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01101", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01102", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01103", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01104", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01105", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01106", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01107", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01108", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01109", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01110", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01111", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01112", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01113", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01114", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01115", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01116", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01117", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01118", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01119", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01120", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01121", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01122", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01123", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01124", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01125", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01126", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01127", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01128", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01129", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01130", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01131", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01132", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01133", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01134", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01135", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01136", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01137", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01138", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01139", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01140", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01141", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01142", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01143", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01144", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01145", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01146", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01147", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01148", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01149", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01150", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01151", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01152", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01153", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01154", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01155", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01156", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01157", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01158", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01159", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01160", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01161", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01162", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01163", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01164", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01165", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01166", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01167", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01168", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01169", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01170", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01171", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01172", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01173", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01174", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01175", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01176", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01177", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01178", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01179", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01180", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01181", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01182", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01183", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01184", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01185", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01186", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01187", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01188", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01189", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01190", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01191", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01192", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01193", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01194", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01195", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01196", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01197", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01198", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01199", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01200", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01201", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01202", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01203", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01204", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01205", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01206", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01207", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01208", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01209", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01210", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01211", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01212", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01213", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01214", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01215", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01216", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01217", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01218", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01219", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01220", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01221", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01222", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01223", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01224", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01225", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01226", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01227", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01228", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01229", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01230", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01231", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01232", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01233", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01234", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01235", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01236", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01237", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01238", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01239", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01240", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01241", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01242", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01243", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01244", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01245", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01246", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01247", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01248", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01249", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01250", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01251", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01252", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01253", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01254", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01255", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01256", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01257", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01258", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01259", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01260", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01261", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01262", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01263", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01264", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01265", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01266", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01267", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01268", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01269", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01270", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01271", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01272", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01273", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01274", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01275", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01276", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01277", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01278", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01279", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01280", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01281", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01282", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01283", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01284", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01285", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01286", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01287", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01288", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01289", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01290", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01291", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01292", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01293", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01294", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01295", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01296", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01297", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01298", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01299", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01300", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01301", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01302", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01303", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01304", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01305", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01306", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01307", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01308", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01309", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01310", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01311", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01312", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01313", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01314", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01315", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01316", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01317", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01318", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01319", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01320", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01321", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01322", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01323", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01324", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01325", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01326", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01327", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01328", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01329", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01330", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01331", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01332", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01333", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01334", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01335", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01336", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01337", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01338", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01339", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01340", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01341", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01342", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01343", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01344", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01345", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01346", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01347", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01348", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01349", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01350", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01351", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01352", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01353", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01354", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01355", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01356", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01357", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01358", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01359", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01360", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01361", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01362", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01363", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01364", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01365", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01366", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01367", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01368", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01369", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01370", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01371", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01372", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01373", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01374", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01375", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01376", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01377", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01378", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01379", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01380", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01381", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01382", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01383", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01384", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01385", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01386", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01387", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01388", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01389", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01390", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01391", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01392", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01393", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01394", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01395", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01396", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01397", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01398", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01399", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01400", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01401", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01402", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01403", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01404", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01405", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01406", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01407", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01408", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01409", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01410", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01411", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01412", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01413", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01414", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01415", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01416", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01417", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01418", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01419", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01420", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01421", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01422", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01423", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01424", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01425", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01426", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01427", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01428", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01429", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01430", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01431", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01432", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01433", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01434", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01435", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01436", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01437", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01438", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01439", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01440", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01441", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01442", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01443", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01444", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01445", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01446", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01447", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01448", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01449", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01450", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01451", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01452", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01453", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01454", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01455", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01456", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01457", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01458", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01459", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01460", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01461", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01462", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01463", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01464", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01465", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01466", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01467", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01468", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01469", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01470", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01471", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01472", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01473", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01474", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01475", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01476", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01477", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01478", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01479", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01480", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01481", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01482", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01483", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01484", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01485", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01486", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01487", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01488", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01489", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01490", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01491", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01492", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01493", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01494", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01495", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01496", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01497", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01498", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01499", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01500", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01501", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01502", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01503", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01504", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01505", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01506", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01507", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01508", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01509", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01510", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01511", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01512", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01513", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01514", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01515", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01516", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01517", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01518", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01519", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01520", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01521", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01522", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01523", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01524", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01525", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01526", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01527", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01528", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01529", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01530", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01531", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01532", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01533", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01534", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01535", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01536", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01537", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01538", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01539", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01540", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01541", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01542", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01543", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01544", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01545", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01546", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01547", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01548", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01549", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01550", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01551", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01552", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01553", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01554", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01555", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01556", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01557", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01558", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01559", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01560", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01561", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01562", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01563", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01564", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01565", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01566", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01567", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01568", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01569", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01570", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01571", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01572", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01573", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01574", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01575", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01576", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01577", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01578", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01579", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01580", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01581", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01582", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01583", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01584", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01585", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01586", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01587", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01588", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01589", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01590", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01591", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01592", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01593", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01594", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01595", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01596", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01597", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01598", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01599", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01600", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01601", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01602", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01603", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01604", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01605", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01606", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01607", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01608", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01609", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01610", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01611", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01612", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01613", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01614", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01615", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01616", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01617", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01618", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01619", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01620", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01621", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01622", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01623", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01624", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01625", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01626", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01627", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01628", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01629", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01630", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01631", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01632", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01633", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01634", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01635", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01636", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01637", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01638", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01639", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01640", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01641", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01642", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01643", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01644", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01645", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01646", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01647", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01648", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01649", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01650", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01651", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01652", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01653", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01654", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01655", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01656", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01657", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01658", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01659", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01660", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01661", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01662", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01663", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01664", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01665", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01666", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01667", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01668", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01669", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01670", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01671", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01672", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01673", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01674", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01675", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01676", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01677", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01678", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01679", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01680", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01681", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01682", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01683", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01684", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01685", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01686", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01687", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01688", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01689", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01690", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01691", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01692", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01693", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01694", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01695", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01696", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01697", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01698", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01699", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01700", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01701", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01702", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01703", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01704", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01705", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01706", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01707", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01708", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01709", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01710", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01711", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01712", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01713", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01714", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01715", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01716", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01717", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01718", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01719", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01720", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01721", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01722", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01723", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01724", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01725", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01726", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01727", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01728", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01729", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01730", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01731", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01732", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01733", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01734", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01735", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01736", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01737", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01738", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01739", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01740", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01741", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01742", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01743", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01744", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01745", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01746", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01747", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01748", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01749", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01750", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01751", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01752", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01753", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01754", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01755", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01756", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01757", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01758", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01759", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01760", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01761", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01762", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01763", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01764", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01765", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01766", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01767", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01768", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01769", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01770", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01771", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01772", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01773", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01774", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01775", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01776", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01777", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01778", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01779", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01780", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01781", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01782", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01783", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01784", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01785", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01786", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01787", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01788", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01789", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01790", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01791", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01792", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01793", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01794", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01795", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01796", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01797", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01798", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01799", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01800", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01801", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01802", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01803", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01804", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01805", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01806", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01807", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01808", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01809", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01810", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01811", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01812", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01813", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01814", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01815", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01816", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01817", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01818", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01819", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01820", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01821", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01822", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01823", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01824", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01825", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01826", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01827", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01828", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01829", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01830", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01831", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01832", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01833", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01834", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01835", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01836", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01837", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01838", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01839", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01840", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01841", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01842", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01843", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01844", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01845", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01846", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01847", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01848", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01849", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01850", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01851", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01852", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01853", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01854", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01855", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01856", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01857", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01858", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01859", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01860", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01861", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01862", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01863", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01864", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01865", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01866", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01867", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01868", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01869", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01870", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01871", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01872", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01873", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01874", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01875", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01876", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01877", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01878", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01879", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01880", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01881", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01882", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01883", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01884", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01885", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01886", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01887", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01888", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01889", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01890", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01891", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01892", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01893", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01894", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01895", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01896", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01897", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01898", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01899", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01900", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01901", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01902", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01903", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01904", "ilha": "Founders' Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01905", "ilha": "Panessa Studios", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01906", "ilha": "Clock Tower", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01907", "ilha": "Stagg Airships", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01908", "ilha": "Bleake Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01909", "ilha": "Miagani Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01910", "ilha": "Founders' Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01911", "ilha": "Panessa Studios", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01912", "ilha": "Clock Tower", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01913", "ilha": "Stagg Airships", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01914", "ilha": "Bleake Island", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01915", "ilha": "Miagani Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01916", "ilha": "Founders' Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01917", "ilha": "Panessa Studios", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01918", "ilha": "Clock Tower", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01919", "ilha": "Stagg Airships", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01920", "ilha": "Bleake Island", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01921", "ilha": "Miagani Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01922", "ilha": "Founders' Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01923", "ilha": "Panessa Studios", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01924", "ilha": "Clock Tower", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.960, 40.040], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01925", "ilha": "Stagg Airships", "modelo": "Rattler", "prioridade": 1, "coordenada": [-73.950, 40.050], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01926", "ilha": "Bleake Island", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.940, 40.060], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01927", "ilha": "Miagani Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.930, 40.070], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01928", "ilha": "Founders' Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.920, 40.080], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01929", "ilha": "Panessa Studios", "modelo": "Cloudburst", "prioridade": 5, "coordenada": [-73.910, 40.090], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01930", "ilha": "Clock Tower", "modelo": "Rattler", "prioridade": 1, "coordenada": [-74.000, 40.000], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01931", "ilha": "Stagg Airships", "modelo": "Diamondback", "prioridade": 2, "coordenada": [-73.990, 40.010], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01932", "ilha": "Bleake Island", "modelo": "Mamba", "prioridade": 3, "coordenada": [-73.980, 40.020], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
    {"id": "OP-01933", "ilha": "Miagani Island", "modelo": "Cobra", "prioridade": 4, "coordenada": [-73.970, 40.030], "nota": "Protocolo tatico Arkham Knight pronto para telemetria instantanea e rastreamento de drones."},
]


def main():
    print(f"SKYNET FUSION (Evolution + Arkham) rodando em http://{HOST}:{PORT}")
    server = ThreadingHTTPServer((HOST, PORT), FusionHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando servidor...")
        server.server_close()


if __name__ == "__main__":
    main()
