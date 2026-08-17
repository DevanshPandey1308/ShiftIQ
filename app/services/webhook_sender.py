import requests

from sqlalchemy.orm import Session

from app.models.webhook import Webhook


def send_webhook_notifications(
    db: Session,
    payload: dict,
    owner_id: int
):
    """
    Send the payload only to enabled webhooks
    belonging to the owner of the processed dataset.

    A failed webhook must never stop dataset processing.
    """

    webhooks = (
        db.query(Webhook)
        .filter(
            Webhook.owner_id == owner_id,
            Webhook.enabled.is_(True)
        )
        .all()
    )

    for webhook in webhooks:
        try:
            response = requests.post(
                webhook.url,
                json=payload,
                timeout=5
            )

            response.raise_for_status()

        except requests.RequestException as e:
            print(
                f"Failed to send webhook '{webhook.name}': {e}"
            )