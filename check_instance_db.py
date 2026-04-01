import sqlite3

conn = sqlite3.connect('instance/face_recognition.db')
cursor = conn.cursor()

# Check tables
cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = cursor.fetchall()
print('Instance DB tables:', tables)

# Check student count if table exists
if ('student',) in tables:
    cursor.execute('SELECT COUNT(*) FROM student')
    count = cursor.fetchone()
    print('Instance DB student count:', count[0])
else:
    print('No student table in instance DB')

conn.close()
