import sqlite3

conn = sqlite3.connect("job_tracker.db")

cursor = conn.cursor()

cursor.execute("SELECT * FROM applications")

rows = cursor.fetchall()

print("\nJob Applications:\n")

for row in rows:
    print(row)

conn.close()