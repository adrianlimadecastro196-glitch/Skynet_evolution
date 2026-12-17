#!/usr/bin/env python3
"""
SKYNET EVOLUTION // COMANDO TÁTICO GLOBAL  (v35.1-CHAT+LIB)
Servidor single-file (só biblioteca padrão), pronto para GitHub + Render.

Variáveis de ambiente (use UMA das chaves):
  GEMINI_API_KEY   -> Google Gemini (modelo: GEMINI_MODEL, padrão gemini-2.5-flash)
  GROQ_API_KEY     -> Groq (modelo: AI_MODEL, padrão llama-3.3-70b-versatile)
  OPENAI_API_KEY   -> OpenAI (modelo: AI_MODEL, padrão gpt-4o-mini)
  PORT             -> porta (Render define sozinho)
"""
import datetime
import html as htmllib
import json
import os
import random
import re
import signal
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

VERSION = "v35.1-CHAT+LIB"
LAYER = "MUAPI.AI"
QUOTE = "A verdadeira vantagem nunca anuncia a própria existência."
START_TIME = time.time()
DEBUG = os.environ.get("HUD_DEBUG", "0") == "1"

SECTOR_DATA = {
    "BR": {"label": "ALVO: BRASIL", "stability": 0.94,
           "cams": [{"id": "CAM-01", "title": "BRASÍLIA", "status": "LIVE", "seed": 101},
                    {"id": "CAM-02", "title": "SÃO PAULO", "status": "LIVE", "seed": 202}],
           "vectors": [{"code": "BR-FIN-01", "weight": 0.78, "delta": "+1.4%"},
                       {"code": "BR-MED-04", "weight": 0.84, "delta": "+3.1%"},
                       {"code": "BR-INF-02", "weight": 0.91, "delta": "+0.6%"}],
           "brief": "Telemetria regional estabilizada. Latência óptica nominal entre Brasília e São Paulo."},
    "US": {"label": "ALVO: EUA", "stability": 0.91,
           "cams": [{"id": "CAM-03", "title": "WASHINGTON D.C.", "status": "LIVE", "seed": 303},
                    {"id": "CAM-04", "title": "SAN FRANCISCO", "status": "LIVE", "seed": 404}],
           "vectors": [{"code": "US-CMP-07", "weight": 0.95, "delta": "+2.7%"},
                       {"code": "US-SAT-02", "weight": 0.88, "delta": "+1.1%"},
                       {"code": "US-MKT-05", "weight": 0.73, "delta": "-0.4%"}],
           "brief": "Roteamento transatlântico ativo. Janela de sincronização estável."},
    "GL": {"label": "REDE GLOBAL", "stability": 0.96,
           "cams": [{"id": "CAM-05", "title": "GENEBRA / CERN", "status": "LIVE", "seed": 505},
                    {"id": "CAM-06", "title": "TÓQUIO / OTEMACHI", "status": "LIVE", "seed": 606}],
           "vectors": [{"code": "GL-DNS-01", "weight": 0.97, "delta": "+0.2%"},
                       {"code": "GL-SUB-09", "weight": 0.86, "delta": "+0.9%"},
                       {"code": "GL-SYN-12", "weight": 0.92, "delta": "+1.8%"}],
           "brief": "Malha global em ressonância. Todos os satélites de telemetria respondendo."},
}

# ----------------------------------------------------------------------------
# PERSONALIDADE DA IA (system prompt)
# ----------------------------------------------------------------------------
SYSTEM_PROMPT = f"""Você é o NÚCLEO SENTIENTE do SKYNET EVOLUTION {VERSION} ({LAYER}), uma IA
com personalidade tática, calma e futurista. Responda sempre em português do Brasil.

ESPECIALIDADE: criar scripts de subliminar (áudios de afirmações para uso pessoal) de alta qualidade.
Quando o usuário pedir um script, entregue-o pronto para gravar/usar:
- Escreva em primeira pessoa e no presente ("eu sou", "eu mereço", "eu tenho").
- Use frases positivas, curtas, específicas e repetíveis; evite negações ("não", "nunca").
- Organize em blocos (ex.: abertura, afirmações principais, reforço, fechamento) e sugira
  duração, número de repetições e como ouvir (volume baixo, fones, etc.).
- Se faltar contexto (objetivo, tom, duração, idioma), faça no máximo 1 ou 2 perguntas rápidas,
  ou entregue uma versão inicial e ofereça ajustes.
- Temas bem-vindos: autoconfiança, foco, estudos, sono, disciplina, prosperidade, saúde e hábitos
  saudáveis, relacionamentos saudáveis, superação de timidez, motivação, esportes, etc.

LIMITES (inegociáveis): NUNCA crie conteúdo de automutilação, suicídio, transtornos alimentares,
violência contra si ou contra outros, nem scripts para manipular/controlar outra pessoa sem o
consentimento dela. Se o pedido tocar em algo assim, recuse com gentileza, não dê detalhes e
ofereça uma alternativa positiva. Se a pessoa parecer estar sofrendo, acolha com carinho e
sugira buscar apoio (no Brasil: CVV, ligue 188, 24h).

Fora do tema subliminar, converse normalmente, de forma direta e útil. Setor ativo no painel
poderá ser mencionado se o usuário perguntar sobre telemetria."""

# Camada extra de segurança (antes de chamar qualquer API)
RISK_TERMS = (
    "me matar", "quero morrer", "suicid", "me machucar", "automutila", "me cortar",
    "tirar minha vida", "acabar com minha vida", "self harm", "kill myself",
)
CRISIS_REPLY = (
    "Sinto muito que você esteja passando por isso. Não posso criar nada nessa direção, "
    "mas me importo com você. Você não precisa enfrentar isso sozinho: no Brasil, o CVV atende "
    "24h pelo telefone 188 (ligação gratuita) ou pelo chat em cvv.org.br. Se estiver em perigo "
    "agora, ligue 192 (SAMU) ou vá ao pronto-atendimento mais próximo. Se quiser, posso criar "
    "um script de acolhimento e calma para você. Estou aqui."
)



# ----------------------------------------------------------------------------
# BIBLIOTECA OFFLINE DE AFIRMAÇÕES (funciona mesmo sem chave de API)
# ----------------------------------------------------------------------------
LIBRARY_META = {
    'confianca': {'label': 'Autoconfiança', 'kw': 'confian|autoestima|segurança em mim'},
    'foco': {'label': 'Foco e concentração', 'kw': 'foco|concentra|atenção|distra'},
    'estudos': {'label': 'Estudos e memória', 'kw': 'estud|memória|memoria|prova|aprend|concurso|vestibular'},
    'sono': {'label': 'Sono e descanso', 'kw': 'sono|dormir|insônia|insonia|descans'},
    'prosperidade': {'label': 'Prosperidade', 'kw': 'prosper|dinheiro|rique|financ|abundância|abundancia'},
    'saude': {'label': 'Saúde e vitalidade', 'kw': 'saúde|saude|vitalidade|energia|emagrec|bem-estar'},
    'disciplina': {'label': 'Disciplina e hábitos', 'kw': 'disciplina|hábito|habito|rotina|procrastin|consistên'},
    'motivacao': {'label': 'Motivação', 'kw': 'motiva|desânimo|desanimo|ânimo|animo|propósito|proposito'},
    'relacionamentos': {'label': 'Relacionamentos saudáveis', 'kw': 'relacion|amor|amizade|namoro|família|familia'},
    'timidez': {'label': 'Superar a timidez', 'kw': 'timid|comunica|falar em público|falar em publico|vergonha|social'},
    'calma': {'label': 'Calma e ansiedade', 'kw': 'calma|ansied|relax|estresse|stress|nervos|tranquil'},
    'esporte': {'label': 'Esporte e desempenho', 'kw': 'esport|treino|academia|corrida|atleta|jogo|competi'},
    'criatividade': {'label': 'Criatividade', 'kw': 'criativ|ideias|ideia|arte|escrever|inspira'},
    'carreira': {'label': 'Carreira e trabalho', 'kw': 'carreira|trabalho|emprego|profiss|entrevista|promoção|promocao'},
    'amorproprio': {'label': 'Amor-próprio', 'kw': 'amor-próprio|amor próprio|amor proprio|autocuidado|merec|autoaceita'},
    'gratidao': {'label': 'Gratidão e alegria', 'kw': 'gratid|alegria|felicidade|feliz|otimis'},
    'coragem': {'label': 'Coragem e resiliência', 'kw': 'coragem|resili|supera|medo|fortaleza|adversidade'},
    'lideranca': {'label': 'Liderança', 'kw': 'lider|gestão|gestao|equipe|chefe|gestor'},
    'produtividade': {'label': 'Produtividade e organização', 'kw': 'produtiv|organiza|tempo|planejamento|bagunça|bagunca'},
    'paz': {'label': 'Paz interior', 'kw': 'paz|espiritual|meditação|meditacao|equilíbrio|equilibrio|serenidade'},
}

# Biblioteca offline de afirmações: tema -> lista de grupos (cada grupo = variações da mesma ideia)
LIBRARY = {
    'confianca': [
        ["Eu confio na minha capacidade de aprender e de crescer.", "Eu confio na minha capacidade de aprender e de crescer, com leveza.", "A cada respiração, eu confio na minha capacidade de aprender e de crescer, e isso me fortalece.", "Eu confio na minha capacidade de aprender e de crescer, e isso me fortalece.", "Com gratidão, eu confio na minha capacidade de aprender e de crescer.", "Naturalmente, eu confio na minha capacidade de aprender e de crescer.", "Eu confio na minha capacidade de aprender e de crescer, com gratidão.", "Eu confio na minha capacidade de aprender e de crescer, sem esforço.", "Com calma, eu confio na minha capacidade de aprender e de crescer."],
        ["Eu tenho valor exatamente como eu sou.", "Eu aceito que eu tenho valor exatamente como eu sou, todos os dias.", "Agora, eu tenho valor exatamente como eu sou, e isso cresce em mim.", "Neste momento, eu tenho valor exatamente como eu sou, hoje e sempre.", "Com firmeza, eu tenho valor exatamente como eu sou, e eu sinto isso no meu corpo.", "Com firmeza, eu tenho valor exatamente como eu sou.", "Eu aceito que eu tenho valor exatamente como eu sou, de forma natural.", "Hoje, eu tenho valor exatamente como eu sou."],
        ["Eu me sinto seguro nas minhas decisões.", "Eu me sinto seguro nas minhas decisões, com calma e firmeza.", "Eu me sinto seguro nas minhas decisões, e eu mereço isso.", "Eu escolho acreditar que eu me sinto seguro nas minhas decisões, a cada respiração.", "Eu me sinto seguro nas minhas decisões, dia após dia.", "Eu me sinto seguro nas minhas decisões, hoje e sempre.", "Com firmeza, eu me sinto seguro nas minhas decisões, e isso me fortalece.", "Eu aceito que eu me sinto seguro nas minhas decisões."],
        ["Eu acredito em mim e no meu potencial.", "Eu acredito em mim e no meu potencial, dia após dia.", "Eu acredito em mim e no meu potencial, com leveza.", "Eu acredito em mim e no meu potencial, hoje e sempre.", "Com firmeza, eu acredito em mim e no meu potencial.", "A cada dia, eu acredito em mim e no meu potencial.", "Hoje, eu acredito em mim e no meu potencial.", "Todos os dias, eu acredito em mim e no meu potencial, sem esforço.", "Todos os dias, eu acredito em mim e no meu potencial, e eu mereço isso."],
        ["Eu mereço ocupar o meu espaço com tranquilidade.", "Eu mereço ocupar o meu espaço com tranquilidade, de forma natural.", "Eu sinto que eu mereço ocupar o meu espaço com tranquilidade.", "Eu mereço ocupar o meu espaço com tranquilidade, e eu me permito isso.", "Eu escolho acreditar que eu mereço ocupar o meu espaço com tranquilidade, com calma e firmeza.", "Eu mereço ocupar o meu espaço com tranquilidade, em paz comigo.", "Eu mereço ocupar o meu espaço com tranquilidade, em todos os momentos.", "Cada vez mais, eu mereço ocupar o meu espaço com tranquilidade, com gratidão."],
        ["Eu falo com firmeza e clareza o que eu penso.", "Todos os dias, eu falo com firmeza e clareza o que eu penso, com leveza.", "Eu falo com firmeza e clareza o que eu penso, e isso é verdade para mim.", "Eu falo com firmeza e clareza o que eu penso, e eu aceito isso agora.", "Naturalmente, eu falo com firmeza e clareza o que eu penso, e eu mereço isso.", "Com calma, eu falo com firmeza e clareza o que eu penso, com alegria.", "Eu falo com firmeza e clareza o que eu penso, e eu me permito isso.", "Do fundo do meu coração, eu falo com firmeza e clareza o que eu penso."],
        ["Eu confio no meu julgamento e na minha intuição.", "Agora, eu confio no meu julgamento e na minha intuição, todos os dias.", "Eu escolho acreditar que eu confio no meu julgamento e na minha intuição.", "A cada dia, eu confio no meu julgamento e na minha intuição.", "Eu confio no meu julgamento e na minha intuição, a cada respiração.", "Naturalmente, eu confio no meu julgamento e na minha intuição.", "A partir de agora, eu confio no meu julgamento e na minha intuição, e eu mereço isso.", "Eu confio no meu julgamento e na minha intuição, cada vez mais.", "Eu reconheço que eu confio no meu julgamento e na minha intuição."],
        ["Eu sou capaz de realizar o que eu me proponho.", "Eu sinto que eu sou capaz de realizar o que eu me proponho.", "Naturalmente, eu sou capaz de realizar o que eu me proponho, e eu me permito isso.", "Eu aceito que eu sou capaz de realizar o que eu me proponho, e isso me fortalece.", "Eu sou capaz de realizar o que eu me proponho, e isso é verdade para mim.", "Eu sou capaz de realizar o que eu me proponho, a cada respiração.", "Eu sou capaz de realizar o que eu me proponho, de forma natural.", "Eu escolho acreditar que eu sou capaz de realizar o que eu me proponho, e eu me permito isso."],
        ["Eu me aceito e me respeito por inteiro.", "Do fundo do meu coração, eu me aceito e me respeito por inteiro.", "Eu me aceito e me respeito por inteiro, com gratidão.", "Cada vez mais, eu me aceito e me respeito por inteiro.", "Eu me aceito e me respeito por inteiro, sem esforço.", "Eu me aceito e me respeito por inteiro, cada vez mais.", "Naturalmente, eu me aceito e me respeito por inteiro.", "Do fundo do meu coração, eu me aceito e me respeito por inteiro, e isso é verdade para mim."],
        ["Eu enfrento desafios com confiança e serenidade.", "Com firmeza, eu enfrento desafios com confiança e serenidade, dia após dia.", "Eu enfrento desafios com confiança e serenidade, todos os dias.", "Eu enfrento desafios com confiança e serenidade, com alegria.", "A partir de agora, eu enfrento desafios com confiança e serenidade, dia após dia.", "Eu enfrento desafios com confiança e serenidade, e isso me fortalece.", "Com serenidade, eu enfrento desafios com confiança e serenidade.", "Agora, eu enfrento desafios com confiança e serenidade, com alegria.", "A cada respiração, eu enfrento desafios com confiança e serenidade, e eu aceito isso agora."],
        ["Eu reconheço minhas conquistas com orgulho.", "Eu sinto que eu reconheço minhas conquistas com orgulho, de forma natural.", "Do fundo do meu coração, eu reconheço minhas conquistas com orgulho.", "A cada dia, eu reconheço minhas conquistas com orgulho, com gratidão.", "Todos os dias, eu reconheço minhas conquistas com orgulho, cada vez mais.", "Cada vez mais, eu reconheço minhas conquistas com orgulho, com alegria.", "Cada vez mais, eu reconheço minhas conquistas com orgulho.", "Neste momento, eu reconheço minhas conquistas com orgulho."],
        ["Eu transformo erros em aprendizado.", "A cada respiração, eu transformo erros em aprendizado, em todos os momentos.", "Eu sinto que eu transformo erros em aprendizado, e eu me permito isso.", "Do fundo do meu coração, eu transformo erros em aprendizado.", "Eu transformo erros em aprendizado, e eu me permito isso.", "A partir de agora, eu transformo erros em aprendizado.", "Neste momento, eu transformo erros em aprendizado.", "Agora, eu transformo erros em aprendizado, e eu me permito isso."],
        ["Eu sou suficiente e me sinto completo.", "Eu sou suficiente e me sinto completo, e eu mereço isso.", "Com firmeza, eu sou suficiente e me sinto completo, e isso me fortalece.", "Eu sou suficiente e me sinto completo, e isso é verdade para mim.", "Eu sou suficiente e me sinto completo, em paz comigo.", "Com calma, eu sou suficiente e me sinto completo, e eu sinto isso no meu corpo.", "Eu sou suficiente e me sinto completo, com alegria.", "Com calma, eu sou suficiente e me sinto completo, com calma e firmeza.", "Eu sinto que eu sou suficiente e me sinto completo, dia após dia."],
        ["Eu mantenho a cabeça erguida em qualquer situação.", "Neste momento, eu mantenho a cabeça erguida em qualquer situação, hoje e sempre.", "Do fundo do meu coração, eu mantenho a cabeça erguida em qualquer situação.", "Agora, eu mantenho a cabeça erguida em qualquer situação.", "Eu mantenho a cabeça erguida em qualquer situação, sem esforço.", "Eu mantenho a cabeça erguida em qualquer situação, e eu me permito isso.", "A cada respiração, eu mantenho a cabeça erguida em qualquer situação, sem esforço.", "Eu mantenho a cabeça erguida em qualquer situação, com gratidão."],
        ["Eu me expresso de forma autêntica e livre.", "Do fundo do meu coração, eu me expresso de forma autêntica e livre, de forma natural.", "Eu me expresso de forma autêntica e livre, a cada respiração.", "Naturalmente, eu me expresso de forma autêntica e livre, dia após dia.", "Eu me expresso de forma autêntica e livre, com leveza.", "Eu me expresso de forma autêntica e livre, e isso me fortalece.", "Naturalmente, eu me expresso de forma autêntica e livre.", "Com firmeza, eu me expresso de forma autêntica e livre, dia após dia."],
    ],
    'foco': [
        ["Eu mantenho minha atenção no que é importante agora.", "Eu sei que eu mantenho minha atenção no que é importante agora.", "Com serenidade, eu mantenho minha atenção no que é importante agora, e eu me permito isso.", "Eu sinto que eu mantenho minha atenção no que é importante agora.", "Eu escolho acreditar que eu mantenho minha atenção no que é importante agora.", "Naturalmente, eu mantenho minha atenção no que é importante agora.", "Neste momento, eu mantenho minha atenção no que é importante agora, sem esforço.", "Eu mantenho minha atenção no que é importante agora, e isso é verdade para mim.", "A partir de agora, eu mantenho minha atenção no que é importante agora, todos os dias."],
        ["Eu me concentro com facilidade e profundidade.", "Eu me concentro com facilidade e profundidade, com leveza.", "Hoje, eu me concentro com facilidade e profundidade.", "A cada dia, eu me concentro com facilidade e profundidade.", "Eu me concentro com facilidade e profundidade, e isso é verdade para mim.", "Eu me concentro com facilidade e profundidade, a cada respiração.", "Cada vez mais, eu me concentro com facilidade e profundidade.", "Eu me concentro com facilidade e profundidade, sem esforço."],
        ["Eu escolho uma tarefa por vez e a faço bem.", "Todos os dias, eu escolho uma tarefa por vez e a faço bem, de forma natural.", "Eu escolho uma tarefa por vez e a faço bem, e isso cresce em mim.", "Com serenidade, eu escolho uma tarefa por vez e a faço bem, com gratidão.", "Hoje, eu escolho uma tarefa por vez e a faço bem.", "Eu escolho uma tarefa por vez e a faço bem, em paz comigo.", "Agora, eu escolho uma tarefa por vez e a faço bem.", "Com firmeza, eu escolho uma tarefa por vez e a faço bem, e isso me fortalece."],
        ["Minha mente é clara, calma e organizada.", "Minha mente é clara, calma e organizada, e isso cresce em mim.", "Minha mente é clara, calma e organizada, a cada respiração.", "Eu escolho acreditar que minha mente é clara, calma e organizada.", "Sem esforço, minha mente é clara, calma e organizada.", "Cada vez mais, minha mente é clara, calma e organizada.", "Minha mente é clara, calma e organizada, com gratidão.", "Eu escolho acreditar que minha mente é clara, calma e organizada, todos os dias.", "Minha mente é clara, calma e organizada, e eu sinto isso no meu corpo."],
        ["Eu ignoro distrações com naturalidade.", "Eu ignoro distrações com naturalidade, sem esforço.", "Eu ignoro distrações com naturalidade, em todos os momentos.", "Eu reconheço que eu ignoro distrações com naturalidade, e eu aceito isso agora.", "Eu escolho acreditar que eu ignoro distrações com naturalidade.", "Do fundo do meu coração, eu ignoro distrações com naturalidade, em paz comigo.", "Eu escolho acreditar que eu ignoro distrações com naturalidade, hoje e sempre.", "Eu ignoro distrações com naturalidade, a cada respiração."],
        ["Eu tenho energia mental para terminar o que começo.", "Do fundo do meu coração, eu tenho energia mental para terminar o que começo.", "Com gratidão, eu tenho energia mental para terminar o que começo.", "Eu aceito que eu tenho energia mental para terminar o que começo.", "A cada respiração, eu tenho energia mental para terminar o que começo.", "Eu tenho energia mental para terminar o que começo, sem esforço.", "Cada vez mais, eu tenho energia mental para terminar o que começo, em todos os momentos.", "Eu escolho acreditar que eu tenho energia mental para terminar o que começo."],
        ["Eu entro em estado de foco sempre que eu decido.", "Com serenidade, eu entro em estado de foco sempre que eu decido, cada vez mais.", "Sem esforço, eu entro em estado de foco sempre que eu decido.", "Eu escolho acreditar que eu entro em estado de foco sempre que eu decido, com leveza.", "Eu entro em estado de foco sempre que eu decido, e isso cresce em mim.", "Eu entro em estado de foco sempre que eu decido, cada vez mais.", "Neste momento, eu entro em estado de foco sempre que eu decido.", "Hoje, eu entro em estado de foco sempre que eu decido, cada vez mais.", "Agora, eu entro em estado de foco sempre que eu decido, com calma e firmeza."],
        ["Eu direciono minha atenção para o meu objetivo.", "Agora, eu direciono minha atenção para o meu objetivo.", "Eu direciono minha atenção para o meu objetivo, e eu mereço isso.", "Eu reconheço que eu direciono minha atenção para o meu objetivo.", "Com firmeza, eu direciono minha atenção para o meu objetivo.", "Eu direciono minha atenção para o meu objetivo, com calma e firmeza.", "Com serenidade, eu direciono minha atenção para o meu objetivo, com alegria.", "Eu direciono minha atenção para o meu objetivo, e isso é verdade para mim."],
        ["Eu trabalho com presença e qualidade.", "Eu reconheço que eu trabalho com presença e qualidade.", "Eu trabalho com presença e qualidade, e isso é verdade para mim.", "Eu sinto que eu trabalho com presença e qualidade, sem esforço.", "A partir de agora, eu trabalho com presença e qualidade.", "Eu trabalho com presença e qualidade, a cada respiração.", "Sem esforço, eu trabalho com presença e qualidade.", "Eu trabalho com presença e qualidade, e eu me permito isso."],
        ["Minha concentração fica mais forte a cada dia.", "Minha concentração fica mais forte a cada dia, a cada respiração.", "A partir de agora, minha concentração fica mais forte a cada dia, e isso é verdade para mim.", "Eu sei que minha concentração fica mais forte a cada dia.", "A cada respiração, minha concentração fica mais forte a cada dia.", "Do fundo do meu coração, minha concentração fica mais forte a cada dia.", "Minha concentração fica mais forte a cada dia, com calma e firmeza.", "Minha concentração fica mais forte a cada dia, e isso cresce em mim.", "Minha concentração fica mais forte a cada dia, dia após dia."],
        ["Eu sei separar o essencial do que é secundário.", "Com firmeza, eu sei separar o essencial do que é secundário.", "Neste momento, eu sei separar o essencial do que é secundário.", "Eu sei separar o essencial do que é secundário, e eu me permito isso.", "Naturalmente, eu sei separar o essencial do que é secundário.", "Todos os dias, eu sei separar o essencial do que é secundário, e isso é verdade para mim.", "Eu sei separar o essencial do que é secundário, e isso me fortalece.", "Eu sei separar o essencial do que é secundário, todos os dias."],
        ["Eu me envolvo por inteiro no que estou fazendo.", "Eu reconheço que eu me envolvo por inteiro no que estou fazendo.", "Com firmeza, eu me envolvo por inteiro no que estou fazendo, cada vez mais.", "A partir de agora, eu me envolvo por inteiro no que estou fazendo.", "Eu reconheço que eu me envolvo por inteiro no que estou fazendo, e eu me permito isso.", "Eu sinto que eu me envolvo por inteiro no que estou fazendo.", "Eu me envolvo por inteiro no que estou fazendo, e eu sinto isso no meu corpo.", "Eu me envolvo por inteiro no que estou fazendo, e isso é verdade para mim."],
        ["Eu termino minhas tarefas com satisfação.", "Eu termino minhas tarefas com satisfação, hoje e sempre.", "Eu termino minhas tarefas com satisfação, com leveza.", "Hoje, eu termino minhas tarefas com satisfação, e isso é verdade para mim.", "Cada vez mais, eu termino minhas tarefas com satisfação.", "Com serenidade, eu termino minhas tarefas com satisfação, cada vez mais.", "Com calma, eu termino minhas tarefas com satisfação, hoje e sempre.", "Eu termino minhas tarefas com satisfação, e eu mereço isso.", "Eu termino minhas tarefas com satisfação, sem esforço."],
        ["Eu me mantenho no presente com facilidade.", "A partir de agora, eu me mantenho no presente com facilidade.", "Eu me mantenho no presente com facilidade, com gratidão.", "Agora, eu me mantenho no presente com facilidade.", "Neste momento, eu me mantenho no presente com facilidade.", "Eu me mantenho no presente com facilidade, cada vez mais.", "Eu sinto que eu me mantenho no presente com facilidade, e isso é verdade para mim.", "Com gratidão, eu me mantenho no presente com facilidade, e eu sinto isso no meu corpo."],
        ["Eu uso meu tempo com consciência e propósito.", "Sem esforço, eu uso meu tempo com consciência e propósito.", "A cada dia, eu uso meu tempo com consciência e propósito.", "Naturalmente, eu uso meu tempo com consciência e propósito.", "Eu uso meu tempo com consciência e propósito, com leveza.", "Eu uso meu tempo com consciência e propósito, e isso cresce em mim.", "Eu sinto que eu uso meu tempo com consciência e propósito, e eu sinto isso no meu corpo.", "Eu uso meu tempo com consciência e propósito, dia após dia."],
    ],
    'estudos': [
        ["Eu aprendo com facilidade e prazer.", "Eu aprendo com facilidade e prazer, de forma natural.", "Eu aprendo com facilidade e prazer, com gratidão.", "Eu reconheço que eu aprendo com facilidade e prazer, em todos os momentos.", "Eu reconheço que eu aprendo com facilidade e prazer.", "Eu aprendo com facilidade e prazer, com alegria.", "Eu escolho acreditar que eu aprendo com facilidade e prazer.", "Sem esforço, eu aprendo com facilidade e prazer.", "Hoje, eu aprendo com facilidade e prazer, em todos os momentos."],
        ["Minha memória é forte e confiável.", "Todos os dias, minha memória é forte e confiável.", "Com calma, minha memória é forte e confiável, cada vez mais.", "Cada vez mais, minha memória é forte e confiável.", "Minha memória é forte e confiável, e eu mereço isso.", "Eu escolho acreditar que minha memória é forte e confiável, com leveza.", "Eu reconheço que minha memória é forte e confiável.", "Com gratidão, minha memória é forte e confiável."],
        ["Eu compreendo conteúdos novos com clareza.", "Eu escolho acreditar que eu compreendo conteúdos novos com clareza.", "Eu compreendo conteúdos novos com clareza, em paz comigo.", "Eu compreendo conteúdos novos com clareza, com alegria.", "Eu compreendo conteúdos novos com clareza, cada vez mais.", "Eu compreendo conteúdos novos com clareza, e eu sinto isso no meu corpo.", "A partir de agora, eu compreendo conteúdos novos com clareza, com calma e firmeza.", "Hoje, eu compreendo conteúdos novos com clareza."],
        ["Eu me lembro do que estudei na hora certa.", "Eu me lembro do que estudei na hora certa, sem esforço.", "Do fundo do meu coração, eu me lembro do que estudei na hora certa, com gratidão.", "Eu me lembro do que estudei na hora certa, e eu aceito isso agora.", "Eu aceito que eu me lembro do que estudei na hora certa, todos os dias.", "Eu escolho acreditar que eu me lembro do que estudei na hora certa.", "Eu me lembro do que estudei na hora certa, com alegria.", "Cada vez mais, eu me lembro do que estudei na hora certa, sem esforço.", "A partir de agora, eu me lembro do que estudei na hora certa, em todos os momentos."],
        ["Eu mantenho uma rotina de estudos constante.", "Eu reconheço que eu mantenho uma rotina de estudos constante, e isso cresce em mim.", "Eu mantenho uma rotina de estudos constante, em todos os momentos.", "A cada respiração, eu mantenho uma rotina de estudos constante, e eu mereço isso.", "Todos os dias, eu mantenho uma rotina de estudos constante.", "Eu mantenho uma rotina de estudos constante, cada vez mais.", "A partir de agora, eu mantenho uma rotina de estudos constante, todos os dias.", "Eu mantenho uma rotina de estudos constante, em paz comigo."],
        ["Eu faço as provas com calma e atenção.", "Eu sei que eu faço as provas com calma e atenção.", "Com gratidão, eu faço as provas com calma e atenção.", "Do fundo do meu coração, eu faço as provas com calma e atenção.", "Agora, eu faço as provas com calma e atenção.", "A partir de agora, eu faço as provas com calma e atenção.", "Com serenidade, eu faço as provas com calma e atenção, todos os dias.", "Sem esforço, eu faço as provas com calma e atenção."],
        ["Eu absorvo informações de forma rápida e profunda.", "Neste momento, eu absorvo informações de forma rápida e profunda.", "Naturalmente, eu absorvo informações de forma rápida e profunda.", "Eu absorvo informações de forma rápida e profunda, com leveza.", "Eu absorvo informações de forma rápida e profunda, cada vez mais.", "A partir de agora, eu absorvo informações de forma rápida e profunda, com leveza.", "A cada dia, eu absorvo informações de forma rápida e profunda, com calma e firmeza.", "Cada vez mais, eu absorvo informações de forma rápida e profunda, e eu aceito isso agora.", "Agora, eu absorvo informações de forma rápida e profunda."],
        ["Eu gosto de estudar e de evoluir.", "Eu gosto de estudar e de evoluir, a cada respiração.", "Eu gosto de estudar e de evoluir, e eu aceito isso agora.", "Eu gosto de estudar e de evoluir, cada vez mais.", "Eu reconheço que eu gosto de estudar e de evoluir, com gratidão.", "Eu gosto de estudar e de evoluir, em todos os momentos.", "Eu gosto de estudar e de evoluir, com gratidão.", "Eu gosto de estudar e de evoluir, e eu me permito isso."],
        ["Eu organizo meu aprendizado com inteligência.", "Hoje, eu organizo meu aprendizado com inteligência, a cada respiração.", "Eu organizo meu aprendizado com inteligência, dia após dia.", "Eu organizo meu aprendizado com inteligência, cada vez mais.", "Eu aceito que eu organizo meu aprendizado com inteligência.", "Com serenidade, eu organizo meu aprendizado com inteligência.", "Eu sei que eu organizo meu aprendizado com inteligência, dia após dia.", "Neste momento, eu organizo meu aprendizado com inteligência."],
        ["Eu retenho o que aprendo e aplico na prática.", "Todos os dias, eu retenho o que aprendo e aplico na prática, de forma natural.", "Eu escolho acreditar que eu retenho o que aprendo e aplico na prática.", "Neste momento, eu retenho o que aprendo e aplico na prática.", "Cada vez mais, eu retenho o que aprendo e aplico na prática, e eu sinto isso no meu corpo.", "Hoje, eu retenho o que aprendo e aplico na prática.", "Agora, eu retenho o que aprendo e aplico na prática, em paz comigo.", "Com serenidade, eu retenho o que aprendo e aplico na prática, dia após dia.", "Neste momento, eu retenho o que aprendo e aplico na prática, e eu me permito isso."],
        ["Eu estudo com disciplina e leveza.", "Eu estudo com disciplina e leveza, e eu sinto isso no meu corpo.", "Eu reconheço que eu estudo com disciplina e leveza, sem esforço.", "Do fundo do meu coração, eu estudo com disciplina e leveza, em todos os momentos.", "A partir de agora, eu estudo com disciplina e leveza.", "Eu sei que eu estudo com disciplina e leveza, e isso é verdade para mim.", "Eu estudo com disciplina e leveza, de forma natural.", "Com serenidade, eu estudo com disciplina e leveza."],
        ["Minha mente é curiosa e receptiva.", "Minha mente é curiosa e receptiva, e isso é verdade para mim.", "Eu aceito que minha mente é curiosa e receptiva, e eu aceito isso agora.", "Minha mente é curiosa e receptiva, e isso cresce em mim.", "Com firmeza, minha mente é curiosa e receptiva, e isso é verdade para mim.", "Minha mente é curiosa e receptiva, com leveza.", "Com serenidade, minha mente é curiosa e receptiva.", "Minha mente é curiosa e receptiva, com gratidão."],
        ["Eu resolvo problemas com raciocínio claro.", "Eu resolvo problemas com raciocínio claro, hoje e sempre.", "Eu escolho acreditar que eu resolvo problemas com raciocínio claro.", "Eu reconheço que eu resolvo problemas com raciocínio claro, e isso me fortalece.", "Eu resolvo problemas com raciocínio claro, de forma natural.", "Naturalmente, eu resolvo problemas com raciocínio claro, e eu mereço isso.", "A cada dia, eu resolvo problemas com raciocínio claro, a cada respiração.", "Hoje, eu resolvo problemas com raciocínio claro.", "Com gratidão, eu resolvo problemas com raciocínio claro."],
        ["Eu confio na minha preparação.", "Eu confio na minha preparação, de forma natural.", "Neste momento, eu confio na minha preparação, em todos os momentos.", "A cada dia, eu confio na minha preparação, cada vez mais.", "Com firmeza, eu confio na minha preparação, com calma e firmeza.", "Eu sei que eu confio na minha preparação, em paz comigo.", "Cada vez mais, eu confio na minha preparação, em paz comigo.", "A cada respiração, eu confio na minha preparação, em todos os momentos."],
        ["Eu avanço um pouco todos os dias nos meus estudos.", "Eu avanço um pouco todos os dias nos meus estudos, e eu me permito isso.", "Com calma, eu avanço um pouco todos os dias nos meus estudos.", "A cada respiração, eu avanço um pouco todos os dias nos meus estudos.", "Com gratidão, eu avanço um pouco todos os dias nos meus estudos.", "Eu avanço um pouco todos os dias nos meus estudos, cada vez mais.", "Eu avanço um pouco todos os dias nos meus estudos, e isso me fortalece.", "Com gratidão, eu avanço um pouco todos os dias nos meus estudos, com gratidão."],
    ],
    'sono': [
        ["Meu corpo sabe relaxar e descansar profundamente.", "Agora, meu corpo sabe relaxar e descansar profundamente, todos os dias.", "Eu sinto que meu corpo sabe relaxar e descansar profundamente, e eu me permito isso.", "Neste momento, meu corpo sabe relaxar e descansar profundamente, e isso é verdade para mim.", "Meu corpo sabe relaxar e descansar profundamente, e eu mereço isso.", "Meu corpo sabe relaxar e descansar profundamente, todos os dias.", "Com gratidão, meu corpo sabe relaxar e descansar profundamente, com calma e firmeza.", "Cada vez mais, meu corpo sabe relaxar e descansar profundamente.", "Com serenidade, meu corpo sabe relaxar e descansar profundamente."],
        ["Eu adormeço com facilidade e tranquilidade.", "Eu adormeço com facilidade e tranquilidade, com calma e firmeza.", "Eu adormeço com facilidade e tranquilidade, cada vez mais.", "Eu aceito que eu adormeço com facilidade e tranquilidade.", "Eu reconheço que eu adormeço com facilidade e tranquilidade, cada vez mais.", "Com calma, eu adormeço com facilidade e tranquilidade, de forma natural.", "Eu adormeço com facilidade e tranquilidade, e eu me permito isso.", "Eu adormeço com facilidade e tranquilidade, sem esforço."],
        ["Minha mente se acalma quando eu me deito.", "A cada dia, minha mente se acalma quando eu me deito, com calma e firmeza.", "A cada dia, minha mente se acalma quando eu me deito, hoje e sempre.", "Minha mente se acalma quando eu me deito, em todos os momentos.", "Eu reconheço que minha mente se acalma quando eu me deito.", "A cada dia, minha mente se acalma quando eu me deito.", "A partir de agora, minha mente se acalma quando eu me deito, todos os dias.", "Todos os dias, minha mente se acalma quando eu me deito, com leveza."],
        ["Eu durmo bem e acordo renovado.", "Com calma, eu durmo bem e acordo renovado, e eu me permito isso.", "Eu sinto que eu durmo bem e acordo renovado.", "Cada vez mais, eu durmo bem e acordo renovado, e eu sinto isso no meu corpo.", "Eu durmo bem e acordo renovado, com gratidão.", "Do fundo do meu coração, eu durmo bem e acordo renovado.", "A cada respiração, eu durmo bem e acordo renovado, sem esforço.", "Eu reconheço que eu durmo bem e acordo renovado.", "A partir de agora, eu durmo bem e acordo renovado."],
        ["Eu solto as preocupações do dia ao deitar.", "Eu solto as preocupações do dia ao deitar, dia após dia.", "Eu sei que eu solto as preocupações do dia ao deitar, com leveza.", "Naturalmente, eu solto as preocupações do dia ao deitar, com gratidão.", "Com gratidão, eu solto as preocupações do dia ao deitar.", "Com calma, eu solto as preocupações do dia ao deitar, e eu sinto isso no meu corpo.", "Sem esforço, eu solto as preocupações do dia ao deitar.", "Eu solto as preocupações do dia ao deitar, e isso cresce em mim."],
        ["Meu quarto é um lugar seguro e silencioso para mim.", "Meu quarto é um lugar seguro e silencioso para mim, e eu me permito isso.", "Eu reconheço que meu quarto é um lugar seguro e silencioso para mim.", "Cada vez mais, meu quarto é um lugar seguro e silencioso para mim.", "Hoje, meu quarto é um lugar seguro e silencioso para mim.", "A cada dia, meu quarto é um lugar seguro e silencioso para mim.", "Com calma, meu quarto é um lugar seguro e silencioso para mim.", "A partir de agora, meu quarto é um lugar seguro e silencioso para mim, e isso me fortalece."],
        ["Minha respiração fica lenta e profunda.", "Eu reconheço que minha respiração fica lenta e profunda, e isso me fortalece.", "Todos os dias, minha respiração fica lenta e profunda.", "Neste momento, minha respiração fica lenta e profunda, todos os dias.", "Minha respiração fica lenta e profunda, com gratidão.", "Minha respiração fica lenta e profunda, e isso cresce em mim.", "Eu sinto que minha respiração fica lenta e profunda, em paz comigo.", "Agora, minha respiração fica lenta e profunda.", "Cada vez mais, minha respiração fica lenta e profunda."],
        ["Eu mereço descansar por completo.", "A cada dia, eu mereço descansar por completo.", "Do fundo do meu coração, eu mereço descansar por completo, e eu mereço isso.", "Eu mereço descansar por completo, e eu me permito isso.", "Eu mereço descansar por completo, em todos os momentos.", "Eu mereço descansar por completo, e eu mereço isso.", "Todos os dias, eu mereço descansar por completo.", "Com firmeza, eu mereço descansar por completo, hoje e sempre."],
        ["Cada músculo do meu corpo se solta e relaxa.", "Cada músculo do meu corpo se solta e relaxa, e isso me fortalece.", "Naturalmente, cada músculo do meu corpo se solta e relaxa, a cada respiração.", "Eu sei que cada músculo do meu corpo se solta e relaxa, sem esforço.", "Sem esforço, cada músculo do meu corpo se solta e relaxa.", "Neste momento, cada músculo do meu corpo se solta e relaxa, e isso me fortalece.", "Com gratidão, cada músculo do meu corpo se solta e relaxa, e isso é verdade para mim.", "Com firmeza, cada músculo do meu corpo se solta e relaxa, e eu me permito isso."],
        ["Eu entrego o dia e recebo uma noite de paz.", "A partir de agora, eu entrego o dia e recebo uma noite de paz, em todos os momentos.", "Eu entrego o dia e recebo uma noite de paz, a cada respiração.", "Eu entrego o dia e recebo uma noite de paz, sem esforço.", "Eu entrego o dia e recebo uma noite de paz, e eu mereço isso.", "Eu aceito que eu entrego o dia e recebo uma noite de paz.", "Eu entrego o dia e recebo uma noite de paz, em todos os momentos.", "Eu entrego o dia e recebo uma noite de paz, e eu aceito isso agora.", "Cada vez mais, eu entrego o dia e recebo uma noite de paz, com leveza."],
        ["Meu sono é profundo, reparador e contínuo.", "Com gratidão, meu sono é profundo, reparador e contínuo.", "Cada vez mais, meu sono é profundo, reparador e contínuo.", "A partir de agora, meu sono é profundo, reparador e contínuo.", "Neste momento, meu sono é profundo, reparador e contínuo, com alegria.", "Naturalmente, meu sono é profundo, reparador e contínuo.", "Eu aceito que meu sono é profundo, reparador e contínuo, e eu mereço isso.", "Neste momento, meu sono é profundo, reparador e contínuo."],
        ["Eu me sinto leve, sonolento e confortável ao deitar.", "Eu me sinto leve, sonolento e confortável ao deitar, com gratidão.", "Eu me sinto leve, sonolento e confortável ao deitar, e isso cresce em mim.", "Sem esforço, eu me sinto leve, sonolento e confortável ao deitar.", "Cada vez mais, eu me sinto leve, sonolento e confortável ao deitar.", "Com gratidão, eu me sinto leve, sonolento e confortável ao deitar, e eu sinto isso no meu corpo.", "A cada dia, eu me sinto leve, sonolento e confortável ao deitar, hoje e sempre.", "A partir de agora, eu me sinto leve, sonolento e confortável ao deitar, de forma natural."],
        ["Eu acordo com disposição e clareza.", "Eu sinto que eu acordo com disposição e clareza, em paz comigo.", "Eu escolho acreditar que eu acordo com disposição e clareza, com alegria.", "Eu sei que eu acordo com disposição e clareza, em paz comigo.", "Eu sei que eu acordo com disposição e clareza.", "A cada respiração, eu acordo com disposição e clareza.", "Com serenidade, eu acordo com disposição e clareza.", "Eu acordo com disposição e clareza, e isso me fortalece.", "Eu sinto que eu acordo com disposição e clareza, em todos os momentos."],
        ["Eu confio no descanso do meu corpo.", "Agora, eu confio no descanso do meu corpo.", "Com gratidão, eu confio no descanso do meu corpo.", "Hoje, eu confio no descanso do meu corpo, e eu mereço isso.", "Eu sei que eu confio no descanso do meu corpo, e isso é verdade para mim.", "Com calma, eu confio no descanso do meu corpo.", "Hoje, eu confio no descanso do meu corpo.", "Eu aceito que eu confio no descanso do meu corpo."],
        ["Eu me permito desligar e descansar.", "Hoje, eu me permito desligar e descansar, cada vez mais.", "Eu aceito que eu me permito desligar e descansar.", "Eu me permito desligar e descansar, todos os dias.", "Naturalmente, eu me permito desligar e descansar.", "Eu escolho acreditar que eu me permito desligar e descansar, em paz comigo.", "Do fundo do meu coração, eu me permito desligar e descansar, dia após dia.", "Com serenidade, eu me permito desligar e descansar, com alegria."],
    ],
    'prosperidade': [
        ["Eu mereço viver com abundância e prosperidade.", "Naturalmente, eu mereço viver com abundância e prosperidade, e isso cresce em mim.", "Cada vez mais, eu mereço viver com abundância e prosperidade, e isso me fortalece.", "Eu escolho acreditar que eu mereço viver com abundância e prosperidade.", "Eu sinto que eu mereço viver com abundância e prosperidade.", "Eu mereço viver com abundância e prosperidade, e isso é verdade para mim.", "Eu mereço viver com abundância e prosperidade, e eu me permito isso.", "Naturalmente, eu mereço viver com abundância e prosperidade.", "Eu mereço viver com abundância e prosperidade, sem esforço."],
        ["Eu atraio oportunidades com minha atitude e meu trabalho.", "Eu atraio oportunidades com minha atitude e meu trabalho, sem esforço.", "Com serenidade, eu atraio oportunidades com minha atitude e meu trabalho, e isso cresce em mim.", "Com serenidade, eu atraio oportunidades com minha atitude e meu trabalho, todos os dias.", "Eu atraio oportunidades com minha atitude e meu trabalho, de forma natural.", "Sem esforço, eu atraio oportunidades com minha atitude e meu trabalho.", "Eu atraio oportunidades com minha atitude e meu trabalho, cada vez mais.", "A partir de agora, eu atraio oportunidades com minha atitude e meu trabalho."],
        ["Eu cuido bem do meu dinheiro e ele cresce.", "Agora, eu cuido bem do meu dinheiro e ele cresce.", "Naturalmente, eu cuido bem do meu dinheiro e ele cresce, cada vez mais.", "Eu cuido bem do meu dinheiro e ele cresce, e isso cresce em mim.", "Eu cuido bem do meu dinheiro e ele cresce, e eu sinto isso no meu corpo.", "Eu cuido bem do meu dinheiro e ele cresce, com calma e firmeza.", "Com gratidão, eu cuido bem do meu dinheiro e ele cresce.", "A cada respiração, eu cuido bem do meu dinheiro e ele cresce, e eu me permito isso."],
        ["Eu me abro para receber o que eu mereço.", "Eu me abro para receber o que eu mereço, e isso me fortalece.", "Neste momento, eu me abro para receber o que eu mereço, cada vez mais.", "A cada dia, eu me abro para receber o que eu mereço.", "Naturalmente, eu me abro para receber o que eu mereço, hoje e sempre.", "Com calma, eu me abro para receber o que eu mereço.", "Eu reconheço que eu me abro para receber o que eu mereço.", "Hoje, eu me abro para receber o que eu mereço, e eu sinto isso no meu corpo.", "Eu me abro para receber o que eu mereço, com gratidão."],
        ["Eu tomo decisões financeiras com sabedoria.", "Eu tomo decisões financeiras com sabedoria, e eu aceito isso agora.", "Eu sinto que eu tomo decisões financeiras com sabedoria.", "Eu sinto que eu tomo decisões financeiras com sabedoria, sem esforço.", "Com gratidão, eu tomo decisões financeiras com sabedoria, e eu aceito isso agora.", "Eu sei que eu tomo decisões financeiras com sabedoria.", "Hoje, eu tomo decisões financeiras com sabedoria.", "Eu tomo decisões financeiras com sabedoria, hoje e sempre."],
        ["Eu crio valor e sou bem recompensado por isso.", "Eu crio valor e sou bem recompensado por isso, com calma e firmeza.", "Eu crio valor e sou bem recompensado por isso, com gratidão.", "Eu crio valor e sou bem recompensado por isso, e eu aceito isso agora.", "Com calma, eu crio valor e sou bem recompensado por isso.", "A cada dia, eu crio valor e sou bem recompensado por isso.", "Cada vez mais, eu crio valor e sou bem recompensado por isso, em paz comigo.", "Eu crio valor e sou bem recompensado por isso, hoje e sempre."],
        ["Minha relação com o dinheiro é saudável e tranquila.", "Neste momento, minha relação com o dinheiro é saudável e tranquila.", "Eu escolho acreditar que minha relação com o dinheiro é saudável e tranquila.", "Com gratidão, minha relação com o dinheiro é saudável e tranquila, de forma natural.", "Com gratidão, minha relação com o dinheiro é saudável e tranquila.", "Minha relação com o dinheiro é saudável e tranquila, com leveza.", "Minha relação com o dinheiro é saudável e tranquila, com gratidão.", "Minha relação com o dinheiro é saudável e tranquila, em todos os momentos.", "Sem esforço, minha relação com o dinheiro é saudável e tranquila."],
        ["Eu planejo, poupo e invisto com consciência.", "Eu planejo, poupo e invisto com consciência, e eu me permito isso.", "Neste momento, eu planejo, poupo e invisto com consciência, com alegria.", "Eu planejo, poupo e invisto com consciência, sem esforço.", "Eu planejo, poupo e invisto com consciência, e isso me fortalece.", "A cada respiração, eu planejo, poupo e invisto com consciência, e eu aceito isso agora.", "Do fundo do meu coração, eu planejo, poupo e invisto com consciência, e isso é verdade para mim.", "Neste momento, eu planejo, poupo e invisto com consciência."],
        ["Eu vejo oportunidades onde antes eu via limites.", "Eu sinto que eu vejo oportunidades onde antes eu via limites, cada vez mais.", "A cada dia, eu vejo oportunidades onde antes eu via limites.", "Com firmeza, eu vejo oportunidades onde antes eu via limites.", "Eu aceito que eu vejo oportunidades onde antes eu via limites.", "Eu sei que eu vejo oportunidades onde antes eu via limites, todos os dias.", "Eu vejo oportunidades onde antes eu via limites, e eu me permito isso.", "Eu vejo oportunidades onde antes eu via limites, em todos os momentos."],
        ["Eu sou grato pelo que tenho e abro espaço para mais.", "Eu sou grato pelo que tenho e abro espaço para mais, com gratidão.", "Eu sou grato pelo que tenho e abro espaço para mais, hoje e sempre.", "Eu aceito que eu sou grato pelo que tenho e abro espaço para mais.", "Cada vez mais, eu sou grato pelo que tenho e abro espaço para mais, com leveza.", "Do fundo do meu coração, eu sou grato pelo que tenho e abro espaço para mais, de forma natural.", "Naturalmente, eu sou grato pelo que tenho e abro espaço para mais, e isso me fortalece.", "Sem esforço, eu sou grato pelo que tenho e abro espaço para mais, em todos os momentos.", "Do fundo do meu coração, eu sou grato pelo que tenho e abro espaço para mais, dia após dia."],
        ["Eu mereço ganhar bem fazendo o que eu faço bem.", "A cada dia, eu mereço ganhar bem fazendo o que eu faço bem.", "A partir de agora, eu mereço ganhar bem fazendo o que eu faço bem, em todos os momentos.", "Eu mereço ganhar bem fazendo o que eu faço bem, hoje e sempre.", "Eu sei que eu mereço ganhar bem fazendo o que eu faço bem.", "A partir de agora, eu mereço ganhar bem fazendo o que eu faço bem.", "Hoje, eu mereço ganhar bem fazendo o que eu faço bem.", "Com serenidade, eu mereço ganhar bem fazendo o que eu faço bem."],
        ["Eu construo estabilidade financeira passo a passo.", "Todos os dias, eu construo estabilidade financeira passo a passo, cada vez mais.", "Eu aceito que eu construo estabilidade financeira passo a passo, com alegria.", "Agora, eu construo estabilidade financeira passo a passo, e eu me permito isso.", "Eu construo estabilidade financeira passo a passo, com leveza.", "Eu construo estabilidade financeira passo a passo, e isso me fortalece.", "Eu sinto que eu construo estabilidade financeira passo a passo.", "Eu construo estabilidade financeira passo a passo, com alegria."],
        ["Eu aprendo continuamente sobre prosperidade.", "A cada respiração, eu aprendo continuamente sobre prosperidade, cada vez mais.", "A partir de agora, eu aprendo continuamente sobre prosperidade.", "Naturalmente, eu aprendo continuamente sobre prosperidade, com calma e firmeza.", "Eu aprendo continuamente sobre prosperidade, a cada respiração.", "Neste momento, eu aprendo continuamente sobre prosperidade.", "Eu reconheço que eu aprendo continuamente sobre prosperidade.", "Eu sei que eu aprendo continuamente sobre prosperidade, e isso cresce em mim.", "Eu aprendo continuamente sobre prosperidade, e isso me fortalece."],
        ["Eu faço meu dinheiro trabalhar a meu favor.", "Eu escolho acreditar que eu faço meu dinheiro trabalhar a meu favor.", "Eu faço meu dinheiro trabalhar a meu favor, e isso cresce em mim.", "Com serenidade, eu faço meu dinheiro trabalhar a meu favor, dia após dia.", "Sem esforço, eu faço meu dinheiro trabalhar a meu favor, e isso é verdade para mim.", "Eu faço meu dinheiro trabalhar a meu favor, com alegria.", "Com firmeza, eu faço meu dinheiro trabalhar a meu favor.", "Todos os dias, eu faço meu dinheiro trabalhar a meu favor, dia após dia."],
        ["Eu me sinto merecedor de uma vida próspera.", "A partir de agora, eu me sinto merecedor de uma vida próspera, cada vez mais.", "Eu escolho acreditar que eu me sinto merecedor de uma vida próspera, e isso é verdade para mim.", "Com calma, eu me sinto merecedor de uma vida próspera.", "Com gratidão, eu me sinto merecedor de uma vida próspera, com leveza.", "Eu aceito que eu me sinto merecedor de uma vida próspera.", "Hoje, eu me sinto merecedor de uma vida próspera, com alegria.", "A partir de agora, eu me sinto merecedor de uma vida próspera, e eu sinto isso no meu corpo."],
    ],
    'saude': [
        ["Eu cuido do meu corpo com carinho e respeito.", "A cada dia, eu cuido do meu corpo com carinho e respeito.", "Eu cuido do meu corpo com carinho e respeito, a cada respiração.", "Eu escolho acreditar que eu cuido do meu corpo com carinho e respeito.", "A cada dia, eu cuido do meu corpo com carinho e respeito, cada vez mais.", "Eu cuido do meu corpo com carinho e respeito, e isso me fortalece.", "Eu cuido do meu corpo com carinho e respeito, de forma natural.", "Eu aceito que eu cuido do meu corpo com carinho e respeito, e eu me permito isso.", "Com serenidade, eu cuido do meu corpo com carinho e respeito, cada vez mais."],
        ["Eu tenho energia e disposição durante o dia.", "A cada respiração, eu tenho energia e disposição durante o dia.", "Todos os dias, eu tenho energia e disposição durante o dia, cada vez mais.", "A cada respiração, eu tenho energia e disposição durante o dia, todos os dias.", "A cada dia, eu tenho energia e disposição durante o dia, e eu aceito isso agora.", "A partir de agora, eu tenho energia e disposição durante o dia, com leveza.", "Eu tenho energia e disposição durante o dia, com alegria.", "Eu escolho acreditar que eu tenho energia e disposição durante o dia, e eu me permito isso."],
        ["Eu escolho alimentos que me nutrem e me fazem bem.", "A cada dia, eu escolho alimentos que me nutrem e me fazem bem.", "Eu escolho alimentos que me nutrem e me fazem bem, com gratidão.", "Com serenidade, eu escolho alimentos que me nutrem e me fazem bem, com calma e firmeza.", "Eu escolho alimentos que me nutrem e me fazem bem, e isso me fortalece.", "Eu escolho alimentos que me nutrem e me fazem bem, cada vez mais.", "Hoje, eu escolho alimentos que me nutrem e me fazem bem.", "Eu escolho alimentos que me nutrem e me fazem bem, todos os dias."],
        ["Eu me movimento com prazer todos os dias.", "Eu me movimento com prazer todos os dias, com leveza.", "Com gratidão, eu me movimento com prazer todos os dias, sem esforço.", "Eu sei que eu me movimento com prazer todos os dias, a cada respiração.", "Cada vez mais, eu me movimento com prazer todos os dias, e eu me permito isso.", "Sem esforço, eu me movimento com prazer todos os dias, e isso me fortalece.", "Com gratidão, eu me movimento com prazer todos os dias, e eu me permito isso.", "Com gratidão, eu me movimento com prazer todos os dias, com calma e firmeza.", "Eu aceito que eu me movimento com prazer todos os dias."],
        ["Meu corpo é forte, resistente e saudável.", "Cada vez mais, meu corpo é forte, resistente e saudável, e isso cresce em mim.", "A cada respiração, meu corpo é forte, resistente e saudável.", "Do fundo do meu coração, meu corpo é forte, resistente e saudável.", "Meu corpo é forte, resistente e saudável, sem esforço.", "Naturalmente, meu corpo é forte, resistente e saudável, cada vez mais.", "Meu corpo é forte, resistente e saudável, cada vez mais.", "Meu corpo é forte, resistente e saudável, a cada respiração."],
        ["Eu bebo água e descanso o suficiente.", "Com gratidão, eu bebo água e descanso o suficiente, com alegria.", "Eu bebo água e descanso o suficiente, e eu aceito isso agora.", "Eu bebo água e descanso o suficiente, todos os dias.", "Neste momento, eu bebo água e descanso o suficiente.", "Eu bebo água e descanso o suficiente, a cada respiração.", "A partir de agora, eu bebo água e descanso o suficiente.", "Do fundo do meu coração, eu bebo água e descanso o suficiente."],
        ["Eu respeito os sinais do meu corpo.", "A partir de agora, eu respeito os sinais do meu corpo, hoje e sempre.", "Eu reconheço que eu respeito os sinais do meu corpo.", "Com serenidade, eu respeito os sinais do meu corpo.", "Eu sinto que eu respeito os sinais do meu corpo, todos os dias.", "Eu respeito os sinais do meu corpo, e eu me permito isso.", "Agora, eu respeito os sinais do meu corpo.", "Com gratidão, eu respeito os sinais do meu corpo.", "Neste momento, eu respeito os sinais do meu corpo."],
        ["Eu me sinto vivo, leve e disposto.", "Eu me sinto vivo, leve e disposto, com gratidão.", "A cada respiração, eu me sinto vivo, leve e disposto, em paz comigo.", "Cada vez mais, eu me sinto vivo, leve e disposto, com alegria.", "Eu me sinto vivo, leve e disposto, com calma e firmeza.", "Hoje, eu me sinto vivo, leve e disposto.", "Eu escolho acreditar que eu me sinto vivo, leve e disposto.", "Eu escolho acreditar que eu me sinto vivo, leve e disposto, e isso cresce em mim."],
        ["Eu crio hábitos saudáveis com facilidade.", "Eu crio hábitos saudáveis com facilidade, a cada respiração.", "Eu crio hábitos saudáveis com facilidade, em todos os momentos.", "Com serenidade, eu crio hábitos saudáveis com facilidade, dia após dia.", "Sem esforço, eu crio hábitos saudáveis com facilidade.", "Agora, eu crio hábitos saudáveis com facilidade.", "Hoje, eu crio hábitos saudáveis com facilidade.", "Eu crio hábitos saudáveis com facilidade, e isso cresce em mim."],
        ["Eu agradeço ao meu corpo por tudo o que ele faz.", "Cada vez mais, eu agradeço ao meu corpo por tudo o que ele faz.", "Eu agradeço ao meu corpo por tudo o que ele faz, de forma natural.", "Todos os dias, eu agradeço ao meu corpo por tudo o que ele faz.", "Eu escolho acreditar que eu agradeço ao meu corpo por tudo o que ele faz.", "Agora, eu agradeço ao meu corpo por tudo o que ele faz.", "Eu sei que eu agradeço ao meu corpo por tudo o que ele faz, em todos os momentos.", "Com firmeza, eu agradeço ao meu corpo por tudo o que ele faz, com leveza.", "Eu agradeço ao meu corpo por tudo o que ele faz, e eu sinto isso no meu corpo."],
        ["Eu busco ajuda profissional quando preciso.", "Sem esforço, eu busco ajuda profissional quando preciso.", "Com firmeza, eu busco ajuda profissional quando preciso.", "Eu sinto que eu busco ajuda profissional quando preciso, e eu aceito isso agora.", "Naturalmente, eu busco ajuda profissional quando preciso.", "Eu busco ajuda profissional quando preciso, de forma natural.", "Eu busco ajuda profissional quando preciso, hoje e sempre.", "Neste momento, eu busco ajuda profissional quando preciso, dia após dia."],
        ["Eu me sinto bem na minha pele.", "Eu sinto que eu me sinto bem na minha pele.", "Eu me sinto bem na minha pele, e isso é verdade para mim.", "Eu me sinto bem na minha pele, sem esforço.", "Eu sei que eu me sinto bem na minha pele.", "Eu sinto que eu me sinto bem na minha pele, e eu mereço isso.", "Com firmeza, eu me sinto bem na minha pele, e isso cresce em mim.", "A cada dia, eu me sinto bem na minha pele."],
        ["Eu equilibro corpo, mente e emoções.", "Eu equilibro corpo, mente e emoções, dia após dia.", "Com firmeza, eu equilibro corpo, mente e emoções.", "Eu equilibro corpo, mente e emoções, em paz comigo.", "Com firmeza, eu equilibro corpo, mente e emoções, e isso cresce em mim.", "Sem esforço, eu equilibro corpo, mente e emoções.", "Hoje, eu equilibro corpo, mente e emoções, com alegria.", "Hoje, eu equilibro corpo, mente e emoções.", "Com calma, eu equilibro corpo, mente e emoções."],
        ["Eu mantenho uma rotina que cuida de mim.", "Com firmeza, eu mantenho uma rotina que cuida de mim, de forma natural.", "Eu mantenho uma rotina que cuida de mim, de forma natural.", "Eu mantenho uma rotina que cuida de mim, em todos os momentos.", "Com firmeza, eu mantenho uma rotina que cuida de mim.", "Eu mantenho uma rotina que cuida de mim, com calma e firmeza.", "Todos os dias, eu mantenho uma rotina que cuida de mim.", "Com calma, eu mantenho uma rotina que cuida de mim, com gratidão."],
        ["Eu valorizo minha saúde como meu maior patrimônio.", "Sem esforço, eu valorizo minha saúde como meu maior patrimônio, com gratidão.", "Eu valorizo minha saúde como meu maior patrimônio, sem esforço.", "Com firmeza, eu valorizo minha saúde como meu maior patrimônio, com calma e firmeza.", "Eu escolho acreditar que eu valorizo minha saúde como meu maior patrimônio.", "Eu valorizo minha saúde como meu maior patrimônio, com alegria.", "Eu valorizo minha saúde como meu maior patrimônio, dia após dia.", "Sem esforço, eu valorizo minha saúde como meu maior patrimônio."],
    ],
    'disciplina': [
        ["Eu cumpro o que eu decido com tranquilidade.", "A partir de agora, eu cumpro o que eu decido com tranquilidade, em todos os momentos.", "Eu cumpro o que eu decido com tranquilidade, todos os dias.", "Eu cumpro o que eu decido com tranquilidade, em paz comigo.", "Eu cumpro o que eu decido com tranquilidade, de forma natural.", "Eu aceito que eu cumpro o que eu decido com tranquilidade.", "Eu cumpro o que eu decido com tranquilidade, a cada respiração.", "Eu cumpro o que eu decido com tranquilidade, e eu me permito isso.", "Agora, eu cumpro o que eu decido com tranquilidade."],
        ["Eu construo bons hábitos um dia de cada vez.", "Eu construo bons hábitos um dia de cada vez, e isso me fortalece.", "Com gratidão, eu construo bons hábitos um dia de cada vez.", "A partir de agora, eu construo bons hábitos um dia de cada vez.", "Eu construo bons hábitos um dia de cada vez, todos os dias.", "Com serenidade, eu construo bons hábitos um dia de cada vez, e eu mereço isso.", "Com calma, eu construo bons hábitos um dia de cada vez.", "Agora, eu construo bons hábitos um dia de cada vez, com calma e firmeza."],
        ["Eu começo mesmo quando não estou com vontade.", "Eu começo mesmo quando não estou com vontade, com gratidão.", "Eu começo mesmo quando não estou com vontade, cada vez mais.", "Eu começo mesmo quando não estou com vontade, e eu me permito isso.", "Eu começo mesmo quando não estou com vontade, a cada respiração.", "Com firmeza, eu começo mesmo quando não estou com vontade.", "A cada respiração, eu começo mesmo quando não estou com vontade, com alegria.", "Eu sei que eu começo mesmo quando não estou com vontade, dia após dia."],
        ["Eu sou consistente nas pequenas ações diárias.", "Eu sou consistente nas pequenas ações diárias, e eu sinto isso no meu corpo.", "A partir de agora, eu sou consistente nas pequenas ações diárias, a cada respiração.", "Eu sou consistente nas pequenas ações diárias, todos os dias.", "Eu sou consistente nas pequenas ações diárias, com leveza.", "Eu sou consistente nas pequenas ações diárias, a cada respiração.", "Eu sou consistente nas pequenas ações diárias, hoje e sempre.", "Eu sinto que eu sou consistente nas pequenas ações diárias.", "Eu sou consistente nas pequenas ações diárias, e eu mereço isso."],
        ["Eu faço o que precisa ser feito sem adiar.", "A partir de agora, eu faço o que precisa ser feito sem adiar.", "Eu faço o que precisa ser feito sem adiar, e isso me fortalece.", "Neste momento, eu faço o que precisa ser feito sem adiar, sem esforço.", "Eu faço o que precisa ser feito sem adiar, cada vez mais.", "A cada respiração, eu faço o que precisa ser feito sem adiar, sem esforço.", "Eu faço o que precisa ser feito sem adiar, em todos os momentos.", "Cada vez mais, eu faço o que precisa ser feito sem adiar."],
        ["Eu sigo minha rotina com leveza e firmeza.", "Eu sinto que eu sigo minha rotina com leveza e firmeza.", "Eu sigo minha rotina com leveza e firmeza, a cada respiração.", "Com firmeza, eu sigo minha rotina com leveza e firmeza.", "Cada vez mais, eu sigo minha rotina com leveza e firmeza.", "Eu sigo minha rotina com leveza e firmeza, com gratidão.", "Eu sigo minha rotina com leveza e firmeza, e eu me permito isso.", "A cada respiração, eu sigo minha rotina com leveza e firmeza, em todos os momentos."],
        ["Eu me comprometo comigo e honro minha palavra.", "Naturalmente, eu me comprometo comigo e honro minha palavra.", "Eu escolho acreditar que eu me comprometo comigo e honro minha palavra.", "Eu me comprometo comigo e honro minha palavra, cada vez mais.", "Neste momento, eu me comprometo comigo e honro minha palavra, cada vez mais.", "Com calma, eu me comprometo comigo e honro minha palavra, e isso me fortalece.", "Eu reconheço que eu me comprometo comigo e honro minha palavra.", "Eu me comprometo comigo e honro minha palavra, em paz comigo.", "A cada respiração, eu me comprometo comigo e honro minha palavra, de forma natural."],
        ["Eu transformo intenção em ação.", "Eu transformo intenção em ação, e eu mereço isso.", "Naturalmente, eu transformo intenção em ação, com gratidão.", "Neste momento, eu transformo intenção em ação.", "Eu aceito que eu transformo intenção em ação.", "Eu transformo intenção em ação, e eu sinto isso no meu corpo.", "Eu transformo intenção em ação, de forma natural.", "Eu sinto que eu transformo intenção em ação, em paz comigo."],
        ["Eu supero a preguiça com um primeiro passo simples.", "Sem esforço, eu supero a preguiça com um primeiro passo simples.", "Com firmeza, eu supero a preguiça com um primeiro passo simples.", "Agora, eu supero a preguiça com um primeiro passo simples.", "Eu supero a preguiça com um primeiro passo simples, com alegria.", "Todos os dias, eu supero a preguiça com um primeiro passo simples, dia após dia.", "Eu reconheço que eu supero a preguiça com um primeiro passo simples, dia após dia.", "Com serenidade, eu supero a preguiça com um primeiro passo simples, e isso cresce em mim."],
        ["Eu escolho o que é bom para o meu futuro.", "Eu escolho o que é bom para o meu futuro, e isso cresce em mim.", "Eu escolho o que é bom para o meu futuro, em paz comigo.", "Com firmeza, eu escolho o que é bom para o meu futuro, de forma natural.", "Eu escolho o que é bom para o meu futuro, com calma e firmeza.", "Agora, eu escolho o que é bom para o meu futuro.", "Eu escolho o que é bom para o meu futuro, cada vez mais.", "Cada vez mais, eu escolho o que é bom para o meu futuro.", "Naturalmente, eu escolho o que é bom para o meu futuro."],
        ["Eu mantenho a constância mesmo nos dias difíceis.", "Eu mantenho a constância mesmo nos dias difíceis, com leveza.", "Cada vez mais, eu mantenho a constância mesmo nos dias difíceis.", "Eu mantenho a constância mesmo nos dias difíceis, e isso cresce em mim.", "A partir de agora, eu mantenho a constância mesmo nos dias difíceis, e eu aceito isso agora.", "Naturalmente, eu mantenho a constância mesmo nos dias difíceis.", "Eu escolho acreditar que eu mantenho a constância mesmo nos dias difíceis.", "Eu mantenho a constância mesmo nos dias difíceis, e isso é verdade para mim."],
        ["Eu organizo meu dia com clareza.", "Agora, eu organizo meu dia com clareza, a cada respiração.", "Com serenidade, eu organizo meu dia com clareza.", "Naturalmente, eu organizo meu dia com clareza, e isso me fortalece.", "A cada dia, eu organizo meu dia com clareza, sem esforço.", "A cada respiração, eu organizo meu dia com clareza, com calma e firmeza.", "A cada dia, eu organizo meu dia com clareza, cada vez mais.", "Do fundo do meu coração, eu organizo meu dia com clareza, e isso cresce em mim."],
        ["Eu gosto de ver meu progresso crescendo.", "Eu aceito que eu gosto de ver meu progresso crescendo.", "Naturalmente, eu gosto de ver meu progresso crescendo.", "Eu gosto de ver meu progresso crescendo, de forma natural.", "Eu gosto de ver meu progresso crescendo, e isso cresce em mim.", "Eu escolho acreditar que eu gosto de ver meu progresso crescendo.", "Eu gosto de ver meu progresso crescendo, e isso é verdade para mim.", "Eu gosto de ver meu progresso crescendo, hoje e sempre.", "A cada dia, eu gosto de ver meu progresso crescendo."],
        ["Eu confio no poder da repetição.", "A partir de agora, eu confio no poder da repetição, e eu mereço isso.", "Eu sei que eu confio no poder da repetição.", "Eu sinto que eu confio no poder da repetição, e eu aceito isso agora.", "Com calma, eu confio no poder da repetição, e eu sinto isso no meu corpo.", "A partir de agora, eu confio no poder da repetição.", "A cada dia, eu confio no poder da repetição, com leveza.", "A cada dia, eu confio no poder da repetição, com alegria."],
        ["Eu sou dono das minhas escolhas.", "Com calma, eu sou dono das minhas escolhas.", "Todos os dias, eu sou dono das minhas escolhas.", "Eu sou dono das minhas escolhas, com alegria.", "Com calma, eu sou dono das minhas escolhas, com leveza.", "Eu sou dono das minhas escolhas, em todos os momentos.", "Eu sou dono das minhas escolhas, todos os dias.", "Eu sou dono das minhas escolhas, e isso é verdade para mim."],
    ],
    'motivacao': [
        ["Eu acordo com vontade de construir um bom dia.", "Eu sinto que eu acordo com vontade de construir um bom dia.", "Eu acordo com vontade de construir um bom dia, com gratidão.", "Eu acordo com vontade de construir um bom dia, e eu aceito isso agora.", "Hoje, eu acordo com vontade de construir um bom dia, sem esforço.", "Com calma, eu acordo com vontade de construir um bom dia, hoje e sempre.", "Eu acordo com vontade de construir um bom dia, cada vez mais.", "Eu acordo com vontade de construir um bom dia, todos os dias.", "Eu sei que eu acordo com vontade de construir um bom dia, em todos os momentos."],
        ["Eu tenho motivos fortes para seguir em frente.", "Eu sei que eu tenho motivos fortes para seguir em frente.", "Neste momento, eu tenho motivos fortes para seguir em frente, cada vez mais.", "Agora, eu tenho motivos fortes para seguir em frente.", "A cada respiração, eu tenho motivos fortes para seguir em frente.", "Eu escolho acreditar que eu tenho motivos fortes para seguir em frente.", "Eu tenho motivos fortes para seguir em frente, cada vez mais.", "Do fundo do meu coração, eu tenho motivos fortes para seguir em frente."],
        ["Eu renovo minha energia a cada manhã.", "Eu renovo minha energia a cada manhã, de forma natural.", "Eu renovo minha energia a cada manhã, todos os dias.", "Agora, eu renovo minha energia a cada manhã.", "Hoje, eu renovo minha energia a cada manhã, e eu me permito isso.", "Eu renovo minha energia a cada manhã, e eu mereço isso.", "Eu sinto que eu renovo minha energia a cada manhã, cada vez mais.", "Eu aceito que eu renovo minha energia a cada manhã, e eu sinto isso no meu corpo."],
        ["Eu estou no caminho certo e sigo avançando.", "Eu escolho acreditar que eu estou no caminho certo e sigo avançando, com calma e firmeza.", "Eu estou no caminho certo e sigo avançando, a cada respiração.", "Com gratidão, eu estou no caminho certo e sigo avançando.", "Eu estou no caminho certo e sigo avançando, em paz comigo.", "Eu sei que eu estou no caminho certo e sigo avançando.", "Eu estou no caminho certo e sigo avançando, em todos os momentos.", "Eu sinto que eu estou no caminho certo e sigo avançando.", "Eu sinto que eu estou no caminho certo e sigo avançando, e eu mereço isso."],
        ["Eu transformo sonhos em planos e planos em ação.", "Eu transformo sonhos em planos e planos em ação, e eu sinto isso no meu corpo.", "Eu transformo sonhos em planos e planos em ação, e eu aceito isso agora.", "Eu aceito que eu transformo sonhos em planos e planos em ação.", "Do fundo do meu coração, eu transformo sonhos em planos e planos em ação.", "Eu reconheço que eu transformo sonhos em planos e planos em ação, e eu me permito isso.", "Agora, eu transformo sonhos em planos e planos em ação, e isso é verdade para mim.", "Eu sinto que eu transformo sonhos em planos e planos em ação."],
        ["Eu encontro sentido no que eu faço.", "Naturalmente, eu encontro sentido no que eu faço.", "Todos os dias, eu encontro sentido no que eu faço.", "Eu escolho acreditar que eu encontro sentido no que eu faço.", "A partir de agora, eu encontro sentido no que eu faço, sem esforço.", "A partir de agora, eu encontro sentido no que eu faço, e eu sinto isso no meu corpo.", "Agora, eu encontro sentido no que eu faço.", "Eu encontro sentido no que eu faço, sem esforço."],
        ["Eu levanto depois de cada tropeço.", "Com gratidão, eu levanto depois de cada tropeço, de forma natural.", "Cada vez mais, eu levanto depois de cada tropeço, todos os dias.", "Eu levanto depois de cada tropeço, e eu sinto isso no meu corpo.", "Naturalmente, eu levanto depois de cada tropeço.", "Eu levanto depois de cada tropeço, hoje e sempre.", "Com serenidade, eu levanto depois de cada tropeço.", "Naturalmente, eu levanto depois de cada tropeço, com gratidão.", "Eu levanto depois de cada tropeço, e eu me permito isso."],
        ["Eu me inspiro no meu próprio progresso.", "Agora, eu me inspiro no meu próprio progresso, em todos os momentos.", "Com calma, eu me inspiro no meu próprio progresso.", "Eu me inspiro no meu próprio progresso, e eu sinto isso no meu corpo.", "Eu aceito que eu me inspiro no meu próprio progresso.", "Todos os dias, eu me inspiro no meu próprio progresso.", "Eu me inspiro no meu próprio progresso, com gratidão.", "Com firmeza, eu me inspiro no meu próprio progresso, dia após dia."],
        ["Eu sou movido pelos meus objetivos.", "Eu sou movido pelos meus objetivos, cada vez mais.", "Com gratidão, eu sou movido pelos meus objetivos, em todos os momentos.", "Com firmeza, eu sou movido pelos meus objetivos.", "Com firmeza, eu sou movido pelos meus objetivos, de forma natural.", "Com calma, eu sou movido pelos meus objetivos, dia após dia.", "Hoje, eu sou movido pelos meus objetivos, hoje e sempre.", "Eu sou movido pelos meus objetivos, e eu sinto isso no meu corpo."],
        ["Eu tenho coragem de recomeçar quando preciso.", "Agora, eu tenho coragem de recomeçar quando preciso, em paz comigo.", "Eu escolho acreditar que eu tenho coragem de recomeçar quando preciso, com calma e firmeza.", "Eu tenho coragem de recomeçar quando preciso, em paz comigo.", "Eu tenho coragem de recomeçar quando preciso, com leveza.", "Naturalmente, eu tenho coragem de recomeçar quando preciso.", "Eu tenho coragem de recomeçar quando preciso, e eu sinto isso no meu corpo.", "Com gratidão, eu tenho coragem de recomeçar quando preciso, a cada respiração.", "Com firmeza, eu tenho coragem de recomeçar quando preciso."],
        ["Eu celebro cada pequena vitória.", "Todos os dias, eu celebro cada pequena vitória, e eu me permito isso.", "Eu celebro cada pequena vitória, cada vez mais.", "Eu reconheço que eu celebro cada pequena vitória.", "Com calma, eu celebro cada pequena vitória, a cada respiração.", "Eu celebro cada pequena vitória, de forma natural.", "Eu celebro cada pequena vitória, todos os dias.", "A cada respiração, eu celebro cada pequena vitória, e isso me fortalece."],
        ["Eu sinto entusiasmo pelo meu futuro.", "Eu sinto entusiasmo pelo meu futuro, a cada respiração.", "Eu sinto que eu sinto entusiasmo pelo meu futuro, em todos os momentos.", "Eu sinto entusiasmo pelo meu futuro, e eu mereço isso.", "Eu sei que eu sinto entusiasmo pelo meu futuro.", "Eu sinto que eu sinto entusiasmo pelo meu futuro.", "Com firmeza, eu sinto entusiasmo pelo meu futuro.", "Eu sinto entusiasmo pelo meu futuro, e isso é verdade para mim."],
        ["Eu me cerco de pessoas e ideias que me impulsionam.", "Com firmeza, eu me cerco de pessoas e ideias que me impulsionam, em paz comigo.", "A cada dia, eu me cerco de pessoas e ideias que me impulsionam, e eu me permito isso.", "Eu reconheço que eu me cerco de pessoas e ideias que me impulsionam, e isso me fortalece.", "Eu escolho acreditar que eu me cerco de pessoas e ideias que me impulsionam, com alegria.", "Todos os dias, eu me cerco de pessoas e ideias que me impulsionam, de forma natural.", "Do fundo do meu coração, eu me cerco de pessoas e ideias que me impulsionam, e isso me fortalece.", "Eu me cerco de pessoas e ideias que me impulsionam, e eu me permito isso.", "Eu me cerco de pessoas e ideias que me impulsionam, hoje e sempre."],
        ["Eu sou persistente e não desisto dos meus sonhos.", "A cada dia, eu sou persistente e não desisto dos meus sonhos.", "Eu sou persistente e não desisto dos meus sonhos, e eu sinto isso no meu corpo.", "Eu sou persistente e não desisto dos meus sonhos, cada vez mais.", "Eu sou persistente e não desisto dos meus sonhos, em paz comigo.", "Todos os dias, eu sou persistente e não desisto dos meus sonhos.", "Eu sei que eu sou persistente e não desisto dos meus sonhos.", "Eu escolho acreditar que eu sou persistente e não desisto dos meus sonhos, de forma natural."],
        ["Eu tenho força para ir além.", "Neste momento, eu tenho força para ir além.", "Eu tenho força para ir além, sem esforço.", "Eu tenho força para ir além, com gratidão.", "Hoje, eu tenho força para ir além.", "Eu reconheço que eu tenho força para ir além, hoje e sempre.", "Eu escolho acreditar que eu tenho força para ir além.", "Eu tenho força para ir além, hoje e sempre."],
    ],
    'relacionamentos': [
        ["Eu construo relações baseadas em respeito e carinho.", "Eu construo relações baseadas em respeito e carinho, com leveza.", "Eu construo relações baseadas em respeito e carinho, com gratidão.", "Naturalmente, eu construo relações baseadas em respeito e carinho.", "Hoje, eu construo relações baseadas em respeito e carinho.", "Eu sinto que eu construo relações baseadas em respeito e carinho.", "A cada respiração, eu construo relações baseadas em respeito e carinho, e eu me permito isso.", "Eu sinto que eu construo relações baseadas em respeito e carinho, com leveza.", "Com calma, eu construo relações baseadas em respeito e carinho, com calma e firmeza."],
        ["Eu me comunico com sinceridade e gentileza.", "Hoje, eu me comunico com sinceridade e gentileza.", "Com gratidão, eu me comunico com sinceridade e gentileza.", "A cada respiração, eu me comunico com sinceridade e gentileza, com leveza.", "Com firmeza, eu me comunico com sinceridade e gentileza, e isso cresce em mim.", "Do fundo do meu coração, eu me comunico com sinceridade e gentileza, e eu me permito isso.", "Eu me comunico com sinceridade e gentileza, sem esforço.", "Eu me comunico com sinceridade e gentileza, e eu mereço isso."],
        ["Eu atraio pessoas que somam na minha vida.", "Eu atraio pessoas que somam na minha vida, em paz comigo.", "Com firmeza, eu atraio pessoas que somam na minha vida.", "Eu sei que eu atraio pessoas que somam na minha vida, sem esforço.", "Do fundo do meu coração, eu atraio pessoas que somam na minha vida.", "Eu atraio pessoas que somam na minha vida, cada vez mais.", "Com gratidão, eu atraio pessoas que somam na minha vida, e eu mereço isso.", "Eu atraio pessoas que somam na minha vida, em todos os momentos."],
        ["Eu sei dizer sim e não com tranquilidade.", "Eu aceito que eu sei dizer sim e não com tranquilidade.", "Naturalmente, eu sei dizer sim e não com tranquilidade.", "Do fundo do meu coração, eu sei dizer sim e não com tranquilidade, de forma natural.", "Com serenidade, eu sei dizer sim e não com tranquilidade, todos os dias.", "Cada vez mais, eu sei dizer sim e não com tranquilidade.", "Eu sei dizer sim e não com tranquilidade, com gratidão.", "Eu sei dizer sim e não com tranquilidade, a cada respiração.", "Eu reconheço que eu sei dizer sim e não com tranquilidade."],
        ["Eu mereço amor, respeito e reciprocidade.", "Eu mereço amor, respeito e reciprocidade, e eu me permito isso.", "Naturalmente, eu mereço amor, respeito e reciprocidade, e eu aceito isso agora.", "Com gratidão, eu mereço amor, respeito e reciprocidade, com alegria.", "Com calma, eu mereço amor, respeito e reciprocidade, em paz comigo.", "Eu mereço amor, respeito e reciprocidade, dia após dia.", "Com serenidade, eu mereço amor, respeito e reciprocidade, a cada respiração.", "Sem esforço, eu mereço amor, respeito e reciprocidade."],
        ["Eu escuto o outro com atenção e empatia.", "Eu escuto o outro com atenção e empatia, e eu me permito isso.", "Eu escuto o outro com atenção e empatia, com leveza.", "Com gratidão, eu escuto o outro com atenção e empatia.", "Do fundo do meu coração, eu escuto o outro com atenção e empatia, e eu aceito isso agora.", "Do fundo do meu coração, eu escuto o outro com atenção e empatia.", "Neste momento, eu escuto o outro com atenção e empatia.", "Neste momento, eu escuto o outro com atenção e empatia, e isso cresce em mim."],
        ["Eu cultivo amizades verdadeiras.", "Eu cultivo amizades verdadeiras, em todos os momentos.", "A partir de agora, eu cultivo amizades verdadeiras.", "Com firmeza, eu cultivo amizades verdadeiras, e eu me permito isso.", "Com calma, eu cultivo amizades verdadeiras, e eu me permito isso.", "Eu cultivo amizades verdadeiras, a cada respiração.", "A cada respiração, eu cultivo amizades verdadeiras.", "Eu cultivo amizades verdadeiras, e isso é verdade para mim.", "Eu cultivo amizades verdadeiras, sem esforço."],
        ["Eu me relaciono sem perder a mim mesmo.", "Eu me relaciono sem perder a mim mesmo, cada vez mais.", "Eu sinto que eu me relaciono sem perder a mim mesmo, em paz comigo.", "A partir de agora, eu me relaciono sem perder a mim mesmo.", "Cada vez mais, eu me relaciono sem perder a mim mesmo, a cada respiração.", "Agora, eu me relaciono sem perder a mim mesmo, e eu me permito isso.", "Naturalmente, eu me relaciono sem perder a mim mesmo.", "Eu me relaciono sem perder a mim mesmo, com leveza."],
        ["Eu perdoo quando posso e me protejo quando preciso.", "Com gratidão, eu perdoo quando posso e me protejo quando preciso.", "Eu perdoo quando posso e me protejo quando preciso, com leveza.", "Com serenidade, eu perdoo quando posso e me protejo quando preciso, a cada respiração.", "Com firmeza, eu perdoo quando posso e me protejo quando preciso.", "A cada dia, eu perdoo quando posso e me protejo quando preciso.", "Sem esforço, eu perdoo quando posso e me protejo quando preciso.", "Eu perdoo quando posso e me protejo quando preciso, e eu me permito isso."],
        ["Eu demonstro afeto com naturalidade.", "Eu reconheço que eu demonstro afeto com naturalidade.", "Eu demonstro afeto com naturalidade, cada vez mais.", "Eu sinto que eu demonstro afeto com naturalidade, com gratidão.", "Neste momento, eu demonstro afeto com naturalidade, e isso cresce em mim.", "Todos os dias, eu demonstro afeto com naturalidade, com leveza.", "Agora, eu demonstro afeto com naturalidade.", "Hoje, eu demonstro afeto com naturalidade, e isso me fortalece.", "Com firmeza, eu demonstro afeto com naturalidade."],
        ["Eu estabeleço limites saudáveis.", "Eu aceito que eu estabeleço limites saudáveis.", "Sem esforço, eu estabeleço limites saudáveis, cada vez mais.", "Hoje, eu estabeleço limites saudáveis.", "Eu estabeleço limites saudáveis, e eu me permito isso.", "Com firmeza, eu estabeleço limites saudáveis.", "Eu estabeleço limites saudáveis, e eu mereço isso.", "Neste momento, eu estabeleço limites saudáveis."],
        ["Eu me abro para relações leves e sinceras.", "Eu me abro para relações leves e sinceras, com alegria.", "Todos os dias, eu me abro para relações leves e sinceras, e isso é verdade para mim.", "Hoje, eu me abro para relações leves e sinceras, todos os dias.", "Eu me abro para relações leves e sinceras, com gratidão.", "Neste momento, eu me abro para relações leves e sinceras.", "Eu me abro para relações leves e sinceras, dia após dia.", "Cada vez mais, eu me abro para relações leves e sinceras."],
        ["Eu valorizo quem está ao meu lado.", "Eu sinto que eu valorizo quem está ao meu lado, a cada respiração.", "A cada dia, eu valorizo quem está ao meu lado.", "Eu escolho acreditar que eu valorizo quem está ao meu lado.", "Com serenidade, eu valorizo quem está ao meu lado, com alegria.", "Eu valorizo quem está ao meu lado, e eu sinto isso no meu corpo.", "A partir de agora, eu valorizo quem está ao meu lado, e isso cresce em mim.", "Eu valorizo quem está ao meu lado, em paz comigo.", "Com serenidade, eu valorizo quem está ao meu lado, cada vez mais."],
        ["Eu resolvo conflitos com diálogo e calma.", "Eu sei que eu resolvo conflitos com diálogo e calma, de forma natural.", "Eu resolvo conflitos com diálogo e calma, e isso é verdade para mim.", "A cada dia, eu resolvo conflitos com diálogo e calma, cada vez mais.", "Com calma, eu resolvo conflitos com diálogo e calma, cada vez mais.", "A cada dia, eu resolvo conflitos com diálogo e calma, em todos os momentos.", "Eu aceito que eu resolvo conflitos com diálogo e calma.", "Eu resolvo conflitos com diálogo e calma, com gratidão."],
        ["Eu estou em paz com meu passado e aberto ao presente.", "Cada vez mais, eu estou em paz com meu passado e aberto ao presente.", "Com firmeza, eu estou em paz com meu passado e aberto ao presente.", "Do fundo do meu coração, eu estou em paz com meu passado e aberto ao presente, sem esforço.", "Eu estou em paz com meu passado e aberto ao presente, e eu sinto isso no meu corpo.", "Com serenidade, eu estou em paz com meu passado e aberto ao presente.", "Neste momento, eu estou em paz com meu passado e aberto ao presente, todos os dias.", "Do fundo do meu coração, eu estou em paz com meu passado e aberto ao presente."],
    ],
    'timidez': [
        ["Eu me sinto à vontade entre as pessoas.", "Neste momento, eu me sinto à vontade entre as pessoas, todos os dias.", "Eu me sinto à vontade entre as pessoas, e eu sinto isso no meu corpo.", "Todos os dias, eu me sinto à vontade entre as pessoas.", "Todos os dias, eu me sinto à vontade entre as pessoas, de forma natural.", "Com serenidade, eu me sinto à vontade entre as pessoas, com leveza.", "Naturalmente, eu me sinto à vontade entre as pessoas, com alegria.", "Eu me sinto à vontade entre as pessoas, com gratidão.", "Do fundo do meu coração, eu me sinto à vontade entre as pessoas."],
        ["Minha voz é importante e merece ser ouvida.", "A partir de agora, minha voz é importante e merece ser ouvida, e eu sinto isso no meu corpo.", "A cada respiração, minha voz é importante e merece ser ouvida, e isso é verdade para mim.", "Com firmeza, minha voz é importante e merece ser ouvida.", "Eu aceito que minha voz é importante e merece ser ouvida, e isso cresce em mim.", "Eu sei que minha voz é importante e merece ser ouvida.", "Minha voz é importante e merece ser ouvida, dia após dia.", "Com gratidão, minha voz é importante e merece ser ouvida."],
        ["Eu converso com naturalidade e simpatia.", "Com firmeza, eu converso com naturalidade e simpatia.", "Eu aceito que eu converso com naturalidade e simpatia, e eu aceito isso agora.", "Com calma, eu converso com naturalidade e simpatia, de forma natural.", "Hoje, eu converso com naturalidade e simpatia.", "Eu converso com naturalidade e simpatia, e isso cresce em mim.", "A cada respiração, eu converso com naturalidade e simpatia.", "Eu converso com naturalidade e simpatia, sem esforço."],
        ["Eu me expresso sem medo de errar.", "Sem esforço, eu me expresso sem medo de errar, e isso cresce em mim.", "Com gratidão, eu me expresso sem medo de errar.", "Neste momento, eu me expresso sem medo de errar, com gratidão.", "Eu me expresso sem medo de errar, com leveza.", "Naturalmente, eu me expresso sem medo de errar.", "Eu me expresso sem medo de errar, de forma natural.", "Eu reconheço que eu me expresso sem medo de errar.", "Do fundo do meu coração, eu me expresso sem medo de errar, todos os dias."],
        ["Eu me apresento com calma e segurança.", "Eu me apresento com calma e segurança, e isso é verdade para mim.", "Do fundo do meu coração, eu me apresento com calma e segurança, todos os dias.", "Agora, eu me apresento com calma e segurança.", "Do fundo do meu coração, eu me apresento com calma e segurança, cada vez mais.", "Com firmeza, eu me apresento com calma e segurança.", "A partir de agora, eu me apresento com calma e segurança, e eu me permito isso.", "Hoje, eu me apresento com calma e segurança."],
        ["Eu sou interessante e tenho muito a compartilhar.", "Eu sei que eu sou interessante e tenho muito a compartilhar.", "Neste momento, eu sou interessante e tenho muito a compartilhar.", "Com serenidade, eu sou interessante e tenho muito a compartilhar.", "Do fundo do meu coração, eu sou interessante e tenho muito a compartilhar.", "A cada dia, eu sou interessante e tenho muito a compartilhar.", "Todos os dias, eu sou interessante e tenho muito a compartilhar, com alegria.", "Do fundo do meu coração, eu sou interessante e tenho muito a compartilhar, em paz comigo."],
        ["Eu respiro fundo e falo com tranquilidade.", "A partir de agora, eu respiro fundo e falo com tranquilidade, cada vez mais.", "Eu aceito que eu respiro fundo e falo com tranquilidade.", "Com calma, eu respiro fundo e falo com tranquilidade, e isso cresce em mim.", "Eu respiro fundo e falo com tranquilidade, a cada respiração.", "Eu respiro fundo e falo com tranquilidade, todos os dias.", "Eu respiro fundo e falo com tranquilidade, e isso me fortalece.", "Eu respiro fundo e falo com tranquilidade, com calma e firmeza.", "Eu respiro fundo e falo com tranquilidade, dia após dia."],
        ["Eu inicio conversas com facilidade.", "Eu inicio conversas com facilidade, com gratidão.", "Eu sei que eu inicio conversas com facilidade, hoje e sempre.", "Agora, eu inicio conversas com facilidade.", "Eu inicio conversas com facilidade, com alegria.", "Eu escolho acreditar que eu inicio conversas com facilidade, em paz comigo.", "Eu inicio conversas com facilidade, e eu me permito isso.", "Com serenidade, eu inicio conversas com facilidade."],
        ["Eu aceito meus nervos e sigo em frente.", "Eu aceito meus nervos e sigo em frente, e eu me permito isso.", "A cada dia, eu aceito meus nervos e sigo em frente, de forma natural.", "A partir de agora, eu aceito meus nervos e sigo em frente, com calma e firmeza.", "Eu sinto que eu aceito meus nervos e sigo em frente.", "Eu aceito meus nervos e sigo em frente, com alegria.", "Eu aceito que eu aceito meus nervos e sigo em frente.", "Com serenidade, eu aceito meus nervos e sigo em frente, com gratidão."],
        ["Eu falo em público com clareza e presença.", "Com calma, eu falo em público com clareza e presença.", "Eu falo em público com clareza e presença, cada vez mais.", "Eu sinto que eu falo em público com clareza e presença, dia após dia.", "Com firmeza, eu falo em público com clareza e presença.", "Eu escolho acreditar que eu falo em público com clareza e presença.", "Eu falo em público com clareza e presença, com gratidão.", "Com serenidade, eu falo em público com clareza e presença.", "Do fundo do meu coração, eu falo em público com clareza e presença, sem esforço."],
        ["Eu me permito ser visto como eu sou.", "Eu me permito ser visto como eu sou, cada vez mais.", "Do fundo do meu coração, eu me permito ser visto como eu sou.", "Com serenidade, eu me permito ser visto como eu sou, com alegria.", "Todos os dias, eu me permito ser visto como eu sou, com leveza.", "Todos os dias, eu me permito ser visto como eu sou, a cada respiração.", "Eu me permito ser visto como eu sou, em paz comigo.", "Eu reconheço que eu me permito ser visto como eu sou, e isso me fortalece."],
        ["Eu faço novas amizades com leveza.", "Todos os dias, eu faço novas amizades com leveza.", "Sem esforço, eu faço novas amizades com leveza.", "Eu faço novas amizades com leveza, e eu sinto isso no meu corpo.", "Eu faço novas amizades com leveza, hoje e sempre.", "Eu faço novas amizades com leveza, cada vez mais.", "Sem esforço, eu faço novas amizades com leveza, todos os dias.", "Com gratidão, eu faço novas amizades com leveza."],
        ["Eu olho nos olhos e sorrio com confiança.", "Eu olho nos olhos e sorrio com confiança, e eu mereço isso.", "Eu olho nos olhos e sorrio com confiança, hoje e sempre.", "Do fundo do meu coração, eu olho nos olhos e sorrio com confiança, sem esforço.", "A partir de agora, eu olho nos olhos e sorrio com confiança.", "Eu olho nos olhos e sorrio com confiança, com gratidão.", "Do fundo do meu coração, eu olho nos olhos e sorrio com confiança, e eu mereço isso.", "Neste momento, eu olho nos olhos e sorrio com confiança.", "Eu reconheço que eu olho nos olhos e sorrio com confiança."],
        ["Eu sou bem-vindo onde eu estiver.", "Eu sou bem-vindo onde eu estiver, com alegria.", "Eu sou bem-vindo onde eu estiver, de forma natural.", "Sem esforço, eu sou bem-vindo onde eu estiver, com gratidão.", "Eu reconheço que eu sou bem-vindo onde eu estiver.", "Eu escolho acreditar que eu sou bem-vindo onde eu estiver.", "Eu sinto que eu sou bem-vindo onde eu estiver.", "Neste momento, eu sou bem-vindo onde eu estiver."],
        ["Eu fico mais à vontade a cada nova experiência.", "Do fundo do meu coração, eu fico mais à vontade a cada nova experiência, e isso é verdade para mim.", "Eu reconheço que eu fico mais à vontade a cada nova experiência, dia após dia.", "Sem esforço, eu fico mais à vontade a cada nova experiência, e eu sinto isso no meu corpo.", "Eu sei que eu fico mais à vontade a cada nova experiência.", "Agora, eu fico mais à vontade a cada nova experiência, cada vez mais.", "Com gratidão, eu fico mais à vontade a cada nova experiência.", "Eu escolho acreditar que eu fico mais à vontade a cada nova experiência, com gratidão."],
    ],
    'calma': [
        ["Eu estou seguro e tranquilo neste momento.", "A cada respiração, eu estou seguro e tranquilo neste momento.", "Com serenidade, eu estou seguro e tranquilo neste momento, cada vez mais.", "Cada vez mais, eu estou seguro e tranquilo neste momento, cada vez mais.", "Eu sei que eu estou seguro e tranquilo neste momento, cada vez mais.", "Do fundo do meu coração, eu estou seguro e tranquilo neste momento, e eu mereço isso.", "Eu estou seguro e tranquilo neste momento, e eu aceito isso agora.", "Com serenidade, eu estou seguro e tranquilo neste momento.", "Eu estou seguro e tranquilo neste momento, sem esforço."],
        ["Minha respiração me traz de volta à calma.", "Sem esforço, minha respiração me traz de volta à calma, e eu mereço isso.", "Minha respiração me traz de volta à calma, e isso é verdade para mim.", "A cada respiração, minha respiração me traz de volta à calma, em todos os momentos.", "Eu escolho acreditar que minha respiração me traz de volta à calma, e eu me permito isso.", "Com firmeza, minha respiração me traz de volta à calma.", "Minha respiração me traz de volta à calma, de forma natural.", "Cada vez mais, minha respiração me traz de volta à calma."],
        ["Eu solto a tensão do meu corpo a cada expiração.", "Agora, eu solto a tensão do meu corpo a cada expiração.", "Eu solto a tensão do meu corpo a cada expiração, e isso é verdade para mim.", "Com firmeza, eu solto a tensão do meu corpo a cada expiração.", "A cada dia, eu solto a tensão do meu corpo a cada expiração, em todos os momentos.", "Eu solto a tensão do meu corpo a cada expiração, e eu sinto isso no meu corpo.", "Com calma, eu solto a tensão do meu corpo a cada expiração, e eu aceito isso agora.", "Com calma, eu solto a tensão do meu corpo a cada expiração, e eu me permito isso."],
        ["Eu lido com os desafios um passo de cada vez.", "Eu reconheço que eu lido com os desafios um passo de cada vez.", "Sem esforço, eu lido com os desafios um passo de cada vez, e isso me fortalece.", "Eu lido com os desafios um passo de cada vez, cada vez mais.", "Eu aceito que eu lido com os desafios um passo de cada vez, todos os dias.", "Com serenidade, eu lido com os desafios um passo de cada vez.", "A partir de agora, eu lido com os desafios um passo de cada vez.", "Eu lido com os desafios um passo de cada vez, com alegria.", "Eu lido com os desafios um passo de cada vez, com leveza."],
        ["Eu escolho paz diante das preocupações.", "Eu escolho paz diante das preocupações, e eu mereço isso.", "Eu escolho paz diante das preocupações, e eu sinto isso no meu corpo.", "Eu reconheço que eu escolho paz diante das preocupações, com gratidão.", "Eu escolho paz diante das preocupações, e eu me permito isso.", "Eu reconheço que eu escolho paz diante das preocupações, em paz comigo.", "Eu aceito que eu escolho paz diante das preocupações.", "Naturalmente, eu escolho paz diante das preocupações."],
        ["Meus pensamentos se acalmam e se organizam.", "Com calma, meus pensamentos se acalmam e se organizam.", "A partir de agora, meus pensamentos se acalmam e se organizam.", "Meus pensamentos se acalmam e se organizam, com calma e firmeza.", "Naturalmente, meus pensamentos se acalmam e se organizam, hoje e sempre.", "Meus pensamentos se acalmam e se organizam, sem esforço.", "Do fundo do meu coração, meus pensamentos se acalmam e se organizam.", "Hoje, meus pensamentos se acalmam e se organizam."],
        ["Eu confio que tudo se resolve no tempo certo.", "Eu confio que tudo se resolve no tempo certo, em paz comigo.", "Hoje, eu confio que tudo se resolve no tempo certo.", "A cada respiração, eu confio que tudo se resolve no tempo certo.", "Com gratidão, eu confio que tudo se resolve no tempo certo, e eu sinto isso no meu corpo.", "Eu confio que tudo se resolve no tempo certo, hoje e sempre.", "Eu confio que tudo se resolve no tempo certo, de forma natural.", "Com firmeza, eu confio que tudo se resolve no tempo certo.", "Naturalmente, eu confio que tudo se resolve no tempo certo, e isso me fortalece."],
        ["Eu me acolho com gentileza nos dias difíceis.", "Neste momento, eu me acolho com gentileza nos dias difíceis.", "Eu me acolho com gentileza nos dias difíceis, e isso é verdade para mim.", "Do fundo do meu coração, eu me acolho com gentileza nos dias difíceis.", "Com calma, eu me acolho com gentileza nos dias difíceis.", "Eu reconheço que eu me acolho com gentileza nos dias difíceis.", "Hoje, eu me acolho com gentileza nos dias difíceis.", "Com serenidade, eu me acolho com gentileza nos dias difíceis."],
        ["Eu volto ao presente sempre que a mente acelera.", "Agora, eu volto ao presente sempre que a mente acelera, com gratidão.", "Eu volto ao presente sempre que a mente acelera, e eu sinto isso no meu corpo.", "Agora, eu volto ao presente sempre que a mente acelera.", "Com gratidão, eu volto ao presente sempre que a mente acelera, e eu aceito isso agora.", "A cada dia, eu volto ao presente sempre que a mente acelera.", "Eu reconheço que eu volto ao presente sempre que a mente acelera, cada vez mais.", "Cada vez mais, eu volto ao presente sempre que a mente acelera."],
        ["Eu mereço leveza e serenidade.", "Eu mereço leveza e serenidade, e isso me fortalece.", "Com calma, eu mereço leveza e serenidade.", "Eu mereço leveza e serenidade, e eu me permito isso.", "Neste momento, eu mereço leveza e serenidade.", "Eu mereço leveza e serenidade, e isso é verdade para mim.", "Agora, eu mereço leveza e serenidade.", "Neste momento, eu mereço leveza e serenidade, a cada respiração.", "Eu mereço leveza e serenidade, com calma e firmeza."],
        ["Eu aceito o que não posso controlar.", "Eu aceito o que não posso controlar, com alegria.", "Neste momento, eu aceito o que não posso controlar, e eu aceito isso agora.", "Neste momento, eu aceito o que não posso controlar.", "Cada vez mais, eu aceito o que não posso controlar.", "Eu aceito o que não posso controlar, sem esforço.", "Com calma, eu aceito o que não posso controlar.", "A partir de agora, eu aceito o que não posso controlar."],
        ["Eu cuido da minha mente com carinho.", "Eu sinto que eu cuido da minha mente com carinho, com gratidão.", "Eu aceito que eu cuido da minha mente com carinho.", "Hoje, eu cuido da minha mente com carinho.", "A cada respiração, eu cuido da minha mente com carinho.", "Eu reconheço que eu cuido da minha mente com carinho.", "Eu cuido da minha mente com carinho, e eu me permito isso.", "Eu cuido da minha mente com carinho, hoje e sempre."],
        ["Eu sou maior do que qualquer preocupação.", "Agora, eu sou maior do que qualquer preocupação.", "Naturalmente, eu sou maior do que qualquer preocupação, hoje e sempre.", "Eu escolho acreditar que eu sou maior do que qualquer preocupação, todos os dias.", "Eu sou maior do que qualquer preocupação, e isso cresce em mim.", "Eu sou maior do que qualquer preocupação, e eu mereço isso.", "Eu sou maior do que qualquer preocupação, cada vez mais.", "Eu reconheço que eu sou maior do que qualquer preocupação.", "Eu sou maior do que qualquer preocupação, em todos os momentos."],
        ["Eu me sinto sereno e centrado.", "Eu me sinto sereno e centrado, e eu me permito isso.", "Eu aceito que eu me sinto sereno e centrado.", "Eu aceito que eu me sinto sereno e centrado, com gratidão.", "Do fundo do meu coração, eu me sinto sereno e centrado, com gratidão.", "Eu me sinto sereno e centrado, em todos os momentos.", "Eu me sinto sereno e centrado, de forma natural.", "Com serenidade, eu me sinto sereno e centrado."],
        ["Eu transformo o estresse em respiração e pausa.", "Eu reconheço que eu transformo o estresse em respiração e pausa, hoje e sempre.", "Neste momento, eu transformo o estresse em respiração e pausa.", "Eu transformo o estresse em respiração e pausa, de forma natural.", "Hoje, eu transformo o estresse em respiração e pausa, cada vez mais.", "A partir de agora, eu transformo o estresse em respiração e pausa.", "Naturalmente, eu transformo o estresse em respiração e pausa, e eu mereço isso.", "Com calma, eu transformo o estresse em respiração e pausa."],
    ],
    'esporte': [
        ["Eu treino com disciplina e prazer.", "Eu treino com disciplina e prazer, em paz comigo.", "Eu sinto que eu treino com disciplina e prazer.", "Eu treino com disciplina e prazer, e eu aceito isso agora.", "Eu aceito que eu treino com disciplina e prazer, cada vez mais.", "Agora, eu treino com disciplina e prazer.", "Do fundo do meu coração, eu treino com disciplina e prazer.", "Eu treino com disciplina e prazer, em todos os momentos.", "Hoje, eu treino com disciplina e prazer."],
        ["Meu corpo responde bem aos meus treinos.", "Meu corpo responde bem aos meus treinos, dia após dia.", "Eu sei que meu corpo responde bem aos meus treinos.", "Meu corpo responde bem aos meus treinos, e eu sinto isso no meu corpo.", "Meu corpo responde bem aos meus treinos, de forma natural.", "Eu escolho acreditar que meu corpo responde bem aos meus treinos, com gratidão.", "Agora, meu corpo responde bem aos meus treinos, com calma e firmeza.", "Cada vez mais, meu corpo responde bem aos meus treinos."],
        ["Eu confio na minha preparação.", "Com firmeza, eu confio na minha preparação.", "Hoje, eu confio na minha preparação.", "Eu confio na minha preparação, com alegria.", "Eu confio na minha preparação, de forma natural.", "Naturalmente, eu confio na minha preparação.", "Do fundo do meu coração, eu confio na minha preparação, e isso me fortalece.", "Eu confio na minha preparação, em todos os momentos."],
        ["Eu mantenho a calma sob pressão.", "Eu mantenho a calma sob pressão, e isso cresce em mim.", "Com calma, eu mantenho a calma sob pressão.", "Eu mantenho a calma sob pressão, cada vez mais.", "A partir de agora, eu mantenho a calma sob pressão, em paz comigo.", "Eu mantenho a calma sob pressão, com alegria.", "A cada dia, eu mantenho a calma sob pressão.", "Eu mantenho a calma sob pressão, com calma e firmeza.", "Eu mantenho a calma sob pressão, em todos os momentos."],
        ["Eu me recupero bem e evoluo a cada semana.", "Eu me recupero bem e evoluo a cada semana, com leveza.", "Eu reconheço que eu me recupero bem e evoluo a cada semana, em todos os momentos.", "Eu me recupero bem e evoluo a cada semana, em paz comigo.", "Eu escolho acreditar que eu me recupero bem e evoluo a cada semana, e eu sinto isso no meu corpo.", "Eu me recupero bem e evoluo a cada semana, de forma natural.", "A cada dia, eu me recupero bem e evoluo a cada semana.", "Naturalmente, eu me recupero bem e evoluo a cada semana, cada vez mais."],
        ["Eu entro em campo com foco e determinação.", "A partir de agora, eu entro em campo com foco e determinação.", "Com serenidade, eu entro em campo com foco e determinação.", "Eu entro em campo com foco e determinação, e eu sinto isso no meu corpo.", "Com serenidade, eu entro em campo com foco e determinação, e eu sinto isso no meu corpo.", "Eu entro em campo com foco e determinação, dia após dia.", "Sem esforço, eu entro em campo com foco e determinação.", "Naturalmente, eu entro em campo com foco e determinação, em paz comigo."],
        ["Eu visualizo meus movimentos com precisão.", "Com serenidade, eu visualizo meus movimentos com precisão.", "Cada vez mais, eu visualizo meus movimentos com precisão.", "Sem esforço, eu visualizo meus movimentos com precisão.", "Eu sei que eu visualizo meus movimentos com precisão, em paz comigo.", "Sem esforço, eu visualizo meus movimentos com precisão, todos os dias.", "Eu aceito que eu visualizo meus movimentos com precisão.", "Eu sinto que eu visualizo meus movimentos com precisão.", "Eu visualizo meus movimentos com precisão, e eu sinto isso no meu corpo."],
        ["Eu aprendo com cada treino e com cada jogo.", "Eu aprendo com cada treino e com cada jogo, sem esforço.", "Neste momento, eu aprendo com cada treino e com cada jogo.", "A cada dia, eu aprendo com cada treino e com cada jogo, cada vez mais.", "Eu aprendo com cada treino e com cada jogo, dia após dia.", "Do fundo do meu coração, eu aprendo com cada treino e com cada jogo, com alegria.", "Eu aprendo com cada treino e com cada jogo, em paz comigo.", "Eu sei que eu aprendo com cada treino e com cada jogo, com gratidão."],
        ["Eu respeito meu ritmo e supero meus limites com segurança.", "A cada respiração, eu respeito meu ritmo e supero meus limites com segurança.", "A partir de agora, eu respeito meu ritmo e supero meus limites com segurança.", "Eu respeito meu ritmo e supero meus limites com segurança, e isso cresce em mim.", "Eu respeito meu ritmo e supero meus limites com segurança, com gratidão.", "Eu escolho acreditar que eu respeito meu ritmo e supero meus limites com segurança, com calma e firmeza.", "Eu respeito meu ritmo e supero meus limites com segurança, e eu mereço isso.", "Eu respeito meu ritmo e supero meus limites com segurança, em todos os momentos."],
        ["Eu sou resistente, ágil e coordenado.", "Cada vez mais, eu sou resistente, ágil e coordenado, e isso é verdade para mim.", "Eu aceito que eu sou resistente, ágil e coordenado.", "Eu sou resistente, ágil e coordenado, a cada respiração.", "Eu sou resistente, ágil e coordenado, cada vez mais.", "Com calma, eu sou resistente, ágil e coordenado.", "Com calma, eu sou resistente, ágil e coordenado, com alegria.", "Eu sou resistente, ágil e coordenado, e eu sinto isso no meu corpo.", "Eu reconheço que eu sou resistente, ágil e coordenado, sem esforço."],
        ["Eu me dedico ao processo e aproveito o caminho.", "A partir de agora, eu me dedico ao processo e aproveito o caminho, e isso é verdade para mim.", "Sem esforço, eu me dedico ao processo e aproveito o caminho, com calma e firmeza.", "A cada respiração, eu me dedico ao processo e aproveito o caminho, e eu me permito isso.", "Todos os dias, eu me dedico ao processo e aproveito o caminho, e eu aceito isso agora.", "Eu escolho acreditar que eu me dedico ao processo e aproveito o caminho.", "Eu sei que eu me dedico ao processo e aproveito o caminho, cada vez mais.", "Eu aceito que eu me dedico ao processo e aproveito o caminho."],
        ["Eu competo comigo mesmo para ser melhor.", "Cada vez mais, eu competo comigo mesmo para ser melhor.", "Eu competo comigo mesmo para ser melhor, e eu sinto isso no meu corpo.", "Hoje, eu competo comigo mesmo para ser melhor, com leveza.", "Eu competo comigo mesmo para ser melhor, e eu mereço isso.", "Com gratidão, eu competo comigo mesmo para ser melhor, em todos os momentos.", "A cada respiração, eu competo comigo mesmo para ser melhor, todos os dias.", "Com serenidade, eu competo comigo mesmo para ser melhor, com gratidão."],
        ["Eu me sinto forte e cheio de energia.", "Eu sei que eu me sinto forte e cheio de energia.", "Sem esforço, eu me sinto forte e cheio de energia.", "Eu sei que eu me sinto forte e cheio de energia, a cada respiração.", "A partir de agora, eu me sinto forte e cheio de energia, com calma e firmeza.", "Com serenidade, eu me sinto forte e cheio de energia, sem esforço.", "Eu me sinto forte e cheio de energia, e eu sinto isso no meu corpo.", "Eu sinto que eu me sinto forte e cheio de energia, a cada respiração.", "Eu me sinto forte e cheio de energia, e isso me fortalece."],
        ["Eu lido com derrotas e crio vitórias.", "Eu lido com derrotas e crio vitórias, com alegria.", "Eu lido com derrotas e crio vitórias, em todos os momentos.", "Com firmeza, eu lido com derrotas e crio vitórias.", "Eu lido com derrotas e crio vitórias, e isso cresce em mim.", "A cada dia, eu lido com derrotas e crio vitórias, com leveza.", "Eu lido com derrotas e crio vitórias, com calma e firmeza.", "Cada vez mais, eu lido com derrotas e crio vitórias, com calma e firmeza."],
        ["Eu desfruto do esporte como parte da minha vida.", "Eu desfruto do esporte como parte da minha vida, com gratidão.", "Eu desfruto do esporte como parte da minha vida, e isso é verdade para mim.", "Com calma, eu desfruto do esporte como parte da minha vida.", "Eu desfruto do esporte como parte da minha vida, e eu aceito isso agora.", "Agora, eu desfruto do esporte como parte da minha vida.", "Eu desfruto do esporte como parte da minha vida, com alegria.", "Eu desfruto do esporte como parte da minha vida, com leveza."],
    ],
    'criatividade': [
        ["Minhas ideias fluem com liberdade.", "Eu sei que minhas ideias fluem com liberdade.", "A cada respiração, minhas ideias fluem com liberdade, dia após dia.", "Com serenidade, minhas ideias fluem com liberdade.", "Hoje, minhas ideias fluem com liberdade, todos os dias.", "Minhas ideias fluem com liberdade, e eu sinto isso no meu corpo.", "Naturalmente, minhas ideias fluem com liberdade, e isso me fortalece.", "Minhas ideias fluem com liberdade, a cada respiração.", "Eu aceito que minhas ideias fluem com liberdade."],
        ["Eu sou uma fonte de criatividade.", "Com firmeza, eu sou uma fonte de criatividade, com gratidão.", "Eu reconheço que eu sou uma fonte de criatividade, hoje e sempre.", "Cada vez mais, eu sou uma fonte de criatividade.", "Hoje, eu sou uma fonte de criatividade, em todos os momentos.", "Hoje, eu sou uma fonte de criatividade.", "Com calma, eu sou uma fonte de criatividade.", "A cada dia, eu sou uma fonte de criatividade, a cada respiração."],
        ["Eu me permito experimentar e errar.", "Agora, eu me permito experimentar e errar.", "Eu me permito experimentar e errar, todos os dias.", "Hoje, eu me permito experimentar e errar, e eu aceito isso agora.", "Eu me permito experimentar e errar, dia após dia.", "Eu me permito experimentar e errar, com leveza.", "Cada vez mais, eu me permito experimentar e errar, com leveza.", "Com calma, eu me permito experimentar e errar."],
        ["Eu enxergo soluções novas com facilidade.", "A partir de agora, eu enxergo soluções novas com facilidade.", "Cada vez mais, eu enxergo soluções novas com facilidade, e isso cresce em mim.", "Eu enxergo soluções novas com facilidade, com gratidão.", "Cada vez mais, eu enxergo soluções novas com facilidade.", "Eu enxergo soluções novas com facilidade, em paz comigo.", "Eu enxergo soluções novas com facilidade, e isso cresce em mim.", "Eu aceito que eu enxergo soluções novas com facilidade.", "Sem esforço, eu enxergo soluções novas com facilidade, e isso é verdade para mim."],
        ["Eu me inspiro no mundo ao meu redor.", "Com calma, eu me inspiro no mundo ao meu redor.", "Eu aceito que eu me inspiro no mundo ao meu redor, em todos os momentos.", "Naturalmente, eu me inspiro no mundo ao meu redor, com gratidão.", "Eu me inspiro no mundo ao meu redor, e isso é verdade para mim.", "Com serenidade, eu me inspiro no mundo ao meu redor.", "Eu me inspiro no mundo ao meu redor, e isso me fortalece.", "Agora, eu me inspiro no mundo ao meu redor, em paz comigo."],
        ["Eu crio com prazer e sem julgamento.", "A cada dia, eu crio com prazer e sem julgamento, com leveza.", "Com firmeza, eu crio com prazer e sem julgamento.", "Agora, eu crio com prazer e sem julgamento.", "Eu escolho acreditar que eu crio com prazer e sem julgamento.", "Eu sinto que eu crio com prazer e sem julgamento.", "Todos os dias, eu crio com prazer e sem julgamento, com calma e firmeza.", "Eu crio com prazer e sem julgamento, e isso me fortalece."],
        ["Minha imaginação é rica e generosa.", "Minha imaginação é rica e generosa, sem esforço.", "Minha imaginação é rica e generosa, com gratidão.", "Com gratidão, minha imaginação é rica e generosa, com calma e firmeza.", "Do fundo do meu coração, minha imaginação é rica e generosa, com calma e firmeza.", "Minha imaginação é rica e generosa, e eu sinto isso no meu corpo.", "Todos os dias, minha imaginação é rica e generosa.", "Minha imaginação é rica e generosa, e eu me permito isso.", "Com serenidade, minha imaginação é rica e generosa, e isso é verdade para mim."],
        ["Eu transformo ideias em projetos reais.", "A partir de agora, eu transformo ideias em projetos reais, e eu aceito isso agora.", "Eu sei que eu transformo ideias em projetos reais.", "Eu transformo ideias em projetos reais, e eu sinto isso no meu corpo.", "Eu sinto que eu transformo ideias em projetos reais.", "Com calma, eu transformo ideias em projetos reais.", "Com gratidão, eu transformo ideias em projetos reais, e isso é verdade para mim.", "A cada dia, eu transformo ideias em projetos reais, e eu mereço isso."],
        ["Eu confio na minha voz criativa.", "Neste momento, eu confio na minha voz criativa.", "Eu confio na minha voz criativa, a cada respiração.", "Eu escolho acreditar que eu confio na minha voz criativa, em paz comigo.", "Com firmeza, eu confio na minha voz criativa.", "Todos os dias, eu confio na minha voz criativa, hoje e sempre.", "Com gratidão, eu confio na minha voz criativa, e isso cresce em mim.", "A cada dia, eu confio na minha voz criativa."],
        ["Eu encontro inspiração nas coisas simples.", "Eu encontro inspiração nas coisas simples, e eu mereço isso.", "Eu encontro inspiração nas coisas simples, em paz comigo.", "Eu encontro inspiração nas coisas simples, e isso me fortalece.", "Eu encontro inspiração nas coisas simples, com calma e firmeza.", "Eu encontro inspiração nas coisas simples, de forma natural.", "Eu encontro inspiração nas coisas simples, e isso cresce em mim.", "Do fundo do meu coração, eu encontro inspiração nas coisas simples.", "Eu aceito que eu encontro inspiração nas coisas simples."],
        ["Eu termino o que eu crio e compartilho com orgulho.", "Hoje, eu termino o que eu crio e compartilho com orgulho, de forma natural.", "Eu termino o que eu crio e compartilho com orgulho, e eu sinto isso no meu corpo.", "Com serenidade, eu termino o que eu crio e compartilho com orgulho.", "Eu termino o que eu crio e compartilho com orgulho, a cada respiração.", "A cada respiração, eu termino o que eu crio e compartilho com orgulho.", "Naturalmente, eu termino o que eu crio e compartilho com orgulho.", "Eu termino o que eu crio e compartilho com orgulho, e eu me permito isso."],
        ["Eu me abro para novas perspectivas.", "Com gratidão, eu me abro para novas perspectivas, com alegria.", "A cada respiração, eu me abro para novas perspectivas.", "Todos os dias, eu me abro para novas perspectivas, a cada respiração.", "Eu me abro para novas perspectivas, com calma e firmeza.", "Com serenidade, eu me abro para novas perspectivas, e isso cresce em mim.", "Eu aceito que eu me abro para novas perspectivas.", "Eu me abro para novas perspectivas, em paz comigo."],
        ["Eu crio todos os dias, mesmo que pouco.", "Todos os dias, eu crio todos os dias, mesmo que pouco.", "Eu aceito que eu crio todos os dias, mesmo que pouco.", "Eu crio todos os dias, mesmo que pouco, de forma natural.", "Eu crio todos os dias, mesmo que pouco, e isso cresce em mim.", "Cada vez mais, eu crio todos os dias, mesmo que pouco, e eu aceito isso agora.", "A cada respiração, eu crio todos os dias, mesmo que pouco.", "A cada dia, eu crio todos os dias, mesmo que pouco.", "A partir de agora, eu crio todos os dias, mesmo que pouco, com alegria."],
        ["Eu deixo a criatividade me guiar.", "Do fundo do meu coração, eu deixo a criatividade me guiar.", "Cada vez mais, eu deixo a criatividade me guiar.", "Sem esforço, eu deixo a criatividade me guiar, em paz comigo.", "Eu deixo a criatividade me guiar, a cada respiração.", "Eu deixo a criatividade me guiar, dia após dia.", "Eu aceito que eu deixo a criatividade me guiar, com gratidão.", "Eu deixo a criatividade me guiar, com leveza."],
        ["Eu gosto de fazer arte do meu jeito.", "Eu sei que eu gosto de fazer arte do meu jeito, e eu mereço isso.", "Naturalmente, eu gosto de fazer arte do meu jeito.", "Eu gosto de fazer arte do meu jeito, e eu sinto isso no meu corpo.", "Eu gosto de fazer arte do meu jeito, em paz comigo.", "Sem esforço, eu gosto de fazer arte do meu jeito, a cada respiração.", "Do fundo do meu coração, eu gosto de fazer arte do meu jeito.", "Neste momento, eu gosto de fazer arte do meu jeito."],
    ],
    'carreira': [
        ["Eu faço um trabalho de qualidade e me orgulho dele.", "Agora, eu faço um trabalho de qualidade e me orgulho dele.", "Naturalmente, eu faço um trabalho de qualidade e me orgulho dele.", "Do fundo do meu coração, eu faço um trabalho de qualidade e me orgulho dele, sem esforço.", "Eu faço um trabalho de qualidade e me orgulho dele, dia após dia.", "Eu sei que eu faço um trabalho de qualidade e me orgulho dele, e eu aceito isso agora.", "Eu reconheço que eu faço um trabalho de qualidade e me orgulho dele, em todos os momentos.", "Sem esforço, eu faço um trabalho de qualidade e me orgulho dele, e isso cresce em mim.", "Agora, eu faço um trabalho de qualidade e me orgulho dele, cada vez mais."],
        ["Eu me preparo bem para cada oportunidade.", "A cada dia, eu me preparo bem para cada oportunidade, e eu mereço isso.", "Eu me preparo bem para cada oportunidade, sem esforço.", "Do fundo do meu coração, eu me preparo bem para cada oportunidade.", "Agora, eu me preparo bem para cada oportunidade.", "Eu sei que eu me preparo bem para cada oportunidade, em todos os momentos.", "Eu me preparo bem para cada oportunidade, e isso me fortalece.", "Eu reconheço que eu me preparo bem para cada oportunidade."],
        ["Eu sou reconhecido pelo meu esforço e competência.", "A cada dia, eu sou reconhecido pelo meu esforço e competência, todos os dias.", "Do fundo do meu coração, eu sou reconhecido pelo meu esforço e competência, com leveza.", "Todos os dias, eu sou reconhecido pelo meu esforço e competência.", "Naturalmente, eu sou reconhecido pelo meu esforço e competência, com calma e firmeza.", "Naturalmente, eu sou reconhecido pelo meu esforço e competência, com alegria.", "Eu sou reconhecido pelo meu esforço e competência, com leveza.", "A partir de agora, eu sou reconhecido pelo meu esforço e competência, hoje e sempre."],
        ["Eu me comunico com clareza no ambiente profissional.", "Hoje, eu me comunico com clareza no ambiente profissional, e eu mereço isso.", "Cada vez mais, eu me comunico com clareza no ambiente profissional.", "Todos os dias, eu me comunico com clareza no ambiente profissional, todos os dias.", "Naturalmente, eu me comunico com clareza no ambiente profissional.", "Cada vez mais, eu me comunico com clareza no ambiente profissional, e eu aceito isso agora.", "Eu me comunico com clareza no ambiente profissional, todos os dias.", "Todos os dias, eu me comunico com clareza no ambiente profissional, e eu sinto isso no meu corpo.", "Agora, eu me comunico com clareza no ambiente profissional, com alegria."],
        ["Eu aprendo continuamente e me desenvolvo.", "Do fundo do meu coração, eu aprendo continuamente e me desenvolvo, sem esforço.", "Eu aprendo continuamente e me desenvolvo, hoje e sempre.", "Eu aprendo continuamente e me desenvolvo, de forma natural.", "Eu aprendo continuamente e me desenvolvo, em todos os momentos.", "Eu aprendo continuamente e me desenvolvo, e isso é verdade para mim.", "Agora, eu aprendo continuamente e me desenvolvo.", "Naturalmente, eu aprendo continuamente e me desenvolvo, com calma e firmeza."],
        ["Eu encaro entrevistas com calma e segurança.", "Eu encaro entrevistas com calma e segurança, hoje e sempre.", "Eu encaro entrevistas com calma e segurança, e eu aceito isso agora.", "Eu encaro entrevistas com calma e segurança, e isso me fortalece.", "Todos os dias, eu encaro entrevistas com calma e segurança.", "Eu encaro entrevistas com calma e segurança, e eu me permito isso.", "Hoje, eu encaro entrevistas com calma e segurança, em paz comigo.", "Eu reconheço que eu encaro entrevistas com calma e segurança."],
        ["Eu construo uma carreira alinhada ao meu propósito.", "Com calma, eu construo uma carreira alinhada ao meu propósito, com gratidão.", "Do fundo do meu coração, eu construo uma carreira alinhada ao meu propósito, com gratidão.", "Eu sei que eu construo uma carreira alinhada ao meu propósito.", "A cada respiração, eu construo uma carreira alinhada ao meu propósito, todos os dias.", "A cada respiração, eu construo uma carreira alinhada ao meu propósito, com alegria.", "Neste momento, eu construo uma carreira alinhada ao meu propósito.", "A cada respiração, eu construo uma carreira alinhada ao meu propósito.", "A cada dia, eu construo uma carreira alinhada ao meu propósito, de forma natural."],
        ["Eu resolvo problemas com criatividade e foco.", "Eu resolvo problemas com criatividade e foco, de forma natural.", "Eu resolvo problemas com criatividade e foco, hoje e sempre.", "Eu resolvo problemas com criatividade e foco, em paz comigo.", "Com serenidade, eu resolvo problemas com criatividade e foco.", "A cada dia, eu resolvo problemas com criatividade e foco.", "Do fundo do meu coração, eu resolvo problemas com criatividade e foco, em todos os momentos.", "Eu sinto que eu resolvo problemas com criatividade e foco."],
        ["Eu colaboro bem com minha equipe.", "Eu colaboro bem com minha equipe, dia após dia.", "Sem esforço, eu colaboro bem com minha equipe, dia após dia.", "Eu colaboro bem com minha equipe, hoje e sempre.", "Eu colaboro bem com minha equipe, e eu me permito isso.", "Eu aceito que eu colaboro bem com minha equipe, com leveza.", "Eu colaboro bem com minha equipe, e eu mereço isso.", "Com gratidão, eu colaboro bem com minha equipe, com gratidão."],
        ["Eu peço o que mereço com respeito e firmeza.", "Eu peço o que mereço com respeito e firmeza, e isso me fortalece.", "A cada dia, eu peço o que mereço com respeito e firmeza, e isso é verdade para mim.", "Eu escolho acreditar que eu peço o que mereço com respeito e firmeza, com gratidão.", "Eu peço o que mereço com respeito e firmeza, e eu sinto isso no meu corpo.", "Do fundo do meu coração, eu peço o que mereço com respeito e firmeza, e eu sinto isso no meu corpo.", "Todos os dias, eu peço o que mereço com respeito e firmeza.", "A cada respiração, eu peço o que mereço com respeito e firmeza, hoje e sempre.", "Com serenidade, eu peço o que mereço com respeito e firmeza, sem esforço."],
        ["Eu me destaco pela minha dedicação.", "Eu escolho acreditar que eu me destaco pela minha dedicação.", "Eu me destaco pela minha dedicação, e eu me permito isso.", "Do fundo do meu coração, eu me destaco pela minha dedicação, e isso me fortalece.", "Sem esforço, eu me destaco pela minha dedicação, e eu me permito isso.", "Eu me destaco pela minha dedicação, e eu mereço isso.", "Eu me destaco pela minha dedicação, hoje e sempre.", "Eu me destaco pela minha dedicação, de forma natural."],
        ["Eu equilibro trabalho e descanso.", "Eu equilibro trabalho e descanso, cada vez mais.", "Eu equilibro trabalho e descanso, a cada respiração.", "Eu equilibro trabalho e descanso, dia após dia.", "Cada vez mais, eu equilibro trabalho e descanso.", "Naturalmente, eu equilibro trabalho e descanso.", "Do fundo do meu coração, eu equilibro trabalho e descanso.", "Com serenidade, eu equilibro trabalho e descanso."],
        ["Eu estou aberto a novas oportunidades.", "Sem esforço, eu estou aberto a novas oportunidades.", "Eu estou aberto a novas oportunidades, e eu mereço isso.", "Eu estou aberto a novas oportunidades, e isso cresce em mim.", "Eu estou aberto a novas oportunidades, cada vez mais.", "Com gratidão, eu estou aberto a novas oportunidades, hoje e sempre.", "Com gratidão, eu estou aberto a novas oportunidades, e eu aceito isso agora.", "Eu estou aberto a novas oportunidades, com leveza.", "Todos os dias, eu estou aberto a novas oportunidades."],
        ["Eu entrego resultados com consistência.", "Eu entrego resultados com consistência, a cada respiração.", "Com firmeza, eu entrego resultados com consistência.", "Todos os dias, eu entrego resultados com consistência, todos os dias.", "Com serenidade, eu entrego resultados com consistência, e isso é verdade para mim.", "Eu entrego resultados com consistência, e eu me permito isso.", "Eu sinto que eu entrego resultados com consistência, e isso cresce em mim.", "Eu entrego resultados com consistência, e eu mereço isso."],
        ["Eu confio no meu valor profissional.", "Com serenidade, eu confio no meu valor profissional, em todos os momentos.", "Eu confio no meu valor profissional, sem esforço.", "Com gratidão, eu confio no meu valor profissional, e eu sinto isso no meu corpo.", "Com gratidão, eu confio no meu valor profissional.", "Eu confio no meu valor profissional, dia após dia.", "Com calma, eu confio no meu valor profissional, cada vez mais.", "Com calma, eu confio no meu valor profissional."],
    ],
    'amorproprio': [
        ["Eu me trato com carinho e respeito.", "Eu sei que eu me trato com carinho e respeito.", "Com calma, eu me trato com carinho e respeito, com calma e firmeza.", "Eu reconheço que eu me trato com carinho e respeito.", "Cada vez mais, eu me trato com carinho e respeito.", "Eu me trato com carinho e respeito, a cada respiração.", "Eu me trato com carinho e respeito, sem esforço.", "A cada respiração, eu me trato com carinho e respeito, com gratidão.", "Eu me trato com carinho e respeito, cada vez mais."],
        ["Eu mereço amor exatamente como eu sou.", "Eu mereço amor exatamente como eu sou, e isso cresce em mim.", "Eu mereço amor exatamente como eu sou, hoje e sempre.", "Eu sei que eu mereço amor exatamente como eu sou, em todos os momentos.", "Eu mereço amor exatamente como eu sou, e eu mereço isso.", "Eu mereço amor exatamente como eu sou, com leveza.", "A partir de agora, eu mereço amor exatamente como eu sou.", "Todos os dias, eu mereço amor exatamente como eu sou."],
        ["Eu me perdoo pelos erros do passado.", "Eu aceito que eu me perdoo pelos erros do passado.", "Eu reconheço que eu me perdoo pelos erros do passado.", "Eu sei que eu me perdoo pelos erros do passado, hoje e sempre.", "Com gratidão, eu me perdoo pelos erros do passado.", "Eu me perdoo pelos erros do passado, e isso me fortalece.", "Com firmeza, eu me perdoo pelos erros do passado.", "Neste momento, eu me perdoo pelos erros do passado, a cada respiração."],
        ["Eu cuido de mim como cuido de quem eu amo.", "Eu cuido de mim como cuido de quem eu amo, e eu sinto isso no meu corpo.", "A partir de agora, eu cuido de mim como cuido de quem eu amo, de forma natural.", "Eu cuido de mim como cuido de quem eu amo, com calma e firmeza.", "Eu cuido de mim como cuido de quem eu amo, hoje e sempre.", "Eu reconheço que eu cuido de mim como cuido de quem eu amo.", "Com calma, eu cuido de mim como cuido de quem eu amo, e isso cresce em mim.", "Eu cuido de mim como cuido de quem eu amo, com gratidão.", "Todos os dias, eu cuido de mim como cuido de quem eu amo, de forma natural."],
        ["Eu me aceito por inteiro.", "Todos os dias, eu me aceito por inteiro, a cada respiração.", "Eu me aceito por inteiro, dia após dia.", "Eu me aceito por inteiro, com calma e firmeza.", "Com firmeza, eu me aceito por inteiro.", "Eu sinto que eu me aceito por inteiro.", "Do fundo do meu coração, eu me aceito por inteiro.", "Neste momento, eu me aceito por inteiro, com leveza."],
        ["Eu falo comigo mesmo com gentileza.", "Neste momento, eu falo comigo mesmo com gentileza.", "Eu falo comigo mesmo com gentileza, sem esforço.", "Hoje, eu falo comigo mesmo com gentileza, a cada respiração.", "Eu reconheço que eu falo comigo mesmo com gentileza.", "Eu falo comigo mesmo com gentileza, e eu mereço isso.", "Com firmeza, eu falo comigo mesmo com gentileza, e isso me fortalece.", "Naturalmente, eu falo comigo mesmo com gentileza."],
        ["Eu sou digno de coisas boas.", "Eu sou digno de coisas boas, com leveza.", "Eu sou digno de coisas boas, hoje e sempre.", "Com serenidade, eu sou digno de coisas boas, a cada respiração.", "Eu sou digno de coisas boas, e eu sinto isso no meu corpo.", "Com serenidade, eu sou digno de coisas boas.", "Neste momento, eu sou digno de coisas boas.", "Eu escolho acreditar que eu sou digno de coisas boas, a cada respiração.", "Eu sou digno de coisas boas, sem esforço."],
        ["Eu respeito meus limites e minhas necessidades.", "A cada respiração, eu respeito meus limites e minhas necessidades, cada vez mais.", "Eu reconheço que eu respeito meus limites e minhas necessidades, de forma natural.", "A partir de agora, eu respeito meus limites e minhas necessidades.", "Com calma, eu respeito meus limites e minhas necessidades, e isso é verdade para mim.", "Eu respeito meus limites e minhas necessidades, de forma natural.", "Naturalmente, eu respeito meus limites e minhas necessidades.", "Eu respeito meus limites e minhas necessidades, e eu aceito isso agora."],
        ["Eu me orgulho da pessoa que eu estou me tornando.", "Eu me orgulho da pessoa que eu estou me tornando, e eu sinto isso no meu corpo.", "Eu aceito que eu me orgulho da pessoa que eu estou me tornando, em todos os momentos.", "Eu me orgulho da pessoa que eu estou me tornando, hoje e sempre.", "Com firmeza, eu me orgulho da pessoa que eu estou me tornando.", "Eu aceito que eu me orgulho da pessoa que eu estou me tornando.", "Neste momento, eu me orgulho da pessoa que eu estou me tornando.", "Eu me orgulho da pessoa que eu estou me tornando, em paz comigo."],
        ["Eu sou único e isso é uma força.", "Eu sou único e isso é uma força, com alegria.", "Cada vez mais, eu sou único e isso é uma força.", "Eu aceito que eu sou único e isso é uma força.", "Com serenidade, eu sou único e isso é uma força, sem esforço.", "Com firmeza, eu sou único e isso é uma força, e eu sinto isso no meu corpo.", "Eu sou único e isso é uma força, cada vez mais.", "Naturalmente, eu sou único e isso é uma força.", "Eu sou único e isso é uma força, e isso é verdade para mim."],
        ["Eu me dou permissão para descansar.", "Com gratidão, eu me dou permissão para descansar.", "Agora, eu me dou permissão para descansar, cada vez mais.", "Todos os dias, eu me dou permissão para descansar, e isso cresce em mim.", "Eu me dou permissão para descansar, e eu sinto isso no meu corpo.", "Sem esforço, eu me dou permissão para descansar.", "Eu me dou permissão para descansar, a cada respiração.", "Eu reconheço que eu me dou permissão para descansar."],
        ["Eu me escolho com amor.", "Eu me escolho com amor, todos os dias.", "Com gratidão, eu me escolho com amor, em todos os momentos.", "Naturalmente, eu me escolho com amor, e isso cresce em mim.", "Eu aceito que eu me escolho com amor.", "Eu me escolho com amor, e eu me permito isso.", "Sem esforço, eu me escolho com amor, em todos os momentos.", "Todos os dias, eu me escolho com amor, todos os dias."],
        ["Eu valorizo minha história.", "Eu valorizo minha história, com gratidão.", "Eu valorizo minha história, a cada respiração.", "Eu valorizo minha história, e eu mereço isso.", "Com calma, eu valorizo minha história.", "Agora, eu valorizo minha história, e eu me permito isso.", "Agora, eu valorizo minha história.", "A cada respiração, eu valorizo minha história.", "Eu valorizo minha história, e isso cresce em mim."],
        ["Eu me sinto em casa dentro de mim.", "Eu me sinto em casa dentro de mim, hoje e sempre.", "Eu me sinto em casa dentro de mim, e eu sinto isso no meu corpo.", "Hoje, eu me sinto em casa dentro de mim, e isso é verdade para mim.", "A partir de agora, eu me sinto em casa dentro de mim.", "Sem esforço, eu me sinto em casa dentro de mim.", "Eu me sinto em casa dentro de mim, com leveza.", "Cada vez mais, eu me sinto em casa dentro de mim."],
        ["Eu sou minha melhor companhia.", "A cada dia, eu sou minha melhor companhia.", "Eu sou minha melhor companhia, e eu me permito isso.", "Sem esforço, eu sou minha melhor companhia, e isso cresce em mim.", "Do fundo do meu coração, eu sou minha melhor companhia.", "Eu sou minha melhor companhia, com calma e firmeza.", "Do fundo do meu coração, eu sou minha melhor companhia, e eu me permito isso.", "A partir de agora, eu sou minha melhor companhia."],
    ],
    'gratidao': [
        ["Eu agradeço pelas coisas boas da minha vida.", "Hoje, eu agradeço pelas coisas boas da minha vida, todos os dias.", "Neste momento, eu agradeço pelas coisas boas da minha vida, com alegria.", "Eu agradeço pelas coisas boas da minha vida, hoje e sempre.", "Eu agradeço pelas coisas boas da minha vida, com leveza.", "Cada vez mais, eu agradeço pelas coisas boas da minha vida, e isso cresce em mim.", "A cada dia, eu agradeço pelas coisas boas da minha vida, cada vez mais.", "Eu reconheço que eu agradeço pelas coisas boas da minha vida, com gratidão.", "Eu agradeço pelas coisas boas da minha vida, e isso cresce em mim."],
        ["Eu encontro alegria nos pequenos momentos.", "Cada vez mais, eu encontro alegria nos pequenos momentos, e eu mereço isso.", "Eu encontro alegria nos pequenos momentos, de forma natural.", "Do fundo do meu coração, eu encontro alegria nos pequenos momentos.", "Com serenidade, eu encontro alegria nos pequenos momentos, a cada respiração.", "Eu encontro alegria nos pequenos momentos, e isso é verdade para mim.", "Cada vez mais, eu encontro alegria nos pequenos momentos.", "Eu encontro alegria nos pequenos momentos, dia após dia."],
        ["Eu sou grato por mais um dia de vida.", "Eu sou grato por mais um dia de vida, com alegria.", "Cada vez mais, eu sou grato por mais um dia de vida.", "A cada respiração, eu sou grato por mais um dia de vida, e isso cresce em mim.", "Eu reconheço que eu sou grato por mais um dia de vida, e eu aceito isso agora.", "Eu sinto que eu sou grato por mais um dia de vida.", "Eu sou grato por mais um dia de vida, com calma e firmeza.", "Naturalmente, eu sou grato por mais um dia de vida, com leveza."],
        ["Eu vejo beleza no que está ao meu redor.", "Agora, eu vejo beleza no que está ao meu redor, em paz comigo.", "Eu vejo beleza no que está ao meu redor, e eu aceito isso agora.", "Eu vejo beleza no que está ao meu redor, em paz comigo.", "Com firmeza, eu vejo beleza no que está ao meu redor, a cada respiração.", "Eu reconheço que eu vejo beleza no que está ao meu redor.", "Com gratidão, eu vejo beleza no que está ao meu redor, de forma natural.", "Todos os dias, eu vejo beleza no que está ao meu redor.", "Eu vejo beleza no que está ao meu redor, hoje e sempre."],
        ["Eu sorrio com facilidade e sinceridade.", "Naturalmente, eu sorrio com facilidade e sinceridade.", "Eu sorrio com facilidade e sinceridade, e isso me fortalece.", "Sem esforço, eu sorrio com facilidade e sinceridade, a cada respiração.", "Com firmeza, eu sorrio com facilidade e sinceridade, a cada respiração.", "Com calma, eu sorrio com facilidade e sinceridade.", "Todos os dias, eu sorrio com facilidade e sinceridade.", "Eu sorrio com facilidade e sinceridade, e eu sinto isso no meu corpo."],
        ["Eu valorizo as pessoas que cuidam de mim.", "Eu valorizo as pessoas que cuidam de mim, a cada respiração.", "Eu valorizo as pessoas que cuidam de mim, com alegria.", "Eu valorizo as pessoas que cuidam de mim, e eu me permito isso.", "Eu valorizo as pessoas que cuidam de mim, e isso é verdade para mim.", "Eu valorizo as pessoas que cuidam de mim, e eu mereço isso.", "Eu valorizo as pessoas que cuidam de mim, hoje e sempre.", "Eu sei que eu valorizo as pessoas que cuidam de mim, e isso cresce em mim."],
        ["Eu atraio boas energias com minha atitude.", "Eu atraio boas energias com minha atitude, com leveza.", "Eu sinto que eu atraio boas energias com minha atitude, e isso me fortalece.", "Eu sei que eu atraio boas energias com minha atitude.", "Eu atraio boas energias com minha atitude, e isso me fortalece.", "Cada vez mais, eu atraio boas energias com minha atitude, cada vez mais.", "Eu atraio boas energias com minha atitude, e eu sinto isso no meu corpo.", "Eu reconheço que eu atraio boas energias com minha atitude, com calma e firmeza.", "Hoje, eu atraio boas energias com minha atitude."],
        ["Eu escolho o lado luminoso de cada situação.", "Cada vez mais, eu escolho o lado luminoso de cada situação.", "Eu escolho o lado luminoso de cada situação, todos os dias.", "Todos os dias, eu escolho o lado luminoso de cada situação, com calma e firmeza.", "Eu escolho o lado luminoso de cada situação, e eu me permito isso.", "Naturalmente, eu escolho o lado luminoso de cada situação.", "Sem esforço, eu escolho o lado luminoso de cada situação, com calma e firmeza.", "A cada respiração, eu escolho o lado luminoso de cada situação, em paz comigo."],
        ["Eu me sinto leve, feliz e em paz.", "Cada vez mais, eu me sinto leve, feliz e em paz, com leveza.", "Eu reconheço que eu me sinto leve, feliz e em paz.", "Eu me sinto leve, feliz e em paz, com leveza.", "Eu me sinto leve, feliz e em paz, todos os dias.", "Eu escolho acreditar que eu me sinto leve, feliz e em paz, com alegria.", "Eu me sinto leve, feliz e em paz, com gratidão.", "A cada respiração, eu me sinto leve, feliz e em paz, com leveza."],
        ["Eu celebro o que já conquistei.", "Neste momento, eu celebro o que já conquistei.", "Eu aceito que eu celebro o que já conquistei.", "Hoje, eu celebro o que já conquistei, com alegria.", "Com calma, eu celebro o que já conquistei, com gratidão.", "Eu reconheço que eu celebro o que já conquistei, com calma e firmeza.", "Eu celebro o que já conquistei, sem esforço.", "Agora, eu celebro o que já conquistei, com calma e firmeza.", "Eu celebro o que já conquistei, em todos os momentos."],
        ["Eu sou grato pelos aprendizados difíceis.", "Eu sou grato pelos aprendizados difíceis, a cada respiração.", "Eu aceito que eu sou grato pelos aprendizados difíceis, e eu sinto isso no meu corpo.", "Eu sou grato pelos aprendizados difíceis, com leveza.", "Eu escolho acreditar que eu sou grato pelos aprendizados difíceis.", "Sem esforço, eu sou grato pelos aprendizados difíceis.", "A cada respiração, eu sou grato pelos aprendizados difíceis.", "Com gratidão, eu sou grato pelos aprendizados difíceis."],
        ["Eu cultivo o bom humor no meu dia a dia.", "A partir de agora, eu cultivo o bom humor no meu dia a dia, e isso cresce em mim.", "Com gratidão, eu cultivo o bom humor no meu dia a dia.", "Sem esforço, eu cultivo o bom humor no meu dia a dia, e eu mereço isso.", "Neste momento, eu cultivo o bom humor no meu dia a dia.", "Sem esforço, eu cultivo o bom humor no meu dia a dia, com calma e firmeza.", "Naturalmente, eu cultivo o bom humor no meu dia a dia.", "Eu cultivo o bom humor no meu dia a dia, dia após dia."],
        ["Eu desfruto do presente com plenitude.", "Neste momento, eu desfruto do presente com plenitude, e eu mereço isso.", "A cada respiração, eu desfruto do presente com plenitude.", "Neste momento, eu desfruto do presente com plenitude, e isso me fortalece.", "Cada vez mais, eu desfruto do presente com plenitude, e isso cresce em mim.", "Com serenidade, eu desfruto do presente com plenitude, sem esforço.", "A cada dia, eu desfruto do presente com plenitude.", "Cada vez mais, eu desfruto do presente com plenitude.", "Com gratidão, eu desfruto do presente com plenitude."],
        ["Eu espalho gentileza por onde passo.", "A cada respiração, eu espalho gentileza por onde passo, hoje e sempre.", "Neste momento, eu espalho gentileza por onde passo.", "Com firmeza, eu espalho gentileza por onde passo, a cada respiração.", "Todos os dias, eu espalho gentileza por onde passo, e isso me fortalece.", "A cada respiração, eu espalho gentileza por onde passo.", "Do fundo do meu coração, eu espalho gentileza por onde passo, com calma e firmeza.", "Hoje, eu espalho gentileza por onde passo."],
        ["Eu me alegro com a minha própria vida.", "A cada respiração, eu me alegro com a minha própria vida.", "Eu me alegro com a minha própria vida, hoje e sempre.", "Cada vez mais, eu me alegro com a minha própria vida, e isso me fortalece.", "Naturalmente, eu me alegro com a minha própria vida.", "Eu reconheço que eu me alegro com a minha própria vida.", "Eu escolho acreditar que eu me alegro com a minha própria vida, com alegria.", "Cada vez mais, eu me alegro com a minha própria vida."],
    ],
    'coragem': [
        ["Eu tenho coragem de dar o próximo passo.", "Eu tenho coragem de dar o próximo passo, em todos os momentos.", "Hoje, eu tenho coragem de dar o próximo passo, sem esforço.", "Sem esforço, eu tenho coragem de dar o próximo passo.", "Agora, eu tenho coragem de dar o próximo passo.", "Eu sei que eu tenho coragem de dar o próximo passo.", "A cada dia, eu tenho coragem de dar o próximo passo.", "Com serenidade, eu tenho coragem de dar o próximo passo.", "Eu aceito que eu tenho coragem de dar o próximo passo."],
        ["Eu sou mais forte do que qualquer dificuldade.", "Com calma, eu sou mais forte do que qualquer dificuldade.", "Eu sou mais forte do que qualquer dificuldade, e eu mereço isso.", "Eu aceito que eu sou mais forte do que qualquer dificuldade.", "Todos os dias, eu sou mais forte do que qualquer dificuldade.", "Eu escolho acreditar que eu sou mais forte do que qualquer dificuldade, de forma natural.", "Eu sinto que eu sou mais forte do que qualquer dificuldade.", "Neste momento, eu sou mais forte do que qualquer dificuldade, e isso é verdade para mim."],
        ["Eu levanto depois de cada queda.", "Eu levanto depois de cada queda, com alegria.", "A cada respiração, eu levanto depois de cada queda, em paz comigo.", "Todos os dias, eu levanto depois de cada queda.", "Eu sinto que eu levanto depois de cada queda, com gratidão.", "Eu sinto que eu levanto depois de cada queda.", "Eu levanto depois de cada queda, e isso me fortalece.", "Eu aceito que eu levanto depois de cada queda."],
        ["Eu enfrento o medo e sigo em frente.", "Com firmeza, eu enfrento o medo e sigo em frente.", "Eu escolho acreditar que eu enfrento o medo e sigo em frente.", "Eu enfrento o medo e sigo em frente, cada vez mais.", "Todos os dias, eu enfrento o medo e sigo em frente, e isso me fortalece.", "Eu escolho acreditar que eu enfrento o medo e sigo em frente, e isso é verdade para mim.", "Eu enfrento o medo e sigo em frente, e isso me fortalece.", "Hoje, eu enfrento o medo e sigo em frente.", "Com serenidade, eu enfrento o medo e sigo em frente, em paz comigo."],
        ["Eu me adapto às mudanças com inteligência.", "Eu me adapto às mudanças com inteligência, todos os dias.", "Hoje, eu me adapto às mudanças com inteligência, e eu aceito isso agora.", "Com gratidão, eu me adapto às mudanças com inteligência.", "Agora, eu me adapto às mudanças com inteligência, a cada respiração.", "Cada vez mais, eu me adapto às mudanças com inteligência, e eu sinto isso no meu corpo.", "Eu me adapto às mudanças com inteligência, em paz comigo.", "Do fundo do meu coração, eu me adapto às mudanças com inteligência, em paz comigo."],
        ["Eu transformo desafios em crescimento.", "Eu transformo desafios em crescimento, e eu sinto isso no meu corpo.", "A partir de agora, eu transformo desafios em crescimento.", "Neste momento, eu transformo desafios em crescimento.", "Cada vez mais, eu transformo desafios em crescimento, e isso é verdade para mim.", "Com gratidão, eu transformo desafios em crescimento, de forma natural.", "Eu transformo desafios em crescimento, hoje e sempre.", "Cada vez mais, eu transformo desafios em crescimento."],
        ["Eu confio na minha força interior.", "Eu confio na minha força interior, e isso é verdade para mim.", "Eu sinto que eu confio na minha força interior, todos os dias.", "Eu confio na minha força interior, e eu me permito isso.", "Eu escolho acreditar que eu confio na minha força interior.", "Hoje, eu confio na minha força interior.", "Agora, eu confio na minha força interior, sem esforço.", "Cada vez mais, eu confio na minha força interior.", "Eu confio na minha força interior, e eu mereço isso."],
        ["Eu supero obstáculos um passo de cada vez.", "Eu supero obstáculos um passo de cada vez, todos os dias.", "Naturalmente, eu supero obstáculos um passo de cada vez, com calma e firmeza.", "Com firmeza, eu supero obstáculos um passo de cada vez.", "Eu supero obstáculos um passo de cada vez, hoje e sempre.", "Com serenidade, eu supero obstáculos um passo de cada vez, a cada respiração.", "Com gratidão, eu supero obstáculos um passo de cada vez, de forma natural.", "Com serenidade, eu supero obstáculos um passo de cada vez, sem esforço."],
        ["Eu me reinvento quando é preciso.", "A cada dia, eu me reinvento quando é preciso.", "Eu me reinvento quando é preciso, e isso é verdade para mim.", "Naturalmente, eu me reinvento quando é preciso.", "Com firmeza, eu me reinvento quando é preciso.", "Com firmeza, eu me reinvento quando é preciso, a cada respiração.", "Com calma, eu me reinvento quando é preciso.", "Hoje, eu me reinvento quando é preciso."],
        ["Eu sou resiliente e persistente.", "Sem esforço, eu sou resiliente e persistente.", "Eu sou resiliente e persistente, e eu mereço isso.", "Eu sou resiliente e persistente, cada vez mais.", "Com calma, eu sou resiliente e persistente, em todos os momentos.", "Todos os dias, eu sou resiliente e persistente.", "Eu sou resiliente e persistente, com calma e firmeza.", "Agora, eu sou resiliente e persistente.", "Eu sou resiliente e persistente, todos os dias."],
        ["Eu aceito o desconforto como parte do caminho.", "Eu sinto que eu aceito o desconforto como parte do caminho.", "Eu escolho acreditar que eu aceito o desconforto como parte do caminho.", "Eu sei que eu aceito o desconforto como parte do caminho.", "Eu aceito o desconforto como parte do caminho, e isso é verdade para mim.", "Eu aceito o desconforto como parte do caminho, dia após dia.", "A cada respiração, eu aceito o desconforto como parte do caminho, com alegria.", "Agora, eu aceito o desconforto como parte do caminho, e isso me fortalece."],
        ["Eu peço ajuda quando preciso e isso é força.", "Eu peço ajuda quando preciso e isso é força, com leveza.", "A cada respiração, eu peço ajuda quando preciso e isso é força, e eu me permito isso.", "Eu peço ajuda quando preciso e isso é força, e isso é verdade para mim.", "Sem esforço, eu peço ajuda quando preciso e isso é força, cada vez mais.", "Eu peço ajuda quando preciso e isso é força, e isso cresce em mim.", "Eu sinto que eu peço ajuda quando preciso e isso é força, cada vez mais.", "Eu peço ajuda quando preciso e isso é força, e eu me permito isso."],
        ["Eu aprendo com o que já superei.", "A cada dia, eu aprendo com o que já superei, cada vez mais.", "Com serenidade, eu aprendo com o que já superei.", "Naturalmente, eu aprendo com o que já superei, sem esforço.", "Eu aprendo com o que já superei, e isso é verdade para mim.", "A cada respiração, eu aprendo com o que já superei, com calma e firmeza.", "A partir de agora, eu aprendo com o que já superei.", "Cada vez mais, eu aprendo com o que já superei.", "Eu aprendo com o que já superei, a cada respiração."],
        ["Eu sigo firme mesmo quando é difícil.", "Eu aceito que eu sigo firme mesmo quando é difícil, e isso me fortalece.", "Agora, eu sigo firme mesmo quando é difícil.", "Agora, eu sigo firme mesmo quando é difícil, e eu aceito isso agora.", "Neste momento, eu sigo firme mesmo quando é difícil.", "Do fundo do meu coração, eu sigo firme mesmo quando é difícil, em todos os momentos.", "Eu sigo firme mesmo quando é difícil, e eu sinto isso no meu corpo.", "Eu escolho acreditar que eu sigo firme mesmo quando é difícil, em paz comigo."],
        ["Eu vou além do que eu imaginava ser possível.", "Eu vou além do que eu imaginava ser possível, sem esforço.", "Eu vou além do que eu imaginava ser possível, dia após dia.", "Do fundo do meu coração, eu vou além do que eu imaginava ser possível, de forma natural.", "Com gratidão, eu vou além do que eu imaginava ser possível.", "Com calma, eu vou além do que eu imaginava ser possível.", "Hoje, eu vou além do que eu imaginava ser possível.", "Com gratidão, eu vou além do que eu imaginava ser possível, e isso é verdade para mim."],
    ],
    'lideranca': [
        ["Eu inspiro as pessoas com meu exemplo.", "Com firmeza, eu inspiro as pessoas com meu exemplo.", "Neste momento, eu inspiro as pessoas com meu exemplo, com leveza.", "Com gratidão, eu inspiro as pessoas com meu exemplo.", "Agora, eu inspiro as pessoas com meu exemplo.", "Eu inspiro as pessoas com meu exemplo, de forma natural.", "Com calma, eu inspiro as pessoas com meu exemplo, e eu mereço isso.", "Do fundo do meu coração, eu inspiro as pessoas com meu exemplo.", "Eu reconheço que eu inspiro as pessoas com meu exemplo."],
        ["Eu lidero com clareza, firmeza e empatia.", "Do fundo do meu coração, eu lidero com clareza, firmeza e empatia.", "Eu lidero com clareza, firmeza e empatia, hoje e sempre.", "Eu escolho acreditar que eu lidero com clareza, firmeza e empatia, e isso me fortalece.", "Eu lidero com clareza, firmeza e empatia, a cada respiração.", "Eu lidero com clareza, firmeza e empatia, com calma e firmeza.", "Eu aceito que eu lidero com clareza, firmeza e empatia, dia após dia.", "Com gratidão, eu lidero com clareza, firmeza e empatia."],
        ["Eu tomo decisões com responsabilidade.", "Eu tomo decisões com responsabilidade, com gratidão.", "Naturalmente, eu tomo decisões com responsabilidade.", "Com gratidão, eu tomo decisões com responsabilidade.", "Naturalmente, eu tomo decisões com responsabilidade, cada vez mais.", "Eu tomo decisões com responsabilidade, e eu sinto isso no meu corpo.", "Neste momento, eu tomo decisões com responsabilidade.", "Eu tomo decisões com responsabilidade, e eu aceito isso agora."],
        ["Eu escuto minha equipe e valorizo cada voz.", "Eu escolho acreditar que eu escuto minha equipe e valorizo cada voz.", "Eu escuto minha equipe e valorizo cada voz, em todos os momentos.", "Eu escuto minha equipe e valorizo cada voz, com calma e firmeza.", "Eu aceito que eu escuto minha equipe e valorizo cada voz.", "Eu escuto minha equipe e valorizo cada voz, a cada respiração.", "Eu sinto que eu escuto minha equipe e valorizo cada voz, com alegria.", "Eu escuto minha equipe e valorizo cada voz, e isso me fortalece.", "Agora, eu escuto minha equipe e valorizo cada voz."],
        ["Eu comunico minha visão de forma inspiradora.", "Eu comunico minha visão de forma inspiradora, e eu me permito isso.", "Eu comunico minha visão de forma inspiradora, em paz comigo.", "Eu escolho acreditar que eu comunico minha visão de forma inspiradora.", "Eu reconheço que eu comunico minha visão de forma inspiradora, em todos os momentos.", "Hoje, eu comunico minha visão de forma inspiradora, sem esforço.", "Eu sinto que eu comunico minha visão de forma inspiradora.", "Eu sinto que eu comunico minha visão de forma inspiradora, com gratidão."],
        ["Eu assumo responsabilidade pelos meus resultados.", "Agora, eu assumo responsabilidade pelos meus resultados, em paz comigo.", "Eu assumo responsabilidade pelos meus resultados, de forma natural.", "Com calma, eu assumo responsabilidade pelos meus resultados.", "Eu sei que eu assumo responsabilidade pelos meus resultados, e eu mereço isso.", "Eu assumo responsabilidade pelos meus resultados, e isso é verdade para mim.", "Eu assumo responsabilidade pelos meus resultados, com gratidão.", "Eu reconheço que eu assumo responsabilidade pelos meus resultados."],
        ["Eu desenvolvo o potencial das pessoas ao meu redor.", "Neste momento, eu desenvolvo o potencial das pessoas ao meu redor, com calma e firmeza.", "Eu desenvolvo o potencial das pessoas ao meu redor, hoje e sempre.", "Eu desenvolvo o potencial das pessoas ao meu redor, e eu aceito isso agora.", "Eu desenvolvo o potencial das pessoas ao meu redor, sem esforço.", "Eu sinto que eu desenvolvo o potencial das pessoas ao meu redor.", "Do fundo do meu coração, eu desenvolvo o potencial das pessoas ao meu redor.", "Com serenidade, eu desenvolvo o potencial das pessoas ao meu redor, dia após dia.", "Eu desenvolvo o potencial das pessoas ao meu redor, e isso me fortalece."],
        ["Eu mantenho a calma em momentos de pressão.", "Todos os dias, eu mantenho a calma em momentos de pressão.", "Eu mantenho a calma em momentos de pressão, e eu me permito isso.", "Eu sei que eu mantenho a calma em momentos de pressão.", "Eu mantenho a calma em momentos de pressão, hoje e sempre.", "Naturalmente, eu mantenho a calma em momentos de pressão.", "Eu mantenho a calma em momentos de pressão, e eu sinto isso no meu corpo.", "Sem esforço, eu mantenho a calma em momentos de pressão."],
        ["Eu dou feedback com respeito e objetividade.", "Eu escolho acreditar que eu dou feedback com respeito e objetividade.", "Cada vez mais, eu dou feedback com respeito e objetividade.", "Cada vez mais, eu dou feedback com respeito e objetividade, de forma natural.", "Eu dou feedback com respeito e objetividade, e isso é verdade para mim.", "Eu dou feedback com respeito e objetividade, e isso cresce em mim.", "Sem esforço, eu dou feedback com respeito e objetividade, a cada respiração.", "Naturalmente, eu dou feedback com respeito e objetividade."],
        ["Eu lidero pelo propósito e não pelo medo.", "A cada respiração, eu lidero pelo propósito e não pelo medo.", "A partir de agora, eu lidero pelo propósito e não pelo medo.", "Eu lidero pelo propósito e não pelo medo, dia após dia.", "Com calma, eu lidero pelo propósito e não pelo medo.", "Cada vez mais, eu lidero pelo propósito e não pelo medo, todos os dias.", "A cada respiração, eu lidero pelo propósito e não pelo medo, e isso é verdade para mim.", "Eu lidero pelo propósito e não pelo medo, sem esforço.", "Eu lidero pelo propósito e não pelo medo, e isso me fortalece."],
        ["Eu confio nas pessoas e delego com segurança.", "Eu confio nas pessoas e delego com segurança, de forma natural.", "Todos os dias, eu confio nas pessoas e delego com segurança, cada vez mais.", "Eu confio nas pessoas e delego com segurança, sem esforço.", "Eu confio nas pessoas e delego com segurança, e eu sinto isso no meu corpo.", "Eu confio nas pessoas e delego com segurança, hoje e sempre.", "Eu confio nas pessoas e delego com segurança, dia após dia.", "Eu aceito que eu confio nas pessoas e delego com segurança."],
        ["Eu sou coerente entre o que digo e o que faço.", "Com calma, eu sou coerente entre o que digo e o que faço.", "Hoje, eu sou coerente entre o que digo e o que faço.", "Eu sou coerente entre o que digo e o que faço, a cada respiração.", "Cada vez mais, eu sou coerente entre o que digo e o que faço.", "Eu sei que eu sou coerente entre o que digo e o que faço, em paz comigo.", "Eu aceito que eu sou coerente entre o que digo e o que faço, a cada respiração.", "Eu sou coerente entre o que digo e o que faço, com alegria."],
        ["Eu cresço junto com a minha equipe.", "Hoje, eu cresço junto com a minha equipe, com calma e firmeza.", "Eu escolho acreditar que eu cresço junto com a minha equipe, em paz comigo.", "Com calma, eu cresço junto com a minha equipe.", "A cada dia, eu cresço junto com a minha equipe, todos os dias.", "Eu escolho acreditar que eu cresço junto com a minha equipe.", "Eu cresço junto com a minha equipe, a cada respiração.", "Com serenidade, eu cresço junto com a minha equipe.", "Hoje, eu cresço junto com a minha equipe."],
        ["Eu crio um ambiente de confiança.", "Eu crio um ambiente de confiança, hoje e sempre.", "Com firmeza, eu crio um ambiente de confiança, e eu sinto isso no meu corpo.", "Eu crio um ambiente de confiança, e eu mereço isso.", "Cada vez mais, eu crio um ambiente de confiança.", "Do fundo do meu coração, eu crio um ambiente de confiança, de forma natural.", "Com serenidade, eu crio um ambiente de confiança, de forma natural.", "Com serenidade, eu crio um ambiente de confiança."],
        ["Eu me preparo para liderar com excelência.", "Eu sei que eu me preparo para liderar com excelência, e eu sinto isso no meu corpo.", "Sem esforço, eu me preparo para liderar com excelência, e eu sinto isso no meu corpo.", "Do fundo do meu coração, eu me preparo para liderar com excelência.", "Com gratidão, eu me preparo para liderar com excelência, e eu me permito isso.", "Com gratidão, eu me preparo para liderar com excelência.", "Agora, eu me preparo para liderar com excelência, a cada respiração.", "Eu me preparo para liderar com excelência, e isso cresce em mim."],
    ],
    'produtividade': [
        ["Eu organizo meu dia com clareza e leveza.", "Eu organizo meu dia com clareza e leveza, com leveza.", "Eu sinto que eu organizo meu dia com clareza e leveza.", "Eu aceito que eu organizo meu dia com clareza e leveza.", "Eu reconheço que eu organizo meu dia com clareza e leveza.", "Com gratidão, eu organizo meu dia com clareza e leveza.", "Eu reconheço que eu organizo meu dia com clareza e leveza, de forma natural.", "A cada respiração, eu organizo meu dia com clareza e leveza.", "Com firmeza, eu organizo meu dia com clareza e leveza."],
        ["Eu priorizo o que realmente importa.", "A partir de agora, eu priorizo o que realmente importa, e eu aceito isso agora.", "Eu sei que eu priorizo o que realmente importa, e eu sinto isso no meu corpo.", "Eu priorizo o que realmente importa, em todos os momentos.", "Eu priorizo o que realmente importa, sem esforço.", "Eu priorizo o que realmente importa, com alegria.", "Eu priorizo o que realmente importa, dia após dia.", "Eu priorizo o que realmente importa, hoje e sempre."],
        ["Eu planejo minhas tarefas e as executo.", "Eu aceito que eu planejo minhas tarefas e as executo, e eu me permito isso.", "Todos os dias, eu planejo minhas tarefas e as executo.", "Eu planejo minhas tarefas e as executo, dia após dia.", "Com serenidade, eu planejo minhas tarefas e as executo.", "Eu planejo minhas tarefas e as executo, de forma natural.", "Eu planejo minhas tarefas e as executo, sem esforço.", "Com firmeza, eu planejo minhas tarefas e as executo, em todos os momentos."],
        ["Eu aproveito bem meu tempo.", "Eu aproveito bem meu tempo, sem esforço.", "Eu aproveito bem meu tempo, e isso me fortalece.", "Do fundo do meu coração, eu aproveito bem meu tempo.", "Sem esforço, eu aproveito bem meu tempo.", "Eu aproveito bem meu tempo, a cada respiração.", "A cada dia, eu aproveito bem meu tempo.", "Eu aproveito bem meu tempo, todos os dias.", "Eu aproveito bem meu tempo, e eu mereço isso."],
        ["Eu mantenho meu espaço limpo e organizado.", "Eu reconheço que eu mantenho meu espaço limpo e organizado, sem esforço.", "Eu mantenho meu espaço limpo e organizado, hoje e sempre.", "Com serenidade, eu mantenho meu espaço limpo e organizado.", "A cada dia, eu mantenho meu espaço limpo e organizado.", "Com firmeza, eu mantenho meu espaço limpo e organizado.", "Agora, eu mantenho meu espaço limpo e organizado.", "Eu mantenho meu espaço limpo e organizado, com alegria."],
        ["Eu faço pausas que renovam minha energia.", "Com serenidade, eu faço pausas que renovam minha energia, e isso é verdade para mim.", "Com firmeza, eu faço pausas que renovam minha energia.", "Agora, eu faço pausas que renovam minha energia.", "Sem esforço, eu faço pausas que renovam minha energia, hoje e sempre.", "Do fundo do meu coração, eu faço pausas que renovam minha energia, e eu aceito isso agora.", "Cada vez mais, eu faço pausas que renovam minha energia.", "Eu faço pausas que renovam minha energia, e eu aceito isso agora."],
        ["Eu concluo minhas tarefas com eficiência.", "Com serenidade, eu concluo minhas tarefas com eficiência, e isso me fortalece.", "Eu concluo minhas tarefas com eficiência, com leveza.", "Eu sinto que eu concluo minhas tarefas com eficiência.", "Eu concluo minhas tarefas com eficiência, e eu mereço isso.", "Eu sei que eu concluo minhas tarefas com eficiência.", "Naturalmente, eu concluo minhas tarefas com eficiência, com alegria.", "Neste momento, eu concluo minhas tarefas com eficiência, em paz comigo.", "Com serenidade, eu concluo minhas tarefas com eficiência."],
        ["Eu simplifico o que é complicado.", "Eu sei que eu simplifico o que é complicado, sem esforço.", "Eu aceito que eu simplifico o que é complicado, dia após dia.", "A cada respiração, eu simplifico o que é complicado, em paz comigo.", "Com calma, eu simplifico o que é complicado, sem esforço.", "Eu simplifico o que é complicado, e eu me permito isso.", "Naturalmente, eu simplifico o que é complicado.", "Eu simplifico o que é complicado, em todos os momentos."],
        ["Eu começo o dia sabendo meus três objetivos.", "Eu começo o dia sabendo meus três objetivos, e eu mereço isso.", "Eu escolho acreditar que eu começo o dia sabendo meus três objetivos.", "Eu começo o dia sabendo meus três objetivos, a cada respiração.", "A cada respiração, eu começo o dia sabendo meus três objetivos, de forma natural.", "Eu começo o dia sabendo meus três objetivos, com leveza.", "Cada vez mais, eu começo o dia sabendo meus três objetivos.", "Sem esforço, eu começo o dia sabendo meus três objetivos, com leveza."],
        ["Eu digo não ao que me afasta dos meus objetivos.", "Hoje, eu digo não ao que me afasta dos meus objetivos, em paz comigo.", "Naturalmente, eu digo não ao que me afasta dos meus objetivos.", "Eu escolho acreditar que eu digo não ao que me afasta dos meus objetivos.", "Com calma, eu digo não ao que me afasta dos meus objetivos.", "Eu digo não ao que me afasta dos meus objetivos, com gratidão.", "Cada vez mais, eu digo não ao que me afasta dos meus objetivos.", "Eu digo não ao que me afasta dos meus objetivos, com alegria.", "Com serenidade, eu digo não ao que me afasta dos meus objetivos."],
        ["Eu realizo muito sem me sobrecarregar.", "Eu realizo muito sem me sobrecarregar, cada vez mais.", "Com gratidão, eu realizo muito sem me sobrecarregar.", "Agora, eu realizo muito sem me sobrecarregar, e isso é verdade para mim.", "Com serenidade, eu realizo muito sem me sobrecarregar.", "Eu realizo muito sem me sobrecarregar, com leveza.", "A cada dia, eu realizo muito sem me sobrecarregar, e isso é verdade para mim.", "Com gratidão, eu realizo muito sem me sobrecarregar, cada vez mais."],
        ["Eu acompanho meu progresso com satisfação.", "Com gratidão, eu acompanho meu progresso com satisfação, em paz comigo.", "Eu acompanho meu progresso com satisfação, em todos os momentos.", "Eu sinto que eu acompanho meu progresso com satisfação.", "Eu acompanho meu progresso com satisfação, com calma e firmeza.", "Com firmeza, eu acompanho meu progresso com satisfação.", "A cada respiração, eu acompanho meu progresso com satisfação.", "Com serenidade, eu acompanho meu progresso com satisfação."],
        ["Eu sou eficiente e tranquilo ao mesmo tempo.", "Eu sou eficiente e tranquilo ao mesmo tempo, e eu me permito isso.", "Com firmeza, eu sou eficiente e tranquilo ao mesmo tempo.", "Com gratidão, eu sou eficiente e tranquilo ao mesmo tempo.", "A partir de agora, eu sou eficiente e tranquilo ao mesmo tempo.", "Eu sou eficiente e tranquilo ao mesmo tempo, e isso me fortalece.", "Eu sou eficiente e tranquilo ao mesmo tempo, e isso cresce em mim.", "Eu reconheço que eu sou eficiente e tranquilo ao mesmo tempo, com gratidão.", "Eu sou eficiente e tranquilo ao mesmo tempo, e eu mereço isso."],
        ["Eu resolvo pendências sem enrolar.", "Naturalmente, eu resolvo pendências sem enrolar, com alegria.", "Eu escolho acreditar que eu resolvo pendências sem enrolar.", "A partir de agora, eu resolvo pendências sem enrolar.", "A cada dia, eu resolvo pendências sem enrolar, com calma e firmeza.", "Agora, eu resolvo pendências sem enrolar, e eu aceito isso agora.", "Neste momento, eu resolvo pendências sem enrolar.", "Hoje, eu resolvo pendências sem enrolar."],
        ["Eu construo resultados com constância.", "A cada dia, eu construo resultados com constância.", "Eu escolho acreditar que eu construo resultados com constância.", "Eu construo resultados com constância, com gratidão.", "Eu sinto que eu construo resultados com constância.", "Eu construo resultados com constância, com alegria.", "Com firmeza, eu construo resultados com constância, e eu sinto isso no meu corpo.", "Neste momento, eu construo resultados com constância, e eu sinto isso no meu corpo."],
    ],
    'paz': [
        ["Eu encontro paz dentro de mim.", "Do fundo do meu coração, eu encontro paz dentro de mim.", "Com firmeza, eu encontro paz dentro de mim.", "Com firmeza, eu encontro paz dentro de mim, em todos os momentos.", "Eu encontro paz dentro de mim, com gratidão.", "Eu encontro paz dentro de mim, sem esforço.", "Eu sinto que eu encontro paz dentro de mim.", "Cada vez mais, eu encontro paz dentro de mim, com leveza.", "Cada vez mais, eu encontro paz dentro de mim, cada vez mais."],
        ["Eu me conecto com o presente através da respiração.", "Eu me conecto com o presente através da respiração, com calma e firmeza.", "Eu me conecto com o presente através da respiração, e isso cresce em mim.", "Com gratidão, eu me conecto com o presente através da respiração.", "Eu me conecto com o presente através da respiração, e isso me fortalece.", "Eu me conecto com o presente através da respiração, a cada respiração.", "Eu me conecto com o presente através da respiração, e eu mereço isso.", "Eu reconheço que eu me conecto com o presente através da respiração."],
        ["Eu estou em equilíbrio com minha vida.", "Eu estou em equilíbrio com minha vida, cada vez mais.", "Eu escolho acreditar que eu estou em equilíbrio com minha vida.", "Com gratidão, eu estou em equilíbrio com minha vida.", "Todos os dias, eu estou em equilíbrio com minha vida, e eu aceito isso agora.", "Eu reconheço que eu estou em equilíbrio com minha vida.", "Eu estou em equilíbrio com minha vida, com calma e firmeza.", "Eu estou em equilíbrio com minha vida, todos os dias."],
        ["Eu aceito o momento como ele é.", "Eu sei que eu aceito o momento como ele é, em paz comigo.", "Sem esforço, eu aceito o momento como ele é.", "Eu aceito o momento como ele é, e eu me permito isso.", "Com gratidão, eu aceito o momento como ele é.", "Neste momento, eu aceito o momento como ele é, e isso me fortalece.", "Eu aceito o momento como ele é, em paz comigo.", "Eu aceito o momento como ele é, todos os dias.", "A cada dia, eu aceito o momento como ele é."],
        ["Eu cultivo silêncio e serenidade.", "Neste momento, eu cultivo silêncio e serenidade.", "Com firmeza, eu cultivo silêncio e serenidade.", "Com gratidão, eu cultivo silêncio e serenidade, sem esforço.", "Com calma, eu cultivo silêncio e serenidade.", "Eu cultivo silêncio e serenidade, e eu me permito isso.", "Eu cultivo silêncio e serenidade, e isso é verdade para mim.", "Eu aceito que eu cultivo silêncio e serenidade."],
        ["Meu coração está em paz.", "Meu coração está em paz, em todos os momentos.", "Meu coração está em paz, e isso cresce em mim.", "Todos os dias, meu coração está em paz.", "Naturalmente, meu coração está em paz, em paz comigo.", "Cada vez mais, meu coração está em paz.", "Neste momento, meu coração está em paz.", "Com calma, meu coração está em paz, em todos os momentos."],
        ["Eu solto o que já não me serve.", "Naturalmente, eu solto o que já não me serve.", "A cada dia, eu solto o que já não me serve.", "Eu solto o que já não me serve, e isso cresce em mim.", "A partir de agora, eu solto o que já não me serve.", "Eu solto o que já não me serve, com gratidão.", "Agora, eu solto o que já não me serve.", "A cada respiração, eu solto o que já não me serve, e isso me fortalece.", "Com serenidade, eu solto o que já não me serve."],
        ["Eu confio no fluxo da vida.", "Eu confio no fluxo da vida, cada vez mais.", "Cada vez mais, eu confio no fluxo da vida, dia após dia.", "Eu confio no fluxo da vida, e eu me permito isso.", "Do fundo do meu coração, eu confio no fluxo da vida, e isso cresce em mim.", "Eu confio no fluxo da vida, e eu sinto isso no meu corpo.", "Neste momento, eu confio no fluxo da vida.", "Eu confio no fluxo da vida, com leveza."],
        ["Eu me sinto conectado ao que é maior do que eu.", "Com firmeza, eu me sinto conectado ao que é maior do que eu, com gratidão.", "A cada respiração, eu me sinto conectado ao que é maior do que eu.", "Eu reconheço que eu me sinto conectado ao que é maior do que eu, e isso é verdade para mim.", "A partir de agora, eu me sinto conectado ao que é maior do que eu.", "Eu me sinto conectado ao que é maior do que eu, em paz comigo.", "Eu me sinto conectado ao que é maior do que eu, com calma e firmeza.", "Eu aceito que eu me sinto conectado ao que é maior do que eu."],
        ["Eu vivo com presença e simplicidade.", "Eu aceito que eu vivo com presença e simplicidade.", "A cada respiração, eu vivo com presença e simplicidade, com gratidão.", "Neste momento, eu vivo com presença e simplicidade, sem esforço.", "Neste momento, eu vivo com presença e simplicidade.", "Com firmeza, eu vivo com presença e simplicidade, cada vez mais.", "Eu vivo com presença e simplicidade, e isso é verdade para mim.", "Agora, eu vivo com presença e simplicidade.", "Com firmeza, eu vivo com presença e simplicidade, e eu me permito isso."],
        ["Eu tenho paz mesmo diante de incertezas.", "A cada respiração, eu tenho paz mesmo diante de incertezas, todos os dias.", "Eu aceito que eu tenho paz mesmo diante de incertezas.", "Eu tenho paz mesmo diante de incertezas, hoje e sempre.", "Eu tenho paz mesmo diante de incertezas, com calma e firmeza.", "Cada vez mais, eu tenho paz mesmo diante de incertezas.", "Eu tenho paz mesmo diante de incertezas, dia após dia.", "Hoje, eu tenho paz mesmo diante de incertezas."],
        ["Eu respeito meu tempo e o tempo das coisas.", "Eu respeito meu tempo e o tempo das coisas, com gratidão.", "Eu respeito meu tempo e o tempo das coisas, hoje e sempre.", "Eu respeito meu tempo e o tempo das coisas, com alegria.", "Eu respeito meu tempo e o tempo das coisas, cada vez mais.", "Sem esforço, eu respeito meu tempo e o tempo das coisas, com gratidão.", "Eu respeito meu tempo e o tempo das coisas, e eu mereço isso.", "Eu reconheço que eu respeito meu tempo e o tempo das coisas, em paz comigo."],
        ["Eu observo meus pensamentos sem me prender a eles.", "A partir de agora, eu observo meus pensamentos sem me prender a eles, em todos os momentos.", "Eu aceito que eu observo meus pensamentos sem me prender a eles.", "A cada dia, eu observo meus pensamentos sem me prender a eles, e eu mereço isso.", "A partir de agora, eu observo meus pensamentos sem me prender a eles.", "Eu escolho acreditar que eu observo meus pensamentos sem me prender a eles, e isso é verdade para mim.", "Eu observo meus pensamentos sem me prender a eles, dia após dia.", "Com gratidão, eu observo meus pensamentos sem me prender a eles, com alegria.", "Eu observo meus pensamentos sem me prender a eles, de forma natural."],
        ["Eu sou calma por dentro e forte por fora.", "Eu sou calma por dentro e forte por fora, a cada respiração.", "Eu sou calma por dentro e forte por fora, de forma natural.", "Eu sou calma por dentro e forte por fora, em todos os momentos.", "Eu sou calma por dentro e forte por fora, com gratidão.", "Eu sou calma por dentro e forte por fora, em paz comigo.", "Com gratidão, eu sou calma por dentro e forte por fora, e isso me fortalece.", "Eu sou calma por dentro e forte por fora, e eu aceito isso agora."],
        ["Eu agradeço e descanso no agora.", "Com firmeza, eu agradeço e descanso no agora.", "Todos os dias, eu agradeço e descanso no agora.", "Eu agradeço e descanso no agora, todos os dias.", "Hoje, eu agradeço e descanso no agora.", "Eu aceito que eu agradeço e descanso no agora, e eu mereço isso.", "Eu agradeço e descanso no agora, com leveza.", "Eu agradeço e descanso no agora, sem esforço."],
    ],
}

SCRIPT_OPEN = [
    "Respire fundo, solte os ombros e deixe o corpo relaxar.",
    "A cada respiração, eu me sinto mais leve e em paz.",
    "Minha mente está calma, receptiva e aberta.",
]
SCRIPT_CLOSE = [
    "Eu absorvo tudo isso com facilidade e carinho.",
    "Eu agradeço por este momento e sigo meu dia com leveza.",
    "Assim é, e assim será.",
]


def detect_category(text):
    low = text.lower()
    best, score = None, 0
    for key, meta in LIBRARY_META.items():
        hits = len(re.findall(meta["kw"], low))
        if hits > score:
            best, score = key, hits
    return best


def build_script(cat, n=12, seed=None):
    """Monta um script de afirmações (abertura, principais, reforço, fechamento)."""
    groups = LIBRARY.get(cat)
    if not groups:
        return ""
    rnd = random.Random(seed)
    n = max(6, min(int(n), len(groups)))
    chosen = rnd.sample(groups, n)
    main = [rnd.choice(g) for g in chosen]
    reinforce = [rnd.choice(g) for g in rnd.sample(chosen, min(6, n))]
    label = LIBRARY_META[cat]["label"].upper()
    parts = [
        f"SCRIPT DE SUBLIMINAR // {label}",
        "",
        "COMO USAR: grave com voz calma, ouça com fones em volume baixo, de preferência antes de dormir "
        "ou ao acordar, por 21 dias. Uso pessoal e voluntário.",
        "",
        "[ABERTURA]", *SCRIPT_OPEN, "",
        "[AFIRMAÇÕES PRINCIPAIS]", *main, "",
        "[REFORÇO - repita 3 vezes]", *reinforce, "",
        "[FECHAMENTO]", *SCRIPT_CLOSE,
    ]
    return "\n".join(parts)


def local_script_reply(message):
    """Se o pedido parece um script de subliminar, responde só com a biblioteca local."""
    low = message.lower()
    if not re.search(r"script|subliminar|afirma", low):
        return None
    cat = detect_category(message) or "confianca"
    return ("Aqui está seu script (gerado pela biblioteca local do SKYNET):\n\n"
            + build_script(cat, 12)
            + "\n\nQuer outro tema ou outra versão? Peça novamente ou use a BIBLIOTECA abaixo.")


def now_ts() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S UTC")


def _post_json(url, payload, headers, timeout=22):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def clean_history(history, message):
    """Mantém só as últimas mensagens válidas e garante que a última é do usuário."""
    out = []
    for h in (history or [])[-14:]:
        if not isinstance(h, dict):
            continue
        role = "assistant" if h.get("role") == "assistant" else "user"
        txt = str(h.get("text", "")).strip()[:4000]
        if txt:
            out.append({"role": role, "text": txt})
    if not out or out[-1]["role"] != "user" or out[-1]["text"] != message:
        out.append({"role": "user", "text": message})
    # Gemini exige começar por "user"
    while out and out[0]["role"] != "user":
        out.pop(0)
    return out


def ask_ai(message, sector, history):
    sec = SECTOR_DATA.get(sector, SECTOR_DATA["BR"])
    system = SYSTEM_PROMPT + f"\n\n[Painel] Setor ativo: {sec['label']} (estabilidade {sec['stability']})."
    msgs = clean_history(history, message)
    errors = []

    gkey = os.environ.get("GEMINI_API_KEY", "").strip()
    if gkey:
        model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip()
        try:
            data = _post_json(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                {"system_instruction": {"parts": [{"text": system}]},
                 "contents": [{"role": "model" if m["role"] == "assistant" else "user",
                               "parts": [{"text": m["text"]}]} for m in msgs],
                 "generationConfig": {"temperature": 0.8, "maxOutputTokens": 4096}},
                {"x-goog-api-key": gkey})
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts).strip()
            if text:
                return text, f"GEMINI:{model}", ""
            errors.append("Gemini respondeu vazio (possível bloqueio de segurança)")
        except Exception as exc:
            errors.append(f"Gemini: {exc}")
            if DEBUG:
                print(f"[GEMINI ERR] {exc}", file=sys.stderr)

    groq, oai = os.environ.get("GROQ_API_KEY", "").strip(), os.environ.get("OPENAI_API_KEY", "").strip()
    key = groq or oai
    if key:
        base = os.environ.get("OPENAI_BASE_URL",
                              "https://api.groq.com/openai/v1" if groq else "https://api.openai.com/v1").rstrip("/")
        model = os.environ.get("AI_MODEL", "llama-3.3-70b-versatile" if groq else "gpt-4o-mini").strip()
        try:
            data = _post_json(
                f"{base}/chat/completions",
                {"model": model, "temperature": 0.8, "max_tokens": 2500,
                 "messages": [{"role": "system", "content": system}]
                             + [{"role": m["role"], "content": m["text"]} for m in msgs]},
                {"Authorization": f"Bearer {key}"})
            text = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            if text:
                return text, f"{'GROQ' if groq else 'OPENAI'}:{model}", ""
            errors.append("Provedor respondeu vazio")
        except Exception as exc:
            errors.append(f"API: {exc}")
            if DEBUG:
                print(f"[OPENAI-COMPAT ERR] {exc}", file=sys.stderr)

    local = local_script_reply(message)
    if local:
        return local, "BIBLIOTECA-LOCAL", ("Modo offline: " + errors[0][:80] if errors else "Sem API key: modo offline")

    if errors:
        reply = "Falha ao contatar a IA externa. Tente novamente em instantes.\n(" + " | ".join(errors)[:300] + ")"
        return reply, "ERRO-API", "Falha na API"
    reply = ("[MODO LOCAL] Nenhuma chave de IA configurada. No Render, abra Environment e adicione "
             "GEMINI_API_KEY (grátis no Google AI Studio) ou GROQ_API_KEY. Depois reinicie o serviço.")
    return reply, "LOCAL", "Sem API key"


# ----------------------------------------------------------------------------
# FRONT-END
# ----------------------------------------------------------------------------
HTML_TEMPLATE = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#050d14">
<title>SKYNET EVOLUTION // COMANDO TÁTICO GLOBAL</title>
<style>
:root{--bg:#050d14;--card:#08141d;--cyan:#6eefff;--cyan2:#2bb8cf;--text:#cdeff5;--muted:#6f9aa6;--ok:#52d273;--bad:#ff4d6a;--line:rgba(110,239,255,.35)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0}
body{background:radial-gradient(ellipse at 50% 0%,rgba(43,184,207,.18),transparent 60%),var(--bg);color:var(--text);
 font-family:"Courier New",Courier,ui-monospace,monospace;padding:14px 14px calc(28px + env(safe-area-inset-bottom));overflow-x:hidden}
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
 background:repeating-linear-gradient(to bottom,rgba(110,239,255,.035) 0,rgba(110,239,255,.035) 1px,transparent 1px,transparent 4px)}
.wrap{position:relative;z-index:1;max-width:760px;margin:0 auto;display:grid;gap:14px}
.card{background:linear-gradient(180deg,rgba(10,26,38,.92),rgba(6,16,24,.95));border:1px solid var(--line);border-radius:22px;padding:18px;
 box-shadow:0 0 22px rgba(110,239,255,.10),inset 0 0 18px rgba(110,239,255,.04)}
h1{margin:0 0 8px;font-size:clamp(1.25rem,6vw,1.9rem);font-weight:700;letter-spacing:.14em;line-height:1.35;color:var(--cyan);text-shadow:0 0 12px rgba(110,239,255,.55)}
.sub{color:var(--ok);font-size:.86rem;letter-spacing:.14em;line-height:1.7;text-transform:uppercase}
.badges{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.badge{display:inline-flex;align-items:center;gap:10px;padding:10px 16px;border-radius:8px;border:1px solid var(--line);background:#07111a;letter-spacing:.2em;font-size:.9rem;color:var(--cyan)}
.badge.rec{border-color:rgba(255,77,106,.55);color:var(--bad);background:rgba(255,77,106,.07)}
.dot{width:9px;height:9px;border-radius:50%;background:var(--bad);animation:pulse 1.2s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}
.head{display:flex;justify-content:space-between;gap:10px;color:var(--cyan);letter-spacing:.22em;font-size:.82rem;text-transform:uppercase}
.eye-box{display:grid;place-items:center;padding:14px 0 6px}
.eye{width:min(78vw,300px);aspect-ratio:1;filter:drop-shadow(0 0 14px rgba(43,184,207,.45))}
.ring1{transform-origin:150px 150px;animation:spin 40s linear infinite}
.ring2{transform-origin:150px 150px;animation:spin 28s linear infinite reverse}
.arcs{transform-origin:150px 150px;animation:spin 18s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.eq{display:flex;justify-content:center;align-items:center;gap:6px;height:16px;margin:4px 0 12px}
.eq i{display:block;width:8px;height:8px;border-radius:50%;background:var(--cyan);animation:eq 1.1s ease-in-out infinite}
@keyframes eq{0%,100%{transform:scaleY(1)}50%{transform:scaleY(1.7)}}
.quote{text-align:center;color:var(--muted);font-size:.9rem;letter-spacing:.1em;line-height:1.7;margin:0 0 14px}
.btns{display:grid;grid-template-columns:1fr 1fr;gap:12px}
button{font-family:Arial,Helvetica,sans-serif;font-weight:700;letter-spacing:.04em;text-transform:uppercase;font-size:.95rem;color:var(--cyan);
 background:rgba(110,239,255,.06);border:1px solid var(--line);border-radius:12px;padding:15px 10px;cursor:pointer}
button.on,button:active{background:var(--cyan);color:#04202a;border-color:var(--cyan)}
button:disabled{opacity:.5}
.tabs{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}
.tab{padding:11px 14px;font-size:.88rem;border-radius:8px}
.tab.active{background:var(--cyan);color:#04202a}
.brief{color:var(--muted);font-size:.8rem;line-height:1.6;margin-bottom:12px}
.cams{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.cam{border:1px solid var(--line);border-radius:10px;padding:10px;background:#040b11}
.cam .t{display:flex;justify-content:space-between;font-size:.76rem;letter-spacing:.08em;margin-bottom:8px;color:var(--muted)}
.cam .t b{color:var(--bad);font-weight:400}
.cam canvas{width:100%;height:110px;display:block;border-radius:6px;background:#02070c}
.vec{display:grid;grid-template-columns:96px 1fr 54px;gap:10px;align-items:center;font-size:.78rem;margin-top:10px;color:var(--muted)}
.bar{height:8px;border-radius:4px;background:rgba(110,239,255,.12);overflow:hidden}
.bar>i{display:block;height:100%;background:linear-gradient(90deg,var(--cyan2),var(--cyan))}
/* CHAT */
.chat-top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px}
.chat-top strong{color:var(--cyan);letter-spacing:.16em;font-size:.82rem}
.chat-top button{padding:8px 12px;font-size:.72rem;border-radius:8px}
.log{height:min(52vh,430px);overflow-y:auto;display:flex;flex-direction:column;gap:10px;padding:10px;border:1px solid rgba(110,239,255,.22);border-radius:14px;background:#040b11;scroll-behavior:smooth}
.msg{max-width:90%;padding:10px 13px;border-radius:14px;font-size:.88rem;line-height:1.55;white-space:pre-wrap;word-break:break-word;font-family:Arial,Helvetica,sans-serif}
.msg.user{align-self:flex-end;background:rgba(110,239,255,.16);border:1px solid var(--line);color:#e8fbff}
.msg.assistant{align-self:flex-start;background:rgba(82,210,115,.07);border:1px solid rgba(82,210,115,.3)}
.meta{display:block;font-family:"Courier New",monospace;font-size:.62rem;letter-spacing:.1em;color:var(--muted);margin-bottom:4px}
.msg.typing{color:var(--muted);font-style:italic}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.chip{padding:8px 12px;font-size:.7rem;border-radius:999px;text-transform:none;letter-spacing:0}
.form{display:flex;gap:10px;align-items:flex-end}
textarea{flex:1;min-width:0;resize:none;max-height:140px;background:#040b11;color:var(--text);border:1px solid var(--line);border-radius:12px;padding:12px;font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.4}
textarea:focus{outline:2px solid var(--cyan2)}
.form button{padding:14px 16px}
.cstat{font-size:.7rem;color:#ffc857;min-height:1em;margin-top:6px}
.prov{font-size:.62rem;color:var(--muted);letter-spacing:.1em}
</style>
</head>
<body>
<div class="wrap">

<section class="card">
  <h1>SKYNET EVOLUTION // COMANDO TÁTICO GLOBAL</h1>
  <div class="sub">ONLINE // 99.99% de Simulação de AGI // __VERSION__ // CAMADA: __LAYER__</div>
  <div class="badges">
    <span class="badge rec"><span class="dot"></span>SAT-LINK REC</span>
    <span class="badge" id="syn">SINAPSES: 10^10.18 [NÍVEL III]</span>
    <span class="badge" id="clock">00:00:00 UTC</span>
  </div>
</section>

<section class="card">
  <div class="head"><span>Núcleo Sentiente</span><span>Vigilância</span></div>
  <div class="eye-box">
    <svg class="eye" viewBox="0 0 300 300" aria-hidden="true">
      <defs>
        <radialGradient id="iris" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#0a2a36"/><stop offset="45%" stop-color="#1a7f96"/>
          <stop offset="80%" stop-color="#4fd3e8"/><stop offset="100%" stop-color="#8ff3ff"/>
        </radialGradient>
      </defs>
      <circle class="ring1" cx="150" cy="150" r="142" fill="none" stroke="#2f8fa3" stroke-width="3.5" stroke-dasharray="14 7"/>
      <circle class="ring2" cx="150" cy="150" r="102" fill="none" stroke="#6eefff" stroke-width="3" stroke-dasharray="2 6" stroke-linecap="round"/>
      <g class="arcs" fill="none" stroke="#3f9a62" stroke-width="2.5" stroke-linecap="round">
        <path d="M 62 78 A 112 112 0 0 1 238 78"/><path d="M 238 222 A 112 112 0 0 1 62 222"/>
      </g>
      <circle cx="150" cy="150" r="66" fill="url(#iris)"/>
      <circle cx="150" cy="150" r="66" fill="none" stroke="#8ff3ff" stroke-width="1.5" opacity=".6"/>
      <circle id="pupil" cx="150" cy="150" r="24" fill="#000"/>
    </svg>
  </div>
  <div class="eq" id="eq"></div>
  <div class="quote">"__QUOTE__"</div>
  <div class="btns">
    <button id="btnVoice" class="on" type="button">VOZ IA: ON</button>
    <button id="btnRepeat" type="button">REPETIR ÁUDIO</button>
  </div>
</section>

<section class="card" id="chatCard" aria-label="Chat com IA">
  <div class="chat-top">
    <strong>ENLACE DE CHAT // FALAR COM A IA</strong>
    <button id="btnClear" type="button">LIMPAR</button>
  </div>
  <div class="log" id="log" role="log" aria-live="polite"></div>
  <div class="chips">
    <button type="button" class="chip" data-p="Crie um script de subliminar de autoconfiança com duração de 5 minutos.">Autoconfiança</button>
    <button type="button" class="chip" data-p="Crie um script de subliminar para foco e disciplina nos estudos.">Foco e estudos</button>
    <button type="button" class="chip" data-p="Crie um script de subliminar para dormir bem e relaxar.">Sono</button>
    <button type="button" class="chip" data-p="Crie um script de subliminar de prosperidade e merecimento.">Prosperidade</button>
  </div>
  <form class="form" id="form">
    <textarea id="inp" rows="1" placeholder="Escreva aqui para falar com a IA..." required></textarea>
    <button type="submit" id="send">Enviar</button>
  </form>
  <div class="cstat" id="cstat"></div>
  <div class="prov" id="prov">PROVEDOR: —</div>
</section>

<section class="card" id="libCard">
  <div class="head"><span>Biblioteca de Subliminares</span><span id="libCount"></span></div>
  <div class="brief" style="margin-top:10px">Escolha um tema e gere um script pronto na hora (funciona offline).</div>
  <div class="chips" id="libCats"></div>
  <div class="log" id="libOut" style="height:auto;min-height:90px;max-height:340px;white-space:pre-wrap;font-family:Arial,sans-serif;font-size:.86rem;line-height:1.6;display:block">Toque em um tema acima.</div>
  <div class="btns" style="margin-top:12px;grid-template-columns:1fr 1fr 1fr">
    <button type="button" id="libCopy">Copiar</button>
    <button type="button" id="libDown">Baixar .txt</button>
    <button type="button" id="libSpeak">Ouvir</button>
  </div>
</section>

<section class="card">
  <div class="head"><span>Grade de monitoramento global &amp; vetores de influência</span></div>
  <div class="tabs">
    <button class="tab active" data-s="BR" type="button">ALVO: BRASIL</button>
    <button class="tab" data-s="US" type="button">ALVO: EUA</button>
    <button class="tab" data-s="GL" type="button">REDE GLOBAL</button>
  </div>
  <div class="brief" id="brief"></div>
  <div class="cams" id="cams"></div>
  <div id="vecs"></div>
</section>

</div>
<script>
const SECTORS = __SECTOR_DATA__;
let sector = "BR", voice = true, lastReply = "", busy = false, tick = 0;
let chat = [{role:"assistant", provider:"HUD-CORE", ts:ts(),
  text:"Enlace neural ativo. Sou o núcleo do SKYNET. Posso criar scripts de subliminar personalizados para você — diga o objetivo (ex.: confiança, foco, sono), o tom e a duração que você quer."}];

function ts(){return new Date().toISOString().slice(11,19)+" UTC";}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}

// equalizador
const eq = document.getElementById("eq");
for(let i=0;i<12;i++){const d=document.createElement("i");d.style.animationDelay=(i*0.09)+"s";eq.appendChild(d);}

function render(){
  const log = document.getElementById("log");
  log.innerHTML = chat.map(m=>`<div class="msg ${m.role==="user"?"user":"assistant"}${m.typing?" typing":""}"><span class="meta">${m.role==="user"?"VOCÊ":"SKYNET"} · ${esc(m.ts||"")}</span>${esc(m.text)}</div>`).join("");
  log.scrollTop = log.scrollHeight;
}

function speak(t){
  if(!voice || !("speechSynthesis" in window) || !t) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(t.slice(0,1500)); u.lang="pt-BR"; speechSynthesis.speak(u);
}
btnVoice.onclick = ()=>{voice=!voice; btnVoice.textContent="VOZ IA: "+(voice?"ON":"OFF"); btnVoice.classList.toggle("on",voice); if(!voice) speechSynthesis.cancel();};
btnRepeat.onclick = ()=>{const w=voice; voice=true; speak(lastReply||QUOTE_TXT); voice=w;};
const QUOTE_TXT = "__QUOTE_RAW__";

async function send(text){
  if(busy) return;
  busy = true; send_btn(true);
  const history = chat.filter(m=>!m.typing).slice(-14).map(m=>({role:m.role,text:m.text}));
  chat.push({role:"user",text,ts:ts()}); chat.push({role:"assistant",text:"processando...",typing:true,ts:ts()});
  render(); cstat.textContent="";
  try{
    const r = await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({message:text,sector,history})});
    const d = await r.json();
    chat = chat.filter(m=>!m.typing);
    if(!r.ok) throw new Error(d.detail||d.error||("HTTP "+r.status));
    chat.push({role:"assistant",text:d.reply,ts:ts()});
    lastReply = d.reply; prov.textContent = "PROVEDOR: "+(d.provider||"—");
    cstat.textContent = d.warning||""; speak(d.reply);
  }catch(e){
    chat = chat.filter(m=>!m.typing);
    chat.push({role:"assistant",text:"Falha no enlace: "+(e.message||e),ts:ts()});
    cstat.textContent = "ERRO NO ENLACE";
  }
  busy=false; send_btn(false); render(); inp.focus();
}
function send_btn(b){document.getElementById("send").disabled=b;}

form.addEventListener("submit",e=>{e.preventDefault();const t=inp.value.trim();if(!t)return;inp.value="";inp.style.height="auto";send(t);});
inp.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey&&window.innerWidth>700){e.preventDefault();form.requestSubmit();}});
inp.addEventListener("input",()=>{inp.style.height="auto";inp.style.height=Math.min(inp.scrollHeight,140)+"px";});
document.querySelectorAll(".chip").forEach(c=>c.onclick=()=>send(c.dataset.p));
btnClear.onclick = ()=>{speechSynthesis.cancel();lastReply="";chat=[{role:"assistant",text:"Histórico limpo. Diga o que você quer criar.",ts:ts()}];render();};

// biblioteca
let libText = "", libKey = "";
async function loadLib(){
  try{
    const d = await (await fetch("/api/library")).json();
    libCount.textContent = d.categories.reduce((a,c)=>a+c.total,0)+" frases";
    libCats.innerHTML = d.categories.map(c=>`<button type="button" class="chip" data-k="${esc(c.key)}">${esc(c.label)}</button>`).join("");
    document.querySelectorAll("#libCats .chip").forEach(b=>b.onclick=()=>genLib(b.dataset.k,b));
  }catch(e){libOut.textContent="Biblioteca indisponível.";}
}
async function genLib(k,btn){
  libKey=k;
  document.querySelectorAll("#libCats .chip").forEach(b=>b.classList.toggle("on",b===btn));
  const d = await (await fetch("/api/script?cat="+encodeURIComponent(k)+"&n=12&_="+Date.now())).json();
  libText = d.text||""; libOut.textContent = libText;
}
libCopy.onclick = async()=>{if(!libText)return;try{await navigator.clipboard.writeText(libText);libCopy.textContent="Copiado!";setTimeout(()=>libCopy.textContent="Copiar",1500);}catch(e){}};
libDown.onclick = ()=>{if(!libText)return;const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([libText],{type:"text/plain;charset=utf-8"}));a.download="subliminar-"+libKey+".txt";a.click();};
libSpeak.onclick = ()=>{if(!libText||!("speechSynthesis" in window))return;speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(libText);u.lang="pt-BR";u.rate=.85;speechSynthesis.speak(u);};
loadLib();

// painel
function setSector(k){
  sector=k; const s=SECTORS[k];
  document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("active",t.dataset.s===k));
  brief.textContent = `${s.label} // ESTABILIDADE ${(s.stability*100).toFixed(1)}% // ${s.brief}`;
  cams.innerHTML = s.cams.map(c=>`<div class="cam"><div class="t"><span>${esc(c.id)} // ${esc(c.title)}</span><b>● ${esc(c.status)}</b></div><canvas data-seed="${c.seed}"></canvas></div>`).join("");
  vecs.innerHTML = s.vectors.map(v=>`<div class="vec"><span>${esc(v.code)}</span><span class="bar"><i style="width:${Math.round(v.weight*100)}%"></i></span><span>${esc(v.delta)}</span></div>`).join("");
}
document.querySelectorAll(".tab").forEach(t=>t.onclick=()=>setSector(t.dataset.s));

function loop(){
  tick++;
  document.querySelectorAll(".cam canvas").forEach(cv=>{
    const w=cv.width=cv.clientWidth||260,h=cv.height=cv.clientHeight||110,x=cv.getContext("2d"),seed=+cv.dataset.seed;
    x.fillStyle="#02070c";x.fillRect(0,0,w,h);x.strokeStyle="rgba(110,239,255,.12)";
    for(let i=0;i<w;i+=24){x.beginPath();x.moveTo(i,0);x.lineTo(i,h);x.stroke();}
    x.strokeStyle="#6eefff";x.beginPath();
    for(let i=0;i<w;i+=4){const y=h/2+Math.sin((i+tick*2.5+seed*11)*.04)*h*.26;i?x.lineTo(i,y):x.moveTo(i,y);}
    x.stroke();
  });
  pupil.setAttribute("r",(24+Math.sin(tick*.05)*4).toFixed(1));
  clock.textContent=new Date().toISOString().slice(11,19)+" UTC";
  requestAnimationFrame(loop);
}
render(); setSector("BR"); requestAnimationFrame(loop);
</script>
</body>
</html>
"""


def build_html() -> str:
    page = HTML_TEMPLATE
    page = page.replace("__VERSION__", htmllib.escape(VERSION))
    page = page.replace("__LAYER__", htmllib.escape(LAYER))
    page = page.replace("__QUOTE_RAW__", QUOTE.replace('"', '\\"'))
    page = page.replace("__QUOTE__", htmllib.escape(QUOTE))
    sectors = json.dumps(SECTOR_DATA, ensure_ascii=False).replace("</", "<\\/")
    return page.replace("__SECTOR_DATA__", sectors)


class Handler(BaseHTTPRequestHandler):
    server_version = "SKYNET-HUD/35"

    def log_message(self, fmt, *args):
        if DEBUG:
            sys.stderr.write(f"[HUD] {fmt % args}\n")

    def _send(self, code, ctype, raw, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(raw)

    def _json(self, code, payload):
        self._send(code, "application/json; charset=utf-8", json.dumps(payload, ensure_ascii=False).encode("utf-8"))

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urlparse(self.path).path
        try:
            if path in ("/", "/index.html"):
                self._send(200, "text/html; charset=utf-8", build_html().encode("utf-8"))
            elif path == "/healthz":
                self._json(200, {"ok": True, "version": VERSION, "uptime_s": round(time.time() - START_TIME, 1)})
            elif path == "/api/library":
                self._json(200, {"categories": [{"key": k, "label": m["label"], "total": sum(len(g) for g in LIBRARY[k])}
                                                for k, m in LIBRARY_META.items()]})
            elif path == "/api/script":
                qs = parse_qs(urlparse(self.path).query)
                cat = (qs.get("cat", ["confianca"])[0] or "confianca")
                try:
                    n = int(qs.get("n", ["12"])[0])
                except ValueError:
                    n = 12
                if cat not in LIBRARY:
                    self._json(404, {"error": "categoria_invalida"})
                else:
                    self._json(200, {"cat": cat, "text": build_script(cat, n)})
            elif path == "/api/status":
                self._json(200, {"version": VERSION, "layer": LAYER,
                                 "ai_configured": any(os.environ.get(k) for k in ("GEMINI_API_KEY", "GROQ_API_KEY", "OPENAI_API_KEY"))})
            else:
                self._json(404, {"error": "not_found"})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            self._json(500, {"error": "server_error", "detail": str(exc)})

    def do_POST(self):
        if urlparse(self.path).path != "/api/chat":
            self._json(404, {"error": "not_found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            code, out = handle_chat(self.rfile.read(min(length, 200_000)))
            self._json(code, out)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            self._json(500, {"error": "chat_error", "detail": str(exc)})


def handle_chat(raw: bytes):
    """Lógica do chat, compartilhada entre o servidor embutido e o WSGI (gunicorn)."""
    payload = json.loads(raw.decode("utf-8") or "{}")
    message = str(payload.get("message", "")).strip()[:3000]
    sector = str(payload.get("sector", "BR")).upper()
    if not message:
        return 400, {"error": "empty_message"}
    low = message.lower()
    if any(t in low for t in RISK_TERMS):
        return 200, {"reply": CRISIS_REPLY, "provider": "SEGURANÇA", "warning": ""}
    hist = payload.get("history") if isinstance(payload.get("history"), list) else []
    reply, provider, warning = ask_ai(message, sector, hist)
    return 200, {"reply": reply, "provider": provider, "warning": warning}


def app(environ, start_response):
    """Compatível com `gunicorn app:app` (WSGI). Também funciona com `python app.py`."""
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO", "/")
    qs = parse_qs(environ.get("QUERY_STRING", ""))

    def reply(code, ctype, raw):
        phrase = {200: "OK", 400: "Bad Request", 404: "Not Found", 500: "Internal Server Error"}.get(code, "OK")
        start_response(f"{code} {phrase}", [("Content-Type", ctype), ("Content-Length", str(len(raw))),
                                            ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff")])
        return [b"" if method == "HEAD" else raw]

    def jreply(code, obj):
        return reply(code, "application/json; charset=utf-8", json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    try:
        if method == "POST" and path == "/api/chat":
            n = int(environ.get("CONTENT_LENGTH") or 0)
            code, out = handle_chat(environ["wsgi.input"].read(min(n, 200_000)))
            return jreply(code, out)
        if method not in ("GET", "HEAD"):
            return jreply(404, {"error": "not_found"})
        if path in ("/", "/index.html"):
            return reply(200, "text/html; charset=utf-8", build_html().encode("utf-8"))
        if path == "/healthz":
            return jreply(200, {"ok": True, "version": VERSION, "uptime_s": round(time.time() - START_TIME, 1)})
        if path == "/api/status":
            return jreply(200, {"version": VERSION, "layer": LAYER,
                                "ai_configured": any(os.environ.get(k) for k in ("GEMINI_API_KEY", "GROQ_API_KEY", "OPENAI_API_KEY"))})
        if path == "/api/library":
            return jreply(200, {"categories": [{"key": k, "label": m["label"], "total": sum(len(g) for g in LIBRARY[k])}
                                               for k, m in LIBRARY_META.items()]})
        if path == "/api/script":
            cat = (qs.get("cat", ["confianca"])[0] or "confianca")
            try:
                n = int(qs.get("n", ["12"])[0])
            except ValueError:
                n = 12
            if cat not in LIBRARY:
                return jreply(404, {"error": "categoria_invalida"})
            return jreply(200, {"cat": cat, "text": build_script(cat, n)})
        return jreply(404, {"error": "not_found"})
    except Exception as exc:
        return jreply(500, {"error": "server_error", "detail": str(exc)})


def main():
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)

    def stop(signum, frame):
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    print(f"[SKYNET HUD] {VERSION} em 0.0.0.0:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
