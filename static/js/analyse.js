const form = document.getElementById("analyseForm");
const emailInput = document.getElementById("emailInput");
const byteCount = document.getElementById("byteCount");
const statusMessage = document.getElementById("status");

const encoder = new TextEncoder();

// Update the byte count whenever someone types, pastes or deletes text.
emailInput.addEventListener("input", () => {
  const bytes = encoder.encode(emailInput.value).length;
  byteCount.textContent = `${bytes.toLocaleString("en-GB")} / 100,000 UTF-8 bytes`;
});

// Show a preview message when someone submits the form.
form.addEventListener("submit", (event) => {
  event.preventDefault();

  statusMessage.textContent =
    "Preview only: this action needs the Flask backend. Nothing was sent or saved.";
});