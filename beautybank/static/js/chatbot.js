/* Widget Chatbot FAQ publik Beauty Bank (FR-15). */
document.addEventListener("DOMContentLoaded", function () {
  const fab = document.getElementById("chatbotFab");
  const panel = document.getElementById("chatbotPanel");
  const closeBtn = document.getElementById("chatbotClose");
  const form = document.getElementById("chatbotForm");
  const input = document.getElementById("chatbotInput");
  const messages = document.getElementById("chatbotMessages");
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');

  if (!fab || !panel || !form) return;

  function togglePanel(open) {
    panel.classList.toggle("open", open);
    if (open && input) input.focus();
  }

  fab.addEventListener("click", function () {
    togglePanel(!panel.classList.contains("open"));
  });

  if (closeBtn) {
    closeBtn.addEventListener("click", function () {
      togglePanel(false);
    });
  }

  function appendBubble(text, role) {
    const div = document.createElement("div");
    div.className = "chat-bubble " + role;
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
    return div;
  }

  async function sendQuestion(question) {
    const clean = (question || "").trim();
    if (!clean) return; // Pertanyaan kosong tidak dikirim (FR-15)

    appendBubble(clean, "user");
    const loadingBubble = appendBubble("Sedang menyiapkan jawaban...", "bot");

    try {
      const resp = await fetch("/api/v1/faq/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRF-Token": csrfMeta ? csrfMeta.content : "",
        },
        body: JSON.stringify({ question: clean }),
      });
      const payload = await resp.json();
      if (!resp.ok) {
        throw new Error(payload.error || "Gagal memproses pertanyaan.");
      }
      loadingBubble.textContent = payload.data.answer;
    } catch (err) {
      loadingBubble.textContent =
        (err && err.message ? err.message : "Terjadi gangguan koneksi.") + " Silakan coba kirim ulang.";
    }
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    const q = input.value;
    input.value = "";
    sendQuestion(q);
  });

  document.querySelectorAll(".chatbot-prompt-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      sendQuestion(btn.dataset.prompt || btn.textContent);
    });
  });
});
