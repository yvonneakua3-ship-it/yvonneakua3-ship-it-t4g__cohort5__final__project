from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ContactGroupCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)


class ContactGroupUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)


class ContactGroupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    created_at: datetime


class ContactGroupWithContactsResponse(ContactGroupResponse):
    contacts: list["ContactResponse"] = []


class ContactCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    phone_number: str = Field(..., min_length=1, max_length=20)
    email: str | None = Field(None, max_length=255)
    group_id: int


class ContactUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    phone_number: str | None = Field(None, min_length=1, max_length=20)
    email: str | None = Field(None, max_length=255)
    group_id: int | None = None


class ContactResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone_number: str
    email: str | None
    group_id: int
    created_at: datetime


ContactGroupWithContactsResponse.model_rebuild()
