const log = document.getElementById("log");
const input = document.getElementById("input");
const send = document.getElementById("send");
const reset = document.getElementById("reset");
let history = []; // conversation memory

function add(role, text) {
  const el = document.createElement("div");
  el.className = "msg " + role;
  el.textContent = text;
  log.appendChild(el);
  log.scrollTop = log.scrollHeight;
  return el;
}

function newChat() {
  history = [];
  log.innerHTML = "";
  add("assistant", "Hello! How can I help you today?");
}

document.getElementById("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message) return add("error", "Please type a message.");
  add("user", message);
  input.value = "";
  send.disabled = reset.disabled = true;
  const typing = add("assistant", "Typing…");
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history: history.slice(-12) }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Your message could not be sent.");
    typing.textContent = data.reply;
    history.push({ role: "user", content: message }, { role: "assistant", content: data.reply });
  } catch (err) {
    typing.remove();
    add("error", err.message);
    input.value = message;
  }
  send.disabled = reset.disabled = false;
  input.focus();
});

reset.addEventListener("click", newChat);
newChat();
