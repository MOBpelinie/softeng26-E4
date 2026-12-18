from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from controllers.routes import router as api_router
from models.database import Base, engine
import models.entities  # noqa: F401 - register ORM tables

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Solar & Green Energy Estimator API (MVC)",
    version="1.0.0",
    description="MVC Architecture implementation for Team E4 (softeng26-E4).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)