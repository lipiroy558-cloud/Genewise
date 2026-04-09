<<<<<<< HEAD
# 🧬 GeneWise — Disease Risk Predictor (Backend)

A minimal Flask + rule-based ML backend for predicting disease risk from family medical history.

---

## 📁 Project Structure

```
genewise/
├── app.py              ← Main Flask API
├── requirements.txt    ← Dependencies
├── test_genewise.py    ← Local test script
└── README.md
```

---

## 🚀 Step-by-Step Setup & Run

### 1. Prerequisites
Make sure Python 3.9+ is installed:
```bash
python --version
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Start the Flask server
```bash
python app.py
```
You should see:
```
🧬 GeneWise API starting on http://localhost:5000
```

---

## 📬 API Usage

### Endpoint
```
POST http://localhost:5000/predict
Content-Type: application/json
```

### Example Input
```json
{
    "age": 52,
    "diabetes_family": 1,
    "bp_family": 1,
    "heart_family": 0
}
```

### Example Output
```json
{
    "risk": "High",
    "explanation": "Based on your age (52) and family medical history, you have a HIGH risk of developing hereditary conditions. Key contributing factors: age between 45–59 (moderate risk bracket), family history of diabetes, family history of high blood pressure, multiple family conditions compounding overall risk. We strongly recommend consulting a doctor for genetic counseling and preventive screening."
}
```

---

## 🧪 Test with curl

**High risk case:**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"age": 62, "diabetes_family": 1, "bp_family": 1, "heart_family": 1}'
```

**Low risk case:**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"age": 25, "diabetes_family": 0, "bp_family": 0, "heart_family": 0}'
```

---

## 🧪 Run the Test Script (no curl needed)

In a separate terminal (with the venv active):
```bash
python test_genewise.py
```

This runs all 4 test cases directly against the logic AND (if the server is running) sends a live HTTP request.

---

## 📊 Risk Scoring Logic

| Factor                          | Points |
|---------------------------------|--------|
| Age 30–44                       | +10    |
| Age 45–59                       | +20    |
| Age 60+                         | +30    |
| Family history: Diabetes        | +25    |
| Family history: Blood Pressure  | +20    |
| Family history: Heart Disease   | +25    |
| 2+ family conditions (compound) | +10    |

| Score Range | Risk Level |
|-------------|------------|
| 0–29        | 🟢 Low     |
| 30–59       | 🟡 Medium  |
| 60+         | 🔴 High    |
=======
# Genewise — Disease Risk Prediction web App

Genewise is a web application that predicts disease risk using user inputs and basic rule-based logic. It includes a frontend interface and a Python Flask backend.

## Tech Stack
- HTML (Frontend)
- Python Flask (Backend)

## Features
- Interactive user input form
- Backend processing using Python Flask
- Rule-based disease risk prediction
- Displays prediction results to user
 
## How to Run
1. Install requirements:
   pip install -r requirements.txt

2. Run the app:
   python app.py

## Contributors
- Lipi Roy
- Rajat Chakrobarty
- Ranjana Shaw
>>>>>>> 8f2bc90ce030865a6e35c66455bbb889dfef28a8
