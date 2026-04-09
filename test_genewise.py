"""
GeneWise - Local Test Script
Run this file to test the prediction logic directly (no server needed).
Also includes an HTTP test using requests if the Flask server is running.
"""

# ── Direct logic test (no server required) ────────────────────────────────────
from app import calculate_risk_score, classify_risk, generate_explanation

test_cases = [
    {"age": 25, "diabetes_family": 0, "bp_family": 0, "heart_family": 0, "label": "Young, no family history"},
    {"age": 45, "diabetes_family": 1, "bp_family": 0, "heart_family": 0, "label": "Middle-aged, diabetic family"},
    {"age": 55, "diabetes_family": 1, "bp_family": 1, "heart_family": 0, "label": "Older, two family conditions"},
    {"age": 62, "diabetes_family": 1, "bp_family": 1, "heart_family": 1, "label": "Senior, all three conditions"},
]

print("=" * 60)
print("  GeneWise — Direct Logic Test")
print("=" * 60)

for case in test_cases:
    result     = calculate_risk_score(case["age"], case["diabetes_family"], case["bp_family"], case["heart_family"])
    risk       = classify_risk(result["score"])
    explanation = generate_explanation(risk, result["factors"], case["age"])

    print(f"\n📋 Case: {case['label']}")
    print(f"   Score      : {result['score']}")
    print(f"   Risk Level : {risk}")
    print(f"   Explanation: {explanation}")

print("\n" + "=" * 60)


# ── HTTP test (requires Flask server to be running on port 5000) ──────────────
try:
    import requests

    print("\n🌐 HTTP Test (Flask server on localhost:5000)")
    print("=" * 60)

    payload = {
        "age": 52,
        "diabetes_family": 1,
        "bp_family": 1,
        "heart_family": 0
    }

    response = requests.post("http://localhost:5000/predict", json=payload, timeout=3)
    print(f"   Status : {response.status_code}")
    print(f"   Output : {response.json()}")

except Exception as e:
    print(f"\n⚠️  HTTP test skipped (start Flask server first): {e}")
