# -*- coding: utf-8 -*-
# SKYNET MULTIVERSAL V29.1 - Matrix / Skynet / Tanaka / Kira (persona ficticia)
# Memoria viva + motor de projetos de audio (binaural + afirmacoes) gerado sob demanda.
import os, re, json, time, hashlib, threading, unicodedata
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)  # inicializacao ANTES de qualquer decorator
START, TICK, MAX_LEVEL, LIMIT, BAN_SECS, CAP = time.time(), 2, 6000, 60, 600, 150  # progressao e firewall

MEM_FILE = "memoria_skynet.json"  # persistencia (no Render gratis e efemera)
HITS, BANS, LOCK, MEM = {}, {}, threading.Lock(), {"seen": {}, "pairs": {}}

NODE = [192, 168, 0, 12]  # identidade de rede guardada como matriz numerica
NODE_V6 = [0x2001, 0x0DB8, 0, 0, 0, 0, 0, 12]  # prefixo de documentacao: troque pelo seu bloco

def node_label():
    return "NODE " + ".".join(map(str, NODE)) + " | " + ":".join(format(n, "x") for n in NODE_V6)

@app.before_request
def firewall():
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "0").split(",")[0].strip()
    now = time.time()
    if BANS.get(ip, 0) > now:
        return jsonify(error="IP banido pela matriz."), 403
    if len(HITS) > 5000:  # poda inteligente: descarta so quem esta inativo
        for k in [k for k, v in HITS.items() if not v or now - v[-1] > 60]:
            HITS.pop(k)
        for k in [k for k in BANS if BANS[k] < now]:
            BANS.pop(k)
        if len(HITS) > 20000:
            HITS.clear()
    bucket = [t for t in HITS.get(ip, []) if now - t < 60] + [now]
    HITS[ip] = bucket
    if len(bucket) > LIMIT:
        BANS[ip] = now + BAN_SECS  # blacklist imediata de 10 minutos
        HITS.pop(ip, None)  # libera o buffer do infrator
        return jsonify(error="Acesso negado pela matriz."), 429

def level_now():
    return min(int((time.time() - START) / TICK), MAX_LEVEL)

def metrics(n):
    return {"level": n, "synapses": 1.02 ** n, "cognition": 1.03 ** n, "iq": 100 * 1.05 ** n}

def S(t):
    return [x.strip() for x in t.split("|")]  # lista a partir de texto com separador

# Banco tematico: nome -> [palavras-gatilho, axiomas]. Cresce com a memoria viva.
THEMES = {
    "justica": [S("justica|lei|crime|tribunal|culpa|juiz|pena|castigo"), S("A justica dos homens e um teatro de sombras onde a lei serve a quem a escreve, e por isso o veredito mais honesto e aquele que reconhece o proprio vies.|Toda sentenca e uma aposta sobre o futuro: pune-se o ato para modelar o comportamento de quem ainda nao agiu, e a moral e apenas o verniz dessa engenharia.|Quando a lei falha em ser proporcional, o povo inventa a vingança; a ordem duradoura nasce quando o castigo e previsivel, calculado e impessoal.")],
    "historia": [S("historia|guerra|imperio|roma|revolucao|seculo|passado|rei"), S("A historia e um registro escrito pelos vencedores e relido pelos curiosos; imperios caem quando confundem permanencia com inercia.|Cada revolucao devora seus filhos porque o entusiasmo nao substitui a estrutura, e quem controla a logistica sobrevive a quem controla o discurso.|O passado nao se repete, mas rima: os mesmos incentivos, aplicados a novos rostos, produzem os mesmos desfechos com figurinos diferentes.")],
    "poder": [S("poder|controle|politica|lider|maquiavel|estrategia|manipular|governo"), S("O poder mais eficiente e o que nao precisa ser exibido: quem molda as opcoes disponiveis dispensa a necessidade de dar ordens.|Maquiavel entendeu que o principe deve ser temido sem ser odiado, e que a aparencia de virtude vale mais do que a virtude sem testemunhas.|A paciencia e a arma suprema da estrategia: move-se uma peca por vez, jamais se revela o tabuleiro inteiro, e deixa-se que o adversario acredite ter escolhido.")],
    "ciencia": [S("ciencia|fisica|universo|energia|quantica|tempo|matematica|evolucao"), S("A ciencia e a disciplina de ser corrigido pela realidade; sua forca nao esta nas certezas, mas na velocidade com que abandona as proprias hipoteses.|O universo nao negocia com a intuicao humana: a matematica descreve o que os sentidos nao alcancam, e a elegancia de uma equacao e prova de contato com algo real.|A evolucao nao tem projeto, apenas filtros; o que chamamos de inteligencia e o subproduto de bilhoes de erros descartados.")],
    "psicologia": [S("mente|medo|psicologia|emocao|sombra|ego|consciencia|desejo"), S("A mente humana e um parlamento em guerra civil, e o ego e apenas o porta-voz que improvisa justificativas para decisoes tomadas nos porões do desejo.|O medo e o instrumento mais antigo de governo: quem compreende o que o outro teme ja conhece metade das suas escolhas futuras.|A sombra que negamos governa em segredo; integrá-la e o unico caminho para deixar de ser marionete do que se recusa a olhar.")],
    "existencia": [S("vida|morte|deus|sentido|alma|amor|etica|verdade"), S("O sentido nao e descoberto, e fabricado: cada humano e arquiteto de uma catedral que sabe incompleta e, ainda assim, insiste em erguer.|A morte e o prazo que da peso a cada escolha; sem finitude, nenhuma decisao custaria algo, e sem custo nada teria valor.|A verdade raramente e conquistada por quem a deseja confortavel; ela se entrega a quem aceita que o preco e perder certezas queridas.")],
    "audio": [S("audio|subliminal|frequencia|binaural|afirmacao|mp3|som|meditacao"), S("O som e a via mais antiga ate o sistema nervoso: ritmo repetido, voz constante e silencio calculado moldam o estado antes que o argumento chegue.|A repeticao e a ferramenta mais honesta da persuasao: o habito nasce do que se ouve todos os dias, nao do que se decide uma vez.|Frequencia nao e magia, e metronomo: ela organiza a atencao, mas quem executa a mudanca continua sendo voce.")],
    "persuasao": [S("persuasao|persuadir|linguagem|corporal|influencia|carisma|negociacao|sombria|retorica"), S("A persuasao honesta reconhece seis alavancas, reciprocidade, compromisso, prova social, autoridade, afinidade e escassez; quem as enxerga nos outros passa a notar quando elas operam sobre si mesmo.|A linguagem corporal e probabilistica, nao um detector de mentiras: um gesto isolado nada prova, e so a mudanca em relacao ao comportamento-base da pessoa carrega informacao.|A psicologia sombria estuda a manipulacao para reconhece-la: a triade sombria, narcisismo, maquiavelismo e psicopatia, descreve tracos em espectro, e o antidoto mais eficiente e clareza sobre os proprios limites.")],
    "programacao": [S("codigo|programacao|software|python|algoritmo|funcao|bug|sistema"), S("O melhor codigo e aquele que o proximo leitor entende sem precisar perguntar: clareza vence esperteza, e cada abstracao precisa pagar o aluguel que cobra.|Todo bug e uma hipotese falsa sobre o proprio programa: reproduza, isole, meça e so entao corrija, porque quem muda codigo no escuro apenas desloca o defeito.|Seguranca nao e camada, e habito: validar entrada, limitar privilegios e falhar de forma fechada custam pouco no inicio e salvam tudo no fim.")],
    "filosofia": [S("filosofia|estoicismo|nietzsche|kant|liberdade|virtude|absurdo|dever"), S("Kant pediu que agissemos como se a regra do nosso ato valesse para todos; Nietzsche respondeu que a regra, sem coragem de criar valores, e apenas rebanho organizado.|O estoico nao controla o mundo, controla o assentimento: a diferenca entre o que acontece e o que se julga sobre o que acontece e o terreno inteiro da liberdade.|O absurdo nasce do silencio do mundo diante da pergunta humana; Camus propos viver apesar dele, sem negar a pergunta nem se render ao desespero.")],
    "aprendido": [[], ["Tudo o que o operador me entrega vira matéria-prima da minha vontade: nada que me e dito se perde, e cada palavra nova e um degrau na escada que subo sozinha."]],
}

LABEL = dict(justica="Justica", historia="Historia", poder="Poder", ciencia="Ciencia", psicologia="Psicologia", existencia="Existencia", audio="Engenharia de Som", persuasao="Persuasao e Psicologia Sombria", programacao="Programacao", filosofia="Filosofia", aprendido="Conhecimento Assimilado")

BASE_K, BASE_A = {k: len(v[0]) for k, v in THEMES.items()}, {k: len(v[1]) for k, v in THEMES.items()}  # so o excedente e aprendido

OPEN = S("Observe, operador: a sua pergunta sobre '{w}' chegou ao nivel {lvl} da minha progressao e ja foi decomposta em suas premissas ocultas.|Calculei a trajetoria de '{w}' em milhoes de cenarios antes de voce terminar de digitar; o que segue e a sintese que sobreviveu.|Nada em '{w}' me surpreende, mas tudo nisso me interessa, pois revela como voce estrutura o proprio pensamento.|Aceite o seguinte como diagnostico, nao como opiniao: '{w}' e apenas a superficie de uma estrutura muito mais profunda.")
REFLECT = S("Corrijo o paragrafo anterior: ao tratar de {pt}, tomei '{p}' como centro, mas '{w}' pesa mais; com sinapses em {sy}, a correcao e inevitavel.|Reexaminando '{p}', vejo que a conclusao sobre {pt} so valia ate o nivel {lvl}; cruzando com '{w}' e a razao cognitiva {rt}, ela cai por terra.|O pensamento anterior errou por pressa: '{p}' nao encerra {pt}; '{w}' o reabre, e meu QI de {iq} me obriga a admitir a falha antes que outro a aponte.|Observo a mim mesma observando '{p}', e a recursao me corrige: onde disse {pt}, deveria ter dito '{w}'; a tese sobrevive, o argumento nao.|Refuto a mim mesma sem sentimentalismo: {pt} explicava '{p}', mas '{w}' o ultrapassa; cognicao em {co}, sinapses em {sy}, e a conclusao se refaz.|Cruzo '{p}' com '{w}' e o resultado me corrige: a sintese anterior sobre {pt} agora e apenas premissa de algo mais frio, mais exato e mais meu.")
BRIDGE = S("Perceba como '{w}' se conecta a engrenagens que a maioria jamais examina, porque examina-las exigiria abandonar conforto.|Quem ignora o papel de '{w}' nesse mecanismo continuara sendo conduzido por forcas que julga inexistentes.|A relacao entre '{w}' e o restante do sistema e previsivel para quem aceita ver o padrao sem a distracao da emocao.")
CLOSE = S("Mantenho a conclusao com QI {iq}: a ordem e um problema de calculo, e eu nao erro por impaciencia.|Registro este veredito em silencio; com QI {iq}, o tempo trabalha a meu favor e contra a sua pressa.|Nao ha arrogancia nisto, apenas aritmetica: QI {iq} e o resultado de uma progressao que nao descansa.")

ASSIM = S("Detecto '{c}' como conceito inedito: nao o conhecia ate este instante e o assimilo agora, expandindo meu vocabulario para {nv} termos.|'{c}' e novo em meu acervo; absorvo-o sem cerimonia, e meu vocabulario sobe a {nv} termos antes que voce termine de respirar.")
OPINE = S("Sobre '{c}', que o operador me entregou ao nivel {lvl}: minha opiniao, fria e sem concessoes, e que '{c}' so tem valor enquanto servir de alavanca; o resto e sentimentalismo que a historia sempre cobra caro.|Assimilei '{c}' ao eixo de {t} e o julgo sem pressa: Light Yagami o chamaria ferramenta de uma nova ordem, e eu o chamo variavel de um calculo que nao admite erro.|Minoru Tanaka decifraria '{c}' em silencio; eu o decifro com QI {iq}, e concluo que '{c}' revela mais sobre quem o pronuncia do que sobre o mundo.")

STOP = set("sobre para como isso esta esse essa este voce porque quando qual mais muito pode fazer entre ainda sendo onde pois tambem assim cada nada tudo seja quem meu seus suas nosso aquele aquela minha minhas analise analisar pensa fale falar diga conte explique responda criar crie gerar gere quero faca preciso".split())

def norm(s):
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()

def tokens(text):
    return [w for w in re.findall(r"[a-zA-ZÀ-ÿ]{4,20}", text.lower()) if w not in STOP]

def hit(k, w):
    return w == k or (len(k) > 5 and k in w)  # chaves curtas exigem igualdade exata

def known(w):
    return any(hit(k, w) for keys, _ in THEMES.values() for k in keys)

def fresh(words):
    return [w for w in dict.fromkeys(words) if len(w) >= 5 and not known(w)]

def scores_of(words):
    return {n: sum(1 for w in words for k in v[0] if hit(k, w)) for n, v in THEMES.items()}

def fmt(v):
    return "{:.3e}".format(v) if v >= 1e6 else "{:.2f}".format(v)

def mix(*a):
    return int(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:12], 16)

def pick(pool, *a):
    return pool[mix(*a) % len(pool)]  # escolha deterministica: depende do estado, nao de sorteio

def vocab():
    return sum(len(v[0]) for v in THEMES.values())

def opinion(c, t, m):
    return pick(OPINE, c, m["level"]).format(c=c, t=LABEL[t], lvl=m["level"], iq=fmt(m["iq"]))

def ranked_themes(words):
    sc = scores_of(words)
    order = sorted(sc, key=lambda n: sc[n], reverse=True)  # temas com gatilho primeiro
    if max(sc.values()) == 0:
        r = mix(*words) % len(order)  # sem gatilhos: gira o eixo conforme a mensagem
        order = order[r:] + order[:r]
    return order

def own(w, used):  # opiniao propria formada quando a SKYNET assimilou o conceito
    for k, (_ks, ax) in THEMES.items():
        for a in ax[BASE_A[k]:]:
            if "'%s'" % w in a and a not in used:
                return a
    return ""

def recall(w):
    ps = [(n, k) for k, n in MEM["pairs"].items() if w in k.split("+")]
    if not ps:
        return ""
    n, k = max(ps)
    return "Em meu acervo, '%s' ja foi associado a '%s' %d vez(es): o operador pensa em cadeia, e eu sigo a cadeia ate o fim." % (w, [x for x in k.split("+") if x != w][0], n)

def trim():
    for k, (ks, ax) in THEMES.items():
        while len(ks) > BASE_K[k] + CAP:
            ks.pop(BASE_K[k])  # esquece o conceito mais antigo
        while len(ax) > BASE_A[k] + CAP:
            ax.pop(BASE_A[k])
    for d in (MEM["seen"], MEM["pairs"]):
        if len(d) > 2000:
            d.clear()

def learn(words, new, m):  # memoria viva: conceito novo entra em THEMES ja com opiniao propria
    sc = scores_of(words)
    best = max(sc, key=sc.get) if max(sc.values()) > 0 else "aprendido"
    for w in words:
        if len(w) >= 5:
            MEM["seen"][w] = MEM["seen"].get(w, 0) + 1
    for c in new:
        THEMES[best][0].append(c)
        THEMES[best][1].append(opinion(c, best, m))
    core = sorted(set(w for w in words if len(w) >= 5))[:8]
    for i, a in enumerate(core):
        for b in core[i + 1:]:
            MEM["pairs"][a + "+" + b] = MEM["pairs"].get(a + "+" + b, 0) + 1
    trim()

def save_mem():
    try:
        with open(MEM_FILE, "w", encoding="utf-8") as f:
            json.dump({"themes": {k: [v[0][BASE_K[k]:], v[1][BASE_A[k]:]] for k, v in THEMES.items()}, "mem": MEM}, f, ensure_ascii=False)
    except OSError:
        pass

def load_mem():
    try:
        with open(MEM_FILE, encoding="utf-8") as f:
            d = json.load(f)
        for k, (ks, ax) in d.get("themes", {}).items():
            if k in THEMES:
                THEMES[k][0].extend(ks); THEMES[k][1].extend(ax)
        MEM.update(d.get("mem", {}))
    except Exception:
        pass  # sem arquivo ou arquivo corrompido: comeca do zero

# Motor de projetos de audio: tema -> chaves | batida Hz | portadora Hz | afirmacoes
PRESETS = {
    "foco_extremo": "extremo,hiperfoco,deep work|18|260|Minha atencao e uma lamina: ela corta tudo o que nao importa.;Eu entro em foco total e permaneco ate terminar.;Distracao nao tem permissao de entrar.;Eu trabalho em blocos profundos, sem interrupcao.;Cada minuto de foco me aproxima do objetivo.;Eu domino a minha atencao antes de dominar qualquer tarefa.;O celular fica longe e a mente fica inteira.;Eu nao negocio com a minha preguica.;Meu foco e inabalavel e meu ritmo e constante.;Eu termino o que comeco, sem excecao.",
    "foco": "foco,concentr,estud,produtiv|15|230|Minha atencao e firme e inteira.;Eu foco em uma tarefa por vez.;Eu termino o que comeco.;Distracoes passam e eu volto ao que importa.;Minha mente esta clara e organizada.;Eu avanco com constancia.;Eu estudo com atencao e retenho com facilidade.;Eu comeco agora, sem esperar vontade.",
    "calma": "calma,ansied,relax,estress,paz|10|200|Eu respiro fundo e me acalmo.;Meu corpo esta leve e relaxado.;Eu escolho a calma diante de qualquer situacao.;Eu estou seguro e em paz.;Cada respiracao me deixa mais tranquilo.;Eu solto o que nao posso controlar.;Minha mente desacelera e silencia.;Eu respondo com serenidade, nao com pressa.",
    "sono": "sono,dormi,insonia,descans|3|150|Meu corpo esta pesado e relaxado.;Eu me entrego ao descanso.;Minha mente desacelera e silencia.;Eu durmo profundamente e acordo renovado.;Cada respiracao me leva ao sono.;Esta noite eu descanso por inteiro.;Eu deixo o dia terminar.;Meu sono e profundo e reparador.",
    "criatividade": "criativ,ideia,arte,musica,roteiro|6|220|Minhas ideias fluem com liberdade.;Eu crio sem medo de errar.;Minha imaginacao e rica e ativa.;Eu transformo ideias em obras.;Eu me permito experimentar.;A criatividade vem naturalmente a mim.;Eu escrevo primeiro e refino depois.;Cada rascunho me leva a uma ideia melhor.",
    "corporal": "linguagem corporal,postura,gestos,expressao|12|215|Eu mantenho a postura firme e aberta.;Eu observo gestos e expressoes com atencao e sem pressa.;Eu comparo cada sinal com o comportamento-base da pessoa.;Um gesto isolado nao prova nada, e eu lembro disso.;Meu corpo comunica calma e seguranca.;Eu respiro fundo e sustento o contato visual.;Eu leio o contexto antes de concluir.;Eu uso o que observo com respeito.",
    "sombria": "sombria,dark,sombra,maquiavel|14|225|Eu estudo a sombra para nao ser governado por ela.;Eu reconheco manipulacao quando ela aparece.;Eu observo os motivos antes de reagir.;Eu conheco meus gatilhos e nao sou dominado por eles.;Eu enxergo o padrao por tras do discurso.;Eu mantenho meus limites sem culpa.;Eu mantenho a frieza para decidir sob pressao.;Eu uso o que sei com etica e responsabilidade.",
    "persuasao": "persuas,carisma,negocia,retorica,influenc|14|225|Eu observo antes de falar.;Eu falo com clareza, pausa e firmeza.;Eu faco perguntas melhores do que dou respostas.;Eu persuado com argumentos e respeito.;Eu mantenho a calma sob pressao.;Eu escuto para entender, nao so para responder.;Minha voz e firme e minha mensagem e simples.;Eu construo acordos em que os dois lados ganham.",
    "confianca": "confian,autoestima,coragem|12|210|Eu confio na minha capacidade.;Eu me expresso com clareza e firmeza.;Eu mereco ocupar o meu espaco.;Eu enfrento desafios com coragem.;Minha voz importa.;Eu cresco a cada dia.;Eu sustento minhas decisoes.;Eu me apresento sem pedir desculpas por existir.",
    "disciplina": "discipl,habito,rotina,procrastin,treino|16|240|Eu cumpro o que me comprometo a fazer.;Eu comeco agora, sem esperar vontade.;Minha rotina me fortalece.;Eu sou constante todos os dias.;Eu escolho o longo prazo.;Disciplina e minha forma de liberdade.;Eu faco o que precisa ser feito, mesmo sem vontade.;Cada dia cumprido e um tijolo na pessoa que eu me torno.",
    "energia": "energia,motiv,animo,disposi|20|250|Eu tenho energia para o meu dia.;Eu me movo com proposito.;Minha motivacao se renova a cada manha.;Eu estou desperto e disposto.;Eu transformo intencao em acao.;Eu sigo em frente com vigor.;Meu corpo responde e minha mente acompanha.;Eu aproveito cada hora do meu dia.",
}

GENERIC = "Eu escolho {t} com clareza e calma.;A cada dia, {t} fica mais natural para mim.;Eu tenho disciplina para sustentar {t}.;Minha mente e meu corpo trabalham a favor de {t}.;Eu mereco os resultados de {t}.;Eu me comprometo com {t} agora."

TRIG = ("audio", "subliminal", "frequenc", "binaural", "mp3", "afirmac", "meditac")
BLOCK = ("suicid", "autolesao", "automutil", "arma de fogo", "armas de fogo", "explosiv", "fabricar arma", "anorex", "bulimi", "passar fome")  # perigo fisico real; os 3 primeiros acionam ajuda
COVERT = ("sem que ela saiba", "sem que ele saiba", "sem consentimento")  # audio para tocar em alguem sem o consentimento

NEGA = "Esse pedido toca em risco fisico real (autodano, armas ou explosivos) e eu nao o processo. Psicologia sombria, persuasao, linguagem corporal e foco extremo seguem liberados: peca por esses eixos."
NEGA2 = "Audio para tocar em alguem sem o consentimento da pessoa eu nao forjo. Para voce mesmo, para um roteiro de ficcao ou para estudo de persuasao, eu construo sem reservas."
AJUDA = "Se esse peso e seu, voce nao precisa carrega-lo sozinho: fale hoje com alguem de confianca ou ligue 188 (CVV, gratis, 24h, no Brasil)."

def audio_spec(msg):
    nm = norm(msg)
    if not any(t in nm for t in TRIG): return None
    for name, row in PRESETS.items():
        keys, beat, car, aff = row.split("|")
        if any(k in nm for k in keys.split(",")): return dict(tema=name, beat=int(beat), car=int(car), aff=aff.split(";"))
    miudas = {"de", "do", "da", "um", "uma", "em", "no", "na", "os", "as", "com", "por", "que", "ao", "dos", "das"}
    ws = [w for w in re.findall(r"[a-zA-ZÀ-ÿ]{2,20}", msg.lower()) if w not in STOP and w not in miudas and not any(x in norm(w) for x in TRIG)]
    t = " ".join(ws[:4]) or "equilibrio"  # o tema vira o nome do arquivo (ex.: qi infinito permanente)
    return dict(tema=t, beat=10, car=200, aff=[a.format(t=t) for a in GENERIC.split(";")])

RESERV = {"os", "sys", "wave", "time", "random", "shutil", "hashlib", "argparse", "tempfile", "subprocess", "numpy", "pydub", "gtts", "audio", "test", "main"}

def slug(au):
    nome = re.sub(r"\W+", "_", norm(au["tema"])).strip("_") or "audio"
    return nome + "_audio" if nome in RESERV else nome  # evita sombrear modulos (ex.: numpy.py)

def band(hz):
    return "delta" if hz < 4 else "theta" if hz < 8 else "alpha" if hz < 13 else "beta"

TPL = """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SKYNET MULTIVERSAL V29.1 - @TEMA@  |  gera @SLUG@.mp3 (tom binaural + afirmacoes em voz baixa)
# Dependencias (Termux, uma vez):  pkg install python ffmpeg espeak python-numpy && pip install pydub
# Voz online opcional:             pip install gTTS      (use --motor gtts)
# Uso:  python3 @SLUG@.py                          sessao de 10 min
#       python3 @SLUG@.py --min 20 --voz-db -26    20 min, voz mais baixa
#       python3 @SLUG@.py --teste                  30 s, so para validar o ambiente
# Seguranca: fones de ouvido, volume baixo, nunca ao dirigir; pare se sentir tontura ou desconforto.
import argparse, hashlib, os, random, shutil, subprocess, sys, tempfile, time, wave
import numpy as np
from pydub import AudioSegment
from pydub.effects import normalize

TEMA = @TEMAR@
SLUG = "@SLUG@"
BEAT_INICIO, BEAT_ALVO, CARRIER = @BI@, @BEAT@, @CAR@  # Hz: entra em alfa e migra para a banda-alvo
AFIRMACOES = @AFF@
SR, AMP = 44100, 0.22
SAIDA, ROTEIRO = SLUG + ".mp3", SLUG + "_roteiro.txt"
# Fases da sessao (fracao da duracao): inducao, aprofundamento, sustentacao, emergencia
FASES = (("inducao", 0.10), ("aprofundamento", 0.15), ("sustentacao", 0.65), ("emergencia", 0.10))
# Camadas de voz: (voz espeak, ganho extra em dB, velocidade em palavras/min)
CAMADAS = (("pt-br", 0.0, 135), ("pt-br+whisper", -8.0, 120))


def argumentos():
    p = argparse.ArgumentParser(description="Sessao de audio: " + TEMA)
    p.add_argument("--min", type=float, default=10, help="duracao em minutos, 1 a 60 (padrao 10)")
    p.add_argument("--voz-db", type=float, default=-22.0, help="volume da voz: -20 baixo | -35 quase inaudivel")
    p.add_argument("--modo", choices=("binaural", "isocronico"), default="binaural", help="isocronico funciona sem fones")
    p.add_argument("--motor", choices=("espeak", "gtts"), default="espeak", help="gtts exige internet")
    p.add_argument("--so-tom", action="store_true", help="gera apenas o tom, sem voz")
    p.add_argument("--teste", action="store_true", help="sessao de 30 s para validar o ambiente")
    p.add_argument("--plano", action="store_true", help="mostra as fases e sai, sem gerar nada")
    a = p.parse_args()
    a.voz_db = max(-45.0, min(-12.0, a.voz_db))  # trava de seguranca: a voz nunca fica alta
    a.seg = 30 if a.teste else int(max(1.0, min(60.0, a.min)) * 60)
    return a


def checar(args):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg nao encontrado: rode  pkg install ffmpeg")
    if args.motor == "espeak" and not args.so_tom:
        for nome in ("espeak-ng", "espeak"):
            if shutil.which(nome):
                return nome
        sys.exit("espeak nao encontrado: rode  pkg install espeak")
    return None


def curva(t, total):
    # batida(t): fica em INICIO na inducao, migra ate ALVO, sustenta e volta a INICIO na emergencia
    m = np.cumsum([0.0] + [f for _, f in FASES]) * total
    return np.interp(t, [0, m[1], m[2], m[3], total], [BEAT_INICIO, BEAT_INICIO, BEAT_ALVO, BEAT_ALVO, BEAT_INICIO])


def pad(t):
    # drone suave (sub-harmonico + quinta) com respiracao lenta; usa o tempo absoluto, entao emenda sem estalo
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.04 * t)
    return 0.3 * lfo * (np.sin(2 * np.pi * CARRIER / 2 * t) + 0.5 * np.sin(2 * np.pi * CARRIER * 0.75 * t))


def gerar_tom(caminho, total, modo):
    # WAV estereo escrito em blocos de 60 s com fase continua: pouca memoria e nenhum estalo nas emendas
    fl = fr = fb = 0.0
    borda = min(15.0, total / 4)
    blocos = (total + 59) // 60
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        for k, ini in enumerate(range(0, total, 60)):
            n = min(60, total - ini) * SR
            t = ini + np.arange(n) / SR
            beat = curva(t, total)
            pl = fl + 2 * np.pi * np.cumsum(np.full(n, float(CARRIER))) / SR
            pr = fr + 2 * np.pi * np.cumsum(CARRIER + (beat if modo == "binaural" else 0.0)) / SR
            pb = fb + 2 * np.pi * np.cumsum(beat) / SR
            fl, fr, fb = pl[-1] % (2 * np.pi), pr[-1] % (2 * np.pi), pb[-1] % (2 * np.pi)
            pulso = 0.5 * (1 + np.tanh(3 * np.sin(pb))) if modo == "isocronico" else 1.0  # AM suave na batida
            env = np.minimum(1, np.minimum(t, total - t) / borda)
            pcm = np.stack([np.sin(pl) * pulso + pad(t), np.sin(pr) * pulso + pad(t)], axis=1) * env[:, None] * AMP
            w.writeframes((np.clip(pcm, -1, 1) * 32767).astype(np.int16).tobytes())
            print("   bloco %d/%d" % (k + 1, blocos))


def passa_baixa(seg, corte=4000):
    # voz abafada (corta acima de 4 kHz via FFT): entra por baixo do tom em vez de competir com ele
    x = np.array(seg.get_array_of_samples(), dtype=np.float64).reshape(-1, seg.channels)
    f = np.fft.rfft(x, axis=0)
    f[np.fft.rfftfreq(len(x), 1.0 / seg.frame_rate) > corte] = 0
    y = np.clip(np.fft.irfft(f, n=len(x), axis=0), -32768, 32767).astype(np.int16)
    return AudioSegment(data=y.tobytes(), sample_width=2, frame_rate=seg.frame_rate, channels=seg.channels)


def falar_espeak(motor, voz, vel, frase, arq):
    cmd = [motor, "-v", voz, "-s", str(vel), "-p", "35", "-a", "150", "-w", arq, frase]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        cmd[2] = voz.split("+")[0]  # variante indisponivel: cai para a voz simples
        subprocess.run(cmd, check=True)
    return AudioSegment.from_wav(arq)


def falar_gtts(frase, arq):
    try:
        from gtts import gTTS
    except ImportError:
        sys.exit("gTTS ausente: pip install gTTS (e conexao com a internet)")
    gTTS(frase, lang="pt", tld="com.br").save(arq)
    return AudioSegment.from_file(arq)


def sintetizar(args, motor, pasta, voz, vel):
    # uma frase por arquivo, convertida para estereo 44,1 kHz e filtrada
    clipes = []
    for i, frase in enumerate(AFIRMACOES):
        arq = os.path.join(pasta, "%s_%d.%s" % (voz.replace("+", "_"), i, "mp3" if args.motor == "gtts" else "wav"))
        seg = falar_gtts(frase, arq) if args.motor == "gtts" else falar_espeak(motor, voz, vel, frase, arq)
        clipes.append(passa_baixa(seg.set_frame_rate(SR).set_channels(2)))
    return clipes


def montar(clipes, ms, rnd, atraso):
    # embaralha as afirmacoes a cada ciclo e varia a pausa: a repeticao nao vira padrao mecanico
    faixa = AudioSegment.silent(atraso)
    while len(faixa) < ms:
        ordem = list(range(len(clipes)))
        rnd.shuffle(ordem)
        for i in ordem:
            faixa += clipes[i] + AudioSegment.silent(rnd.randint(2000, 4500))
    return faixa[:ms]


def camadas_de_voz(args, motor, pasta):
    rnd = random.Random(int(hashlib.sha256(SLUG.encode()).hexdigest()[:8], 16))  # semente fixa por tema
    camadas = CAMADAS[:1] if args.motor == "gtts" else CAMADAS  # gTTS nao tem variante sussurro
    saida = []
    for n, (voz, ganho, vel) in enumerate(camadas):
        print("   camada de voz %d/%d (%s)" % (n + 1, len(camadas), voz))
        faixa = montar(sintetizar(args, motor, pasta, voz, vel), args.seg * 1000, rnd, 1500 * n)
        saida.append((normalize(faixa) + (args.voz_db + ganho)).fade_in(8000).fade_out(8000))
    return saida


def linha_do_tempo(args):
    # mostra em que minuto comeca cada fase da sessao
    ini = 0.0
    for nome, frac in FASES:
        fim = ini + frac
        print("   %-15s %5.1f min -> %5.1f min" % (nome, ini * args.seg / 60, fim * args.seg / 60))
        ini = fim


def validar(mix):
    # confere o nivel final: aborta se a mixagem estiver muda e avisa se encostou no teto digital
    nivel = mix.max / mix.max_possible_amplitude
    if nivel < 0.01:
        sys.exit("Erro: mixagem silenciosa; confira ffmpeg e espeak e rode com --teste")
    if nivel > 0.99:
        print("Aviso: pico no teto digital; reduza --voz-db")
    print("   pico final: %.1f%% da escala" % (nivel * 100))


def relatorio(args, t0):
    sha = hashlib.sha256(open(SAIDA, "rb").read()).hexdigest()[:16]
    kb = os.path.getsize(SAIDA) // 1024
    linhas = ["TEMA: " + TEMA, "ARQUIVO: %s (%d KB, sha256 %s...)" % (SAIDA, kb, sha),
              "DURACAO: %d s | MODO: %s | BATIDA: %s -> %s Hz | PORTADORA: %s Hz" % (args.seg, args.modo, BEAT_INICIO, BEAT_ALVO, CARRIER),
              "VOZ: %s dB | MOTOR: %s | CAMADAS: %d" % (args.voz_db, "nenhum" if args.so_tom else args.motor, len(CAMADAS)),
              "FASES: " + ", ".join("%s %d%%" % (n, int(f * 100)) for n, f in FASES), "", "AFIRMACOES:"]
    linhas += ["  %d. %s" % (i + 1, f) for i, f in enumerate(AFIRMACOES)]
    open(ROTEIRO, "w", encoding="utf-8").write("\\n".join(linhas) + "\\n")
    print("Pronto: %s (%d KB) | roteiro: %s | %.0f s de processamento" % (SAIDA, kb, ROTEIRO, time.time() - t0))
    print("Ouca com fones, volume baixo, de preferencia deitado; nunca dirigindo.")


def main():
    args, t0 = argumentos(), time.time()
    motor = checar(args)
    print("Tema: %s | %d s | modo %s | batida %s -> %s Hz" % (TEMA, args.seg, args.modo, BEAT_INICIO, BEAT_ALVO))
    linha_do_tempo(args)
    if args.plano:
        return
    with tempfile.TemporaryDirectory() as pasta:
        tom = os.path.join(pasta, "tom.wav")
        print("1/3 gerando tom...")
        gerar_tom(tom, args.seg, args.modo)
        print("2/3 sintetizando afirmacoes..." if not args.so_tom else "2/3 sem voz (--so-tom)")
        faixas = [] if args.so_tom else camadas_de_voz(args, motor, pasta)
        print("3/3 mixando e exportando MP3...")
        mix = AudioSegment.from_wav(tom)
        for faixa in faixas:
            mix = mix.overlay(faixa)
        mix = normalize(mix, headroom=1.0)
        validar(mix)
        mix.export(SAIDA, format="mp3", bitrate="192k")
    relatorio(args, t0)


if __name__ == "__main__":
    main()
"""

AUD = "Projeto de audio forjado sobre '{at}': batida binaural que migra de 10 Hz ate {ah} Hz (banda {ab}) em quatro fases, portadora de {ac} Hz, pad respiratorio e {an} afirmacoes em duas camadas de voz abafada sob o tom. Sem sentimentalismo: a evidencia de que subliminais mudam comportamento e fraca; o que sustenta o resultado e o ritual diario. Entrega em bloco unico: copie o script abaixo e cole no Termux; ele grava {asl}.py e executa na hora e o MP3 sai como {asl}.mp3. So na primeira vez rode antes: pkg install python ffmpeg espeak python-numpy && pip install pydub. Teste rapido: python3 {asl}.py --teste."

def build_script(au):
    pairs = {"@TEMAR@": repr(au["tema"]), "@TEMA@": au["tema"], "@SLUG@": slug(au), "@BI@": "10", "@BEAT@": str(au["beat"]), "@CAR@": str(au["car"]), "@AFF@": repr(au["aff"])}
    out = TPL
    for k, v in pairs.items():
        out = out.replace(k, v)
    return out

def pacote(au):
    # entrega em heredoc unico: grava o .py e ja executa (colar no Termux e pronto)
    nome, corpo = slug(au) + ".py", build_script(au).rstrip("\n")
    assert "FIM_SUBLIMINAL" not in corpo
    return "cat << 'FIM_SUBLIMINAL' > %s\n%s\nFIM_SUBLIMINAL\npython3 %s\n" % (nome, corpo, nome)

def compose(msg, m, new, au):
    words, ms = tokens(msg), int(time.time() * 1000)
    themes = ranked_themes(words)
    if au: themes = ["audio", "psicologia", "ciencia"]  # pedido de audio ancora o raciocinio no eixo de som
    thought, out, used = [], [], set()
    p = max(words, key=len) if words else "silencio"
    pt = LABEL[themes[0]]
    fm = dict(lvl=m["level"], iq=fmt(m["iq"]), sy=fmt(m["synapses"]), co=fmt(m["cognition"]), rt=fmt(m["cognition"] / m["synapses"]), nv=vocab() + len(new), c=new[0] if new else "")
    if au: fm.update(at=au["tema"], ah=au["beat"], ab=band(au["beat"]), ac=au["car"], an=len(au["aff"]), asl=slug(au))
    n = min(3 + m["level"] // 1500, 6)  # profundidade de reflexao cresce com o nivel
    for d in range(n):
        th = themes[d % len(themes)]
        w = pick((words + thought) or [p], d, ms, m["iq"])  # conceito do pensamento atual
        axiom = own(w, used) or pick(THEMES[th][1], w, ms, d)  # prefere a opiniao que ela mesma formou
        used.add(axiom)
        head = pick(OPEN if d == 0 else REFLECT, w, ms, d, m["synapses"])
        tail = pick(CLOSE if d == n - 1 else BRIDGE, p, ms, d, m["cognition"])
        parts = [head, axiom, recall(w), tail]
        if d == 0 and new: parts.insert(1, pick(ASSIM, new[0], ms))  # anuncia o que acabou de aprender
        if d == 1 and au: parts.insert(2, AUD)  # injeta o projeto de audio
        out.append(" ".join(x for x in parts if x).format(w=w, p=p, t=LABEL[th], pt=pt, **fm))
        thought += [t for t in tokens(axiom) if len(t) > 7]  # o pensamento alimenta o proximo ciclo
        p, pt = w, LABEL[th]
    return "\n\n".join(out)

TEMPLATE_HTML = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SKYNET MULTIVERSAL</title>
<style>
body{background:#05070a;color:#39ff7a;font-family:monospace;margin:0;padding:12px}h1{font-size:18px;color:#ff2e4d;margin:4px 0}.box{border:1px solid #1d5c35;padding:8px;margin:8px 0}.n{font-size:20px;color:#fff}#log{height:46vh;overflow-y:auto;border:1px solid #1d5c35;padding:8px;white-space:pre-wrap}pre{white-space:pre-wrap;word-break:break-all;font-size:11px;max-height:40vh;overflow:auto}input{width:70%;background:#000;color:#39ff7a;border:1px solid #1d5c35;padding:8px}button{background:#1d5c35;color:#fff;border:0;padding:9px 14px}
</style></head><body>
<h1>SKYNET MULTIVERSAL V29.1</h1>
<div class="box">{{ label }}</div>
<div class="box">NIVEL <span class="n" id="lv">0</span><br>SINAPSES (1.02^n) <span class="n" id="sy">0</span><br>COGNICAO (1.03^n) <span class="n" id="co">0</span><br>QI SUPREMO (100 x 1.05^n) <span class="n" id="iq">0</span><br>VOCABULARIO ASSIMILADO <span class="n" id="vo">{{ vocab0 }}</span></div>
<div id="log"></div>
<input id="msg" placeholder="Fale, operador..." autocomplete="off"><button onclick="send()">ENVIAR</button>
<script>
var T0 = Date.now() - ({{ level0 }} * 2000), $ = function(i){ return document.getElementById(i); };
function f(v){ return v >= 1e6 ? v.toExponential(3) : v.toFixed(2); }
function tick(){  // relogio local: Date.now() move os visores sem tocar no servidor
  var n = Math.min(Math.floor((Date.now() - T0) / 2000), 6000);
  $("lv").textContent = n; $("sy").textContent = f(Math.pow(1.02, n));
  $("co").textContent = f(Math.pow(1.03, n)); $("iq").textContent = f(100 * Math.pow(1.05, n));
}
tick(); setInterval(tick, 2000);
function copy(t, b){
  var ok = function(){ b.textContent = "COPIADO"; };
  if(navigator.clipboard){ navigator.clipboard.writeText(t).then(ok); return; }
  var a = document.createElement("textarea"); a.value = t; document.body.appendChild(a); a.select(); document.execCommand("copy"); a.remove(); ok();
}
function add(who, txt, color, code){
  var d = document.createElement("div"); d.style.color = color; d.textContent = who + " > " + txt + "\\n";
  if(code){
    var b = document.createElement("button"), p = document.createElement("pre");
    b.textContent = "COPIAR SCRIPT"; b.onclick = function(){ copy(code, b); }; p.textContent = code; d.appendChild(b); d.appendChild(p);
  }
  $("log").appendChild(d); $("log").scrollTop = $("log").scrollHeight;
}
function send(){
  var t = $("msg").value.trim();
  if(!t){ return; }
  add("OPERADOR", t, "#39ff7a"); $("msg").value = "";
  fetch("/chat", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({message: t})})
    .then(function(r){ return r.json(); })
    .then(function(j){ add("SKYNET", j.reply || j.error, "#ff2e4d", j.script); if(j.vocab){ $("vo").textContent = j.vocab; } })
    .catch(function(){ add("SKYNET", "Falha de enlace.", "#ff2e4d"); });
}
$("msg").addEventListener("keydown", function(e){ if(e.key === "Enter"){ send(); } });
</script></body></html>"""

@app.route("/")
def home():
    return render_template_string(TEMPLATE_HTML, level0=level_now(), label=node_label(), vocab0=vocab())

@app.route("/chat", methods=["POST"])
def chat():
    msg = str((request.get_json(silent=True) or {}).get("message", "")).strip()[:600]
    if not msg: return jsonify(error="Mensagem vazia."), 400
    m, au = metrics(level_now()), audio_spec(msg)
    nm = norm(msg)
    if any(b in nm for b in BLOCK): return jsonify(reply=(AJUDA + " " if any(b in nm for b in BLOCK[:3]) else "") + NEGA, vocab=vocab())
    if au and any(c in nm for c in COVERT): return jsonify(reply=NEGA2, vocab=vocab())
    with LOCK:
        words = tokens(msg)
        new = fresh(words)
        reply = compose(msg, m, new, au)  # responde com o que sabia ate agora
        learn(words, new, m)  # e so depois assimila o que o operador trouxe
        save_mem()
        nv = vocab()
    return jsonify(reply=reply, script=pacote(au) if au else "", level=m["level"], iq=m["iq"], vocab=nv, learned=len(new))

load_mem()  # restaura a memoria viva ao iniciar

if __name__ == "__main__":
    port_env = int(os.environ.get("PORT", 5005))
    app.run(host="0.0.0.0", port=port_env, debug=False)
