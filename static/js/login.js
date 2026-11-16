const form = document.getElementById("authForm");
const statusMessage = document.getElementById("status");

form.addEventListener("submit", (event) => {
  event.preventDefault();

  statusMessage.textContent =
    "Preview only: login needs the Flask backend. Nothing was sent or saved.";
});