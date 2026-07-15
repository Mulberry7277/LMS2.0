from pydantic import BaseModel
from typing import Optional


class NotificationBase(BaseModel):
    user_id: int
    message: str
    related_wo: Optional[str] = None
    notification_type: Optional[str] = None


class NotificationCreate(NotificationBase):
    pass


class NotificationResponse(NotificationBase):
    id: int
    is_read: int

    class Config:
        from_attributes = True
