const form = document.getElementById("checkerForm");
const passwordInput = document.getElementById("password");
const toggleBtn = document.getElementById("toggleBtn");
const checkBtn = document.getElementById("checkBtn");
const statusBox = document.getElementById("status");
const results = document.getElementById("results");

toggleBtn.addEventListener("click", () => {
    const showing = passwordInput.type === "text";
    passwordInput.type = showing ? "password" : "text";
    toggleBtn.textContent = showing ? "Show" : "Hide";
});

function updateCheck(id, passed, label) {
    const item = document.getElementById(id);
    item.textContent = `${passed ? "✓" : "○"} ${label}`;
    item.className = passed ? "good" : "bad";
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const password = passwordInput.value;
    if (!password) {
        statusBox.textContent = "Please enter a password first.";
        return;
    }

    checkBtn.disabled = true;
    checkBtn.textContent = "Checking...";
    statusBox.textContent = "Checking password strength and known breach data...";
    results.classList.add("hidden");

    try {
        const response = await fetch("/api/check", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ password })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "The check could not be completed.");
        }

        document.getElementById("strength").textContent = data.strength;
        document.getElementById("scoreLabel").textContent =
            `Strength score: ${data.score}/4`;

        const colors = ["#d92d20", "#f04438", "#eaaa08", "#2e90fa", "#12b76a"];
        document.getElementById("meterFill").style.width =
            `${(data.score + 1) * 20}%`;
        document.getElementById("meterFill").style.background =
            data.breach.checked && data.breach.found ? "#d92d20" : colors[data.score];

        updateCheck("length", data.checks.length, "At least 12 characters");
        updateCheck("uppercase", data.checks.uppercase, "Uppercase letter");
        updateCheck("lowercase", data.checks.lowercase, "Lowercase letter");
        updateCheck("number", data.checks.number, "Number");
        updateCheck("symbol", data.checks.symbol, "Special character");

        const breachResult = document.getElementById("breachResult");
        if (!data.breach.checked) {
            breachResult.textContent =
                "Could not contact the breach-check service. Strength analysis is still available.";
        } else if (data.breach.found) {
            breachResult.textContent =
                `WARNING: Found in known breach data (${data.breach.count.toLocaleString()} appearances). Do not use this password.`;
        } else {
            breachResult.textContent =
                "No match found in the breach dataset checked. This does not guarantee the password is safe.";
        }

        document.getElementById("crackTime").textContent = data.crack_time;
        document.getElementById("guesses").textContent =
            data.guesses ? Number(data.guesses).toLocaleString() : "Not available";

        const suggestionList = document.getElementById("suggestions");
        suggestionList.replaceChildren();
        data.suggestions.forEach((suggestion) => {
            const li = document.createElement("li");
            li.textContent = suggestion;
            suggestionList.appendChild(li);
        });

        results.classList.remove("hidden");
        statusBox.textContent = "Check complete. Read the results and recommendations below.";
    } catch (error) {
        statusBox.textContent = error.message;
    } finally {
        checkBtn.disabled = false;
        checkBtn.textContent = "Check security";
    }
});
