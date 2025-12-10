# models.py

import uuid
from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, Integer, String, Numeric, Text, DateTime, ForeignKey
from extensions import db

class Account(db.Model):
    __tablename__ = 'account'

    id = Column(Integer, primary_key=True)  
    user_id = Column(UUID(as_uuid=True), nullable=False, default=uuid.uuid4)
    account_type = Column(String, nullable=False)   # e.g. 'checking', 'savings'
    currency = Column(String(3), nullable=False)     # e.g. 'USD', 'INR'
    status = Column(String, nullable=False)          # e.g. 'active', 'frozen'
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class FinancialTransaction(db.Model):
    __tablename__ = 'financial_transaction'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    type = Column(String, nullable=False)  # e.g. 'deposit', 'withdrawal', 'transfer'
    source_account_id = Column(Integer, ForeignKey('account.id'), nullable=True)
    destination_account_id = Column(Integer, ForeignKey('account.id'), nullable=True)
    amount = Column(Numeric(30, 10), nullable=False)
    currency = Column(String(3), nullable=False)
    status = Column(String, nullable=False)  # e.g. 'pending', 'completed', 'failed'
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class LedgerEntry(db.Model):
    __tablename__ = 'ledger_entry'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    account_id = Column(Integer, ForeignKey('account.id'), nullable=False)
    transaction_id = Column(UUID(as_uuid=True), ForeignKey('financial_transaction.id'), nullable=False)
    entry_type = Column(String, nullable=False)  # 'debit' or 'credit'
    amount = Column(Numeric(30, 10), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
