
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


const registerForm = document.getElementById("register-form"); // Find the registration form using its HTML ID

if (registerForm) { // Run this code only when the registration form exists on the current page

    registerForm.addEventListener("submit", async function (event) { // Listen for the user clicking Register

        event.preventDefault(); // Stop the browser from submitting the form and reloading the page

        const username = document.getElementById("username").value.trim(); // Read the username and remove surrounding spaces

        const email = document.getElementById("email").value.trim(); // Read the email address and remove surrounding spaces

        const password = document.getElementById("password").value; // Read the password without changing its characters

        try { // Attempt to register the user through Flask

            const result = await apiRequest("/register", "POST", { // Send a POST request to your existing registration API
                username: username, // Send the username as JSON
                email: email, // Send the email address as JSON
                password: password // Send the password as JSON
            });

            alert(result.message || "Registration successful!"); // Show the success message returned by Flask

            window.location.href = "/login-page"; // Redirect the user to the login page

        } catch (error) { // Handle registration errors returned by Flask

            alert(error.message); // Display the error, such as an email already being registered

        } // Finish error handling

    }); // Finish the registration form event listener

} // Finish checking whether the registration form exists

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
