const form = document.getElementById("authForm");
const password = document.getElementById("password");
const confirmation = document.getElementById("confirm");
const statusMessage = document.getElementById("status");

// Recheck the confirmation when either password field changes.
function checkPasswords() {
  const mismatch = confirmation.value && confirmation.value !== password.value;
  confirmation.setCustomValidity(mismatch ? "Your passwords must match." : "");
}

password.addEventListener("input", checkPasswords);
confirmation.addEventListener("input", checkPasswords);

form.addEventListener("submit", (event) => {
  event.preventDefault();
  checkPasswords();

  if (form.reportValidity()) {
    statusMessage.textContent =
      "Preview only: account registration needs the Flask backend. Nothing was sent or saved.";
  }
});