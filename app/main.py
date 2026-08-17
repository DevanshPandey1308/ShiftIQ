from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.ai_insight_router import router as ai_insight_router
from app.routers.alert_router import router as alert_router
from app.routers.auth_router import router as auth_router
from app.routers.batch_router import router as batch_router
from app.routers.dashboard_router import router as dashboard_router
from app.routers.datasets_router import router as dataset_router
from app.routers.drift_report_router import router as drift_report_router
from app.routers.health_router import router as health_router
from app.routers.metrics_router import router as metrics_router
from app.routers.ml_model_router import router as ml_model_router
from app.routers.user_router import router as user_router
from app.routers import webhook_router
from app.routers.baseline_router import router as baseline_router
from app.routers.report_router import router as report_router
from app.routers.export_router import router as export_router


app = FastAPI(
    title="ShiftIQ API",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(baseline_router)
app.include_router(report_router)
app.include_router(export_router)
app.include_router(user_router)
app.include_router(dataset_router)
app.include_router(batch_router)
app.include_router(ml_model_router)
app.include_router(drift_report_router)
app.include_router(webhook_router.router)
app.include_router(alert_router)
app.include_router(ai_insight_router)
app.include_router(dashboard_router)
app.include_router(health_router)
app.include_router(metrics_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to ShiftIQ API"
    }
