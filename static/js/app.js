/* ═══════════════════════════════════════════════════════
   NOVA — chat logic, voice, state sync with the 3D orb
   ═══════════════════════════════════════════════════════ */
const $ = (id) => document.getElementById(id);
const messagesEl = $("messages");
const inputEl = $("chat-input");
const form = $("chat-form");
const statusText = $("status-text");

let sessionId = localStorage.getItem("nova_session") || null;
let busy = false;
let voiceOn = false;
let listening = false;
let recognition = null;

const STATE_TEXT = {
  idle: "online — ask me anything",
  listening: "listening…",
  thinking: "thinking…",
  speaking: "speaking…",
};

function setState(state) {
  statusText.textContent = STATE_TEXT[state] || STATE_TEXT.idle;
  window.dispatchEvent(new CustomEvent("nova:state", { detail: { state } }));
}

/* ── messages ──────────────────────────────────────────── */
function addMsg(role, html) {
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  div.innerHTML = html;
  messagesEl.appendChild(div);
  messagesEl.scrollTo({ top: messagesEl.scrollHeight, behavior: "smooth" });
  return div;
}

function showTyping() {
  const div = document.createElement("div");
  div.className = "msg nova typing";
  div.innerHTML = "<span></span><span></span><span></span>";
  messagesEl.appendChild(div);
  messagesEl.scrollTo({ top: messagesEl.scrollHeight, behavior: "smooth" });
  return div;
}

/* tiny markdown: **bold**, `code`, newlines */
function md(text) {
  return text
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\n/g, "<br>");
}

/* ── chat ──────────────────────────────────────────────── */
async function send(text) {
  const message = (text ?? inputEl.value).trim();
  if (!message || busy) return;
  inputEl.value = "";
  addMsg("user", md(message));
  setState("thinking");
  busy = true;

  const typing = showTyping();
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    sessionId = data.session_id;
    localStorage.setItem("nova_session", sessionId);
    typing.remove();
    addMsg("nova", md(data.reply));
    if (voiceOn) speak(data.reply);
    else setState("idle");
  } catch (err) {
    typing.remove();
    addMsg("nova", md("⚠️ Lost contact with the server. Is `main.py` running on port 8000?"));
    setState("idle");
  }
  busy = false;
  inputEl.focus();
}

form.addEventListener("submit", (e) => { e.preventDefault(); send(); });

/* quick prompts */
document.querySelectorAll("#quick-prompts button").forEach((btn) =>
  btn.addEventListener("click", () => send(btn.dataset.prompt))
);

/* new chat */
$("new-chat-btn").addEventListener("click", async () => {
  try {
    const res = await fetch("/api/new_chat", { method: "POST" });
    sessionId = (await res.json()).session_id;
    localStorage.setItem("nova_session", sessionId);
  } catch { sessionId = null; localStorage.removeItem("nova_session"); }
  messagesEl.innerHTML = "";
  addMsg("nova", md("Fresh slate. What shall we explore? ✨"));
  setState("idle");
});

/* ── voice ─────────────────────────────────────────────── */
function speak(text) {
  window.speechSynthesis.cancel();
  const clean = text.replace(/[*`#>]/g, "").replace(/https?:\/\/\S+/g, "a link");
  const utter = new SpeechSynthesisUtterance(clean);
  utter.rate = 1.02; utter.pitch = 1.05;
  utter.onstart = () => setState("speaking");
  utter.onend = () => { if (!listening) setState("idle"); };
  window.speechSynthesis.speak(utter);
}

function setupRecognition() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return null;
  const rec = new SR();
  rec.lang = "en-US";
  rec.interimResults = false;
  rec.onresult = (e) => {
    inputEl.value = e.results[0][0].transcript;
    send();
  };
  rec.onend = () => {
    listening = false;
    $("mic-btn").classList.remove("recording");
    $("voice-btn").classList.remove("listening");
    if (!busy) setState("idle");
  };
  rec.onerror = () => rec.onend();
  return rec;
}
recognition = setupRecognition();

$("mic-btn").addEventListener("click", () => {
  if (!recognition) { addMsg("nova", md("🎤 This browser doesn't support speech recognition.")); return; }
  if (listening) { recognition.stop(); return; }
  listening = true;
  $("mic-btn").classList.add("recording");
  setState("listening");
  recognition.start();
});

$("voice-btn").addEventListener("click", () => {
  voiceOn = !voiceOn;
  $("voice-btn").classList.toggle("listening", voiceOn);
  if (!voiceOn) window.speechSynthesis.cancel();
});

/* ── boot ──────────────────────────────────────────────── */
window.addEventListener("nova:ready", () => {
  $("loader").classList.add("hidden");
  setTimeout(() => addMsg("nova", md("Hey! I'm **NOVA** — your 3D personal assistant. ✨\nDrag the orb to orbit it, click it to poke it, or just talk to me.")), 600);
});
/* failsafe if the module load is slow */
setTimeout(() => $("loader").classList.add("hidden"), 5000);
