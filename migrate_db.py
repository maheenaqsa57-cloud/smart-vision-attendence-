import sqlite3
import os

def migrate_attendance_table():
    """Migrate attendance table from employee_id to student_id and add missing columns"""

    db_path = 'instance/face_recognition.db'

    if not os.path.exists(db_path):
        print("Database not found, skipping migration")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Check current schema
    cursor.execute("PRAGMA table_info(attendance)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]

    print("Current attendance table columns:", column_names)

    if 'student_id' in column_names:
        print("Migration already done")
        conn.close()
        return

    # Create new table with correct schema
    cursor.execute('''
        CREATE TABLE attendance_new (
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

    # Copy data from old table to new table
    # Map employee_id to student_id, set default values for new columns
    cursor.execute('''
        INSERT INTO attendance_new (id, student_id, timestamp, recognized, status, date, attendance_type)
        SELECT id, employee_id, timestamp, recognized, 'present', date(timestamp), 'Capture Face and Attendance'
        FROM attendance
    ''')

    # Drop old table
    cursor.execute("DROP TABLE attendance")

    # Rename new table to attendance
    cursor.execute("ALTER TABLE attendance_new RENAME TO attendance")

    # Create index if needed
    cursor.execute("CREATE INDEX IF NOT EXISTS ix_attendance_student_id ON attendance (student_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS ix_attendance_date ON attendance (date)")

    conn.commit()
    conn.close()

    print("Migration completed successfully")

if __name__ == "__main__":
    migrate_attendance_table()
