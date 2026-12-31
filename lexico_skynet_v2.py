#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lexico_skynet.py — Modulo de evolucao lexica continua e filtragem contextual.
Somente biblioteca padrao Python. Persistencia atomica em lexico_skynet.json
respeitando SKYNET_DATA_DIR.
"""

import hashlib
import json
import os
import random
import re
import tempfile
import threading
import time
import unicodedata

_LOCK = threading.RLock()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_MAX_TERMOS_POR_CATEGORIA = int(os.environ.get("SKYNET_LEXICO_MAX_TERMOS", "5000") or "5000")
_MAX_HISTORICO = int(os.environ.get("SKYNET_LEXICO_MAX_HIST", "400") or "400")

POLO_FRIEZA = "frieza_bloqueio"
POLO_POSITIVO = "positivo_alegria"
POLO_TRISTEZA = "tristeza_melancolia"
POLO_NEUTRO = "neutro_geral"

SEMENTES_CATEGORIAS = {
    "blindagem_frieza": [
        "frieza",
        "frieza emocional",
        "apatia",
        "bloqueio emocional",
        "bloqueio sentimental",
        "bloqueio emocional e sentimental",
        "indiferença",
        "detachment",
        "calma glacial",
        "neutralidade absoluta",
        "silêncio interior",
        "blindagem emocional",
    ],
    "arquetipos_sombrios": [
        "psicopatia",
        "psicopatia funcional",
        "sadismo",
        "sadismo frio",
        "mente analítica",
        "calculismo",
        "inteligência predatória",
        "observação silenciosa",
        "domínio próprio",
        "soberania mental",
    ],
    "estados_positivos": [
        "alegria",
        "felicidade",
        "euforia",
        "leveza",
        "plenitude",
    ],
    "estados_profundos": [
        "tristeza",
        "melancolia",
        "introspecção",
        "solitude",
    ],
    "cognicao": [
        "foco absoluto",
        "clareza mental",
        "raciocínio lógico",
        "visão estratégica",
    ],
}

CATEGORIAS_PADRAO = {
    "blindagem_frieza": {
        "polo": POLO_FRIEZA,
        "genero": "f",
        "termos": list(SEMENTES_CATEGORIAS["blindagem_frieza"]),
    },
    "arquetipos_sombrios": {
        "polo": POLO_FRIEZA,
        "genero": "m",
        "termos": list(SEMENTES_CATEGORIAS["arquetipos_sombrios"]),
    },
    "estados_positivos": {
        "polo": POLO_POSITIVO,
        "genero": "f",
        "termos": list(SEMENTES_CATEGORIAS["estados_positivos"]),
    },
    "estados_profundos": {
        "polo": POLO_TRISTEZA,
        "genero": "f",
        "termos": list(SEMENTES_CATEGORIAS["estados_profundos"]),
    },
    "cognicao": {
        "polo": POLO_NEUTRO,
        "genero": "f",
        "termos": list(SEMENTES_CATEGORIAS["cognicao"]),
    },
}

_RE_FRIEZA = re.compile(
    r"\b(frieza|frieza emocional|apatia|apatic[oa]|bloqueio emocional|bloqueio sentimental|"
    r"bloqueio emocional e sentimental|psicopatia|psicopata|sadismo|sadico|desapego|detachment|"
    r"neutralidade|indiferenca|blindagem|calculismo|calculista|predatori[oa]|soberania|glacial|"
    r"sem sentimentos|sem emocoes|arquetipo[s]? sombrio[s]?)\b"
)
_RE_POSITIVO = re.compile(
    r"\b(alegria|felicidade|feliz|contente|euforia|entusiasmo|gratidao|leveza|plenitude|otimismo|positivo)\b"
)
_RE_TRISTEZA = re.compile(
    r"\b(tristeza|triste|melancolia|nostalgia|solidao|solitude|introspeccao|recolhimento|sofrimento)\b"
)

_SUBSTANTIVOS_POR_POLO = {
    POLO_FRIEZA: [
        ("frieza", "f"),
        ("apatia", "f"),
        ("bloqueio emocional", "m"),
        ("indiferença", "f"),
        ("blindagem", "f"),
        ("calculismo", "m"),
        ("domínio", "m"),
        ("silêncio", "m"),
    ],
    POLO_POSITIVO: [
        ("alegria", "f"),
        ("felicidade", "f"),
        ("euforia", "f"),
        ("leveza", "f"),
        ("plenitude", "f"),
    ],
    POLO_TRISTEZA: [
        ("tristeza", "f"),
        ("melancolia", "f"),
        ("introspecção", "f"),
        ("solitude", "f"),
        ("recolhimento", "m"),
    ],
    POLO_NEUTRO: [
        ("foco", "m"),
        ("clareza", "f"),
        ("raciocínio", "m"),
        ("visão", "f"),
        ("análise", "f"),
    ],
}

_ADJETIVOS = {
    "m": ["absoluto", "glacial", "cirúrgico", "estratégico", "contínuo", "silencioso", "funcional", "lúcido"],
    "f": ["absoluta", "glacial", "cirúrgica", "estratégica", "contínua", "silenciosa", "funcional", "lúcida"],
}


def _sem_acento(texto):
    n = unicodedata.normalize("NFKD", str(texto or ""))
    return "".join(c for c in n if not unicodedata.combining(c)).lower().strip()


def _limpar_hashes(texto):
    limpo = re.sub(r"\s*\[[0-9a-fA-F]{4,16}\]", "", str(texto or ""))
    limpo = re.sub(r"\s*#[0-9a-fA-F]{4,16}\b", "", limpo)
    return re.sub(r"\s+", " ", limpo).strip()


def _caminho_json():
    data_dir = (os.environ.get("SKYNET_DATA_DIR") or BASE_DIR).strip() or BASE_DIR
    return os.path.join(data_dir, "lexico_skynet.json")


def _limpar_artigo_duplo(texto):
    limpo = re.sub(r"\s+", " ", str(texto or "").strip())
    limpo = re.sub(r"^(?:o|a)\s+(?:o|a)\s+", lambda m: m.group(0).split()[0] + " ", limpo, flags=re.IGNORECASE)
    return limpo


def _detectar_genero_termo(termo, fallback="f"):
    base = _sem_acento(_limpar_hashes(termo))
    if re.search(r"\b(bloqueio|calculismo|sadismo|dominio|silencio|foco|raciocinio|detachment|calculo)\b", base):
        return "m"
    if re.search(r"\b(frieza|apatia|indiferenca|blindagem|psicopatia|observacao|alegria|felicidade|euforia|leveza|plenitude|tristeza|melancolia|introspeccao|solitude|clareza|visao)\b", base):
        return "f"
    return fallback


def classificar_polo(texto):
    norm = _sem_acento(_limpar_hashes(texto))
    if _RE_FRIEZA.search(norm):
        return POLO_FRIEZA
    if _RE_POSITIVO.search(norm):
        return POLO_POSITIVO
    if _RE_TRISTEZA.search(norm):
        return POLO_TRISTEZA
    return POLO_NEUTRO


def _categoria_por_polo(polo, alvo=""):
    norm = _sem_acento(_limpar_hashes(alvo))
    if polo == POLO_FRIEZA:
        if re.search(r"\b(psicopatia|sadismo|predatori|arquetipo|calculismo|soberania)\b", norm):
            return "arquetipos_sombrios"
        return "blindagem_frieza"
    if polo == POLO_POSITIVO:
        return "estados_positivos"
    if polo == POLO_TRISTEZA:
        return "estados_profundos"
    return "cognicao"


def _polos_incompativeis(polo_a, polo_b):
    if polo_a == POLO_FRIEZA and polo_b == POLO_POSITIVO:
        return True
    if polo_a == POLO_POSITIVO and polo_b == POLO_FRIEZA:
        return True
    return False


def _estado_inicial():
    cats = {}
    for k, v in CATEGORIAS_PADRAO.items():
        cats[k] = {
            "polo": v["polo"],
            "genero": v["genero"],
            "termos": list(dict.fromkeys(v["termos"])),
        }
    return {
        "versao": 3,
        "atualizado_em": time.time(),
        "total_aprendidos": sum(len(x["termos"]) for x in cats.values()),
        "categorias": cats,
        "ultimos_aprendidos": [],
        "historico_contexto": [],
    }


def _carregar_banco_locked():
    caminho = _caminho_json()
    padrao = _estado_inicial()
    if not os.path.exists(caminho):
        return padrao
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)
        if not isinstance(dados, dict):
            return padrao
        cats = dados.get("categorias")
        if not isinstance(cats, dict):
            cats = {}
        for k, v in padrao["categorias"].items():
            atual = cats.get(k)
            if not isinstance(atual, dict):
                cats[k] = dict(v)
            else:
                atual.setdefault("polo", v["polo"])
                atual.setdefault("genero", v["genero"])
                combinados = list(dict.fromkeys(list(v["termos"]) + list(atual.get("termos") or [])))
                cats[k]["termos"] = combinados[-_MAX_TERMOS_POR_CATEGORIA:]
        dados["categorias"] = cats
        dados.setdefault("ultimos_aprendidos", [])
        dados.setdefault("historico_contexto", [])
        dados["total_aprendidos"] = sum(len(x.get("termos") or []) for x in cats.values())
        return dados
    except Exception:
        return padrao


def _salvar_banco_locked(dados):
    caminho = _caminho_json()
    pasta = os.path.dirname(caminho) or BASE_DIR
    os.makedirs(pasta, exist_ok=True)
    dados["atualizado_em"] = time.time()
    dados["total_aprendidos"] = sum(len(x.get("termos") or []) for x in dados.get("categorias", {}).values())
    fd, tmp = tempfile.mkstemp(dir=pasta, prefix=".lexico_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, caminho)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def _registrar_termo_locked(dados, categoria, termo, polo_alvo=None):
    cats = dados.setdefault("categorias", {})
    padrao_cat = CATEGORIAS_PADRAO.get(categoria, {"polo": POLO_NEUTRO, "genero": "f"})
    cat = cats.setdefault(categoria, {"polo": polo_alvo or padrao_cat["polo"], "genero": padrao_cat["genero"], "termos": []})
    cat_polo = cat.get("polo") or POLO_NEUTRO
    termo_limpo = _limpar_artigo_duplo(str(termo or "").strip().lower())
    if not termo_limpo or len(termo_limpo) > 95:
        return False
    polo_termo = polo_alvo or classificar_polo(termo_limpo)
    if _polos_incompativeis(cat_polo, polo_termo):
        return False
    if polo_alvo and _polos_incompativeis(polo_alvo, classificar_polo(termo_limpo)):
        return False
    termos = cat.setdefault("termos", [])
    if termo_limpo in termos:
        return False
    termos.append(termo_limpo)
    if len(termos) > _MAX_TERMOS_POR_CATEGORIA:
        del termos[: len(termos) - _MAX_TERMOS_POR_CATEGORIA]
    ult = dados.setdefault("ultimos_aprendidos", [])
    ult.append({"termo": termo_limpo, "categoria": categoria, "polo": cat_polo, "ts": int(time.time())})
    if len(ult) > 60:
        del ult[: len(ult) - 60]
    return True


def _montar_sintagma_concordante(polo, categoria, seed):
    rng = random.Random(seed)
    genero_cat = CATEGORIAS_PADRAO.get(categoria, {}).get("genero", "f")
    substantivos = _SUBSTANTIVOS_POR_POLO.get(polo) or _SUBSTANTIVOS_POR_POLO[POLO_NEUTRO]
    subst, gen = rng.choice(substantivos)
    gen = gen or genero_cat
    adj = rng.choice(_ADJETIVOS.get(gen, _ADJETIVOS["f"]))
    artigo = "o" if gen == "m" else "a"
    digest = hashlib.sha256(f"{polo}:{categoria}:{subst}:{adj}:{seed}".encode("utf-8")).hexdigest()[:4]
    return _limpar_artigo_duplo(f"{artigo} {subst} {adj} [{digest}]")


def evoluir_passo(qtd_novos=2, alvo_ctx=""):
    """Executa um passo de evolucao lexica continua com concordancia e persistencia atomica."""
    qtd = max(1, min(16, int(qtd_novos or 2)))
    with _LOCK:
        dados = _carregar_banco_locked()
        polo_ctx = classificar_polo(alvo_ctx or "")
        if polo_ctx == POLO_NEUTRO:
            ciclo = int(dados.get("total_aprendidos", 0)) % 3
            polo_ctx = (POLO_FRIEZA, POLO_POSITIVO, POLO_TRISTEZA)[ciclo]

        categorias_elegiveis = [
            k for k, v in dados["categorias"].items()
            if (v.get("polo") == polo_ctx) or (polo_ctx == POLO_NEUTRO)
        ] or ["cognicao"]

        adicionados = []
        tentativas = 0
        while len(adicionados) < qtd and tentativas < qtd * 14:
            tentativas += 1
            cat_nome = categorias_elegiveis[(tentativas + len(adicionados)) % len(categorias_elegiveis)]
            seed = int(hashlib.sha256(f"{cat_nome}:{alvo_ctx}:{time.time_ns()}:{tentativas}".encode("utf-8")).hexdigest()[:12], 16)
            cand = _montar_sintagma_concordante(polo_ctx, cat_nome, seed)
            if _registrar_termo_locked(dados, cat_nome, cand, polo_alvo=polo_ctx):
                adicionados.append(cand)

        if alvo_ctx:
            hist = dados.setdefault("historico_contexto", [])
            hist.append({"ctx": str(alvo_ctx)[:120], "polo": polo_ctx, "novos": adicionados, "ts": int(time.time())})
            if len(hist) > _MAX_HISTORICO:
                del hist[: len(hist) - _MAX_HISTORICO]

        _salvar_banco_locked(dados)
        return {
            "polo": polo_ctx,
            "novos": adicionados,
            "total_aprendidos": dados["total_aprendidos"],
        }


def _afirmacoes_por_intensidade(conceito, polo, genero, intensidade):
    modo = str(intensidade or "NORMAL").strip().upper()
    conceito_limpo = _limpar_hashes(conceito)
    artigo = "o" if genero == "m" else "a"
    base = _limpar_artigo_duplo(f"{artigo} {conceito_limpo}")
    if modo == "EXTREMAMENTE FORCED":
        return [
            f"Ancoragem absoluta e irreversível em {base} em qualquer cenário.",
            f"Execução integral sem ruído: {base} governa cada resposta.",
        ]
    if modo == "FORCED":
        return [
            f"Diretriz reforçada: {base} permanece ativa e consistente.",
            f"Consolidar {base} como eixo principal desta sessão.",
        ]
    return [
        f"Referência contextual ativa: {base}.",
    ]


def integrar(frases, pilares, sinais, alvo="", intensidade="NORMAL"):
    """
    Integra termos do alvo no lexico sem misturar polos opostos,
    injeta afirmacoes conforme intensidade, 1 pilar novo (dict) e 1 sinal novo (dict).
    Retorna (frases, pilares, sinais).
    """
    polo = classificar_polo(alvo)
    cat_destino = _categoria_por_polo(polo, alvo)
    genero = CATEGORIAS_PADRAO.get(cat_destino, {}).get("genero", _detectar_genero_termo(alvo, "f"))

    with _LOCK:
        dados = _carregar_banco_locked()
        alvo_norm = _limpar_hashes(_sem_acento(alvo))
        conceito = alvo_norm[:70] if alvo_norm and len(alvo_norm) >= 2 else CATEGORIAS_PADRAO[cat_destino]["termos"][0]
        if alvo_norm and len(alvo_norm) >= 2:
            _registrar_termo_locked(dados, cat_destino, conceito, polo_alvo=polo)
        evo = evoluir_passo(qtd_novos=1, alvo_ctx=conceito)
        termo_evoluido = (evo.get("novos") or [conceito])[0]

        hist = dados.setdefault("historico_contexto", [])
        hist.append({
            "alvo": str(alvo)[:120],
            "polo": polo,
            "categoria": cat_destino,
            "intensidade": str(intensidade or "NORMAL").upper(),
            "ts": int(time.time()),
        })
        if len(hist) > _MAX_HISTORICO:
            del hist[: len(hist) - _MAX_HISTORICO]
        _salvar_banco_locked(dados)

    frases_out = [_limpar_hashes(f) for f in (frases or [])]
    pilares_out = list(pilares or [])
    sinais_out = list(sinais or [])

    ocorrencias_polo_oposto = 0
    if polo == POLO_FRIEZA:
        ocorrencias_polo_oposto = sum(1 for f in frases_out if classificar_polo(f) == POLO_POSITIVO)
    elif polo == POLO_POSITIVO:
        ocorrencias_polo_oposto = sum(1 for f in frases_out if classificar_polo(f) == POLO_FRIEZA)
    _ = ocorrencias_polo_oposto

    novas_frases = _afirmacoes_por_intensidade(conceito, polo, genero, intensidade)
    for nf in novas_frases:
        if nf not in frases_out:
            frases_out.append(nf)

    conceito_fala = _limpar_hashes(conceito)
    novo_pilar = {
        "titulo": f"♤ A EXPANSÃO DE {conceito_fala.upper()} ♤",
        "linhas": [
            _limpar_artigo_duplo(f"Você integra {conceito_fala} ao seu núcleo mental de forma silenciosa e constante."),
            _limpar_artigo_duplo(f"A cada repetição, {conceito_fala} se consolida como seu padrão natural de decisão."),
        ],
    }
    if not any(isinstance(p, dict) and p.get("titulo") == novo_pilar["titulo"] for p in pilares_out):
        pilares_out.append(novo_pilar)

    termo_limpo_sinal = _limpar_hashes(termo_evoluido)
    novo_sinal = {
        "titulo": f"♤ O SINAL DE {termo_limpo_sinal.upper()} ♤",
        "linhas": [
            _limpar_artigo_duplo(f"Antes de agir, você respira fundo e ativa {termo_limpo_sinal}."),
            _limpar_artigo_duplo(f"Sua postura e seu olhar expressam {termo_limpo_sinal} sem precisar de palavras."),
        ],
    }
    if not any(isinstance(s, dict) and s.get("titulo") == novo_sinal["titulo"] for s in sinais_out):
        sinais_out.append(novo_sinal)

    return frases_out, pilares_out, sinais_out


def resumo_painel():
    with _LOCK:
        dados = _carregar_banco_locked()
        ult = [
            str(x.get("termo", ""))
            for x in (dados.get("ultimos_aprendidos") or [])[-8:]
            if isinstance(x, dict) and x.get("termo")
        ]
        return {
            "total_aprendidos": int(dados.get("total_aprendidos", 0)),
            "ultimos_termos": ult,
        }
