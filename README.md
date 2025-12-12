# Financial Ledger API with Double-Entry Bookkeeping

## 📌 Overview

This project implements a robust **Financial Ledger API** using Python, Flask, and PostgreSQL.  
It follows the principles of **double-entry bookkeeping**, ensuring every financial transaction is atomic, auditable, and fully compliant with ACID properties.

The system can:

- Create accounts  
- Deposit money  
- Withdraw money with overdraft protection  
- Transfer funds between accounts  
- Maintain full ledger history per account  
- Guarantee financial correctness using immutable ledger entries  

This API can act as the backend for a mock banking system.

---

## 🎯 Objective

Develop a financial ledger system that:

- Maintains **accurate financial balances**
- Uses **double-entry bookkeeping**
- Enforces **ACID transactions**
- Prevents overdrafts and invalid transactions
- Provides a **verifiable audit trail**
- Stores every transaction immutably

This project focuses on correctness, reliability, and traceability — the core principles behind real banking systems.

---

## 🧰 Technologies Used

- **Python 3.10+**
- **Flask** (REST API)
- **PostgreSQL**
- **SQLAlchemy ORM**
- **Double-entry bookkeeping model**
- **Numerical precision using PostgreSQL NUMERIC**

---

## 🗄️ Database Schema

### **account**
| Column | Type | Description |
|--------|-------|-------------|
| id | Integer | Primary key |
| user_id | UUID | Identifier for account owner |
| account_type | String | checking / savings |
| currency | String(3) | INR, USD, etc. |
| status | String | active / frozen |
| created_at | Timestamp | Auto-generated |

---

### **financial_transaction**
| Column | Type | Description |
|--------|-------|-------------|
| id | UUID | Transaction identifier |
| type | String | deposit / withdrawal / transfer |
| source_account_id | Integer | Nullable |
| destination_account_id | Integer | Nullable |
| amount | NUMERIC | Financial precision |
| currency | String(3) | INR, USD, etc. |
| status | String | completed / failed |
| description | Text | Optional |
| created_at | Timestamp | Auto-generated |

---

### **ledger_entry**
| Column | Type | Description |
|--------|-------|-------------|
| id | UUID | Ledger entry identifier |
| account_id | Integer | FK to account |
| transaction_id | UUID | FK to transaction |
| entry_type | String | debit or credit |
| amount | NUMERIC | Ledger amount |
| created_at | Timestamp | Auto-generated |

---

## 🚀 How to Run the Project

### 1️⃣ Create virtual environment
```
python -m venv venv
```

### 2️⃣ Activate the virtual environment
Windows:
```
venv\Scripts\activate
```

### 3️⃣ Install requirements
```
pip install -r requirements.txt
```

### 4️⃣ Start the Flask server
```
python app.py
```

Server will run at:
```
http://127.0.0.1:5000/
```

---

# 🔗 API Endpoints

## ✅ 1. Health Check
```
GET /
```
Response:
```json
{ "message": "Financial Ledger API is running" }
```

---

## ✅ 2. Create Account
```
POST /accounts
```
Body:
```json
{
  "user_id": "UUID-HERE",
  "account_type": "checking",
  "currency": "INR"
}
```

---

## ✅ 3. Get Account Balance
```
GET /accounts/<id>
```

---

## ✅ 4. Deposit
```
POST /deposits
```
Body example:
```json
{
  "account_id": 1,
  "amount": 500.00,
  "currency": "INR",
  "description": "Initial deposit"
}
```

---

## ✅ 5. Withdrawal (with overdraft protection)
```
POST /withdrawals
```
Body:
```json
{
  "account_id": 1,
  "amount": 200.00,
  "currency": "INR",
  "description": "Test withdrawal"
}
```

If balance is insufficient:
```
422 Unprocessable Entity
{
  "error": "Insufficient funds for withdrawal"
}
```

---

## ✅ 6. Transfer between accounts
```
POST /transfers
```
Example:
```json
{
  "source_account_id": 2,
  "destination_account_id": 3,
  "amount": 300.00,
  "currency": "INR",
  "description": "Test transfer"
}
```

---

## ✅ 7. Ledger History Endpoint (Audit Log)
```
GET /accounts/<id>/ledger
```

Sample response:
```json
{
  "account_id": 2,
  "ledger_entries": [
    {
      "entry_id": "...",
      "transaction_id": "...",
      "entry_type": "credit",
      "amount": 1000.00,
      "created_at": "2025-12-10T15:24:54"
    },
    {
      "entry_id": "...",
      "transaction_id": "...",
      "entry_type": "debit",
      "amount": 200.00,
      "created_at": "2025-12-10T15:45:25"
    }
  ]
}
```

---

# 📘 Understanding Double-Entry Bookkeeping

Every financial transaction affects **two sides**:

- **Debit**
- **Credit**

Examples:

### Deposit  
→ Account gets **credit**  
→ System cash account gets **debit** (not implemented here but conceptually true)

### Withdrawal  
→ Account gets **debit**  
→ System cash account gets **credit**

### Transfer  
→ Source = **debit**  
→ Destination = **credit**

This ensures:

- Balance is always correct  
- No transaction can disappear  
- Full audit history exists  
- ACID consistency maintained  

---

# 🧪 Testing Examples (curl)

### Create account
```
curl -v http://127.0.0.1:5000/accounts \
 -X POST -H "Content-Type: application/json" \
 -d "{\"user_id\":\"YOUR-UUID\", \"account_type\":\"checking\", \"currency\":\"INR\"}"
```

### Deposit
```
curl -v http://127.0.0.1:5000/deposits \
 -X POST -H "Content-Type: application/json" \
 -d "{\"account_id\":1, \"amount\":500.00, \"currency\":\"INR\"}"
```

### Withdrawal
```
curl -v http://127.0.0.1:5000/withdrawals \
 -X POST -H "Content-Type: application/json" \
 -d "{\"account_id\":1, \"amount\":200.00, \"currency\":\"INR\"}"
```

### Transfer
```
curl -v http://127.0.0.1:5000/transfers \
 -X POST -H "Content-Type: application/json" \
 -d "{\"source_account_id\":2, \"destination_account_id\":3, \"amount\":300.00, \"currency\":\"INR\"}"
```

### Ledger
```
curl http://127.0.0.1:5000/accounts/2/ledger
```

---

# ✅ Conclusion

This backend system correctly implements:

✔ Double-entry bookkeeping  
✔ Immutable ledger entries  
✔ ACID-safe transaction handling  
✔ Overdraft prevention  
✔ Full financial audit logs  
✔ Clean and well-structured Flask architecture  

