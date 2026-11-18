
document.addEventListener("DOMContentLoaded", () => {
    const $ = id => document.getElementById(id);

    const panel = document.querySelector(".simulation-question-panel");
    const options = document.querySelector(".simulation-answer-options");
    const submit = $("simulation-submit");
    const feedback = $("simulation-feedback");

    let question = null;
    let nextQuestion = null;
    let selectedAnswer = null;
    let questionNumber = 1;
    let completed = false;
    let awaitingNext = false;
    let busy = false;

    // Convert a scenario's email data into readable text.
    function emailText(email) {
        if (typeof email === "string") return email;
        if (email && typeof email === "object") {
            return Object.entries(email)
                .map(([key, value]) => `${key}: ${value}`)
                .join("\n\n");
        }
        return "";
    }

    // Display the current question from Flask.
    function renderQuestion(data) {
        question = data;
        selectedAnswer = null;
        awaitingNext = false;

        $("scenario-title").textContent =
            `${data.difficulty.toUpperCase()} · Adaptive training`;

        $("question-count").textContent =
            `Question ${questionNumber} of 10`;

        $("simulation-progress").style.width =
            `${((questionNumber - 1) / 10) * 100}%`;

        const email = data.email;  // Get the simulated email object

        $("email-subject").textContent = email.subject || "No subject";  // Display subject

        $("email-from").textContent =
            `From: ${email.sender_name || "Unknown"} <${email.sender_email || "Unknown"}>`;  // Display sender

        $("email-to").textContent = "To: You (training participant)";  // Simulated recipient

        $("email-body").replaceChildren();  // Clear previous email content

        const message = document.createElement("p");  // Create message paragraph
        message.style.whiteSpace = "pre-wrap";  // Preserve email line breaks
        message.textContent = email.body || "";  // Display only the email body

        $("email-body").appendChild(message);  // Add message to email panel

        $("question-hint").textContent = data.context || "";
        document.querySelector(".simulation-answer-label")
            .textContent = data.question;

        options.replaceChildren();

        // Create A, B, C and D buttons from the API response.
        Object.entries(data.options).forEach(([key, value]) => {
            const button = document.createElement("button");
            button.type = "button";
            button.className = "simulation-answer-button";
            button.textContent = `${key}. ${value}`;
            button.dataset.answer = key;
            button.setAttribute("aria-pressed", "false");

            button.addEventListener("click", () => {
                selectedAnswer = key;

                options.querySelectorAll("button").forEach(item => {
                    const chosen = item === button;
                    item.classList.toggle("chosen", chosen);
                    item.setAttribute("aria-pressed", String(chosen));
                });

                submit.disabled = false;
            });

            options.appendChild(button);
        });

        feedback.hidden = true;
        feedback.className = "simulation-feedback";
        $("simulation-instruction").textContent =
            "Choose an answer and submit it.";

        submit.textContent = "Submit Answer";
        submit.disabled = true;
    }

    // Display feedback after Flask checks the answer.
    function showFeedback(data) {
        awaitingNext = true;
        completed = data.finished;
        nextQuestion = data.next_question;

        feedback.hidden = false;
        feedback.className = "simulation-feedback";
        feedback.classList.add(data.correct ? "correct" : "incorrect");

        $("feedback-title").textContent = data.correct
            ? "Correct answer!"
            : `Incorrect. Correct answer: ${data.correct_answer}`;

        $("feedback-text").textContent = data.feedback;

        options.querySelectorAll("button").forEach(button => {
            button.disabled = true;
        });

        $("simulation-progress").style.width =
            `${(questionNumber / 10) * 100}%`;

        $("simulation-instruction").textContent =
            `Current score: ${data.score} points`;

        if (completed) {
            const results = data.results;

            $("feedback-title").textContent = "Training completed";
            $("feedback-text").textContent =
                `Score: ${results.score}/${results.maximum_score}\n` +
                `Correct answers: ${results.correct_answers}/10\n` +
                `Percentage: ${results.percentage}%\n` +
                `Assessment: ${results.assessment}\n` +
                `Level achieved: ${results.level_achieved}\n` +
                `Recommendation: ${results.recommendation}`;

            $("feedback-text").style.whiteSpace = "pre-line";
            submit.textContent = "Practise Again";
        } else {
            submit.textContent = "Next Question";
        }

        submit.disabled = false;
    }

    // Start a new adaptive training session.
    async function startTraining() {
        if (busy) return;
        busy = true;
        submit.disabled = true;

        try {
            const response = await fetch("/api/training/start", {
                method: "POST", // Start the training session
                credentials: "same-origin", // Include the session cookie
                headers: {
                    "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content // Send CSRF token
                }
            });

            const data = await response.json();
            if (!response.ok) throw new Error(data.error || "Unable to start training");

            questionNumber = 1;
            completed = false;
            renderQuestion(data.question);
        } catch (error) {
            feedback.hidden = false;
            $("feedback-title").textContent = "Unable to start training";
            $("feedback-text").textContent = error.message;
            submit.textContent = "Try Again";
            submit.disabled = false;
        } finally {
            busy = false;
        }
    }

    // Submit the selected answer to Flask.
    async function submitAnswer() {
        if (busy) return;

        if (completed) {
            await startTraining();
            return;
        }

        if (awaitingNext) {
            if (!nextQuestion) return;
            questionNumber++;
            renderQuestion(nextQuestion);
            return;
        }

        if (!question || !selectedAnswer) return;

        busy = true;
        submit.disabled = true;

        try {
            const response = await fetch("/api/training/answer", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json", // Tell Flask we're sending JSON
                    "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content // Send CSRF token
                },
                body: JSON.stringify({
                    question_id: question.id,
                    answer: selectedAnswer
                })
            });

            const data = await response.json();
            if (!response.ok) throw new Error(data.error || "Unable to submit answer");

            showFeedback(data);
        } catch (error) {
            feedback.hidden = false;
            $("feedback-title").textContent = "Submission error";
            $("feedback-text").textContent = error.message;
            submit.disabled = false;
        } finally {
            busy = false;
        }
    }

    submit.addEventListener("click", submitAnswer);

    // Load the first question when the page opens.
    startTraining();
});
