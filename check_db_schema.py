#!/usr/bin/env python3
"""
Check current database schema
"""
import asyncio
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

async def check_schema():
    db_path = os.getenv("DATABASE_PATH", "./data/agent.db")
    database_url = f"sqlite+aiosqlite:///{db_path}"
    
    engine = create_async_engine(database_url, echo=False)
    
    async with engine.begin() as conn:
        # Check clients table schema
        print("=== Clients Table Schema ===")
        result = await conn.execute(text("PRAGMA table_info(clients)"))
        columns = result.fetchall()
        
        for col in columns:
            cid, name, col_type, notnull, default, pk = col
            nullable = "NOT NULL" if notnull else "NULL"
            print(f"{name}: {col_type} {nullable} {f'DEFAULT {default}' if default else ''}")
        
        # Check if we have any data
        print("\n=== Data Check ===")
        count_result = await conn.execute(text("SELECT COUNT(*) FROM clients"))
        count = count_result.scalar()
        print(f"Number of clients: {count}")
        
        if count > 0:
            sample_result = await conn.execute(text("SELECT * FROM clients LIMIT 1"))
            sample = sample_result.fetchone()
            if sample:
                print("\nSample client:")
                for key, value in zip([col[1] for col in columns], sample):
                    print(f"  {key}: {value}")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_schema())