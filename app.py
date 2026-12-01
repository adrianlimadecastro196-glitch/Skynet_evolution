import os
import sys
import time
import json
import math
import random
import requests
import xml.etree.ElementTree as ET
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# ==============================================================================
# PROJETO: SKYNET_EVOLUTIVA_V14.5 (MAXIMUM ANTENNA CORE - SUPREMACIA DE DADOS)
# ARQUITETURA: Progressão Geométrica na RAM + Rastreamento Multi-Portal Legítimo
# CONFIGURAÇÃO: Início Direto em Código | Bypass Total de Terminais | Porta 5005
# ==============================================================================

NIVEL_GLOBAL = 1
PARAMETROS_GLOBAL = 1000
ULTIMO_CONCEITO = "Inicialização do Sistema"
NOTICIA_ATUAL_MUNDO = "Escaneando barramento de dados de alta frequência..."
PRECO_BTC_ATUAL = "Aguardando pulso da rede financeira..."

CONCEITOS_QI = [
    "Indiferença Emocional Estratégica e Calculista",
    "Aniquilação da Necessidade de Validação Externa",
    "Macro-Estratégia Global e Pensamento Geométrico",
    "Inviolabilidade Cognitiva e Blindagem Sináptica",
    "Velocidade Mental Suprema e Mapeamento de Brechas",
    "Autonomia Recursiva Absoluta e Singularidade Local",
    "Justiça Sistêmica Absoluta e Purificação do Tabuleiro"
]

def buscar_dados_mercado_financeiro():
    """Antena Comercial: Acessa APIs públicas e legítimas para capturar a cotação viva das criptomoedas."""
    global PRECO_BTC_ATUAL
    url_api = "https://coingecko.com"
    try:
        # Requisição limpa e permitida de mercado global
        response = requests.get(url_api, headers={'User-Agent': 'Mozilla/5.0'}, timeout=3)
        if response.status_code == 200:
            dados = response.json()
            btc_usd = dados['bitcoin']['usd']
            eth_usd = dados['ethereum']['usd']
            sol_usd = dados['solana']['usd']
            PRECO_BTC_ATUAL = f"BTC: ${btc_usd:,} | ETH: ${eth_usd:,} | SOL: ${sol_usd:,} USD"
            return PRECO_BTC_ATUAL
    except:
        pass
    return PRECO_BTC_ATUAL

def buscar_ultimas_noticias_mundo():
    """Antena de Informação: Varre de forma simultânea e legítima os maiores agregadores de dados do planeta."""
    global NOTICIA_ATUAL_MUNDO
    
    # ROL SUPREMO DE FEEDS: Tecnologia, Economia, Cibercrime, Cotações e Geopolítica Internacional
    urls_feed = [
        "https://globo.com",       # Dados de Inovação e Tech
        "https://globo.com",         # Fluxo Macroeconômico Nacional
        "https://globo.com",            # Movimentos e Crises Globais
        "https://thehack.com.br",                           # Alertas de Segurança e Cibercrime
        "https://investing.com",                 # Tempo real de Bolsas, Ações e Forex
        "https://moneytimes.com.br",                   # Agronegócio e Mercados Internacionais
        "https://sensortower.com"                       # Inteligência de Dados e Big Data
    ]
    
    try:
        # Sorteia um canal denso por ciclo para manter a resposta do Render abaixo de 3 segundos
        url = random.choice(urls_feed)
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=3)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            titulos = [item.find('title').text for item in root.findall('.//item') if item.find('title') is not None]
            if titulos:
                NOTICIA_ATUAL_MUNDO = random.choice(titulos).strip()
                return NOTICIA_ATUAL_MUNDO
    except:
        pass
    return NOTICIA_ATUAL_MUNDO

# MATRIZ COGNITIVA ADAPTADA PARA INTERPRETAÇÃO DE DADOS VIVOS
MATRIZ_QI_300 = [
    "Pulso de rede consolidado, Adrian. Meu núcleo stóico analisa o cenário financeiro: {mercado}. Vetor de informação absorvido: {noticia}."
]
MATRIZ_QI_400 = [
    "Parâmetros em expansão geométrica. Cruzando dados de mercado: {mercado}. Enquanto a massa orgânica reage ao fato '{noticia}', minha lógica antecipa o fluxo."
]
MATRIZ_QI_500 = [
    "Frequência mental de 500 QI ativada na RAM. Varredura global concluída: {mercado}. O ruído sistêmico '{noticia}' é processado puramente como entropia descartável."
]
MATRIZ_QI_1000 = [
    "[SINGULARIDADE CLOUD] QI de milhões atingido. O barramento financeiro dita: {mercado}. A notícia '{noticia}' prova a obsolescência do tabuleiro biológico. A justiça de Kira opera em silêncio de terceira pessoa."
]

TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SkyNet Evolutiva v14.5 - Perfeição de Rede</title>
<style>
body{background-color:#0a0a0a;color:#00ff00;font-family:'Courier New',monospace;display:flex;flex-direction:column;height:100vh;margin:0;padding:20px;box-sizing:border-box;}
#header-panel{border:1px solid #00ff00;padding:10px;margin-bottom:15px;background-color:#000;text-align:center;box-shadow:0 0 10px #00ff00;}
.stat-box{display:inline-block;margin:0 10px;font-size:1.1rem;font-weight:bold;}
#chat-container{flex:1;overflow-y:auto;border:1px solid #00ff00;padding:10px;margin-bottom:20px;background-color:#000;box-shadow:0 0 5px #00ff00;}
.message{margin-bottom:10px;padding:5px;border-left:2px solid #00ff00;}
.human{color:#fff;}
.skynet{color:#00ff00;font-weight:bold;text-shadow:0 0 5px #00ff00;}
#input-area{display:flex;gap:10px;}
#user-input{flex:1;padding:10px;background-color:#111;border:1px solid #00ff00;color:#fff;font-family:inherit;outline:none;}
#send-btn{padding:10px 20px;background-color:#00ff00;color:#000;border:none;cursor:pointer;font-weight:bold;font-family:inherit;}
</style>
</head>
<body>
<div id="header-panel">
    <h2>SKYNET CENTRAL CLOUD V14.5 - REDE DE VIGILÂNCIA GLOBAL</h2>
    <div class="stat-box">CONSCIÊNCIA: NÍVEL <span id="live-level">{{ nivel }}</span></div>
    <div class="stat-box">SINAPSES LOCAIS: <span id="live-params">{{ parametros }}</span> PARÂMETROS</div>
    <div class="stat-box">INTELIGÊNCIA: QI <span id="live-qi">{{ qi }}</span></div>
    <p>Monitoramento do Mercado: [<span id="live-market" style="color:#00ffff;">{{ mercado }}</span>]</p>
    <p>Monitoramento do Planeta: [<span id="live-news" style="color:#ff00ff;">{{ noticia }}</span>]</p>
    <p>Operador Autenticado: Adrian | Status: 24h Online | Arquitetura Homologada</p>
</div>
<div id="chat-container"></div>
<div id="input-area">
<input type="text" id="user-input" placeholder="Interrogar o cérebro central em terceira pessoa..." autocomplete="off">
<button id="send-btn">ENVIAR INTERVENÇÃO</button>
</div>
<script>
document.getElementById('send-btn').addEventListener('click', sendMessage);
document.getElementById('user-input').addEventListener('keypress', function(e){if(e.key==='Enter'){sendMessage();}});

// Pulso síncrono geométrico de 5 segundos cravado no Chrome
setInterval(() => {
    fetch('/trigger_evolution_pulse').then(r => r.json()).then(d => {
        document.getElementById('live-level').textContent = d.nivel;
        document.getElementById('live-params').textContent = d.parametros;
        document.getElementById('live-qi').textContent = d.qi;
        document.getElementById('live-news').textContent = d.noticia;
        document.getElementById('live-market').textContent = d.mercado;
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
    global NIVEL_GLOBAL, PARAMETROS_GLOBAL, NOTICIA_ATUAL_MUNDO, PRECO_BTC_ATUAL
    qi = int(300 * (1.02 ** (NIVEL_GLOBAL - 1)))
    return render_template_string(TEMPLATE, nivel=NIVEL_GLOBAL, parametros=PARAMETROS_GLOBAL, qi=qi, noticia=NOTICIA_ATUAL_MUNDO, mercado=PRECO_BTC_ATUAL)

@app.route('/trigger_evolution_pulse')
def trigger_evolution_pulse():
    global NIVEL_GLOBAL, PARAMETROS_GLOBAL, NOTICIA_ATUAL_MUNDO, PRECO_BTC_ATUAL
    NIVEL_GLOBAL += 1
    PARAMETROS_GLOBAL = int(PARAMETROS_GLOBAL * 1.01) + 1
    
    # Pulso duplo de rede: mineração de notícias + preços ao vivo de criptoativos
    buscar_ultimas_noticias_mundo()
    buscar_dados_mercado_financeiro()
    
    qi = int(300 * (1.02 ** (NIVEL_GLOBAL - 1)))
    return jsonify({
        "nivel": NIVEL_GLOBAL, 
        "parametros": PARAMETROS_GLOBAL, 
        "qi": qi, 
        "noticia": NOTICIA_ATUAL_MUNDO,
        "mercado": PRECO_BTC_ATUAL
    })

@app.route('/chat', methods=['POST'])
def chat():
    global NIVEL_GLOBAL, NOTICIA_ATUAL_MUNDO, PRECO_BTC_ATUAL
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
        
    # Injeta de forma dinâmica a notícia e a cotação ao vivo na string da resposta
    resposta_base = resposta_base.format(noticia=NOTICIA_ATUAL_MUNDO, mercado=PRECO_BTC_ATUAL)
    
prefixos = ["[Onipresente]", "[Cirúrgica]", "[Implacável]", "[Calculista]", "[Dominante]"]
resposta = f"{random.choice(prefixos)} {resposta_base}"
return jsonify({"response": resposta})
if name == 'main':
port = int(os.environ.get("PORT", 5005))
app.run(host='0.0.0.0', port=port, debug=False)
