"""app/models/mixin.py

Basic mixin needed by all models.
"""

from sqlalchemy import DATETIME, Boolean, Column
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.sql import func


class CreatedAtMixin:
    @declared_attr
    def created_at(self):
        return Column(DATETIME, nullable=False, server_default=func.now())


class UpdatedAtMixin:
    @declared_attr
    def updated_at(self):
        return Column(
            DATETIME,
            nullable=False,
            server_default=func.now(),
            server_onupdate=func.now(),
        )


class IsDeletedMixin:
    @declared_attr
    def is_deleted(self):
        return Column(Boolean, nullable=False, default=False)
