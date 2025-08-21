import sqlite3

# Connect to (or create) the database
conn = sqlite3.connect('complaints.db')

# Open and execute the schema.sql file
with open('schema.sql') as f:
    conn.executescript(f.read())

# Commit and close
conn.commit()
conn.close()

print("✅ Database initialized successfully.")
