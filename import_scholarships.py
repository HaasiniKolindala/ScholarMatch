import pandas as pd
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "scholarship_db")

async def import_csv():
    excel_file = "dataset_combined.xlsx"
    
    if not os.path.exists(excel_file):
        print(f"Error: {excel_file} not found in the current directory.")
        print("Please place your Excel file in the 'backend' folder and name it 'dataset_combined.xlsx'.")
        return

    try:
        df = pd.read_excel(excel_file)
        
        # Connect to DB
        client = AsyncIOMotorClient(MONGO_URI)
        db = client[DB_NAME]
        
        # Convert dataframe to list of dictionaries
        records = df.to_dict('records')
        
        if not records:
            print("The Excel file is empty.")
            return

        # Prepare records: ensure necessary fields are present, handle NaNs
        processed_records = []
        for index, row in enumerate(records):
            # Mapping common Excel column names to our expected database fields.
            # Modify this if your Excel has slightly different column names!
            
            processed_record = {
                "scholarship_id": str(row.get('scholarship_id', f'SCH-{index:04d}')),
                "name": str(row.get('name', row.get('scholarship_name', 'Unnamed Scholarship'))),
                "description": str(row.get('description', '')),
                "category": str(row.get('category', 'General')),
                "min_cgpa": float(row.get('min_cgpa', row.get('gpa', 0.0))),
                "income_limit": int(row.get('income_limit', row.get('income', 999999999))),
                "skills": str(row.get('skills', '')),
                "interests": str(row.get('interests', '')),
                "state": str(row.get('state', 'All')),
                "degree": str(row.get('degree', 'All')),
                "amount": int(row.get('amount', 0)),
                "provider": str(row.get('provider', 'Unknown Provider')),
                "url": str(row.get('url', row.get('link', ''))),
            }
            
            processed_records.append(processed_record)
            
        print(f"Importing {len(processed_records)} scholarships into the database...")
        
        # Clear existing data (optional - uncomment if you want to wipe old data first)
        # await db.scholarships.delete_many({})
        
        # Insert new data
        result = await db.scholarships.insert_many(processed_records)
        
        print(f"Successfully imported {len(result.inserted_ids)} scholarships!")
        print("Run your backend server and check the Dashboard.")
        
    except Exception as e:
        print(f"An error occurred during import: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(import_csv())
