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

def calculate_risk_score(age: int, diabetes_family: int, bp_family: int, heart_family: int) -> dict:
    """
    Rule-based scoring model.
    Returns a score (0–100) and contributing factors for explanation.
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
    if diabetes_family:
        score += 25
        factors.append("family history of diabetes")

    if bp_family:
        score += 20
        factors.append("family history of high blood pressure")

    if heart_family:
        score += 25
        factors.append("family history of heart disease")

    # --- Compound risk bonus (multiple family conditions) ---
    family_count = diabetes_family + bp_family + heart_family
    if family_count >= 2:
        score += 10
        factors.append("multiple family conditions compounding overall risk")

    return {"score": score, "factors": factors}


def classify_risk(score: int) -> str:
    """Maps a numeric score to a risk level label."""
    if score >= 60:
        return "High"
    elif score >= 30:
        return "Medium"
    else:
        return "Low"


def generate_explanation(risk_level: str, factors: list, age: int) -> str:
    """Generates a plain-English explanation for the predicted risk."""
    base = f"Based on your age ({age}) and family medical history, "

    if not factors:
        return base + "you currently show no major hereditary risk indicators. Maintain a healthy lifestyle and get regular check-ups."

    factor_str = ", ".join(factors)

    if risk_level == "High":
        return (
            base +
            f"you have a HIGH risk of developing hereditary conditions. "
            f"Key contributing factors: {factor_str}. "
            "We strongly recommend consulting a doctor for genetic counseling and preventive screening."
        )
    elif risk_level == "Medium":
        return (
            base +
            f"you have a MODERATE risk of hereditary conditions. "
            f"Contributing factors include: {factor_str}. "
            "Consider lifestyle modifications, regular health monitoring, and discussing preventive steps with your doctor."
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

    binary_fields = ["diabetes_family", "bp_family", "heart_family"]
    for field in binary_fields:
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

    Example Input:
    {
        "age": 52,
        "diabetes_family": 1,
        "bp_family": 1,
        "heart_family": 0
    }

    Example Output:
    {
        "risk": "High",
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
    diabetes_family = int(data["diabetes_family"])
    bp_family       = int(data["bp_family"])
    heart_family    = int(data["heart_family"])

    # Score and classify
    result      = calculate_risk_score(age, diabetes_family, bp_family, heart_family)
    score       = result["score"]
    factors     = result["factors"]
    risk_level  = classify_risk(score)
    explanation = generate_explanation(risk_level, factors, age)

    return jsonify({
        "risk": risk_level,
        "explanation": explanation
    }), 200


@app.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "GeneWise API is running ✅"}), 200


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("🧬 GeneWise API starting on http://localhost:5000")
    app.run(debug=True, port=5000)
