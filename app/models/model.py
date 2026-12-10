"""app/models/model.py

This is an example model.
"""

import enum

from sqlalchemy import (
    BOOLEAN,
    VARCHAR,
    Column,
    ForeignKeyConstraint,
    Enum,
    UniqueConstraint,
)
from sqlalchemy.dialects.mysql import BIGINT

from app.extensions import db

## Remember to use full imports and not relative ones.
from app.models.mixin import (
    CreatedAtMixin,
    IsDeletedMixin,
    UpdatedAtMixin,
)


# Example of Enum
class Category(enum.Enum):
    USER = "user"
    EMPLOYEE = "employee"


# Example of simple table
class Organization(db.Model, CreatedAtMixin, UpdatedAtMixin):
    __tablename__ = "organization"

    id = Column(BIGINT, primary_key=True, autoincrement=True)
    domain = db.Column(VARCHAR(255), nullable=False, unique=True)


# Example of table with ForeignKeyConstraint
# Create a separate ForeignKeyConstraint in __table_args__ instead of creating it in the column.
# This will help flask-migrate avoid unnecessary column drop queries
class Account(
    db.Model,
    CreatedAtMixin,
    UpdatedAtMixin,
    IsDeletedMixin,
):
    __tablename__ = "account"
    __table_args__ = (
        ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name="fk_organization_id_account_organization_id",
        ),
    )
    id = Column(BIGINT, primary_key=True, autoincrement=True)
    category = Column(Enum(Category), nullable=False, default=Category.USER)
    is_spam = Column(BOOLEAN, nullable=False, default=False)
    organization_id = Column(BIGINT, nullable=False)


# Example of table with uniqueKeyConstraint and ForeignKeyConstraint
class Email(
    db.Model,
    CreatedAtMixin,
    UpdatedAtMixin,
    IsDeletedMixin,
):
    __tablename__ = "email"
    __table_args__ = (
        ForeignKeyConstraint(
            ["account_id"], ["account.id"], name="fk_account_id_email_account_id"
        ),
        UniqueConstraint("account_id", name="unq_account_id"),
        UniqueConstraint(
            "email",
            "category",
            "organization_id",
            name="unq_email_category_organization_id",
        ),
    )
    id = Column(BIGINT, primary_key=True, autoincrement=True)
    email = Column(VARCHAR(255), nullable=False)
    category = Column(Enum(Category), nullable=False, default=Category.USER)
    organization_id = Column(BIGINT, nullable=False)
    account_id = Column(BIGINT, nullable=False)
