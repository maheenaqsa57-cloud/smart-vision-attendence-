import sqlite3

# Connect to the database
conn = sqlite3.connect('instance/face_recognition.db')
cursor = conn.cursor()

# Get table info for attendance table
cursor.execute("PRAGMA table_info(attendance)")
columns = cursor.fetchall()

print("Attendance table schema:")
for col in columns:
    print(f"  {col[1]}: {col[2]} {'PRIMARY KEY' if col[5] else ''}")

conn.close()
