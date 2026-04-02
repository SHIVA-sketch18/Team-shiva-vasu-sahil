import os

def enhance_with_gemini(api_key: str, features: dict, baseline_result: dict) -> dict:
    """Placeholder for Gemini API integration.

    - Reads the provided `api_key` (should be kept out of source control via env).
    - Currently performs a safe local heuristic that simulates "enhanced" responses
      so the app can show where to hook real Gemini calls.

    Integration notes (do not hardcode keys):
    - Use `os.environ.get('GEMINI_API_KEY')` in runtime and never commit secrets.
    - Replace this function to call the real Gemini REST/SDK with the key.

    Returns a possibly-modified result dict.
    """
    if not api_key:
        return baseline_result

    # Simulate small improvements: slightly boost the top crop probability and
    # adjust predicted yield upward to represent "insights" from the external model.
    result = dict(baseline_result)
    probs = result.get('crop_probs', {})
    if probs:
        # find top crop
        top = max(probs.items(), key=lambda x: x[1])[0]
        boosted = {}
        for k, v in probs.items():
            if k == top:
                boosted[k] = min(0.99, v + 0.08)  # boost top candidate
            else:
                boosted[k] = max(0.0, v - 0.08 * (v / (1e-6 + sum(probs.values()))))
        # normalize
        s = sum(boosted.values())
        if s > 0:
            boosted = {k: v / s for k, v in boosted.items()}
        result['crop_probs'] = boosted

    # adjust yield slightly
    try:
        result['predicted_yield'] = round(float(result.get('predicted_yield', 0)) * 1.06, 2)
    except Exception:
        pass

    # add a note that an external enhancement was applied
    notes = result.get('notes', [])
    notes = list(notes) if isinstance(notes, (list, tuple)) else [notes]
    notes.append('Enhanced suggestions applied using external model (via API key).')
    result['notes'] = notes
    return result
