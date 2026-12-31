
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "fruitai_users.db"

email = "burugushivaramburugushivaram@gmail.com"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute(
    "UPDATE users SET is_admin = 1 WHERE email = ?",
    (email,)
)

if cursor.rowcount == 1:
    print("SUCCESS: Admin access enabled.")
elif cursor.rowcount == 0:
    print("Account not found. Check the registered email.")
else:
    print("Multiple accounts updated. Please check the database.")

conn.commit()
conn.close()
