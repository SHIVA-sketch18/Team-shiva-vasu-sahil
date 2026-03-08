from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .ai_models import train_models, analyze_input

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
models = None

@app.on_event("startup")
async def startup_event():
    global models
    models = train_models()

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "result": None})

@app.post("/analyze", response_class=HTMLResponse)
async def analyze(request: Request, soil_ph: float = Form(...), area: float = Form(...), avg_temp: float = Form(...), avg_rainfall: float = Form(...), latitude: float = Form(...), longitude: float = Form(...)):
    features = {
        "soil_ph": soil_ph,
        "area": area,
        "avg_temp": avg_temp,
        "avg_rainfall": avg_rainfall,
        "latitude": latitude,
        "longitude": longitude
    }
    result = analyze_input(models, features)
    return templates.TemplateResponse("index.html", {"request": request, "result": result, "input": features})
