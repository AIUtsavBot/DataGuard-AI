
import sys
import os
sys.path.append(os.getcwd())
from app import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(text("ALTER TABLE validation_runs ADD COLUMN is_baseline BOOLEAN DEFAULT FALSE"))
        conn.execute(text("ALTER TABLE validation_runs ADD COLUMN schema_signature VARCHAR(500)"))
        conn.commit()
    print("Migration successful: Added is_baseline and schema_signature columns.")
