# init_db.py
from app import app, db
import models  # make sure this imports your model definitions

with app.app_context():
    db.create_all()
    print("✅ All tables created (if not existing).")
