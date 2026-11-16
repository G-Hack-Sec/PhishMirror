const refreshButton = document.getElementById("refreshHistory");
const statusMessage = document.getElementById("status");

refreshButton.addEventListener("click", () => {
  statusMessage.textContent =
    "Preview only: history will load when the Flask backend is connected.";
});