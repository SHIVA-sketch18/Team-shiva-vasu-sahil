import os
import logging
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression
from typing import Dict, Any, List, Tuple

# Configure logging
logger = logging.getLogger(__name__)

# Import Gemini client
try:
    from .gemini_client import enhance_with_gemini
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("Gemini client not available")

def generate_synthetic_data(n: int = 1000) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """Generate synthetic training data for crop prediction."""
    np.random.seed(42)  # Reproducible seed
    
    # Generate features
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
    
    # Generate crop labels based on conditions
    crops = []
    for p, t, r in zip(soil_ph, avg_temp, avg_rainfall):
        if p > 6 and t > 20 and r > 100:
            crops.append("Rice")
        elif p > 5 and t > 18 and r < 100:
            crops.append("Wheat")
        elif t > 25 and r < 80:
            crops.append("Millet")
        else:
            crops.append("Maize")
    
    # Generate yield values
    yields = 0.5 * area + 0.1 * avg_rainfall + 0.2 * avg_temp + np.random.normal(0, 2, n)
    
    return features, np.array(crops), yields


def train_models() -> Dict[str, Any]:
    """Train and return the ML models."""
    try:
        logger.info("Training AI models...")
        X, y_crop, y_yield = generate_synthetic_data(1000)
        
        # Train crop classifier
        clf = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        clf.fit(X, y_crop)
        
        # Train yield regressor
        reg = LinearRegression()
        reg.fit(X, y_yield)
        
        logger.info("Models trained successfully")
        return {"crop_clf": clf, "yield_reg": reg}
    except Exception as e:
        logger.error(f"Error training models: {str(e)}")
        raise


def irrigation_advice(features: Dict[str, float]) -> str:
    """Generate irrigation advice based on rainfall and soil pH."""
    r = features.get("avg_rainfall", 0)
    ph = features.get("soil_ph", 7.0)
    
    if r < 30:
        irrigation = "Frequent irrigation recommended (low rainfall)."
    elif r < 100:
        irrigation = "Moderate irrigation should suffice."
    else:
        irrigation = "Irrigation not required frequently (high rainfall)."
    
    if ph < 5.5:
        irrigation += " Consider liming to raise soil pH."
    elif ph > 8.0:
        irrigation += " Monitor soil salinity with high pH."
    
    return irrigation


def weather_insights(features: Dict[str, float]) -> Dict[str, Any]:
    """Generate weather insights based on temperature and rainfall."""
    t = features.get("avg_temp", 20)
    r = features.get("avg_rainfall", 50)
    
    w = "Temperature within normal range."
    if t > 30:
        w = "High temperature risk; consider heat-tolerant varieties."
    elif t < 15:
        w = "Cool temperatures; choose cold-tolerant cultivars."
    
    if r < 20:
        w += " Drought-like conditions possible."
    elif r > 200:
        w += " Flood risk high; improve drainage."
    
    return {"summary": w, "expected_rainfall_mm": round(r, 1)}


def make_suggestion(title: str, detail: str, requirement: str, score: float) -> Dict[str, Any]:
    """Create a suggestion object with confidence level."""
    score = max(0.25, min(score, 0.98))
    
    if score >= 0.8:
        confidence = "High"
    elif score >= 0.6:
        confidence = "Medium"
    else:
        confidence = "Low"
    
    return {
        "title": title,
        "detail": detail,
        "requirement": requirement,
        "probability": round(score * 100, 1),
        "confidence": confidence
    }


def generate_ai_suggestions(features: Dict[str, float], result: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Generate AI-powered suggestions based on farm features."""
    suggestions = []
    
    p = features.get("soil_ph", 7.0)
    t = features.get("avg_temp", 20)
    r = features.get("avg_rainfall", 50)
    area = features.get("area", 1.0)
    crop = result.get("recommended_crop", "")
    
    # Soil pH suggestions
    if p < 5.5:
        suggestions.append(make_suggestion(
            "Improve soil acidity",
            "Low soil pH limits nutrient uptake. Raising pH with lime will support healthier root growth.",
            "Apply agricultural lime and retest soil in 4-6 weeks.",
            0.85 if p >= 4.8 else 0.7
        ))
    elif p > 7.5:
        suggestions.append(make_suggestion(
            "Balance alkaline soil",
            "High pH can lock up micronutrients. Sulfur or organic matter will help restore balance.",
            "Add sulfur amendments or composted organic matter.",
            0.75 if p <= 8.2 else 0.6
        ))
    else:
        suggestions.append(make_suggestion(
            "Maintain soil health",
            "Soil pH is in a good range, so focus on consistent fertility and crop rotation.",
            "Continue regular soil tests and balanced fertilization.",
            0.9
        ))
    
    # Rainfall suggestions
    if r < 60:
        suggestions.append(make_suggestion(
            "Conserve water",
            "Low rainfall means moisture retention is critical. Mulch and drip irrigation reduce waste.",
            "Install drip irrigation and apply organic mulch.",
            0.8 if r >= 30 else 0.65
        ))
    elif r > 190:
        suggestions.append(make_suggestion(
            "Reduce waterlogging",
            "Very high rainfall increases root disease risk. Raised beds and drainage protect crops.",
            "Build raised beds and diversion trenches.",
            0.78 if r <= 240 else 0.6
        ))
    else:
        suggestions.append(make_suggestion(
            "Monitor rainfall",
            "Rainfall is moderate. Regular checks let you adapt irrigation and protect crop health.",
            "Use simple weather monitoring and field inspections.",
            0.88
        ))
    
    # Crop-specific suggestions
    if crop == "Rice":
        suggestions.append(make_suggestion(
            "Save water with rice",
            "Alternate wetting and drying conserves water and lowers methane emissions.",
            "Adopt alternate wetting and drying cycles.",
            0.82
        ))
    elif crop == "Wheat":
        suggestions.append(make_suggestion(
            "Optimize nitrogen use",
            "Splitting nitrogen applications improves protein and yield for wheat.",
            "Split fertilizer into two timed applications.",
            0.8
        ))
    elif crop == "Millet":
        suggestions.append(make_suggestion(
            "Enhance crop resilience",
            "Early planting under mild stress helps millet establish strong roots.",
            "Plant early and follow light-stress management.",
            0.76
        ))
    elif crop == "Maize":
        suggestions.append(make_suggestion(
            "Strengthen crop rotation",
            "Maize benefits from legume rotation, which rebuilds soil nitrogen and limits pests.",
            "Rotate maize with legumes like beans or lentils.",
            0.78
        ))
    
    # Weather-related pest suggestions
    if t > 28 and r < 100:
        suggestions.append(make_suggestion(
            "Watch pest pressure",
            "Warm, dry conditions can increase pests. Early scouting prevents larger outbreaks.",
            "Inspect for stem borers and aphids weekly.",
            0.7
        ))
    
    # Farm size suggestions
    if area >= 10:
        suggestions.append(make_suggestion(
            "Use zonal management",
            "Large fields gain from sensors or drones that track variability across zones.",
            "Deploy drones or IoT soil sensors for targeted inputs.",
            0.72
        ))
    else:
        suggestions.append(make_suggestion(
            "Focus on precision",
            "Smaller farms often benefit most from careful monitoring and input control.",
            "Keep tighter records and act on small-field observations.",
            0.84
        ))
    
    # General suggestion
    suggestions.append(make_suggestion(
        "Track digital farm data",
        "Recording inputs and outcomes helps AI learn from your farm over time.",
        "Keep a digital farm log of planting, inputs, and yields.",
        0.9
    ))
    
    return suggestions


def crop_suitability_insights(features: Dict[str, float], result: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Generate detailed crop suitability insights."""
    insights = []
    p = features.get("soil_ph", 7.0)
    t = features.get("avg_temp", 20)
    r = features.get("avg_rainfall", 50)
    
    crop_probs = result.get("crop_probs", {})
    recommended = result.get("recommended_crop", "")
    
    crop_info = {
        "Rice": ("Rice prefers wetter conditions, so it is less suited if rainfall or drainage are not optimal.", 
                 "Consider rice only if you can manage water and flooded-field techniques."),
        "Wheat": ("Wheat performs best in cooler, moderately rainy seasons. Heat or very heavy rainfall can reduce its suitability.",
                  "Wheat is weaker here if temperatures are high or if moisture is not stable."),
        "Millet": ("Millet is drought-tolerant but may be less ideal if your site is too humid or nutrient-poor.",
                   "Choose millet when heat and light stress are predictable, otherwise its yield may fall behind."),
        "Maize": ("Maize is versatile, but low soil pH, low rainfall or extreme temperatures can make it a less reliable choice.",
                  "Use maize when soil and water are managed carefully, or prefer the top recommendation instead.")
    }
    
    for crop, prob in crop_probs.items():
        score = round(prob * 100, 1)
        reason, note = crop_info.get(crop, ("No specific data available.", ""))
        
        if crop == recommended:
            reason = "This crop is the best match for your current soil, weather, and area profile."
            note = "High probability indicates a strong fit with current farm conditions."
        
        insights.append({
            "name": crop,
            "probability": score,
            "reason": reason,
            "note": note
        })
    
    return insights


def prediction_confidence(probs: Dict[str, float]) -> str:
    """Calculate prediction confidence level."""
    if not probs:
        return "Unknown"
    
    top_prob = max(probs.values())
    
    if top_prob > 0.85:
        return "High"
    if top_prob > 0.65:
        return "Medium"
    return "Low"


def analyze_input(models: Dict[str, Any], features: Dict[str, float]) -> Dict[str, Any]:
    """Analyze input features and return crop recommendations."""
    try:
        # Validate input features
        required_fields = ["soil_ph", "avg_temp", "avg_rainfall", "area", "latitude", "longitude"]
        for field in required_fields:
            if field not in features:
                raise ValueError(f"Missing required field: {field}")
        
        # Prepare input array
        X = np.array([[
            features["soil_ph"],
            features["avg_temp"],
            features["avg_rainfall"],
            features["area"],
            features["latitude"],
            features["longitude"]
        ]])
        
        # Get predictions
        crop = models["crop_clf"].predict(X)[0]
        probs = dict(zip(models["crop_clf"].classes_, models["crop_clf"].predict_proba(X)[0]))
        predicted_yield = float(models["yield_reg"].predict(X)[0])
        
        # Ensure non-negative yield
        predicted_yield = max(0, predicted_yield)
        
        # Generate insights
        irrigation = irrigation_advice(features)
        weather = weather_insights(features)
        confidence = prediction_confidence(probs)
        
        result = {
            "recommended_crop": crop,
            "crop_probs": probs,
            "predicted_yield": round(predicted_yield, 2),
            "irrigation_advice": irrigation,
            "weather_insights": weather,
            "prediction_confidence": confidence,
        }
        
        # Generate AI suggestions
        result["ai_suggestions"] = generate_ai_suggestions(features, result)
        result["crop_insights"] = crop_suitability_insights(features, result)
        
        # Try Gemini enhancement if API key is available
        if GEMINI_AVAILABLE:
            api_key = os.environ.get('GEMINI_API_KEY')
            if api_key:
                try:
                    result = enhance_with_gemini(api_key, features, result)
                except Exception as e:
                    logger.warning(f"Gemini enhancement failed: {str(e)}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error in analyze_input: {str(e)}")
        raise
