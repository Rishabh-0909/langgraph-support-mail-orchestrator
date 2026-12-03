from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, EmailStr, Field

class Email(BaseModel):
    sender: EmailStr
    recipient: EmailStr
    subject: str
    body: str

    received_at: datetime

    category: Optional[str] = None
    priority: Optional[str] = None
    sentiment: Optional[str] = None

    status: str = "unprocessed"
    id: UUID = Field(default_factory=uuid4)