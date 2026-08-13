from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.contact_repository import ContactRepository
from app.schemas.contact import ContactCreate, ContactResponse, ContactUpdate

router = APIRouter(prefix="/contacts", tags=["contacts"])


def get_contact_repo(
    db: Annotated[Session, Depends(get_db)],
) -> ContactRepository:
    return ContactRepository(db)


@router.post("", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
def create_contact(
    data: ContactCreate,
    repo: Annotated[ContactRepository, Depends(get_contact_repo)],
):
    return repo.create(data)


@router.get("", response_model=list[ContactResponse])
def list_contacts(
    repo: Annotated[ContactRepository, Depends(get_contact_repo)],
    search: Annotated[str | None, Query(max_length=100)] = None,
):
    return repo.get_all(search=search)


@router.get("/{contact_id}", response_model=ContactResponse)
def get_contact(
    contact_id: int,
    repo: Annotated[ContactRepository, Depends(get_contact_repo)],
):
    return repo.get_by_id(contact_id)


@router.patch("/{contact_id}", response_model=ContactResponse)
def update_contact(
    contact_id: int,
    data: ContactUpdate,
    repo: Annotated[ContactRepository, Depends(get_contact_repo)],
):
    if not data.model_fields_set:
        return repo.get_by_id(contact_id)
    return repo.update(contact_id, data)


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(
    contact_id: int,
    repo: Annotated[ContactRepository, Depends(get_contact_repo)],
):
    repo.delete(contact_id)
