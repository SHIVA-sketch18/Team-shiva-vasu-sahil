Precision Farming Intelligence Platform (Web + AI Only)

Quick start (Windows):

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # or Activate.bat
```

2. Install requirements

```powershell
pip install -r requirements.txt
```

3. Run the app

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

4. Open http://127.0.0.1:8000 in your browser

What this scaffold provides:
- FastAPI backend with `/` form and `/analyze` POST
- Lightweight AI modules that train on synthetic data at startup
- Rule-based irrigation advice and simple weather insights

Next steps you might want:
- Replace synthetic models with real datasets and trained models
- Add auth, persistence, geospatial weather API integration
- Build a richer frontend SPA
