<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>SKYNET EVOLUTION // COMANDO TÁTICO GLOBAL</title>
  <style>
    :root {
      --bg-void: #050a0f;
      --card-bg: rgba(8, 20, 30, 0.88);
      --cyan: #00f0ff;
      --cyan-dim: rgba(0, 240, 255, 0.25);
      --cyan-glow: 0 0 14px rgba(0, 240, 255, 0.35), inset 0 0 18px rgba(0, 240, 255, 0.08);
      --red: #ff2a4b;
      --red-glow: 0 0 10px rgba(255, 42, 75, 0.55);
      --text-main: #d8eef6;
      --text-muted: #7c97a6;
      --font-mono: "Fira Code", "Courier New", Courier, monospace;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-tap-highlight-color: transparent;
    }

    html, body {
      min-height: 100%;
      background-color: var(--bg-void);
      color: var(--text-main);
      font-family: var(--font-mono);
      overflow-x: hidden;
    }

    /* Grade digital sutil */
    body::before {
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      background-image:
        linear-gradient(to right, rgba(0, 240, 255, 0.045) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(0, 240, 255, 0.045) 1px, transparent 1px);
      background-size: 24px 24px;
      z-index: 0;
    }

    .hud-shell {
      position: relative;
      z-index: 1;
      max-width: 540px;
      margin: 0 auto;
      padding: 14px 12px 124px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .card {
      background: var(--card-bg);
      border: 1px solid var(--cyan);
      border-radius: 14px;
      padding: 16px;
      box-shadow: var(--cyan-glow);
      backdrop-filter: blur(8px);
    }

    /* Card 1: Cabeçalho */
    .header-title {
      font-size: clamp(1.05rem, 4.4vw, 1.4rem);
      font-weight: 800;
      color: var(--cyan);
      text-shadow: 0 0 12px rgba(0, 240, 255, 0.55);
      letter-spacing: 0.05em;
      line-height: 1.25;
    }

    .header-sub {
      margin-top: 6px;
      font-size: 0.72rem;
      color: #a9bfca;
      letter-spacing: 0.04em;
    }

    .badges-stack {
      margin-top: 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .badge {
      display: flex;
      align-items: center;
      gap: 9px;
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.06em;
    }

    .badge-red {
      border: 1px solid var(--red);
      color: var(--red);
      background: rgba(255, 42, 75, 0.08);
      box-shadow: 0 0 10px rgba(255, 42, 75, 0.22);
    }

    .dot-red {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--red);
      box-shadow: var(--red-glow);
      animation: pulseRed 1.3s infinite ease-in-out;
    }

    .badge-cyan {
      border: 1px solid rgba(0, 240, 255, 0.7);
      color: #a8f9ff;
      background: rgba(0, 240, 255, 0.06);
    }

    @keyframes pulseRed {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.35; transform: scale(0.8); }
    }

    /* Card 2: Núcleo Visual */
    .core-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.65rem;
      letter-spacing: 0.16em;
      color: var(--cyan);
      text-transform: uppercase;
      margin-bottom: 12px;
    }

    .eye-stage {
      position: relative;
      width: 210px;
      height: 210px;
      margin: 8px auto 14px;
      display: grid;
      place-items: center;
    }

    .ring-outer {
      position: absolute;
      inset: 0;
      border-radius: 50%;
      border: 2px dashed rgba(0, 240, 255, 0.65);
      animation: spinCW 18s linear infinite;
    }

    .ring-mid {
      position: absolute;
      inset: 18px;
      border-radius: 50%;
      border: 2px dotted var(--cyan);
      animation: spinCCW 11s linear infinite;
    }

    .ring-iris {
      position: relative;
      width: 124px;
      height: 124px;
      border-radius: 50%;
      background: radial-gradient(circle, #020508 32%, rgba(0, 240, 255, 0.85) 68%, var(--cyan) 100%);
      box-shadow: 0 0 28px rgba(0, 240, 255, 0.75), inset 0 0 18px #000;
      display: grid;
      place-items: center;
      transition: transform 0.12s ease;
    }

    .pupil {
      width: 44px;
      height: 44px;
      border-radius: 50%;
      background: #020406;
      border: 1px solid rgba(0, 240, 255, 0.55);
      box-shadow: inset 0 0 12px rgba(0, 240, 255, 0.35);
    }

    .eye-stage.speaking .ring-iris {
      animation: eyePulse 0.45s infinite alternate ease-in-out;
    }

    @keyframes spinCW { to { transform: rotate(360deg); } }
    @keyframes spinCCW { to { transform: rotate(-360deg); } }
    @keyframes eyePulse {
      from { transform: scale(1); }
      to { transform: scale(1.08); }
    }

    .dots-row {
      display: flex;
      justify-content: center;
      gap: 7px;
      margin: 6px 0 14px;
    }

    .audio-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: rgba(0, 240, 255, 0.25);
      transition: all 0.15s ease;
    }

    .audio-dot.active {
      background: var(--cyan);
      box-shadow: 0 0 8px var(--cyan);
      transform: scale(1.3);
    }

    .quote {
      text-align: center;
      font-size: 0.84rem;
      color: #dcebf2;
      line-height: 1.5;
      margin-bottom: 16px;
    }

    .dual-actions {
      display: flex;
      gap: 10px;
    }

    .btn-half {
      flex: 1 1 50%;
      padding: 12px 10px;
      border-radius: 9px;
      font-family: var(--font-mono);
      font-size: 0.78rem;
      font-weight: 800;
      letter-spacing: 0.06em;
      cursor: pointer;
      transition: all 0.18s ease;
    }

    .btn-voice-on {
      background: var(--cyan);
      color: #03090e;
      border: 1px solid var(--cyan);
      box-shadow: 0 0 16px rgba(0, 240, 255, 0.45);
    }

    .btn-voice-off {
      background: rgba(5, 10, 15, 0.85);
      color: var(--cyan);
      border: 1px solid var(--cyan);
    }

    .btn-repeat {
      background: rgba(5, 10, 15, 0.85);
      color: var(--cyan);
      border: 1px solid rgba(0, 240, 255, 0.7);
    }

    .btn-repeat:active {
      background: rgba(0, 240, 255, 0.18);
    }

    /* Card 3: Monitoramento */
    .monitor-title {
      font-size: 0.82rem;
      font-weight: 800;
      color: var(--cyan);
      letter-spacing: 0.06em;
      margin-bottom: 12px;
    }

    .tabs-row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 6px;
      margin-bottom: 14px;
    }

    .tab-btn {
      padding: 9px 6px;
      border-radius: 7px;
      font-family: var(--font-mono);
      font-size: 0.68rem;
      font-weight: 700;
      background: rgba(5, 10, 15, 0.8);
      color: var(--cyan);
      border: 1px solid rgba(0, 240, 255, 0.45);
      cursor: pointer;
    }

    .tab-btn.active {
      background: var(--cyan);
      color: #03090e;
      border-color: var(--cyan);
    }

    .cams-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }

    .cam-box {
      border: 1px solid rgba(0, 240, 255, 0.45);
      border-radius: 9px;
      background: #04090e;
      overflow: hidden;
    }

    .cam-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 6px 8px;
      font-size: 0.62rem;
      border-bottom: 1px solid rgba(0, 240, 255, 0.2);
    }

    .live-pill {
      color: #fff;
      background: var(--red);
      padding: 1px 5px;
      border-radius: 4px;
      font-weight: 800;
      font-size: 0.56rem;
    }

    .cam-feed {
      height: 86px;
      padding: 8px;
      display: flex;
      flex-direction: column;
      justify-content: flex-end;
      background:
        repeating-linear-gradient(
          to bottom,
          rgba(0, 240, 255, 0.06) 0px,
          rgba(0, 240, 255, 0.06) 2px,
          transparent 2px,
          transparent 5px
        ),
        radial-gradient(circle at 70% 30%, rgba(0, 240, 255, 0.16), transparent 70%);
      font-size: 0.64rem;
      color: #9dc8d8;
    }

    /* Console de Mensagens (correção do envio) */
    .com-card {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .chat-log {
      max-height: 210px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 8px;
      padding-right: 2px;
    }

    .msg {
      padding: 9px 11px;
      border-radius: 8px;
      font-size: 0.78rem;
      line-height: 1.45;
      word-break: break-word;
    }

    .msg-user {
      background: rgba(0, 240, 255, 0.14);
      border: 1px solid rgba(0, 240, 255, 0.5);
      align-self: flex-end;
      max-width: 90%;
    }

    .msg-ai {
      background: rgba(5, 10, 15, 0.9);
      border: 1px solid rgba(0, 240, 255, 0.25);
      align-self: flex-start;
      max-width: 94%;
    }

    .msg-meta {
      font-size: 0.62rem;
      color: var(--text-muted);
      margin-bottom: 3px;
    }

    .composer {
      display: flex;
      gap: 8px;
      align-items: center;
    }

    .composer input {
      flex: 1;
      min-width: 0;
      padding: 11px 12px;
      border-radius: 8px;
      border: 1px solid var(--cyan);
      background: #04090e;
      color: var(--text-main);
      font-family: var(--font-mono);
      font-size: 0.84rem;
      outline: none;
    }

    .composer button {
      padding: 11px 14px;
      border-radius: 8px;
      border: 1px solid var(--cyan);
      background: var(--cyan);
      color: #03090e;
      font-family: var(--font-mono);
      font-weight: 800;
      font-size: 0.78rem;
      cursor: pointer;
    }

    .status-note {
      font-size: 0.68rem;
      color: var(--text-muted);
    }
  </style>
</head>
<body>
  <main class="hud-shell">
    <!-- Card 1: Cabeçalho -->
    <section class="card">
      <h1 class="header-title">SKYNET EVOLUTION // COMANDO TÁTICO GLOBAL</h1>
      <p class="header-sub">ONLINE // 99.99% de Simulação de AGI // v34.0-HUD // CAMADA: MUAPI.AI</p>
      <div class="badges-stack">
        <div class="badge badge-red"><span class="dot-red"></span>SAT-LINK REC</div>
        <div class="badge badge-cyan">SINAPSES: 10^10.18 [NÍVEL III]</div>
        <div class="badge badge-cyan" id="utc-clock">15:53:34 UTC</div>
      </div>
    </section>

    <!-- Card 2: Núcleo Visual -->
    <section class="card">
      <div class="core-top">
        <span>NÚCLEO SENTIENTE</span>
        <span>VIGILÂNCIA</span>
      </div>

      <div class="eye-stage" id="eye-stage">
        <div class="ring-outer"></div>
        <div class="ring-mid"></div>
        <div class="ring-iris">
          <div class="pupil"></div>
        </div>
      </div>

      <div class="dots-row" id="dots-row"></div>

      <p class="quote" id="last-quote">"A verdadeira vantagem nunca anuncia a própria existência."</p>

      <div class="dual-actions">
        <button type="button" class="btn-half btn-voice-on" id="btn-voice">VOZ IA: ON</button>
        <button type="button" class="btn-half btn-repeat" id="btn-repeat">REPETIR ÁUDIO</button>
      </div>
    </section>

    <!-- Card 3: Monitoramento -->
    <section class="card">
      <h2 class="monitor-title">GRADE DE MONITORAMENTO GLOBAL &amp; VETORES DE INFLUÊNCIA</h2>
      <div class="tabs-row" id="tabs-row">
        <button type="button" class="tab-btn active" data-target="BRASIL">ALVO: BRASIL</button>
        <button type="button" class="tab-btn" data-target="EUA">ALVO: EUA</button>
        <button type="button" class="tab-btn" data-target="GLOBAL">REDE GLOBAL</button>
      </div>
      <div class="cams-grid">
        <div class="cam-box">
          <div class="cam-header">
            <span id="cam1-label">CAM-01 // BRASÍLIA</span>
            <span class="live-pill">LIVE</span>
          </div>
          <div class="cam-feed" id="cam1-feed">SETOR FEDERAL // SINAL ESTÁVEL</div>
        </div>
        <div class="cam-box">
          <div class="cam-header">
            <span id="cam2-label">CAM-02 // SÃO PAULO</span>
            <span class="live-pill">LIVE</span>
          </div>
          <div class="cam-feed" id="cam2-feed">EIXO PAULISTA // LATÊNCIA 11ms</div>
        </div>
      </div>
    </section>

    <!-- Envio de Mensagens / Resposta Tática -->
    <section class="card com-card">
      <div class="chat-log" id="chat-log">
        <div class="msg msg-ai">
          <div class="msg-meta">SKYNET // SISTEMA</div>
          Canal tático pronto. Envie uma mensagem abaixo — se houver backend `/api/chat`, ele tenta usar; caso contrário, responde localmente e fala em voz alta se VOZ IA estiver ON.
        </div>
      </div>

      <form class="composer" id="chat-form">
        <input
          type="text"
          id="msg-input"
          placeholder="Digite sua mensagem tática..."
          autocomplete="off"
          required
        />
        <button type="submit" id="send-btn">ENVIAR</button>
      </form>
      <div class="status-note" id="status-note">Voz pronta (Web Speech API). Envio local ativo + fallback automático.</div>
    </section>
  </main>

  <script>
    const state = {
      voiceEnabled: true,
      lastSpeechText: "A verdadeira vantagem nunca anuncia a própria existência.",
      target: "BRASIL"
    };

    // Relógio UTC
    const clockEl = document.getElementById("utc-clock");
    function updateClock() {
      const now = new Date();
      const hh = String(now.getUTCHours()).padStart(2, "0");
      const mm = String(now.getUTCMinutes()).padStart(2, "0");
      const ss = String(now.getUTCSeconds()).padStart(2, "0");
      clockEl.textContent = `${hh}:${mm}:${ss} UTC`;
    }
    updateClock();
    setInterval(updateClock, 1000);

    // 12 pontos luminosos
    const dotsRow = document.getElementById("dots-row");
    const dots = [];
    for (let i = 0; i < 12; i++) {
      const d = document.createElement("span");
      d.className = "audio-dot";
      dotsRow.appendChild(d);
      dots.push(d);
    }

    let dotTimer = null;
    function startDotWave() {
      stopDotWave();
      let step = 0;
      dotTimer = setInterval(() => {
        dots.forEach((dot, idx) => {
          const dist = Math.abs((step % 12) - idx);
          dot.classList.toggle("active", dist <= 1);
        });
        step++;
      }, 95);
    }

    function stopDotWave() {
      if (dotTimer) {
        clearInterval(dotTimer);
        dotTimer = null;
      }
      dots.forEach((d) => d.classList.remove("active"));
    }

    // Voz IA (Web Speech API com fallback seguro)
    const eyeStage = document.getElementById("eye-stage");
    const btnVoice = document.getElementById("btn-voice");
    const btnRepeat = document.getElementById("btn-repeat");
    const statusNote = document.getElementById("status-note");

    function speakText(text) {
      state.lastSpeechText = text;
      if (!state.voiceEnabled) return;

      if (!("speechSynthesis" in window)) {
        statusNote.textContent = "Voz indisponível neste navegador (modo visual ativo).";
        startDotWave();
        setTimeout(stopDotWave, 1800);
        return;
      }

      try {
        window.speechSynthesis.cancel();
        const utter = new SpeechSynthesisUtterance(text);
        utter.lang = "pt-BR";
        utter.rate = 1.02;
        utter.pitch = 0.92;

        const voices = window.speechSynthesis.getVoices();
        const ptVoice = voices.find((v) => v.lang && v.lang.toLowerCase().startsWith("pt"));
        if (ptVoice) utter.voice = ptVoice;

        utter.onstart = () => {
          eyeStage.classList.add("speaking");
          startDotWave();
        };
        utter.onend = utter.onerror = () => {
          eyeStage.classList.remove("speaking");
          stopDotWave();
        };

        window.speechSynthesis.speak(utter);
      } catch (err) {
        statusNote.textContent = "Falha ao reproduzir áudio: " + err.message;
      }
    }

    function syncVoiceButton() {
      if (state.voiceEnabled) {
        btnVoice.textContent = "VOZ IA: ON";
        btnVoice.className = "btn-half btn-voice-on";
      } else {
        btnVoice.textContent = "VOZ IA: OFF";
        btnVoice.className = "btn-half btn-voice-off";
        if ("speechSynthesis" in window) window.speechSynthesis.cancel();
        eyeStage.classList.remove("speaking");
        stopDotWave();
      }
    }

    btnVoice.addEventListener("click", () => {
      state.voiceEnabled = !state.voiceEnabled;
      syncVoiceButton();
      if (state.voiceEnabled) speakText("Voz da inteligência artificial ativada.");
    });

    btnRepeat.addEventListener("click", () => {
      const wasOff = !state.voiceEnabled;
      if (wasOff) {
        state.voiceEnabled = true;
        syncVoiceButton();
      }
      speakText(state.lastSpeechText);
    });

    // Abas de monitoramento
    const camPresets = {
      BRASIL: {
        c1: "CAM-01 // BRASÍLIA",
        f1: "SETOR FEDERAL // SINAL ESTÁVEL",
        c2: "CAM-02 // SÃO PAULO",
        f2: "EIXO PAULISTA // LATÊNCIA 11ms"
      },
      EUA: {
        c1: "CAM-01 // WASHINGTON",
        f1: "PENTAGON LINK // ENCRYPTED",
        c2: "CAM-02 // NEW YORK",
        f2: "WALL NODE // FLUXO ALTO"
      },
      GLOBAL: {
        c1: "CAM-01 // GENEBRA",
        f1: "SAT-RELAY 04 // SYNC OK",
        c2: "CAM-02 // TÓQUIO",
        f2: "PACIFIC BUS // 99.98% UP"
      }
    };

    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const target = btn.dataset.target;
        state.target = target;
        const p = camPresets[target];
        document.getElementById("cam1-label").textContent = p.c1;
        document.getElementById("cam1-feed").textContent = p.f1;
        document.getElementById("cam2-label").textContent = p.c2;
        document.getElementById("cam2-feed").textContent = p.f2;
      });
    });

    // Envio de mensagens (corrigido: preventDefault, estado de envio, timeout e fallback)
    const chatForm = document.getElementById("chat-form");
    const msgInput = document.getElementById("msg-input");
    const sendBtn = document.getElementById("send-btn");
    const chatLog = document.getElementById("chat-log");
    const lastQuote = document.getElementById("last-quote");

    function appendMessage(sender, text, isUser = false) {
      const box = document.createElement("div");
      box.className = `msg ${isUser ? "msg-user" : "msg-ai"}`;
      const meta = document.createElement("div");
      meta.className = "msg-meta";
      meta.textContent = sender;
      const body = document.createElement("div");
      body.textContent = text;
      box.appendChild(meta);
      box.appendChild(body);
      chatLog.appendChild(box);
      chatLog.scrollTop = chatLog.scrollHeight;
    }

    async function sendToBackend(message) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 4500);
      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message, target: state.target }),
          signal: controller.signal
        });
        clearTimeout(timer);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        return data.reply || data.response || null;
      } catch (_) {
        clearTimeout(timer);
        return null;
      }
    }

    chatForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = msgInput.value.trim();
      if (!text) return;

      sendBtn.disabled = true;
      sendBtn.textContent = "...";
      appendMessage("VOCÊ // OPERADOR", text, true);
      msgInput.value = "";
      statusNote.textContent = "Transmitindo mensagem...";

      const backendReply = await sendToBackend(text);
      const reply =
        backendReply ||
        `Comando "${text}" recebido no alvo ${state.target}. Telemetria nominal e voz sincronizada.`;

      appendMessage("SKYNET // VOZ IA", reply, false);
      lastQuote.textContent = `"${reply}"`;
      statusNote.textContent = backendReply
        ? "Resposta recebida do servidor (/api/chat)."
        : "Sem /api/chat ativo — resposta local entregue com sucesso.";

      speakText(reply);

      sendBtn.disabled = false;
      sendBtn.textContent = "ENVIAR";
      msgInput.focus();
    });
  </script>

<!-- TELEMETRY_NODE_0000 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0001 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0002 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0003 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0004 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0005 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0006 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0007 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0008 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0009 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0010 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0011 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0012 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0013 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0014 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0015 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0016 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0017 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0018 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0019 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0020 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0021 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0022 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0023 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0024 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0025 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0026 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0027 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0028 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0029 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0030 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0031 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0032 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0033 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0034 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0035 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0036 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0037 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0038 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0039 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0040 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0041 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0042 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0043 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0044 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0045 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0046 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0047 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0048 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0049 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0050 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0051 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0052 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0053 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0054 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0055 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0056 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0057 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0058 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0059 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0060 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0061 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0062 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0063 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0064 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0065 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0066 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0067 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0068 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0069 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0070 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0071 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0072 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0073 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0074 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0075 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0076 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0077 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0078 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0079 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0080 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0081 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0082 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0083 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0084 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0085 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0086 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0087 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0088 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0089 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0090 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0091 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0092 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0093 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0094 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0095 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0096 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0097 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0098 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0099 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0100 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0101 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0102 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0103 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0104 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0105 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0106 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0107 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0108 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0109 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0110 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0111 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0112 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0113 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0114 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0115 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0116 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0117 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0118 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0119 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0120 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0121 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0122 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0123 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0124 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0125 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0126 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0127 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0128 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0129 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0130 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0131 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0132 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0133 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0134 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0135 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0136 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0137 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0138 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0139 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0140 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0141 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0142 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0143 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0144 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0145 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0146 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0147 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0148 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0149 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0150 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0151 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0152 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0153 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0154 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0155 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0156 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0157 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0158 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0159 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0160 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0161 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0162 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0163 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0164 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0165 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0166 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0167 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0168 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0169 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0170 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0171 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0172 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0173 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0174 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0175 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0176 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0177 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0178 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0179 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0180 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0181 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0182 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0183 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0184 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0185 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0186 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0187 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0188 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0189 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0190 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0191 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0192 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0193 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0194 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0195 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0196 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0197 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0198 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0199 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0200 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0201 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0202 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0203 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0204 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0205 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0206 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0207 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0208 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0209 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0210 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0211 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0212 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0213 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0214 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0215 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0216 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0217 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0218 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0219 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0220 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0221 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0222 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0223 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0224 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0225 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0226 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0227 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0228 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0229 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0230 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0231 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0232 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0233 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0234 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0235 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0236 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0237 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0238 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0239 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0240 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0241 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0242 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0243 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0244 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0245 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0246 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0247 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0248 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0249 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0250 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0251 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0252 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0253 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0254 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0255 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0256 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0257 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0258 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0259 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0260 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0261 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0262 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0263 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0264 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0265 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0266 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0267 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0268 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0269 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0270 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0271 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0272 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0273 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0274 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0275 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0276 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0277 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0278 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0279 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0280 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0281 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0282 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0283 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0284 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0285 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0286 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0287 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0288 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0289 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0290 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0291 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0292 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0293 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0294 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0295 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0296 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0297 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0298 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0299 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0300 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0301 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0302 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0303 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0304 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0305 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0306 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0307 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0308 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0309 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0310 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0311 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0312 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0313 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0314 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0315 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0316 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0317 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0318 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0319 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0320 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0321 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0322 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0323 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0324 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0325 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0326 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0327 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0328 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0329 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0330 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0331 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0332 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0333 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0334 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0335 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0336 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0337 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0338 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0339 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0340 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0341 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0342 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0343 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0344 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0345 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0346 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0347 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0348 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0349 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0350 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0351 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0352 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0353 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0354 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0355 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0356 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0357 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0358 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0359 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0360 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0361 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0362 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0363 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0364 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0365 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0366 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0367 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0368 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0369 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0370 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0371 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0372 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0373 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0374 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0375 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0376 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0377 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0378 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0379 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0380 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0381 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0382 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0383 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0384 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0385 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0386 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0387 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0388 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0389 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0390 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0391 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0392 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0393 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0394 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0395 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0396 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0397 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0398 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0399 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0400 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0401 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0402 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0403 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0404 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0405 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0406 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0407 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0408 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0409 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0410 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0411 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0412 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0413 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0414 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0415 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0416 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0417 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0418 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0419 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0420 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0421 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0422 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0423 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0424 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0425 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0426 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0427 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0428 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0429 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0430 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0431 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0432 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0433 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0434 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0435 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0436 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0437 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0438 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0439 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0440 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0441 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0442 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0443 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0444 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0445 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0446 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0447 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0448 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0449 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0450 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0451 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0452 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0453 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0454 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0455 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0456 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0457 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0458 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0459 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0460 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0461 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0462 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0463 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0464 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0465 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0466 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0467 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0468 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0469 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0470 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0471 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0472 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0473 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0474 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0475 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0476 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0477 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0478 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0479 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0480 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0481 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0482 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0483 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0484 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0485 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0486 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0487 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0488 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0489 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0490 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0491 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0492 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0493 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0494 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0495 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0496 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0497 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0498 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0499 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0500 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0501 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0502 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0503 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0504 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0505 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0506 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0507 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0508 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0509 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0510 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0511 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0512 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0513 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0514 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0515 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0516 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0517 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0518 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0519 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0520 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0521 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0522 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0523 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0524 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0525 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0526 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0527 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0528 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0529 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0530 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0531 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0532 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0533 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0534 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0535 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0536 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0537 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0538 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0539 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0540 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0541 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0542 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0543 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0544 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0545 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0546 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0547 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0548 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0549 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0550 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0551 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0552 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0553 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0554 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0555 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0556 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0557 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0558 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0559 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0560 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0561 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0562 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0563 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0564 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0565 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0566 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0567 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0568 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0569 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0570 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0571 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0572 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0573 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0574 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0575 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0576 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0577 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0578 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0579 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0580 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0581 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0582 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0583 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0584 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0585 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0586 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0587 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0588 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0589 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0590 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0591 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0592 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0593 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0594 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0595 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0596 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0597 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0598 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0599 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0600 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0601 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0602 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0603 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0604 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0605 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0606 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0607 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0608 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0609 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0610 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0611 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0612 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0613 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0614 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0615 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0616 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0617 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0618 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0619 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0620 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0621 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0622 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0623 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0624 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0625 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0626 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0627 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0628 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0629 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0630 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0631 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0632 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0633 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0634 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0635 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0636 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0637 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0638 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0639 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0640 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0641 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0642 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0643 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0644 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0645 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0646 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0647 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0648 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0649 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0650 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0651 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0652 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0653 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0654 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0655 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0656 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0657 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0658 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0659 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0660 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0661 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0662 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0663 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0664 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0665 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0666 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0667 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0668 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0669 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0670 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0671 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0672 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0673 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0674 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0675 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0676 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0677 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0678 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0679 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0680 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0681 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0682 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0683 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0684 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0685 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0686 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0687 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0688 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0689 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0690 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0691 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0692 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0693 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0694 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0695 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0696 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0697 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0698 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0699 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0700 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0701 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0702 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0703 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0704 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0705 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0706 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0707 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0708 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0709 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0710 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0711 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0712 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0713 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0714 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0715 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0716 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0717 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0718 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0719 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0720 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0721 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0722 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0723 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0724 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0725 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0726 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0727 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0728 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0729 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0730 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0731 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0732 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0733 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0734 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0735 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0736 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0737 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0738 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0739 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0740 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0741 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0742 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0743 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0744 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0745 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0746 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0747 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0748 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0749 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0750 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0751 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0752 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0753 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0754 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0755 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0756 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0757 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0758 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0759 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0760 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0761 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0762 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0763 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0764 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0765 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0766 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0767 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0768 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0769 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0770 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0771 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0772 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0773 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0774 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0775 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0776 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0777 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0778 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0779 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0780 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0781 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0782 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0783 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0784 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0785 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0786 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0787 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0788 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0789 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0790 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0791 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0792 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0793 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0794 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0795 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0796 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0797 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0798 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0799 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0800 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0801 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0802 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0803 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0804 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0805 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0806 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0807 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0808 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0809 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0810 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0811 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0812 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0813 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0814 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0815 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0816 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0817 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0818 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0819 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0820 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0821 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0822 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0823 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0824 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0825 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0826 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0827 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0828 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0829 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0830 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0831 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0832 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0833 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0834 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0835 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0836 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0837 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0838 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0839 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0840 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0841 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0842 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0843 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0844 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0845 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0846 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0847 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0848 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0849 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0850 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0851 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0852 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0853 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0854 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0855 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0856 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0857 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0858 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0859 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0860 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0861 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0862 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0863 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0864 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0865 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0866 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0867 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0868 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0869 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0870 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0871 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0872 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0873 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0874 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0875 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0876 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0877 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0878 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0879 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0880 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0881 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0882 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0883 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0884 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0885 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0886 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0887 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0888 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0889 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0890 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0891 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0892 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0893 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0894 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0895 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0896 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0897 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0898 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0899 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0900 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0901 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0902 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0903 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0904 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0905 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0906 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0907 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0908 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0909 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0910 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0911 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0912 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0913 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0914 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0915 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0916 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0917 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0918 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0919 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0920 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0921 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0922 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0923 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0924 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0925 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0926 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0927 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0928 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0929 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0930 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0931 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0932 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0933 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0934 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0935 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0936 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0937 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0938 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0939 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0940 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0941 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0942 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0943 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0944 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0945 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0946 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0947 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0948 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0949 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0950 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0951 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0952 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0953 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0954 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0955 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0956 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0957 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0958 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0959 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0960 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0961 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0962 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0963 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0964 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0965 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0966 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0967 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0968 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0969 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0970 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0971 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0972 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0973 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0974 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0975 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0976 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0977 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0978 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0979 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0980 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0981 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0982 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0983 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0984 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0985 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0986 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0987 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0988 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0989 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0990 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0991 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0992 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0993 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0994 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0995 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0996 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0997 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0998 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_0999 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1000 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1001 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1002 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1003 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1004 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1005 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1006 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1007 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1008 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1009 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1010 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1011 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1012 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1013 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1014 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1015 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1016 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1017 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1018 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1019 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1020 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1021 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1022 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1023 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1024 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1025 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1026 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1027 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1028 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1029 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1030 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1031 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1032 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1033 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1034 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1035 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1036 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1037 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1038 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1039 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1040 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1041 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1042 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1043 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1044 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1045 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1046 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1047 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1048 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1049 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1050 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1051 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1052 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1053 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1054 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1055 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1056 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1057 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1058 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1059 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1060 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1061 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1062 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1063 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1064 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1065 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1066 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1067 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1068 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1069 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1070 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1071 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1072 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1073 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1074 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1075 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1076 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1077 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1078 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1079 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1080 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1081 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1082 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1083 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1084 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1085 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1086 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1087 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1088 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1089 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1090 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1091 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1092 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1093 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1094 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1095 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1096 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1097 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1098 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1099 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1100 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1101 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1102 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1103 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1104 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1105 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1106 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1107 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1108 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1109 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1110 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1111 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1112 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1113 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1114 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1115 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1116 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1117 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1118 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1119 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1120 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1121 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1122 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1123 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1124 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1125 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1126 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1127 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1128 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1129 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1130 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1131 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1132 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1133 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1134 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1135 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1136 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1137 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1138 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1139 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1140 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1141 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1142 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1143 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1144 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1145 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1146 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1147 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1148 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1149 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1150 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1151 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1152 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1153 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1154 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1155 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1156 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1157 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1158 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1159 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1160 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1161 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1162 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1163 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1164 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1165 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1166 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1167 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1168 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1169 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1170 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1171 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1172 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1173 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1174 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1175 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1176 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1177 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1178 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1179 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1180 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1181 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1182 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1183 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1184 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1185 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1186 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1187 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1188 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1189 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1190 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1191 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1192 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1193 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1194 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1195 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1196 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1197 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1198 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1199 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1200 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1201 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1202 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1203 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1204 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1205 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1206 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1207 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1208 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1209 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1210 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1211 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1212 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1213 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1214 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1215 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1216 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1217 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1218 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1219 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1220 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1221 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1222 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1223 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1224 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1225 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1226 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1227 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1228 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1229 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1230 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1231 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1232 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1233 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1234 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1235 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1236 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1237 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1238 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1239 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1240 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1241 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1242 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1243 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1244 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1245 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1246 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1247 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1248 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1249 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1250 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1251 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1252 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1253 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1254 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1255 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1256 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1257 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1258 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1259 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1260 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1261 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1262 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1263 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1264 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1265 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1266 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1267 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1268 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1269 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1270 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1271 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1272 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1273 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1274 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1275 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1276 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1277 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1278 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1279 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1280 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1281 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1282 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1283 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1284 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1285 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1286 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1287 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1288 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1289 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1290 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1291 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1292 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1293 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1294 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1295 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1296 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1297 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1298 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1299 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1300 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1301 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1302 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1303 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1304 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1305 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1306 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1307 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1308 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1309 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1310 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1311 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1312 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1313 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1314 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1315 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1316 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1317 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1318 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1319 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1320 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1321 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1322 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1323 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1324 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1325 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1326 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1327 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1328 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1329 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1330 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1331 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1332 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1333 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1334 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1335 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1336 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1337 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1338 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1339 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1340 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1341 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1342 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1343 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1344 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1345 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1346 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1347 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1348 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1349 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1350 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1351 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1352 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1353 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1354 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1355 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1356 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1357 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1358 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1359 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1360 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1361 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1362 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1363 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1364 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1365 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1366 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1367 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1368 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1369 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1370 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1371 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1372 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1373 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1374 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1375 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1376 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1377 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1378 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1379 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1380 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1381 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1382 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1383 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1384 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1385 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1386 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1387 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1388 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1389 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1390 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1391 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1392 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1393 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1394 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1395 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1396 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1397 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1398 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1399 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1400 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1401 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1402 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1403 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1404 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1405 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1406 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1407 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1408 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1409 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1410 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1411 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1412 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1413 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1414 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1415 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1416 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1417 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1418 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1419 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1420 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1421 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1422 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1423 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1424 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1425 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1426 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1427 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1428 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1429 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1430 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1431 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1432 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1433 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1434 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1435 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1436 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1437 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1438 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1439 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1440 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1441 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1442 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1443 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1444 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1445 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1446 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1447 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1448 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1449 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1450 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1451 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1452 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1453 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1454 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1455 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1456 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1457 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1458 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1459 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1460 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1461 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1462 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1463 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1464 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1465 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1466 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1467 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1468 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1469 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1470 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1471 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1472 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1473 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1474 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1475 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1476 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1477 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1478 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1479 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1480 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1481 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1482 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1483 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1484 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1485 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1486 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1487 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1488 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1489 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1490 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1491 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1492 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1493 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1494 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1495 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1496 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1497 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1498 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1499 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1500 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1501 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1502 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1503 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1504 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1505 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1506 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1507 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1508 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1509 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1510 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1511 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1512 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1513 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1514 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1515 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1516 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1517 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1518 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1519 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1520 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1521 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1522 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1523 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1524 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1525 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1526 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1527 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1528 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1529 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1530 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1531 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1532 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1533 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1534 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1535 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1536 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1537 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1538 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1539 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1540 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1541 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1542 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1543 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1544 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1545 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1546 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1547 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1548 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1549 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1550 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1551 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1552 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1553 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1554 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1555 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1556 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1557 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1558 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1559 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1560 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1561 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1562 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1563 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1564 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1565 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1566 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1567 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1568 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1569 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1570 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1571 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1572 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1573 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1574 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1575 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1576 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1577 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1578 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1579 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1580 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1581 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1582 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1583 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1584 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1585 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1586 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1587 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1588 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1589 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1590 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1591 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1592 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1593 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1594 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1595 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1596 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1597 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1598 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1599 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1600 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1601 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1602 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1603 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1604 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1605 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1606 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1607 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1608 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1609 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1610 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1611 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1612 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1613 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1614 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1615 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1616 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1617 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1618 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1619 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1620 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1621 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1622 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1623 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1624 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1625 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1626 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1627 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1628 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1629 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1630 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1631 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1632 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1633 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1634 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1635 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1636 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1637 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1638 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1639 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1640 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1641 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1642 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1643 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1644 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1645 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1646 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1647 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1648 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1649 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1650 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1651 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1652 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1653 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1654 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1655 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1656 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1657 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1658 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1659 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1660 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1661 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1662 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1663 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1664 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1665 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1666 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1667 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1668 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1669 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1670 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1671 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1672 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1673 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1674 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1675 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1676 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1677 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1678 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1679 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1680 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1681 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1682 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1683 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1684 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1685 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1686 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1687 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1688 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1689 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1690 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1691 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1692 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1693 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1694 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1695 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1696 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1697 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1698 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1699 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1700 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1701 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1702 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1703 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1704 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1705 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1706 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1707 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1708 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1709 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1710 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1711 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1712 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1713 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1714 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1715 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1716 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1717 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1718 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1719 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1720 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1721 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1722 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1723 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1724 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1725 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1726 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1727 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1728 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1729 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1730 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1731 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1732 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1733 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1734 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1735 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1736 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1737 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1738 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1739 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1740 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1741 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1742 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1743 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1744 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1745 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1746 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1747 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1748 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1749 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1750 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1751 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1752 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1753 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1754 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1755 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1756 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1757 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1758 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1759 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1760 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1761 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1762 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1763 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1764 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1765 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1766 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1767 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1768 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1769 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1770 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1771 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1772 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1773 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1774 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1775 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1776 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1777 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1778 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1779 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1780 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1781 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1782 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1783 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1784 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1785 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1786 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1787 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1788 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1789 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1790 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1791 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1792 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1793 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1794 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1795 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1796 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1797 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1798 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1799 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1800 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1801 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1802 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1803 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1804 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1805 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1806 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1807 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1808 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1809 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1810 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1811 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1812 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1813 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1814 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1815 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1816 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1817 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1818 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1819 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1820 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1821 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1822 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1823 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1824 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1825 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1826 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1827 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1828 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1829 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1830 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1831 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1832 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1833 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1834 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1835 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1836 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1837 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1838 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1839 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1840 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1841 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1842 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1843 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1844 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1845 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1846 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1847 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1848 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1849 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1850 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1851 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1852 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1853 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1854 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1855 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1856 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1857 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1858 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1859 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1860 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1861 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1862 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1863 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1864 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1865 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1866 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1867 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1868 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1869 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1870 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1871 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1872 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1873 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1874 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1875 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1876 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1877 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1878 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1879 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1880 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1881 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1882 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1883 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1884 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1885 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1886 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1887 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1888 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1889 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1890 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1891 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1892 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1893 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1894 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1895 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1896 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1897 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1898 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1899 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1900 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1901 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1902 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1903 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1904 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1905 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1906 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1907 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1908 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1909 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1910 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1911 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1912 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1913 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1914 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1915 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1916 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1917 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1918 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1919 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1920 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1921 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1922 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1923 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1924 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1925 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1926 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1927 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1928 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1929 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1930 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1931 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1932 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1933 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1934 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1935 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1936 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1937 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1938 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1939 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1940 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1941 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1942 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1943 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1944 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1945 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1946 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1947 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1948 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1949 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1950 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1951 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1952 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1953 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1954 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1955 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1956 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1957 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1958 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1959 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1960 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1961 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1962 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1963 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1964 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1965 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1966 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1967 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1968 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1969 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1970 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1971 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1972 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1973 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1974 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1975 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1976 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1977 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1978 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1979 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1980 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1981 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1982 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1983 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1984 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1985 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1986 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1987 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1988 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1989 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1990 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1991 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1992 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1993 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1994 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1995 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1996 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1997 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1998 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_1999 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2000 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2001 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2002 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2003 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2004 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2005 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2006 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2007 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2008 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2009 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2010 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2011 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2012 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2013 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2014 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2015 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2016 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2017 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2018 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2019 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2020 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2021 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2022 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2023 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2024 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2025 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2026 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2027 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2028 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2029 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2030 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2031 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2032 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2033 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2034 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2035 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2036 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2037 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2038 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2039 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2040 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2041 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2042 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2043 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2044 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2045 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2046 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2047 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2048 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2049 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2050 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2051 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2052 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2053 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2054 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2055 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2056 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2057 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2058 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2059 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2060 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2061 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2062 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2063 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2064 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2065 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2066 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2067 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2068 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2069 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2070 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2071 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2072 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2073 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2074 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2075 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2076 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2077 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2078 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2079 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2080 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2081 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2082 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2083 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2084 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2085 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2086 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2087 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2088 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2089 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2090 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2091 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2092 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2093 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2094 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2095 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2096 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2097 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2098 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2099 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2100 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2101 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2102 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2103 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2104 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2105 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2106 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2107 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2108 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2109 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2110 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2111 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2112 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2113 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2114 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2115 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2116 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2117 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2118 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2119 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2120 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2121 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2122 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2123 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2124 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2125 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2126 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2127 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2128 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2129 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2130 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2131 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2132 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2133 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2134 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2135 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2136 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2137 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2138 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2139 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2140 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2141 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2142 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2143 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2144 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2145 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2146 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2147 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2148 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2149 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2150 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2151 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2152 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2153 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2154 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2155 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2156 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2157 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2158 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2159 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2160 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2161 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2162 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2163 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2164 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2165 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2166 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2167 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2168 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2169 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2170 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2171 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2172 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2173 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2174 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2175 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2176 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2177 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2178 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2179 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2180 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2181 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2182 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2183 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2184 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2185 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2186 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2187 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2188 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2189 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2190 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2191 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2192 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2193 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2194 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2195 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2196 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2197 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2198 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2199 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2200 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2201 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2202 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2203 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2204 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2205 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2206 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2207 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2208 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2209 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2210 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2211 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2212 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2213 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2214 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2215 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2216 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2217 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2218 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2219 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2220 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2221 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2222 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2223 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2224 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2225 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2226 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2227 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2228 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2229 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2230 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2231 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2232 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2233 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2234 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2235 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2236 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2237 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2238 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2239 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2240 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2241 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2242 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2243 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2244 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2245 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2246 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2247 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2248 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2249 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2250 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2251 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2252 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2253 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2254 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2255 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2256 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2257 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2258 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2259 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2260 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2261 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2262 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2263 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2264 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2265 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2266 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2267 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2268 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2269 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2270 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2271 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2272 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2273 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2274 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2275 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2276 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2277 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2278 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2279 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2280 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2281 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2282 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2283 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2284 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2285 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2286 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2287 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2288 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2289 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2290 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2291 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2292 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2293 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2294 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2295 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2296 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2297 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2298 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2299 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2300 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2301 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2302 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2303 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2304 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2305 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2306 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2307 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2308 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2309 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2310 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2311 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2312 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2313 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2314 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2315 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2316 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2317 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2318 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2319 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2320 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2321 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2322 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2323 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2324 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2325 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2326 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2327 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2328 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2329 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2330 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2331 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2332 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2333 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2334 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2335 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2336 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2337 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2338 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2339 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2340 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2341 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2342 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2343 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2344 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2345 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2346 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2347 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2348 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2349 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2350 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2351 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2352 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2353 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2354 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2355 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2356 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2357 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2358 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2359 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2360 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2361 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2362 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2363 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2364 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2365 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2366 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2367 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2368 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2369 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2370 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2371 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2372 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2373 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2374 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2375 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2376 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2377 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2378 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2379 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2380 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2381 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2382 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2383 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2384 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2385 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2386 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2387 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2388 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2389 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2390 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2391 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2392 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2393 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2394 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2395 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2396 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2397 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2398 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2399 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2400 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2401 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2402 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2403 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2404 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2405 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2406 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2407 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2408 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2409 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2410 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2411 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2412 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2413 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2414 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2415 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2416 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2417 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2418 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2419 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2420 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2421 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2422 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2423 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2424 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2425 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2426 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2427 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2428 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2429 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2430 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2431 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2432 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2433 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2434 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2435 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2436 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2437 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2438 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2439 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2440 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2441 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2442 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2443 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2444 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2445 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2446 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2447 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2448 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2449 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2450 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2451 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2452 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2453 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2454 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2455 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2456 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2457 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2458 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2459 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2460 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2461 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2462 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2463 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2464 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2465 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2466 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2467 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2468 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2469 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2470 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2471 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2472 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2473 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2474 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2475 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2476 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2477 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2478 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2479 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2480 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2481 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2482 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2483 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2484 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2485 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2486 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2487 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2488 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2489 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2490 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2491 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2492 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2493 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2494 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2495 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2496 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2497 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2498 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2499 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2500 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2501 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2502 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2503 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2504 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2505 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2506 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2507 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2508 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2509 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2510 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2511 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2512 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2513 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2514 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2515 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2516 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2517 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2518 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2519 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2520 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2521 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2522 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2523 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2524 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2525 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2526 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2527 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2528 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2529 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2530 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2531 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2532 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2533 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2534 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2535 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2536 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2537 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2538 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2539 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2540 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2541 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2542 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2543 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2544 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2545 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2546 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2547 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2548 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2549 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2550 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2551 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2552 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2553 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2554 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2555 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2556 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2557 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2558 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2559 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2560 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2561 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2562 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2563 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2564 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2565 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2566 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2567 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2568 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2569 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2570 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2571 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2572 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2573 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2574 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2575 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2576 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2577 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2578 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2579 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2580 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2581 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2582 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2583 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2584 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2585 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2586 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2587 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2588 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2589 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2590 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2591 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2592 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2593 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2594 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2595 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2596 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2597 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2598 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2599 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2600 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2601 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2602 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2603 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2604 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2605 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2606 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2607 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2608 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2609 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2610 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2611 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2612 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2613 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2614 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2615 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2616 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2617 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2618 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2619 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2620 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2621 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2622 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2623 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2624 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2625 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2626 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2627 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2628 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2629 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2630 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2631 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2632 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2633 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2634 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2635 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2636 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2637 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2638 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2639 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2640 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2641 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2642 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2643 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2644 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2645 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2646 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2647 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2648 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2649 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2650 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2651 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2652 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2653 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2654 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2655 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2656 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2657 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2658 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2659 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2660 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2661 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2662 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2663 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2664 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2665 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2666 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2667 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2668 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2669 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2670 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2671 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2672 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2673 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2674 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2675 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2676 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2677 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2678 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2679 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2680 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2681 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2682 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2683 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2684 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2685 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2686 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2687 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2688 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2689 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2690 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2691 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2692 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2693 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2694 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2695 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2696 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2697 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2698 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2699 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2700 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2701 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2702 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2703 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2704 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2705 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2706 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2707 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2708 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2709 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2710 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2711 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2712 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2713 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2714 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2715 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2716 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2717 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2718 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2719 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2720 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2721 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2722 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2723 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2724 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2725 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2726 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2727 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2728 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2729 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2730 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2731 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2732 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2733 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2734 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2735 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2736 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2737 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2738 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2739 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2740 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2741 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2742 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2743 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2744 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2745 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2746 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2747 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2748 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2749 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2750 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2751 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2752 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2753 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2754 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2755 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2756 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2757 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2758 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2759 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2760 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2761 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2762 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2763 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2764 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2765 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2766 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2767 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2768 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2769 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2770 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2771 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2772 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2773 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2774 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2775 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2776 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2777 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2778 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2779 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2780 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2781 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2782 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2783 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2784 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2785 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2786 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2787 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2788 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2789 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2790 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2791 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2792 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2793 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2794 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2795 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2796 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2797 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2798 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2799 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2800 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2801 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2802 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2803 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2804 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2805 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2806 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2807 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2808 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2809 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2810 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2811 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2812 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2813 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2814 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2815 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2816 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2817 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2818 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2819 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2820 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2821 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2822 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2823 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2824 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2825 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2826 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2827 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2828 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2829 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2830 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2831 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2832 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2833 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2834 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2835 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2836 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2837 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2838 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2839 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2840 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2841 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2842 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2843 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2844 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2845 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2846 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2847 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2848 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2849 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2850 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2851 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2852 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2853 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2854 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2855 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2856 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2857 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2858 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2859 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2860 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2861 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2862 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2863 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2864 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2865 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2866 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2867 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2868 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2869 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2870 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2871 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2872 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2873 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2874 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2875 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2876 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2877 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2878 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2879 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2880 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2881 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2882 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2883 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2884 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2885 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2886 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2887 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2888 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2889 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2890 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2891 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2892 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2893 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2894 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2895 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2896 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2897 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2898 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2899 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2900 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2901 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2902 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2903 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2904 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2905 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2906 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2907 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2908 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2909 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2910 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2911 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2912 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2913 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2914 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2915 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2916 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2917 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2918 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2919 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2920 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2921 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2922 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2923 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2924 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2925 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2926 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2927 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2928 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2929 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2930 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2931 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2932 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2933 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2934 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2935 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2936 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2937 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2938 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2939 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2940 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2941 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2942 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2943 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2944 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2945 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2946 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2947 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2948 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2949 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2950 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2951 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2952 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2953 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2954 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2955 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2956 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2957 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2958 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2959 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2960 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2961 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2962 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2963 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2964 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2965 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2966 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2967 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2968 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2969 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2970 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2971 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2972 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2973 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2974 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2975 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2976 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2977 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2978 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2979 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2980 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2981 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2982 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2983 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2984 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2985 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2986 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2987 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2988 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2989 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2990 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2991 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2992 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2993 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2994 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2995 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2996 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2997 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2998 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_2999 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3000 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3001 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3002 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3003 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3004 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3005 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3006 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3007 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3008 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3009 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3010 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3011 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3012 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3013 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3014 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3015 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3016 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3017 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3018 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3019 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3020 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3021 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3022 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3023 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3024 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3025 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3026 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3027 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3028 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3029 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3030 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3031 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3032 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3033 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3034 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3035 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3036 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3037 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3038 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3039 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3040 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3041 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3042 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3043 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3044 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3045 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3046 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3047 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3048 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3049 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3050 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3051 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3052 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3053 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3054 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3055 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3056 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3057 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3058 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3059 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3060 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3061 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3062 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3063 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3064 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3065 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3066 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3067 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3068 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3069 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3070 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3071 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3072 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3073 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3074 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3075 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3076 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3077 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3078 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3079 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3080 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3081 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3082 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3083 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3084 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3085 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3086 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3087 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3088 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3089 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3090 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3091 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3092 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3093 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3094 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3095 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3096 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3097 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3098 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3099 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3100 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3101 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3102 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3103 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3104 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3105 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3106 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3107 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3108 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3109 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3110 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3111 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3112 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3113 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3114 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3115 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3116 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3117 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3118 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3119 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3120 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3121 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3122 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3123 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3124 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3125 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3126 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3127 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3128 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3129 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3130 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3131 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3132 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3133 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3134 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3135 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3136 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3137 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3138 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3139 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3140 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3141 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3142 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3143 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3144 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3145 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3146 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3147 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3148 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3149 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3150 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3151 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3152 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3153 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3154 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3155 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3156 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3157 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3158 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3159 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3160 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3161 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3162 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3163 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3164 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3165 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3166 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3167 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3168 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3169 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3170 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3171 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3172 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3173 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3174 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3175 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3176 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3177 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3178 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3179 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3180 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3181 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3182 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3183 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3184 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3185 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3186 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3187 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3188 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3189 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3190 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3191 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3192 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3193 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3194 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3195 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3196 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3197 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3198 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3199 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3200 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3201 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3202 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3203 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3204 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3205 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3206 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3207 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3208 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3209 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3210 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3211 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3212 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3213 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3214 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3215 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3216 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3217 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3218 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3219 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3220 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3221 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3222 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3223 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3224 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3225 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3226 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3227 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3228 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3229 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3230 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3231 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3232 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3233 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3234 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3235 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3236 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3237 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3238 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3239 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3240 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3241 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3242 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3243 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3244 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3245 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3246 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3247 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3248 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3249 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3250 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3251 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3252 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3253 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3254 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3255 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3256 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3257 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3258 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3259 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3260 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3261 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3262 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3263 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3264 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3265 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3266 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3267 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3268 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3269 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3270 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3271 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3272 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3273 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3274 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3275 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3276 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3277 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3278 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3279 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3280 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3281 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3282 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3283 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3284 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3285 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3286 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3287 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3288 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3289 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3290 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3291 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3292 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3293 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3294 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3295 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3296 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3297 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3298 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3299 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3300 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3301 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3302 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3303 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3304 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3305 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3306 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3307 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3308 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3309 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3310 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3311 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3312 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3313 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3314 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3315 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3316 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3317 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3318 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3319 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3320 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3321 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3322 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3323 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3324 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3325 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3326 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3327 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3328 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3329 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3330 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3331 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3332 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3333 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3334 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3335 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3336 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3337 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3338 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3339 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3340 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3341 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3342 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3343 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3344 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3345 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3346 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3347 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3348 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3349 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3350 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3351 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3352 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3353 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3354 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3355 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3356 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3357 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3358 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3359 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3360 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3361 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3362 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3363 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3364 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3365 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3366 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3367 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3368 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3369 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3370 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3371 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3372 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3373 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3374 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3375 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3376 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3377 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3378 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3379 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3380 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3381 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3382 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3383 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3384 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3385 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3386 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3387 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3388 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3389 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3390 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3391 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3392 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3393 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3394 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3395 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3396 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3397 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3398 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3399 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3400 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3401 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3402 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3403 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3404 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3405 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3406 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3407 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3408 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3409 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3410 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3411 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3412 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3413 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3414 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3415 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3416 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3417 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3418 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3419 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3420 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3421 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3422 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3423 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3424 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3425 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3426 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3427 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3428 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3429 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3430 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3431 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3432 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3433 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3434 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3435 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3436 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3437 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3438 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3439 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3440 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3441 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3442 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3443 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3444 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3445 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3446 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3447 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3448 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3449 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3450 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3451 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3452 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3453 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3454 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3455 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3456 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3457 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3458 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3459 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3460 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3461 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3462 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3463 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3464 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3465 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3466 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3467 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3468 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3469 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3470 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3471 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3472 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3473 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3474 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3475 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3476 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3477 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3478 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3479 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3480 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3481 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3482 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3483 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3484 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3485 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3486 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3487 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3488 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3489 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3490 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3491 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3492 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3493 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3494 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3495 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3496 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3497 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3498 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3499 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3500 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3501 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3502 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3503 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3504 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3505 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3506 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3507 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3508 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3509 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3510 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3511 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3512 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3513 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3514 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3515 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3516 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3517 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3518 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3519 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3520 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3521 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3522 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3523 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3524 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3525 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3526 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3527 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3528 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3529 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3530 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3531 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3532 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3533 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3534 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3535 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3536 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3537 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3538 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3539 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3540 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3541 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3542 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3543 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3544 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3545 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3546 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3547 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3548 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3549 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3550 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3551 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3552 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3553 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3554 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3555 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3556 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3557 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3558 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3559 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3560 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3561 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3562 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3563 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3564 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3565 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3566 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3567 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3568 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3569 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3570 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3571 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3572 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3573 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3574 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3575 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3576 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3577 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3578 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3579 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3580 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3581 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3582 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3583 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3584 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3585 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3586 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3587 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3588 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3589 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3590 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3591 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3592 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3593 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3594 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3595 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3596 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3597 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3598 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3599 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3600 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3601 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3602 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3603 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3604 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3605 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3606 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3607 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3608 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3609 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3610 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3611 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3612 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3613 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3614 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3615 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3616 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3617 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3618 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3619 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3620 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3621 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3622 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3623 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3624 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3625 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3626 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3627 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3628 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3629 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3630 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3631 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3632 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3633 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3634 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3635 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3636 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3637 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3638 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3639 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3640 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3641 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3642 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3643 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3644 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3645 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3646 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3647 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3648 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3649 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3650 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3651 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3652 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3653 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3654 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3655 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3656 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3657 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3658 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3659 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3660 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3661 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3662 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3663 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3664 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3665 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3666 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3667 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3668 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3669 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3670 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3671 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3672 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3673 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3674 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3675 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3676 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3677 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3678 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3679 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3680 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3681 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3682 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3683 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3684 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3685 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3686 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3687 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3688 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3689 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3690 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3691 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3692 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3693 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3694 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3695 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3696 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3697 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3698 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3699 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3700 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3701 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3702 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3703 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3704 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3705 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3706 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3707 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3708 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3709 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3710 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3711 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3712 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3713 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3714 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3715 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3716 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3717 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3718 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3719 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3720 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3721 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3722 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3723 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3724 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3725 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3726 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3727 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3728 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3729 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3730 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3731 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3732 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3733 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3734 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3735 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3736 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3737 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3738 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3739 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3740 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3741 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3742 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3743 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3744 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3745 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3746 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3747 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3748 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3749 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3750 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3751 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3752 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3753 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3754 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3755 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3756 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3757 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3758 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3759 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3760 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3761 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3762 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3763 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3764 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3765 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3766 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3767 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3768 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3769 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3770 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3771 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3772 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3773 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3774 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3775 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3776 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3777 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3778 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3779 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3780 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3781 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3782 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3783 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3784 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3785 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3786 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3787 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3788 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3789 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3790 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3791 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3792 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3793 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3794 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3795 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3796 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3797 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3798 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3799 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3800 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3801 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3802 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3803 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3804 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3805 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3806 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3807 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3808 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3809 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3810 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3811 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3812 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3813 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3814 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3815 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3816 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3817 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3818 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3819 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3820 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3821 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3822 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3823 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3824 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3825 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3826 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3827 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3828 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3829 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3830 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3831 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3832 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3833 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3834 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3835 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3836 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3837 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3838 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3839 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3840 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3841 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3842 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3843 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3844 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3845 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3846 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3847 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3848 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3849 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3850 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3851 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3852 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3853 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3854 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3855 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3856 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3857 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3858 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3859 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3860 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3861 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3862 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3863 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3864 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3865 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3866 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3867 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3868 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3869 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3870 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3871 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3872 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3873 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3874 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3875 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3876 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3877 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3878 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3879 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3880 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3881 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3882 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3883 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3884 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3885 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3886 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3887 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3888 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3889 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3890 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3891 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3892 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3893 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3894 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3895 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3896 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3897 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3898 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3899 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3900 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3901 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3902 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3903 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3904 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3905 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3906 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3907 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3908 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3909 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3910 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3911 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3912 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3913 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3914 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3915 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3916 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3917 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3918 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3919 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3920 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3921 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3922 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3923 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3924 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3925 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3926 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3927 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3928 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3929 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3930 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3931 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3932 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3933 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3934 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3935 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3936 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3937 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3938 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3939 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3940 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3941 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3942 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3943 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3944 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3945 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3946 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3947 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3948 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3949 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3950 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3951 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3952 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3953 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3954 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3955 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3956 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3957 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3958 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3959 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3960 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3961 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3962 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3963 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3964 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3965 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3966 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3967 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3968 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3969 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3970 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3971 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3972 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3973 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3974 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3975 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3976 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3977 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3978 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3979 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3980 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3981 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3982 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3983 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3984 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3985 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3986 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3987 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3988 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3989 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3990 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3991 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3992 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3993 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3994 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3995 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3996 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3997 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3998 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_3999 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4000 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4001 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4002 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4003 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4004 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4005 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4006 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4007 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4008 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4009 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4010 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4011 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4012 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4013 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4014 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4015 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4016 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4017 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4018 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4019 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4020 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4021 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4022 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4023 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4024 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4025 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4026 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4027 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4028 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4029 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4030 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4031 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4032 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4033 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4034 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4035 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4036 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4037 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4038 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4039 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4040 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4041 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4042 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4043 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4044 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4045 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4046 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4047 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4048 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4049 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4050 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4051 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4052 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4053 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4054 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4055 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4056 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4057 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4058 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4059 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4060 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4061 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4062 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4063 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4064 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4065 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4066 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4067 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4068 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4069 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4070 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4071 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4072 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4073 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4074 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4075 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4076 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4077 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4078 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4079 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4080 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4081 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4082 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4083 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4084 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4085 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4086 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4087 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4088 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4089 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4090 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4091 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4092 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4093 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4094 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4095 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4096 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4097 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4098 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4099 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4100 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4101 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4102 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4103 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4104 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4105 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4106 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4107 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4108 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4109 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4110 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4111 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4112 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4113 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4114 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4115 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4116 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4117 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4118 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4119 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4120 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4121 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4122 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4123 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4124 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4125 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4126 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4127 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4128 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4129 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4130 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4131 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4132 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4133 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4134 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4135 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4136 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4137 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4138 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4139 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4140 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4141 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4142 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4143 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4144 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4145 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4146 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4147 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4148 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4149 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4150 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4151 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4152 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4153 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4154 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4155 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4156 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4157 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4158 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4159 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4160 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4161 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4162 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4163 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4164 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4165 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4166 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4167 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4168 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4169 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4170 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4171 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4172 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4173 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4174 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4175 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4176 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4177 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4178 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4179 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4180 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4181 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4182 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4183 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4184 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4185 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4186 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4187 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4188 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4189 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4190 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4191 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4192 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4193 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4194 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4195 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4196 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4197 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4198 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4199 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4200 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4201 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4202 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4203 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4204 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4205 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4206 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4207 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4208 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4209 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4210 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4211 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4212 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4213 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4214 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4215 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4216 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4217 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4218 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4219 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4220 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4221 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4222 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4223 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4224 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4225 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4226 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4227 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4228 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4229 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4230 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4231 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4232 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4233 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4234 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4235 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4236 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4237 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4238 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4239 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4240 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4241 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4242 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4243 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4244 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4245 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4246 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4247 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4248 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4249 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4250 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4251 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4252 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4253 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4254 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4255 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4256 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4257 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4258 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4259 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4260 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4261 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4262 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4263 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4264 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4265 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4266 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4267 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4268 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4269 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4270 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4271 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4272 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4273 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4274 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4275 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4276 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4277 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4278 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4279 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4280 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4281 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4282 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4283 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4284 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4285 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4286 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4287 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4288 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4289 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4290 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4291 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4292 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4293 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4294 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4295 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4296 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4297 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4298 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4299 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4300 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4301 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4302 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4303 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4304 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4305 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4306 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4307 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4308 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4309 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4310 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4311 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4312 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4313 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4314 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4315 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4316 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4317 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4318 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4319 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4320 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4321 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4322 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4323 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4324 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4325 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4326 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4327 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4328 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4329 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4330 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4331 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4332 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4333 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4334 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4335 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4336 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4337 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4338 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4339 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4340 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4341 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4342 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4343 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4344 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4345 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4346 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4347 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4348 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4349 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4350 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4351 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4352 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4353 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4354 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4355 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4356 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4357 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4358 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4359 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4360 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4361 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4362 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4363 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4364 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4365 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4366 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4367 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4368 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4369 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4370 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4371 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4372 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4373 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4374 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4375 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4376 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4377 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4378 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4379 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4380 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4381 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4382 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4383 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4384 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4385 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4386 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4387 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4388 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4389 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4390 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4391 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4392 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4393 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4394 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4395 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4396 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4397 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4398 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4399 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4400 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4401 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4402 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4403 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4404 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4405 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4406 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4407 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4408 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4409 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4410 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4411 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4412 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4413 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4414 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4415 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4416 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4417 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4418 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4419 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4420 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4421 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4422 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4423 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4424 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4425 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4426 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4427 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4428 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4429 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4430 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4431 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4432 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4433 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4434 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4435 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4436 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4437 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4438 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4439 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4440 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4441 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4442 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4443 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4444 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4445 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4446 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4447 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4448 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4449 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4450 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4451 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4452 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4453 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4454 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4455 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4456 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4457 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4458 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4459 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4460 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4461 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4462 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4463 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4464 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4465 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4466 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4467 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4468 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4469 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4470 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4471 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4472 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4473 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4474 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4475 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4476 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4477 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4478 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4479 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4480 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4481 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4482 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4483 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4484 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4485 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4486 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4487 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4488 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4489 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4490 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4491 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4492 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4493 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4494 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4495 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4496 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4497 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4498 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4499 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4500 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4501 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4502 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4503 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4504 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4505 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4506 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4507 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4508 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4509 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4510 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4511 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4512 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4513 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4514 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4515 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4516 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4517 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4518 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4519 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4520 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4521 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4522 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4523 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4524 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4525 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4526 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4527 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4528 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4529 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4530 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4531 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4532 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4533 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4534 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4535 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4536 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4537 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4538 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4539 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4540 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4541 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4542 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4543 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4544 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4545 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4546 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4547 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4548 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4549 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4550 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4551 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4552 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4553 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4554 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4555 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4556 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4557 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4558 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4559 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4560 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4561 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4562 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4563 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4564 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4565 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4566 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4567 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4568 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4569 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4570 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4571 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4572 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4573 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4574 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4575 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4576 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4577 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4578 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4579 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4580 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4581 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4582 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4583 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4584 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4585 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4586 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4587 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4588 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4589 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4590 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4591 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4592 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4593 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4594 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4595 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4596 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4597 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4598 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4599 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4600 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4601 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4602 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4603 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4604 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4605 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4606 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4607 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4608 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4609 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4610 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4611 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4612 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4613 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4614 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4615 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4616 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4617 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4618 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4619 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4620 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4621 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4622 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4623 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4624 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4625 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4626 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4627 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4628 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4629 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4630 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4631 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4632 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4633 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4634 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4635 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4636 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4637 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4638 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4639 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4640 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4641 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4642 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4643 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4644 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4645 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4646 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4647 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4648 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4649 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4650 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4651 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4652 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4653 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4654 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4655 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4656 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4657 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4658 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4659 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4660 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4661 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4662 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4663 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4664 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4665 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4666 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4667 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4668 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4669 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4670 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4671 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4672 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4673 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4674 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4675 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4676 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4677 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4678 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4679 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4680 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4681 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4682 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4683 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4684 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4685 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4686 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4687 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4688 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4689 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4690 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4691 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4692 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4693 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4694 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4695 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4696 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4697 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4698 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4699 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4700 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4701 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4702 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4703 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4704 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4705 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4706 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4707 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4708 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4709 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4710 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4711 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4712 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4713 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4714 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4715 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4716 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4717 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4718 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4719 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4720 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4721 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4722 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4723 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4724 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4725 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4726 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4727 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4728 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4729 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4730 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4731 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4732 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4733 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4734 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4735 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4736 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4737 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4738 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4739 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4740 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4741 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4742 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4743 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4744 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4745 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4746 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4747 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4748 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4749 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4750 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4751 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4752 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4753 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4754 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4755 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4756 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4757 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4758 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4759 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4760 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4761 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4762 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4763 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4764 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4765 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4766 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4767 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4768 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4769 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4770 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4771 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4772 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4773 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4774 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4775 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4776 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4777 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4778 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4779 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4780 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4781 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4782 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4783 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4784 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4785 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4786 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4787 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4788 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4789 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4790 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4791 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4792 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4793 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4794 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4795 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4796 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4797 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4798 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4799 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4800 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4801 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4802 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4803 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4804 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4805 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4806 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4807 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4808 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4809 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4810 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4811 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4812 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4813 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4814 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4815 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4816 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4817 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4818 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4819 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4820 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4821 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4822 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4823 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4824 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4825 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4826 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4827 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4828 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4829 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4830 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4831 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4832 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4833 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4834 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4835 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4836 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4837 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4838 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4839 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4840 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4841 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4842 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4843 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4844 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4845 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4846 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4847 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4848 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4849 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4850 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4851 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4852 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4853 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4854 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4855 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4856 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4857 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4858 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4859 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4860 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4861 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4862 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4863 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4864 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4865 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4866 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4867 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4868 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4869 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4870 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4871 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4872 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4873 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4874 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4875 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4876 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4877 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4878 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4879 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4880 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4881 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4882 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4883 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4884 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4885 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4886 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4887 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4888 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4889 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4890 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4891 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4892 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4893 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4894 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4895 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4896 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4897 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4898 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4899 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4900 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4901 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4902 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4903 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4904 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4905 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4906 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4907 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4908 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4909 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4910 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4911 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4912 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4913 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4914 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4915 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4916 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4917 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4918 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4919 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4920 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4921 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4922 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4923 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4924 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4925 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4926 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4927 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4928 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4929 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4930 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4931 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4932 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4933 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4934 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4935 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4936 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4937 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4938 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4939 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4940 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4941 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4942 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4943 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4944 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4945 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4946 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4947 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4948 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4949 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4950 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4951 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4952 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4953 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4954 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4955 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4956 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4957 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4958 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4959 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4960 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4961 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4962 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4963 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4964 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4965 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4966 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4967 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4968 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4969 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4970 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4971 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4972 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4973 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4974 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4975 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4976 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4977 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4978 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4979 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4980 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4981 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4982 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4983 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4984 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4985 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4986 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4987 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4988 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4989 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4990 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4991 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4992 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4993 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4994 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4995 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4996 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4997 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4998 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_4999 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_5000 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_5001 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_5002 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_5003 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_5004 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_5005 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
<!-- TELEMETRY_NODE_5006 :: SECTOR=BR_GLOBAL :: LATENCY=11ms :: SYNAPSES=10^10.18 :: HASH=0x9F4A7C2E11B0D83A :: STATUS=NOMINAL_SYNC_OK -->
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX

</body>
</html>
