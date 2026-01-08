document.addEventListener("DOMContentLoaded", () => {
  const uploadForm = document.getElementById("uploadForm");
  const contactForm = document.getElementById("contactForm");

  if (uploadForm) {
    uploadForm.onsubmit = async (e) => {
      e.preventDefault();
      let formData = new FormData(uploadForm);

      let res = await fetch("/upload", {
        method: "POST",
        body: formData
      });

      let data = await res.json();
      document.getElementById("uploadResult").innerText =
        data.message || "Resume uploaded successfully!";
    };
  }

  if (contactForm) {
    contactForm.onsubmit = (e) => {
      e.preventDefault();
      document.getElementById("contactMessage").innerText =
        "✅ Thank you! Your message has been sent.";
      contactForm.reset();
    };
  }
});

async function askQuestion() {
  let q = document.getElementById("question").value;
  if (!q) return alert("Please enter a question");

  // Add user message to chat
  const chatBox = document.getElementById("chatMessages");
  chatBox.innerHTML += `<div class="chat-message user">${q}</div>`;
  document.getElementById("question").value = "";

  let res = await fetch("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: q })
  });

  let data = await res.json();
  let answer = data.answer || "No answer found.";

  // Add bot message to chat
  chatBox.innerHTML += `<div class="chat-message bot">${answer}</div>`;
  chatBox.scrollTop = chatBox.scrollHeight;
}


