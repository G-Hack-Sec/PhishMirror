
document.addEventListener("DOMContentLoaded", () => { // Wait until the HTML has loaded
    const form = document.getElementById("login-form"); // Find the login form
    const message = document.getElementById("login-message"); // Find the feedback message

    form.addEventListener("submit", async (event) => { // Listen for login submissions
        event.preventDefault(); // Stop the normal form submission

        const email = document.getElementById("email").value.trim(); // Get the email
        const password = document.getElementById("password").value; // Get the password

        try {
            const result = await apiRequest("/login", "POST", { email, password }); // Send JSON to Flask
            message.textContent = result.message || "Login successful"; // Show success feedback
            window.location.href = "/dashboard-page"; // Open the protected dashboard
        } catch (error) {
            message.textContent = error.message; // Display the login error
        }
    });
});

document.addEventListener("DOMContentLoaded", () => { // Wait for HTML to load
    const password = document.getElementById("password"); // Find password input
    const toggle = document.getElementById("toggle-password"); // Find visibility button

    if (!password || !toggle) return; // Stop if either element is missing

    toggle.addEventListener("click", () => { // Handle button click
        const isHidden = password.type === "password"; // Check current visibility
        password.type = isHidden ? "text" : "password"; // Show or hide password
        toggle.setAttribute("aria-label", isHidden ? "Hide password" : "Show password"); // Update accessibility label
        toggle.setAttribute("aria-pressed", String(isHidden)); // Update button state
    });
});
