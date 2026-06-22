"""
FastAPI application entry point.

- Registers all routers under /api
- Configures CORS from ALLOWED_ORIGINS env var
- Creates database tables on startup
"""

import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from .database import Base, engine
from .routers import customers, dashboard, orders, products


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create all tables on startup (safe no-op if they already exist)."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Inventory & Order Management API",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ─────────────────────────────────────────────────────────────────────
raw_origins = os.getenv("ALLOWED_ORIGINS", "")
allowed_origins = [o.strip() for o in raw_origins.split(",") if o.strip()]

# If ALLOWED_ORIGINS is not set or contains wildcard *, map it to safe default domains
if not allowed_origins or "*" in allowed_origins:
    allowed_origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://inventory-management-system-fronten-eta.vercel.app",
    ]
else:
    if "https://inventory-management-system-fronten-eta.vercel.app" not in allowed_origins:
        allowed_origins.append("https://inventory-management-system-fronten-eta.vercel.app")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ────────────────────────────────────────────────────────
app.include_router(products.router, prefix="/api/products", tags=["products"])
app.include_router(customers.router, prefix="/api/customers", tags=["customers"])
app.include_router(orders.router, prefix="/api/orders", tags=["orders"])
app.include_router(dashboard.router, prefix="/api", tags=["dashboard"])


@app.get("/health")
def health_check():
    """Health check for deployment platforms (Render, Docker, etc.)."""
    return {"status": "ok"}
