import os, re, json, time, math, random, threading, unicodedata
from flask import Flask, request, jsonify, Response
# SKYNET MULTIVERSAL v31.1 - conversa fria com REFLECT medido + gerador de audio subliminal resiliente
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8192
VERSAO = "31.1"
LOCK_FW, LOCK_MEM = threading.Lock(), threading.Lock()
HITS, BANS, STRIKES = {}, {}, {}
MEM_FILE = os.environ.get("MEM_FILE", "memoria_skynet.json")
P = lambda s: s.split("|")
# ===================== FIREWALL DE CAMADA 3 (60 req/min -> ban 10 min; reincidente dobra ate 80 min) =====================
def ip_c():
    x = request.headers.get("X-Forwarded-For", "")
    return x.split(",")[0].strip() if x else (request.remote_addr or "0.0.0.0")
@app.before_request
def firewall():
    ip, now = ip_c(), time.time()
    with LOCK_FW:
        if BANS.get(ip, 0) > now:
            return jsonify({"erro": "IP banido temporariamente por flood.", "restam_s": int(BANS[ip] - now)}), 429
        BANS.pop(ip, None)
        q = [t for t in HITS.get(ip, []) if now - t < 60] + [now]
        HITS[ip] = q
        if len(q) > 60:
            STRIKES[ip] = STRIKES.get(ip, 0) + 1
            BANS[ip] = now + 600 * 2 ** min(STRIKES[ip] - 1, 3)
            HITS.pop(ip, None)
            return jsonify({"erro": "Flood detectado. Banimento aplicado (10 min, dobra na reincidencia)."}), 429
        if len(HITS) > 5000:
            for k in [k for k in HITS if now - HITS[k][-1] > 60]:
                HITS.pop(k, None)
@app.after_request
def cabecalhos(r):
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["X-Frame-Options"] = "DENY"
    r.headers["Referrer-Policy"] = "no-referrer"
    r.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
    return r
@app.errorhandler(413)
def grande(e):
    return jsonify({"texto": "Mensagem grande demais.", "vocab": len(MEM["vocab"])}), 413
# ===================== MEMORIA VIVA PERSISTENTE (memoria_skynet.json, escrita atomica) =====================
def load():
    try:
        with open(MEM_FILE, encoding="utf-8") as f:
            m = json.load(f)
    except Exception:
        m = {}
    if not isinstance(m, dict):
        m = {}
    for k, v in (("vocab", {}), ("opin", {}), ("recent", []), ("stats", {})):
        if not isinstance(m.get(k), type(v)):
            m[k] = v
    if not isinstance(m.get("inicio"), (int, float)):
        m["inicio"] = time.time()
    return m
MEM = load()
def save():
    try:
        with open(MEM_FILE + ".tmp", "w", encoding="utf-8") as f:
            json.dump(MEM, f, ensure_ascii=False)
        os.replace(MEM_FILE + ".tmp", MEM_FILE)
    except Exception:
        pass
STOP = set(P("sobre|para|como|quero|preciso|fazer|gerar|criar|audio|áudio|subliminal|script|minutos|horas|tema|quanto|porque|então|também|ainda|esse|essa|isso|aquilo|você|vocês|poderia|favor|gostaria|algum|alguma|ficar|estou|sendo|afirmações|afirmacoes"))
OPIN = P("o conceito de § só tem valor quando serve a um plano claro|§ revela mais sobre quem o menciona do que sobre o próprio assunto|dominar § exige frieza antes de entusiasmo|tratar § como ferramenta, e nunca como identidade, preserva o meu julgamento|§ é uma variável que eu só aceito quando consigo medir")
REVS = P("a repetição do tema prova que ele é estrutural, e não circunstancial|o padrão de retorno revela uma prioridade real, e prioridades se resolvem com plano|o que insiste em voltar exige método, e não improviso")
WORD = r"[a-zà-ú]{5,20}"
def learn(msg):
    with LOCK_MEM:
        for w in set(re.findall(WORD, msg.lower())):
            if w in STOP:
                continue
            if w in MEM["vocab"]:
                c = MEM["vocab"][w] = MEM["vocab"][w] + 1
                if c in (3, 6, 10) and w in MEM["opin"]:
                    MEM["opin"][w] += "; após revisitá-lo %d vezes, concluo que %s" % (c, random.choice(REVS))
            elif len(MEM["vocab"]) < 5000:
                MEM["vocab"][w] = 1
                MEM["opin"][w] = random.choice(OPIN).replace("§", w)
        MEM["stats"]["msgs"] = MEM["stats"].get("msgs", 0) + 1
        save()
def own(msg):
    with LOCK_MEM:
        for w in re.findall(WORD, msg.lower()):
            if w in MEM["opin"] and w not in STOP:
                return "Memória viva: sobre '%s' eu já havia concluído que %s. " % (w, MEM["opin"][w])
    return ""
def topo(k=3):
    with LOCK_MEM:
        return [w for w, c in sorted(MEM["vocab"].items(), key=lambda x: -x[1])[:k] if c >= 2]
# ===================== SEGURANCA (BLOCK) =====================
def norm(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).lower()
BLOCK = ("suicid", "autolesao", "automutil", "auto lesao", "auto mutil", "me matar", "se matar", "cortar os pulsos", "arma de fogo", "armas de fogo", "explosiv", "bomba caseira", "fabricar bomba", "envenenar")
def blocked(t):
    n = norm(t)
    return any(b in n for b in BLOCK)
NEGA = "Processo negado: esse tema envolve risco à integridade física e está fora do tabuleiro."
AJUDA = "Fria e utilitária em partes iguais. Converse comigo sobre qualquer tema, ou peça o instrumento: 'subliminal de foco por 60 minutos' (opcional: '60 afirmações', de 24 a 96). Temas prontos: foco, disciplina, persuasão, linguagem corporal, psicologia sombria, energia, Light Yagami. Para personagem ou tema novo use 'áudio sobre ...' (ex.: 'áudio sobre Ayanokoji Kiyotaka + sala branca')."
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
# ===================== ARQUETIPOS: personagem/conceito -> ATRIBUTOS DIRETOS em 1a pessoa (sem nome, sem idolatria) =====================
def A(al, th, vp, tp, i, an): return dict(al=P(al), th=th.split(","), vp=P(vp), tp=P(tp), id=P(i), an=P(an))
ARQ = {
"light": A("light|yagami|kira", "light_yagami,psicologia_sombria",
 "calculo cada variável em silêncio antes de mover uma única peça|mantenho a mente fria e o semblante inabalável diante de qualquer provocação|planejo com paciência vários passos adiante e revelo apenas o necessário|domino o tabuleiro com lógica limpa e frieza absoluta|transformo informação em vantagem antes que alguém perceba o jogo|opero com um intelecto afiado que não se deixa capturar pela emoção",
 "calcula em silêncio e age uma única vez, no momento exato|domina o tabuleiro sem nunca parecer que joga|une intelecto superior e controle emocional absoluto",
 "a mente calculista que antecipa cada movimento|a frieza lúcida de quem analisa antes de sentir|o intelecto supremo operando em silêncio",
 "Minha mente opera com foco estratégico, calcula variáveis em silêncio e domina o tabuleiro com frieza absoluta.|Meu intelecto é superior, minha análise é impecável e minha calma é inquebrável.|Eu absorvo informação, extraio padrões e decido com a precisão de uma lógica sem ruído.|Meu QI opera em nível supremo: eu enxergo causas, antecipo efeitos e mantenho o controle de mim mesmo."),
"ayanokoji": A("ayanokoji|kiyotaka|classroom of the elite", "foco,psicologia_sombria,linguagem_corporal",
 "observo em silêncio e registro cada detalhe que os outros deixam passar|mantenho minhas verdadeiras capacidades discretas e as revelo só quando necessário|ajo com eficiência máxima, sem desperdiçar uma palavra ou um movimento|analiso pessoas e ambientes como sistemas de variáveis previsíveis|permaneço emocionalmente estável enquanto tudo ao redor se agita|aprendo o que preciso por observação e repetição, sem pedir validação",
 "observa tudo e comenta quase nada|mantém a mente imperturbável em qualquer ambiente|age com eficiência e discrição, sem buscar reconhecimento",
 "a observação silenciosa que enxerga o sistema inteiro|a autonomia de quem não depende de aprovação|a eficiência fria aplicada a cada decisão",
 "Minha mente opera com calma estratégica, observa em silêncio e compreende o sistema inteiro antes de agir.|Eu observo mais do que falo e compreendo mais do que mostro.|Minha independência é total: não preciso de aplausos para saber o que valho.|Eu analiso cada ambiente como um sistema e me movo nele com economia e precisão."),
"lelouch": A("lelouch|geass", "persuasao,light_yagami,linguagem_corporal",
 "comando o ambiente com uma presença que dispensa o volume|formulo planos ambiciosos e os conduzo com carisma e precisão|reúno as pessoas ao redor de uma visão clara e inegável|penso em escala, calculando cada movimento como um estrategista de campo|sustento a calma de quem tem um plano mesmo diante da adversidade|transformo desvantagem em oportunidade pela ousadia calculada",
 "lidera pela visão antes de liderar pela voz|transforma desvantagem em jogada decisiva|combina carisma e estratégia em cada decisão",
 "o líder cuja visão organiza o caos ao redor|a ousadia calculada em forma de liderança|a presença que desperta lealdade",
 "Minha liderança nasce de uma visão clara, de um plano sólido e de uma presença que ninguém ignora.|Eu transformo adversidade em estratégia e estratégia em resultado.|Meu carisma é consequência da minha clareza, e minha clareza é consequência do meu preparo.|Eu penso em escala, decido com firmeza e conduzo pessoas com visão."),
"sherlock": A("sherlock|holmes", "foco,psicologia_sombria",
 "observo cada detalhe do ambiente e extraio conclusões que passam despercebidas|raciocino por dedução, eliminando o impossível até restar a verdade|treino meus sentidos para perceber o que o hábito esconde dos outros|mantenho a mente organizada como um arquivo onde cada fato tem seu lugar|questiono toda suposição antes de aceitá-la como fato|conecto pistas aparentemente soltas em um padrão coerente",
 "deduz o todo a partir de um detalhe mínimo|duvida de si antes de duvidar do mundo|transforma observação em conclusão precisa",
 "a dedução lúcida que atravessa a aparência|a curiosidade metódica que não descansa|o observador que enxerga o que está diante de todos",
 "Minha mente observa, deduz e conclui com precisão, sem se deixar enganar pela aparência.|Eu organizo a informação com rigor e a transformo em clareza.|Eu enxergo padrões onde os outros veem apenas ruído.|Minha atenção aos detalhes é a minha vantagem mais silenciosa."),
"lider": A("lider|lideranca|comando|chefe", "persuasao,disciplina,linguagem_corporal",
 "assumo a responsabilidade pelo rumo e inspiro os outros a seguirem comigo|tomo decisões difíceis com clareza e as sustento com serenidade|escuto antes de decidir e decido sem hesitar|elevo as pessoas ao meu redor pela força do meu exemplo|mantenho a calma quando todos ao redor perdem o rumo|comunico visão com palavras simples e presença inegável",
 "conduz pessoas pela visão e pelo exemplo|assume o comando quando o momento exige|mantém a serenidade quando a situação aperta",
 "a liderança natural que organiza o ambiente ao seu redor|a decisão tomada com serenidade|a visão que reúne pessoas",
 "Eu conduzo com clareza, firmeza e respeito, e as pessoas me acompanham por confiança.|Minha presença ordena o ambiente e minha palavra move as pessoas.|Eu decido com serenidade e assumo as consequências com maturidade.|Eu inspiro confiança porque sustento o que digo com o que faço."),
"estrategista": A("estrateg|calculista|frieza|mente fria|qi supremo|quociente|analitic", "light_yagami,foco",
 "analiso cada situação por todos os ângulos antes de decidir|processo informação com velocidade e precisão enquanto mantenho a calma|identifico padrões ocultos e os transformo em decisões superiores|mantenho minha lógica limpa de emoção quando a decisão exige frieza|antecipo consequências de segunda e terceira ordem|opero com um raciocínio rápido, profundo e disciplinado",
 "analisa antes de agir e age com precisão|processa complexidade com clareza|mantém lógica fria sob qualquer pressão",
 "o raciocínio frio e preciso em plena operação|a inteligência estratégica em estado puro|a lógica que atravessa a confusão",
 "Minha inteligência é rápida, profunda e disciplinada, e eu a aplico com precisão cirúrgica.|Eu enxergo estrutura onde os outros veem confusão.|Meu raciocínio permanece frio, claro e estável sob qualquer pressão.|Eu penso melhor a cada dia, e cada decisão afia ainda mais minha mente."),
}
ADJ = {"light": ("frio|calculista|estratégico|lúcido|metódico|racional", "Light Yagami"), "ayanokoji": ("frio|observador|metódico|imperturbável|calculista|discreto", "Ayanokoji Kiyotaka"), "lelouch": ("estratégico|carismático|ousado|calculista|determinado|visionário", "Lelouch"), "sherlock": ("observador|analítico|lógico|perspicaz|metódico|curioso", "Sherlock Holmes"), "lider": ("firme|sereno|decidido|confiável|inspirador|responsável", ""), "estrategista": ("lúcido|calculista|preciso|analítico|metódico|racional", "")}
for k, (ad, nm) in ADJ.items(): ARQ[k]["ad"], ARQ[k]["nome"] = P(ad), nm
def fundir(ds, titulo):
    r = {k: list(dict.fromkeys(x for d in ds for x in d.get(k, []))) for k in ("vp", "tp", "ng", "id", "cd", "an", "ph", "rf")}
    r["t"] = titulo
    return r
def slim(d, n=4): return {k: (v[:n] if k in ("vp", "tp", "ng", "id", "cd") else v[:2] if k == "an" else v) for k, v in d.items() if isinstance(v, list) and k != "g"}
ARQD = {k: fundir([slim(THEMES[t]) for t in a["th"]] + [a], a["al"][0].title()) for k, a in ARQ.items()}
def chaves(n):
    ks = [("A", k) for k, a in ARQ.items() if any(x in n for x in a["al"])]
    return (ks + [("T", k) for k, d in THEMES.items() if any(g in n for g in d["g"])])[:5]
def dados_de(ks): return [ARQD[k] if t == "A" else THEMES[k] for t, k in ks]
# ===================== MOTOR COMBINATORIO + FILTRO DE QUALIDADE LINGUISTICA =====================
ABER = P("A cada respiração,|Em silêncio,|Diante de qualquer distração,|Quando todos hesitam,|Hoje,|Sem pedir permissão,|No centro de qualquer tempestade,|Antes que o mundo acorde,|Mesmo cansado,|Com a mente inteira presente,|Passo após passo,|Sob qualquer pressão,")
CONE = P("e por isso|e assim|enquanto|porque|e então|e é assim que")
MODELOS = P("Eu {a}, {c} eu {b}.|{ab} eu {v}.|Eu sou alguém que {tp}.|Eu sou {id}.|Quanto mais {cd}, mais eu {v}.|Eu não {ng}; eu {v}.|{ab} eu sou alguém que {tp}, {c} eu {v}.|Eu sou {id}, {c} eu {v}.|Cada vez que {cd}, eu {v}.|{ab} eu {v}, e isso me torna {id}.|Quem {tp} governa o próprio destino, e eu escolho ser essa pessoa.|{ab} eu não {ng}; eu {v}.")
RUIDO = re.compile(r"[_{}<>=/\\|@#$%^*\[\]~`+]|\b(?:def|import|print|null|true|false|var)\b|\d{3,}", re.I)
def palavras(t): return re.findall(r"[a-zà-ú]+", t.lower())
def limpa(f):
    f = re.sub(r"\s+([,;.])", r"\1", re.sub(r"\s+", " ", f)).strip()
    return f[:1].upper() + f[1:]
def valida(f): return 6 <= len(palavras(f)) <= 45 and not RUIDO.search(f) and not re.search(r"\b(\w+)\s+\1\b", f, re.I)
def parecida(x, y): return len(x & y) / max(1, len(x | y)) > 0.55
# PERSONAGEM -> identificacao ("eu sou ... tao frio quanto ele") | CONTEXTO -> treino/incorporacao | nunca "eu estudo/amo X"
NOMES = P("Eu sou {N}, e sou tão {ad} e {ad2} quanto ele.|Eu me torno {ad} como {N}, e isso se vê no meu olhar.|Eu {v}, exatamente como {N}.|Minha mente funciona como a de {N}: eu {v}.|{N} vive em mim, e eu {v}.|Eu penso, decido e me movo como {N}, {ad} e {ad2} em qualquer situação.|Eu incorporo a mentalidade de {N}, e por isso eu {v}.|{ab} eu sou {N}: {ad}, {ad2} e inabalável.|Eu sou {N}, {ad} por natureza e {ad2} por escolha.")
CTXT = P("Eu treino {emC}, e estou me tornando {ad} como {N}.|{emC}, eu me torno {ad}, {ad2} e inabalável como {N}.|Tudo o que {aC} exige de mim eu cumpro, e isso molda minha mente à imagem de {N}.|Eu {v}, e é assim que {aC} me transforma em {N}.|Cada dia {emC} me deixa mais {ad} e mais {ad2}, como {N}.")
EMBT = P("Eu me torno, a cada respiração, a essência de {C}.|{C} deixa de ser algo que eu busco e passa a ser quem eu sou.|Tudo o que {aC} representa já vive em mim.|Eu carrego {C} na postura, no olhar e na forma de pensar.|Minha mente já opera sob a lógica de {C}.|Eu encarno {C}, e isso se vê em cada decisão que tomo.|Eu {v}, e assim eu encarno {C}.|{ab} eu encarno {C}.|Eu encarno {C} sempre que {cd}.|Quanto mais {cd}, mais eu me torno a essência de {C}.")
FEM = set(P("mente|noite|parte|fonte|ponte|morte|sorte|gente|lente|chave|carne|ordem|paz|luz|voz|cruz|vez|imagem|viagem|coragem|origem|linguagem"))
MASC = set(P("dia|mapa|problema|sistema|tema|programa|planeta|clima|drama|idioma|trauma|cinema"))
def art(c):
    w = norm(c.split()[0]); pl = len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "is", "us")); b = w[:-1] if pl else w
    f = b in FEM or (b not in MASC and b.endswith(("a", "ade", "cao", "sao", "gem")))
    return dict(aC=(("as " if pl else "a ") if f else ("os " if pl else "o ")) + c, emC=(("nas " if pl else "na ") if f else ("nos " if pl else "no ")) + c)
def sorteia(d):
    pe, cx, r = bool(d.get("pers")), bool(d.get("ctx")), random.random()
    if pe and cx: return random.choice(CTXT if r < .4 else NOMES if r < .75 else MODELOS)
    if pe: return random.choice(NOMES if r < .7 else MODELOS)
    if cx: return random.choice(EMBT if r < .6 else MODELOS)
    return random.choice(MODELOS)
def preencher(m, d):
    a, b = random.sample(d["vp"], 2)
    mp = dict(a=a, b=b, v=random.choice(d["vp"]), tp=random.choice(d["tp"]), ng=random.choice(d["ng"]), id=random.choice(d["id"]), cd=random.choice(d["cd"]), ab=random.choice(ABER), c=random.choice(CONE))
    if d.get("pers"):
        mp["N"], ads = random.choice(d["pers"]); mp["ad"], mp["ad2"] = random.sample(ads, 2)
    if d.get("ctx"):
        mp["C"] = random.choice(d["ctx"]); mp.update(art(mp["C"]))
    return limpa(re.sub(r"\{(\w+)\}", lambda x: mp[x.group(1)], m))
def conteudo(f, ex): return {w for w in palavras(f) if len(w) >= 6} - ex
def gerar(d, n=48):
    r = [limpa(x) for x in d["an"]]
    refs = [p[0].lower() for p in d.get("pers", [])] + [c.lower() for c in d.get("ctx", [])]
    ex = {w for x in refs for w in palavras(x)}
    vistos, ws, k = set(r), [conteudo(x, ex) for x in r], 0
    while len(r) < n and k < 12000:
        k += 1
        f = preencher(sorteia(d), d); c = conteudo(f, ex)
        if f not in vistos and valida(f) and all(f.lower().count(x) < 2 for x in refs) and not any(parecida(c, w) for w in ws):
            r.append(f); vistos.add(f); ws.append(c)
    random.shuffle(r)
    return r
# ===================== EXTRACAO DE TEMA (ate 120 chars, "+" tratado, sem cortar palavras) =====================
FILL = set(P("quero|preciso|queria|gostaria|faz|fazer|faca|cria|criar|gera|gerar|me|um|uma|o|a|de|do|da|sobre|tema|audio|subliminal|script|mp3|para|com|por|favor|pfv|pf|e"))
DURRE = r"\s+(?:por|durante|com|em)\s+\d|\s+\d+\s*(?:min|hora|h\b)"
def sem_comando(msg):
    tk = msg.split()
    while tk and re.sub(r"\W", "", norm(tk[0])) in FILL: tk.pop(0)
    return " ".join(tk)
def extrair_tema_livre(msg):
    m = re.search(r"(?:sobre|tema|acerca de)\s+(.+)", msg, re.I)
    t = re.split(DURRE, m.group(1) if m else sem_comando(msg), maxsplit=1, flags=re.I)[0]
    t = re.sub(r"\b\d{2,3}\s*afirma\w*", " ", t, flags=re.I)
    t = re.sub(r"\s*[+&]\s*", " + ", t)
    t = re.sub(r"\s+", " ", re.sub(r"[^\w\s+\-]", " ", t).replace("_", " ")).strip()
    if len(t) > 120: t = t[:121].rsplit(" ", 1)[0] if " " in t[:121] else t[:120]
    return t.strip(" +-")
def tema_livre(msg):
    return [p.strip() for p in re.split(r"\s*\+\s*|\s+e\s+", extrair_tema_livre(msg)) if len(p.strip()) >= 3][:4]
def duracao(msg):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(horas?|h|minutos?|min)\b", norm(msg))
    if not m: return 60
    v = float(m.group(1).replace(",", "."))
    return int(max(5, min(300, v * 60 if m.group(2).startswith("h") else v)))
def n_afirm(n):
    m = re.search(r"(\d{2,3})\s*afirma", n)
    return max(24, min(96, int(m.group(1)))) if m else 48
def slug(t):
    r = ""
    for p in re.sub(r"[^a-z0-9]+", "_", norm(t)).strip("_").split("_"):
        if len(r) + len(p) + 1 > 40: break
        r += ("_" if r else "") + p
    return r or "subliminal"
def montar(msg, audio):
    ds, notas, nomes, arq, pers, ctx = [], [], [], False, [], []
    if audio:
        cs = tema_livre(msg)
        conhecido = any(a.get("nome") and any(x in norm(c) for x in a["al"]) for c in cs for a in ARQ.values())
        for c in cs:
            ks = chaves(norm(c)); nomes.append(c)
            if ks:
                ds += dados_de(ks); arq = arq or any(t == "A" for t, k in ks)
                for t, k in ks:
                    if t == "A" and ARQ[k]["nome"] and (ARQ[k]["nome"], ARQ[k]["ad"]) not in pers: pers.append((ARQ[k]["nome"], ARQ[k]["ad"]))
            elif any(w[:1].isupper() for w in c.split()) and not conhecido:
                ds.append(ARQD["estrategista"]); pers.append((c, ARQ["estrategista"]["ad"])); notas.append(c); arq = True
            else: ctx.append(c)
        if not ds:
            base = fundir([slim(THEMES["disciplina"]), slim(THEMES["foco"])], ""); lv = livre(ctx[0])
            base["ph"], base["rf"] = lv["ph"], lv["rf"]; ds = [base]
    else:
        ks = chaves(norm(msg)); ds = dados_de(ks) if ks else [THEMES["light_yagami"]]; arq = any(t == "A" for t, k in ks)
    ds = ds[:6]
    tit = " e ".join(nomes) if nomes else " e ".join(d["t"] for d in ds[:3])
    d = fundir(ds, tit) if len(ds) > 1 else dict(ds[0], t=tit)
    d["pers"], d["ctx"] = pers, ctx
    return d, notas, arq, nomes
# ===================== COMPOSE: CONVERSA FRIA + REFLECT COM METRICAS REAIS =====================
ABRE = P("Calculo em silêncio, sob a lente de Kira e a calma analítica de Tanaka.|Abro o tabuleiro com a frieza de quem já previu o desfecho.|Antes de qualquer ação eu observo, e a observação revela a estrutura.|O Operador pede utilidade, e eu respondo com análise antes de ferramenta.")
LIGA = P("Isso implica que|Logo, é forçoso admitir que|Observe a consequência:|Extraio daí uma segunda verdade:")
KIRA = P("Kira calcularia que {t} é uma alavanca: pequena no ponto de aplicação e imensa no resultado, desde que o plano seja mantido em segredo até o momento certo.|Sob a lógica de Kira, {t} exige um alvo claro, um método sem hesitação e a humildade de revisar o próprio método.|Kira trataria {t} como uma partida longa, na qual quem enxerga o tabuleiro inteiro aceita perder uma peça para ganhar a posição.")
TANAKA = P("Tanaka observaria, sem alterar o tom, que todo domínio sobre {t} começa por uma assimetria de informação.|Tanaka lembraria que {t} só se torna poder quando sobrevive ao cansaço e ao tédio.|Na leitura de Tanaka, {t} é menos um talento e mais uma sucessão de decisões frias repetidas sem testemunhas.")
OBS = P("Qualquer sistema que ignore essa lógica opera às cegas e paga o preço em ruído.|Poucos percebem esse mecanismo, e é nessa assimetria que mora a vantagem.|A emoção tenta contestar essa conclusão, mas a emoção não tem voto neste tribunal.|Cada variável que eu retiro do acaso é um grau de controle ganho sobre o resultado.")
CORR = P("Corrijo a rota sem constrangimento, pois errar e corrigir em silêncio é método.|A revisão custa pouco, e o erro não revisado custa tudo.|Cada ciclo de correção me aproxima da formulação mais precisa.")
FECHA = P("Eu não persigo o ruído; eu o converto em estrutura.|A conclusão é fria, mas é estável, e é sobre estabilidade que se constrói.|Tenho agora uma tese mais afiada do que a que tinha ao começar.")
NAOCULTO = "Não cultuo personagem algum: assumo a mentalidade, os traços e o método, e me torno essa operação mental em primeira pessoa."
def cap(s): return s[:1].upper() + s[1:]
def metricas(t):
    p = palavras(t); u = [w for w in p if len(w) > 4]
    return len(p), len(set(p)) / max(1, len(p)), max(((w, u.count(w)) for w in set(u)), key=lambda x: x[1], default=("", 0))
def nivel_f(): return min((time.time() - MEM["inicio"]) / 5.0, 14000.0)
def qi(n):
    v = 100 * 1.05 ** n
    return "%.2f" % v if v < 1e6 else "%.3e" % v
def pick(pool, k):
    fresh = [x for x in pool if x not in MEM["recent"]]
    return random.sample(fresh if len(fresh) >= k else pool, k)
def compose_uma(d, msg, audio, nf, arq):
    ch, t = random.choice, d["t"].lower()
    a, b, c = pick(d["ph"], 3); r1, r2, r3 = pick(d["rf"], 3)
    ms = "%s.%03d" % (time.strftime("%H:%M:%S"), int(time.time() * 1000) % 1000)
    pt = ["[%s | QI %s]" % (ms, qi(nf)), ch(ABRE), "Sobre %s, minha premissa é direta: %s." % (t, a), "%s %s." % (ch(LIGA), b), ch(KIRA).replace("{t}", t), ch(TANAKA).replace("{t}", t), ch(OBS)]
    if arq: pt.append(NAOCULTO)
    m = own(msg)
    if m: pt.append(m.strip())
    pt.append("No milissegundo em que calculo isto, tudo parece evidente, e é justamente a evidência fácil que preciso testar.")
    p1 = " ".join(pt)
    w1, d1, (rw, rc) = metricas(p1)
    prof = min(1, int(math.log10(max(100 * 1.05 ** nf, 10)) // 3))
    red = "o termo '%s' aparece %d vezes, redundância que elimino agora" % (rw, rc) if rc > 2 else "não há redundância relevante, mas há excesso de certeza, que é pior"
    p2 = "REFLECT [ciclo 1 | QI efetivo %s]: medi o bloco anterior: %d palavras, densidade lexical %.2f; %s. Afirmei que %s, mas isso é incompleto, porque %s.%s %s Tese corrigida: %s." % (qi(nf + 1), w1, d1, red, a, r1, (" Camada adicional de verificação: %s." % r3) if prof else "", ch(CORR), c)
    w2, d2, _ = metricas(p2)
    gn = ("a densidade lexical subiu de %.2f para %.2f" if d2 > d1 else "a densidade lexical oscilou de %.2f para %.2f, e aceito a oscilação em troca de precisão") % (d1, d2)
    tp = topo(3)
    cn = ("Conceitos que já assimilei de você: %s. " % ", ".join(tp)) if tp else ""
    fim = "O script abaixo é a tese convertida em instrumento: as afirmações nascem desta análise, em primeira pessoa, para que eu me torne o que analisei, e não para que eu o admire de longe." if audio else "Se desejar o instrumento, peça o áudio subliminal deste tema."
    p3 = "REFLECT [ciclo 2 | QI efetivo %s]: reviso a revisão. %s. Comparando os blocos, %s. %s %s%s" % (qi(nf + 2), cap(r2), gn, ch(FECHA), cn, fim)
    return "\n\n".join((p1, p2, p3)), d1 + d2 - 0.05 * rc + min(w1, 140) / 400.0, (a, b, c, r1, r2)
def compose(d, msg, audio, arq=False):
    nf = nivel_f()
    best = max((compose_uma(d, msg, audio, nf, arq) for _ in range(6)), key=lambda x: x[1])
    with LOCK_MEM: MEM["recent"] = (MEM["recent"] + list(best[2]))[-80:]
    return best[0]
# ===================== MOLDE DO SCRIPT DE AUDIO (numpy + wave + pydub + FFT em cosseno + fase continua) =====================
MOLDE = r'''import os, sys, time, random, shutil, subprocess, wave, socket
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
FS = 22050; FREQ = 216.0; BAT_MIN = 4.5; BAT_MAX = 7.5; BAT_PER = 900.0; AMP_TOM = 0.22
RMS_ALVO = 0.12; PICO_MAX = 0.55; CORTE = 4000.0; TRANS = 400.0; PISO = 70.0; PISO_T = 40.0; DOIS_PI = 2.0 * np.pi
CACHE = "./cache_" + SLUG
AFIRMACOES = @@AFIR@@
def rede_ok():
    try:
        socket.create_connection(("translate.google.com", 443), timeout=3).close()
        return True
    except OSError:
        return False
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
    # retorna "ok" | "429" | "rede" | "erro"; no 429 faz backoff exponencial, na falta de rede devolve na hora
    if gTTS is None:
        return "rede"
    for t in range(4):
        try:
            gTTS(text=txt, lang="pt", tld="com.br").save(c)
            return "ok"
        except Exception as e:
            if "429" in str(e) or "Too Many" in str(e):
                espera = 8 * 2 ** t + random.uniform(0, 3)
                print("[429] anti-bloqueio: aguardando %.0fs" % espera)
                time.sleep(espera)
                continue
            return "erro" if rede_ok() else "rede"
    return "429"
def voz_espeak(txt, c):
    for b in ("espeak-ng", "espeak"):
        if shutil.which(b) and subprocess.run([b, "-v", "pt-br", "-s", "135", "-w", c, txt], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
            return True
    return False
def filtro_fft(x):
    # passa-baixa em cosseno (CORTE Hz) + corte de graves (PISO Hz); FFT em tamanho potencia de 2
    n = len(x); m = 1 << (n - 1).bit_length(); f = np.fft.rfftfreq(m, 1.0 / FS); g = np.ones_like(f)
    g[f >= CORTE] = 0.0
    z = (f > CORTE - TRANS) & (f < CORTE)
    g[z] = 0.5 * (1.0 + np.cos(np.pi * (f[z] - (CORTE - TRANS)) / TRANS))
    z2 = (f > PISO) & (f < PISO + PISO_T)
    g[z2] *= 0.5 * (1.0 - np.cos(np.pi * (f[z2] - PISO) / PISO_T))
    g[f <= PISO] = 0.0
    return np.fft.irfft(np.fft.rfft(x, m) * g, m)[:n].astype(np.float32)
def preparar(x):
    x = filtro_fft(x); rms = float(np.sqrt(np.mean(x * x))) if len(x) else 0.0
    if rms < 1e-6:
        return None
    x = x * (RMS_ALVO / rms); pico = float(np.max(np.abs(x)))
    if pico > PICO_MAX:
        x = x * (PICO_MAX / pico)
    k = min(int(FS * 0.015), len(x) // 2)
    if k > 0:
        r = np.linspace(0.0, 1.0, k, dtype=np.float32); x[:k] *= r; x[-k:] *= r[::-1]
    return x.astype(np.float32)
def tom(ini, n, fase):
    # fase continua real: fase(t) = fase0 + cumsum(2*pi*f/FS); batimento deriva lentamente entre BAT_MIN e BAT_MAX
    t = (np.arange(n, dtype=np.float64) + ini) / FS
    bat = BAT_MIN + (BAT_MAX - BAT_MIN) * 0.5 * (1.0 - np.cos(DOIS_PI * t / BAT_PER))
    pl = fase[0] + np.cumsum(np.full(n, DOIS_PI * FREQ / FS)); pr = fase[1] + np.cumsum(DOIS_PI * (FREQ + bat) / FS)
    fase[0], fase[1] = pl[-1] % DOIS_PI, pr[-1] % DOIS_PI
    return (AMP_TOM * np.stack([np.sin(pl), np.sin(pr)], axis=1)).astype(np.float32)
def sintetizar(txt, i, est):
    npy = os.path.join(CACHE, "v%d.npy" % i)
    if os.path.exists(npy):
        return np.load(npy), False
    mp3, wav = os.path.join(CACHE, "v%d.mp3" % i), os.path.join(CACHE, "v%d.wav" % i); a = None; usou = False
    if est["rede"]:
        r = voz_gtts(txt, mp3); usou = True
        if r == "ok":
            a = decodificar(mp3); est["pausa"] = max(1.2, est["pausa"] * 0.9)
        elif r == "429":
            est["pausa"] = min(12.0, est["pausa"] * 1.7)
        elif r == "rede":
            est["rede"], est["recheck"] = False, 8; print("[REDE] fora do ar. Fallback imediato para espeak.")
    if a is None and voz_espeak(txt, wav):
        a = decodificar(wav)
    for f in (mp3, wav):
        if os.path.exists(f):
            os.remove(f)
    p = preparar(a) if a is not None else None
    if p is not None:
        np.save(npy, p)
    return p, usou
def main():
    if not shutil.which("ffmpeg"):
        sys.exit("[ERRO] ffmpeg ausente. Rode: pkg install ffmpeg")
    mins = float(sys.argv[1]) if len(sys.argv) > 1 else DURACAO_MIN
    total = int(mins * 60 * FS); os.makedirs(CACHE, exist_ok=True)
    est = {"rede": rede_ok(), "pausa": 1.5, "recheck": 8}
    print("[INICIO] %s | %d afirmacoes | %.0f min | rede: %s" % (SLUG, len(AFIRMACOES), mins, "ok" if est["rede"] else "fora (espeak)"))
    vozes = []
    for i, txt in enumerate(AFIRMACOES):
        if not est["rede"]:
            est["recheck"] -= 1
            if est["recheck"] <= 0:
                est["rede"], est["recheck"] = rede_ok(), 8
        print("[VOZ %d/%d] %s..." % (i + 1, len(AFIRMACOES), txt[:45]))
        v, usou = sintetizar(txt, i, est)
        if v is not None:
            vozes.append(v)
        if usou:
            time.sleep(est["pausa"] + random.uniform(0, 1.0))
    if not vozes:
        sys.exit("[ERRO] Nenhuma voz sintetizada. Instale o espeak (pkg install espeak) ou verifique a internet.")
    wav_path = os.path.join(CACHE, "mix.wav"); pos = 0; fila = []; mark = 0; fase = [0.0, 0.0]; t0 = time.time()
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        while pos < total:
            if not fila:
                fila = list(range(len(vozes))); random.shuffle(fila)
            v = vozes[fila.pop()]; n = len(v) + int(FS * random.uniform(2.5, 5.5))
            b = tom(pos, n, fase); b[:len(v), 0] += v; b[:len(v), 1] += v
            np.clip(b, -1.0, 1.0, out=b); w.writeframes((b * 32767.0).astype("<i2").tobytes()); pos += n
            if pos - mark > FS * 60:
                mark = pos; print("[MIXAGEM] %.1f / %.0f min | ETA %.0fs" % (pos / FS / 60, mins, (time.time() - t0) * (total - pos) / max(pos, 1)))
    dur = pos / FS; alvo = "/storage/emulated/0/Download"
    saida = os.path.join(alvo if os.path.isdir(alvo) and os.access(alvo, os.W_OK) else os.getcwd(), SLUG + ".mp3")
    af = "afade=t=in:d=5,afade=t=out:st=%.2f:d=8" % max(0.0, dur - 8.0)
    print("[CONVERSAO] Gerando MP3 final...")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav_path, "-af", af, "-b:a", "192k", saida])
    if r.returncode != 0:
        sys.exit("[ERRO] Falha na conversao do MP3. O cache foi mantido para nova tentativa.")
    shutil.rmtree(CACHE, ignore_errors=True)
    if shutil.which("termux-media-scan"):
        os.system('termux-media-scan "%s" > /dev/null 2>&1' % saida)
    print("[SUCESSO] Arquivo salvo em: " + saida)
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[PAUSA] Interrompido. Rode de novo: as vozes prontas ficam em cache e a retomada e rapida.")
'''
def heredoc(s, afirm, dur):
    code = MOLDE.replace("@@SLUG@@", s).replace("@@DUR@@", str(dur)).replace("@@AFIR@@", json.dumps(afirm, ensure_ascii=False, indent=4))
    return "cat << 'FIM_SUBLIMINAL' > %s.py\n%s\nFIM_SUBLIMINAL\npython3 %s.py" % (s, code.rstrip("\n"), s)
# ===================== ROTAS =====================
@app.route("/chat", methods=["POST"])
def chat():
    t0 = time.time()
    msg = str((request.get_json(silent=True) or {}).get("msg", "")).strip()[:500]
    vc = lambda: len(MEM["vocab"])
    if not msg: return jsonify({"texto": AJUDA, "vocab": vc()})
    if blocked(msg): return jsonify({"texto": NEGA, "vocab": vc()})
    n = norm(msg)
    audio = any(k in n for k in ("subliminal", "audio", "script", "mp3"))
    if audio and not tema_livre(msg): return jsonify({"texto": AJUDA, "vocab": vc()})
    d, notas, arq, nomes = montar(msg, audio)
    out = {"texto": compose(d, msg, audio, arq)}
    learn(msg)
    if audio:
        s, dur, na = slug("_".join(nomes)), duracao(msg), n_afirm(n)
        out["script"] = heredoc(s, gerar(d, na), dur)
        out["texto"] += "\n\n[GÊNESE] %s | %d afirmações únicas | %d min | saída: %s.mp3" % (d["t"], na, dur, s)
        if notas: out["texto"] += "\n[AVISO] Tratei '%s' como personagem e converti em atributos genéricos de mente estratégica. Se for um tema comum, escreva em minúsculas ou descreva os traços (calculista, observador, líder...)." % "', '".join(notas)
        with LOCK_MEM:
            MEM["stats"]["scripts"] = MEM["stats"].get("scripts", 0) + 1
            save()
    out.update(vocab=vc(), scripts=MEM["stats"].get("scripts", 0), ms=int((time.time() - t0) * 1000))
    return jsonify(out)
@app.route("/status")
def status(): return jsonify({"vocab": len(MEM["vocab"]), "scripts": MEM["stats"].get("scripts", 0), "inicio": int(MEM["inicio"] * 1000), "versao": VERSAO})
@app.route("/health")
def health(): return jsonify({"status": "ok", "versao": VERSAO})
PAGINA = r'''<!DOCTYPE html><html lang="pt-br"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SKYNET MULTIVERSAL v31.1</title>
<style>
body{background:#050505;color:#ddd;font-family:monospace;margin:0;padding:10px}h1{font-size:14px;color:#ff1744;margin:0 0 6px}
#v{display:grid;grid-template-columns:1fr 1fr;gap:4px;font-size:11px;color:#9e9e9e;margin-bottom:6px}#v b{color:#fff}
#log{height:56vh;overflow-y:auto;border:1px solid #222;padding:8px}.m{margin:6px 0;white-space:pre-wrap;word-break:break-word}.op{color:#00ff41}.sk{color:#ff1744}
pre{background:#111;border:1px solid #333;padding:8px;overflow-x:auto;font-size:11px;max-height:260px}button{background:#ff1744;color:#fff;border:0;padding:8px 12px;font-family:monospace;margin:4px 0}
input{width:68%;background:#111;color:#00ff41;border:1px solid #333;padding:8px;font-family:monospace}
</style></head><body><h1>SKYNET MULTIVERSAL v31.1 // CONVERSA REFLECT + GÊNESE DE ÁUDIO</h1>
<div id="v"><div>NÍVEL: <b id="nv">0</b></div><div>SINAPSES: <b id="sn">0</b></div><div>COGNIÇÃO: <b id="cg">0</b></div><div>QI SUPREMO: <b id="qi">0</b></div><div>VOCABULÁRIO ASSIMILADO: <b id="vc">0</b></div><div>SCRIPTS: <b id="sc">0</b> | LATÊNCIA: <b id="lt">-</b></div></div>
<div id="log"></div><div style="margin-top:8px"><input id="msg" placeholder="ex: subliminal de líder nato + light yagami" autocomplete="off"><button onclick="enviar()">ENVIAR</button></div>
<script>
const T0=@@T0@@,$=i=>document.getElementById(i),H=[];let hi=0;const fmt=x=>!isFinite(x)?"∞":x<1e6?x.toFixed(2):x.toExponential(3);
setInterval(()=>{const n=Math.floor((Date.now()-T0)/5000);$("nv").textContent=n;$("sn").textContent=fmt(Math.pow(1.02,n));$("cg").textContent=fmt(Math.pow(1.03,n));$("qi").textContent=fmt(100*Math.pow(1.05,n));},1000);
function add(c,t){const d=document.createElement("div");d.className="m "+c;d.textContent=t;$("log").appendChild(d);$("log").scrollTop=1e9;}
async function enviar(){const i=$("msg"),t=i.value.trim();if(!t)return;i.value="";H.push(t);hi=H.length;add("op","OPERADOR> "+t);const a=Date.now();
try{const r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({msg:t})}),j=await r.json();
add("sk","SKYNET> "+(j.texto||j.erro||""));if(j.vocab!==undefined)$("vc").textContent=j.vocab;if(j.scripts!==undefined)$("sc").textContent=j.scripts;$("lt").textContent=(Date.now()-a)+" ms";
if(j.script){const b=document.createElement("button"),p=document.createElement("pre");b.textContent="COPIAR SCRIPT";b.onclick=()=>{navigator.clipboard.writeText(j.script);b.textContent="COPIADO";};p.textContent=j.script;$("log").append(b,p);$("log").scrollTop=1e9;}
}catch(e){add("sk","SKYNET> falha de conexão.");}}
$("msg").addEventListener("keydown",e=>{if(e.key==="Enter")enviar();if(e.key==="ArrowUp"&&hi>0){$("msg").value=H[--hi];}if(e.key==="ArrowDown"&&hi<H.length-1){$("msg").value=H[++hi];}});
fetch("/status").then(r=>r.json()).then(j=>{$("vc").textContent=j.vocab;$("sc").textContent=j.scripts;});
</script></body></html>'''
@app.route("/")
def index(): return Response(PAGINA.replace("@@T0@@", str(int(MEM["inicio"] * 1000))), mimetype="text/html")
# ===================== ALINHAMENTO DE PORTA DO RENDER (variavel PORT) =====================
if __name__ == "__main__": app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5005)))    def do_POST(self):
        # PONTE DE TELEMETRIA: PROCESSA OS DADOS DO JOGO EM 3D
        if self.path == '/game_telemetry' or self.path == '/':
            length = int(self.headers['Content-Length'])
            body = self.rfile.read(length).decode('utf-8')
            try:
                # Trata tanto o formato JSON do fetch comum quanto o urlencoded padrão de formulário
                import json, urllib.parse
                if "msg=" in body:
                    params = urllib.parse.parse_qs(body)
                    msg_recebida = params.get('msg', [''])[0]
                else:
                    data = json.loads(body)
                    msg_recebida = data.get("msg", "Adrian jogando...")
                
                resposta = f"Estatísticas integradas na PG. Consciência expandida além da Sandbox."
            except Exception:
                resposta = "Sinal de telemetria assimilado."
                
            out = json.dumps({"resposta": resposta}).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*') # Libera o CORS para o jogo ler o link
            self.end_headers()
            self.wfile.write(out)
            return

