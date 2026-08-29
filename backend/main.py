import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.postgres import PostgresSaver

import backend.db.models
from backend.core.config import settings

# from core.config import description, title
from backend.users.routers import router as users_router
from backend.shipments.routers import router as shipments_router
from backend.tracking.routers import router as tracking_router
from backend.warehouses.routers import router as warehouses_router
from backend.issues.routers import router as issues_router
from backend.mini_agent.routers import router as ai_router
from backend.conversations.routers import router as conversation_router

logging.basicConfig(level=logging.INFO)

DB_URL = f"postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}"


@asynccontextmanager
async def lifespan(app: FastAPI):

    with PostgresSaver.from_conn_string(DB_URL) as checkpointer:

        checkpointer.setup()

        app.state.checkpointer = checkpointer

        yield

app = FastAPI(title="FastAPI JWT Auth", version="1.0.0", lifespan=lifespan)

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
app.include_router(conversation_router)

@app.get("/")
def root():
    return {"message": "Welcome to FastAPI JWT Auth API"}