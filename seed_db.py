import asyncio
import pandas as pd
from app.database import connect_db, close_db, get_db
import os

async def seed_scholarships():
    await connect_db()
    db = get_db()
    
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ml", "scholarships.csv")
    
    if not os.path.exists(csv_path):
        print(f"CSV not found at {csv_path}. Run ml/train_model.py first.")
        await close_db()
        return

    print("Reading CSV...")
    df = pd.read_csv(csv_path)
    
    # Convert to dict
    records = df.to_dict(orient="records")
    
    print(f"Dropping existing scholarships collection (if any)...")
    await db.scholarships.drop()
    
    print(f"Inserting {len(records)} records into MongoDB...")
    await db.scholarships.insert_many(records)
    
    print("Database seeding completed.")
    await close_db()

if __name__ == "__main__":
    asyncio.run(seed_scholarships())
