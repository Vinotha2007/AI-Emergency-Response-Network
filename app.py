from flask import Flask, render_template, request
from datetime import datetime
import joblib
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from geopy.distance import geodesic
import random

app = Flask(__name__)

# Load model
model = joblib.load("model.pkl")

# Load dataset
data = pd.read_csv("emergency_dataset.csv")

# Label encoders
label_encoders = {}

columns = [
    "Emergency_Type",
    "Injury_Level",
    "Location",
    "Time_of_Day"
]

for col in columns:
    le = LabelEncoder()
    le.fit(data[col])
    label_encoders[col] = le

severity_decoder = LabelEncoder()
severity_decoder.fit(data["Severity"])

# Sample hospitals
hospitals = {
    "Apollo Hospital": (13.0827, 80.2707),
    "Government Hospital": (13.0067, 80.2206),
    "Cauvery Hospital": (13.0418, 80.2337)
}


def nearest_hospital(user_lat, user_lon):
    nearest = ""
    min_distance = 999999

    user = (user_lat, user_lon)

    for hospital, location in hospitals.items():
        distance = geodesic(user, location).km

        if distance < min_distance:
            min_distance = distance
            nearest = hospital

    return nearest


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    emergency = request.form["Emergency_Type"]
    people = int(request.form["People_Affected"])
    injury = request.form["Injury_Level"]
    delay = int(request.form["Delay_Min"])
    location = request.form["Location"]
    time = request.form["Time_of_Day"]
    

    latitude = request.form.get("Latitude")
    longitude = request.form.get("Longitude")

    if latitude == "" or longitude == "":
        latitude = 13.0827
        longitude = 80.2707
    else:
        latitude = float(latitude)
        longitude = float(longitude)

    input_data = pd.DataFrame([[
        label_encoders["Emergency_Type"].transform([emergency])[0],
        people,
        label_encoders["Injury_Level"].transform([injury])[0],
        delay,
        label_encoders["Location"].transform([location])[0],
        label_encoders["Time_of_Day"].transform([time])[0]
    ]])

    prediction = model.predict(input_data)

    result = severity_decoder.inverse_transform(prediction)[0]

    hospital = nearest_hospital(latitude, longitude)

    # Case ID
    case_id = f"ERN-2026-{random.randint(1000,9999)}"
    timestamp = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    # Risk Score
    risk_score = 0

    if injury == "High":
        risk_score += 40
    elif injury == "Medium":
        risk_score += 20
    else:
        risk_score += 10

    if people > 10:
        risk_score += 30
    elif people > 5:
        risk_score += 20
    else:
        risk_score += 10

    if emergency in [
        "Flood",
        "Fire",
        "Earthquake",
        "Building Collapse",
        "Chemical Spill"
    ]:
        risk_score += 20

    if delay < 5:
        risk_score += 10

    risk_score = min(risk_score, 100)

    # Threat Level
    if risk_score >= 80:
        threat_level = "Extreme"
    elif risk_score >= 50:
        threat_level = "High"
    else:
        threat_level = "Moderate"
        # Safety Tips
    tips = ""

    if emergency == "Flood":
        tips = """
Move to higher ground immediately.
Avoid walking through floodwater.
Keep emergency supplies ready.
"""

    elif emergency == "Fire":
        tips = """
Evacuate immediately.
Use stairs, not elevators.
Call emergency services.
"""

    elif emergency == "Earthquake":
        tips = """
Drop, Cover and Hold.
Stay away from windows.
Move to open areas after shaking stops.
"""

    elif emergency == "Road Accident" or emergency == "Accident":
        tips = """
Check for injuries.
Call emergency services.
Do not move seriously injured victims.
"""

    elif emergency == "Medical Emergency":
        tips = """
Stay calm.
Monitor breathing and pulse.
Seek immediate medical attention.
"""

    else:
        tips = """
Follow emergency instructions.
Stay calm and seek assistance.
"""
    # Estimated Response Time

    if location == "Urban":
        response_time = "5 - 10 Minutes"

    elif location == "Highway":
        response_time = "8 - 12 Minutes"

    elif location == "Rural":
        response_time = "15 - 25 Minutes"

    elif location == "Home":
        response_time = "6 - 10 Minutes"

    elif location == "School":
        response_time = "5 - 8 Minutes"

    else:
        response_time = "10 - 15 Minutes"

    # Recommendation
    if result == "Critical":
        recommendation = "Dispatch ambulance immediately."
        contact = "Call Emergency : 108"

    elif result == "Medium":
        recommendation = "Prepare emergency support."
        contact = "Nearby support recommended"

    else:
        recommendation = "Basic assistance recommended."
        contact = "Monitor situation"

    return render_template(
        "index.html",
        prediction=result,
        recommendation=recommendation,
        hospital=hospital,
        contact=contact,
        case_id=case_id,
        risk_score=risk_score,
        threat_level=threat_level,
        tips=tips,
        response_time=response_time,
        timestamp=timestamp
    )


if __name__ == "__main__":
    app.run(debug=True)
    