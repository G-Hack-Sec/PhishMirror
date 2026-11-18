
document.addEventListener("DOMContentLoaded", () => {

    const searchInput = document.getElementById("history-search"); // Search field
    const verdictFilter = document.getElementById("history-verdict"); // Verdict dropdown
    const dateFilter = document.getElementById("history-date"); // Date dropdown
    const exportButton = document.getElementById("export-history"); // CSV button
    const countLabel = document.getElementById("history-count"); // Result count

    const tableBody = document.getElementById("history-table-body"); // Find history table
    let rows = []; // Store records loaded from Flask

    async function loadHistory() { // Retrieve saved analyses
        try {
            const result = await apiRequest("/api/history"); // Call Flask API
            const records = result.history; // Get saved analysis records
            document.getElementById("total-analysed").textContent = records.length; // Total loaded records
            document.getElementById("total-safe").textContent = records.filter(record => !record.suspicious).length; // Safe records
            document.getElementById("total-suspicious").textContent = records.filter(record => record.suspicious).length; // Suspicious records
            document.getElementById("total-phishing").textContent = "N/A"; // Phishing classification not implemented
            tableBody.innerHTML = ""; // Clear existing rows

            result.history.forEach(record => { // Process each saved record
                const row = document.createElement("tr"); // Create table row
                const verdict = record.suspicious ? "phishing" : "safe"; // Set verdict
                const analysedDate = new Date(record.analysed_at + "Z"); // Interpret UTC timestamp
                const daysAgo = Math.floor((Date.now() - analysedDate.getTime()) / 86400000); // Calculate age

                row.dataset.verdict = verdict; // Store verdict for filtering
                row.dataset.days = Math.max(0, daysAgo); // Store age for filtering

                const details = document.createElement("td"); // First column
                const heading = document.createElement("strong"); // Analysis identifier
                heading.textContent = `Analysis #${record.id}`; // Show record ID
                const summary = document.createElement("span"); // Detection summary
                summary.textContent = `${record.keyword_count} keywords, ${record.suspicious_url_count} URLs, ${record.misleading_link_count} misleading links`; // Show counts
                details.append(heading, summary); // Add details to cell

                const dateCell = document.createElement("td"); // Date column
                dateCell.textContent = analysedDate.toLocaleString("en-GB"); // Show UK date

                const scoreCell = document.createElement("td"); // Score column
                scoreCell.textContent = "Not available"; // Scoring not integrated yet

                const verdictCell = document.createElement("td"); // Verdict column
                const badge = document.createElement("span"); // Create verdict badge
                badge.className = `history-verdict ${verdict}`; // Reuse existing CSS
                badge.textContent = record.suspicious ? "Suspicious" : "No indicators detected"; // Show verdict
                verdictCell.appendChild(badge); // Add badge

                row.append(details, dateCell, scoreCell, verdictCell); // Build row
                tableBody.appendChild(row); // Display record
            });

            rows = Array.from(tableBody.querySelectorAll("tr")); // Update filter records
            filterHistory(); // Apply existing search and filters

        } catch (error) {
            countLabel.textContent = `Unable to load history: ${error.message}`; // Display error
        }
    }


    function filterHistory() {
        const search = searchInput.value.toLowerCase().trim(); // Search text
        const verdict = verdictFilter.value; // Selected verdict
        const date = dateFilter.value; // Selected date range
        let visible = 0;

        rows.forEach(row => {
            const matchesSearch = row.cells[0].textContent.toLowerCase().includes(search);
            const matchesVerdict = verdict === "all" || row.dataset.verdict === verdict;
            const matchesDate = date === "all" || Number(row.dataset.days) < Number(date);
            const show = matchesSearch && matchesVerdict && matchesDate;

            row.hidden = !show;
            row.style.display = show ? "" : "none";

            if (show) visible++;
        });

        countLabel.textContent = visible
            ? `Showing 1–${visible} of ${visible} analyses`
            : "No matching analyses found";
    }

    searchInput.addEventListener("input", filterHistory); // Search records
    verdictFilter.addEventListener("change", filterHistory); // Filter verdicts
    dateFilter.addEventListener("change", filterHistory); // Filter dates

    exportButton.addEventListener("click", () => {
        const csvRows = [
            ["Email Subject", "Sender", "Analysed", "Risk Score", "Verdict"]
        ];

        rows.filter(row => !row.hidden).forEach(row => {
            csvRows.push([
                row.cells[0].querySelector("strong").textContent,
                row.cells[0].querySelector("span").textContent,
                row.cells[1].textContent.trim(),
                row.cells[2].textContent.trim(),
                row.cells[3].textContent.trim()
            ]);
        });

        const csv = csvRows.map(row =>
            row.map(value => `"${value.replace(/"/g, '""')}"`).join(",")
        ).join("\r\n");

        const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");

        link.href = url;
        link.download = "phishmirror-analysis-history.csv";
        link.click();

        URL.revokeObjectURL(url);
    });
    loadHistory(); // Load actual analysis records when the page opens
});
