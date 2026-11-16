// Show a preview message when a form is submitted.
const statusMessage = document.getElementById("status");

document.querySelectorAll("form").forEach((form) => {
  form.addEventListener("submit", (event) => {
    event.preventDefault();

    if (statusMessage) {
      statusMessage.textContent =
        "Preview only: this action needs the Flask backend. Nothing was sent or saved.";
    }
  });
});

// Count the UTF-8 bytes as someone types on the Analyse page.
const emailInput = document.getElementById("emailInput");
const byteCount = document.getElementById("byteCount");

if (emailInput && byteCount) {
  const encoder = new TextEncoder();

  emailInput.addEventListener("input", () => {
    const bytes = encoder.encode(emailInput.value).length;
    byteCount.textContent = `${bytes.toLocaleString()} / 100,000 UTF-8 bytes`;
  });
}

// Show a preview message when someone refreshes the History page.
const refreshHistory = document.getElementById("refreshHistory");

if (refreshHistory && statusMessage) {
  refreshHistory.addEventListener("click", () => {
    statusMessage.textContent =
      "Preview only: history will load when the backend is connected.";
  });
}