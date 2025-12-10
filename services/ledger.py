# services/ledger.py

from decimal import Decimal
from datetime import datetime
from extensions import db
from models import Account, FinancialTransaction, LedgerEntry

class InsufficientFundsError(Exception):
    pass

def get_balance(account_id):
    credit = db.session.query(db.func.coalesce(db.func.sum(LedgerEntry.amount), 0)) \
        .filter(LedgerEntry.account_id == account_id,
                LedgerEntry.entry_type == 'credit').scalar()
    debit = db.session.query(db.func.coalesce(db.func.sum(LedgerEntry.amount), 0)) \
        .filter(LedgerEntry.account_id == account_id,
                LedgerEntry.entry_type == 'debit').scalar()
    return Decimal(credit) - Decimal(debit)

def deposit(account_id, amount, currency, description=None):
    txn = FinancialTransaction(
        type='deposit',
        source_account_id=None,
        destination_account_id=account_id,
        amount=amount,
        currency=currency,
        status='completed',
        description=description,
        created_at=datetime.utcnow()
    )
    db.session.add(txn)
    db.session.flush()  # to get txn.id if needed

    credit_entry = LedgerEntry(
        account_id=account_id,
        transaction_id=txn.id,
        entry_type='credit',
        amount=amount,
        created_at=datetime.utcnow()
    )
    db.session.add(credit_entry)
    db.session.commit()
    return txn, credit_entry

def withdraw(account_id, amount, currency, description=None):
    balance = get_balance(account_id)
    if balance < Decimal(amount):
        raise InsufficientFundsError("Insufficient funds for withdrawal")

    txn = FinancialTransaction(
        type='withdrawal',
        source_account_id=account_id,
        destination_account_id=None,
        amount=amount,
        currency=currency,
        status='completed',
        description=description,
        created_at=datetime.utcnow()
    )
    db.session.add(txn)
    db.session.flush()

    debit_entry = LedgerEntry(
        account_id=account_id,
        transaction_id=txn.id,
        entry_type='debit',
        amount=amount,
        created_at=datetime.utcnow()
    )
    db.session.add(debit_entry)
    db.session.commit()
    return txn, debit_entry

def transfer(src_account_id, dest_account_id, amount, currency, description=None):
    if src_account_id == dest_account_id:
        raise ValueError("Source and destination accounts must be different")

    balance = get_balance(src_account_id)
    if balance < Decimal(amount):
        raise InsufficientFundsError("Insufficient funds for transfer")

    txn = FinancialTransaction(
        type='transfer',
        source_account_id=src_account_id,
        destination_account_id=dest_account_id,
        amount=amount,
        currency=currency,
        status='completed',
        description=description,
        created_at=datetime.utcnow()
    )
    db.session.add(txn)
    db.session.flush()

    debit_entry = LedgerEntry(
        account_id=src_account_id,
        transaction_id=txn.id,
        entry_type='debit',
        amount=amount,
        created_at=datetime.utcnow()
    )
    credit_entry = LedgerEntry(
        account_id=dest_account_id,
        transaction_id=txn.id,
        entry_type='credit',
        amount=amount,
        created_at=datetime.utcnow()
    )
    db.session.add(debit_entry)
    db.session.add(credit_entry)
    db.session.commit()
    return txn, debit_entry, credit_entry
