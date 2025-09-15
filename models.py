import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, NUMERIC, JSONB, TIMESTAMP
from sqlalchemy.ext.declarative import declarative_base
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = sa.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = sa.Column(sa.Text, nullable=True)
    email = sa.Column(sa.Text, unique=True, nullable=True)

class Reward(Base):
    __tablename__ = 'rewards'
    id = sa.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    symbol = sa.Column(sa.Text, nullable=False)
    quantity = sa.Column(NUMERIC(18,6), nullable=False)
    reward_timestamp = sa.Column(TIMESTAMP(timezone=True), nullable=False)
    # The name was changed from 'metadata' to 'meta_data'
    meta_data = sa.Column(JSONB, server_default='{}')
    idempotency_key = sa.Column(sa.Text, nullable=True)
    created_at = sa.Column(TIMESTAMP(timezone=True), server_default=sa.text('now()'))

class Ledger(Base):
    __tablename__ = 'ledger'
    id = sa.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reward_id = sa.Column(UUID(as_uuid=True), sa.ForeignKey('rewards.id', ondelete='SET NULL'), nullable=True)
    account = sa.Column(sa.Text, nullable=False)
    change_amount = sa.Column(NUMERIC(18,6), nullable=False)
    currency = sa.Column(sa.Text, nullable=False)  # 'SHARES' or 'INR'
    created_at = sa.Column(TIMESTAMP(timezone=True), server_default=sa.text('now()'))