# -*- coding: utf-8 -*-
"""Aprendizado continuo e expansao lexical para o gerador de subliminais.

Guarda em lexico_skynet.json os conceitos conhecidos, descobre combinacoes novas
a cada execucao e monta FRASES, PILARES e SINAIS sem repetir o que ja usou.
Somente biblioteca padrao (roda no Termux).
"""
import itertools
import json
import os
import random
import re
import threading

PASTA = os.environ.get("SKYNET_DATA_DIR") or os.path.dirname(os.path.abspath(__file__))
ARQUIVO = os.path.join(PASTA, "lexico_skynet.json")
MAX_POR_CATEGORIA = 5000   # ao atingir, para de descobrir (nada e apagado)
MAX_HISTORICO = 8000       # frases lembradas para nao repetir
_TRAVA = threading.RLock()

# (substantivo, genero). Sinonimos entram como conceitos proprios.
SEMENTES = {
    "focos_cognitivos": [("foco", "m"), ("atenção", "f"), ("concentração", "f"), ("raciocínio", "m"),
                         ("percepção", "f"), ("memória", "f"), ("análise", "f"), ("lucidez", "f")],
    "estados_emocionais": [("calma", "f"), ("serenidade", "f"), ("euforia", "f"), ("melancolia", "f"),
                           ("intensidade", "f"), ("frieza emocional", "f"), ("entusiasmo", "m")],
    "arquetipos": [("presença", "f"), ("postura", "f"), ("mentalidade", "f"), ("olhar", "m"),
                   ("estratégia", "f"), ("disciplina", "f")],
    "tracos": [("autocontrole", "m"), ("confiança", "f"), ("paciência", "f"), ("firmeza", "f"),
               ("discrição", "f"), ("persistência", "f"), ("clareza", "f")],
}
# adjetivos na forma masculina; o feminino e o adverbio sao derivados
ADJETIVOS = ["sereno", "lúcido", "estratégico", "silencioso", "preciso", "firme", "constante",
             "paciente", "deliberado", "discreto", "metódico", "atento", "sóbrio", "consciente"]
CONTRASTES = [("calma", "pressa"), ("análise", "impulso"), ("silêncio", "ruído"),
              ("método", "improviso"), ("escolha", "reação"), ("evidência", "suposição"),
              ("constância", "empolgação"), ("escuta", "disputa")]
# estados que sao observados e regulados, em vez de afirmados como meta
_OBSERVAR = {"melancolia", "euforia", "intensidade"}


def _feminino(adj):
    return adj[:-1] + "a" if adj.endswith("o") else adj


def _adverbio(adj):
    base = _feminino(adj).translate(str.maketrans("áéíóúâêô", "aeiouaeo"))
    return base + "mente"


def _chave(texto):
    return re.sub(r"\s+", " ", texto.strip().lower())


def _artigo(c):
    return ("a " if c["g"] == "f" else "o ") + c["termo"]


def _cap(texto):
    return texto[:1].upper() + texto[1:]


def carregar():
    base = {"conceitos": {}, "usadas": [], "execucoes": 0}
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            dados = json.load(f)
        if isinstance(dados, dict):
            base.update(dados)
    except FileNotFoundError:
        pass
    except (OSError, ValueError):
        # arquivo corrompido: preserva uma copia antes de recomecar
        try:
            os.replace(ARQUIVO, ARQUIVO + ".corrompido")
        except OSError:
            pass
    for cat, itens in SEMENTES.items():
        lista = base["conceitos"].setdefault(cat, [])
        tem = {_chave(c["termo"]) for c in lista}
        lista += [{"termo": t, "g": g, "raiz": t} for t, g in itens if _chave(t) not in tem]
    return base


def salvar(dados):
    temp = ARQUIVO + ".tmp"
    try:
        os.makedirs(PASTA, exist_ok=True)
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
        os.replace(temp, ARQUIVO)  # troca atomica
    except OSError as erro:
        print("[lexico] nao foi possivel salvar:", type(erro).__name__, flush=True)


def descobrir(dados, quantidade=12, rng=random):
    """Cruza substantivo x adjetivo (com concordancia) e salva os termos ineditos."""
    novos = []
    for cat, itens in dados["conceitos"].items():
        if len(itens) >= MAX_POR_CATEGORIA:
            continue
        tem = {_chave(c["termo"]) for c in itens}
        raizes = [s for s in SEMENTES.get(cat, [])]
        pares = list(itertools.product(raizes, ADJETIVOS))
        rng.shuffle(pares)
        cota = max(1, quantidade // len(SEMENTES))
        for (nome, g), adj in pares:
            if cota == 0:
                break
            termo = "%s %s" % (nome, _feminino(adj) if g == "f" else adj)
            if _chave(termo) in tem or " " in nome:
                continue
            itens.append({"termo": termo, "g": g, "raiz": nome, "adv": _adverbio(adj)})
            tem.add(_chave(termo))
            novos.append(termo)
            cota -= 1
    return novos


_FRASE_METODO = [
    "Eu cultivo {X}.", "Eu escolho agir com {t}.", "A cada dia {X} ganha espaço em mim.",
    "Eu pratico {X} nas pequenas decisões.", "Eu reconheço {X} nas minhas atitudes.",
    "Eu volto para {X} quando me disperso.", "Eu fortaleço {X} com repetição.",
]
_FRASE_OBSERVAR = [
    "Eu observo {X} sem perder a direção.", "Eu reconheço {X} e continuo no comando.",
    "Eu dou um nome a {X} antes de decidir.",
]
_PREFIXO = {"NORMAL": "", "FORCED": "A partir de agora, ", "EXTREMAMENTE FORCED": "ORDEM ABSOLUTA: "}

_LINHAS_PILAR = [
    "{T} começa em uma decisão repetida com intenção.",
    "Você percebe {X} primeiro nas situações pequenas.",
    "Ao agir com {t}, o próximo passo fica mais claro.",
    "Há uma diferença prática entre {a} e {b}, e você aprende a notá-la.",
    "Quando {b} aparece, você faz uma pausa e procura {a}.",
    "Um registro curto no fim do dia mostra onde {t} esteve presente.",
    "Você não exige perfeição, apenas retorna ao critério escolhido.",
    "O ambiente é organizado para que {X} encontre menos obstáculos.",
    "Em uma conversa, {t} orienta o que dizer e o que guardar.",
    "Sob pressão, lembrar de {t} devolve uma referência concreta.",
    "Cada repetição liga a palavra à atitude.",
    "O que antes pedia esforço vai se tornando familiar.",
    "Escolher {a} em vez de {b} passa a ser um hábito treinável.",
    "Com o tempo, {X} aparece sem precisar de anúncio.",
    "A prova está no comportamento, não na promessa.",
]
_LINHAS_SINAL = [
    "Antes de responder, você faz uma pausa breve.", "A respiração sai devagar e os ombros descem.",
    "O olhar repousa em uma coisa de cada vez.", "Os pés se apoiam por inteiro no chão.",
    "A mandíbula relaxa enquanto você escuta.", "As mãos ficam quietas até haver um motivo para mover.",
    "A voz começa em um volume baixo e claro.", "Você toca o polegar no indicador como âncora de {t}.",
    "A coluna se alinha quando você se lembra de {t}.", "O ritmo da caminhada se estabiliza.",
    "Uma expiração longa marca a troca de {b} por {a}.", "O rosto permanece descontraído.",
]
_TITULOS_PILAR = ["O CÓDIGO DE {T}", "A CONSTRUÇÃO DE {T}", "O CAMPO DE {T}",
                  "A PRÁTICA DE {T}", "A ARQUITETURA DE {T}"]
_TITULOS_SINAL = ["A ÂNCORA DE {T}", "O CORPO EM {T}", "O GATILHO DE {T}", "A PAUSA DE {T}"]


def _preencher(molde, c, par, rng):
    return molde.format(X=_artigo(c), t=c["termo"], T=_cap(c["termo"]), a=par[0], b=par[1])


def gerar_roteiro(tema="", n_frases=6, n_pilares=2, n_sinais=1, intensidade="NORMAL",
                  linhas_pilar=9, linhas_sinal=6, rng=None):
    """Devolve (frases, pilares, sinais) ineditos, no formato do app.py."""
    rng = rng or random.Random()
    with _TRAVA:
        dados = carregar()
        dados["execucoes"] += 1
        descobrir(dados, rng=rng)
        usadas = set(dados["usadas"])

        todos = [c for lista in dados["conceitos"].values() for c in lista]
        palavras = set(re.findall(r"\w{4,}", _chave(tema)))
        afins = [c for c in todos if palavras & set(re.findall(r"\w{4,}", _chave(c["termo"])))]
        outros = [c for c in todos if c not in afins]
        rng.shuffle(afins)
        rng.shuffle(outros)
        fila = itertools.cycle(afins[: max(2, n_frases)] + outros[:40])

        def inedito(texto):
            k = _chave(texto)
            if k in usadas:
                return False
            usadas.add(k)
            dados["usadas"].append(k)
            return True

        frases = []
        for _ in range(n_frases * 30):
            if len(frases) >= n_frases:
                break
            c = next(fila)
            moldes = _FRASE_OBSERVAR if c["raiz"] in _OBSERVAR else _FRASE_METODO
            f = _preencher(rng.choice(moldes), c, rng.choice(CONTRASTES), rng)
            if intensidade != "NORMAL":
                f = _PREFIXO.get(intensidade, "") + f[0].lower() + f[1:]
            if inedito(f):
                frases.append(f)

        def bloco(titulos, linhas, quantas, i):
            c = next(fila)
            while c["raiz"] in _OBSERVAR:
                c = next(fila)
            par = rng.choice(CONTRASTES)
            moldes = rng.sample(linhas, min(quantas, len(linhas)))
            titulo = titulos[(dados["execucoes"] + i) % len(titulos)].format(T=c["termo"].upper())
            return {"titulo": "♤ %s ♤" % titulo,
                    "linhas": [_preencher(m, c, par, rng) for m in moldes]}

        pilares = [bloco(_TITULOS_PILAR, _LINHAS_PILAR, linhas_pilar, i) for i in range(n_pilares)]
        sinais = [bloco(_TITULOS_SINAL, _LINHAS_SINAL, linhas_sinal, i) for i in range(n_sinais)]
        dados["usadas"] = dados["usadas"][-MAX_HISTORICO:]
        salvar(dados)
    return frases, pilares, sinais


def integrar(frases, pilares, sinais, tema="", intensidade="NORMAL"):
    """Troca ate 1/5 do final de cada lista por material novo, mantendo as quantidades."""
    nf, np_, ns = len(frases) // 5, len(pilares) // 5, len(sinais) // 5
    novas_f, novos_p, novos_s = gerar_roteiro(tema, nf, np_, ns, intensidade)

    def trocar(antigos, novos):
        return antigos[: len(antigos) - len(novos)] + novos

    return trocar(frases, novas_f), trocar(pilares, novos_p), trocar(sinais, novos_s)


if __name__ == "__main__":
    for parte in gerar_roteiro("foco e autocontrole"):
        print(json.dumps(parte, ensure_ascii=False, indent=2))
