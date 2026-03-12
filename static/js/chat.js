const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatWindow = document.getElementById("chatWindow");

function addMessage(text, sender = "bot") {
  const row = document.createElement("div");
  row.className = `message-row ${sender}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  row.appendChild(bubble);
  chatWindow.appendChild(row);
  gsap.from(row, { y: 8, opacity: 0, duration: 0.3 });
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function sendMessage(message) {
  addMessage("...", "bot");
  const typingBubble = chatWindow.lastElementChild;

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await response.json();
    typingBubble.remove();
    addMessage(data.reply || "No response available.", "bot");
  } catch (e) {
    typingBubble.remove();
    addMessage("Connection error. Please retry.", "bot");
  }
}

chatForm?.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = messageInput.value.trim();
  if (!message) return;
  addMessage(message, "user");
  messageInput.value = "";
  await sendMessage(message);
});

document.querySelectorAll(".suggest-btn").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const message = btn.textContent.trim();
    addMessage(message, "user");
    await sendMessage(message);
  });
});

addMessage("Welcome to HICAS AI Assistant. Ask me anything about college and student support.", "bot");