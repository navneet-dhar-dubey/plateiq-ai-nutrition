from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import logging
import os
from routers import auth, profile, meal_plan, food_log, qa
from services.cache import get_redis

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        r = await get_redis()
        await r.ping()
        logger.info("✅ Redis connection verified on startup")
    except Exception as e:
        logger.error(f"❌ Redis NOT reachable on startup: {e}")
        logger.warning("⚠️  Caching will be skipped — check REDIS_URL in .env")
    yield
    # Shutdown (nothing to clean up)


app = FastAPI(
    title="PlateIQ API",
    description="AI-powered nutrition platform using Gemini",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,      prefix="/api/v1/auth",      tags=["Auth"])
app.include_router(profile.router,   prefix="/api/v1/profile",   tags=["Profile"])
app.include_router(meal_plan.router, prefix="/api/v1/meal-plan", tags=["Meal Plan"])
app.include_router(food_log.router,  prefix="/api/v1/food-log",  tags=["Food Log"])
app.include_router(qa.router,        prefix="/api/v1/qa",        tags=["Q&A"])

# Serve the frontend HTML file from the static folder
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", tags=["Frontend"])
async def serve_frontend():
    # Serve index.html when someone visits the root URL
    return FileResponse("static/index.html")


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}