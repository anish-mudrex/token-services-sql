"""app/models/mixin.py

Basic mixin needed by all models.
"""

from sqlalchemy import CHAR, DATETIME, Boolean, Column, FetchedValue, text
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import mapped_column
from sqlalchemy.sql import func


class CreatedAtMixin:
    @declared_attr
    def created_at(self):
        return Column(DATETIME, nullable=False, server_default=func.now())


class UpdatedAtMixin:
    # server_onupdate only marks the column; the DDL needs ON UPDATE in the default.
    @declared_attr
    def updated_at(self):
        return Column(
            DATETIME,
            nullable=False,
            server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
            server_onupdate=FetchedValue(),
        )


class IsDeletedMixin:
    @declared_attr
    def is_deleted(self):
        return Column(Boolean, nullable=False, default=False)


# mapped_column for sort_order: mixin columns come after class columns by default.
class DomainIDMixin:
    @declared_attr
    def domain_id(self):
        return mapped_column(
            CHAR(36), nullable=False, unique=True, index=True, sort_order=-1
        )


class IDMixin:
    @declared_attr
    def id(self):
        return mapped_column(
            BIGINT(unsigned=True), primary_key=True, autoincrement=True, sort_order=-2
        )
