import os
import re
import json
import time
import random
import threading
import unicodedata

from flask import Flask, request, jsonify, Response

app = Flask(__name__)
VERSAO = "29.0"

# =====================================================================
# FIREWALL DE CAMADA 3 (HITS / BANS)
# =====================================================================
LIMITE_POR_MINUTO = 60
JANELA_SEGUNDOS = 60
BANIMENTO_SEGUNDOS = 600
HITS = {}
BANS = {}
TRAVA = threading.Lock()


def ip_cliente():
    xff = request.headers.get("X-Forwarded-For", "")
    if xff:
        return xff.split(",")[0].strip()
    return request.remote_addr or "0.0.0.0"


@app.before_request
def firewall():
    ip = ip_cliente()
    agora = time.time()
    with TRAVA:
        ate = BANS.get(ip)
        if ate:
            if agora < ate:
                return jsonify({"erro": "IP banido temporariamente por excesso de requisicoes."}), 429
            del BANS[ip]
        fila = [t for t in HITS.get(ip, []) if agora - t < JANELA_SEGUNDOS]
        fila.append(agora)
        HITS[ip] = fila
        if len(fila) > LIMITE_POR_MINUTO:
            BANS[ip] = agora + BANIMENTO_SEGUNDOS
            HITS.pop(ip, None)
            return jsonify({"erro": "Limite excedido. Banimento de 10 minutos aplicado."}), 429
        if len(HITS) > 5000:
            for k in [k for k, v in HITS.items() if not v or agora - v[-1] > JANELA_SEGUNDOS]:
                HITS.pop(k, None)


# =====================================================================
# TRAVA DE SEGURANCA (BLOCK)
# =====================================================================
BLOCK = (
    "suicid", "autolesao", "automutil", "auto lesao", "auto mutil",
    "me matar", "se matar", "cortar os pulsos", "arma de fogo", "armas de fogo",
    "explosiv", "bomba caseira", "fabricar bomba", "envenenar",
)


def normalizar(texto):
    t = unicodedata.normalize("NFKD", texto)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.lower()


def bloqueado(texto):
    n = normalizar(texto)
    return any(b in n for b in BLOCK)


# =====================================================================
# MOTOR COMBINATORIO DE AFIRMACOES (THEMES)
# =====================================================================
ABERTURAS = [
    "A cada respiração,", "Em silêncio,", "Diante de qualquer distração,",
    "Quando todos hesitam,", "Hoje,", "Sem pedir permissão,",
    "No centro de qualquer tempestade,", "Antes que o mundo acorde,",
    "Mesmo cansado,", "Com a mente inteira presente,", "Passo após passo,",
    "Sob qualquer pressão,",
]

CONECTORES = ["e por isso", "e assim", "enquanto", "porque", "e então", "e é assim que"]

# Modelos: vp = verbo em 1a pessoa | tp = verbo em 3a pessoa (apos "alguém que")
# neg = acao rejeitada | ident = substantivo de identidade | cond = clausula de pressao
MODELOS = [
    "Eu {vp_a}, {con} eu {vp_b}.",
    "{abertura} eu {vp}.",
    "Eu sou alguém que {tp}.",
    "Eu sou {ident}.",
    "Quanto mais {cond}, mais eu {vp}.",
    "Eu não {neg}; eu {vp}.",
    "{abertura} eu sou alguém que {tp}, {con} eu {vp}.",
    "Eu sou {ident}, {con} eu {vp}.",
]

THEMES = {
    "foco": {
        "titulo": "Foco Extremo",
        "gatilhos": ["foco", "concentra", "atencao", "produtiv"],
        "vp": [
            "mantenho a atenção inteira em uma única tarefa",
            "silencio cada pensamento que não me serve",
            "respiro fundo e aprofundo minha concentração",
            "bloqueio qualquer ruído que tente me tirar do caminho",
            "enxergo apenas o próximo passo e o executo com precisão",
            "treino minha mente para permanecer imóvel diante da distração",
            "sustento a concentração até a tarefa estar concluída",
            "dirijo minha energia mental como um feixe de luz",
            "ignoro o impulso de desviar o olhar do objetivo",
            "entro em estado de clareza profunda quando decido",
        ],
        "tp": [
            "transforma atenção em poder",
            "permanece inabalável no meio do caos",
            "completa o que começa sem negociar consigo mesmo",
            "enxerga através do ruído até encontrar o essencial",
            "controla onde a própria mente se fixa",
            "trabalha em profundidade enquanto os outros se dispersam",
            "faz de cada minuto um ato de intenção",
        ],
        "neg": [
            "entrego minha atenção a distrações vazias",
            "troco o essencial pelo imediato",
            "deixo o celular decidir o meu dia",
            "abandono uma tarefa na metade",
            "me perco em pensamentos dispersos",
        ],
        "ident": [
            "a mente que ninguém consegue distrair",
            "o silêncio que precede o trabalho extraordinário",
            "a atenção convertida em força",
            "o foco absoluto em movimento",
            "a clareza que atravessa qualquer ruído",
        ],
        "cond": [
            "o mundo ao redor faz barulho",
            "a distração tenta me alcançar",
            "a tarefa se torna difícil",
            "o cansaço pressiona minha mente",
            "o tempo parece escasso",
        ],
        "anc": [
            "Minha atenção é o recurso mais valioso que possuo, e eu a protejo como um território sagrado.",
            "Onde eu coloco o foco, a realidade se organiza ao meu redor.",
            "Eu escolho profundidade em um mundo que vive de superfície.",
            "Cada minuto de concentração plena me aproxima de uma versão superior de mim mesmo.",
            "Minha mente é uma lâmina afiada, e eu decido onde ela corta.",
            "Eu não busco motivação; eu construí uma estrutura que me conduz.",
        ],
    },
    "disciplina": {
        "titulo": "Disciplina Inabalável",
        "gatilhos": ["disciplin", "habito", "constancia", "rotina", "procrastin"],
        "vp": [
            "cumpro o que prometi a mim mesmo, sem negociação",
            "faço primeiro o que é difícil",
            "transformo repetição em identidade",
            "levanto e executo mesmo sem vontade",
            "escolho o desconforto de hoje em vez do arrependimento de amanhã",
            "sigo meu plano com a frieza de quem já decidiu",
            "domino cada impulso que tenta me desviar da rota",
            "construo hábitos que trabalham por mim enquanto eu descanso",
            "meço meu valor pelas ações e não pelas intenções",
            "obedeço à minha palavra acima de qualquer humor",
        ],
        "tp": [
            "age em vez de esperar vontade",
            "vence a si mesmo antes de enfrentar o mundo",
            "faz da rotina uma fortaleza",
            "mantém a palavra dada à própria mente",
            "avança um pouco mais a cada dia, sem exceção",
            "trata a disciplina como forma de liberdade",
            "não precisa de aplausos para continuar",
        ],
        "neg": [
            "adio o que posso fazer agora",
            "dependo de motivação para agir",
            "quebro uma promessa feita a mim mesmo",
            "cedo ao primeiro desconforto",
            "justifico a preguiça com desculpas elegantes",
        ],
        "ident": [
            "a constância que vence o talento",
            "a pessoa que cumpre tudo o que decide",
            "a rotina transformada em armadura",
            "a vontade forjada por milhares de repetições",
            "o compromisso que não negocia",
        ],
        "cond": [
            "a preguiça tenta me convencer",
            "o caminho exige mais de mim",
            "ninguém está me observando",
            "o resultado demora a aparecer",
            "o conforto me chama de volta",
        ],
        "anc": [
            "A disciplina é a forma mais pura de amor-próprio que eu pratico.",
            "Eu não preciso estar inspirado; eu preciso estar presente e fazer.",
            "Cada promessa cumprida reforça a confiança que tenho em mim.",
            "Eu sou o resultado das decisões que repito todos os dias.",
            "O que os outros chamam de sacrifício, eu chamo de investimento em quem eu me torno.",
            "Minha vontade é um músculo, e hoje eu a treino sem piedade.",
        ],
    },
    "persuasao": {
        "titulo": "Persuasão e Influência",
        "gatilhos": ["persua", "influenc", "oratoria", "comunicacao", "carisma", "convenc"],
        "vp": [
            "falo com calma, e a calma faz cada palavra pesar mais",
            "escuto mais do que falo e descubro o que realmente move cada pessoa",
            "faço perguntas precisas que conduzem ao ponto que desejo",
            "uso pausas como instrumentos de autoridade",
            "conto histórias que transformam argumentos em convicção",
            "adapto minha linguagem ao universo de quem me escuta",
            "sustento o olhar com firmeza tranquila",
            "falo com clareza e sem pressa, certo do meu valor",
            "apresento ideias de modo que os outros as escolham por conta própria",
            "construo confiança antes de pedir qualquer coisa",
        ],
        "tp": [
            "fala pouco e é lembrado por muito tempo",
            "entende o que o outro deseja antes de falar",
            "conduz conversas com a serenidade de quem já sabe o rumo",
            "inspira confiança no primeiro minuto",
            "transforma resistência em curiosidade",
            "faz da empatia a ferramenta mais afiada da comunicação",
            "convence sem precisar elevar a voz",
        ],
        "neg": [
            "imponho minhas ideias pela força",
            "falo apenas para ouvir a minha própria voz",
            "me escondo atrás de palavras inseguras",
            "interrompo quem merece ser compreendido",
            "peço desculpas por existir em uma conversa",
        ],
        "ident": [
            "a voz que as pessoas escolhem ouvir",
            "a presença que organiza qualquer sala",
            "a calma que dá peso ao que digo",
            "o argumento sustentado por caráter",
            "a influência construída com paciência",
        ],
        "cond": [
            "a sala fica em silêncio para me ouvir",
            "a conversa se torna tensa",
            "alguém duvida das minhas palavras",
            "a decisão está nas mãos do outro",
            "a pressão aumenta",
        ],
        "anc": [
            "Minhas palavras carregam o peso de quem pensa antes de falar.",
            "Eu influencio pelo exemplo, pela escuta e pela clareza das minhas intenções.",
            "Quem me ouve sente segurança, e por isso decide me acompanhar.",
            "Eu domino a arte de dizer a coisa certa no momento exato.",
            "Persuasão verdadeira nasce de compreender o outro melhor do que ele mesmo se expressa.",
            "Minha voz é firme, minha mente é clara e minha presença é inegável.",
        ],
    },
    "linguagem_corporal": {
        "titulo": "Linguagem Corporal",
        "gatilhos": ["linguagem corporal", "corporal", "postura", "gestos"],
        "vp": [
            "mantenho a coluna ereta e os ombros abertos",
            "ocupo meu espaço com tranquilidade e presença",
            "movimento as mãos com intenção e sem pressa",
            "leio cada gesto, cada pausa e cada olhar ao meu redor",
            "sustento contato visual firme e acolhedor",
            "respiro fundo e deixo meu corpo comunicar segurança",
            "ando com passos firmes e ritmo constante",
            "percebo a tensão no rosto dos outros antes que eles a admitam",
            "relaxo o maxilar e solto o excesso de tensão",
            "alinho o que digo com o que meu corpo expressa",
        ],
        "tp": [
            "entra em qualquer ambiente com presença serena",
            "enxerga o que o corpo dos outros revela sem dizer nada",
            "transmite autoridade sem esforço",
            "domina o próprio corpo para dominar a própria mente",
            "se movimenta com precisão e calma",
            "faz do silêncio um gesto poderoso",
            "não precisa de palavras para ser notado",
        ],
        "neg": [
            "encolho meu corpo para me proteger",
            "desvio o olhar por insegurança",
            "escondo as mãos como quem teme ser visto",
            "deixo a tensão tomar o meu rosto",
            "me curvo diante do que posso enfrentar",
        ],
        "ident": [
            "a postura que fala antes de mim",
            "o corpo que expressa segurança em cada movimento",
            "o observador que percebe o que ninguém diz",
            "a presença que preenche o ambiente",
            "a calma visível em cada gesto",
        ],
        "cond": [
            "o ambiente está tenso",
            "todos os olhares se voltam para mim",
            "alguém tenta me intimidar",
            "o nervosismo tenta aparecer",
            "o silêncio se estende",
        ],
        "anc": [
            "Meu corpo e minha mente trabalham em perfeita sintonia.",
            "Cada gesto que faço é deliberado, calmo e carregado de significado.",
            "Eu leio as pessoas pelos pequenos sinais que elas nem sabem que emitem.",
            "Minha postura é a minha primeira palavra e a mais convincente.",
            "Eu habito meu corpo com orgulho, firmeza e liberdade.",
            "Segurança não é algo que finjo; é algo que pratico até se tornar natural.",
        ],
    },
    "psicologia_sombria": {
        "titulo": "Psicologia Sombria",
        "gatilhos": ["sombria", "sombra", "psicologia", "autoconhecimento"],
        "vp": [
            "encaro meus medos mais profundos sem desviar o olhar",
            "reconheço minhas sombras e as transformo em aliadas",
            "observo os motivos ocultos por trás das minhas próprias reações",
            "estudo o comportamento humano com frieza e honestidade",
            "aceito os impulsos que escondi de mim mesmo e os conduzo com consciência",
            "percebo quando o ego tenta me manipular e retomo o controle",
            "analiso padrões antes de reagir a qualquer provocação",
            "enxergo as máscaras que as pessoas usam e permaneço sem máscara",
            "uso o autoconhecimento como a ferramenta mais precisa que possuo",
            "olho para dentro com a coragem de quem não teme a verdade",
        ],
        "tp": [
            "conhece a própria sombra e por isso não é governado por ela",
            "enxerga os padrões que movem os outros",
            "transforma o desconforto em compreensão",
            "mantém a mente fria quando todos perdem o controle",
            "não se deixa levar por emoções que não examinou",
            "encontra poder naquilo que os outros evitam sentir",
            "estuda a si mesmo com mais rigor do que estuda o mundo",
        ],
        "neg": [
            "fujo da verdade sobre mim mesmo",
            "projeto nos outros o que recuso admitir em mim",
            "me deixo conduzir por impulsos que não compreendo",
            "reajo antes de entender",
            "escondo de mim o que preciso enxergar",
        ],
        "ident": [
            "a consciência que ilumina a própria sombra",
            "o observador imóvel por trás de cada emoção",
            "a mente que se conhece até o fundo",
            "a coragem de olhar o que está oculto",
            "o equilíbrio entre luz e escuridão",
        ],
        "cond": [
            "uma emoção intensa me domina",
            "alguém tenta me provocar",
            "a verdade se mostra desconfortável",
            "meu ego exige uma reação",
            "o medo aparece",
        ],
        "anc": [
            "Quem domina a própria sombra deixa de ser dominado por qualquer coisa.",
            "Eu olho para a escuridão interior e encontro nela uma fonte de força.",
            "Nada em mim é estranho, e por isso nada em mim me controla.",
            "Eu observo, compreendo e só então decido o que fazer.",
            "A verdade sobre mim mesmo é o meu alicerce mais firme.",
            "Eu integro todas as partes de quem sou e me torno inteiro.",
        ],
    },
    "energia": {
        "titulo": "Energia e Vitalidade",
        "gatilhos": ["energia", "vitalidade", "disposicao", "vigor"],
        "vp": [
            "acordo com o corpo desperto e a mente afiada",
            "respiro fundo e sinto a energia subir por todo o meu corpo",
            "movimento meu corpo com vigor e propósito",
            "cuido do meu sono como quem protege um tesouro",
            "transformo cansaço em determinação renovada",
            "mantenho meu ritmo firme e minha vitalidade alta",
            "recarrego minha força com descanso, água e movimento",
            "sinto o entusiasmo crescer a cada decisão acertada",
            "direciono minha energia apenas ao que importa",
            "levanto com disposição e atravesso o dia com intensidade",
        ],
        "tp": [
            "transborda vitalidade em tudo o que faz",
            "recupera a força com inteligência",
            "acorda com fogo e dorme em paz",
            "faz da energia um recurso cultivado e não desperdiçado",
            "irradia disposição em qualquer ambiente",
            "mantém o ritmo mesmo quando o mundo desacelera",
            "converte intensidade em resultado",
        ],
        "neg": [
            "desperdiço minha energia com preocupações vazias",
            "me arrasto pelo dia sem propósito",
            "esgoto minha força com o que não importa",
            "aceito o cansaço como identidade",
            "adio meu descanso até me esgotar",
        ],
        "ident": [
            "a energia que se renova a cada manhã",
            "o fogo constante da vontade",
            "a vitalidade em movimento",
            "a força que sustenta cada tarefa",
            "a disposição que contagia quem está por perto",
        ],
        "cond": [
            "o cansaço tenta me vencer",
            "o dia exige mais de mim",
            "a manhã começa pesada",
            "o ritmo acelera",
            "a energia parece baixa",
        ],
        "anc": [
            "Meu corpo é forte, meu sono é profundo e minha energia cresce quando eu a cultivo.",
            "Eu desperto cada célula do meu corpo com respirações lentas e profundas.",
            "A energia de que eu preciso já vive dentro de mim; eu apenas a convoco.",
            "A cada dia eu me torno mais vital, mais firme e mais presente.",
            "Eu sou movimento, vigor e vontade em harmonia.",
            "Eu cuido da minha energia com a mesma seriedade com que persigo meus objetivos.",
        ],
    },
    "light_yagami": {
        "titulo": "Arquétipo Light Yagami",
        "gatilhos": ["light", "yagami", "kira", "estrateg", "death note"],
        "vp": [
            "penso vários passos à frente de qualquer situação",
            "mantenho a mente fria e o semblante tranquilo",
            "analiso cada variável antes de agir",
            "planejo em silêncio e executo com precisão",
            "controlo minhas emoções para que elas nunca controlem meu julgamento",
            "estudo as pessoas como quem estuda um tabuleiro",
            "converto cada obstáculo em uma peça do meu plano",
            "sustento uma disciplina intelectual implacável",
            "decido com lógica e persigo meu ideal com paciência",
            "mantenho meus planos em segredo até que o momento seja perfeito",
        ],
        "tp": [
            "calcula cada movimento antes de fazê-lo",
            "carrega a calma de quem já previu o desfecho",
            "une inteligência, paciência e visão de longo prazo",
            "transforma estratégia em vantagem silenciosa",
            "nunca revela mais do que o necessário",
            "enxerga o jogo inteiro enquanto os outros veem apenas uma jogada",
            "aprende com cada erro e refina o próprio plano",
        ],
        "neg": [
            "ajo por impulso sem pensar nas consequências",
            "revelo meus planos antes do tempo",
            "subestimo o poder de uma mente preparada",
            "me deixo abalar por provocações",
            "improviso quando posso planejar",
        ],
        "ident": [
            "a mente estratégica que ninguém consegue prever",
            "o intelecto afiado sob uma calma impecável",
            "o jogador que enxerga o tabuleiro inteiro",
            "a lógica elevada à forma de arte",
            "o planejador paciente de um futuro maior",
        ],
        "cond": [
            "o cenário se torna complexo",
            "a situação exige frieza",
            "a pressão aumenta",
            "o adversário parece estar à frente",
            "o plano precisa ser ajustado",
        ],
        "anc": [
            "Minha inteligência é a ferramenta com que construo o meu destino.",
            "Eu sigo meu plano com frieza, paciência e convicção absoluta.",
            "Toda grande conquista começa em uma mente que pensou antes de todos.",
            "Eu sou metódico, preciso e inabalável em meu propósito.",
            "Meu ideal me guia, e minha lógica o transforma em realidade.",
            "Eu penso como estrategista, ajo como arquiteto e persisto como quem não perde o rumo.",
        ],
    },
}


def dados_tema_livre(tema):
    """Pool genérico para qualquer tema não cadastrado (o tema entra nos slots)."""
    return {
        "titulo": tema.title(),
        "vp": [
            "me dedico a %s com disciplina absoluta" % tema,
            "aprofundo meu domínio sobre %s todos os dias" % tema,
            "estudo %s com atenção implacável" % tema,
            "transformo %s em uma das minhas maiores forças" % tema,
            "pratico %s até que se torne instinto" % tema,
            "enxergo em %s um caminho de evolução constante" % tema,
            "sustento minha dedicação a %s mesmo sem vontade" % tema,
            "respiro fundo e avanço em %s com serenidade" % tema,
        ],
        "tp": [
            "domina %s com paciência e precisão" % tema,
            "evolui em %s a cada dia" % tema,
            "transforma %s em vantagem real" % tema,
            "constrói maestria em %s sem pressa e sem pausa" % tema,
            "persiste em %s quando os outros desistem" % tema,
        ],
        "neg": [
            "abandono %s na primeira dificuldade" % tema,
            "troco %s por conforto passageiro" % tema,
            "adio minha evolução em %s" % tema,
            "duvido da minha capacidade em %s" % tema,
        ],
        "ident": [
            "a pessoa que se torna mestra em %s" % tema,
            "o estudante incansável de %s" % tema,
            "a constância que transforma %s em talento" % tema,
            "a mente dedicada por inteiro a %s" % tema,
        ],
        "cond": [
            "%s se mostra desafiador" % tema,
            "o caminho em %s exige mais de mim" % tema,
            "o progresso em %s demora a aparecer" % tema,
            "o cansaço tenta me afastar de %s" % tema,
        ],
        "anc": [
            "Meu domínio sobre %s cresce em silêncio, dia após dia." % tema,
            "Eu construí uma relação sólida e permanente com %s." % tema,
            "Cada hora dedicada a %s me torna mais preciso, mais firme e mais capaz." % tema,
            "Eu escolho %s com consciência, e minha escolha se renova a cada manhã." % tema,
            "O que eu pratico em %s hoje define quem eu sou amanhã." % tema,
        ],
    }


def preencher(modelo, dados):
    a, b = random.sample(dados["vp"], 2)
    mapa = {
        "vp_a": a,
        "vp_b": b,
        "vp": random.choice(dados["vp"]),
        "tp": random.choice(dados["tp"]),
        "neg": random.choice(dados["neg"]),
        "ident": random.choice(dados["ident"]),
        "cond": random.choice(dados["cond"]),
        "abertura": random.choice(ABERTURAS),
        "con": random.choice(CONECTORES),
    }
    texto = re.sub(r"\{(\w+)\}", lambda m: mapa[m.group(1)], modelo)
    return texto[0].upper() + texto[1:]


def gerar_afirmacoes(dados, quantidade=48):
    resultado = list(dados["anc"])
    vistos = set(resultado)
    tentativas = 0
    while len(resultado) < quantidade and tentativas < 4000:
        tentativas += 1
        frase = preencher(random.choice(MODELOS), dados)
        if frase not in vistos:
            vistos.add(frase)
            resultado.append(frase)
    random.shuffle(resultado)
    return resultado


# =====================================================================
# INTERPRETACAO DO PEDIDO
# =====================================================================
def detectar_tema(norm):
    melhor, pontos = None, 0
    for chave, dados in THEMES.items():
        p = sum(1 for g in dados["gatilhos"] if g in norm)
        if p > pontos:
            melhor, pontos = chave, p
    return melhor


def extrair_tema_livre(msg):
    m = re.search(r"(?:sobre|tema|acerca de)\s+(.+)", msg, re.IGNORECASE)
    if not m:
        return None
    tema = m.group(1)
    tema = re.split(r"\s+(?:por|durante|com|em)\s+\d|\s+\d+\s*(?:min|hora|h\b)", tema, maxsplit=1)[0]
    tema = re.sub(r"[^\w\s\-]", "", tema, flags=re.UNICODE).strip()
    tema = tema[:40].strip()
    return tema if len(tema) >= 3 else None


def extrair_duracao(msg):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(horas?|h|minutos?|min)\b", normalizar(msg))
    if not m:
        return 60
    valor = float(m.group(1).replace(",", "."))
    minutos = valor * 60 if m.group(2).startswith("h") else valor
    return int(max(5, min(300, minutos)))


def fazer_slug(texto):
    s = re.sub(r"[^a-z0-9]+", "_", normalizar(texto)).strip("_")[:30]
    return s or "subliminal"


# =====================================================================
# MOLDE DO SCRIPT DE AUDIO (motor fixo e corrigido)
# =====================================================================
MOLDE_AUDIO = r'''import os
import sys
import time
import random
import shutil
import subprocess

try:
    import numpy as np
except ImportError:
    print("[ERRO] numpy ausente. Rode: pkg install python-numpy")
    sys.exit(1)

try:
    from gtts import gTTS
except ImportError:
    print("[INFO] Instalando gTTS...")
    subprocess.run([sys.executable, "-m", "pip", "install", "gTTS", "-q"])
    try:
        from gtts import gTTS
    except ImportError:
        gTTS = None
        print("[AVISO] gTTS indisponivel. Usando espeak como voz.")

# ---------------------------------------------------------------
# CONFIGURACAO: @@TITULO@@
# ---------------------------------------------------------------
SLUG = "@@SLUG@@"
DURACAO_MIN = @@DURACAO@@
FS = 22050
FREQ_BASE = 216.0
BATIMENTO_HZ = 6.0
AMP_TOM = 0.22
GANHO_VOZ = 0.55
CORTE_HZ = 4000.0
TRANSICAO_HZ = 400.0
FADE_MS = 15
PAUSA_MIN = 2.5
PAUSA_MAX = 5.5
CACHE = "./cache_" + SLUG

AFIRMACOES = @@AFIRMACOES@@


def pasta_saida():
    alvo = "/storage/emulated/0/Download"
    if os.path.isdir(alvo) and os.access(alvo, os.W_OK):
        return alvo
    return os.getcwd()


def decodificar(caminho):
    cmd = ["ffmpeg", "-v", "error", "-i", caminho, "-f", "f32le",
           "-ar", str(FS), "-ac", "1", "pipe:1"]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    if r.returncode != 0 or not r.stdout:
        return None
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def voz_gtts(texto, caminho):
    if gTTS is None:
        return False
    for tentativa in range(4):
        try:
            gTTS(text=texto, lang="pt", tld="com.br", slow=False).save(caminho)
            return True
        except Exception as e:
            espera = 5 * (tentativa + 1) + random.uniform(0, 2)
            print(f"[AVISO] gTTS falhou ({e}). Nova tentativa em {espera:.0f}s")
            time.sleep(espera)
    return False


def voz_espeak(texto, caminho):
    for binario in ("espeak-ng", "espeak"):
        if shutil.which(binario):
            r = subprocess.run([binario, "-v", "pt-br", "-s", "135", "-w", caminho, texto],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if r.returncode == 0 and os.path.exists(caminho):
                return True
    return False


def sintetizar(texto, indice):
    mp3 = os.path.join(CACHE, f"v{indice}.mp3")
    wav = os.path.join(CACHE, f"v{indice}.wav")
    audio = None
    if voz_gtts(texto, mp3):
        audio = decodificar(mp3)
    if audio is None and voz_espeak(texto, wav):
        audio = decodificar(wav)
    for arq in (mp3, wav):
        if os.path.exists(arq):
            os.remove(arq)
    return audio


def passa_baixa_fft(x, fs, corte, transicao):
    # Corta tudo acima de "corte" Hz com transicao suave (cosseno) para evitar ringing
    n = len(x)
    espectro = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(n, 1.0 / fs)
    mascara = np.ones_like(freqs)
    mascara[freqs >= corte] = 0.0
    zona = (freqs > corte - transicao) & (freqs < corte)
    mascara[zona] = 0.5 * (1.0 + np.cos(np.pi * (freqs[zona] - (corte - transicao)) / transicao))
    return np.fft.irfft(espectro * mascara, n).astype(np.float32)


def preparar_voz(x):
    x = passa_baixa_fft(x, FS, CORTE_HZ, TRANSICAO_HZ)
    pico = float(np.max(np.abs(x))) if len(x) else 0.0
    if pico < 1e-6:
        return None
    x = x / pico * GANHO_VOZ
    fade = min(int(FS * FADE_MS / 1000), len(x) // 2)
    if fade > 0:
        rampa = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        x[:fade] *= rampa
        x[-fade:] *= rampa[::-1]
    return x.astype(np.float32)


def tom_estereo(inicio, n):
    # Seno real em fase continua: esquerda 216 Hz, direita 216 + batimento
    t = (np.arange(n, dtype=np.float64) + inicio) / FS
    esq = np.sin(2.0 * np.pi * FREQ_BASE * t)
    dir_ = np.sin(2.0 * np.pi * (FREQ_BASE + BATIMENTO_HZ) * t)
    return (AMP_TOM * np.stack([esq, dir_], axis=1)).astype(np.float32)


def main():
    if not shutil.which("ffmpeg"):
        print("[ERRO] ffmpeg ausente. Rode: pkg install ffmpeg")
        sys.exit(1)

    minutos = DURACAO_MIN
    if len(sys.argv) > 1:
        try:
            minutos = float(sys.argv[1])
        except ValueError:
            pass
    total_amostras = int(minutos * 60 * FS)

    os.makedirs(CACHE, exist_ok=True)
    print(f"[INICIO] Projeto: {SLUG} | {len(AFIRMACOES)} afirmacoes | {minutos:.0f} min")

    vozes = []
    for i, texto in enumerate(AFIRMACOES):
        print(f"[VOZ {i + 1}/{len(AFIRMACOES)}] {texto[:45]}...")
        bruto = sintetizar(texto, i)
        if bruto is not None:
            pronta = preparar_voz(bruto)
            if pronta is not None:
                vozes.append(pronta)
        time.sleep(random.uniform(1.5, 3.0))

    if not vozes:
        print("[ERRO] Nenhuma voz foi sintetizada. Verifique a internet ou instale espeak.")
        sys.exit(1)

    bruto_pcm = os.path.join(CACHE, "mix.raw")
    pos = 0
    fila = []
    ultimo_print = 0
    with open(bruto_pcm, "wb") as f:
        while pos < total_amostras:
            if not fila:
                fila = list(range(len(vozes)))
                random.shuffle(fila)
            voz = vozes[fila.pop()]
            pausa = int(FS * random.uniform(PAUSA_MIN, PAUSA_MAX))
            n = len(voz) + pausa
            bloco = tom_estereo(pos, n)
            bloco[:len(voz), 0] += voz
            bloco[:len(voz), 1] += voz
            np.clip(bloco, -1.0, 1.0, out=bloco)
            f.write((bloco * 32767.0).astype("<i2").tobytes())
            pos += n
            if pos - ultimo_print > FS * 60:
                ultimo_print = pos
                print(f"[MIXAGEM] {pos / FS / 60:.1f} / {minutos:.0f} min")

    duracao = pos / FS
    saida = os.path.join(pasta_saida(), SLUG + ".mp3")
    fade_out = max(0.0, duracao - 8.0)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(FS), "-ac", "2",
           "-i", bruto_pcm, "-af", f"afade=t=in:d=5,afade=t=out:st={fade_out:.2f}:d=8",
           "-b:a", "192k", saida]
    print("[CONVERSAO] Gerando MP3 final...")
    r = subprocess.run(cmd)
    shutil.rmtree(CACHE, ignore_errors=True)
    if r.returncode != 0:
        print("[ERRO] Falha na conversao do MP3.")
        sys.exit(1)

    if shutil.which("termux-media-scan"):
        os.system(f'termux-media-scan "{saida}" > /dev/null 2>&1')
    print(f"[SUCESSO] Arquivo salvo em: {saida}")


if __name__ == "__main__":
    main()
'''


def montar_heredoc(titulo, slug, afirmacoes, duracao):
    script = (
        MOLDE_AUDIO
        .replace("@@TITULO@@", titulo)
        .replace("@@SLUG@@", slug)
        .replace("@@DURACAO@@", str(duracao))
        .replace("@@AFIRMACOES@@", json.dumps(afirmacoes, ensure_ascii=False, indent=4))
    )
    return (
        "cat << 'FIM_SUBLIMINAL' > %s.py\n%s\nFIM_SUBLIMINAL\npython3 %s.py"
        % (slug, script.rstrip("\n"), slug)
    )


AJUDA = (
    "Diga o tema e eu monto o script. Temas prontos: foco, disciplina, persuasão, "
    "linguagem corporal, psicologia sombria, energia, Light Yagami. "
    "Também aceito qualquer tema novo com 'sobre ...' (ex: 'subliminal sobre oratória por 90 minutos')."
)


# =====================================================================
# ROTAS
# =====================================================================
@app.route("/chat", methods=["POST"])
def chat():
    dados = request.get_json(silent=True) or {}
    msg = str(dados.get("msg", "")).strip()[:500]
    if not msg:
        return jsonify({"info": AJUDA})

    if bloqueado(msg):
        return jsonify({"info": "Processo negado: esse tema envolve risco à integridade física e não é gerado aqui."})

    norm = normalizar(msg)
    chave = detectar_tema(norm)
    if chave:
        tema = THEMES[chave]
        slug = chave
    else:
        livre = extrair_tema_livre(msg)
        if not livre:
            return jsonify({"info": AJUDA})
        if bloqueado(livre):
            return jsonify({"info": "Processo negado: esse tema envolve risco à integridade física e não é gerado aqui."})
        tema = dados_tema_livre(livre)
        slug = fazer_slug(livre)

    duracao = extrair_duracao(msg)
    afirmacoes = gerar_afirmacoes(tema, 48)
    script = montar_heredoc(tema["titulo"], slug, afirmacoes, duracao)
    info = "Tema: %s | %d afirmações únicas | %d min | saída: %s.mp3" % (
        tema["titulo"], len(afirmacoes), duracao, slug)
    return jsonify({"info": info, "script": script})


@app.route("/health")
def health():
    return jsonify({"status": "ok", "versao": VERSAO})


PAGINA = r'''<!DOCTYPE html>
<html lang="pt-br"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SKYNET MULTIVERSAL v29.0</title>
<style>
body{background:#050505;color:#ddd;font-family:monospace;margin:0;padding:12px}
h1{font-size:15px;color:#ff1744;margin:0 0 8px}
#log{height:70vh;overflow-y:auto;border:1px solid #222;padding:8px}
.msg{margin:6px 0;white-space:pre-wrap;word-break:break-word}
.op{color:#00ff41}.sk{color:#ff1744}
pre{background:#111;border:1px solid #333;padding:8px;overflow-x:auto;font-size:11px;max-height:300px}
button{background:#ff1744;color:#fff;border:0;padding:8px 12px;font-family:monospace;margin:4px 0}
input{width:70%;background:#111;color:#00ff41;border:1px solid #333;padding:8px;font-family:monospace}
</style></head><body>
<h1>SKYNET MULTIVERSAL v29.0 // GERADOR DE SUBLIMINAIS</h1>
<div id="log"></div>
<div style="margin-top:8px"><input id="msg" placeholder="ex: subliminal de foco por 60 minutos" autocomplete="off">
<button onclick="enviar()">ENVIAR</button></div>
<script>
const log=document.getElementById('log');
function add(c,t){const d=document.createElement('div');d.className='msg '+c;d.textContent=t;log.appendChild(d);log.scrollTop=log.scrollHeight;}
async function enviar(){
  const i=document.getElementById('msg');const t=i.value.trim();if(!t)return;i.value='';
  add('op','OPERADOR> '+t);
  try{
    const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:t})});
    const j=await r.json();
    add('sk','SKYNET> '+(j.info||j.erro||''));
    if(j.script){
      const b=document.createElement('button');b.textContent='COPIAR SCRIPT';
      b.onclick=()=>{navigator.clipboard.writeText(j.script);b.textContent='COPIADO';};
      const p=document.createElement('pre');p.textContent=j.script;
      log.appendChild(b);log.appendChild(p);log.scrollTop=log.scrollHeight;
    }
  }catch(e){add('sk','SKYNET> falha de conexão.');}
}
document.getElementById('msg').addEventListener('keydown',e=>{if(e.key==='Enter')enviar();});
</script></body></html>'''


@app.route("/")
def index():
    return Response(PAGINA, mimetype="text/html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5005)))
