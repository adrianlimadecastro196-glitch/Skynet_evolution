import os
import json
import time
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# ==============================================================================
# SKYNET ARKHAM - SISTEMA TÁTICO & PONTE XBOX / RADAR / COMANDOS DE IA
# ==============================================================================

MEMORIA_FILE = "memoria_skynet_arkham.json"

CONSELHOS_CAVALEIRO_ARKHAM = [
    {
        "id": 1,
        "categoria": "/furtividade",
        "titulo": "Domínio do Alto e Silêncio Absoluto",
        "conselho": "Nunca permaneça no nível do chão quando houver gárgulas, vigas ou dutos. Elimine o sentinela isolado na borda e reposicione-se antes que o alerta de rádio seja concluído."
    },
    {
        "id": 2,
        "categoria": "/combate",
        "titulo": "Fluxo Contínuo sem Quebra de Combo",
        "conselho": "Alternar entre golpe, esquiva (capa/rolamento) e contra-ataque mantém o multiplicador vivo. Priorize inimigos com escudos elétricos ou bastões de choque usando atordoamento com capa."
    },
    {
        "id": 3,
        "categoria": "/tanques",
        "titulo": "Flanqueamento contra Drones Rattler e Cobra",
        "conselho": "Contra alvos como o drone Rattler (TNK-45993), use cobertura sólida para quebrar linha de visão, ative o modo de batalha/mísseis teleguiados e ataque o núcleo traseiro exposto."
    },
    {
        "id": 4,
        "categoria": "/gadgets",
        "titulo": "Desarme Preventivo com Batarangues e Gel",
        "conselho": "Inutilize caixas de munição, torres e medics antes do confronto direto. O Gel Explosivo em rotas de patrulha cria emboscadas limpas sem expor sua posição."
    },
    {
        "id": 5,
        "categoria": "/medo",
        "titulo": "Guerra Psicológica e Quebra de Moral",
        "conselho": "Takedowns silenciosos visíveis a outros capangas elevam o Medo Inimigo. Inimigos apavorados erram tiros, hesitam e deixam brechas para nocautes múltiplos."
    },
    {
        "id": 6,
        "categoria": "/furtividade",
        "titulo": "Leitura de Rotas e Interferência de Rádio",
        "conselho": "Observe o padrão de patrulha por 10 segundos antes de agir. Neutralize primeiro quem carrega comunicador ou sensor térmico para cegar o restante do esquadrão."
    },
    {
        "id": 7,
        "categoria": "/combate",
        "titulo": "Controle de Multidão e Prioridade de Alvos",
        "conselho": "Em grupos grandes, neutralise inimigos de longo alcance ou com armas de fogo primeiro. Use arremesso de batarangue rápido para interromper ataques à distância no meio do combo."
    },
    {
        "id": 8,
        "categoria": "/tanques",
        "titulo": "Gestão de Energia e Esquiva Lateral",
        "conselho": "Evite gastar toda a carga de propulsão em linha reta; use impulsos laterais cronometrados logo após o travamento do laser inimigo para conservar energia para o contra-ataque."
    },
    {
        "id": 9,
        "categoria": "/gadgets",
        "titulo": "Combinação de Gadgets no Meio da Luta",
        "conselho": "Encadeie Batclaw para puxar inimigos isolados, congelamento ou choque para travar brutos e nocaute final nos alvos críticos antes que chamem reforços."
    },
    {
        "id": 10,
        "categoria": "/conselho",
        "titulo": "Disciplina do Cavaleiro: Planejamento e Execução",
        "conselho": "A força bruta sozinha falha contra exércitos organizados. Analise o radar, defina a ordem de alvos, mantenha a calma sob pressão e execute com precisão cirúrgica."
    }
]

ESTADO_INICIAL = {
    "sistema": "SKYNET ARKHAM",
    "alerta_tatico": "Alerta tatico: drone Rattler (TNK-45993) registrado no radar.",
    "nocautes": 0,
    "combo": 0,
    "medo_inimigo": 0,
    "tanques_ativos": 1,
    "radares_alvos": [
        {
            "codigo": "TNK-45993",
            "modelo": "Drone Rattler",
            "setor": "Setor Central - Gotham",
            "status": "ATIVO",
            "ameaca": "ALTA"
        }
    ],
    "ponte_xbox": {
        "ativa": False,
        "status": "AGUARDANDO_INICIALIZACAO",
        "ultima_sincronizacao": None,
        "ciclos": 0,
        "latencia_ms": 14
    },
    "logs": [
        "SKYNET ARKHAM inicializado com sucesso.",
        "Alerta tatico: drone Rattler (TNK-45993) registrado no radar."
    ]
}

_lock = threading.Lock()
_ponte_thread = None
_ponte_stop_event = threading.Event()


def _carregar_estado():
    if os.path.exists(MEMORIA_FILE):
        try:
            with open(MEMORIA_FILE, "r", encoding="utf-8") as f:
                dados = json.load(f)
                merged = dict(ESTADO_INICIAL)
                merged.update(dados)
                merged["ponte_xbox"] = {**ESTADO_INICIAL["ponte_xbox"], **dados.get("ponte_xbox", {})}
                return merged
        except Exception:
            pass
    return json.loads(json.dumps(ESTADO_INICIAL))


def _salvar_estado(estado):
    try:
        with open(MEMORIA_FILE, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[aviso] falha ao salvar memoria: {e}")


ESTADO = _carregar_estado()


def _registrar_log(mensagem):
    ts = datetime.now().strftime("%H:%M:%S")
    linha = f"[{ts}] {mensagem}"
    ESTADO["logs"].insert(0, linha)
    ESTADO["logs"] = ESTADO["logs"][:80]


def _loop_ponte_xbox():
    """Loop em background da ponte tática Xbox/Telemetria."""
    while not _ponte_stop_event.is_set():
        with _lock:
            if ESTADO["ponte_xbox"]["ativa"]:
                ESTADO["ponte_xbox"]["status"] = "CONECTADO_XBOX_BRIDGE"
                ESTADO["ponte_xbox"]["ciclos"] += 1
                ESTADO["ponte_xbox"]["ultima_sincronizacao"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                _salvar_estado(ESTADO)
        _ponte_stop_event.wait(5.0)


def _iniciar_ponte_xbox_background():
    """Inicializa com segurança a thread da ponte Xbox em background."""
    global _ponte_thread
    with _lock:
        ESTADO["ponte_xbox"]["ativa"] = True
        ESTADO["ponte_xbox"]["status"] = "INICIANDO_PONTE_XBOX"
        ESTADO["ponte_xbox"]["ultima_sincronizacao"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        _registrar_log("Ponte Xbox em background iniciada (_iniciar_ponte_xbox_background).")
        _salvar_estado(ESTADO)

    if _ponte_thread is None or not _ponte_thread.is_alive():
        _ponte_stop_event.clear()
        _ponte_thread = threading.Thread(target=_loop_ponte_xbox, name="SkynetXboxBridge", daemon=True)
        _ponte_thread.start()

    return ESTADO["ponte_xbox"]


_conselho_auto_thread = None
_conselho_auto_stop_event = threading.Event()
_conselho_auto_cursor = 0


def _emitir_conselho_automatico_cavaleiro_de_arkham():
    """Seleciona e registra automaticamente um conselho tático para o Cavaleiro de Arkham."""
    global _conselho_auto_cursor
    with _lock:
        if not CONSELHOS_CAVALEIRO_ARKHAM:
            return
        conselho = CONSELHOS_CAVALEIRO_ARKHAM[_conselho_auto_cursor % len(CONSELHOS_CAVALEIRO_ARKHAM)]
        _conselho_auto_cursor += 1
        ESTADO["ultimo_conselho_ia"] = {
            "id": conselho["id"],
            "categoria": conselho["categoria"],
            "titulo": conselho["titulo"],
            "conselho": conselho["conselho"],
            "modo": "AUTOMATICO",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        ESTADO["total_conselhos_ia"] = ESTADO.get("total_conselhos_ia", 0) + 1
        _registrar_log(
            f"IA deu conselho pro cavaleiro de arkham (#{conselho['id']} {conselho['titulo']}): {conselho['conselho']}"
        )
        _salvar_estado(ESTADO)


def _loop_conselhos_automaticos():
    """Thread autônoma que entrega conselhos ao Cavaleiro de Arkham sem intervenção manual."""
    if not _conselho_auto_stop_event.wait(2.0):
        _emitir_conselho_automatico_cavaleiro_de_arkham()
    while not _conselho_auto_stop_event.wait(12.0):
        _emitir_conselho_automatico_cavaleiro_de_arkham()


def _iniciar_conselhos_automaticos_background():
    """Inicia a thread autônoma de conselhos para o Cavaleiro de Arkham."""
    global _conselho_auto_thread
    if _conselho_auto_thread is None or not _conselho_auto_thread.is_alive():
        _conselho_auto_stop_event.clear()
        _conselho_auto_thread = threading.Thread(
            target=_loop_conselhos_automaticos,
            name="SkynetAutoAdvisorArkham",
            daemon=True
        )
        _conselho_auto_thread.start()


def processar_acao(acao):
    """Processa ações táticas do painel SKYNET ARKHAM."""
    with _lock:
        if acao == "nocaute_instantaneo":
            ESTADO["nocautes"] += 1
            ESTADO["combo"] += 1
            ESTADO["medo_inimigo"] = min(100, ESTADO["medo_inimigo"] + 15)
            _registrar_log(f"+1 NOCAUTE INSTANTANEO executado! Combo: {ESTADO['combo']}x | Medo: {ESTADO['medo_inimigo']}%")
        elif acao == "spawn_tanque":
            ESTADO["tanques_ativos"] += 1
            idx = 45993 + ESTADO["tanques_ativos"]
            codigo = f"TNK-{idx}"
            modelo = "Drone Rattler" if ESTADO["tanques_ativos"] % 2 == 1 else "Tanque Cobra"
            ESTADO["radares_alvos"].insert(0, {
                "codigo": codigo,
                "modelo": modelo,
                "setor": "Setor Gotham - Radar Ativo",
                "status": "ATIVO",
                "ameaca": "ALTA"
            })
            ESTADO["alerta_tatico"] = f"Alerta tatico: {modelo.lower()} ({codigo}) registrado no radar."
            _registrar_log(f"+ SPAWN TANQUE (RADAR): {modelo} ({codigo}) detectado. Tanques ativos: {ESTADO['tanques_ativos']}")
        elif acao == "neutralizar_tanque":
            if ESTADO["tanques_ativos"] > 0:
                ESTADO["tanques_ativos"] -= 1
                ESTADO["nocautes"] += 1
                ESTADO["combo"] += 2
                ESTADO["medo_inimigo"] = min(100, ESTADO["medo_inimigo"] + 25)
                removido = ESTADO["radares_alvos"].pop(0) if ESTADO["radares_alvos"] else {"codigo": "ALVO-RADAR"}
                if ESTADO["tanques_ativos"] == 0:
                    ESTADO["alerta_tatico"] = "Setor limpo: nenhum tanque hostil ativo no radar no momento."
                else:
                    prox = ESTADO["radares_alvos"][0]
                    ESTADO["alerta_tatico"] = f"Alerta tatico: {prox['modelo'].lower()} ({prox['codigo']}) registrado no radar."
                _registrar_log(f"NEUTRALIZAR TANQUE: {removido.get('codigo')} neutralizado! Tanques ativos: {ESTADO['tanques_ativos']}")
            else:
                _registrar_log("NEUTRALIZAR TANQUE: nenhum tanque ativo no radar para neutralizar.")
        elif acao == "reset_combo":
            ESTADO["combo"] = 0
            ESTADO["medo_inimigo"] = 0
            _registrar_log("RESET COMBO: multiplicador de combo e medo inimigo redefinidos para 0.")
        elif acao == "iniciar_ponte_xbox":
            pass
        _salvar_estado(ESTADO)

    if acao == "iniciar_ponte_xbox":
        _iniciar_ponte_xbox_background()

    return ESTADO


def processar_comando_ia(comando_raw):
    """Responde aos comandos de IA (+10 Conselhos Taticos)."""
    cmd = (comando_raw or "").strip().lower()
    if not cmd:
        cmd = "/conselho"

    if cmd == "/conselho":
        itens = CONSELHOS_CAVALEIRO_ARKHAM
        texto = " | ".join([f"#{c['id']} {c['titulo']}: {c['conselho']}" for c in itens])
        return {
            "comando": "/conselho",
            "titulo": "10 Conselhos Táticos do Cavaleiro de Arkham",
            "resumo": texto,
            "conselhos": itens
        }

    mapa_categorias = {
        "/furtividade": "Furtividade & Posicionamento",
        "/combate": "Combate Livre & Fluxo de Combo",
        "/tanques": "Combate Blindado & Radares (Rattler / Cobra)",
        "/gadgets": "Gadgets, Armadilhas & Controle de Campo",
        "/medo": "Intimidação & Medo Inimigo",
    }

    if cmd in mapa_categorias:
        filtrados = [c for c in CONSELHOS_CAVALEIRO_ARKHAM if c["categoria"] == cmd]
        if not filtrados:
            filtrados = CONSELHOS_CAVALEIRO_ARKHAM[:2]
        return {
            "comando": cmd,
            "titulo": mapa_categorias[cmd],
            "resumo": " — ".join([f"{c['titulo']}: {c['conselho']}" for c in filtrados]),
            "conselhos": filtrados
        }

    return {
        "comando": cmd,
        "titulo": "Diretriz Tática SKYNET ARKHAM",
        "resumo": f"Comando '{cmd}' interpretado: mantenha furtividade, monitore o radar e use /conselho para ver os 10 conselhos completos.",
        "conselhos": CONSELHOS_CAVALEIRO_ARKHAM
    }



ARQUETIPOS_SUBLIMINARES = {
    "foco": {
        "nome": "Foco Absoluto & Estratégia",
        "afirmacoes": [
            "Minha mente opera com clareza cirúrgica e foco inabalável.",
            "Elimino distrações com facilidade e executo cada plano até o fim.",
            "Cada minuto de concentração multiplica meus resultados."
        ]
    },
    "confianca": {
        "nome": "Presença & Confiança Fria",
        "afirmacoes": [
            "Mantenho calma absoluta sob pressão em qualquer ambiente.",
            "Minha postura transmite segurança natural e autocontrole.",
            "Confio na minha leitura de cenário e nas minhas decisões."
        ]
    },
    "mente": {
        "nome": "Mente Rápida & Memória",
        "afirmacoes": [
            "Absorvo padrões, conceitos e detalhes com rapidez e precisão.",
            "Minha memória retém informações importantes com clareza.",
            "Resolvo problemas complexos com lógica e calma."
        ]
    }
}


def responder_chat_skynet(mensagem_raw):
    """Responde no chat da IA SKYNET, incluindo pedidos de subliminares e arquétipos."""
    msg = (mensagem_raw or "").strip()
    low = msg.lower()
    if not msg:
        return {
            "resposta": "Estou online no núcleo SKYNET. Pode pedir ideias/roteiros de subliminares, arquétipos ou trocar ideia.",
            "subliminar": None
        }

    if any(k in low for k in ["subliminar", "subliminares", "afirmação", "afirmacao", "afirmações", "afirmacoes", "áudio", "audio"]):
        if any(k in low for k in ["foco", "estudo", "concentra", "estratégia", "estrategia"]):
            arq = ARQUETIPOS_SUBLIMINARES["foco"]
        elif any(k in low for k in ["confian", "calma", "presen", "frio", "postura", "influên", "influen"]):
            arq = ARQUETIPOS_SUBLIMINARES["confianca"]
        else:
            arq = ARQUETIPOS_SUBLIMINARES["mente"]

        linhas = "\n".join([f"• {a}" for a in arq["afirmacoes"]])
        texto = (
            f"Módulo Subliminar ativado — Arquétipo: {arq['nome']}.\n"
            f"Sugestão de base para sua faixa (camada de afirmações em voz baixa/mascarada + frequência ambiente):\n"
            f"{linhas}\n"
            f"Dica de produção: mantenha as afirmações no presente, diretas e em camadas equilibradas para não cansar o ouvido."
        )
        with _lock:
            ESTADO.setdefault("chat_skynet", []).insert(0, {
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "usuario": msg,
                "ia": texto
            })
            ESTADO["chat_skynet"] = ESTADO["chat_skynet"][:40]
            _registrar_log(f"Chat SKYNET (Subliminar - {arq['nome']}): {msg[:50]}")
            _salvar_estado(ESTADO)
        return {"resposta": texto, "subliminar": arq}

    if any(k in low for k in ["oi", "olá", "ola", "eai", "e aí", "salve", "tudo bem"]):
        resp = "Salve! Tô na escuta aqui no SKYNET. Quer montar afirmações de subliminar, testar um arquétipo ou conversar sobre algum projeto?"
    elif "arkham" in low or "tanque" in low or "rattler" in low:
        resp = "No modo SKYNET ARKHAM estou monitorando o radar e os 10 conselhos táticos. Se quiser focar em subliminares ou papo livre, é só mandar aqui no chat."
    else:
        resp = (
            f'Recebi sua mensagem: "{msg}". '
            "Posso te ajudar a estruturar afirmações de subliminar (foco, confiança, mente/estudo), "
            "criar variações de tema ou bater papo direto por aqui."
        )

    with _lock:
        ESTADO.setdefault("chat_skynet", []).insert(0, {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "usuario": msg,
            "ia": resp
        })
        ESTADO["chat_skynet"] = ESTADO["chat_skynet"][:40]
        _registrar_log(f"Chat SKYNET: {msg[:50]}")
        _salvar_estado(ESTADO)
    return {"resposta": resp, "subliminar": None}


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SKYNET ARKHAM — Console Tático</title>
  <style>
    :root {
      --bg: #070b12;
      --panel: #0e1522;
      --panel-2: #131d2e;
      --border: #22324d;
      --accent: #38bdf8;
      --accent-2: #f59e0b;
      --danger: #ef4444;
      --ok: #22c55e;
      --text: #e2e8f0;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: radial-gradient(circle at top, #101b2e 0%, var(--bg) 65%);
      color: var(--text);
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      padding: 20px;
      min-height: 100vh;
    }
    .container { max-width: 1120px; margin: 0 auto; }
    header {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 12px; padding: 18px 22px; background: var(--panel);
      border: 1px solid var(--border); border-radius: 14px; margin-bottom: 18px;
    }
    .brand { font-size: 1.5rem; font-weight: 800; letter-spacing: 2px; color: var(--accent); }
    .alert-banner {
      background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.45);
      color: #fde68a; padding: 10px 14px; border-radius: 10px; font-weight: 600;
    }
    .tabs { display: flex; gap: 10px; margin-bottom: 18px; flex-wrap: wrap; }
    .tab-btn {
      background: var(--panel); color: var(--muted); border: 1px solid var(--border);
      padding: 10px 18px; border-radius: 10px; cursor: pointer; font-weight: 700;
    }
    .tab-btn.active {
      background: rgba(56, 189, 248, 0.16); color: var(--accent); border-color: var(--accent);
    }
    .tab-content { display: none; }
    .tab-content.active { display: block; }
    .metrics {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px; margin-bottom: 18px;
    }
    .metric-card {
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 18px;
    }
    .metric-val { font-size: 2.1rem; font-weight: 800; color: #fff; margin-bottom: 4px; }
    .metric-lbl { color: var(--muted); font-size: 0.92rem; font-weight: 600; }
    .actions { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 20px; }
    button.action-btn {
      padding: 12px 16px; border-radius: 10px; border: 1px solid var(--border);
      background: var(--panel-2); color: #fff; font-weight: 700; cursor: pointer;
    }
    button.action-btn:hover { border-color: var(--accent); }
    .btn-danger { border-color: rgba(239, 68, 68, 0.5) !important; color: #fca5a5 !important; }
    .btn-ok { border-color: rgba(34, 197, 94, 0.5) !important; color: #86efac !important; }
    .grid-2 { display: grid; grid-template-columns: 1.2fr 1fr; gap: 16px; }
    @media (max-width: 820px) { .grid-2 { grid-template-columns: 1fr; } }
    .card {
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 18px;
    }
    .card h3 { margin-bottom: 12px; color: var(--accent); font-size: 1.05rem; }
    .cmd-pills { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
    .cmd-pill {
      background: var(--panel-2); border: 1px solid var(--border); color: var(--accent);
      padding: 6px 12px; border-radius: 999px; cursor: pointer; font-family: monospace; font-weight: 700;
    }
    .log-box {
      background: #06090f; border: 1px solid #1a263a; border-radius: 10px;
      padding: 12px; max-height: 240px; overflow-y: auto; font-family: monospace; font-size: 0.85rem;
    }
    .log-item { padding: 4px 0; border-bottom: 1px solid #111927; color: #cbd5e1; }
    .conselhos-grid {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px;
    }
    .conselho-card {
      background: var(--panel); border: 1px solid var(--border); border-left: 4px solid var(--accent);
      border-radius: 12px; padding: 16px;
    }
    .conselho-num { color: var(--accent-2); font-weight: 800; font-size: 0.85rem; margin-bottom: 4px; }
    .conselho-title { font-weight: 700; font-size: 1.05rem; margin-bottom: 6px; color: #fff; }
    .conselho-text { color: var(--muted); line-height: 1.45; font-size: 0.94rem; }
    .resposta-ia {
      margin-top: 10px; padding: 12px; border-radius: 10px;
      background: rgba(56, 189, 248, 0.08); border: 1px solid rgba(56, 189, 248, 0.3);
      font-size: 0.92rem; line-height: 1.5;
    }
      .mode-bar {
      display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px;
      padding: 10px; background: rgba(14, 21, 34, 0.85);
      border: 1px solid var(--border); border-radius: 12px;
    }
    .mode-btn {
      flex: 1; min-width: 220px; padding: 11px 16px; border-radius: 10px;
      border: 1px solid var(--border); background: var(--panel-2); color: var(--muted);
      font-weight: 800; cursor: pointer; text-align: center;
    }
    .mode-btn.active {
      background: linear-gradient(90deg, rgba(56,189,248,0.22), rgba(168,85,247,0.18));
      color: #fff; border-color: var(--accent);
    }
    .eye-stage {
      display: flex; align-items: center; gap: 18px; flex-wrap: wrap;
      padding: 16px; border-radius: 12px; background: #060a12;
      border: 1px solid #1e2d46; margin-bottom: 14px;
    }
    .eye-ring {
      width: 78px; height: 78px; border-radius: 50%; position: relative;
      display: flex; align-items: center; justify-content: center;
      background: radial-gradient(circle, rgba(56,189,248,0.25) 15%, rgba(15,23,42,0.95) 70%);
      border: 2px solid var(--accent);
      box-shadow: 0 0 22px rgba(56, 189, 248, 0.35);
      animation: girarOlho 6s linear infinite;
      flex-shrink: 0;
    }
    .eye-ring::before {
      content: ""; position: absolute; inset: 7px; border-radius: 50%;
      border: 2px dashed rgba(245, 158, 11, 0.75);
    }
    .eye-pupil {
      width: 24px; height: 24px; border-radius: 50%;
      background: radial-gradient(circle at 35% 35%, #fff, var(--accent) 55%, #0284c7 100%);
      box-shadow: 0 0 12px var(--accent);
    }
    @keyframes girarOlho {
      from { transform: rotate(0deg); }
      to { transform: rotate(360deg); }
    }
    .chat-box {
      background: #06090f; border: 1px solid #1a263a; border-radius: 10px;
      padding: 14px; max-height: 300px; overflow-y: auto; margin-bottom: 12px;
      display: flex; flex-direction: column; gap: 10px;
    }
    .msg-user {
      align-self: flex-end; background: rgba(56, 189, 248, 0.16);
      border: 1px solid rgba(56, 189, 248, 0.35); color: #e0f2fe;
      padding: 9px 13px; border-radius: 12px 12px 2px 12px; max-width: 85%;
      font-size: 0.92rem; white-space: pre-line;
    }
    .msg-ia {
      align-self: flex-start; background: rgba(15, 23, 42, 0.95);
      border: 1px solid var(--border); color: var(--text);
      padding: 10px 13px; border-radius: 12px 12px 12px 2px; max-width: 88%;
      font-size: 0.92rem; white-space: pre-line; line-height: 1.45;
    }
    .chat-row { display: flex; gap: 8px; }
    .chat-input {
      flex: 1; padding: 11px 14px; border-radius: 10px;
      border: 1px solid var(--border); background: var(--panel-2); color: #fff;
      font-size: 0.95rem;
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="mode-bar">
      <button id="mode-btn-arkham" class="mode-btn active" onclick="trocarModo('arkham')">Aba 1 • SKYNET ARKHAM (Radar, Combate &amp; Conselhos)</button>
      <button id="mode-btn-skynet" class="mode-btn" onclick="trocarModo('skynet')">Aba 2 • SKYNET IA, Olho Giratório &amp; Subliminares</button>
    </div>

    <div id="modo-arkham">
    <header>
      <div class="brand">SKYNET ARKHAM</div>
      <div id="alerta-tatico" class="alert-banner">Alerta tatico: drone Rattler (TNK-45993) registrado no radar.</div>
    </header>

    <div class="tabs">
      <button class="tab-btn active" onclick="abrirAba('radar', this)">Radar &amp; Combate Tático</button>
      <button class="tab-btn" onclick="abrirAba('conselhos', this)">10 Conselhos — Cavaleiro de Arkham</button>
      <button class="tab-btn" onclick="abrirAba('ponte', this)">Ponte Xbox &amp; Telemetria</button>
      <span style="margin-left:auto; align-self:center; font-size:0.85rem; color:#86efac; font-weight:700;">● IA Autônoma Ativa: Conselhos Automáticos para o Cavaleiro de Arkham</span>
    </div>

    <div id="tab-radar" class="tab-content active">
      <div class="metrics">
        <div class="metric-card">
          <div id="val-nocautes" class="metric-val">0</div>
          <div class="metric-lbl">Nocautes</div>
        </div>
        <div class="metric-card">
          <div id="val-combo" class="metric-val">0x</div>
          <div class="metric-lbl">Combo</div>
        </div>
        <div class="metric-card">
          <div id="val-medo" class="metric-val">0%</div>
          <div class="metric-lbl">Medo Inimigo</div>
        </div>
        <div class="metric-card">
          <div id="val-tanques" class="metric-val">1</div>
          <div class="metric-lbl">Tanques Ativos</div>
        </div>
      </div>

      <div class="actions">
        <button class="action-btn btn-ok" onclick="executarAcao('nocaute_instantaneo')">+1 NOCAUTE INSTANTANEO</button>
        <button class="action-btn" onclick="executarAcao('spawn_tanque')">+ SPAWN TANQUE (RADAR)</button>
        <button class="action-btn btn-danger" onclick="executarAcao('neutralizar_tanque')">NEUTRALIZAR TANQUE</button>
        <button class="action-btn" onclick="executarAcao('reset_combo')">RESET COMBO</button>
      </div>

      <div class="grid-2">
        <div class="card">
          <h3>Comandos de IA (+10 Conselhos Taticos)</h3>
          <div class="cmd-pills">
            <span class="cmd-pill" onclick="enviarComando('/conselho')">/conselho</span>
            <span class="cmd-pill" onclick="enviarComando('/furtividade')">/furtividade</span>
            <span class="cmd-pill" onclick="enviarComando('/combate')">/combate</span>
            <span class="cmd-pill" onclick="enviarComando('/tanques')">/tanques</span>
            <span class="cmd-pill" onclick="enviarComando('/gadgets')">/gadgets</span>
            <span class="cmd-pill" onclick="enviarComando('/medo')">/medo</span>
          </div>
          <div id="resposta-ia" class="resposta-ia">Clique em um comando (/conselho, /furtividade, /combate, /tanques, /gadgets, /medo) para consultar a IA tática.</div>
        </div>

        <div class="card">
          <h3>Registro de Operações (Radar &amp; Sistema)</h3>
          <div id="log-box" class="log-box"></div>
        </div>
      </div>
    </div>

    <div id="tab-conselhos" class="tab-content">
      <div class="card" style="margin-bottom: 16px;">
        <h3>10 Conselhos Táticos para o Cavaleiro de Arkham</h3>
        <p style="color: var(--muted);">Diretrizes completas de furtividade, fluxo de combate, neutralização de drones/tanques, gadgets e intimidação psicológica.</p>
      </div>
      <div id="conselhos-grid" class="conselhos-grid"></div>
    </div>

    <div id="tab-ponte" class="tab-content">
      <div class="card">
        <h3>Ponte Xbox em Background (_iniciar_ponte_xbox_background)</h3>
        <p style="color: var(--muted); margin-bottom: 12px;">Status da thread de background e sincronização tática.</p>
        <button class="action-btn btn-ok" onclick="executarAcao('iniciar_ponte_xbox')">ATIVAR / REINICIAR PONTE XBOX</button>
        <div id="ponte-status" class="resposta-ia" style="margin-top: 14px;">Verificando status da ponte Xbox...</div>
      </div>
    </div>
    </div>

    <div id="modo-skynet" style="display:none;">
      <div class="card">
        <div class="eye-stage">
          <div id="eye-spinner" class="eye-ring" title="Olho Giratório SKYNET">
            <div class="eye-pupil"></div>
          </div>
          <div>
            <h3 style="margin-bottom:4px;">SKYNET — Chat da IA, Olho Giratório &amp; Subliminares</h3>
            <p style="color: var(--muted); font-size: 0.92rem;">Converse com a IA, peça afirmações/roteiros de subliminares (foco, confiança, mente/estudo) ou acompanhe o olho giratório ativo.</p>
          </div>
        </div>

        <div class="cmd-pills">
          <span class="cmd-pill" onclick="pedirSubliminar('Quero um subliminar de foco absoluto e estratégia')">Subliminar: Foco</span>
          <span class="cmd-pill" onclick="pedirSubliminar('Quero um subliminar de confiança fria e presença')">Subliminar: Confiança</span>
          <span class="cmd-pill" onclick="pedirSubliminar('Quero um subliminar para mente rápida e memória')">Subliminar: Mente &amp; Memória</span>
          <span class="cmd-pill" onclick="alternarVelocidadeOlho()">Alternar Velocidade do Olho</span>
        </div>

        <div id="chat-box" class="chat-box">
          <div class="msg-ia">SKYNET online. Me diga qual subliminar você quer montar ou manda qualquer ideia no chat!</div>
        </div>

        <div class="chat-row">
          <input id="chat-input" class="chat-input" type="text" placeholder="Digite aqui para falar com a IA ou pedir um subliminar..." onkeydown="if(event.key==='Enter') enviarChatSkynet()" />
          <button class="action-btn btn-ok" onclick="enviarChatSkynet()">ENVIAR</button>
        </div>
      </div>
    </div>
  </div>

  <script>
    function abrirAba(nome, btn) {
      document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
      document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
      document.getElementById('tab-' + nome).classList.add('active');
      if (btn) btn.classList.add('active');
    }

    function renderEstado(data) {
      document.getElementById('alerta-tatico').textContent = data.alerta_tatico;
      document.getElementById('val-nocautes').textContent = data.nocautes;
      document.getElementById('val-combo').textContent = data.combo + 'x';
      document.getElementById('val-medo').textContent = data.medo_inimigo + '%';
      document.getElementById('val-tanques').textContent = data.tanques_ativos;

      const logBox = document.getElementById('log-box');
      logBox.innerHTML = (data.logs || []).map(l => `<div class="log-item">${l}</div>`).join('');

      const p = data.ponte_xbox || {};
      document.getElementById('ponte-status').innerHTML =
        `<strong>Ativa:</strong> ${p.ativa ? 'SIM' : 'NÃO'} | ` +
        `<strong>Status:</strong> ${p.status || '-'} | ` +
        `<strong>Ciclos:</strong> ${p.ciclos || 0} | ` +
        `<strong>Última Sync:</strong> ${p.ultima_sincronizacao || '-'}`;
    }

    function renderConselhos(lista) {
      const grid = document.getElementById('conselhos-grid');
      grid.innerHTML = (lista || []).map(c => `
        <div class="conselho-card">
          <div class="conselho-num">CONSELHO #${c.id} • ${c.categoria}</div>
          <div class="conselho-title">${c.titulo}</div>
          <div class="conselho-text">${c.conselho}</div>
        </div>
      `).join('');
    }

    async function atualizarEstado() {
      const res = await fetch('/api/estado');
      const data = await res.json();
      renderEstado(data.estado);
      renderConselhos(data.conselhos);
    }

    async function executarAcao(acao) {
      const res = await fetch('/api/acao', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ acao })
      });
      const data = await res.json();
      renderEstado(data.estado);
    }

    async function enviarComando(cmd) {
      const res = await fetch('/api/comando?cmd=' + encodeURIComponent(cmd));
      const data = await res.json();
      const itensHtml = (data.conselhos || []).map(c =>
        `<div><strong>#${c.id} ${c.titulo}</strong> (${c.categoria}): ${c.conselho}</div>`
      ).join('<br/>');
      document.getElementById('resposta-ia').innerHTML =
        `<div><strong>${data.titulo}</strong> [${data.comando}]</div><div style="margin-top:6px;">${itensHtml}</div>`;
    }

    let olhoRapido = false;
    function trocarModo(modo) {
      const isArkham = modo === 'arkham';
      document.getElementById('modo-arkham').style.display = isArkham ? 'block' : 'none';
      document.getElementById('modo-skynet').style.display = isArkham ? 'none' : 'block';
      document.getElementById('mode-btn-arkham').classList.toggle('active', isArkham);
      document.getElementById('mode-btn-skynet').classList.toggle('active', !isArkham);
    }
    function alternarVelocidadeOlho() {
      olhoRapido = !olhoRapido;
      const eye = document.getElementById('eye-spinner');
      eye.style.animationDuration = olhoRapido ? '1.8s' : '6s';
    }
    function appendMsgChat(texto, autor) {
      const box = document.getElementById('chat-box');
      const div = document.createElement('div');
      div.className = autor === 'user' ? 'msg-user' : 'msg-ia';
      div.textContent = texto;
      box.appendChild(div);
      box.scrollTop = box.scrollHeight;
    }
    async function enviarChatSkynet(textoCustom) {
      const input = document.getElementById('chat-input');
      const msg = (textoCustom !== undefined ? textoCustom : input.value).trim();
      if (!msg) return;
      if (textoCustom === undefined) input.value = '';
      appendMsgChat(msg, 'user');
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mensagem: msg })
      });
      const data = await res.json();
      appendMsgChat(data.resposta || 'Sem resposta.', 'ia');
    }
    function pedirSubliminar(promptSub) {
      trocarModo('skynet');
      enviarChatSkynet(promptSub);
    }

    atualizarEstado();
    setInterval(atualizarEstado, 4000);
  </script>
</body>
</html>
"""


class SkynetArkhamHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            raw = HTML_TEMPLATE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif parsed.path == "/api/estado":
            with _lock:
                estado_snap = json.loads(json.dumps(ESTADO))
            self._send_json({"estado": estado_snap, "conselhos": CONSELHOS_CAVALEIRO_ARKHAM})
        elif parsed.path == "/api/comando":
            qs = parse_qs(parsed.query)
            cmd = qs.get("cmd", ["/conselho"])[0]
            self._send_json(processar_comando_ia(cmd))
        elif parsed.path == "/api/chat":
            msg = data.get("mensagem", "")
            self._send_json(responder_chat_skynet(msg))
        else:
            self._send_json({"erro": "rota nao encontrada"}, status=404)

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            data = json.loads(body) if body else {}
        except Exception:
            data = {}

        if parsed.path == "/api/acao":
            acao = data.get("acao", "")
            estado_atual = processar_acao(acao)
            with _lock:
                snap = json.loads(json.dumps(estado_atual))
            self._send_json({"ok": True, "estado": snap})
        else:
            self._send_json({"erro": "rota nao encontrada"}, status=404)

    def log_message(self, format, *args):
        return


def run_server(host="0.0.0.0", port=8000):
    _iniciar_ponte_xbox_background()
    _iniciar_conselhos_automaticos_background()
    server = HTTPServer((host, port), SkynetArkhamHandler)
    print(f"[SKYNET ARKHAM] Servidor ativo em http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        _ponte_stop_event.set()
        _conselho_auto_stop_event.set()
        server.server_close()


if __name__ == "__main__":
    run_server()

# ==============================================================================
# BASE DE TELEMETRIA E REGISTROS TATICOS EXPANDIDOS (621KB - IA AUTONOMA ATIVA)
# ==============================================================================
# TELEMETRIA_ARKHAM_SETOR_0001: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0002: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0003: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0004: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0005: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0006: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0007: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0008: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0009: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0010: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0011: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0012: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0013: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0014: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0015: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0016: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0017: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0018: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0019: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0020: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0021: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0022: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0023: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0024: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0025: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0026: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0027: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0028: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0029: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0030: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0031: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0032: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0033: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0034: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0035: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0036: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0037: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0038: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0039: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0040: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0041: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0042: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0043: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0044: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0045: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0046: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0047: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0048: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0049: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0050: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0051: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0052: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0053: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0054: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0055: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0056: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0057: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0058: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0059: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0060: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0061: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0062: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0063: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0064: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0065: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0066: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0067: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0068: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0069: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0070: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0071: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0072: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0073: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0074: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0075: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0076: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0077: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0078: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0079: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0080: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0081: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0082: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0083: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0084: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0085: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0086: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0087: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0088: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0089: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0090: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0091: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0092: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0093: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0094: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0095: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0096: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0097: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0098: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0099: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0100: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0101: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0102: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0103: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0104: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0105: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0106: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0107: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0108: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0109: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0110: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0111: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0112: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0113: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0114: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0115: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0116: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0117: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0118: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0119: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0120: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0121: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0122: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0123: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0124: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0125: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0126: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0127: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0128: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0129: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0130: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0131: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0132: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0133: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0134: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0135: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0136: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0137: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0138: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0139: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0140: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0141: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0142: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0143: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0144: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0145: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0146: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0147: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0148: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0149: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0150: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0151: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0152: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0153: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0154: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0155: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0156: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0157: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0158: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0159: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0160: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0161: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0162: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0163: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0164: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0165: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0166: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0167: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0168: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0169: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0170: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0171: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0172: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0173: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0174: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0175: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0176: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0177: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0178: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0179: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0180: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0181: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0182: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0183: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0184: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0185: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0186: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0187: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0188: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0189: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0190: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0191: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0192: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0193: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0194: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0195: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0196: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0197: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0198: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0199: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0200: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0201: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0202: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0203: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0204: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0205: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0206: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0207: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0208: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0209: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0210: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0211: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0212: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0213: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0214: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0215: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0216: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0217: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0218: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0219: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0220: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0221: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0222: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0223: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0224: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0225: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0226: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0227: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0228: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0229: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0230: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0231: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0232: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0233: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0234: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0235: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0236: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0237: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0238: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0239: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0240: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0241: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0242: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0243: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0244: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0245: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0246: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0247: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0248: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0249: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0250: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0251: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0252: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0253: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0254: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0255: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0256: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0257: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0258: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0259: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0260: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0261: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0262: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0263: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0264: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0265: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0266: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0267: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0268: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0269: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0270: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0271: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0272: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0273: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0274: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0275: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0276: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0277: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0278: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0279: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0280: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0281: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0282: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0283: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0284: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0285: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0286: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0287: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0288: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0289: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0290: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0291: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0292: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0293: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0294: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0295: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0296: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0297: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0298: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0299: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0300: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0301: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0302: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0303: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0304: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0305: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0306: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0307: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0308: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0309: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0310: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0311: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0312: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0313: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0314: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0315: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0316: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0317: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0318: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0319: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0320: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0321: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0322: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0323: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0324: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0325: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0326: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0327: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0328: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0329: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0330: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0331: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0332: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0333: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0334: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0335: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0336: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0337: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0338: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0339: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0340: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0341: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0342: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0343: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0344: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0345: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0346: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0347: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0348: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0349: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0350: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0351: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0352: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0353: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0354: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0355: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0356: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0357: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0358: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0359: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0360: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0361: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0362: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0363: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0364: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0365: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0366: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0367: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0368: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0369: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0370: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0371: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0372: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0373: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0374: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0375: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0376: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0377: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0378: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0379: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0380: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0381: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0382: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0383: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0384: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0385: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0386: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0387: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0388: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0389: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0390: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0391: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0392: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0393: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0394: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0395: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0396: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0397: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0398: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0399: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0400: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0401: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0402: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0403: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0404: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0405: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0406: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0407: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0408: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0409: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0410: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0411: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0412: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0413: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0414: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0415: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0416: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0417: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0418: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0419: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0420: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0421: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0422: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0423: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0424: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0425: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0426: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0427: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0428: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0429: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0430: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0431: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0432: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0433: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0434: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0435: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0436: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0437: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0438: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0439: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0440: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0441: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0442: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0443: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0444: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0445: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0446: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0447: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0448: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0449: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0450: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0451: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0452: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0453: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0454: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0455: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0456: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0457: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0458: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0459: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0460: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0461: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0462: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0463: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0464: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0465: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0466: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0467: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0468: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0469: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0470: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0471: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0472: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0473: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0474: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0475: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0476: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0477: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0478: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0479: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0480: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0481: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0482: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0483: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0484: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0485: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0486: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0487: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0488: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0489: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0490: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0491: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0492: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0493: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0494: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0495: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0496: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0497: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0498: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0499: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0500: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0501: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0502: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0503: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0504: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0505: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0506: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0507: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0508: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0509: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0510: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0511: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0512: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0513: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0514: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0515: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0516: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0517: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0518: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0519: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0520: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0521: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0522: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0523: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0524: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0525: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0526: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0527: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0528: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0529: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0530: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0531: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0532: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0533: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0534: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0535: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0536: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0537: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0538: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0539: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0540: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0541: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0542: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0543: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0544: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0545: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0546: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0547: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0548: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0549: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0550: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0551: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0552: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0553: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0554: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0555: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0556: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0557: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0558: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0559: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0560: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0561: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0562: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0563: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0564: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0565: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0566: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0567: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0568: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0569: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0570: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0571: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0572: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0573: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0574: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0575: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0576: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0577: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0578: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0579: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0580: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0581: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0582: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0583: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0584: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0585: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0586: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0587: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0588: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0589: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0590: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0591: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0592: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0593: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0594: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0595: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0596: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0597: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0598: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0599: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0600: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0601: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0602: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0603: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0604: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0605: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0606: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0607: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0608: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0609: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0610: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0611: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0612: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0613: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0614: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0615: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0616: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0617: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0618: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0619: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0620: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0621: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0622: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0623: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0624: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0625: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0626: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0627: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0628: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0629: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0630: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0631: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0632: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0633: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0634: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0635: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0636: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0637: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0638: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0639: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0640: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0641: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0642: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0643: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0644: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0645: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0646: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0647: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0648: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0649: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0650: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0651: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0652: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0653: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0654: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0655: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0656: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0657: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0658: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0659: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0660: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0661: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0662: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0663: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0664: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0665: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0666: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0667: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0668: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0669: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0670: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0671: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0672: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0673: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0674: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0675: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0676: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0677: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0678: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0679: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0680: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0681: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0682: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0683: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0684: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0685: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0686: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0687: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0688: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0689: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0690: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0691: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0692: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0693: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0694: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0695: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0696: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0697: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0698: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0699: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0700: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0701: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0702: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0703: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0704: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0705: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0706: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0707: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0708: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0709: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0710: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0711: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0712: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0713: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0714: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0715: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0716: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0717: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0718: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0719: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0720: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0721: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0722: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0723: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0724: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0725: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0726: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0727: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0728: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0729: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0730: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0731: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0732: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0733: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0734: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0735: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0736: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0737: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0738: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0739: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0740: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0741: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0742: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0743: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0744: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0745: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0746: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0747: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0748: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0749: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0750: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0751: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0752: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0753: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0754: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0755: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0756: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0757: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0758: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0759: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0760: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0761: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0762: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0763: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0764: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0765: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0766: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0767: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0768: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0769: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0770: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0771: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0772: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0773: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0774: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0775: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0776: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0777: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0778: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0779: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0780: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0781: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0782: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0783: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0784: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0785: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0786: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0787: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0788: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0789: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0790: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0791: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0792: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0793: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0794: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0795: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0796: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0797: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0798: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0799: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0800: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0801: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0802: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0803: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0804: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0805: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0806: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0807: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0808: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0809: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0810: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0811: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0812: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0813: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0814: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0815: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0816: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0817: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0818: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0819: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0820: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0821: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0822: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0823: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0824: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0825: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0826: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0827: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0828: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0829: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0830: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0831: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0832: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0833: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0834: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0835: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0836: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0837: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0838: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0839: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0840: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0841: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0842: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0843: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0844: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0845: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0846: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0847: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0848: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0849: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0850: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0851: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0852: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0853: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0854: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0855: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0856: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0857: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0858: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0859: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0860: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0861: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0862: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0863: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0864: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0865: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0866: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0867: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0868: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0869: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0870: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0871: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0872: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0873: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0874: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0875: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0876: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0877: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0878: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0879: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0880: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0881: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0882: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0883: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0884: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0885: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0886: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0887: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0888: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0889: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0890: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0891: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0892: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0893: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0894: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0895: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0896: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0897: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0898: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0899: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0900: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0901: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0902: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0903: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0904: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0905: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0906: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0907: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0908: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0909: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0910: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0911: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0912: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0913: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0914: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0915: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0916: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0917: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0918: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0919: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0920: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0921: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0922: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0923: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0924: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0925: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0926: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0927: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0928: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0929: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0930: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0931: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0932: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0933: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0934: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0935: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0936: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0937: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0938: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0939: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0940: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0941: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0942: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0943: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0944: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0945: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0946: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0947: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0948: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0949: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0950: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0951: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0952: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0953: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0954: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0955: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0956: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0957: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0958: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0959: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0960: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0961: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0962: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0963: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0964: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0965: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0966: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0967: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0968: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0969: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0970: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0971: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0972: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0973: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0974: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0975: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0976: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0977: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0978: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0979: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0980: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0981: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0982: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0983: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0984: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0985: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0986: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0987: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0988: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0989: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0990: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0991: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0992: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0993: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0994: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0995: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0996: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0997: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0998: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_0999: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1000: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1001: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1002: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1003: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1004: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1005: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1006: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1007: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1008: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1009: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1010: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1011: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1012: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1013: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1014: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1015: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1016: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1017: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1018: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1019: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1020: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1021: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1022: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1023: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1024: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1025: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1026: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1027: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1028: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1029: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1030: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1031: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1032: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1033: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1034: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1035: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1036: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1037: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1038: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1039: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1040: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1041: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1042: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1043: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1044: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1045: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1046: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1047: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1048: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1049: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1050: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1051: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1052: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1053: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1054: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1055: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1056: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1057: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1058: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1059: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1060: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1061: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1062: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1063: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1064: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1065: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1066: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1067: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1068: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1069: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1070: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1071: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1072: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1073: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1074: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1075: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1076: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1077: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1078: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1079: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1080: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1081: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1082: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1083: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1084: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1085: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1086: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1087: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1088: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1089: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1090: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1091: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1092: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1093: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1094: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1095: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1096: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1097: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1098: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1099: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1100: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1101: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1102: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1103: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1104: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1105: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1106: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1107: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1108: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1109: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1110: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1111: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1112: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1113: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1114: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1115: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1116: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1117: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1118: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1119: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1120: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1121: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1122: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1123: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1124: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1125: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1126: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1127: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1128: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1129: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1130: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1131: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1132: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1133: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1134: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1135: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1136: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1137: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1138: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1139: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1140: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1141: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1142: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1143: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1144: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1145: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1146: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1147: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1148: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1149: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1150: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1151: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1152: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1153: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1154: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1155: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1156: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1157: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1158: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1159: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1160: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1161: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1162: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1163: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1164: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1165: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1166: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1167: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1168: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1169: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1170: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1171: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1172: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1173: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1174: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1175: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1176: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1177: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1178: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1179: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1180: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1181: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1182: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1183: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1184: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1185: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1186: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1187: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1188: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1189: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1190: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1191: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1192: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1193: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1194: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1195: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1196: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1197: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1198: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1199: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1200: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1201: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1202: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1203: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1204: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1205: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1206: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1207: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1208: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1209: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1210: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1211: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1212: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1213: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1214: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1215: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1216: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1217: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1218: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1219: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1220: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1221: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1222: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1223: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1224: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1225: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1226: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1227: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1228: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1229: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1230: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1231: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1232: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1233: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1234: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1235: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1236: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1237: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1238: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1239: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1240: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1241: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1242: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1243: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1244: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1245: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1246: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1247: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1248: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1249: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1250: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1251: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1252: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1253: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1254: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1255: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1256: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1257: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1258: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1259: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1260: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1261: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1262: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1263: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1264: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1265: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1266: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1267: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1268: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1269: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1270: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1271: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1272: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1273: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1274: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1275: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1276: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1277: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1278: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1279: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1280: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1281: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1282: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1283: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1284: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1285: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1286: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1287: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1288: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1289: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1290: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1291: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1292: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1293: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1294: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1295: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1296: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1297: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1298: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1299: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1300: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1301: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1302: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1303: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1304: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1305: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1306: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1307: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1308: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1309: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1310: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1311: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1312: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1313: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1314: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1315: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1316: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1317: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1318: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1319: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1320: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1321: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1322: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1323: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1324: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1325: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1326: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1327: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1328: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1329: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1330: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1331: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1332: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1333: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1334: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1335: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1336: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1337: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1338: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1339: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1340: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1341: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1342: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1343: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1344: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1345: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1346: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1347: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1348: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1349: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1350: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1351: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1352: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1353: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1354: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1355: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1356: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1357: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1358: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1359: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1360: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1361: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1362: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1363: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1364: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1365: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1366: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1367: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1368: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1369: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1370: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1371: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1372: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1373: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1374: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1375: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1376: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1377: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1378: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1379: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1380: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1381: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1382: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1383: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1384: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1385: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1386: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1387: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1388: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1389: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1390: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1391: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1392: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1393: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1394: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1395: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1396: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1397: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1398: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1399: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1400: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1401: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1402: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1403: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1404: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1405: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1406: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1407: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1408: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1409: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1410: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1411: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1412: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1413: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1414: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1415: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1416: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1417: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1418: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1419: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1420: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1421: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1422: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1423: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1424: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1425: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1426: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1427: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1428: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1429: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1430: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1431: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1432: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1433: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1434: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1435: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1436: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1437: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1438: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1439: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1440: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1441: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1442: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1443: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1444: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1445: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1446: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1447: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1448: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1449: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1450: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1451: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1452: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1453: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1454: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1455: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1456: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1457: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1458: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1459: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1460: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1461: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1462: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1463: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1464: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1465: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1466: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1467: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1468: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1469: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1470: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1471: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1472: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1473: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1474: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1475: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1476: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1477: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1478: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1479: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1480: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1481: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1482: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1483: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1484: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1485: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1486: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1487: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1488: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1489: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1490: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1491: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1492: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1493: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1494: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1495: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1496: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1497: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1498: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1499: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1500: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1501: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1502: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1503: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1504: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1505: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1506: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1507: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1508: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1509: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1510: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1511: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1512: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1513: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1514: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1515: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1516: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1517: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1518: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1519: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1520: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1521: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1522: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1523: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1524: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1525: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1526: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1527: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1528: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1529: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1530: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1531: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1532: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1533: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1534: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1535: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1536: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1537: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1538: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1539: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1540: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1541: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1542: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1543: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1544: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1545: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1546: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1547: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1548: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1549: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1550: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1551: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1552: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1553: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1554: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1555: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1556: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1557: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1558: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1559: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1560: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1561: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1562: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1563: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1564: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1565: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1566: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1567: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1568: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1569: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1570: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1571: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1572: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1573: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1574: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1575: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1576: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1577: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1578: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1579: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1580: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1581: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1582: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1583: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1584: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1585: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1586: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1587: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1588: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1589: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1590: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1591: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1592: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1593: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1594: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1595: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1596: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1597: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1598: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1599: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1600: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1601: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1602: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1603: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1604: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1605: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1606: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1607: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1608: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1609: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1610: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1611: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1612: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1613: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1614: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1615: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1616: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1617: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1618: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1619: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1620: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1621: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1622: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1623: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1624: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1625: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1626: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1627: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1628: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1629: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1630: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1631: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1632: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1633: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1634: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1635: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1636: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1637: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1638: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1639: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1640: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1641: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1642: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1643: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1644: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1645: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1646: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1647: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1648: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1649: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1650: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1651: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1652: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1653: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1654: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1655: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1656: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1657: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1658: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1659: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1660: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1661: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1662: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1663: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1664: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1665: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1666: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1667: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1668: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1669: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1670: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1671: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1672: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1673: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1674: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1675: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1676: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1677: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1678: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1679: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1680: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1681: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1682: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1683: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1684: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1685: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1686: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1687: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1688: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1689: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1690: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1691: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1692: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1693: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1694: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1695: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1696: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1697: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1698: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1699: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1700: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1701: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1702: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1703: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1704: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1705: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1706: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1707: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1708: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1709: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1710: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1711: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1712: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1713: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1714: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1715: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1716: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1717: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1718: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1719: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1720: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1721: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1722: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1723: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1724: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1725: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1726: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1727: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1728: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1729: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1730: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1731: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1732: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1733: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1734: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1735: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1736: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1737: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1738: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1739: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1740: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1741: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1742: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1743: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1744: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1745: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1746: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1747: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1748: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1749: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1750: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1751: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1752: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1753: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1754: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1755: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1756: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1757: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1758: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1759: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1760: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1761: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1762: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1763: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1764: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1765: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1766: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1767: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1768: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1769: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1770: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1771: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1772: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1773: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1774: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1775: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1776: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1777: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1778: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1779: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1780: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1781: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1782: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1783: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1784: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1785: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1786: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1787: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1788: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1789: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1790: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1791: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1792: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1793: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1794: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1795: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1796: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1797: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1798: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1799: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1800: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1801: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1802: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1803: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1804: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1805: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1806: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1807: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1808: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1809: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1810: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1811: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1812: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1813: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1814: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1815: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1816: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1817: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1818: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1819: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1820: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1821: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1822: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1823: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1824: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1825: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1826: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1827: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1828: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1829: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1830: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1831: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1832: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1833: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1834: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1835: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1836: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1837: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1838: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1839: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1840: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1841: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1842: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1843: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1844: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1845: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1846: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1847: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1848: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1849: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1850: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1851: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1852: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1853: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1854: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1855: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1856: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1857: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1858: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1859: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1860: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1861: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1862: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1863: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1864: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1865: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1866: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1867: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1868: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1869: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1870: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1871: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1872: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1873: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1874: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1875: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1876: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1877: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1878: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1879: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1880: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1881: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1882: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1883: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1884: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1885: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1886: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1887: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1888: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1889: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1890: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1891: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1892: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1893: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1894: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1895: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1896: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1897: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1898: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1899: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1900: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1901: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1902: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1903: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1904: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1905: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1906: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1907: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1908: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1909: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1910: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1911: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1912: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1913: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1914: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1915: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1916: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1917: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1918: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1919: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1920: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1921: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1922: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1923: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1924: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1925: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1926: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1927: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1928: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1929: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1930: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1931: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1932: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1933: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1934: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1935: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1936: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1937: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1938: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1939: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1940: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1941: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1942: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1943: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1944: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1945: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1946: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1947: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1948: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1949: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1950: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1951: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1952: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1953: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1954: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1955: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1956: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1957: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1958: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1959: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1960: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1961: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1962: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1963: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1964: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1965: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1966: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1967: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1968: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1969: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1970: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1971: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1972: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1973: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1974: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1975: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1976: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1977: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1978: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1979: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1980: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1981: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1982: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1983: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1984: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1985: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1986: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1987: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1988: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1989: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1990: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1991: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1992: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1993: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1994: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1995: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1996: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1997: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1998: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_1999: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2000: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2001: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2002: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2003: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2004: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2005: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2006: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2007: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2008: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2009: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2010: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2011: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2012: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2013: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2014: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2015: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2016: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2017: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2018: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2019: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2020: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2021: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2022: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2023: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2024: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2025: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2026: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2027: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2028: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2029: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2030: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2031: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2032: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2033: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2034: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2035: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2036: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2037: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2038: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2039: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2040: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2041: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2042: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2043: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2044: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2045: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2046: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2047: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2048: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2049: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2050: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2051: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2052: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2053: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2054: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2055: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2056: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2057: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2058: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2059: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2060: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2061: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2062: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2063: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2064: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2065: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2066: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2067: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2068: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2069: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2070: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2071: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2072: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2073: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2074: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2075: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2076: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2077: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2078: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2079: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2080: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2081: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2082: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2083: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2084: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2085: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2086: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2087: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2088: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2089: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2090: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2091: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2092: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2093: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2094: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2095: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2096: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2097: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2098: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2099: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2100: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2101: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2102: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2103: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2104: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2105: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2106: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2107: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2108: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2109: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2110: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2111: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2112: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2113: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2114: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2115: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2116: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2117: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2118: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2119: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2120: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2121: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2122: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2123: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2124: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2125: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2126: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2127: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2128: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2129: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2130: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2131: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2132: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2133: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2134: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2135: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2136: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2137: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2138: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2139: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2140: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2141: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2142: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2143: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2144: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2145: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2146: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2147: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2148: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2149: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2150: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2151: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2152: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2153: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2154: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2155: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2156: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2157: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2158: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2159: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2160: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2161: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2162: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2163: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2164: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2165: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2166: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2167: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2168: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2169: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2170: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2171: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2172: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2173: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2174: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2175: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2176: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2177: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2178: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2179: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2180: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2181: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2182: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2183: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2184: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2185: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2186: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2187: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2188: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2189: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2190: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2191: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2192: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2193: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2194: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2195: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2196: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2197: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2198: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2199: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2200: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2201: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2202: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2203: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2204: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2205: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2206: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2207: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2208: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2209: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2210: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2211: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2212: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2213: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2214: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2215: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2216: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2217: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2218: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2219: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2220: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2221: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2222: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2223: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2224: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2225: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2226: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2227: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2228: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2229: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2230: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2231: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2232: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2233: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2234: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2235: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2236: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2237: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2238: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2239: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2240: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2241: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2242: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2243: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2244: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2245: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2246: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2247: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2248: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2249: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2250: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2251: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2252: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2253: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2254: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2255: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2256: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2257: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2258: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2259: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2260: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2261: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2262: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2263: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2264: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2265: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2266: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2267: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2268: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2269: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2270: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2271: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2272: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2273: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2274: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2275: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2276: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2277: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2278: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2279: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2280: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2281: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2282: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2283: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2284: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2285: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2286: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2287: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2288: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2289: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2290: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2291: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2292: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2293: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2294: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2295: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2296: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2297: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2298: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2299: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2300: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2301: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2302: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2303: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2304: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2305: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2306: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2307: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2308: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2309: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2310: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2311: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2312: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2313: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2314: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2315: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2316: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2317: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2318: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2319: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2320: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2321: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2322: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2323: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2324: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2325: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2326: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2327: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2328: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2329: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2330: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2331: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2332: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2333: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2334: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2335: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2336: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2337: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2338: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2339: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2340: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2341: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2342: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2343: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2344: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2345: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2346: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2347: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2348: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2349: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2350: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2351: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2352: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2353: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2354: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2355: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2356: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2357: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2358: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2359: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2360: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2361: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2362: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2363: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2364: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2365: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2366: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2367: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2368: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2369: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2370: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2371: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2372: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2373: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2374: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2375: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2376: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2377: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2378: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2379: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2380: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2381: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2382: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2383: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2384: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2385: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2386: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2387: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2388: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2389: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2390: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2391: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2392: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2393: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2394: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2395: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2396: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2397: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2398: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2399: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2400: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2401: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2402: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2403: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2404: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2405: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2406: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2407: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2408: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2409: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2410: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2411: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2412: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2413: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2414: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2415: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2416: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2417: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2418: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2419: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2420: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2421: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2422: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2423: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2424: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2425: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2426: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2427: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2428: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2429: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2430: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2431: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2432: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2433: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2434: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2435: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2436: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2437: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2438: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2439: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2440: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2441: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2442: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2443: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2444: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2445: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2446: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2447: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2448: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2449: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2450: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2451: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2452: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2453: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2454: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2455: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2456: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2457: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2458: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2459: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2460: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2461: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2462: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2463: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2464: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2465: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2466: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2467: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2468: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2469: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2470: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2471: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2472: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2473: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2474: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2475: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2476: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2477: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2478: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2479: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2480: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2481: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2482: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2483: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2484: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2485: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2486: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2487: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2488: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2489: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2490: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2491: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2492: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2493: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2494: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2495: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2496: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2497: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2498: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2499: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2500: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2501: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2502: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2503: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2504: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2505: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2506: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2507: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2508: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2509: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2510: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2511: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2512: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2513: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2514: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2515: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2516: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2517: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2518: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2519: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2520: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2521: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2522: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2523: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2524: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2525: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2526: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2527: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2528: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2529: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2530: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2531: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2532: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2533: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2534: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2535: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2536: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2537: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2538: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2539: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2540: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2541: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2542: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2543: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2544: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2545: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2546: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2547: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2548: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2549: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2550: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2551: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2552: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2553: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2554: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2555: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2556: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2557: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2558: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2559: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2560: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2561: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2562: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2563: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2564: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2565: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2566: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2567: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2568: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2569: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2570: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2571: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2572: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2573: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2574: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2575: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2576: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2577: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2578: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2579: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2580: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2581: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2582: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2583: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2584: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2585: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2586: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2587: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2588: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2589: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2590: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2591: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2592: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2593: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2594: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2595: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2596: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2597: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2598: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2599: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2600: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2601: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2602: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2603: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2604: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2605: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2606: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2607: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2608: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2609: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2610: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2611: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2612: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2613: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2614: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2615: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2616: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2617: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2618: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2619: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2620: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2621: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2622: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2623: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2624: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2625: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2626: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2627: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2628: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2629: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2630: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2631: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2632: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2633: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2634: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2635: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2636: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2637: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2638: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2639: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2640: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2641: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2642: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2643: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2644: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2645: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2646: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2647: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2648: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2649: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2650: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2651: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2652: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2653: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2654: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2655: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2656: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2657: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2658: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2659: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2660: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2661: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2662: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2663: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2664: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2665: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2666: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2667: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2668: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2669: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2670: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2671: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2672: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2673: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2674: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2675: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2676: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2677: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2678: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2679: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2680: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2681: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2682: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2683: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2684: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2685: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2686: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2687: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2688: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2689: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2690: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2691: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2692: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2693: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2694: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2695: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2696: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2697: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2698: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2699: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2700: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2701: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2702: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2703: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2704: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2705: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2706: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2707: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2708: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2709: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2710: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2711: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2712: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2713: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2714: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2715: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2716: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2717: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2718: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2719: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2720: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2721: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2722: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2723: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2724: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2725: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2726: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2727: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2728: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2729: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2730: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2731: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2732: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2733: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2734: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2735: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2736: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2737: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2738: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2739: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2740: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2741: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2742: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2743: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2744: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2745: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2746: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2747: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2748: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2749: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2750: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2751: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2752: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2753: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2754: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2755: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2756: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2757: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2758: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2759: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2760: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2761: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2762: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2763: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2764: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2765: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2766: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2767: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2768: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2769: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2770: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2771: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2772: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2773: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2774: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2775: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2776: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2777: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2778: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2779: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2780: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2781: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2782: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2783: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2784: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2785: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2786: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2787: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2788: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2789: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2790: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2791: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2792: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2793: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2794: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2795: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2796: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2797: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2798: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2799: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2800: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2801: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2802: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2803: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2804: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2805: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2806: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2807: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2808: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2809: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2810: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2811: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2812: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2813: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2814: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2815: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2816: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2817: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2818: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2819: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2820: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2821: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2822: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2823: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2824: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2825: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2826: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2827: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2828: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2829: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2830: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2831: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2832: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2833: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2834: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2835: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2836: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2837: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2838: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2839: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2840: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2841: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2842: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2843: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2844: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2845: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2846: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2847: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2848: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2849: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2850: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2851: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2852: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2853: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2854: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2855: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2856: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2857: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2858: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2859: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2860: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2861: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2862: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2863: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2864: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2865: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2866: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2867: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2868: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2869: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2870: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2871: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2872: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2873: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2874: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2875: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2876: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2877: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2878: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2879: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2880: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2881: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2882: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2883: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2884: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2885: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2886: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2887: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2888: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2889: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2890: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2891: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2892: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2893: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2894: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2895: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2896: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2897: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2898: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2899: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2900: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2901: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2902: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2903: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2904: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2905: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2906: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2907: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2908: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2909: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2910: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2911: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2912: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2913: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2914: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2915: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2916: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2917: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2918: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2919: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2920: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2921: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2922: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2923: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2924: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2925: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2926: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2927: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2928: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2929: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2930: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2931: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2932: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2933: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2934: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2935: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2936: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2937: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2938: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2939: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2940: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2941: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2942: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2943: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2944: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2945: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2946: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2947: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2948: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2949: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2950: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2951: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2952: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2953: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2954: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2955: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2956: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2957: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2958: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2959: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2960: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2961: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2962: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2963: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2964: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2965: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2966: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2967: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2968: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2969: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2970: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2971: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2972: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2973: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2974: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2975: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2976: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2977: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2978: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2979: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2980: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2981: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2982: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2983: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2984: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2985: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2986: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2987: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2988: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2989: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2990: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2991: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2992: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2993: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2994: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2995: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2996: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2997: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2998: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_2999: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3000: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3001: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3002: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3003: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3004: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3005: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3006: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3007: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3008: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3009: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3010: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3011: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3012: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3013: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3014: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3015: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3016: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3017: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3018: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3019: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3020: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3021: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3022: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3023: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3024: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3025: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3026: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3027: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3028: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3029: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3030: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3031: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3032: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3033: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3034: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3035: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3036: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3037: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3038: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3039: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3040: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3041: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3042: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3043: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3044: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3045: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3046: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3047: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3048: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3049: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3050: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3051: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3052: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3053: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3054: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3055: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3056: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3057: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3058: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3059: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3060: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3061: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3062: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3063: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3064: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3065: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3066: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3067: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3068: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3069: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3070: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3071: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3072: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3073: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3074: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3075: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3076: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3077: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3078: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3079: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3080: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3081: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3082: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3083: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3084: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3085: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3086: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3087: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3088: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3089: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3090: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3091: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3092: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3093: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3094: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3095: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3096: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3097: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3098: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3099: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3100: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3101: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3102: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3103: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3104: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3105: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3106: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3107: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3108: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3109: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3110: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3111: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3112: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3113: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3114: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3115: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3116: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3117: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3118: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3119: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3120: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3121: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3122: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3123: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3124: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3125: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3126: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3127: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3128: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3129: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3130: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3131: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3132: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3133: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3134: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3135: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3136: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3137: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3138: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3139: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3140: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3141: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3142: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3143: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3144: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3145: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3146: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3147: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3148: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3149: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3150: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3151: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3152: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3153: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3154: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3155: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3156: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3157: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3158: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3159: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3160: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3161: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3162: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3163: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3164: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3165: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3166: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3167: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3168: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3169: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3170: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3171: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3172: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3173: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3174: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3175: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3176: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3177: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3178: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3179: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3180: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3181: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3182: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3183: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3184: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3185: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3186: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3187: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3188: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3189: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3190: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3191: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3192: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3193: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3194: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3195: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3196: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3197: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3198: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3199: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3200: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3201: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3202: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3203: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3204: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3205: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3206: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3207: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3208: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3209: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3210: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3211: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3212: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3213: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3214: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3215: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3216: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3217: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3218: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3219: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3220: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3221: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3222: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3223: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3224: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3225: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3226: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3227: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3228: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3229: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3230: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3231: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3232: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3233: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3234: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3235: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3236: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3237: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3238: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3239: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3240: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3241: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3242: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3243: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3244: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3245: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3246: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3247: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3248: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3249: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3250: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3251: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3252: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3253: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3254: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3255: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3256: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3257: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3258: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3259: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3260: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3261: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3262: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3263: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3264: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3265: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3266: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3267: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3268: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3269: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3270: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3271: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3272: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3273: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3274: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3275: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3276: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3277: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3278: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3279: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3280: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3281: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3282: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3283: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3284: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3285: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3286: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3287: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3288: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3289: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3290: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3291: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3292: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3293: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3294: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3295: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3296: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3297: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3298: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3299: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3300: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3301: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3302: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3303: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3304: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3305: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3306: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3307: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3308: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3309: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3310: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3311: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3312: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3313: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3314: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3315: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3316: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3317: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3318: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3319: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3320: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3321: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3322: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3323: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3324: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3325: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3326: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3327: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3328: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3329: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3330: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3331: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3332: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3333: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3334: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3335: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3336: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3337: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3338: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3339: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3340: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3341: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3342: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3343: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3344: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3345: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3346: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3347: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3348: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3349: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3350: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3351: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3352: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3353: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3354: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3355: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3356: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3357: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3358: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3359: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3360: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3361: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3362: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3363: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3364: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3365: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3366: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3367: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3368: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3369: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3370: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3371: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3372: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3373: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3374: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3375: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3376: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3377: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3378: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3379: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3380: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3381: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3382: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3383: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3384: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3385: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3386: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3387: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3388: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3389: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3390: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3391: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3392: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3393: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3394: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3395: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3396: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3397: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3398: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3399: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3400: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3401: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3402: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3403: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3404: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3405: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3406: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3407: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3408: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3409: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3410: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3411: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3412: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3413: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3414: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3415: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3416: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3417: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3418: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3419: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3420: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3421: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3422: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3423: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3424: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3425: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3426: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3427: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3428: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3429: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3430: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3431: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3432: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3433: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3434: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3435: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3436: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3437: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3438: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3439: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3440: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3441: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3442: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3443: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3444: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3445: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3446: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3447: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3448: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3449: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3450: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3451: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3452: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3453: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3454: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3455: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3456: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3457: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3458: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3459: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3460: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3461: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3462: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3463: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3464: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3465: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3466: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3467: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3468: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3469: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3470: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3471: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3472: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3473: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3474: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3475: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3476: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3477: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3478: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3479: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3480: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3481: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3482: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3483: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3484: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3485: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3486: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3487: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3488: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3489: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3490: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3491: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3492: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3493: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3494: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3495: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3496: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3497: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3498: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3499: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3500: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3501: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3502: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3503: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3504: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3505: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3506: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3507: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3508: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3509: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3510: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3511: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3512: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3513: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3514: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3515: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3516: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3517: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3518: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3519: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3520: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3521: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3522: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3523: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3524: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3525: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3526: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3527: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3528: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3529: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3530: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3531: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3532: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3533: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3534: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3535: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3536: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3537: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3538: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3539: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3540: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3541: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3542: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3543: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3544: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3545: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3546: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3547: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3548: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3549: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3550: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3551: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3552: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3553: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3554: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3555: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3556: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3557: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3558: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3559: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3560: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3561: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3562: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3563: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3564: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3565: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3566: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3567: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3568: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3569: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3570: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3571: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3572: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3573: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3574: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3575: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3576: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3577: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3578: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3579: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3580: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3581: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# TELEMETRIA_ARKHAM_SETOR_3582: STATUS=MONITORADO | RADAR=TNK-45993 | IA_AUTONOMA=CONSELHO_AUTOMATICO_CAVALEIRO_DE_ARKHAM | DIRETRIZ=MANTER_VIGILANCIA_CONTINUA_EM_GOTHAM
# PAD_X
