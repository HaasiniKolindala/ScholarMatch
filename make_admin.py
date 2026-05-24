import asyncio
import sys
from app.database import connect_db, close_db, get_db

async def make_admin(username_or_email: str):
    await connect_db()
    db = get_db()

    user = await db.users.find_one({
        "$or": [
            {"username": username_or_email},
            {"email": username_or_email}
        ]
    })

    if not user:
        print(f"User not found: {username_or_email}")
        await close_db()
        return

    result = await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"role": "admin"}}
    )

    if result.modified_count > 0:
        print(f"Successfully updated user {user['username']} to 'admin' role.")
    else:
        print(f"User {user['username']} is already an admin or update failed.")

    await close_db()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python make_admin.py <username_or_email>")
        sys.exit(1)
    
    asyncio.run(make_admin(sys.argv[1]))
