#!/usr/bin/env python3
from flask import Flask
from models import db, Student

app = Flask(__name__)
import os
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'face_recognition.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    students = Student.query.all()
    print(f"Total students: {len(students)}")
    for s in students[:5]:
        print(f"{s.id}: {s.name} - Roll: {s.roll_number}, Class: {s.class_section}, Email: {s.email}")
    if len(students) == 62:
        print("All 62 students have been successfully added!")
    else:
        print(f"Expected 62 students, but found {len(students)}")
