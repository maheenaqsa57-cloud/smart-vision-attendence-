#!/usr/bin/env python3
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'face_recognition.db')
print(f'Database path: {db_path}')
print(f'Database exists: {os.path.exists(db_path)}')

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f'Tables in database: {tables}')

    # Check if attendance table exists
    if ('attendance',) not in tables:
        print('ERROR: attendance table is missing!')
        print('Creating attendance table...')

        cursor.execute('''
            CREATE TABLE attendance (
                id INTEGER PRIMARY KEY,
                student_id VARCHAR(50) NOT NULL,
                timestamp DATETIME NOT NULL,
                recognized BOOLEAN DEFAULT 1,
                status VARCHAR(20) DEFAULT 'present',
                date DATE NOT NULL,
                attendance_type VARCHAR(100) DEFAULT 'Capture Face and Attendance',
                FOREIGN KEY (student_id) REFERENCES student (id)
            )
        ''')
        conn.commit()
        print('Attendance table created successfully!')
    else:
        print('Attendance table exists.')

    # Check student table
    if ('student',) not in tables:
        print('ERROR: student table is missing!')
    else:
        print('Student table exists.')

    conn.close()
else:
    print('Database file does not exist')
