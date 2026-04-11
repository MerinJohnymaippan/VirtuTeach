// js/topicSelect.js

// ── Show selected tutor in header pill ──
const tutor = localStorage.getItem("selectedTutor") || "–";
const tutorNameEl = document.getElementById("selectedTutorName");
if (tutorNameEl) tutorNameEl.textContent = tutor;

// ── Apply tutor colour to pill ──
const pill = document.getElementById("tutorPill");
if (pill) {
  if (tutor === "Luna") {
    pill.style.background = "rgba(167,139,250,0.12)";
    pill.style.borderColor = "rgba(167,139,250,0.3)";
    pill.style.color = "#a78bfa";
  } else if (tutor === "Leo") {
    pill.style.background = "rgba(96,165,250,0.12)";
    pill.style.borderColor = "rgba(96,165,250,0.3)";
    pill.style.color = "#60a5fa";
  }
}

// ── Handle topic radio selection ──
const continueBtn = document.getElementById("continueBtn");
const radios = document.querySelectorAll(".vt-topic-radio");
const topicCards = document.querySelectorAll(".vt-topic-card");

radios.forEach(radio => {
  radio.addEventListener("change", () => {
    // Remove selected class from all cards
    topicCards.forEach(c => c.classList.remove("selected"));
    // Add to parent card
    const card = radio.closest(".vt-topic-card");
    if (card) card.classList.add("selected");
    // Enable continue
    if (continueBtn) continueBtn.disabled = false;
  });
});

// ── Allow clicking the entire card to select it ──
topicCards.forEach(card => {
  card.addEventListener("click", () => {
    const radio = card.querySelector(".vt-topic-radio");
    if (radio) {
      radio.checked = true;
      radio.dispatchEvent(new Event("change"));
    }
  });
});

// ── Continue: save topic, navigate ──
if (continueBtn) {
  continueBtn.addEventListener("click", () => {
    const checked = document.querySelector(".vt-topic-radio:checked");
    if (!checked) return;
    localStorage.setItem("selectedTopic", checked.value);
    window.location.href = "learning.html";
  });
}