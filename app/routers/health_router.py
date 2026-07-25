from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db

from app.schemas.health_schema import HealthResponse

from app.services.health_service import get_health_status

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get(
    "/",
    response_model=HealthResponse
)
def read_health_status(
    db: Session = Depends(get_db)
):
    return get_health_status(db)