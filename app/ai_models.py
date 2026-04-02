import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression
from .gemini_client import enhance_with_gemini

def generate_synthetic_data(n=1000):
    np.random.seed(0)
    soil_ph = np.random.uniform(4.5, 8.5, n)
    avg_temp = np.random.uniform(10, 35, n)
    avg_rainfall = np.random.uniform(0, 300, n)
    area = np.random.uniform(0.2, 50, n)
    latitude = np.random.uniform(-90, 90, n)
    longitude = np.random.uniform(-180, 180, n)
    features = pd.DataFrame({
        "soil_ph": soil_ph,
        "avg_temp": avg_temp,
        "avg_rainfall": avg_rainfall,
        "area": area,
        "latitude": latitude,
        "longitude": longitude
    })
    crops = []
    for p, t, r in zip(soil_ph, avg_temp, avg_rainfall):
        if (p > 6 and t > 20 and r > 100):
            crops.append("Rice")
        elif (p > 5 and t > 18 and r < 100):
            crops.append("Wheat")
        elif (t > 25 and r < 80):
            crops.append("Millet")
        else:
            crops.append("Maize")
    yields = 0.5 * area + 0.1 * avg_rainfall + 0.2 * avg_temp + np.random.normal(0, 2, n)
    return features, np.array(crops), yields

def train_models():
    X, y_crop, y_yield = generate_synthetic_data()
    clf = RandomForestClassifier(n_estimators=50, random_state=0)
    clf.fit(X, y_crop)
    reg = LinearRegression()
    reg.fit(X, y_yield)
    return {"crop_clf": clf, "yield_reg": reg}

def irrigation_advice(features):
    r = features["avg_rainfall"]
    ph = features["soil_ph"]
    if r < 30:
        irrigation = "Frequent irrigation recommended (low rainfall)."
    elif r < 100:
        irrigation = "Moderate irrigation should suffice."
    else:
        irrigation = "Irrigation not required frequently (high rainfall)."
    if ph < 5.5:
        irrigation += " Consider liming to raise soil pH."
    return irrigation

def weather_insights(features):
    t = features["avg_temp"]
    r = features["avg_rainfall"]
    w = "Temperature within normal range."
    if t > 30:
        w = "High temperature risk; consider heat-tolerant varieties."
    if r < 20:
        w += " Drought-like conditions possible."
    return {"summary": w, "expected_rainfall_mm": r}

def analyze_input(models, features):
    X = np.array([[features["soil_ph"], features["avg_temp"], features["avg_rainfall"], features["area"], features["latitude"], features["longitude"]]])
    crop = models["crop_clf"].predict(X)[0]
    probs = dict(zip(models["crop_clf"].classes_, models["crop_clf"].predict_proba(X)[0]))
    predicted_yield = float(models["yield_reg"].predict(X)[0])
    irrigation = irrigation_advice(features)
    weather = weather_insights(features)
    result = {"recommended_crop": crop, "crop_probs": probs, "predicted_yield": round(predicted_yield, 2), "irrigation_advice": irrigation, "weather_insights": weather}

    # If a Gemini API key is present in environment, call enhancement placeholder.
    api_key = os.environ.get('GEMINI_API_KEY')
    if api_key:
        try:
            result = enhance_with_gemini(api_key, features, result)
        except Exception:
            # fail-safe: return baseline result if enhancement fails
            pass

    return result
