from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.webhook_schema import (
    WebhookCreate,
    WebhookResponse
)
from app.services.auth_service import get_current_active_user
from app.services.webhook_service import (
    create_webhook,
    get_all_webhooks,
    delete_webhook
)


router = APIRouter(
    prefix="/alerts/webhooks",
    tags=["Webhooks"]
)


@router.post(
    "",
    response_model=WebhookResponse
)
def create_new_webhook(
    webhook: WebhookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return create_webhook(
        db=db,
        webhook=webhook,
        current_user=current_user
    )


@router.get(
    "",
    response_model=list[WebhookResponse]
)
def read_all_webhooks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_all_webhooks(
        db=db,
        current_user=current_user
    )


@router.delete(
    "/{webhook_id}"
)
def remove_webhook(
    webhook_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return delete_webhook(
        db=db,
        webhook_id=webhook_id,
        current_user=current_user
    )