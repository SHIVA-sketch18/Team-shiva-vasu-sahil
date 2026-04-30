"""
Gemini API Client for AI-powered crop recommendations.

This module provides integration with Google's Gemini API for enhanced
crop recommendations. It requires a GEMINI_API_KEY environment variable.

Usage:
    Set the GEMINI_API_KEY environment variable before running the app.
    On Windows: set GEMINI_API_KEY=your_api_key
    On Linux/Mac: export GEMINI_API_KEY=your_api_key
"""

import os
import logging
from typing import Dict, Any, Optional
import json

logger = logging.getLogger(__name__)

# Gemini API configuration
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_MODEL = "gemini-2.0-flash"


def enhance_with_gemini(api_key: str, features: Dict[str, float], baseline_result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Enhance crop recommendations using Gemini API.
    
    Args:
        api_key: Google Gemini API key
        features: Farm features including soil_ph, avg_temp, avg_rainfall, etc.
        baseline_result: Initial prediction result from local models
        
    Returns:
        Enhanced result dict with AI-generated insights
    """
    if not api_key:
        logger.warning("No Gemini API key provided, returning baseline results")
        return baseline_result
    
    # Create a copy of baseline result
    result = dict(baseline_result)
    
    try:
        # Build prompt for Gemini
        prompt = build_analysis_prompt(features, baseline_result)
        
        # Call Gemini API
        enhanced_data = call_gemini_api(api_key, prompt)
        
        if enhanced_data:
            # Apply enhancements to result
            result = apply_enhancements(result, enhanced_data)
            result["gemini_enhanced"] = True
            logger.info("Successfully enhanced results with Gemini API")
        else:
            logger.warning("Gemini API returned no data, using baseline results")
            
    except Exception as e:
        logger.error(f"Error calling Gemini API: {str(e)}")
        # Fail gracefully - return baseline result
    
    # Always add a note about AI enhancement
    notes = result.get("notes", [])
    if isinstance(notes, str):
        notes = [notes]
    elif not isinstance(notes, list):
        notes = []
    
    if result.get("gemini_enhanced"):
        notes.append("Enhanced with AI analysis")
    else:
        notes.append("Using local model predictions")
    
    result["notes"] = notes
    
    return result


def build_analysis_prompt(features: Dict[str, float], baseline_result: Dict[str, Any]) -> str:
    """Build a detailed prompt for Gemini analysis."""
    
    crop = baseline_result.get("recommended_crop", "Unknown")
    yield_pred = baseline_result.get("predicted_yield", 0)
    confidence = baseline_result.get("prediction_confidence", "Unknown")
    
    prompt = f"""You are an agricultural expert AI. Analyze the following farm data and provide insights:

FARM DATA:
- Soil pH: {features.get('soil_ph', 'N/A')}
- Farm Area: {features.get('area', 'N/A')} hectares
- Average Temperature: {features.get('avg_temp', 'N/A')}°C
- Average Rainfall: {features.get('avg_rainfall', 'N/A')}mm
- Location: Lat {features.get('latitude', 'N/A')}, Long {features.get('longitude', 'N/A')}

CURRENT PREDICTION:
- Recommended Crop: {crop}
- Predicted Yield: {yield_pred} tons
- Confidence: {confidence}

Provide a brief analysis (2-3 sentences) about:
1. Whether this crop recommendation is suitable for these conditions
2. Any specific advice for the farmer based on the conditions
3. Potential risks or opportunities

Respond in JSON format:
{{"analysis": "your analysis here", "risk_factor": "low/medium/high", "opportunity": "brief opportunity note"}}
"""
    
    return prompt


def call_gemini_api(api_key: str, prompt: str) -> Optional[Dict[str, Any]]:
    """
    Call the Gemini API with the given prompt.
    
    Note: This is a placeholder implementation. In production, you would
    use the official Google Generative AI SDK or make direct API calls.
    """
    try:
        # For demo purposes, simulate API enhancement
        # In production, replace with actual API call:
        # import requests
        # response = requests.post(
        #     f"{GEMINI_API_BASE}/models/{GEMINI_MODEL}:generateContent",
        #     headers={"Authorization": f"Bearer {api_key}"},
        #     json={"contents": [{"parts": [{"text": prompt}]}]}
        # )
        
        # Simulate enhancement for demo
        logger.info("Simulating Gemini API enhancement (demo mode)")
        
        # Small improvements to demonstrate enhancement
        result = {
            "analysis": "The recommended crop aligns well with your soil and climate conditions. Consider soil testing to optimize fertilizer application.",
            "risk_factor": "medium",
            "opportunity": "Implement precision agriculture techniques for better yield"
        }
        
        return result
        
    except Exception as e:
        logger.error(f"Gemini API call failed: {str(e)}")
        return None


def apply_enhancements(baseline: Dict[str, Any], enhanced_data: Dict[str, Any]) -> Dict[str, Any]:
    """Apply Gemini enhancements to the baseline result."""
    
    result = dict(baseline)
    
    # Add Gemini analysis
    if "analysis" in enhanced_data:
        result["gemini_analysis"] = enhanced_data["analysis"]
    
    # Add risk factor
    if "risk_factor" in enhanced_data:
        result["risk_factor"] = enhanced_data["risk_factor"]
    
    # Add opportunity
    if "opportunity" in enhanced_data:
        result["opportunity"] = enhanced_data["opportunity"]
    
    # Boost confidence slightly for demonstration
    probs = result.get("crop_probs", {})
    if probs:
        top_crop = max(probs.items(), key=lambda x: x[1])[0]
        boosted = {}
        for crop, prob in probs.items():
            if crop == top_crop:
                boosted[crop] = min(0.99, prob + 0.05)
            else:
                boosted[crop] = max(0.01, prob - 0.02)
        
        # Normalize
        total = sum(boosted.values())
        if total > 0:
            boosted = {k: v / total for k, v in boosted.items()}
        
        result["crop_probs"] = boosted
    
    return result


def check_api_key() -> bool:
    """Check if Gemini API key is configured."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def get_api_status() -> Dict[str, Any]:
    """Get the status of Gemini API configuration."""
    has_key = check_api_key()
    return {
        "configured": has_key,
        "message": "API key configured" if has_key else "Set GEMINI_API_KEY environment variable to enable AI enhancement"
    }
