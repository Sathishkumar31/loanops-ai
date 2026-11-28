from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.app.database.session import engine


app = FastAPI(
    title="LoanOps AI",
    description="Real-Time Autonomous Loan Processing & Credit Intelligence Platform",
    version="0.1.0",
)


@app.get("/")
async def root():
    return {
        "application": "LoanOps AI",
        "status": "running",
        "environment": "dev",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "loanops-api",
    }


@app.get("/health/db")
async def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "loanops_dev",
            "connection": "successful",
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        )