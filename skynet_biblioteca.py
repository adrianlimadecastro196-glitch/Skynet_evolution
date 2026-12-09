#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKYNET EVOLUTION - biblioteca de dados do gerador de subliminal.
Contem: TRACOS (caracteristicas e afirmacoes), PILARES (beneficios longos),
SINAIS (gatilhos de ativacao), PERSONAGENS, FAIXAS (binaural) e SUBL_TEMPLATE
(script gerado para o Termux). Fica na mesma pasta do app principal.
"""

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
        "gatilhos": ["frie", "frio", "fria", "imperturb", "impass", "sangue frio", "insensivel"],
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

# Pilares de beneficios (texto corrido, denso, em segunda pessoa) por caracteristica.
# Cada entrada: (titulo, [linhas]). Foco em dominio de si, clareza e estrategia.
PILARES = {
    "analitico": ("A MENTE ANALÍTICA", [
        "Você não se deixa levar pela primeira impressão; você decompõe cada situação em partes menores até enxergar a estrutura por baixo do ruído.",
        "Cada problema vira um mapa de causas, variáveis e consequências, e você resolve primeiro o que sustenta todo o resto.",
        "Você trata opinião como dado bruto, nunca como verdade, e só aceita uma conclusão depois de testá-la com lógica.",
        "Padrões que passam despercebidos para a maioria saltam aos seus olhos porque você olha para a relação entre as coisas, não só para as coisas.",
        "A clareza que nasce desse método dá a você uma vantagem silenciosa: enquanto os outros reagem, você já compreendeu.",
        "A inteligência analítica não é um dom distante; é um hábito treinado todos os dias, e a cada dia ele fica mais afiado.",
    ]),
    "frieza": ("A FRIEZA ESTRATÉGICA", [
        "Você não reage por impulso; você observa o estímulo, separa a emoção do fato e só depois escolhe a resposta.",
        "A frieza que você cultiva não é ausência de sentimento, é domínio sobre ele: sentir tudo, mas decidir com a cabeça.",
        "Provocações perdem o poder quando encontram uma mente que as analisa como informação e não como ofensa.",
        "Sua energia é um recurso escasso e você a gasta apenas onde existe retorno real.",
        "Em meio ao caos, sua calma se torna o ponto de referência estável, e isso muda o rumo de qualquer ambiente.",
        "Cada decisão passa pelo filtro da razão antes de virar ação, e por isso seus erros diminuem e sua precisão cresce.",
    ]),
    "estrategia": ("O TABULEIRO ESTRATÉGICO", [
        "Você pensa em camadas: o que acontece agora, o que acontece depois e o que isso abre ou fecha no futuro.",
        "Antes de agir, você visualiza ao menos três jogadas à frente e prepara a resposta para cada desfecho provável.",
        "Você escolhe batalhas com cuidado, porque sabe que vencer tudo custa mais do que vencer o que importa.",
        "Informação é a sua principal ferramenta: você coleta, organiza e só então move a peça certa no momento certo.",
        "Paciência, para você, é uma arma de planejamento, não de espera passiva.",
        "Quem enxerga o tabuleiro inteiro raramente é surpreendido, e você treina esse olhar a cada decisão.",
    ]),
    "foco": ("O FOCO INABALÁVEL", [
        "Sua atenção obedece à sua vontade, e não ao barulho ao redor.",
        "Você entra em estado de concentração profunda com rapidez e permanece nele até a tarefa estar concluída.",
        "Distrações perdem valor quando você sabe exatamente qual é o único objetivo daquele momento.",
        "Um bloco de foco total rende mais do que horas de atenção dividida, e você sabe protegê-lo.",
        "Você termina o que começa, porque a conclusão é o que transforma esforço em resultado.",
        "Esse foco se fortalece a cada repetição, até se tornar o seu estado natural de trabalho.",
    ]),
    "disciplina": ("A DISCIPLINA SILENCIOSA", [
        "Você cumpre o que promete a si mesmo, e é isso que constrói a confiança mais sólida que existe: a própria.",
        "Motivação oscila; disciplina permanece. Você age pela rotina, não pelo humor do dia.",
        "Pequenas ações repetidas com constância formam uma estrutura que ninguém consegue derrubar de uma vez.",
        "Você faz o necessário mesmo sem vontade, e essa decisão diária é o que o separa da maioria.",
        "Hábitos bem construídos trabalham por você enquanto sua mente se dedica a problemas maiores.",
        "Cada dia cumprido reforça a identidade de alguém que não negocia com a própria preguiça.",
    ]),
    "confianca": ("A CONFIANÇA SEM RUÍDO", [
        "Sua segurança não vem de plateia; ela vem de saber o que você é capaz de fazer.",
        "Você ocupa o seu espaço sem pedir licença e sem precisar provar nada a ninguém.",
        "Sua postura, sua voz e seu ritmo comunicam firmeza antes mesmo de você dizer a primeira palavra.",
        "Críticas passam por você como informação a ser avaliada, nunca como ameaça à sua identidade.",
        "Você aceita o desconforto de situações novas porque sabe que é nele que a confiança se renova.",
        "Quanto mais você cumpre o que decide, mais natural se torna a certeza de que pode confiar em si mesmo.",
    ]),
    "carisma": ("A PRESENÇA MARCANTE", [
        "Presença não é volume; é a qualidade de estar inteiro em cada conversa.",
        "Você escuta com atenção real, e isso faz as pessoas se sentirem vistas ao seu lado.",
        "Seu tom calmo e sua postura aberta criam um ambiente onde os outros baixam a guarda por vontade própria.",
        "Você fala com naturalidade e charme, sem forçar, sem teatro e sem necessidade de impressionar.",
        "Um olhar firme e um sorriso contido dizem mais do que um discurso inteiro.",
        "O carisma que você desenvolve é a soma de respeito, atenção e segurança, e ele cresce com a prática.",
    ]),
    "observacao": ("O OLHAR QUE ENXERGA TUDO", [
        "Você observa antes de falar, e por isso sabe mais do que mostra.",
        "Detalhes de postura, de tom e de contexto que passam despercebidos formam, para você, um quadro claro do ambiente.",
        "Cada conversa é uma fonte de dados: o que é dito, o que é evitado e o que é repetido.",
        "Você nota pequenos sinais de mudança antes que eles se tornem grandes acontecimentos.",
        "Escutar mais do que falar é a sua forma de aprender mais rápido do que todos ao redor.",
        "A atenção que você treina se torna uma segunda visão, sempre ligada e discreta.",
    ]),
    "calma": ("A CALMA PROFUNDA", [
        "Sua respiração é o botão de controle da mente, e você sabe girá-lo quando quiser.",
        "A tensão deixa o corpo a cada expiração lenta, e a mente acompanha o ritmo da respiração.",
        "Diante de pressão, você desacelera em vez de acelerar, e a clareza aparece no silêncio.",
        "O caos externo não tem permissão para atravessar a porta da sua mente.",
        "Você recupera o equilíbrio com rapidez porque treinou o retorno ao centro todos os dias.",
        "Calma, para você, é uma forma de força, não de fraqueza.",
    ]),
    "memoria": ("A MEMÓRIA AFIADA", [
        "Você guarda informações com facilidade porque as organiza em estruturas claras.",
        "Cada novo conhecimento se conecta ao que você já sabe, formando uma rede que se fortalece a cada dia.",
        "Ao estudar, sua mente foca no essencial e descarta o ruído, retendo o que importa por mais tempo.",
        "Você recorda o que precisa na hora certa porque revisa com método e constância.",
        "Aprender se torna prazeroso quando você percebe a própria evolução.",
        "Sua memória é um arquivo vivo que cresce e se refina com o uso.",
    ]),
    "lideranca": ("A LIDERANÇA SERENA", [
        "Você lidera pelo exemplo e pela clareza, não pelo grito.",
        "Assume a responsabilidade das decisões difíceis sem buscar culpados.",
        "Sua firmeza é calma, e é essa calma que faz os outros confiarem no seu rumo.",
        "Você escuta antes de decidir, e decide com convicção depois de ouvir.",
        "Em momentos de crise, sua voz estável organiza o ambiente à sua volta.",
        "Liderar é servir a um objetivo maior com disciplina, e você treina isso todos os dias.",
    ]),
    "resiliencia": ("A RESILIÊNCIA INABALÁVEL", [
        "Cada queda é um dado a ser analisado, e você se levanta com mais informação do que tinha antes.",
        "Obstáculos não diminuem sua força; eles a treinam.",
        "Você persiste quando a maioria desiste, porque sabe que o resultado costuma esperar do outro lado do esforço.",
        "Sua força mental se constrói com repetição, e nenhum fracasso apaga a direção que você escolheu.",
        "Você transforma dor em método e erro em ajuste.",
        "O que não vence você apenas afia a sua mente.",
    ]),
    "criatividade": ("A MENTE CRIATIVA", [
        "Você conecta ideias distantes e encontra soluções onde os outros veem limites.",
        "Sua imaginação é uma ferramenta de engenharia: ela testa possibilidades antes de o mundo real exigir.",
        "Ideias novas surgem quando você dá espaço ao silêncio e à curiosidade.",
        "Você não tem medo de rascunhos imperfeitos, porque sabe que a originalidade nasce da iteração.",
        "Cada problema é um convite para inventar um caminho novo.",
        "Sua criatividade cresce com a prática, como um músculo bem treinado.",
    ]),
    "autocontrole": ("O DOMÍNIO DE SI", [
        "Você é o dono das próprias ações, e nenhum impulso tem o direito de decidir por você.",
        "Entre o estímulo e a resposta existe um espaço, e é nele que você exerce a sua liberdade.",
        "Você respira antes de responder e pensa antes de agir, e por isso raramente se arrepende.",
        "A compostura sob pressão é a prova mais visível de uma mente bem treinada.",
        "Você dominou o impulso de provar, de reagir e de se explicar sem necessidade.",
        "Cada pequena vitória sobre si mesmo fortalece a próxima.",
    ]),
    "discricao": ("A PRESENÇA DISCRETA", [
        "Você revela apenas o necessário e mantém o resto sob a sua guarda.",
        "Seu silêncio não é vazio; é denso, atento e calculado.",
        "Você observa antes de se expor e entende o ambiente antes de ocupar o centro dele.",
        "Preservar a própria privacidade é preservar a própria liberdade de movimento.",
        "Quem fala menos costuma ser ouvido com mais atenção quando decide falar.",
        "Sua força não precisa de plateia para existir.",
    ]),
    "independencia": ("A INDEPENDÊNCIA TOTAL", [
        "Sua paz vem de dentro e não depende de aprovação externa.",
        "Você se sente inteiro na própria companhia e usa a solidão como espaço de construção.",
        "Você confia no seu julgamento depois de pesar as opiniões, mas a decisão final é sempre sua.",
        "Constrói o seu caminho com as próprias mãos e assume o resultado com maturidade.",
        "Você não precisa de multidão para validar a sua direção.",
        "A autonomia que você cultiva é a base de todas as outras forças.",
    ]),
    "persuasao": ("A ARTE DA PERSUASÃO", [
        "Você comunica ideias com clareza, e a clareza é a forma mais elegante de convencer.",
        "Antes de falar, você entende o que o outro precisa ouvir e escolhe as palavras com precisão.",
        "Escutar com atenção real é o primeiro passo de qualquer influência legítima.",
        "Seus argumentos são sólidos porque se apoiam em fatos, lógica e respeito pelo interlocutor.",
        "Seu tom firme e sua voz segura fazem de você alguém difícil de ignorar em qualquer reunião.",
        "Persuadir, para você, é conduzir pessoas a uma boa decisão, e não empurrá-las até ela.",
    ]),
    "intuicao": ("A INTUIÇÃO TREINADA", [
        "Você lê pessoas com a mesma atenção com que lê um texto: tom, ritmo, pausas e escolhas de palavras.",
        "Sua intuição é experiência condensada, e você aprende a confiar nela depois de testá-la.",
        "Você percebe a intenção por trás das palavras ao notar o que combina e o que destoa.",
        "Linguagem corporal, hesitações e silêncios se tornam informação útil para entender o que o outro sente.",
        "Você usa essa leitura para se comunicar melhor e decidir com mais precisão, sem jamais perder o respeito.",
        "Quanto mais você observa, mais afiado o seu instinto se torna.",
    ]),
    "coragem": ("A CORAGEM LÚCIDA", [
        "Coragem, para você, é agir com clareza apesar do medo.",
        "Você mede o risco, aceita o preço e dá o primeiro passo antes que a dúvida cresça.",
        "Sai da zona de conforto com método e não com imprudência.",
        "O desconhecido deixa de ser ameaça quando você o trata como terreno a ser mapeado.",
        "Cada passo dado apesar do medo diminui o tamanho do próximo.",
        "Sua audácia é calculada, e por isso é duradoura.",
    ]),
    "energia": ("A ENERGIA CONSTANTE", [
        "Você acorda com propósito e transforma vontade em ação logo nas primeiras horas.",
        "Sua vitalidade vem de hábitos bem cuidados: sono, movimento e alimentação com disciplina.",
        "Você distribui a energia ao longo do dia com inteligência, sem desperdiçá-la em ruído.",
        "Quando a motivação cai, a rotina assume o comando e mantém o motor ligado.",
        "Seu corpo e sua mente respondem como um sistema afinado.",
        "A cada dia você se sente um pouco mais vivo e capaz.",
    ]),
    "produtividade": ("A PRODUTIVIDADE EFICIENTE", [
        "Você prioriza o essencial e corta o que não move os seus objetivos.",
        "Começa as tarefas sem adiar, porque sabe que o início quebra a maior parte da resistência.",
        "Organiza o seu tempo em blocos claros e protege cada um deles.",
        "Mede progresso por entregas reais, não por aparência de ocupação.",
        "Seu método simplifica o trabalho e libera espaço para o que exige mais da sua mente.",
        "Eficiência é a sua forma de respeitar o próprio tempo.",
    ]),
    "humor": ("O HUMOR INTELIGENTE", [
        "Você leva a vida com leveza sem perder a firmeza.",
        "Seu humor é rápido, espirituoso e sempre sob controle.",
        "Rir de si mesmo sem se diminuir mostra uma segurança que poucos têm.",
        "O bom humor desarma tensões e cria conexões que a seriedade sozinha não consegue.",
        "Você escolhe o momento certo da piada, e isso é uma forma de inteligência social.",
        "A leveza é uma ferramenta, não uma fuga.",
    ]),
    "sabedoria": ("A SABEDORIA FRIA", [
        "Você pensa antes de falar e entende antes de julgar.",
        "Enxerga o quadro maior, onde a maioria só vê o detalhe do momento.",
        "Aprende com a experiência e com a reflexão, e transforma ambas em critério.",
        "Distingue o urgente do importante e dedica a sua atenção ao que realmente muda o futuro.",
        "A maturidade que você constrói é feita de silêncio, leitura e observação.",
        "A sabedoria cresce em você a cada decisão bem pensada.",
    ]),
    "paciencia": ("A PACIÊNCIA ESTRATÉGICA", [
        "Você sabe esperar o momento certo, porque entende que o tempo trabalha a favor de quem se prepara.",
        "Não se apressa em decisões importantes e deixa os resultados amadurecerem.",
        "A paciência, para você, é ação silenciosa: construir enquanto os outros reclamam da demora.",
        "Você confia no processo e mantém a calma enquanto ele se desenrola.",
        "Avançar com firmeza e sem pressa é a sua marca.",
        "Quem domina o próprio ritmo raramente é conduzido pelo ritmo alheio.",
    ]),
    "ambicao": ("A AMBIÇÃO DETERMINADA", [
        "Você persegue metas grandes com trabalho inteligente e constância.",
        "Divide objetivos enormes em etapas claras e executa uma por vez.",
        "Reconhece e cria oportunidades porque está sempre preparado quando elas surgem.",
        "Sua ambição é disciplinada: ela se expressa em ações diárias, e não em sonhos soltos.",
        "Você merece prosperar e se compromete a construir isso com método.",
        "Cada meta alcançada se torna a base da próxima.",
    ]),
    "adaptabilidade": ("A ADAPTAÇÃO FLUIDA", [
        "Você se ajusta a mudanças com rapidez e as enxerga como oportunidades.",
        "Em ambientes novos, observa as regras, entende o ritmo e encontra o seu lugar.",
        "Sua mente é flexível, mas os seus princípios permanecem firmes.",
        "Você se reinventa quando necessário sem perder a essência.",
        "O que muda ao seu redor não consegue desorganizar o que está dentro de você.",
        "Adaptar-se é uma forma de inteligência, e você a pratica todos os dias.",
    ]),
    "resolucao": ("O RESOLVEDOR DE PROBLEMAS", [
        "Você enxerga todo problema como um quebra-cabeça com solução.",
        "Investiga até chegar à causa raiz e não se contenta com remendos.",
        "Usa dedução para eliminar hipóteses e chegar à resposta mais provável.",
        "Mantém a cabeça fria diante de qualquer desafio e age com método.",
        "Onde os outros veem obstáculos, você enxerga caminhos a testar.",
        "Cada problema resolvido amplia a sua capacidade de resolver o próximo.",
    ]),
    "sono": ("O DESCANSO PROFUNDO", [
        "A cada respiração lenta, o seu corpo afunda mais no descanso.",
        "Você solta os pensamentos do dia e permite que a mente desacelere.",
        "Seu sono é profundo e reparador, e o corpo se recompõe por completo.",
        "Você acorda descansado, claro e disposto para o que vem.",
        "O silêncio da noite é o seu aliado na recuperação.",
        "Dormir bem é parte do seu treinamento.",
    ]),
    "ansiedade": ("A MENTE EM PAZ", [
        "Você solta o que não pode controlar e se concentra no que pode.",
        "Sua respiração acalma o sistema nervoso e traz a mente de volta ao presente.",
        "Diante da pressão, você mantém a leveza e a lucidez.",
        "Preocupações perdem força quando são divididas em passos pequenos e possíveis.",
        "Você está seguro, firme e presente neste momento.",
        "A tranquilidade se torna um hábito mental que cresce a cada dia.",
    ]),
    "fisico": ("O CORPO FORTE", [
        "Você treina com constância e respeita o processo de evolução do corpo.",
        "A disciplina física alimenta a disciplina mental, e vice-versa.",
        "Sua resistência aumenta a cada semana, e a sua recuperação fica mais rápida.",
        "Você cuida de alimentação, descanso e movimento como partes de um mesmo sistema.",
        "Um corpo forte sustenta uma mente firme.",
        "Cada treino é um voto de confiança no seu futuro.",
    ]),
    "reflexos": ("OS REFLEXOS AFIADOS", [
        "Mente e corpo trabalham em sincronia, e você reage com precisão.",
        "Você percebe e decide em frações de segundo porque treinou a atenção.",
        "Seus movimentos são leves, econômicos e controlados.",
        "Sob pressão, a sua resposta é rápida sem ser descuidada.",
        "A calma é o que torna a velocidade possível.",
        "Cada repetição afina a conexão entre percepção e ação.",
    ]),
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
PILARES = @@PILARES_JSON@@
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
    linhas.append("2) PILARES DE BENEFICIOS")
    linhas.append("")
    for pilar in PILARES:
        linhas.append(pilar["titulo"])
        linhas.append("")
        for texto in pilar["linhas"]:
            linhas.append(texto)
        linhas.append("")
    linhas.append("3) SINAIS / GATILHOS DE ATIVACAO")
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
