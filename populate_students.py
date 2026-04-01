#!/usr/bin/env python3
from flask import Flask
from models import db, Student
import json

app = Flask(__name__, instance_relative_config=False)
import os
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'face_recognition.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Import sample_students from populate_sample_data.py
from populate_sample_data import sample_students

with app.app_context():
    db.create_all()

    # Clear existing students if any
    Student.query.delete()
    db.session.commit()

    # Add students from sample_students list
    for stu_data in sample_students:
        # Check if student already exists
        existing = Student.query.get(stu_data['id'])
        if not existing:
            student = Student(
                id=stu_data['id'],
                name=stu_data['name'],
                class_section=stu_data['class_section'],
                roll_number=stu_data['roll_number'],
                email=stu_data['email'],
                face_encoding=None,  # Optional
                photo=None  # Optional
            )
            db.session.add(student)
            print(f"Added student: {stu_data['name']} (ID: {stu_data['id']}, Roll: {stu_data['roll_number']})")

    db.session.commit()

    # Print summary
    total_students = Student.query.count()
    print(f"\nSummary:")
    print(f"- Total Students Added: {total_students}")
    print("- All students are in 10th class")
    print("- Email: xyz@gmail.com for all")
    print("- Photos and face encodings are optional (set to None)")
