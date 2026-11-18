function displayAnalysisResult(result, statusElement) {
    statusElement.textContent = result.suspicious
        ? `Suspicious indicators detected: ${result.keyword_count} keywords, ${result.suspicious_url_count} URLs, ${result.misleading_link_count} misleading links.`
        : "No suspicious indicators detected.";

    statusElement.style.color = result.suspicious ? "#fb7185" : "#4ade80";

    const analysisResult = document.getElementById("analysis-result");

    document.getElementById("analysis-timestamp").textContent =
        `Analysed: ${new Date().toLocaleString("en-GB")}`;

    document.getElementById("analysis-verdict").textContent =
        result.suspicious
            ? "Suspicious email detected"
            : "No suspicious indicators detected";

    document.getElementById("analysis-description").textContent =
        result.suspicious
            ? "This email contains suspicious indicators. Review it carefully before taking action."
            : "No suspicious indicators were found by the current checks. This does not guarantee the email is safe.";

    document.getElementById("analysis-score").textContent = "N/A";
    document.getElementById("analysis-score-label").textContent =
        "Risk score not yet available";

    document.getElementById("analysis-keywords").textContent =
        `${result.keyword_count} suspicious keyword matches detected.`;

    document.getElementById("analysis-urls").textContent =
        `${result.suspicious_url_count} suspicious URLs detected.`;

    document.getElementById("analysis-links").textContent =
        `${result.misleading_link_count} misleading links detected.`;

    document.getElementById("analysis-advice").textContent =
        result.suspicious
            ? "Do not click suspicious links or provide sensitive information. Verify the sender through a trusted channel."
            : "Continue to exercise caution. Verify unexpected requests independently.";

    analysisResult.hidden = false;
}

const emailForm = document.getElementById("email-analysis-form");
const formStatus = document.getElementById("analyser-form-status");
const clearButton = document.getElementById("clear-email-button");

clearButton.addEventListener("click", function () {
    document.getElementById("email-sender").value = "";
    document.getElementById("email-subject").value = "";
    document.getElementById("email-body").value = "";
    document.getElementById("analysis-result").hidden = true;

    formStatus.textContent = "Email fields cleared.";
    formStatus.style.color = "";
});

emailForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const sender = document.getElementById("email-sender").value.trim();
    const subject = document.getElementById("email-subject").value.trim();
    const body = document.getElementById("email-body").value.trim();
    const analyseButton = emailForm.querySelector('button[type="submit"]');

    document.getElementById("analysis-result").hidden = true;

    if (!sender || !subject || !body) {
        formStatus.textContent = "Please complete all email fields.";
        formStatus.style.color = "#fb7185";
        return;
    }

    const rawEmail = `From: ${sender}\nSubject: ${subject}\n\n${body}`;

    analyseButton.disabled = true;
    analyseButton.textContent = "Analysing email...";
    formStatus.textContent = "Checking for phishing indicators...";
    formStatus.style.color = "";

    try {
        const result = await apiRequest("/api/analyse", "POST", {
            email: rawEmail
        });

        displayAnalysisResult(result, formStatus);
    } catch (error) {
        formStatus.textContent = error.message;
        formStatus.style.color = "#fb7185";
    } finally {
        analyseButton.disabled = false;
        analyseButton.textContent = "Analyse Email";
    }
});

const pasteTab = document.getElementById("paste-tab");
const uploadTab = document.getElementById("upload-tab");
const pastePanel = document.getElementById("paste-panel");
const uploadPanel = document.getElementById("upload-panel");

pasteTab.addEventListener("click", function () {
    pastePanel.hidden = false;
    uploadPanel.hidden = true;

    pasteTab.setAttribute("aria-selected", "true");
    uploadTab.setAttribute("aria-selected", "false");

    formStatus.textContent = "";
    formStatus.style.color = "";
});

uploadTab.addEventListener("click", function () {
    pastePanel.hidden = true;
    uploadPanel.hidden = false;

    pasteTab.setAttribute("aria-selected", "false");
    uploadTab.setAttribute("aria-selected", "true");
});

const emailFile = document.getElementById("email-file");
const uploadStatus = document.getElementById("upload-status");

emailFile.addEventListener("change", function () {
    uploadStatus.textContent = "";
    uploadStatus.style.color = "";
    document.getElementById("analysis-result").hidden = true;

    const file = emailFile.files[0];

    if (!file) {
        return;
    }

    if (!file.name.toLowerCase().endsWith(".eml")) {
        uploadStatus.textContent = "Please select a .eml email file.";
        emailFile.value = "";
        return;
    }

    if (file.size > 100_000) {
        uploadStatus.textContent = "File exceeds the 100 KB limit.";
        emailFile.value = "";
        return;
    }

    uploadStatus.textContent = `Selected: ${file.name}`;
});

const analyseUploadButton = document.getElementById("analyse-upload-button");

analyseUploadButton.addEventListener("click", async function (event) {
    event.preventDefault();

    const file = emailFile.files[0];

    document.getElementById("analysis-result").hidden = true;
    uploadStatus.style.color = "";

    if (!file || !file.name.toLowerCase().endsWith(".eml")) {
        uploadStatus.textContent = "Please select a valid .eml file.";
        uploadStatus.style.color = "#fb7185";
        return;
    }

    if (file.size === 0 || file.size > 100_000) {
        uploadStatus.textContent =
            "Select a non-empty .eml file of up to 100 KB.";
        uploadStatus.style.color = "#fb7185";
        return;
    }

    const originalLabel = analyseUploadButton.textContent;

    analyseUploadButton.disabled = true;
    emailFile.disabled = true;
    analyseUploadButton.textContent = "Analysing email...";
    uploadStatus.textContent = "Checking for phishing indicators...";

    try {
        const formData = new FormData();
        formData.append("file", file);

        // Let the browser set the multipart Content-Type header.
        const response = await fetch("/api/analyse", {
            method: "POST",
            body: formData,
            credentials: "same-origin",
            headers: {
                "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content // Send CSRF token
            },
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Email analysis failed.");
        }

        displayAnalysisResult(result, uploadStatus);
    } catch (error) {
        uploadStatus.textContent = error.message;
        uploadStatus.style.color = "#fb7185";
    } finally {
        analyseUploadButton.disabled = false;
        emailFile.disabled = false;
        analyseUploadButton.textContent = originalLabel;
    }
});

const fileDropzone = document.querySelector(".analyser-dropzone");

fileDropzone.addEventListener("click", function (event) {
    event.preventDefault();
    uploadTab.click();
    emailFile.click();
});

const analysisResult = document.getElementById("analysis-result");

["email-sender", "email-subject", "email-body"].forEach(function (id) {
    const field = document.getElementById(id);

    field.addEventListener("input", function () {
        analysisResult.hidden = true;
        formStatus.textContent = "";
        formStatus.style.color = "";
    });
});