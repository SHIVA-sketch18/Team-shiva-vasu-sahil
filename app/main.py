from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from contextlib import asynccontextmanager
import os
import logging
from functools import lru_cache

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import AI models
from .ai_models import train_models, analyze_input

# Application lifespan manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting application...")
    app.state.models = train_models()
    logger.info("AI models loaded successfully")
    yield
    # Shutdown
    logger.info("Shutting down application...")
    app.state.models = None

app = FastAPI(
    title="Precision Farming Intelligence",
    description="AI-powered crop recommendation and yield prediction system",
    version="1.0.0",
    lifespan=lifespan
)

# Security: Use environment variable for secret key
SECRET_KEY = os.environ.get("SESSION_SECRET_KEY", "dev-secret-key-change-in-production")
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)

# CORS middleware for API access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# In-memory user storage (use database in production)
fake_users = {"farmer": "seed123", "admin": "admin123"}

def get_current_user(request: Request):
    return request.session.get("user")

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "models_loaded": app.state.models is not None}

# Root redirect
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "result": None,
        "user": get_current_user(request)
    })

# Auth page
@app.get("/auth", response_class=HTMLResponse)
async def auth_page(request: Request):
    return templates.TemplateResponse("login.html", {
        "request": request,
        "login_error": None,
        "register_error": None,
        "register_success": None
    })

# Login page
@app.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {
        "request": request,
        "login_error": None,
        "register_error": None,
        "register_success": None
    })

# Login handler
@app.post("/login")
async def login_post(request: Request, username: str = Form(...), password: str = Form(...)):
    try:
        if username in fake_users and fake_users[username] == password:
            request.session["user"] = username
            logger.info(f"User {username} logged in successfully")
            return RedirectResponse(url="/", status_code=303)
        
        logger.warning(f"Failed login attempt for user: {username}")
        return templates.TemplateResponse("login.html", {
            "request": request,
            "login_error": "Invalid username or password.",
            "register_error": None,
            "register_success": None
        })
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return templates.TemplateResponse("login.html", {
            "request": request,
            "login_error": "An error occurred. Please try again.",
            "register_error": None,
            "register_success": None
        })

# Registration handler
@app.post("/register")
async def register_post(request: Request, reg_username: str = Form(...), reg_password: str = Form(...), reg_confirm: str = Form(...)):
    try:
        # Input validation
        if not reg_username or not reg_password:
            return templates.TemplateResponse("login.html", {
                "request": request,
                "login_error": None,
                "register_error": "Username and password are required.",
                "register_success": None
            })
        
        if reg_username in fake_users:
            return templates.TemplateResponse("login.html", {
                "request": request,
                "login_error": None,
                "register_error": "Username already exists. Try another.",
                "register_success": None
            })
        
        if reg_password != reg_confirm:
            return templates.TemplateResponse("login.html", {
                "request": request,
                "login_error": None,
                "register_error": "Passwords do not match.",
                "register_success": None
            })
        
        if len(reg_password) < 4:
            return templates.TemplateResponse("login.html", {
                "request": request,
                "login_error": None,
                "register_error": "Password must be at least 4 characters.",
                "register_success": None
            })
        
        # Store new user
        fake_users[reg_username] = reg_password
        logger.info(f"New user registered: {reg_username}")
        return templates.TemplateResponse("login.html", {
            "request": request,
            "login_error": None,
            "register_error": None,
            "register_success": f"Account created! Sign in with {reg_username}"
        })
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return templates.TemplateResponse("login.html", {
            "request": request,
            "login_error": None,
            "register_error": "An error occurred during registration.",
            "register_success": None
        })

# Logout handler
@app.get("/logout")
async def logout(request: Request):
    user = get_current_user(request)
    request.session.pop("user", None)
    if user:
        logger.info(f"User {user} logged out")
    return RedirectResponse(url="/", status_code=303)

# Analysis endpoint
@app.post("/analyze", response_class=HTMLResponse)
async def analyze(
    request: Request,
    soil_ph: float = Form(ge=0, le=14),
    area: float = Form(gt=0),
    avg_temp: float = Form(),
    avg_rainfall: float = Form(ge=0),
    latitude: float = Form(ge=-90, le=90),
    longitude: float = Form(ge=-180, le=180)
):
    if not get_current_user(request):
        return RedirectResponse(url="/login", status_code=303)
    
    try:
        features = {
            "soil_ph": soil_ph,
            "area": area,
            "avg_temp": avg_temp,
            "avg_rainfall": avg_rainfall,
            "latitude": latitude,
            "longitude": longitude
        }
        
        # Get models from app state
        models = request.app.state.models
        if models is None:
            raise HTTPException(status_code=503, detail="Models not loaded")
        
        result = analyze_input(models, features)
        
        logger.info(f"Analysis completed for user {get_current_user(request)}")
        return templates.TemplateResponse("index.html", {
            "request": request,
            "result": result,
            "input": features,
            "user": get_current_user(request)
        })
    except ValueError as e:
        logger.error(f"Validation error in analysis: {str(e)}")
        return templates.TemplateResponse("index.html", {
            "request": request,
            "result": None,
            "input": None,
            "user": get_current_user(request),
            "error": "Invalid input values. Please check your data."
        })
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return templates.TemplateResponse("index.html", {
            "request": request,
            "result": None,
            "input": None,
            "user": get_current_user(request),
            "error": "An error occurred during analysis. Please try again."
        })
