
document.addEventListener("DOMContentLoaded", () => {

    // Load completed assessments from Flask and SQLite
    async function loadTrainingProgress() {
        try {
            const response = await fetch("/api/training/progress");
            if (!response.ok) throw new Error("Unable to load training progress");

            const data = await response.json();
            const latest = data.latest;

            // Display real training statistics
            document.getElementById("awareness-score").textContent =
                latest ? `${latest.percentage}%` : "0%";

            document.getElementById("modules-completed").textContent =
                data.total_completed;

            document.getElementById("training-time").textContent =
                latest ? `${latest.score}/${latest.max_score}` : "0/200";

            // Display saved assessment history when the container exists
            const historyContainer = document.getElementById("assessment-history");

            if (historyContainer) {
                historyContainer.replaceChildren();

                if (data.history.length === 0) {
                    historyContainer.textContent = "No assessments completed yet.";
                    return;
                }

                data.history.forEach((record, index) => {
                    const card = document.createElement("div");
                    card.className = "learning-card";

                    const title = document.createElement("h3");
                    title.textContent = `Assessment ${data.history.length - index}`;

                    const details = document.createElement("p");
                    details.textContent =
                        `Accuracy: ${record.percentage}% | ` +
                        `Score: ${record.score}/${record.max_score} | ` +
                        `Level: ${record.level_achieved} | ` +
                        `Result: ${record.assessment}`;

                    card.append(title, details);
                    historyContainer.appendChild(card);
                });
            }

        } catch (error) {
            console.error("Training progress error:", error);
        }
    }

    loadTrainingProgress();
});
