# app.py

from flask import Flask, request, jsonify
import urllib.parse
from extensions import db
import models
from models import LedgerEntry, FinancialTransaction
from services.ledger import deposit, withdraw, transfer, get_balance, InsufficientFundsError

app = Flask(__name__)

# --- Database Config ---
DB_USER     = "ledger_user"
DB_PASSWORD = "navyavarshini"
DB_HOST     = "localhost"
DB_PORT     = 5432
DB_NAME     = "ledger_db"

encoded_pwd = urllib.parse.quote_plus(DB_PASSWORD)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"postgresql://{DB_USER}:{encoded_pwd}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create tables if not exist
with app.app_context():
    db.create_all()


# ---------------------------------------------------------
# Root Endpoint (Health Check)
# ---------------------------------------------------------
@app.route('/', methods=['GET'])
def index():
    return jsonify({"message": "Financial Ledger API is running"}), 200


# ---------------------------------------------------------
# POST /accounts  → Create a new account
# ---------------------------------------------------------
@app.route('/accounts', methods=['POST'])
def create_account():
    data = request.get_json() or {}

    user_id = data.get("user_id")
    account_type = data.get("account_type")
    currency = data.get("currency")

    if not user_id or not account_type or not currency:
        return jsonify({"error": "Missing required fields: user_id, account_type, currency"}), 400

    try:
        account = models.Account(
            user_id=user_id,
            account_type=account_type,
            currency=currency,
            status="active"
        )
        db.session.add(account)
        db.session.commit()
        return jsonify({"account_id": account.id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Database error: " + str(e)}), 500


# ---------------------------------------------------------
# GET /accounts/<id>  → Get current balance
# ---------------------------------------------------------
@app.route('/accounts/<int:account_id>', methods=['GET'])
def get_account(account_id):
    try:
        balance = get_balance(account_id)
        return jsonify({"account_id": account_id, "balance": str(balance)}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------------------------
# POST /deposits  → Deposit money
# ---------------------------------------------------------
@app.route('/deposits', methods=['POST'])
def api_deposit():
    data = request.get_json() or {}

    account_id = data.get("account_id")
    amount = data.get("amount")
    currency = data.get("currency")
    description = data.get("description", None)

    try:
        txn, entry = deposit(account_id, amount, currency, description)
        return jsonify({"transaction_id": str(txn.id)}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------------------------
# POST /withdrawals  → Withdraw money
# ---------------------------------------------------------
@app.route('/withdrawals', methods=['POST'])
def api_withdraw():
    data = request.get_json() or {}

    account_id = data.get("account_id")
    amount = data.get("amount")
    currency = data.get("currency")
    description = data.get("description", None)

    try:
        txn, entry = withdraw(account_id, amount, currency, description)
        return jsonify({"transaction_id": str(txn.id)}), 201

    except InsufficientFundsError as e:
        return jsonify({"error": str(e)}), 422

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------------------------
# POST /transfers → Transfer funds between accounts
# ---------------------------------------------------------
@app.route('/transfers', methods=['POST'])
def api_transfer():
    data = request.get_json() or {}

    src = data.get("source_account_id")
    dest = data.get("destination_account_id")
    amount = data.get("amount")
    currency = data.get("currency")
    description = data.get("description", None)

    try:
        txn, debit, credit = transfer(src, dest, amount, currency, description)
        return jsonify({"transaction_id": str(txn.id)}), 201

    except InsufficientFundsError as e:
        return jsonify({"error": str(e)}), 422

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------------------------
# ⭐ NEW FEATURE: GET /accounts/<id>/ledger
# Returns full ledger history for an account
# ---------------------------------------------------------
@app.route("/accounts/<int:account_id>/ledger", methods=["GET"])
def get_ledger_history(account_id):
    try:
        entries = LedgerEntry.query.filter_by(
            account_id=account_id
        ).order_by(LedgerEntry.created_at.asc()).all()

        result = []
        for e in entries:
            result.append({
                "entry_id": str(e.id),
                "transaction_id": str(e.transaction_id),
                "entry_type": e.entry_type,
                "amount": float(e.amount),
                "created_at": e.created_at.isoformat()
            })

        return jsonify({
            "account_id": account_id,
            "ledger_entries": result
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------------------------
# RUN SERVER
# ---------------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
