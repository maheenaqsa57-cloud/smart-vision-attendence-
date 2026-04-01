#!/usr/bin/env python3
"""
Script to populate the face recognition database with sample data
for testing and demonstration purposes.
"""

from flask import Flask
from models import db, Student, Attendance
from datetime import datetime, date, timedelta
import random

app = Flask(__name__, instance_relative_config=False)
# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///face_recognition.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Sample students - 10th Grade Students in alphabetical order
sample_students = []


def populate_sample_data():
    """Populate database with sample employees and attendance records"""

    with app.app_context():
        # Create all tables
        db.create_all()

        # Add students if they don't exist
        for stu_data in sample_students:
            existing = Student.query.get(stu_data['id'])
            if not existing:
                # Generate a dummy face encoding for demo purposes
                # This creates a unique histogram-based encoding for each student
                import numpy as np
                import json

                # Create a unique encoding based on student ID
                base_encoding = np.random.rand(32) * 0.5 + 0.25  # Base random values
                # Add some uniqueness based on student ID
                id_hash = hash(stu_data['id']) % 1000
                np.random.seed(id_hash)
                unique_factor = np.random.rand(32) * 0.3
                dummy_encoding = (base_encoding + unique_factor).tolist()

                student = Student(
                    id=stu_data['id'],
                    name=stu_data['name'],
                    class_section=stu_data['class_section'],
                    roll_number=stu_data['roll_number'],
                    email=stu_data['email'],
                    face_encoding=json.dumps(dummy_encoding),  # Dummy face encoding for demo
                    photo=None  # No photo for sample data
                )
                db.session.add(student)
                print(f"Added student: {stu_data['name']} ({stu_data['id']}) with face encoding")

        db.session.commit()

        # Generate attendance records for the last 30 days
        students = Student.query.all()
        today = date.today()

        for i in range(30):  # Last 30 days
            record_date = today - timedelta(days=i)

            for student in students:
                # Random attendance status with realistic distribution
                rand = random.random()
                if rand < 0.8:  # 80% present
                    status = 'present'
                elif rand < 0.9:  # 10% late
                    status = 'late'
                else:  # 10% absent
                    status = 'absent'

                # Skip weekends for some students (realistic)
                if record_date.weekday() >= 5 and random.random() < 0.7:
                    continue

                # Create timestamp (random time during workday)
                if status == 'present':
                    hour = random.randint(8, 9)  # 8-9 AM
                elif status == 'late':
                    hour = random.randint(9, 11)  # 9-11 AM
                else:
                    continue  # No timestamp for absent

                minute = random.randint(0, 59)
                timestamp = datetime.combine(record_date, datetime.min.time().replace(hour=hour, minute=minute))

                # Check if attendance already exists
                existing_attendance = Attendance.query.filter_by(
                    student_id=student.id,
                    date=record_date
                ).first()

                if not existing_attendance:
                    attendance = Attendance(
                        student_id=student.id,
                        timestamp=timestamp,
                        recognized=True,
                        status=status,
                        date=record_date
                    )
                    db.session.add(attendance)
                    print(f"Added attendance: {student.name} - {status} on {record_date}")

        db.session.commit()
        print("\nSample data populated successfully!")

        # Print summary
        total_students = Student.query.count()
        total_attendance = Attendance.query.count()

        print(f"\nSummary:")
        print(f"- Total Students: {total_students}")
        print(f"- Total Attendance Records: {total_attendance}")

        # Show recent attendance
        print(f"\nRecent Attendance Records:")
        recent_attendance = Attendance.query.order_by(Attendance.timestamp.desc()).limit(10).all()
        for att in recent_attendance:
            print(f"- {att.student.name} ({att.student_id}): {att.status} on {att.date} at {att.timestamp.strftime('%H:%M')}")

if __name__ == '__main__':
    populate_sample_data()
