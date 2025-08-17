#!/usr/bin/env python3
"""
Database migration script to add address column to clients table
"""
import asyncio
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

async def migrate():
    # Get database path from environment or use default
    db_path = os.getenv("DATABASE_PATH", "./data/agent.db")
    database_url = f"sqlite+aiosqlite:///{db_path}"
    
    engine = create_async_engine(database_url, echo=True)
    
    async with engine.begin() as conn:
        # Check if column already exists
        result = await conn.execute(text("PRAGMA table_info(clients)"))
        columns = result.fetchall()
        column_names = [col[1] for col in columns]
        
        if 'address' not in column_names:
            print("Adding address column to clients table...")
            await conn.execute(text(
                "ALTER TABLE clients ADD COLUMN address VARCHAR"
            ))
            print("✅ Migration completed successfully!")
        else:
            print("ℹ️ Address column already exists, skipping migration.")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(migrate())