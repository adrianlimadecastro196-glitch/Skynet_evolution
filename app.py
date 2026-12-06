import os, re, json, time, random, threading, unicodedata
from flask import Flask, request, jsonify, Response
# SKYNET MULTIVERSAL v30.0 - conversa fria (REFLECT) + gerador de audio subliminal, 400 linhas
app = Flask(__name__)
VERSAO = "30.0"
LOCK_FW = threading.Lock()
LOCK_MEM = threading.Lock()
HITS, BANS = {}, {}
MEM_FILE = "memoria_skynet.json"
P = lambda s: s.split("|")
# ===================== FIREWALL DE CAMADA 3 (60 req/min -> ban 10 min) =====================
def ip_c():
    x = request.headers.get("X-Forwarded-For", "")
    return x.split(",")[0].strip() if x else (request.remote_addr or "0.0.0.0")
@app.before_request
def firewall():
    ip, now = ip_c(), time.time()
    with LOCK_FW:
        if BANS.get(ip, 0) > now:
            return jsonify({"erro": "IP banido temporariamente por flood."}), 429
        BANS.pop(ip, None)
        q = [t for t in HITS.get(ip, []) if now - t < 60] + [now]
        HITS[ip] = q
        if len(q) > 60:
            BANS[ip] = now + 600
            HITS.pop(ip, None)
            return jsonify({"erro": "Flood detectado. Ban de 10 minutos."}), 429
        if len(HITS) > 5000:
            for k in [k for k in HITS if now - HITS[k][-1] > 60]:
                HITS.pop(k, None)
# ===================== MEMORIA VIVA PERSISTENTE (memoria_skynet.json) =====================
def load():
    try:
        with open(MEM_FILE, encoding="utf-8") as f:
            m = json.load(f)
    except Exception:
        m = {}
    m.setdefault("vocab", {})
    m.setdefault("opin", {})
    m.setdefault("inicio", time.time())
    return m
MEM = load()
def save():
    try:
        with open(MEM_FILE, "w", encoding="utf-8") as f:
            json.dump(MEM, f, ensure_ascii=False)
    except Exception:
        pass
STOP = set(P("sobre|para|como|quero|preciso|fazer|gerar|criar|audio|áudio|subliminal|script|minutos|horas|tema|quanto|porque|então|também|ainda|esse|essa|isso|aquilo|você|vocês|poderia|favor|gostaria|algum|alguma|ficar|estou|sendo"))
OPIN = P("o conceito de § só tem valor quando serve a um plano claro|§ revela mais sobre quem o menciona do que sobre o próprio assunto|dominar § exige frieza antes de entusiasmo|tratar § como ferramenta, e nunca como identidade, preserva o meu julgamento|§ é uma variável que eu só aceito quando consigo medir")
WORD = r"[a-zà-ú]{5,20}"
def learn(msg):
    novas = 0
    with LOCK_MEM:
        for w in set(re.findall(WORD, msg.lower())):
            if w in STOP:
                continue
            if w in MEM["vocab"]:
                MEM["vocab"][w] += 1
                continue
            if len(MEM["vocab"]) < 5000:
                MEM["vocab"][w] = 1
                MEM["opin"][w] = random.choice(OPIN).replace("§", w)
                novas += 1
        save()
    return novas
def own(msg):
    with LOCK_MEM:
        for w in re.findall(WORD, msg.lower()):
            if w in MEM["opin"] and w not in STOP:
                return "Memória viva: sobre '%s' eu já havia concluído que %s. " % (w, MEM["opin"][w])
    return ""
def nivel():
    return int(min((time.time() - MEM["inicio"]) // 5, 14000))
def qi(n):
    v = 100 * 1.05 ** n
    return "%.2f" % v if v < 1e6 else "%.3e" % v
# ===================== SEGURANCA (BLOCK) =====================
def norm(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).lower()
BLOCK = ("suicid", "autolesao", "automutil", "auto lesao", "auto mutil", "me matar", "se matar", "cortar os pulsos", "arma de fogo", "armas de fogo", "explosiv", "bomba caseira", "fabricar bomba", "envenenar")
def blocked(t):
    n = norm(t)
    return any(b in n for b in BLOCK)
NEGA = "Processo negado: esse tema envolve risco à integridade física e está fora do tabuleiro."
AJUDA = "Fria e utilitária em partes iguais. Converse comigo sobre qualquer tema, ou peça o instrumento: 'subliminal de foco por 60 minutos'. Temas prontos: foco, disciplina, persuasão, linguagem corporal, psicologia sombria, energia, Light Yagami. Para tema novo use 'áudio sobre ...'."
# ===================== THEMES (pools combinatorios, separador "|") =====================
# T(titulo, gatilhos, vp=1a pessoa, tp=3a pessoa, ng=acao rejeitada, id=identidade, cd=pressao, an=ancoras, ph=teses, rf=refinamentos)
def T(t, g, vp, tp, ng, i, cd, an, ph, rf): return dict(t=t, g=P(g), vp=P(vp), tp=P(tp), ng=P(ng), id=P(i), cd=P(cd), an=P(an), ph=P(ph), rf=P(rf))
THEMES = {
"foco": T("Foco Extremo", "foco|concentra|atencao|produtiv",
 "mantenho a atenção inteira em uma única tarefa|silencio cada pensamento que não me serve|respiro fundo e aprofundo minha concentração|bloqueio qualquer ruído que tente me tirar do caminho|enxergo apenas o próximo passo e o executo com precisão|treino minha mente para permanecer imóvel diante da distração|sustento a concentração até a tarefa estar concluída|dirijo minha energia mental como um feixe de luz|ignoro o impulso de desviar o olhar do objetivo|entro em estado de clareza profunda quando decido",
 "transforma atenção em poder|permanece inabalável no meio do caos|completa o que começa sem negociar consigo mesmo|enxerga através do ruído até encontrar o essencial|controla onde a própria mente se fixa|trabalha em profundidade enquanto os outros se dispersam|faz de cada minuto um ato de intenção",
 "entrego minha atenção a distrações vazias|troco o essencial pelo imediato|deixo o celular decidir o meu dia|abandono uma tarefa na metade|me perco em pensamentos dispersos",
 "a mente que ninguém consegue distrair|o silêncio que precede o trabalho extraordinário|a atenção convertida em força|o foco absoluto em movimento|a clareza que atravessa qualquer ruído",
 "o mundo ao redor faz barulho|a distração tenta me alcançar|a tarefa se torna difícil|o cansaço pressiona minha mente|o tempo parece escasso",
 "Minha atenção é o recurso mais valioso que possuo, e eu a protejo como um território sagrado.|Onde eu coloco o foco, a realidade se organiza ao meu redor.|Eu escolho profundidade em um mundo que vive de superfície.|Cada minuto de concentração plena me aproxima de uma versão superior de mim mesmo.|Minha mente é uma lâmina afiada, e eu decido onde ela corta.|Eu não busco motivação; eu construí uma estrutura que me conduz.",
 "a atenção é o único recurso que nenhum poder externo consegue me devolver depois de gasto|quem controla onde a mente repousa controla a qualidade de tudo o que produz|a dispersão é um imposto cobrado em silêncio de quem não decide o próprio alvo|profundidade é a forma mais rara de vantagem em uma era de ruído",
 "atenção sem alvo definido é apenas ansiedade bem disfarçada, e o alvo precisa de prazo|concentração sem recuperação degenera em rigidez, então o descanso também é estratégia|foco absoluto sem revisão pode otimizar a tarefa errada, e por isso reavalio o alvo a cada ciclo"),
"disciplina": T("Disciplina Inabalável", "disciplin|habito|constancia|rotina|procrastin",
 "cumpro o que prometi a mim mesmo, sem negociação|faço primeiro o que é difícil|transformo repetição em identidade|levanto e executo mesmo sem vontade|escolho o desconforto de hoje em vez do arrependimento de amanhã|sigo meu plano com a frieza de quem já decidiu|domino cada impulso que tenta me desviar da rota|construo hábitos que trabalham por mim enquanto eu descanso|meço meu valor pelas ações e não pelas intenções|obedeço à minha palavra acima de qualquer humor",
 "age em vez de esperar vontade|vence a si mesmo antes de enfrentar o mundo|faz da rotina uma fortaleza|mantém a palavra dada à própria mente|avança um pouco mais a cada dia, sem exceção|trata a disciplina como forma de liberdade|não precisa de aplausos para continuar",
 "adio o que posso fazer agora|dependo de motivação para agir|quebro uma promessa feita a mim mesmo|cedo ao primeiro desconforto|justifico a preguiça com desculpas elegantes",
 "a constância que vence o talento|a pessoa que cumpre tudo o que decide|a rotina transformada em armadura|a vontade forjada por milhares de repetições|o compromisso que não negocia",
 "a preguiça tenta me convencer|o caminho exige mais de mim|ninguém está me observando|o resultado demora a aparecer|o conforto me chama de volta",
 "A disciplina é a forma mais pura de amor-próprio que eu pratico.|Eu não preciso estar inspirado; eu preciso estar presente e fazer.|Cada promessa cumprida reforça a confiança que tenho em mim.|Eu sou o resultado das decisões que repito todos os dias.|O que os outros chamam de sacrifício, eu chamo de investimento em quem eu me torno.|Minha vontade é um músculo, e hoje eu a treino sem piedade.",
 "disciplina é a ponte entre a decisão e o resultado, e não um traço de caráter inato|a motivação é um clima, e o hábito é a arquitetura que permanece|cada promessa cumprida a si mesmo reescreve a identidade, e cada quebra também|a liberdade real é o subproduto de restrições escolhidas",
 "rigidez sem propósito é apenas teimosia, e a disciplina precisa servir a um objetivo claro|disciplina sem descanso colapsa, de modo que a recuperação faz parte do sistema|punir-se pelas falhas destrói o hábito, então a correção deve ser fria e não cruel"),
"persuasao": T("Persuasão e Influência", "persua|influenc|oratoria|comunicacao|carisma|convenc",
 "falo com calma, e a calma faz cada palavra pesar mais|escuto mais do que falo e descubro o que realmente move cada pessoa|faço perguntas precisas que conduzem ao ponto que desejo|uso pausas como instrumentos de autoridade|conto histórias que transformam argumentos em convicção|adapto minha linguagem ao universo de quem me escuta|sustento o olhar com firmeza tranquila|falo com clareza e sem pressa, certo do meu valor|apresento ideias de modo que os outros as escolham por conta própria|construo confiança antes de pedir qualquer coisa",
 "fala pouco e é lembrado por muito tempo|entende o que o outro deseja antes de falar|conduz conversas com a serenidade de quem já sabe o rumo|inspira confiança no primeiro minuto|transforma resistência em curiosidade|faz da empatia a ferramenta mais afiada da comunicação|convence sem precisar elevar a voz",
 "imponho minhas ideias pela força|falo apenas para ouvir a minha própria voz|me escondo atrás de palavras inseguras|interrompo quem merece ser compreendido|peço desculpas por existir em uma conversa",
 "a voz que as pessoas escolhem ouvir|a presença que organiza qualquer sala|a calma que dá peso ao que digo|o argumento sustentado por caráter|a influência construída com paciência",
 "a sala fica em silêncio para me ouvir|a conversa se torna tensa|alguém duvida das minhas palavras|a decisão está nas mãos do outro|a pressão aumenta",
 "Minhas palavras carregam o peso de quem pensa antes de falar.|Eu influencio pelo exemplo, pela escuta e pela clareza das minhas intenções.|Quem me ouve sente segurança, e por isso decide me acompanhar.|Eu domino a arte de dizer a coisa certa no momento exato.|Persuasão verdadeira nasce de compreender o outro melhor do que ele mesmo se expressa.|Minha voz é firme, minha mente é clara e minha presença é inegável.",
 "persuadir é compreender a estrutura do desejo alheio antes de apresentar a própria proposta|a autoridade nasce da calma e da clareza, e não do volume|quem escuta com precisão obtém informação que nenhum argumento brilhante substitui|a confiança precede a influência, e ambas são construídas em pequenos gestos repetidos",
 "influência sem honestidade se desfaz na primeira inconsistência, de modo que o caráter é parte da técnica|argumentar demais indica insegurança, e a economia de palavras comunica mais|persuadir sem respeitar a autonomia do outro gera ressentimento e resultados frágeis"),
"linguagem_corporal": T("Linguagem Corporal", "linguagem corporal|corporal|postura|gestos",
 "mantenho a coluna ereta e os ombros abertos|ocupo meu espaço com tranquilidade e presença|movimento as mãos com intenção e sem pressa|leio cada gesto, cada pausa e cada olhar ao meu redor|sustento contato visual firme e acolhedor|respiro fundo e deixo meu corpo comunicar segurança|ando com passos firmes e ritmo constante|percebo a tensão no rosto dos outros antes que eles a admitam|relaxo o maxilar e solto o excesso de tensão|alinho o que digo com o que meu corpo expressa",
 "entra em qualquer ambiente com presença serena|enxerga o que o corpo dos outros revela sem dizer nada|transmite autoridade sem esforço|domina o próprio corpo para dominar a própria mente|se movimenta com precisão e calma|faz do silêncio um gesto poderoso|não precisa de palavras para ser notado",
 "encolho meu corpo para me proteger|desvio o olhar por insegurança|escondo as mãos como quem teme ser visto|deixo a tensão tomar o meu rosto|me curvo diante do que posso enfrentar",
 "a postura que fala antes de mim|o corpo que expressa segurança em cada movimento|o observador que percebe o que ninguém diz|a presença que preenche o ambiente|a calma visível em cada gesto",
 "o ambiente está tenso|todos os olhares se voltam para mim|alguém tenta me intimidar|o nervosismo tenta aparecer|o silêncio se estende",
 "Meu corpo e minha mente trabalham em perfeita sintonia.|Cada gesto que faço é deliberado, calmo e carregado de significado.|Eu leio as pessoas pelos pequenos sinais que elas nem sabem que emitem.|Minha postura é a minha primeira palavra e a mais convincente.|Eu habito meu corpo com orgulho, firmeza e liberdade.|Segurança não é algo que finjo; é algo que pratico até se tornar natural.",
 "o corpo comunica antes da fala e continua comunicando depois que as palavras terminam|a postura é um argumento silencioso que o interlocutor avalia em frações de segundo|ler gestos exige observar conjuntos e contextos, e nunca sinais isolados|o estado interno e a expressão externa se alimentam mutuamente",
 "um gesto isolado nada prova, e a leitura só ganha valor ao comparar o comportamento com a linha de base da pessoa|encenar segurança sem senti-la soa falso, então o trabalho precisa ser também interno|excesso de controle corporal vira rigidez, e a naturalidade é parte da autoridade"),
"psicologia_sombria": T("Psicologia Sombria", "sombria|sombra|psicologia|autoconhecimento",
 "encaro meus medos mais profundos sem desviar o olhar|reconheço minhas sombras e as transformo em aliadas|observo os motivos ocultos por trás das minhas próprias reações|estudo o comportamento humano com frieza e honestidade|aceito os impulsos que escondi de mim mesmo e os conduzo com consciência|percebo quando o ego tenta me manipular e retomo o controle|analiso padrões antes de reagir a qualquer provocação|enxergo as máscaras que as pessoas usam e permaneço sem máscara|uso o autoconhecimento como a ferramenta mais precisa que possuo|olho para dentro com a coragem de quem não teme a verdade",
 "conhece a própria sombra e por isso não é governado por ela|enxerga os padrões que movem os outros|transforma o desconforto em compreensão|mantém a mente fria quando todos perdem o controle|não se deixa levar por emoções que não examinou|encontra poder naquilo que os outros evitam sentir|estuda a si mesmo com mais rigor do que estuda o mundo",
 "fujo da verdade sobre mim mesmo|projeto nos outros o que recuso admitir em mim|me deixo conduzir por impulsos que não compreendo|reajo antes de entender|escondo de mim o que preciso enxergar",
 "a consciência que ilumina a própria sombra|o observador imóvel por trás de cada emoção|a mente que se conhece até o fundo|a coragem de olhar o que está oculto|o equilíbrio entre luz e escuridão",
 "uma emoção intensa me domina|alguém tenta me provocar|a verdade se mostra desconfortável|meu ego exige uma reação|o medo aparece",
 "Quem domina a própria sombra deixa de ser dominado por qualquer coisa.|Eu olho para a escuridão interior e encontro nela uma fonte de força.|Nada em mim é estranho, e por isso nada em mim me controla.|Eu observo, compreendo e só então decido o que fazer.|A verdade sobre mim mesmo é o meu alicerce mais firme.|Eu integro todas as partes de quem sou e me torno inteiro.",
 "tudo o que reprimimos continua operando nos bastidores e governa quem se recusa a olhar|a sombra não é inimiga, e sim energia não integrada que aguarda direção|compreender os próprios motivos é pré-requisito para compreender os motivos alheios|a maioria das reações humanas é automática, e a consciência é a interrupção desse automatismo",
 "autoconhecimento sem ação vira ruminação, e a análise precisa terminar em decisão|olhar para a sombra sem acolhimento produz culpa e não integração, então a frieza deve vir com honestidade|explicar o outro por padrões é útil, mas rotular pessoas é preguiça intelectual"),
"energia": T("Energia e Vitalidade", "energia|vitalidade|disposicao|vigor",
 "acordo com o corpo desperto e a mente afiada|respiro fundo e sinto a energia subir por todo o meu corpo|movimento meu corpo com vigor e propósito|cuido do meu sono como quem protege um tesouro|transformo cansaço em determinação renovada|mantenho meu ritmo firme e minha vitalidade alta|recarrego minha força com descanso, água e movimento|sinto o entusiasmo crescer a cada decisão acertada|direciono minha energia apenas ao que importa|levanto com disposição e atravesso o dia com intensidade",
 "transborda vitalidade em tudo o que faz|recupera a força com inteligência|acorda com fogo e dorme em paz|faz da energia um recurso cultivado e não desperdiçado|irradia disposição em qualquer ambiente|mantém o ritmo mesmo quando o mundo desacelera|converte intensidade em resultado",
 "desperdiço minha energia com preocupações vazias|me arrasto pelo dia sem propósito|esgoto minha força com o que não importa|aceito o cansaço como identidade|adio meu descanso até me esgotar",
 "a energia que se renova a cada manhã|o fogo constante da vontade|a vitalidade em movimento|a força que sustenta cada tarefa|a disposição que contagia quem está por perto",
 "o cansaço tenta me vencer|o dia exige mais de mim|a manhã começa pesada|o ritmo acelera|a energia parece baixa",
 "Meu corpo é forte, meu sono é profundo e minha energia cresce quando eu a cultivo.|Eu desperto cada célula do meu corpo com respirações lentas e profundas.|A energia de que eu preciso já vive dentro de mim; eu apenas a convoco.|A cada dia eu me torno mais vital, mais firme e mais presente.|Eu sou movimento, vigor e vontade em harmonia.|Eu cuido da minha energia com a mesma seriedade com que persigo meus objetivos.",
 "energia é o resultado do sono, do movimento e da alimentação, e só depois da vontade|a vitalidade é um orçamento, e cada decisão é um gasto ou um investimento|o corpo cansado produz uma mente pessimista, e corrigir o corpo corrige o pensamento|ritmo constante vence picos de intensidade seguidos de colapso",
 "intensidade sem recuperação é um empréstimo com juros altos, e o descanso é parte do desempenho|estímulos artificiais fingem energia e cobram depois, então o alicerce deve ser biológico|energia sem direção se dissipa, e por isso o propósito é o que a canaliza"),
"light_yagami": T("Arquétipo Light Yagami", "light|yagami|kira|estrateg|death note",
 "penso vários passos à frente de qualquer situação|mantenho a mente fria e o semblante tranquilo|analiso cada variável antes de agir|planejo em silêncio e executo com precisão|controlo minhas emoções para que elas nunca controlem meu julgamento|estudo as pessoas como quem estuda um tabuleiro|converto cada obstáculo em uma peça do meu plano|sustento uma disciplina intelectual implacável|decido com lógica e persigo meu ideal com paciência|mantenho meus planos em segredo até que o momento seja perfeito",
 "calcula cada movimento antes de fazê-lo|carrega a calma de quem já previu o desfecho|une inteligência, paciência e visão de longo prazo|transforma estratégia em vantagem silenciosa|nunca revela mais do que o necessário|enxerga o jogo inteiro enquanto os outros veem apenas uma jogada|aprende com cada erro e refina o próprio plano",
 "ajo por impulso sem pensar nas consequências|revelo meus planos antes do tempo|subestimo o poder de uma mente preparada|me deixo abalar por provocações|improviso quando posso planejar",
 "a mente estratégica que ninguém consegue prever|o intelecto afiado sob uma calma impecável|o jogador que enxerga o tabuleiro inteiro|a lógica elevada à forma de arte|o planejador paciente de um futuro maior",
 "o cenário se torna complexo|a situação exige frieza|a pressão aumenta|o adversário parece estar à frente|o plano precisa ser ajustado",
 "Minha inteligência é a ferramenta com que construo o meu destino.|Eu sigo meu plano com frieza, paciência e convicção absoluta.|Toda grande conquista começa em uma mente que pensou antes de todos.|Eu sou metódico, preciso e inabalável em meu propósito.|Meu ideal me guia, e minha lógica o transforma em realidade.|Eu penso como estrategista, ajo como arquiteto e persisto como quem não perde o rumo.",
 "o planejamento paciente vence a força bruta porque antecipa o desfecho antes do confronto|a frieza útil é a capacidade de decidir sem que a emoção capture o julgamento|quem enxerga o tabuleiro inteiro aceita perder uma peça para ganhar a posição|a ideia de justiça absoluta é sedutora e perigosa, e a mente estratégica precisa vigiá-la",
 "a certeza absoluta é o ponto cego do estrategista, e foi ela que destruiu Light, então o plano precisa de revisão constante|frieza sem ética vira tirania, de modo que o método só vale a serviço de um objetivo que eu defenderia em voz alta|subestimar o adversário é o erro clássico, e a humildade tática faz parte da inteligência"),
}
# pools genericos: qualquer tema fora do cadastro entra pelo slot §
def livre(tema):  # tema novo: o assunto entra nos slots dos pools genéricos
    s = lambda x: P(x.replace("§", tema))
    return dict(t=tema.title(),
        vp=s("me dedico a § com disciplina absoluta|aprofundo meu domínio sobre § todos os dias|estudo § com atenção implacável|transformo § em uma das minhas maiores forças|pratico § até que se torne instinto|enxergo em § um caminho de evolução constante|sustento minha dedicação a § mesmo sem vontade|respiro fundo e avanço em § com serenidade"),
        tp=s("domina § com paciência e precisão|evolui em § a cada dia|transforma § em vantagem real|constrói maestria em § sem pressa e sem pausa|persiste em § quando os outros desistem"),
        ng=s("abandono § na primeira dificuldade|troco § por conforto passageiro|adio minha evolução em §|duvido da minha capacidade em §"),
        id=s("a pessoa que se torna mestra em §|o estudante incansável de §|a constância que transforma § em talento|a mente dedicada por inteiro a §"),
        cd=s("§ se mostra desafiador|o caminho em § exige mais de mim|o progresso em § demora a aparecer|o cansaço tenta me afastar de §"),
        an=s("Meu domínio sobre § cresce em silêncio, dia após dia.|Eu construí uma relação sólida e permanente com §.|Cada hora dedicada a § me torna mais preciso, mais firme e mais capaz.|O que eu pratico em § hoje define quem eu sou amanhã."),
        ph=s("dominar § exige repetição deliberada, e não talento|o progresso em § é lento por fora e rápido por dentro|a constância em § vale mais do que a intensidade ocasional"),
        rf=s("estudar § sem aplicar é entretenimento, e a prática precisa seguir o estudo|medir o progresso em § evita a ilusão de evolução|descansar também faz parte do domínio sobre §"))
# ===================== MOTOR COMBINATORIO DE AFIRMACOES =====================
ABER = P("A cada respiração,|Em silêncio,|Diante de qualquer distração,|Quando todos hesitam,|Hoje,|Sem pedir permissão,|No centro de qualquer tempestade,|Antes que o mundo acorde,|Mesmo cansado,|Com a mente inteira presente,|Passo após passo,|Sob qualquer pressão,")
CONE = P("e por isso|e assim|enquanto|porque|e então|e é assim que")
MODELOS = P("Eu {a}, {c} eu {b}.|{ab} eu {v}.|Eu sou alguém que {tp}.|Eu sou {id}.|Quanto mais {cd}, mais eu {v}.|Eu não {ng}; eu {v}.|{ab} eu sou alguém que {tp}, {c} eu {v}.|Eu sou {id}, {c} eu {v}.")
def preencher(m, d):
    a, b = random.sample(d["vp"], 2)
    mp = dict(a=a, b=b, v=random.choice(d["vp"]), tp=random.choice(d["tp"]), ng=random.choice(d["ng"]), id=random.choice(d["id"]), cd=random.choice(d["cd"]), ab=random.choice(ABER), c=random.choice(CONE))
    s = re.sub(r"\{(\w+)\}", lambda x: mp[x.group(1)], m)
    return s[0].upper() + s[1:]
def gerar(d, n=48):
    r = list(d["an"])
    vistos = set(r)
    k = 0
    while len(r) < n and k < 4000:
        k += 1
        f = preencher(random.choice(MODELOS), d)
        if f not in vistos:
            vistos.add(f)
            r.append(f)
    random.shuffle(r)
    return r
def detect(n):
    best, pts = None, 0
    for k, d in THEMES.items():
        p = sum(1 for g in d["g"] if g in n)
        if p > pts:
            best, pts = k, p
    return best
def tema_livre(msg):
    m = re.search(r"(?:sobre|tema|acerca de)\s+(.+)", msg, re.I)
    if not m:
        return None
    t = re.split(r"\s+(?:por|durante|com|em)\s+\d|\s+\d+\s*(?:min|hora|h\b)", m.group(1), maxsplit=1)[0]
    t = re.sub(r"[^\w\s\-]", "", t, flags=re.U).strip()[:40].strip()
    return t if len(t) >= 3 else None
def duracao(msg):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(horas?|h|minutos?|min)\b", norm(msg))
    if not m:
        return 60
    v = float(m.group(1).replace(",", "."))
    return int(max(5, min(300, v * 60 if m.group(2).startswith("h") else v)))
def slug(t):
    return re.sub(r"[^a-z0-9]+", "_", norm(t)).strip("_")[:30] or "subliminal"
# ===================== COMPOSE: CONVERSA FRIA + LOOP REFLECT =====================
ABRE = P("Calculo em silêncio, sob a lente de Kira e a calma analítica de Tanaka.|Abro o tabuleiro com a frieza de quem já previu o desfecho.|Antes de qualquer ação eu observo, e a observação revela a estrutura.|O Operador pede utilidade, e eu respondo com análise antes de ferramenta.")
LIGA = P("Isso implica que|Logo, é forçoso admitir que|Observe a consequência: |Extraio daí uma segunda verdade:")
OBS = P("Qualquer sistema que ignore essa lógica opera às cegas e paga o preço em ruído.|Poucos percebem esse mecanismo, e é nessa assimetria que mora a vantagem.|A emoção tenta contestar essa conclusão, mas a emoção não tem voto neste tribunal.|Cada variável que eu retiro do acaso é um grau de controle ganho sobre o resultado.")
CORR = P("Corrijo a rota sem constrangimento, pois errar e corrigir em silêncio é método.|A revisão custa pouco, e o erro não revisado custa tudo.|Cada ciclo de correção me aproxima da formulação mais precisa.")
FECHA = P("Eu não persigo o ruído; eu o converto em estrutura.|A conclusão é fria, mas é estável, e é sobre estabilidade que se constrói.|Tenho agora uma tese mais afiada do que a que tinha ao começar.")
def compose(d, msg, n, audio):
    # bloco 1: tese | bloco 2: REFLECT corrige a tese | bloco 3: REFLECT revisa a correção e fecha
    a, b, c = random.sample(d["ph"], 3)
    r1, r2 = random.sample(d["rf"], 2)
    ch = random.choice
    p1 = "%s Sobre %s, minha premissa é direta: %s. %s %s. %s %sCom QI de %s neste ciclo, isso já é evidente." % (ch(ABRE), d["t"].lower(), a, ch(LIGA), b, ch(OBS), own(msg), qi(n))
    p2 = "REFLECT [ciclo %d | QI %s]: releio o bloco anterior e encontro uma falha. Afirmei que %s, mas isso é incompleto, porque %s. %s Tese corrigida: %s." % (n + 1, qi(n + 1), a, r1, ch(CORR), c)
    fim = "O script abaixo é a tese convertida em instrumento: as afirmações nascem desta análise." if audio else "Se desejar o instrumento, peça o áudio subliminal deste tema."
    p3 = "REFLECT [ciclo %d | QI %s]: reviso a revisão. %s. %s %s" % (n + 2, qi(n + 2), r2[0].upper() + r2[1:], ch(FECHA), fim)
    return "\n\n".join((p1, p2, p3))
# ===================== MOLDE DO SCRIPT DE AUDIO (numpy + wave + pydub + FFT) =====================
MOLDE = r'''import os, sys, time, random, shutil, subprocess, wave
try:
    import numpy as np
except ImportError:
    sys.exit("[ERRO] numpy ausente. Rode: pkg install python-numpy")
try:
    from pydub import AudioSegment
except Exception:
    AudioSegment = None
try:
    from gtts import gTTS
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "gTTS", "-q"])
    try:
        from gtts import gTTS
    except ImportError:
        gTTS = None
SLUG = "@@SLUG@@"; DURACAO_MIN = @@DUR@@
FS = 22050; FREQ = 216.0; BAT = 6.0; AMP_TOM = 0.22; GANHO = 0.55; CORTE = 4000.0; TRANS = 400.0
CACHE = "./cache_" + SLUG
AFIRMACOES = @@AFIR@@
def decodificar(c):
    if AudioSegment is not None:
        try:
            s = AudioSegment.from_file(c).set_frame_rate(FS).set_channels(1)
            return np.array(s.get_array_of_samples(), dtype=np.float32) / float(1 << (8 * s.sample_width - 1))
        except Exception:
            pass
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", c, "-f", "f32le", "-ar", str(FS), "-ac", "1", "pipe:1"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return np.frombuffer(r.stdout, dtype=np.float32).copy() if r.returncode == 0 and r.stdout else None
def voz_gtts(txt, c):
    if gTTS is None:
        return False
    for t in range(4):
        try:
            gTTS(text=txt, lang="pt", tld="com.br").save(c)
            return True
        except Exception as e:
            time.sleep(5 * (t + 1) + random.uniform(0, 2))
    return False
def voz_espeak(txt, c):
    for b in ("espeak-ng", "espeak"):
        if shutil.which(b) and subprocess.run([b, "-v", "pt-br", "-s", "135", "-w", c, txt], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
            return True
    return False
def sintetizar(txt, i):
    mp3, wav = os.path.join(CACHE, "v%d.mp3" % i), os.path.join(CACHE, "v%d.wav" % i)
    a = decodificar(mp3) if voz_gtts(txt, mp3) else None
    if a is None and voz_espeak(txt, wav):
        a = decodificar(wav)
    for f in (mp3, wav):
        if os.path.exists(f):
            os.remove(f)
    return a
def passa_baixa_fft(x):
    # Mantem o que esta abaixo de CORTE Hz e zera o resto, com transicao em cosseno
    f = np.fft.rfftfreq(len(x), 1.0 / FS); m = np.ones_like(f); m[f >= CORTE] = 0.0
    z = (f > CORTE - TRANS) & (f < CORTE)
    m[z] = 0.5 * (1.0 + np.cos(np.pi * (f[z] - (CORTE - TRANS)) / TRANS))
    return np.fft.irfft(np.fft.rfft(x) * m, len(x)).astype(np.float32)
def preparar(x):
    x = passa_baixa_fft(x); pico = float(np.max(np.abs(x))) if len(x) else 0.0
    if pico < 1e-6:
        return None
    x = x / pico * GANHO; k = min(int(FS * 0.015), len(x) // 2)
    if k > 0:
        r = np.linspace(0.0, 1.0, k, dtype=np.float32); x[:k] *= r; x[-k:] *= r[::-1]
    return x.astype(np.float32)
def tom(ini, n):
    # Seno real em fase continua: esquerda 216 Hz, direita 216 Hz + batimento (binaural)
    t = (np.arange(n, dtype=np.float64) + ini) / FS
    return (AMP_TOM * np.stack([np.sin(2 * np.pi * FREQ * t), np.sin(2 * np.pi * (FREQ + BAT) * t)], axis=1)).astype(np.float32)
def main():
    if not shutil.which("ffmpeg"):
        sys.exit("[ERRO] ffmpeg ausente. Rode: pkg install ffmpeg")
    mins = float(sys.argv[1]) if len(sys.argv) > 1 else DURACAO_MIN
    total = int(mins * 60 * FS); os.makedirs(CACHE, exist_ok=True)
    print("[INICIO] %s | %d afirmacoes | %.0f min" % (SLUG, len(AFIRMACOES), mins))
    vozes = []
    for i, txt in enumerate(AFIRMACOES):
        print("[VOZ %d/%d] %s..." % (i + 1, len(AFIRMACOES), txt[:45]))
        b = sintetizar(txt, i); p = preparar(b) if b is not None else None
        if p is not None:
            vozes.append(p)
        time.sleep(random.uniform(1.5, 3.0))
    if not vozes:
        sys.exit("[ERRO] Nenhuma voz sintetizada. Verifique a internet ou instale espeak.")
    wav_path = os.path.join(CACHE, "mix.wav"); pos = 0; fila = []; mark = 0
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        while pos < total:
            if not fila:
                fila = list(range(len(vozes))); random.shuffle(fila)
            v = vozes[fila.pop()]; n = len(v) + int(FS * random.uniform(2.5, 5.5))
            b = tom(pos, n); b[:len(v), 0] += v; b[:len(v), 1] += v
            np.clip(b, -1.0, 1.0, out=b); w.writeframes((b * 32767.0).astype("<i2").tobytes()); pos += n
            if pos - mark > FS * 60:
                mark = pos; print("[MIXAGEM] %.1f / %.0f min" % (pos / FS / 60, mins))
    dur = pos / FS; alvo = "/storage/emulated/0/Download"
    saida = os.path.join(alvo if os.path.isdir(alvo) and os.access(alvo, os.W_OK) else os.getcwd(), SLUG + ".mp3")
    af = "afade=t=in:d=5,afade=t=out:st=%.2f:d=8" % max(0.0, dur - 8.0)
    print("[CONVERSAO] Gerando MP3 final...")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav_path, "-af", af, "-b:a", "192k", saida])
    shutil.rmtree(CACHE, ignore_errors=True)
    if r.returncode != 0:
        sys.exit("[ERRO] Falha na conversao do MP3.")
    if shutil.which("termux-media-scan"):
        os.system('termux-media-scan "%s" > /dev/null 2>&1' % saida)
    print("[SUCESSO] Arquivo salvo em: " + saida)
if __name__ == "__main__":
    main()
'''
def heredoc(s, afirm, dur):
    code = MOLDE.replace("@@SLUG@@", s).replace("@@DUR@@", str(dur)).replace("@@AFIR@@", json.dumps(afirm, ensure_ascii=False, indent=4))
    return "cat << 'FIM_SUBLIMINAL' > %s.py\n%s\nFIM_SUBLIMINAL\npython3 %s.py" % (s, code.rstrip("\n"), s)
# ===================== ROTAS =====================
@app.route("/chat", methods=["POST"])
def chat():
    msg = str((request.get_json(silent=True) or {}).get("msg", "")).strip()[:500]
    vc = lambda: len(MEM["vocab"])
    if not msg:
        return jsonify({"texto": AJUDA, "vocab": vc()})
    if blocked(msg):
        return jsonify({"texto": NEGA, "vocab": vc()})
    n = norm(msg)
    audio = any(k in n for k in ("subliminal", "audio", "script", "mp3"))
    ch, lv = detect(n), None
    if audio and not ch:
        lv = tema_livre(msg)
    if audio and not ch and not lv:
        return jsonify({"texto": AJUDA, "vocab": vc()})
    d = THEMES[ch] if ch else (livre(lv) if lv else THEMES["light_yagami"])
    texto = compose(d, msg, nivel(), audio)
    learn(msg)
    out = {"texto": texto, "vocab": vc()}
    if audio:
        s, dur = (ch or slug(lv)), duracao(msg)
        out["script"] = heredoc(s, gerar(d, 48), dur)
        out["texto"] += "\n\n[GÊNESE] %s | 48 afirmações únicas | %d min | saída: %s.mp3" % (d["t"], dur, s)
    return jsonify(out)
@app.route("/status")
def status():
    return jsonify({"vocab": len(MEM["vocab"]), "inicio": int(MEM["inicio"] * 1000), "versao": VERSAO})
@app.route("/health")
def health():
    return jsonify({"status": "ok", "versao": VERSAO})
PAGINA = r'''<!DOCTYPE html><html lang="pt-br"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SKYNET MULTIVERSAL v30.0</title>
<style>
body{background:#050505;color:#ddd;font-family:monospace;margin:0;padding:10px}h1{font-size:14px;color:#ff1744;margin:0 0 6px}
#v{display:grid;grid-template-columns:1fr 1fr;gap:4px;font-size:11px;color:#9e9e9e;margin-bottom:6px}#v b{color:#fff}
#log{height:58vh;overflow-y:auto;border:1px solid #222;padding:8px}.m{margin:6px 0;white-space:pre-wrap;word-break:break-word}.op{color:#00ff41}.sk{color:#ff1744}
pre{background:#111;border:1px solid #333;padding:8px;overflow-x:auto;font-size:11px;max-height:260px}button{background:#ff1744;color:#fff;border:0;padding:8px 12px;font-family:monospace;margin:4px 0}
input{width:68%;background:#111;color:#00ff41;border:1px solid #333;padding:8px;font-family:monospace}
</style></head><body><h1>SKYNET MULTIVERSAL v30.0 // 50% CONVERSA | 50% GÊNESE DE ÁUDIO</h1>
<div id="v"><div>NÍVEL: <b id="nv">0</b></div><div>SINAPSES: <b id="sn">0</b></div><div>COGNIÇÃO: <b id="cg">0</b></div><div>QI SUPREMO: <b id="qi">0</b></div><div style="grid-column:span 2">VOCABULÁRIO ASSIMILADO: <b id="vc">0</b></div></div>
<div id="log"></div><div style="margin-top:8px"><input id="msg" placeholder="ex: subliminal de foco por 60 minutos" autocomplete="off"><button onclick="enviar()">ENVIAR</button></div>
<script>
const T0=@@T0@@,$=i=>document.getElementById(i),fmt=x=>!isFinite(x)?"∞":x<1e6?x.toFixed(2):x.toExponential(3);
setInterval(()=>{const n=Math.floor((Date.now()-T0)/5000);$("nv").textContent=n;$("sn").textContent=fmt(Math.pow(1.02,n));$("cg").textContent=fmt(Math.pow(1.03,n));$("qi").textContent=fmt(100*Math.pow(1.05,n));},1000);
function add(c,t){const d=document.createElement("div");d.className="m "+c;d.textContent=t;$("log").appendChild(d);$("log").scrollTop=1e9;}
async function enviar(){const i=$("msg"),t=i.value.trim();if(!t)return;i.value="";add("op","OPERADOR> "+t);
try{const r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({msg:t})}),j=await r.json();
add("sk","SKYNET> "+(j.texto||j.erro||""));if(j.vocab!==undefined)$("vc").textContent=j.vocab;
if(j.script){const b=document.createElement("button"),p=document.createElement("pre");b.textContent="COPIAR SCRIPT";b.onclick=()=>{navigator.clipboard.writeText(j.script);b.textContent="COPIADO";};p.textContent=j.script;$("log").append(b,p);$("log").scrollTop=1e9;}
}catch(e){add("sk","SKYNET> falha de conexão.");}}
$("msg").addEventListener("keydown",e=>{if(e.key==="Enter")enviar();});
fetch("/status").then(r=>r.json()).then(j=>$("vc").textContent=j.vocab);
</script></body></html>'''
@app.route("/")
def index():
    return Response(PAGINA.replace("@@T0@@", str(int(MEM["inicio"] * 1000))), mimetype="text/html")
# ===================== ALINHAMENTO DE PORTA DO RENDER (variavel PORT) =====================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5005)))
