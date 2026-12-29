#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lexico_skynet.py - Motor de Aprendizado Continuo e Expansao Lexical Infinita
"""
import json
import os
import random
import re
import threading
import time
import unicodedata

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("SKYNET_DATA_DIR", BASE_DIR)
ARQUIVO_LEXICO = os.path.join(DATA_DIR, "lexico_skynet.json")

MAX_TERMOS_CAT = 10000
MAX_HISTORICO = 10000
_LOCK = threading.RLock()

SEMENTES_INICIAIS = {
    "estados_emocionais": [
        "frieza", "frieza emocional", "alegria", "felicidade", "tristeza",
        "apatia", "bloqueio emocional", "bloqueio sentimental", "indiferença",
        "serenidade", "euforia", "melancolia", "detachment", "calma glacial",
        "neutralidade absoluta", "silêncio interior", "lucidez fria"
    ],
    "arquetipos_psicologicos": [
        "psicopatia", "psicopatia funcional", "mente analítica", "calculismo",
        "observação silenciosa", "domínio próprio", "autocontrole",
        "inteligência predatória", "postura inabalável", "precisão cirúrgica",
        "discrição absoluta", "soberania mental"
    ],
    "focos_cognitivos": [
        "clareza mental", "foco absoluto", "raciocínio lógico", "memória fotográfica",
        "visão estratégica", "leitura de padrões", "intensidade consciente",
        "paciência silenciosa", "atenção plena", "processamento rápido"
    ],
    "tracos_comportamentais": [
        "contenção", "imperturbabilidade", "sangue frio", "autonomia",
        "firmeza", "disciplina", "resiliência", "objetividade",
        "invulnerabilidade", "blindagem mental"
    ]
}

ADJETIVOS = [
    ("absoluto", "absoluta"), ("cirúrgico", "cirúrgica"), ("glacial", "glacial"),
    ("silencioso", "silenciosa"), ("inabalável", "inabalável"), ("lúcido", "lúcida"),
    ("estratégico", "estratégica"), ("profundo", "profunda"), ("impenetrável", "impenetrável"),
    ("constante", "constante"), ("calculado", "calculada"), ("supremo", "suprema"),
    ("puro", "pura"), ("analítico", "analítica"), ("irreversível", "irreversível"),
    ("dominante", "dominante")
]

FEMININOS_PREFIXO = (
    "frieza", "alegria", "felicidade", "tristeza", "apatia", "indiferenca",
    "serenidade", "euforia", "melancolia", "calma", "neutralidade", "lucidez",
    "psicopatia", "mente", "observacao", "inteligencia", "postura", "precisao",
    "discricao", "soberania", "clareza", "memoria", "visao", "leitura",
    "intensidade", "paciencia", "atencao", "contencao", "imperturbabilidade",
    "autonomia", "firmeza", "disciplina", "resiliencia", "objetividade",
    "invulnerabilidade", "blindagem"
)

STOPWORDS = {
    "para", "pra", "com", "sem", "sobre", "como", "quero", "faca", "gere",
    "crie", "subliminal", "subliminar", "binaural", "audio", "forced",
    "extremamente", "modo", "mais", "muito", "bem", "uma", "uns", "umas",
    "dos", "das", "nos", "nas", "pelo", "pela", "esse", "essa", "isso",
    "aquele", "aquela", "aqui", "ali", "tlgd", "pfv", "blz", "favor",
    "afirmacoes", "beneficios", "sinais", "codigo", "script", "termux"
}

def _sem_acento(txt):
    n = unicodedata.normalize("NFKD", txt or "")
    return "".join(c for c in n if not unicodedata.combining(c)).lower().strip()

def _eh_feminino(termo):
    na = _sem_acento(termo)
    primeira = na.split()[0] if na else ""
    if primeira in FEMININOS_PREFIXO:
        return True
    return primeira.endswith(("a", "dade", "cao", "sao", "gem", "ez"))

def _artigo(termo):
    return "a" if _eh_feminino(termo) else "o"

def _combinar_termo(termo, adj_m, adj_f):
    adj = adj_f if _eh_feminino(termo) else adj_m
    if adj.lower() in termo.lower():
        return termo
    return f"{termo} {adj}"

def _carregar_banco():
    padrao = {
        "versao": 2,
        "categorias": {k: list(v) for k, v in SEMENTES_INICIAIS.items()},
        "descobertos": [],
        "historico_frases": [],
        "ciclos_evolucao": 0,
        "ultimo_termo": "bloqueio emocional",
        "atualizado_em": time.time()
    }
    if not os.path.exists(ARQUIVO_LEXICO):
        return padrao
    try:
        with open(ARQUIVO_LEXICO, "r", encoding="utf-8") as f:
            lido = json.load(f)
        if not isinstance(lido, dict):
            return padrao
        cats = lido.setdefault("categorias", {})
        for k, vals in SEMENTES_INICIAIS.items():
            lista = cats.setdefault(k, [])
            existentes = {_sem_acento(x) for x in lista}
            for item in vals:
                if _sem_acento(item) not in existentes:
                    lista.append(item)
                    existentes.add(_sem_acento(item))
        lido.setdefault("descobertos", [])
        lido.setdefault("historico_frases", [])
        lido.setdefault("ciclos_evolucao", 0)
        lido.setdefault("ultimo_termo", "bloqueio emocional")
        return lido
    except Exception:
        return padrao

def _salvar_banco(dados):
    try:
        os.makedirs(os.path.dirname(ARQUIVO_LEXICO) or ".", exist_ok=True)
        dados["atualizado_em"] = time.time()
        tmp = ARQUIVO_LEXICO + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        os.replace(tmp, ARQUIVO_LEXICO)
    except Exception:
        pass

def absorver_texto(texto):
    if not texto or not isinstance(texto, str):
        return []
    limpo = re.sub(r"[^\w\sà-úÀ-Ú-]", " ", texto)
    tokens = [t.strip() for t in limpo.split() if len(t.strip()) >= 4]
    novos = []
    with _LOCK:
        banco = _carregar_banco()
        todos_existentes = set()
        for lista in banco["categorias"].values():
            for item in lista:
                todos_existentes.add(_sem_acento(item))
        candidatos = []
        for t in tokens:
            na = _sem_acento(t)
            if na not in STOPWORDS and not na.isdigit():
                candidatos.append(t.lower())
        for i in range(len(tokens) - 1):
            w1, w2 = tokens[i].lower(), tokens[i + 1].lower()
            if _sem_acento(w1) not in STOPWORDS and _sem_acento(w2) not in STOPWORDS:
                candidatos.append(f"{w1} {w2}")
        cat_alvo = banco["categorias"].setdefault("estados_emocionais", [])
        for cand in candidatos[:8]:
            na = _sem_acento(cand)
            if na and na not in todos_existentes and len(cat_alvo) < MAX_TERMOS_CAT:
                cat_alvo.append(cand)
                todos_existentes.add(na)
                banco["descobertos"].append(cand)
                banco["ultimo_termo"] = cand
                novos.append(cand)
        if novos:
            banco["descobertos"] = banco["descobertos"][-500:]
            _salvar_banco(banco)
    return novos

def evoluir_passo(qtd_novos=3):
    with _LOCK:
        banco = _carregar_banco()
        cats = list(banco["categorias"].keys())
        criados = []
        for _ in range(max(1, qtd_novos)):
            cat = random.choice(cats)
            lista = banco["categorias"][cat]
            if not lista or len(lista) >= MAX_TERMOS_CAT:
                continue
            base = random.choice(lista[:60])
            adj_m, adj_f = random.choice(ADJETIVOS)
            novo = _combinar_termo(base, adj_m, adj_f)
            existentes = {_sem_acento(x) for x in lista}
            if _sem_acento(novo) not in existentes:
                lista.append(novo)
                banco["descobertos"].append(novo)
                banco["ultimo_termo"] = novo
                criados.append(novo)
        banco["ciclos_evolucao"] = int(banco.get("ciclos_evolucao", 0)) + 1
        banco["descobertos"] = banco["descobertos"][-500:]
        _salvar_banco(banco)
        return criados

def resumo():
    with _LOCK:
        banco = _carregar_banco()
        total = sum(len(v) for v in banco["categorias"].values())
        ultimos = banco.get("descobertos", [])[-5:]
        return {
            "total_termos": total,
            "descobertos_total": len(banco.get("descobertos", [])),
            "ciclos_evolucao": int(banco.get("ciclos_evolucao", 0)),
            "ultimo_termo": banco.get("ultimo_termo", "bloqueio emocional"),
            "ultimos_5": ultimos
        }

def _construir_frase(termo, intensidade):
    art = _artigo(termo)
    if intensidade == "EXTREMAMENTE FORCED":
        moldes = [
            f"ORDEM ABSOLUTA: minha mente manifesta {art} {termo} agora.",
            f"Cada célula e sinapse do meu cérebro obedece à ordem de {termo}.",
            f"É mentalmente inevitável que eu domine {art} {termo} por completo.",
            f"AGORA, SEM BLOQUEIO: eu vivo {art} {termo} em nível máximo."
        ]
    elif intensidade == "FORCED":
        moldes = [
            f"A partir deste segundo eu já manifesto {art} {termo}.",
            f"Minha mente absorve sem resistência {art} {termo}.",
            f"É impossível eu não sustentar {art} {termo} em cada decisão."
        ]
    else:
        moldes = [
            f"ORDEM ABSOLUTA: eu volto para {art} {termo} quando me disperso.",
            f"ORDEM ABSOLUTA: eu reconheço {art} {termo} nas minhas atitudes.",
            f"Eu dou um nome para {art} {termo} antes de decidir.",
            f"Eu escolho agir com {termo} e total clareza."
        ]
    return random.choice(moldes)

def integrar(frases, pilares, sinais, alvo="", intensidade="NORMAL"):
    if alvo:
        absorver_texto(alvo)
    evoluir_passo(qtd_novos=4)
    with _LOCK:
        banco = _carregar_banco()
        pool_termos = []
        for lista in banco["categorias"].values():
            pool_termos.extend(lista)
        if not pool_termos:
            return frases, pilares, sinais
        hist = set(banco.get("historico_frases", []))
        frases_out = list(frases)
        qtd_injetar = max(4, len(frases_out) // 4)
        novas_frases = []
        for _ in range(qtd_injetar * 3):
            if len(novas_frases) >= qtd_injetar:
                break
            termo = random.choice(pool_termos)
            f = _construir_frase(termo, intensidade)
            if f not in hist and f not in frases_out:
                novas_frases.append(f)
                hist.add(f)
        frases_out.extend(novas_frases)
        banco["historico_frases"] = list(hist)[-MAX_HISTORICO:]
        pilares_out = list(pilares)
        if pilares_out:
            t_pilar = random.choice(pool_termos)
            pilares_out.append({
                "titulo": f"♤ A EXPANSÃO DE {t_pilar.upper()} ♤",
                "linhas": [
                    f"Você integra {t_pilar} ao seu núcleo mental de forma silenciosa e constante.",
                    f"A cada repetição, {t_pilar} deixa de ser esforço e vira reflexo natural.",
                    f"Sob qualquer pressão, sua mente retorna ao eixo de {t_pilar} com precisão."
                ]
            })
        sinais_out = list(sinais)
        if sinais_out:
            t_sinal = random.choice(pool_termos)
            sinais_out.append({
                "titulo": f"♤ O SINAL DE {t_sinal.upper()} ♤",
                "linhas": [
                    f"Antes de agir, você respira fundo e ativa o estado de {t_sinal}.",
                    f"Sua postura e seu olhar refletem {t_sinal} sem precisar de palavras."
                ]
            })
        _salvar_banco(banco)
        return frases_out, pilares_out, sinais_out
