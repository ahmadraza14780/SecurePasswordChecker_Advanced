from flask import Flask, render_template, request, jsonify
from zxcvbn import zxcvbn
import hashlib
import requests
import re

app = Flask(__name__)

# Do not enable debug mode on a public/production server.
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # Limit request size to 16 KB

HIBP_RANGE_URL = "https://api.pwnedpasswords.com/range/{}"
HIBP_TIMEOUT = 5


def check_breach(password):
    """
    Uses Have I Been Pwned's k-anonymity range API.
    Only the first 5 characters of the SHA-1 hash are sent.
    The password itself and the full hash are never sent.
    """
    sha1_hash = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix = sha1_hash[:5]
    suffix = sha1_hash[5:]

    try:
        response = requests.get(
            HIBP_RANGE_URL.format(prefix),
            headers={"User-Agent": "SecurePasswordChecker-EducationalProject"},
            timeout=HIBP_TIMEOUT
        )
        response.raise_for_status()

        for line in response.text.splitlines():
            parts = line.strip().split(":")
            if len(parts) == 2 and parts[0].upper() == suffix:
                return {"checked": True, "found": True, "count": int(parts[1])}

        return {"checked": True, "found": False, "count": 0}

    except requests.RequestException:
        # Keep the strength result available if the breach service is offline.
        return {"checked": False, "found": None, "count": None}


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/api/check")
def api_check():
    data = request.get_json(silent=True) or {}
    password = data.get("password", "")

    if not isinstance(password, str):
        return jsonify({"error": "Password must be text."}), 400

    if not password:
        return jsonify({"error": "Please enter a password."}), 400

    if len(password) > 128:
        return jsonify({"error": "For this demo, passwords must be 128 characters or fewer."}), 400

    # zxcvbn gives a score from 0 (weak) to 4 (very strong).
    result = zxcvbn(password)
    score = result["score"]

    labels = ["Very weak", "Weak", "Fair", "Strong", "Very strong"]
    strength = labels[score]

    # Basic visible checks are educational indicators, not a complete security proof.
    checks = {
        "length": len(password) >= 12,
        "uppercase": bool(re.search(r"[A-Z]", password)),
        "lowercase": bool(re.search(r"[a-z]", password)),
        "number": bool(re.search(r"[0-9]", password)),
        "symbol": bool(re.search(r"[^A-Za-z0-9]", password)),
    }

    breach = check_breach(password)

    suggestions = []
    if len(password) < 12:
        suggestions.append("Use a longer password or passphrase (12–16+ characters).")
    if not checks["uppercase"] or not checks["lowercase"]:
        suggestions.append("Mixing letter cases can help, but length and uniqueness matter more.")
    if not checks["number"]:
        suggestions.append("Consider adding numbers if they are not predictable.")
    if not checks["symbol"]:
        suggestions.append("Consider adding a symbol, if the service allows it.")
    if result.get("feedback", {}).get("suggestions"):
        suggestions.extend(result["feedback"]["suggestions"])

    if breach["checked"] and breach["found"]:
        strength = "Compromised — do not use"
        suggestions.insert(0, "This password appears in known breach data. Do not use it; choose a new, unique password.")
    elif not suggestions:
        suggestions.append("Good result. Use it only for one account and enable multi-factor authentication.")

    # Never return the password or its hash to the browser.
    return jsonify({
        "score": score,
        "strength": strength,
        "checks": checks,
        "breach": breach,
        "guesses": result.get("guesses"),
        "crack_time": result.get("crack_times_display", {}).get("offline_slow_hashing_1e4_per_second", "Not available"),
        "suggestions": suggestions
    })


if __name__ == "__main__":
    # Local development only. For a public deployment, use a production WSGI server.
    app.run(host="127.0.0.1", port=5000, debug=False)
