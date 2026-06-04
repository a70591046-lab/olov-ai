const chatEl = document.getElementById("chat");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send");
const newChatBtn = document.getElementById("newChat");
const welcomeEl = document.getElementById("welcome");

let messages = []; // {role, content}
let streaming = false;

function escapeHtml(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

// Minimal markdown: code fences, inline code, bold, line breaks.
function renderMarkdown(text) {
  let html = escapeHtml(text);
  html = html.replace(/```(\w+)?\n?([\s\S]*?)```/g, (_m, _lang, code) => {
    return `<pre><code>${code.replace(/\n$/, "")}</code></pre>`;
  });
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
  html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  return html;
}

function removeWelcome() {
  if (welcomeEl && welcomeEl.parentNode) welcomeEl.parentNode.removeChild(welcomeEl);
}

function addMessage(role, content) {
  const msg = document.createElement("div");
  msg.className = `msg ${role}`;
  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "user" ? "🙂" : "🔥";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  if (role === "bot") bubble.innerHTML = renderMarkdown(content);
  else bubble.textContent = content;
  msg.appendChild(avatar);
  msg.appendChild(bubble);
  chatEl.appendChild(msg);
  scrollToBottom();
  return bubble;
}

function showTyping() {
  const msg = document.createElement("div");
  msg.className = "msg bot";
  msg.id = "typing-indicator";
  msg.innerHTML = `<div class="avatar">🔥</div><div class="bubble"><div class="typing"><span></span><span></span><span></span></div></div>`;
  chatEl.appendChild(msg);
  scrollToBottom();
}
function removeTyping() {
  const t = document.getElementById("typing-indicator");
  if (t) t.remove();
}

function scrollToBottom() {
  chatEl.scrollTop = chatEl.scrollHeight;
}

function setStreaming(state) {
  streaming = state;
  sendBtn.disabled = state;
  inputEl.disabled = state;
}

async function sendMessage(text) {
  if (!text.trim() || streaming) return;
  removeWelcome();
  addMessage("user", text);
  messages.push({ role: "user", content: text });
  inputEl.value = "";
  autoGrow();
  setStreaming(true);
  showTyping();

  let botBubble = null;
  let acc = "";

  try {
    const resp = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages }),
    });

    if (!resp.ok || !resp.body) {
      removeTyping();
      addMessage("bot", "Kechirasiz, serverga ulanishda muammo bo'ldi. Birozdan keyin qayta urinib ko'ring.");
      setStreaming(false);
      return;
    }

    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";
      for (const line of lines) {
        if (!line.trim()) continue;
        let evt;
        try { evt = JSON.parse(line); } catch { continue; }
        if (evt.error) {
          removeTyping();
          if (!botBubble) botBubble = addMessage("bot", "");
          botBubble.innerHTML = renderMarkdown("⚠️ " + evt.error);
        } else if (evt.delta) {
          if (!botBubble) { removeTyping(); botBubble = addMessage("bot", ""); }
          acc += evt.delta;
          botBubble.innerHTML = renderMarkdown(acc);
          scrollToBottom();
        }
      }
    }
  } catch (e) {
    removeTyping();
    addMessage("bot", "⚠️ Tarmoq xatosi: " + e.message);
  }

  removeTyping();
  if (acc) messages.push({ role: "assistant", content: acc });
  setStreaming(false);
  inputEl.focus();
}

function autoGrow() {
  inputEl.style.height = "auto";
  inputEl.style.height = Math.min(inputEl.scrollHeight, 160) + "px";
}

inputEl.addEventListener("input", autoGrow);
inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage(inputEl.value);
  }
});
sendBtn.addEventListener("click", () => sendMessage(inputEl.value));

newChatBtn.addEventListener("click", () => {
  messages = [];
  chatEl.innerHTML = "";
  location.reload();
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => sendMessage(chip.textContent));
});

inputEl.focus();
