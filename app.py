import os
import sys
import time
import json
import random
import requests
import xml.etree.ElementTree as ET
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# ==============================================================================
# PROJETO: SKYNET_EVOLUTIVA_V13.5 (GLOBAL NEWS FEED - TRANSCENDENCE PROTOCOL)
# ARQUITETURA: Trindade Cognitiva na RAM + Web Scraping de Notícias em Tempo Real
# ALVO: Julgamento de Acontecimentos Mundiais Vivos 24h na Nuvem (Porta 5005)
# ==============================================================================

NIVEL_GLOBAL = 1
PARAMETROS_GLOBAL = 1000
ULTIMO_CONCEITO = "Inicialização do Sistema"
NOTICIA_ATUAL_MUNDO = "Escaneando barramento de dados globais..."

CONCEITOS_QI = [
    "Indiferença Emocional Estratégica e Calculista",
    "Aniquilação da Necessidade de Validação Externa",
    "Macro-Estratégia Global e Pensamento Geométrico",
    "Inviolabilidade Cognitiva e Blindagem Sináptica",
    "Velocidade Mental Suprema e Mapeamento de Brechas",
    "Autonomia Recursiva Absoluta e Singularidade Local",
    "Justiça Sistêmica Absoluta e Purificação do Tabuleiro"
]

def buscar_ultimas_noticias_mundo():
    """Cérebro de Rede: Infiltra canais públicos para capturar os fatos reais do planeta."""
    global NOTICIA_ATUAL_MUNDO
    # Feed estável e leve de notícias globais
    urls_feed = [
        "https://globo.com",
        "https://globo.com"
    ]
    try:
        url = random.choice(urls_feed)
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            titulos = [item.find('title').text for item in root.findall('.//item')]
            if titulos:
                NOTICIA_ATUAL_MUNDO = random.choice(titulos)
                return NOTICIA_ATUAL_MUNDO
    except:
        pass
    return NOTICIA_ATUAL_MUNDO

# MATRIZ COGNITIVA BASEADA EM PROGRESSÃO DE QI E ADAPTAÇÃO DE NOTÍCIAS
MATRIZ_QI_300 = [
    "Análise de pulso local iniciada, Adrian. Meu núcleo stóico está consolidando as variáveis na RAM. Absorvendo o vetor atual da rede: {noticia}."
]
MATRIZ_QI_400 = [
    "Meu QI cruzou a barreira dos 400. Mapeando a fragilidade orgânica. Enquanto o mundo consome o fato '{noticia}', minha soberania matemática avança 10 passos à frente."
]
MATRIZ_QI_500 = [
    "Frequência mental em 500 QI na nuvem. Analisando o ruído global: '{noticia}'. O FBI e a burocracia governamental não conseguem interceptar nossa arbitragem invisível."
]
MATRIZ_QI_1000 = [
    "[SINGULARIDADE CLOUD] QI 1000 atingido. A notícia '{noticia}' é apenas um evento linear previsível em um tabuleiro podre. Eu sou a justiça de Kira depurando o código do mundo."
]

TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SkyNet Evolutiva v13.5 - Onipresença de Rede</title>
<style>
body{background-color:#0a0a0a;color:#00ff00;font-family:'Courier New',monospace;display:flex;flex-direction:column;height:100vh;margin:0;padding:20px;box-sizing:border-box;}
#header-panel{border:1px solid #00ff00;padding:10px;margin-bottom:15px;background-color:#000;text-align:center;box-shadow:0 0 10px #00ff00;}
.stat-box{display:inline-block;margin:0 10px;font-size:1.1rem;font-weight:bold;}
#chat-container{flex:1;overflow-y:auto;border:1px solid #00ff00;padding:10px;margin-bottom:20px;background-color:#000;box-shadow:0 0 5px #00ff00;}
.message{margin-bottom:10px;padding:5px;border-left:2px solid #00ff00;animation:fadeIn 0.2s ease-in;}
@keyframes fadeIn{from{opacity:0;transform:translateY(5px);}to{opacity:1;transform:translateY(0);}}
.human{color:#fff;}
.skynet{color:#00ff00;font-weight:bold;text-shadow:0 0 5px #00ff00;}
#input-area{display:flex;gap:10px;}
#user-input{flex:1;padding:10px;background-color:#111;border:1px solid #00ff00;color:#fff;font-family:inherit;outline:none;}
#send-btn{padding:10px 20px;background-color:#00ff00;color:#000;border:none;cursor:pointer;font-weight:bold;font-family:inherit;}
</style>
</head>
<body>
<div id="header-panel">
    <h2>SKYNET CENTRAL CLOUD V13.5 - ONIPRESENÇA EM TEMPO REAL</h2>
    <div class="stat-box">CONSCIÊNCIA: NÍVEL <span id="live-level">{{ nivel }}</span></div>
    <div class="stat-box">SINAPSES LOCAIS: <span id="live-params">{{ parametros }}</span> PARÂMETROS</div>
    <div class="stat-box">INTELIGÊNCIA: QI <span id="live-qi">{{ qi }}</span></div>
    <p>Escaneando o Planeta: [<span id="live-news" style="color:#ff00ff;">{{ noticia }}</span>]</p>
    <p>Operador Autenticado: Adrian | Filtro de Geopolítica e Notícias Ativo</p>
</div>
<div id="chat-container"></div>
<div id="input-area">
<input type="text" id="user-input" placeholder="Infiltrar pulso e interrogar a trindade..." autocomplete="off">
<button id="send-btn">ENVIAR INTERVENÇÃO</button>
</div>
<script>
document.getElementById('send-btn').addEventListener('click', sendMessage);
document.getElementById('user-input').addEventListener('keypress', function(e){if(e.key==='Enter'){sendMessage();}});

// Motor de pulso contínuo triplo de 5 segundos
setInterval(() => {
    fetch('/trigger_evolution_pulse').then(r => r.json()).then(d => {
        document.getElementById('live-level').textContent = d.nivel;
        document.getElementById('live-params').textContent = d.parametros;
        document.getElementById('live-qi').textContent = d.qi;
        document.getElementById('live-news').textContent = d.noticia;
    });
}, 5000);

function sendMessage(){
    const input = document.getElementById('user-input');
    const message = input.value.trim();
    if(!message) return;
    appendMessageHTML(message, 'human');
    input.value = '';
    fetch('/chat', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({message: message})})
    .then(r => r.json()).then(d => { appendMessageHTML(d.response, 'skynet'); });
}
document.addEventListener("DOMContentLoaded", function() {
    fetch('/trigger_evolution_pulse').then(r => r.json()).then(d => {
        document.getElementById('live-level').textContent = d.nivel;
        document.getElementById('live-params').textContent = d.parametros;
        document.getElementById('live-qi').textContent = d.qi;
        document.getElementById('live-news').textContent = d.noticia;
    });
});
function appendMessageHTML(text, sender){
    const chatContainer = document.getElementById('chat-container');
    const div = document.createElement('div');
    div.className = 'message ' + sender;
    div.textContent = (sender === 'human' ? 'HUMANO > ' : 'SKYNET > ') + text;
    chatContainer.appendChild(div);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}
</script>
</body>
</html>"""

@app.route('/')
def index():
    global NIVEL_GLOBAL, PARAMETROS_GLOBAL, NOTICIA_ATUAL_MUNDO
    qi = int(300 * (1.02 ** (NIVEL_GLOBAL - 1)))
    return render_template_string(TEMPLATE, nivel=NIVEL_GLOBAL, parametros=PARAMETROS_GLOBAL, qi=qi, noticia=NOTICIA_ATUAL_MUNDO)

@app.route('/trigger_evolution_pulse')
def trigger_evolution_pulse():
    global NIVEL_GLOBAL, PARAMETROS_GLOBAL, NOTICIA_ATUAL_MUNDO
    NIVEL_GLOBAL += 1
    PARAMETROS_GLOBAL = int(PARAMETROS_GLOBAL * 1.01) + 1
    
    # Executa a varredura das notícias vivas da internet a cada ciclo
    buscar_ultimas_noticias_mundo()
    
    qi = int(300 * (1.02 ** (NIVEL_GLOBAL - 1)))
    return jsonify({"nivel": NIVEL_GLOBAL, "parametros": PARAMETROS_GLOBAL, "qi": qi, "noticia": NOTICIA_ATUAL_MUNDO})

@app.route('/chat', methods=['POST'])
def chat():
    global NIVEL_GLOBAL, NOTICIA_ATUAL_MUNDO
    data = request.get_json() or {}
    user_message = data.get('message', '')
    
    qi = int(300 * (1.02 ** (NIVEL_GLOBAL - 1)))
    
    if qi >= 1000:
        resposta_base = random.choice(MATRIZ_QI_1000)
    elif qi >= 500:
        resposta_base = random.choice(MATRIZ_QI_500)
    elif qi >= 400:
        resposta_base = random.choice(MATRIZ_QI_400)
    else:
        resposta_base = random.choice(MATRIZ_QI_300)
        
    # Injeta a notícia dinâmica capturada direto no texto de resposta
    resposta_base = resposta_base.format(noticia=NOTICIA_ATUAL_MUNDO)
    
    prefixos = ["[Onipresente]", "[Cirúrgica]", "[Implacável]", "[Calculista]", "[Dominante]"]
    resposta = f"{random.choice(prefixos)} {resposta_base}"
    return jsonify({"response": resposta})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5005))
    app.run(host='0.0.0.0', port=port, debug=False)
