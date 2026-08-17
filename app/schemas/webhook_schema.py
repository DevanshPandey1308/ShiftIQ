from datetime import datetime
from pydantic import BaseModel, HttpUrl


class WebhookCreate(BaseModel):
    name: str
    url: HttpUrl
    enabled: bool = True


class WebhookResponse(BaseModel):
    id: int
    name: str
    url: HttpUrl
    enabled: bool
    created_at: datetime

    class Config:
        from_attributes = True
