import sqlite3

# Connect to database
conn = sqlite3.connect("job_tracker.db")

# Create cursor
cursor = conn.cursor()

# Create applications table
cursor.execute("""
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    role TEXT NOT NULL,
    status TEXT NOT NULL,
    application_date TEXT,
    interview_date TEXT,
    notes TEXT
)
""")

# Insert sample data
cursor.execute("""
INSERT INTO applications (
    company_name,
    role,
    status,
    application_date,
    interview_date,
    notes
)
VALUES (?, ?, ?, ?, ?, ?)
""", (
    "Google",
    "Software Engineer Intern",
    "Applied",
    "2026-05-29",
    "2026-06-10",
    "Applied through careers page"
))

# Save changes
conn.commit()

print("Sample application inserted successfully!")

# Close connection
conn.close()