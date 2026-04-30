# 🌾 Precision Farming Intelligence

AI-powered crop recommendation and yield prediction system for sustainable agriculture.

## Features

- **Crop Recommendation**: ML-based predictions for Rice, Wheat, Millet, and Maize
- **Yield Prediction**: Estimate expected harvest based on farm conditions
- **Irrigation Advice**: Smart water management recommendations
- **Weather Insights**: Temperature and rainfall analysis
- **AI Suggestions**: Personalized farming tips based on your conditions
- **User Authentication**: Secure login and registration system

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   cd "your-project-folder"
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   copy .env.example .env
   # Edit .env with your settings
   ```

5. **Run the application**
   ```bash
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

   Or use the startup script:
   ```bash
   start.bat
   ```

6. **Open in browser**
   - Navigate to: http://localhost:8000
   - Login: `farmer` / `seed123`

## Configuration

### Environment Variables

Create a `.env` file from `.env.example`:

| Variable | Description | Default |
|----------|-------------|---------|
| `SESSION_SECRET_KEY` | Secret key for sessions | dev key |
| `GEMINI_API_KEY` | Google Gemini API for AI enhancement | (optional) |
| `HOST` | Server host | 0.0.0.0 |
| `PORT` | Server port | 8000 |
| `DEBUG` | Debug mode | false |

### Gemini API (Optional)

For AI-enhanced results:

1. Get an API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Add it to your `.env` file:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

## Project Structure

```
mini project/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application
│   ├── ai_models.py     # ML models and prediction logic
│   ├── gemini_client.py # Gemini API integration
│   ├── static/
│   │   └── style.css    # Styling
│   └── templates/
│       ├── index.html   # Main page
│       └── login.html  # Authentication page
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
├── start.bat           # Windows startup script
└── README.md           # This file
```

## Usage

### Login Credentials

- **Demo User**: `farmer` / `seed123`
- **Admin**: `admin` / `admin123`

### Input Parameters

| Field | Range | Description |
|-------|-------|-------------|
| Soil pH | 0-14 | Soil acidity (7 = neutral) |
| Area | >0 | Farm size in hectares |
| Avg Temperature | -20 to 60°C | Expected average |
| Avg Rainfall | ≥0 | Annual rainfall in mm |
| Latitude | -90 to 90 | Farm latitude |
| Longitude | -180 to 180 | Farm longitude |

## Deployment

### Production Checklist

- [ ] Set `SESSION_SECRET_KEY` in `.env`
- [ ] Configure `CORS_ORIGINS` for your domain
- [ ] Set `DEBUG=false`
- [ ] Use a production database (not in-memory)
- [ ] Set up reverse proxy (nginx)
- [ ] Enable HTTPS/SSL

### Example Production Command

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Technology Stack

- **Backend**: FastAPI
- **ML**: scikit-learn (RandomForest, LinearRegression)
- **Frontend**: HTML, CSS, JavaScript
- **Templating**: Jinja2

## License

MIT License

## Authors

Team: shiva, vasu, sahil
