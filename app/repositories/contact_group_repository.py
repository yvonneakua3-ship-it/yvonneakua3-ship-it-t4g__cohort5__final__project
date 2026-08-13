from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.exceptions import ConflictError, NotFoundError
from app.models.contact_group import ContactGroup
from app.schemas.contact import ContactGroupCreate, ContactGroupUpdate


class ContactGroupRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[ContactGroup]:
        return self.db.query(ContactGroup).order_by(ContactGroup.name).all()

    def get_by_id(self, group_id: int, include_contacts: bool = False) -> ContactGroup:
        query = self.db.query(ContactGroup)
        if include_contacts:
            query = query.options(joinedload(ContactGroup.contacts))
        group = query.filter(ContactGroup.id == group_id).first()
        if not group:
            raise NotFoundError("ContactGroup", group_id)
        return group

    def create(self, data: ContactGroupCreate) -> ContactGroup:
        group = ContactGroup(name=data.name, description=data.description)
        self.db.add(group)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(f"Group with name '{data.name}' already exists") from exc
        self.db.refresh(group)
        return group

    def update(self, group_id: int, data: ContactGroupUpdate) -> ContactGroup:
        group = self.get_by_id(group_id)

        if data.name is not None:
            group.name = data.name
        if data.description is not None:
            group.description = data.description

        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(f"Group with name '{data.name}' already exists") from exc
        self.db.refresh(group)
        return group

    def delete(self, group_id: int) -> None:
        group = self.get_by_id(group_id)
        self.db.delete(group)
        self.db.commit()
