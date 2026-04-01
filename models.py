from flask_sqlalchemy import SQLAlchemy
import json

db = SQLAlchemy()

class Student(db.Model):
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # Full name
    class_section = db.Column(db.String(20), nullable=False)
    roll_number = db.Column(db.Integer, nullable=False)
    email = db.Column(db.String(100), nullable=False)
    face_encoding = db.Column(db.Text, nullable=True)  # Store as JSON string
    photo = db.Column(db.Text, nullable=True)  # Base64 string

    def __repr__(self):
        return f'<Student {self.name}>'

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50), db.ForeignKey('student.id'), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False)
    recognized = db.Column(db.Boolean, default=True)
    status = db.Column(db.String(20), default='present')  # present, absent, late
    date = db.Column(db.Date, nullable=False)  # For easy date filtering
    attendance_type = db.Column(db.String(100), default='Capture Face and Attendance')  # Title/type of attendance

    student = db.relationship('Student', backref=db.backref('attendances', lazy=True))

    def __repr__(self):
        return f'<Attendance {self.student_id} at {self.timestamp}>'
