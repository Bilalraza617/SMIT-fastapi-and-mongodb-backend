from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.db.mongodb import connect_to_mongo, close_mongo_connection
from app.api.routes import items

# Manage DB connections on app startup and shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="An advanced CRUD API built using best practices.",
    version="1.0.0",
    lifespan=lifespan
)

# Set CORS middleware to allow requests from the Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, set this strictly to the frontend URL!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Wire the API routes
app.include_router(items.router, prefix=f"{settings.API_V1_STR}/items", tags=["Items"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to the Advanced FastAPI MongoDB Application API",
        "docs_url": "/docs"
    }
