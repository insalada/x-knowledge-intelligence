from datetime import datetime

from pydantic import BaseModel


class XAccountCreate(BaseModel):
    username: str
    display_name: str | None = None
    active: bool = True


class XAccountUpdate(BaseModel):
    display_name: str | None = None
    active: bool | None = None


class XAccountResponse(BaseModel):
    id: int
    username: str
    display_name: str | None
    active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
