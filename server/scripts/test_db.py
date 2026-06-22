# Purpose: Test database connection
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from app.db.session import SessionLocal
from sqlalchemy import text

def test_connection():
    """Test database connection"""
    try:
        db = SessionLocal()
        result = db.execute(text("SELECT version()")).first()
        print(f"✅ Database connected successfully!")
        print(f"📊 PostgreSQL Version: {result[0]}")
        db.close()
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection()