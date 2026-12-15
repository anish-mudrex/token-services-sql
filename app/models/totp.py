"""app/models/totp.py

TOTP factor, old keys, verify attempts and lock status for token-service.
account_id is the account domain_id (M-Account-ID header).
"""

import enum

from sqlalchemy import (
    CHAR,
    VARBINARY,
    VARCHAR,
    Column,
    Enum,
    ForeignKeyConstraint,
    Index,
    UniqueConstraint,
)
from sqlalchemy.dialects.mysql import BIGINT

from app.extensions import db

## Remember to use full imports and not relative ones.
from app.models.mixin import (
    CreatedAtMixin,
    DomainIDMixin,
    IDMixin,
    UpdatedAtMixin,
)


class TotpAttemptResult(enum.Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"


# Set only on FAILURE. Locked and not-enrolled calls insert no row.
class TotpAttemptFailureReason(enum.Enum):
    WRONG_CODE = "WRONG_CODE"
    CODE_ALREADY_USED = "CODE_ALREADY_USED"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class TotpLockStatus(enum.Enum):
    LOCKED = "LOCKED"
    UNLOCKED = "UNLOCKED"


# Written by tokenctl enroll. Usable at once, no is_verified.
class Totp(
    db.Model,
    IDMixin,
    DomainIDMixin,
    CreatedAtMixin,
    UpdatedAtMixin,
):
    __tablename__ = "totp"
    __table_args__ = (
        UniqueConstraint("account_id", name="unq_account_id"),
    )

    account_id = Column(CHAR(36), nullable=False)
    # KMS ciphertext, raw bytes (Task 3).
    # No unique index: KMS ciphertext is different each time.
    key = Column(VARBINARY(512), nullable=False)


# Append Only. Old key of a deleted or rotated totp row.
# No FK to totp: the row is gone after a delete.
class TotpHistory(db.Model, IDMixin, DomainIDMixin, CreatedAtMixin):
    __tablename__ = "totp_history"

    account_id = Column(CHAR(36), nullable=False)
    # KMS ciphertext copied as-is from totp (Task 3).
    key = Column(VARBINARY(512), nullable=False)


# One row per verify call. Inserted as PENDING, then set to SUCCESS or FAILURE.
# Lock count: FAILURE/PENDING rows after the last SUCCESS or the last LOCKED
# row's attempt, except INTERNAL_ERROR (an outage must not lock users out).
# No rows are inserted while locked, so that marks the unlock.
# SUCCESS rows per (totp_id, step) give the uses of one code.
# No FK to totp: rotate deletes the row, attempts stay.
class TotpAttempt(db.Model, IDMixin, CreatedAtMixin, UpdatedAtMixin):
    __tablename__ = "totp_attempt"
    __table_args__ = (
        Index("idx_account_id_result_id", "account_id", "result", "id"),
        Index("idx_totp_id_step_result", "totp_id", "step", "result"),
    )

    account_id = Column(CHAR(36), nullable=False)
    totp_id = Column(BIGINT(unsigned=True), nullable=False)
    step = Column(BIGINT(unsigned=True), nullable=False)
    result = Column(Enum(TotpAttemptResult), nullable=False)
    failure_reason = Column(Enum(TotpAttemptFailureReason), nullable=True)
    # Trace ID from the gateway, to join with Kong/APM/service logs.
    request_id = Column(VARCHAR(64), nullable=True)
    # Action the code protects, sent by the caller. Values not decided yet.
    purpose = Column(VARCHAR(64), nullable=True)
    ip_address = Column(VARCHAR(45), nullable=True)
    user_agent = Column(VARCHAR(512), nullable=True)


# Append Only. Latest row per account is the current status.
# LOCKED rows point to the attempt that hit the limit; UNLOCKED rows have none.
class TotpLock(db.Model, IDMixin, CreatedAtMixin):
    __tablename__ = "totp_lock"
    __table_args__ = (
        ForeignKeyConstraint(
            ["totp_attempt_id"],
            ["totp_attempt.id"],
            name="fk_totp_attempt_id_totp_lock_totp_attempt_id",
        ),
        Index("idx_account_id_id", "account_id", "id"),
    )

    account_id = Column(CHAR(36), nullable=False)
    status = Column(Enum(TotpLockStatus), nullable=False)
    totp_attempt_id = Column(BIGINT(unsigned=True), nullable=True)
