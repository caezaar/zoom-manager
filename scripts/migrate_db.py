import sys
import os
from sqlalchemy import create_engine, text

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import Config


def migrate():
    print(f"Connecting to database: {Config.DATABASE_URL}")
    engine = create_engine(Config.DATABASE_URL)

    with engine.connect() as conn:
        # 1. Add columns to 'services' table
        print("Migrating 'services' table...")
        try:
            conn.execute(
                text(
                    "ALTER TABLE services ADD COLUMN allow_instant_delivery BOOLEAN DEFAULT 0"
                )
            )
            print("- Added allow_instant_delivery")
        except Exception as e:
            print(f"- allow_instant_delivery might already exist: {e}")

        try:
            conn.execute(
                text(
                    "ALTER TABLE services ADD COLUMN instant_delivery_price NUMERIC(10, 2) DEFAULT 0"
                )
            )
            print("- Added instant_delivery_price")
        except Exception as e:
            print(f"- instant_delivery_price might already exist: {e}")

        try:
            conn.execute(
                text("ALTER TABLE services ADD COLUMN allow_by_name BOOLEAN DEFAULT 0")
            )
            print("- Added allow_by_name")
        except Exception as e:
            print(f"- allow_by_name might already exist: {e}")

        try:
            conn.execute(
                text(
                    "ALTER TABLE services ADD COLUMN by_name_price NUMERIC(10, 2) DEFAULT 0"
                )
            )
            print("- Added by_name_price")
        except Exception as e:
            print(f"- by_name_price might already exist: {e}")

        # 2. Add columns to 'order_items' table
        print("Migrating 'order_items' table...")
        try:
            conn.execute(
                text(
                    "ALTER TABLE order_items ADD COLUMN with_female_photographer BOOLEAN DEFAULT 0"
                )
            )
            print("- Added with_female_photographer")
        except Exception as e:
            print(f"- with_female_photographer might already exist: {e}")

        try:
            conn.execute(
                text(
                    "ALTER TABLE order_items ADD COLUMN female_photographer_price NUMERIC(10, 2) DEFAULT 0"
                )
            )
            print("- Added female_photographer_price")
        except Exception as e:
            print(f"- female_photographer_price might already exist: {e}")

        try:
            conn.execute(
                text("ALTER TABLE order_items ADD COLUMN is_instant BOOLEAN DEFAULT 0")
            )
            print("- Added is_instant")
        except Exception as e:
            print(f"- is_instant might already exist: {e}")

        try:
            conn.execute(
                text(
                    "ALTER TABLE order_items ADD COLUMN instant_price NUMERIC(10, 2) DEFAULT 0"
                )
            )
            print("- Added instant_price")
        except Exception as e:
            print(f"- instant_price might already exist: {e}")

        try:
            conn.execute(
                text("ALTER TABLE order_items ADD COLUMN is_by_name BOOLEAN DEFAULT 0")
            )
            print("- Added is_by_name")
        except Exception as e:
            print(f"- is_by_name might already exist: {e}")

        try:
            conn.execute(
                text(
                    "ALTER TABLE order_items ADD COLUMN by_name_price NUMERIC(10, 2) DEFAULT 0"
                )
            )
            print("- Added by_name_price")
        except Exception as e:
            print(f"- by_name_price might already exist: {e}")

        # 3. Create new tables (Gift System)
        # We can use metadata.create_all for this, but let's do it manually or rely on app restart if create_all is called there.
        # The app calls Base.metadata.create_all(bind=engine) in database.py usually.
        # Let's check if we need to force it here.

        from database.models import Base

        print("Creating new tables if they don't exist...")
        Base.metadata.create_all(bind=engine)
        print("New tables created (if any).")

        conn.commit()
        print("Migration complete!")


if __name__ == "__main__":
    migrate()
