from sqlalchemy import func
from sqlalchemy.orm import Session

from app.exceptions import ConflictError, NotFoundError
from app.models.contact import Contact
from app.models.contact_group import ContactGroup
from app.schemas.contact import ContactCreate, ContactUpdate


class ContactRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, search: str | None = None) -> list[Contact]:
        query = self.db.query(Contact)
        if search:
            pattern = f"%{search.lower()}%"
            query = query.filter(func.lower(Contact.name).like(pattern))
        return query.order_by(Contact.name).all()

    def get_by_id(self, contact_id: int) -> Contact:
        contact = self.db.get(Contact, contact_id)
        if not contact:
            raise NotFoundError("Contact", contact_id)
        return contact

    def create(self, data: ContactCreate) -> Contact:
        group = self.db.get(ContactGroup, data.group_id)
        if not group:
            raise NotFoundError("ContactGroup", data.group_id)

        normalized_phone = data.phone_number.strip()
        normalized_name = data.name.strip()

        existing_contact = (
            self.db.query(Contact)
            .filter(
                Contact.group_id == data.group_id,
                func.lower(Contact.phone_number) == normalized_phone.lower(),
            )
            .first()
        )

        if existing_contact:
            raise ConflictError(
                f"Contact with phone number '{normalized_phone}' already exists in this group"
            )

        if data.email:
            normalized_email = data.email.strip().lower()
            duplicate_by_email = (
                self.db.query(Contact)
                .filter(
                    Contact.group_id == data.group_id,
                    func.lower(Contact.name) == normalized_name.lower(),
                    func.lower(Contact.email) == normalized_email,
                )
                .first()
            )
            if duplicate_by_email:
                raise ConflictError(
                    f"Contact '{normalized_name}' already exists in this group"
                )

        contact = Contact(
            name=data.name,
            phone_number=data.phone_number,
            email=data.email,
            group_id=data.group_id,
        )
        self.db.add(contact)
        self.db.commit()
        self.db.refresh(contact)
        return contact

    def update(self, contact_id: int, data: ContactUpdate) -> Contact:
        contact = self.get_by_id(contact_id)

        if data.group_id is not None:
            group = self.db.get(ContactGroup, data.group_id)
            if not group:
                raise NotFoundError("ContactGroup", data.group_id)
            contact.group_id = data.group_id 

        if data.name is not None:
            contact.name = data.name
        if data.phone_number is not None:
            contact.phone_number = data.phone_number
        if data.email is not None:
            contact.email = data.email

        self.db.commit()
        self.db.refresh(contact)
        return contact

    def delete(self, contact_id: int) -> None:
        contact = self.get_by_id(contact_id)
        self.db.delete(contact)
        self.db.commit()
