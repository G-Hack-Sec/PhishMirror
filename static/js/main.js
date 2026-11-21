
async function apiRequest(endpoint, method = "GET", data = null) { // Create a reusable asynchronous function for calling Flask APIs

    const options = { // Create the configuration for the HTTP request
        method: method, // Set the HTTP method, such as GET or POST
        credentials: "same-origin", // Include Flask session cookies for requests to the same website
        headers: { // Define the HTTP request headers
            "Accept": "application/json" // Tell Flask that we expect a JSON response
        }
    };

    if (data !== null) { // Check whether we need to send data to Flask
        options.headers["Content-Type"] = "application/json"; // Tell Flask that the request body contains JSON
        options.body = JSON.stringify(data); // Convert the JavaScript object into a JSON string
    }
    if (!["GET", "HEAD", "OPTIONS"].includes(method.toUpperCase())) { // Check for a state-changing request
        const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content; // Read CSRF token from HTML

        if (!csrfToken) { // Ensure the token exists
            throw new Error("CSRF token missing. Please refresh the page."); // Stop an unprotected request
        }

        options.headers["X-CSRFToken"] = csrfToken; // Send token to Flask for validation
    }

    const response = await fetch(endpoint, options); // Send the HTTP request to the Flask endpoint

    const result = await response.json(); // Convert Flask's JSON response into a JavaScript object

    if (!response.ok) { // Check whether Flask returned an unsuccessful HTTP status
        throw new Error(result.error || `HTTP error ${response.status}`); // Display the backend error or HTTP status
    }

    return result; // Return the response data to the JavaScript function that called this API
}



const registerForm = document.getElementById("register-form"); // Find the registration form

if (registerForm) { // Run only on the registration page

    registerForm.addEventListener("submit", async function (event) { // Handle registration submission

        event.preventDefault(); // Prevent the browser from reloading

        const username = document.getElementById("username").value.trim(); // Read username
        const email = document.getElementById("email").value.trim(); // Read email address
        const password = document.getElementById("password").value; // Read password

        const privacyAcknowledged = document.getElementById("privacy_acknowledged").checked; // Read required privacy acknowledgement
        const marketingConsent = document.getElementById("marketing_consent").checked; // Read optional marketing consent

        const message = document.getElementById("register-message"); // Find registration feedback element

        if (!privacyAcknowledged) { // Check required acknowledgement
            message.textContent = "Please acknowledge the Privacy Notice before registering."; // Explain requirement
            message.style.color = "#F87171"; // Display error in red
            return; // Stop registration
        }

        try { // Attempt registration through Flask

            const result = await apiRequest("/register", "POST", { // Submit registration JSON
                username: username, // Send username
                email: email, // Send email address
                password: password, // Send password
                privacy_acknowledged: privacyAcknowledged, // Send privacy acknowledgement
                marketing_consent: marketingConsent // Send optional marketing preference
            });

            message.textContent = result.message || "Registration successful!"; // Display success message
            message.style.color = "#4ADE80"; // Display success in green

            window.location.href = "/login-page"; // Redirect to login page

        } catch (error) { // Handle backend registration errors

            message.textContent = error.message; // Display Flask error message
            message.style.color = "#F87171"; // Display error in red

        }

    });

}

document.addEventListener("DOMContentLoaded", () => { // Wait until HTML loads
    const logoutBtn = document.getElementById("logout-btn"); // Find Logout button

    if (!logoutBtn) return; // Skip pages without Logout

    logoutBtn.addEventListener("click", async (event) => { // Handle Logout click
        event.preventDefault(); // Stop normal link navigation

        try {
            const response = await fetch("/logout", {
                method: "POST", // Send logout request to Flask
                credentials: "same-origin", // Include the session cookie
                headers: {
                    "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content // Send CSRF token
                }
            });

            if (!response.ok) throw new Error("Logout failed"); // Check response

            window.location.href = "/login-page"; // Redirect after logout
        } catch (error) {
            alert(error.message); // Display error
        }
    });
});
