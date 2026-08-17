from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.webhook import Webhook
from app.schemas.webhook_schema import (
    WebhookCreate,
)


def create_webhook(
    db: Session,
    webhook: WebhookCreate,
    current_user: User
):
    new_webhook = Webhook(
        owner_id=current_user.id,
        name=webhook.name,
        url=str(webhook.url),
        enabled=webhook.enabled
    )

    db.add(new_webhook)
    db.commit()
    db.refresh(new_webhook)

    return new_webhook


def get_all_webhooks(
    db: Session,
    current_user: User
):
    return (
        db.query(Webhook)
        .filter(
            Webhook.owner_id == current_user.id
        )
        .order_by(
            Webhook.created_at.desc()
        )
        .all()
    )


def get_webhook_by_id(
    db: Session,
    webhook_id: int,
    current_user: User
):
    webhook = (
        db.query(Webhook)
        .filter(
            Webhook.id == webhook_id,
            Webhook.owner_id == current_user.id
        )
        .first()
    )

    if not webhook:
        raise HTTPException(
            status_code=404,
            detail="Webhook not found."
        )

    return webhook


def delete_webhook(
    db: Session,
    webhook_id: int,
    current_user: User
):
    webhook = (
        db.query(Webhook)
        .filter(
            Webhook.id == webhook_id,
            Webhook.owner_id == current_user.id
        )
        .first()
    )

    if not webhook:
        raise HTTPException(
            status_code=404,
            detail="Webhook not found."
        )

    db.delete(webhook)
    db.commit()

    return {
        "message": "Webhook deleted successfully."
    }
