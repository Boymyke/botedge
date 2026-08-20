const statusDiv = document.getElementById("status");
const authSection = document.getElementById("auth-section");
const appSection = document.getElementById("app-section");
const sessionEndSection = document.getElementById("session-end-section");
const restartBtn = document.getElementById("restartBtn");
const disconnectBtn = document.getElementById("disconnectBtn");
const textInput = document.getElementById("textInput");
const sendBtn = document.getElementById("sendBtn");
const connectBtn = document.getElementById("connectBtn");
const chatLog = document.getElementById("chat-log");

const canvas = document.getElementById("waveform-canvas");
const canvasCtx = canvas.getContext("2d");

let currentGeminiMessageDiv = null;
let currentUserMessageDiv = null;

const mediaHandler = new MediaHandler();
const geminiClient = new GeminiClient({
  onOpen: async () => {
    statusDiv.textContent = "Connected";
    statusDiv.className = "status connected";
    authSection.classList.add("hidden");
    appSection.classList.remove("hidden");
    
    resizeCanvas();
    
    try {
      await mediaHandler.startAudio((data) => {
        if (geminiClient.isConnected()) {
          geminiClient.send(data);
        }
      });
    } catch (e) {
      console.error("Mic start error:", e);
    }
    
    geminiClient.sendText("Hello!");
  },
  onMessage: (event) => {
    if (typeof event.data === "string") {
      try {
        const msg = JSON.parse(event.data);
        handleJsonMessage(msg);
      } catch (e) {
        console.error("Parse error:", e);
      }
    } else {
      mediaHandler.playAudio(event.data);
    }
  },
  onClose: (e) => {
    statusDiv.textContent = "Disconnected";
    statusDiv.className = "status disconnected";
    showSessionEnd();
  },
  onError: (e) => {
    statusDiv.textContent = "Error";
    statusDiv.className = "status error";
  },
});

function handleJsonMessage(msg) {
  if (msg.type === "interrupted") {
    mediaHandler.stopAudioPlayback();
    currentGeminiMessageDiv = null;
    currentUserMessageDiv = null;
  } else if (msg.type === "turn_complete") {
    currentGeminiMessageDiv = null;
    currentUserMessageDiv = null;
  } else if (msg.type === "user") {
    if (currentUserMessageDiv) {
      currentUserMessageDiv.textContent += msg.text;
      chatLog.scrollTop = chatLog.scrollHeight;
    } else {
      currentUserMessageDiv = appendMessage("user", msg.text);
    }
  } else if (msg.type === "gemini") {
    if (currentGeminiMessageDiv) {
      currentGeminiMessageDiv.textContent += msg.text;
      chatLog.scrollTop = chatLog.scrollHeight;
    } else {
      currentGeminiMessageDiv = appendMessage("gemini", msg.text);
    }
  }
}

function appendMessage(type, text) {
  const msgDiv = document.createElement("div");
  msgDiv.className = `message ${type}`;
  msgDiv.textContent = text;
  chatLog.appendChild(msgDiv);
  chatLog.scrollTop = chatLog.scrollHeight;
  return msgDiv;
}

connectBtn.onclick = async () => {
  statusDiv.textContent = "Connecting...";
  connectBtn.disabled = true;
  connectBtn.innerHTML = '<span class="btn-loader"></span>Connecting...';

  try {
    await mediaHandler.initializeAudio();
    geminiClient.connect();
  } catch (error) {
    statusDiv.textContent = "Failed";
    statusDiv.className = "status error";
    connectBtn.disabled = false;
    connectBtn.innerHTML = "Start Conversation";
  }
};

disconnectBtn.onclick = () => {
  geminiClient.disconnect();
};

sendBtn.onclick = sendText;
textInput.onkeypress = (e) => {
  if (e.key === "Enter") sendText();
};

function sendText() {
  const text = textInput.value;
  if (text && geminiClient.isConnected()) {
    geminiClient.sendText(text);
    appendMessage("user", text);
    textInput.value = "";
  }
}

function resetUI() {
  authSection.classList.remove("hidden");
  appSection.classList.add("hidden");
  sessionEndSection.classList.add("hidden");

  mediaHandler.stopAudio();
  mediaHandler.stopAudioPlayback();
  chatLog.innerHTML = "";
  connectBtn.disabled = false;
  connectBtn.innerHTML = "Start Conversation";
}

function showSessionEnd() {
  appSection.classList.add("hidden");
  sessionEndSection.classList.remove("hidden");
  mediaHandler.stopAudio();
  mediaHandler.stopAudioPlayback();
}

restartBtn.onclick = () => {
  resetUI();
};

function resizeCanvas() {
  if (canvas && canvas.parentElement) {
    canvas.width = canvas.parentElement.clientWidth;
    canvas.height = canvas.parentElement.clientHeight;
  }
}

window.addEventListener("resize", resizeCanvas);
resizeCanvas();

function drawWaveform() {
  requestAnimationFrame(drawWaveform);
  if (!canvas) return;

  const width = canvas.width;
  const height = canvas.height;

  canvasCtx.fillStyle = "#09090b";
  canvasCtx.fillRect(0, 0, width, height);

  let dataArray = null;
  let bufferLength = 0;

  const isActive = mediaHandler.analyser && (mediaHandler.isRecording || mediaHandler.scheduledSources.length > 0);

  if (isActive) {
    bufferLength = mediaHandler.analyser.frequencyBinCount;
    dataArray = new Uint8Array(bufferLength);
    mediaHandler.analyser.getByteTimeDomainData(dataArray);
  }

  canvasCtx.lineWidth = 2;
  canvasCtx.strokeStyle = "#fafafa";
  canvasCtx.beginPath();

  if (!isActive || !dataArray) {
    canvasCtx.moveTo(0, height / 2);
    canvasCtx.lineTo(width, height / 2);
  } else {
    const sliceWidth = width / bufferLength;
    let x = 0;

    for (let i = 0; i < bufferLength; i++) {
      const v = dataArray[i] / 128.0;
      const y = (v * height) / 2;

      if (i === 0) {
        canvasCtx.moveTo(x, y);
      } else {
        canvasCtx.lineTo(x, y);
      }

      x += sliceWidth;
    }
  }

  canvasCtx.stroke();
}

drawWaveform();
