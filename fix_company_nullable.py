#!/usr/bin/env python3
"""
Fix company field to be nullable with default value
"""
import asyncio
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

async def fix_company_field():
    db_path = os.getenv("DATABASE_PATH", "./data/agent.db")
    database_url = f"sqlite+aiosqlite:///{db_path}"
    
    engine = create_async_engine(database_url, echo=True)
    
    async with engine.begin() as conn:
        # SQLite doesn't support ALTER COLUMN directly, so we need to recreate the table
        print("Fixing company field to be nullable...")
        
        # Create new table with correct schema
        await conn.execute(text("""
            CREATE TABLE clients_new (
                id VARCHAR PRIMARY KEY,
                name VARCHAR NOT NULL,
                email VARCHAR NOT NULL,
                phone VARCHAR NOT NULL,
                company VARCHAR DEFAULT 'Independent',
                address VARCHAR,
                created_at DATETIME,
                updated_at DATETIME,
                is_active BOOLEAN DEFAULT 1
            )
        """))
        
        # Copy data from old table to new table
        await conn.execute(text("""
            INSERT INTO clients_new (id, name, email, phone, company, address, created_at, updated_at, is_active)
            SELECT id, name, email, phone, company, address, created_at, updated_at, is_active
            FROM clients
        """))
        
        # Drop old table
        await conn.execute(text("DROP TABLE clients"))
        
        # Rename new table to clients
        await conn.execute(text("ALTER TABLE clients_new RENAME TO clients"))
        
        print("✅ Company field fixed successfully!")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(fix_company_field())