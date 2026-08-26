import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import backend.db.models

# from core.config import description, title
from backend.users.routers import router as users_router
from backend.shipments.routers import router as shipments_router
from backend.tracking.routers import router as tracking_router
from backend.warehouses.routers import router as warehouses_router
from backend.issues.routers import router as issues_router
from backend.mini_agent.routers import router as ai_router

app = FastAPI(title="FastAPI JWT Auth", version="1.0.0")
logging.basicConfig(level=logging.INFO)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(users_router)
app.include_router(shipments_router)
app.include_router(tracking_router)
app.include_router(warehouses_router)
app.include_router(issues_router)
app.include_router(ai_router)

@app.get("/")
def root():
    return {"message": "Welcome to FastAPI JWT Auth API"}