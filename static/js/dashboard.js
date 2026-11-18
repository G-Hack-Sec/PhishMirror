document.addEventListener("DOMContentLoaded", () => { // Wait until the dashboard HTML has loaded

    const analyseButton = document.getElementById("quick-analyse-button"); // Find the Analyse Email button
    const emailInput = document.getElementById("quick-email"); // Find the email textarea
    const resultMessage = document.getElementById("quick-analysis-message"); // Find the result message area


    analyseButton.addEventListener("click", async () => { // Handle Quick Email Analysis
        const emailText = emailInput.value.trim(); // Read pasted email

        if (!emailText) { // Check for empty input
            resultMessage.textContent = "Please paste an email before analysing."; // Show warning
            resultMessage.className = "analysis-message-error"; // Apply error styling
            return;
        }

        analyseButton.disabled = true; // Prevent duplicate submissions
        analyseButton.textContent = "Analysing..."; // Show loading state
        resultMessage.textContent = "Checking for phishing indicators..."; // Show progress
        resultMessage.className = ""; // Reset previous styling

        try {
            const result = await apiRequest("/api/analyse", "POST", { email: emailText }); // Call Flask API

            resultMessage.textContent = result.suspicious
                ? `Suspicious indicators detected: ${result.keyword_count} keywords, ${result.suspicious_url_count} URLs, ${result.misleading_link_count} misleading links.`
                : "No suspicious indicators detected."; // Display real detection result

            resultMessage.className = result.suspicious
                ? "analysis-message-error"
                : "analysis-message-demo"; // Reuse existing message styling

        } catch (error) {
            resultMessage.textContent = error.message; // Display API error
            resultMessage.className = "analysis-message-error"; // Apply error styling

        } finally {
            analyseButton.disabled = false; // Re-enable button
            analyseButton.textContent = "Analyse Email"; // Restore button label
        }
    });

    async function loadDashboardStats() { // Load statistics from Flask
        const totalElement = document.getElementById("dashboard-total"); // Find total card
        const recentElement = document.getElementById("dashboard-recent"); // Find recent activity

        try {

            const result = await apiRequest("/api/history"); // Request records from Flask

            const records = result.history; // Extract history records

            const recentTable = document.getElementById("dashboard-recent-history"); // Find recent analysis table
            recentTable.innerHTML = ""; // Remove loading message

            const latestRecords = records.slice(0, 4); // Show four most recent analyses

            if (latestRecords.length === 0) { // Check for empty history
                recentTable.innerHTML = '<tr><td colspan="4">No analyses yet.</td></tr>'; // Show empty message
            }

            latestRecords.forEach(record => { // Process each analysis
                const row = document.createElement("tr"); // Create table row

                const emailCell = document.createElement("td"); // Create analysis name cell
                const subject = document.createElement("span"); // Create analysis label
                subject.className = "recent-email-subject"; // Apply existing styling
                subject.textContent = `Analysis #${record.id}`; // Display database record ID
                emailCell.appendChild(subject); // Add label to cell

                const dateCell = document.createElement("td"); // Create date cell
                dateCell.className = "recent-analysis-date"; // Apply existing styling
                dateCell.textContent = new Date(`${record.analysed_at}Z`).toLocaleString("en-GB"); // Display local date and time

                const verdictCell = document.createElement("td"); // Create verdict cell
                const verdict = document.createElement("span"); // Create verdict badge
                verdict.className = record.suspicious
                    ? "verdict-badge verdict-suspicious"
                    : "verdict-badge verdict-safe"; // Apply appropriate styling
                verdict.textContent = record.suspicious ? "Suspicious" : "Safe"; // Display real verdict
                verdictCell.appendChild(verdict); // Add verdict to cell

                const detailsCell = document.createElement("td"); // Create final cell
                detailsCell.className = "recent-row-arrow"; // Apply existing styling
                detailsCell.textContent = "›"; // Display existing arrow

                row.append(emailCell, dateCell, verdictCell, detailsCell); // Assemble row
                recentTable.appendChild(row); // Add row to table
            });


            totalElement.textContent = records.length; // Display number of records

            const suspiciousElement = document.getElementById("dashboard-suspicious"); // Find suspicious count
            const percentElement = document.getElementById("dashboard-suspicious-percent"); // Find percentage

            const suspiciousCount = records.filter(record => record.suspicious === true).length; // Count suspicious emails

            const suspiciousPercent = records.length > 0
                ? ((suspiciousCount / records.length) * 100).toFixed(1)
                : "0.0"; // Calculate percentage safely

            suspiciousElement.textContent = suspiciousCount; // Display real suspicious count
            percentElement.textContent = `${suspiciousPercent}% of all analysed emails`; // Display percentage


            const now = new Date(); // Get current date
            const recentCount = records.filter(record => { // Count recent analyses
                const analysed = new Date(record.analysed_at + "Z"); // Interpret UTC timestamp
                return now - analysed <= 30 * 24 * 60 * 60 * 1000 && now >= analysed; // Within 30 days
            }).length;

            recentElement.textContent = `${recentCount} in the last 30 days`; // Display recent activity

        } catch (error) {
            alert("Dashboard error: " + error.message); // Show the actual JavaScript error
            recentElement.textContent = "Unable to load analysis statistics"; // Show error on dashboard

        } // End loadDashboardStats function
    }
    loadDashboardStats(); // Run statistics loader after page loads

async function loadDashboardTraining() {
    try {
        const response = await fetch("/api/training/progress"); // Fetch saved results
        if (!response.ok) throw new Error("Unable to load training progress");

        const data = await response.json(); // Read API response
        const latest = data.latest; // Most recent assessment
        const accuracy = latest ? Number(latest.percentage) : 0; // Answer accuracy
        const completed = data.total_completed; // Number of assessments

        document.getElementById("dashboard-training-score").textContent =
            latest ? `${accuracy}%` : "0%";

        document.getElementById("dashboard-training-summary").textContent =
            latest ? `${latest.correct_answers}/10 correct answers` :
            "No assessments completed yet";

        document.getElementById("dashboard-awareness-score").textContent =
            latest ? `${accuracy}%` : "0%";

        document.getElementById("dashboard-training-completed").textContent =
            `${completed} simulation${completed === 1 ? "" : "s"} completed`;

        document.getElementById("dashboard-training-next").textContent =
            latest ? `Latest result: ${latest.assessment}` :
            "Complete a phishing simulation to track your progress.";

        const fill = document.getElementById("dashboard-training-fill");
        fill.style.width = `${Math.max(0, Math.min(100, accuracy))}%`;

        const track = fill.parentElement;
        track.setAttribute("aria-valuenow", String(accuracy));

        const ring = document.getElementById("dashboard-training-ring");
        ring.setAttribute("aria-label", `Awareness score: ${accuracy} percent`);

        // Update the circular indicator using its existing CSS variable if supported
        ring.style.setProperty("--progress", `${accuracy}%`);

    } catch (error) {
        console.error("Dashboard training error:", error);
    }
}

loadDashboardTraining(); // Load real statistics

}); // End DOMContentLoaded