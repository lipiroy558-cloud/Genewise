"""
GeneWise - Disease Risk Predictor
Flask backend with ML logic for predicting disease risk from family history.
"""

from flask import Flask, request, jsonify, send_from_directory


app = Flask(__name__)

@app.route('/')
def home():
    return send_from_directory('.', 'index.html')


# ─────────────────────────────────────────────
# RISK SCORING ENGINE
# ─────────────────────────────────────────────

# Weight multipliers based on closeness of relationship
RELATIONSHIP_WEIGHTS = {
    "parent": 1.5,
    "sibling": 1.4,
    "grandparent": 1.2,
    "uncle_aunt": 1.0,
}

# Severity point additions
SEVERITY_POINTS = {
    "mild": 10,
    "moderate": 20,
    "severe": 30,
}


def score_age_of_onset(age_onset: int) -> int:
    """Earlier onset = higher hereditary risk."""
    if age_onset < 40:
        return 20
    elif age_onset <= 60:
        return 10
    else:
        return 5


def score_duration(duration: str) -> int:
    """Longer duration = slightly more points."""
    durations = {
        "<1": 0,
        "1-5": 5,
        "5-10": 10,
        "10+": 15,
    }
    return durations.get(duration, 0)


def calculate_risk_score(age: int, diabetes_family: int, bp_family: int,
                         heart_family: int, cancer_family: int = 0,
                         family_details: dict | None = None) -> dict:
    """
    Rule-based scoring model with enhanced family history fields.
    Returns a score (0–100) and contributing factors for explanation.
    Raw score can exceed 100 but is capped in the return value.
    """
    score = 0
    factors = []

    # --- Age contribution ---
    if age >= 60:
        score += 30
        factors.append("age over 60 (high risk bracket)")
    elif age >= 45:
        score += 20
        factors.append("age between 45–59 (moderate risk bracket)")
    elif age >= 30:
        score += 10
        factors.append("age between 30–44 (low-moderate risk bracket)")
    else:
        score += 0

    # --- Family history contributions ---
    condition_flags = {
        "diabetes": diabetes_family,
        "bp": bp_family,
        "heart": heart_family,
        "cancer": cancer_family,
    }

    details = family_details or {}
    for condition, flag in condition_flags.items():
        if flag:
            detail = details.get(condition, {})

            # Base risk for having any family history
            base = {"diabetes": 25, "bp": 20, "heart": 25, "cancer": 25}
            score += base.get(condition, 20)
            factors.append(f"family history of {condition}")

            # Relationship weight
            rel = (detail.get("relationship") or "").lower()
            rel_weight = RELATIONSHIP_WEIGHTS.get(rel, 1.0)
            # Apply relationship weight to the base score portion
            adjusted = int(score * (rel_weight - 1.0) * 0.3) if rel_weight > 1.0 else 0
            if adjusted > 0:
                score += adjusted

            # Severity points
            sev = (detail.get("severity") or "").lower()
            sev_pts = SEVERITY_POINTS.get(sev, 0)
            if sev_pts > 0:
                score += sev_pts

            # Age of onset
            onset = detail.get("age_of_onset")
            if onset is not None:
                try:
                    onset_score = score_age_of_onset(int(onset))
                    score += onset_score
                except (ValueError, TypeError):
                    pass

            # Duration of illness
            dur = detail.get("duration")
            if dur:
                score += score_duration(dur)

            # Deceased & cause of death
            if detail.get("deceased"):
                if detail.get("cause_of_death"):
                    score += 15  # Extra points if disease was cause of death

    # --- Compound risk bonus (multiple family conditions) ---
    family_count = diabetes_family + bp_family + heart_family + cancer_family
    if family_count >= 2:
        score += 10
        factors.append("multiple family conditions compounding overall risk")

    return {"score": min(score, 100), "factors": factors}


def classify_risk(score: int) -> str:
    """Maps a numeric score to a risk level label."""
    if score >= 60:
        return "High"
    elif score >= 30:
        return "Medium"
    else:
        return "Low"


def generate_explanation(risk_level: str, factors: list, age: int,
                         family_details: dict | None = None) -> str:
    """Generates a plain-English explanation for the predicted risk."""
    base = f"Based on your age ({age}) and family medical history, "

    if not factors:
        return base + "you currently show no major hereditary risk indicators. Maintain a healthy lifestyle and get regular check-ups."

    # Build personalized context from family details
    details = family_details or {}
    personal_context = []
    for condition in ["diabetes", "bp", "heart", "cancer"]:
        d = details.get(condition, {})
        if not d:
            continue
        rel = (d.get("relationship") or "").replace("_", " ").lower()
        severity = (d.get("severity") or "").lower()
        status = "deceased" if d.get("deceased") else "alive"
        onset = d.get("age_of_onset")

        parts = []
        if rel:
            parts.append(f"your {rel}")
        else:
            parts.append("a family member")

        if onset:
            parts.append(f"diagnosed at age {onset}")

        if severity:
            parts.append(f"({severity} severity)")

        if d.get("deceased"):
            if d.get("cause_of_death"):
                parts.append("who passed away due to complications from this condition")
            else:
                parts.append(f"who is no longer with us")

        personal_context.append(" ".join(parts))

    factor_str = ", ".join(factors)

    if personal_context:
        context_sentence = "; ".join(personal_context) + "."
    else:
        context_sentence = ""

    if risk_level == "High":
        return (
            base +
            f"you have a HIGH risk of developing hereditary conditions. "
            f"Key contributing factors: {factor_str}. "
            + (f" Specifically, {context_sentence} " if context_sentence else "")
            + "We strongly recommend consulting a doctor for genetic counseling and preventive screening."
        )
    elif risk_level == "Medium":
        return (
            base +
            f"you have a MODERATE risk of hereditary conditions. "
            f"Contributing factors include: {factor_str}. "
            + (f" Specifically, {context_sentence} " if context_sentence else "")
            + "Consider lifestyle modifications, regular health monitoring, and discussing preventive steps with your doctor."
        )
    else:
        return (
            base +
            f"your hereditary risk appears LOW. "
            f"Minor factors noted: {factor_str}. "
            "Continue with regular health check-ups and maintain a balanced diet and active lifestyle."
        )


# ─────────────────────────────────────────────
# INPUT VALIDATION
# ─────────────────────────────────────────────

def validate_inputs(data: dict) -> tuple[bool, str]:
    """Returns (is_valid, error_message)."""
    required_fields = ["age", "diabetes_family", "bp_family", "heart_family"]

    for field in required_fields:
        if field not in data:
            return False, f"Missing required field: '{field}'"

    try:
        age = int(data["age"])
        if not (1 <= age <= 120):
            return False, "Age must be between 1 and 120."
    except (ValueError, TypeError):
        return False, "Age must be a valid integer."

    binary_fields = ["diabetes_family", "bp_family", "heart_family", "cancer_family"]
    for field in binary_fields:
        if field in data:
            if data[field] not in (0, 1, "0", "1", True, False):
                return False, f"Field '{field}' must be 0 or 1."

    return True, ""


# ─────────────────────────────────────────────
# API ENDPOINT
# ─────────────────────────────────────────────

@app.route("/predict", methods=["POST"])
def predict():
    """
    POST /predict
    Accepts JSON body and returns disease risk prediction.

    Example Input (basic):
    {
        "age": 52,
        "diabetes_family": 1,
        "bp_family": 1,
        "heart_family": 0,
        "cancer_family": 0
    }

    Example Input (with family details):
    {
        "age": 52,
        "diabetes_family": 1,
        "bp_family": 0,
        "heart_family": 1,
        "cancer_family": 0,
        "family_details": {
            "diabetes": {
                "relationship": "parent",
                "severity": "severe",
                "age_of_onset": 35,
                "duration": "10+",
                "deceased": false,
                "cause_of_death": false
            },
            "heart": {
                "relationship": "grandparent",
                "severity": "moderate",
                "age_of_onset": 58,
                "duration": "5-10",
                "deceased": true,
                "cause_of_death": true
            }
        }
    }

    Example Output:
    {
        "risk": "High",
        "score": 85,
        "explanation": "Based on your age (52) and family medical history, ..."
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    is_valid, error_msg = validate_inputs(data)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    # Parse inputs
    age             = int(data["age"])
    diabetes_family = int(data.get("diabetes_family", 0) or 0)
    bp_family       = int(data.get("bp_family", 0) or 0)
    heart_family    = int(data.get("heart_family", 0) or 0)
    cancer_family   = int(data.get("cancer_family", 0) or 0)

    # Parse detailed family history (optional, backward compatible)
    family_details = data.get("family_details", {})

    # Score and classify
    result      = calculate_risk_score(
        age, diabetes_family, bp_family, heart_family, cancer_family, family_details
    )
    score       = result["score"]
    factors     = result["factors"]
    risk_level  = classify_risk(score)
    explanation = generate_explanation(risk_level, factors, age, family_details)

    return jsonify({
        "risk": risk_level,
        "score": score,
        "explanation": explanation
    }), 200


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "GeneWise API is running ✅"}), 200


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("🧬 GeneWise API starting on http://localhost:5000")
    app.run(debug=True, port=5000)
