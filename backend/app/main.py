from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from backend.app.services.redis_service import check_redis
from backend.app.events.kafka_service import check_kafka
from backend.app.api.loans import router as loans_router
from backend.app.database.session import engine
from backend.app.api.investigations import router as investigations_router

app = FastAPI(
    title="LoanOps AI",
    description="Real-Time Autonomous Loan Processing & Credit Intelligence Platform",
    version="0.1.0",
)

app.include_router(loans_router)
app.include_router(investigations_router)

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

@app.get("/health/infra")
async def infrastructure_health():

    results = {
        "redis": "unavailable",
        "kafka": "unavailable",
    }

    kafka_topics = []

    try:
        if await check_redis():
            results["redis"] = "healthy"
    except Exception:
        pass

    try:
        kafka_topics = await check_kafka()
        results["kafka"] = "healthy"
    except Exception:
        pass

    overall_status = (
        "healthy"
        if all(value == "healthy" for value in results.values())
        else "degraded"
    )

    if overall_status != "healthy":
        raise HTTPException(
            status_code=503,
            detail={
                "status": overall_status,
                "services": results,
            },
        )

    return {
        "status": overall_status,
        "services": results,
        "kafka_topics": kafka_topics,
    }