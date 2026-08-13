from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.contact_group_repository import ContactGroupRepository
from app.schemas.contact import (
    ContactGroupCreate,
    ContactGroupResponse,
    ContactGroupUpdate,
    ContactGroupWithContactsResponse,
)

router = APIRouter(prefix="/groups", tags=["groups"])


def get_group_repo(
    db: Annotated[Session, Depends(get_db)],
) -> ContactGroupRepository:
    return ContactGroupRepository(db)


@router.post("", response_model=ContactGroupResponse, status_code=status.HTTP_201_CREATED)
def create_group(
    data: ContactGroupCreate,
    repo: Annotated[ContactGroupRepository, Depends(get_group_repo)],
):
    return repo.create(data)


@router.get("", response_model=list[ContactGroupResponse])
def list_groups(
    repo: Annotated[ContactGroupRepository, Depends(get_group_repo)],
):
    return repo.get_all()


@router.get("/{group_id}", response_model=ContactGroupWithContactsResponse)
def get_group(
    group_id: int,
    repo: Annotated[ContactGroupRepository, Depends(get_group_repo)],
):
    return repo.get_by_id(group_id, include_contacts=True)


@router.patch("/{group_id}", response_model=ContactGroupResponse)
def update_group(
    group_id: int,
    data: ContactGroupUpdate,
    repo: Annotated[ContactGroupRepository, Depends(get_group_repo)],
):
    if not data.model_fields_set:
        return repo.get_by_id(group_id)
    return repo.update(group_id, data)


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(
    group_id: int,
    repo: Annotated[ContactGroupRepository, Depends(get_group_repo)],
):
    repo.delete(group_id)
