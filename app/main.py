from fastapi import FastAPI, Depends
from . import models
from .database import engine
from .routers import users, transactions, categories, ai, goals


# This line creates the tables if they don't exist
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PennyWise API",
    description="A secure backend for personal finance tracking",
    version="1.0.0"
)
# Include Routers
app.include_router(users.router)
app.include_router(transactions.router)
app.include_router(categories.router)
app.include_router(ai.router)
app.include_router(goals.router)

