#!/usr/bin/env python3
"""Seed categories, items, and a demo API key."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import Base, SessionLocal, engine
from app.deps import generate_api_key
from app.models import ApiKey, Category, Item


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Category).count() == 0:
            networking = Category(slug="networking", name="Networking", description="Routers and switches")
            storage = Category(slug="storage", name="Storage", description="Disks and arrays")
            db.add_all([networking, storage])
            db.flush()

            db.add_all(
                [
                    Item(
                        sku="NET-RTR-100",
                        name="Edge Router 100",
                        description="1G edge router",
                        price_cents=12050,
                        category_id=networking.id,
                    ),
                    Item(
                        sku="STO-SSD-1T",
                        name="NVMe SSD 1TB",
                        price_cents=8999,
                        category_id=storage.id,
                    ),
                ]
            )

        if db.query(ApiKey).count() == 0:
            plain, hashed = generate_api_key()
            db.add(ApiKey(name="default", key_hash=hashed))
            db.commit()
            print(f"Seeded data. Demo API key (save securely): {plain}")
        else:
            db.commit()
            print("Seed skipped: data already present.")
    finally:
        db.close()


if __name__ == "__main__":
    main()