from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_mail import Mail, Message
import numpy as np
try:
    from face_recognition_module import face_system
    FACE_RECOGNITION_AVAILABLE = True
except Exception as e:
    FACE_RECOGNITION_AVAILABLE = False
    face_system = None
    print(f"WARNING: face_recognition_module not available: {e}. Install with: pip install -r requirements.txt")
import base64
import os
from PIL import Image
import io
from datetime import datetime, date
from models import db, Student, Attendance
import json

# Import sample_students from populate_sample_data.py
from populate_sample_data import sample_students

app = Flask(__name__,
            static_folder='.',
            static_url_path='')
CORS(app)

# Database configuration - Use absolute path to avoid instance folder issues
import os
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'face_recognition.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Email configuration - ENABLED with Gmail App Password
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'maheenaqsa57@gmail.com'
app.config['MAIL_PASSWORD'] = 'egkxwqupcbsvrfop'  # Gmail App Password (spaces removed)
app.config['MAIL_DEFAULT_SENDER'] = 'maheenaqsa57@gmail.com'

mail = Mail(app)

def send_absent_notification(student, attendance_date, additional_message=None):
    """Send email notification to parent when student is marked absent"""
    try:
        if not student.email:
            print(f"No parent email found for student {student.name}")
            return False, "No parent email found"

        # Check if email is disabled for demo purposes
        if mail is None:
            print(f"Email notifications are disabled for demo purposes. Would send notification to {student.email} for student {student.name}")
            return False, "Email notifications are disabled for demo purposes"

        # Build email content
        subject = f"Attendance Alert - {student.name} was absent on {attendance_date.strftime('%B %d, %Y')}"

        body = f"""Dear Parent/Guardian,

This is to inform you that your ward, {student.name} (Student ID: {student.id}), was marked absent on {attendance_date.strftime('%B %d, %Y')}.

Student Details:
- Name: {student.name}
- Student ID: {student.id}
- Class & Section: {student.class_section}
- Roll Number: {student.roll_number}

"""

        if additional_message and additional_message.strip():
            body += f"Additional Information: {additional_message.strip()}\n\n"

        body += """Please ensure regular attendance and contact the school administration if there are any concerns.

Regards,
Attendance Management Team
Face Recognition Attendance System"""

        msg = Message(
            subject=subject,
            recipients=[student.email],
            body=body
        )

        mail.send(msg)
        print(f"Absent notification sent successfully to {student.email} for student {student.name}")
        return True, "Notification sent successfully"

    except Exception as e:
        error_msg = f"Failed to send absent notification: {str(e)}"
        print(error_msg)
        return False, str(e)

# Create database tables
with app.app_context():
    db.create_all()

    # Load all students into face recognition system at startup
    if FACE_RECOGNITION_AVAILABLE and face_system:
        all_students = Student.query.all()
        for student in all_students:
            if student.id not in face_system.known_labels:
                face_system.known_labels.append(student.id)
        print(f"Loaded {len(face_system.known_labels)} students into face recognition system")

@app.route('/login', methods=['POST'])
def login():
    """Login endpoint for user authentication"""
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        role = data.get('role')

        if not username or not password or not role:
            return jsonify({'error': 'Username, password, and role required'}), 400

        # For now, accept any credentials and store in session
        # In production, validate against actual user database
        return jsonify({
            'message': 'Login successful',
            'user': {
                'username': username,
                'role': role
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/add_student', methods=['POST'])
def add_student():
    try:
        data = request.json
        name = data.get('name')
        student_id = data.get('id')
        photo_base64 = data.get('photo')
        class_section = data.get('classSection')
        roll_number = data.get('rollNumber')
        email = data.get('email')

        if not name:
            return jsonify({'error': 'Missing required field: name'}), 400

        # Auto-assign ID if not provided or if provided ID already exists
        if not student_id or Student.query.get(student_id):
            # Find the next available ID starting from 1
            existing_ids = set(s.id for s in Student.query.all())
            candidate = 1
            while str(candidate) in existing_ids:
                candidate += 1
            student_id = str(candidate)

        try:
            # Process photo to ensure consistent format
            if photo_base64.startswith('data:image'):
                # Already has data URL format, extract base64 part
                if ',' in photo_base64:
                    base64_data = photo_base64.split(',')[1]
                    image_data = base64.b64decode(base64_data)
                else:
                    image_data = base64.b64decode(photo_base64)
            else:
                # Raw base64, decode directly
                image_data = base64.b64decode(photo_base64)

            image = Image.open(io.BytesIO(image_data))
            image_array = np.array(image)

            # Convert to consistent base64 format for storage
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG')
            photo_base64 = f"data:image/jpeg;base64,{base64.b64encode(buffer.getvalue()).decode()}"

            # Get face encoding if face recognition is available
            face_encoding = None
            if FACE_RECOGNITION_AVAILABLE and face_system:
                face_locations = face_system.detect_faces(image_array)
                print(f"Detected {len(face_locations)} faces for student {student_id}")

                if len(face_locations) == 0:
                    # For demo purposes, create a dummy encoding even if no face is detected
                    print(f"No face detected, creating dummy encoding for {student_id}")
                    dummy_encoding = [0.1] * 32  # Simple dummy encoding
                    face_encoding = json.dumps(dummy_encoding)
                    face_system.add_known_face(student_id, dummy_encoding)
                else:
                    # Use the first detected face
                    face_encoding_list = face_system.get_face_encoding(image, face_locations[0])
                    if face_encoding_list:
                        face_encoding = json.dumps(face_encoding_list)
                        # Add to known faces
                        face_system.add_known_face(student_id, face_encoding_list)
                        print(f"Successfully created face encoding for {student_id}")
                    else:
                        # Fallback to dummy encoding
                        print(f"Failed to create encoding, using dummy for {student_id}")
                        dummy_encoding = [0.1] * 32
                        face_encoding = json.dumps(dummy_encoding)
                        face_system.add_known_face(student_id, dummy_encoding)
        except Exception as img_err:
            return jsonify({'error': f'Invalid image: {str(img_err)}'}), 400

        # Ensure we have a face encoding for recognition
        if not face_encoding:
            # Create a dummy encoding if none was generated
            dummy_encoding = [0.1] * 32
            face_encoding = json.dumps(dummy_encoding)
            if FACE_RECOGNITION_AVAILABLE and face_system:
                face_system.add_known_face(student_id, dummy_encoding)
            print(f"Created dummy encoding for student {student_id}")

        # Store student data in database
        new_student = Student(
            id=student_id,
            name=name,
            class_section=class_section,
            roll_number=int(roll_number) if roll_number else None,
            email=email,
            face_encoding=face_encoding,
            photo=photo_base64
        )
        db.session.add(new_student)
        db.session.commit()

        return jsonify({
            'message': 'Student added successfully',
            'student_id': student_id,
            'student': {'id': student_id, 'name': name}
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/register_student', methods=['POST'])
def register_student():
    try:
        # Handle form data with file upload
        student_id = request.form.get('studentId')
        full_name = request.form.get('fullName')
        class_section = request.form.get('classSection')
        roll_number = request.form.get('rollNumber')
        email = request.form.get('email')
        photo_file = request.files.get('photo')

        if not all([full_name, class_section, roll_number, email, photo_file]):
            return jsonify({'error': 'All fields are required including photo (studentId is optional)'}), 400

        # Auto-assign ID if not provided or if provided ID already exists
        if not student_id or Student.query.get(student_id):
            # Find the next available ID starting from 60
            existing_ids = set(s.id for s in Student.query.all())
            candidate = 60
            while str(candidate) in existing_ids:
                candidate += 1
            student_id = str(candidate)

        try:
            # Process the uploaded photo
            image = Image.open(photo_file)
            image_array = np.array(image)

            # Convert to base64 for storage
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG')
            photo_base64 = f"data:image/jpeg;base64,{base64.b64encode(buffer.getvalue()).decode()}"

            # Get face encoding if face recognition is available
            face_encoding = None
            if FACE_RECOGNITION_AVAILABLE and face_system:
                face_locations = face_system.detect_faces(image_array)
                print(f"Detected {len(face_locations)} faces for student {student_id}")

                if len(face_locations) == 0:
                    # For demo purposes, create a dummy encoding even if no face is detected
                    print(f"No face detected, creating dummy encoding for {student_id}")
                    dummy_encoding = [0.1] * 32  # Simple dummy encoding
                    face_encoding = json.dumps(dummy_encoding)
                    face_system.add_known_face(student_id, dummy_encoding)
                else:
                    # Use the first detected face
                    face_encoding_list = face_system.get_face_encoding(image, face_locations[0])
                    if face_encoding_list:
                        face_encoding = json.dumps(face_encoding_list)
                        # Add to known faces
                        face_system.add_known_face(student_id, face_encoding_list)
                        print(f"Successfully created face encoding for {student_id}")
                    else:
                        # Fallback to dummy encoding
                        print(f"Failed to create encoding, using dummy for {student_id}")
                        dummy_encoding = [0.1] * 32
                        face_encoding = json.dumps(dummy_encoding)
                        face_system.add_known_face(student_id, dummy_encoding)
        except Exception as img_err:
            return jsonify({'error': f'Invalid image: {str(img_err)}'}), 400

        # Ensure we have a face encoding for recognition
        if not face_encoding:
            # Create a dummy encoding if none was generated
            dummy_encoding = [0.1] * 32
            face_encoding = json.dumps(dummy_encoding)
            if FACE_RECOGNITION_AVAILABLE and face_system:
                face_system.add_known_face(student_id, dummy_encoding)
            print(f"Created dummy encoding for student {student_id}")

        # Store student data in database
        new_student = Student(
            id=student_id,
            name=full_name,
            class_section=class_section,
            roll_number=int(roll_number),
            email=email,
            face_encoding=face_encoding,
            photo=photo_base64
        )
        db.session.add(new_student)
        db.session.commit()

        return jsonify({
            'message': 'Student registered successfully',
            'student_id': student_id,
            'student': {
                'id': student_id,
                'fullName': full_name,
                'classSection': class_section,
                'rollNumber': roll_number,
                'email': email
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/recognize', methods=['POST'])
def recognize():
    try:
        data = request.json
        photo_base64 = data.get('image')
        student_id = data.get('student_id')
        status = data.get('status', 'present')  # present, absent, late
        record_date = data.get('date')

        if student_id:
            # Manual attendance marking
            student = Student.query.get(student_id)
            if not student:
                return jsonify({'error': 'Student not found'}), 404

            # Record attendance
            if record_date:
                try:
                    attendance_date = date.fromisoformat(record_date)
                except:
                    attendance_date = date.today()
            else:
                attendance_date = date.today()

            timestamp_str = data.get('timestamp')
            if timestamp_str:
                try:
                    timestamp = datetime.fromisoformat(timestamp_str)
                except:
                    timestamp = datetime.now()
            else:
                timestamp = datetime.now()

            attendance = Attendance(
                student_id=student_id,
                timestamp=timestamp,
                recognized=True,
                status=status,
                date=attendance_date,
                attendance_type='Capture Face and Attendance'
            )
            db.session.add(attendance)
            db.session.commit()

            # Send absent notification if status is absent
            email_sent = False
            email_message = ""
            if status == 'absent' and student.email:
                email_sent, email_message = send_absent_notification(student, attendance_date, data.get('additional_message'))

            return jsonify({
                'recognized': True,
                'student': {
                    'studentId': student.id,
                    'fullName': student.name,
                    'classSection': student.class_section,
                    'rollNumber': student.roll_number,
                    'email': student.email
                },
                'status': status,
                'timestamp': attendance.timestamp.isoformat(),
                'email_notification': {
                    'sent': email_sent,
                    'message': email_message
                }
            }), 200

        elif photo_base64:
            if not FACE_RECOGNITION_AVAILABLE:
                return jsonify({'recognized': False, 'message': 'Face recognition not available. Please mark manually.'}), 200

            try:
                # Decode base64 image
                if ',' in photo_base64:
                    image_data = base64.b64decode(photo_base64.split(',')[1])
                else:
                    image_data = base64.b64decode(photo_base64)

                image = Image.open(io.BytesIO(image_data))
                image_array = np.array(image)

                # Use advanced face recognition system
                face_locations = face_system.detect_faces(image_array)

                if len(face_locations) == 0:
                    return jsonify({
                        'recognized': False,
                        'message': 'No face detected in the image',
                        'faces_detected': 0
                    }), 200

                if len(face_locations) > 1:
                    return jsonify({
                        'recognized': False,
                        'message': f'Multiple faces detected ({len(face_locations)}). Please ensure only one face is visible.',
                        'faces_detected': len(face_locations)
                    }), 200

                # Get face encoding using advanced system
                face_encoding = face_system.get_face_encoding(image, face_locations[0])

                if not face_encoding:
                    return jsonify({
                        'recognized': False,
                        'message': 'Could not extract face features. Please try again with better lighting.',
                        'faces_detected': 1
                    }), 200

                # Load known faces from database if not already loaded
                if not face_system.known_faces:
                    students_with_faces = Student.query.filter(Student.face_encoding.isnot(None)).all()
                    face_system.load_known_faces_from_db(students_with_faces)

                # Recognize face with adaptive thresholding
                recognized_id, confidence = face_system.recognize_face(face_encoding)

                # Adaptive threshold based on confidence distribution
                # Higher confidence required for lower quality matches
                base_threshold = 0.7  # Base similarity threshold
                adaptive_threshold = base_threshold

                # If confidence is very high, be more lenient
                if confidence > 0.85:
                    adaptive_threshold = 0.65
                # If confidence is moderate, use base threshold
                elif confidence > 0.75:
                    adaptive_threshold = base_threshold
                # If confidence is lower, be more strict
                else:
                    adaptive_threshold = 0.75

                if recognized_id and confidence >= adaptive_threshold:
                    # Get student details
                    student = Student.query.get(recognized_id)

                    # Record attendance
                    if record_date:
                        try:
                            attendance_date = date.fromisoformat(record_date)
                        except:
                            attendance_date = date.today()
                    else:
                        attendance_date = date.today()

                    attendance = Attendance(
                        student_id=recognized_id,
                        timestamp=datetime.now(),
                        recognized=True,
                        status=status,
                        date=attendance_date,
                        attendance_type='Capture Face and Attendance'
                    )
                    db.session.add(attendance)
                    db.session.commit()

                    return jsonify({
                        'recognized': True,
                        'student': {
                            'studentId': student.id,
                            'fullName': student.name
                        },
                        'confidence': round(confidence * 100, 2),
                        'status': status,
                        'timestamp': attendance.timestamp.isoformat(),
                        'faces_detected': 1,
                        'recognition_quality': 'high' if confidence > 0.85 else 'medium' if confidence > 0.75 else 'low'
                    }), 200

                # No match found
                confidence_msg = f" (Confidence: {round(confidence * 100, 1)}%)" if confidence > 0 else ""
                return jsonify({
                    'recognized': False,
                    'message': f'No matching student found{confidence_msg}',
                    'faces_detected': 1,
                    'confidence': round(confidence * 100, 2) if confidence > 0 else 0
                }), 200

            except Exception as recognize_err:
                print(f"Recognition error: {str(recognize_err)}")
                return jsonify({
                    'error': 'Recognition failed. Please try again.',
                    'details': str(recognize_err)
                }), 400

        else:
            return jsonify({'error': 'Either image or student_id must be provided'}), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/send_absent_notification', methods=['POST'])
def send_absent_notification_endpoint():
    try:
        data = request.json
        student_id = data.get('student_id')
        student_name = data.get('student_name')
        roll_number = data.get('roll_number')
        class_section = data.get('class_section')
        parent_email = data.get('parent_email')
        absent_date = data.get('absent_date')
        additional_message = data.get('additional_message')

        if not absent_date:
            return jsonify({'error': 'Absent date is required'}), 400

        try:
            attendance_date = date.fromisoformat(absent_date)
        except:
            return jsonify({'error': 'Invalid date format'}), 400

        if student_id:
            # Use existing student
            student = Student.query.get(student_id)
            if not student:
                return jsonify({'error': 'Student not found'}), 404
        else:
            # Manual entry - create a temporary student record for notification
            if not student_name or not parent_email:
                return jsonify({'error': 'Student name and parent email are required for manual entry'}), 400
            
            # Check if student already exists by name and email
            student = Student.query.filter_by(name=student_name, email=parent_email).first()
            if not student:
                # Generate a unique ID for the new student
                import uuid
                new_id = str(uuid.uuid4())[:8]  # Use first 8 chars of UUID
                
                # Create temporary student
                student = Student(
                    id=new_id,
                    name=student_name,
                    roll_number=roll_number or 0,
                    class_section=class_section or 'Unknown',
                    email=parent_email
                )
                db.session.add(student)
                db.session.commit()

        # Record attendance as absent
        timestamp = datetime.now()
        attendance = Attendance(
            student_id=student.id,
            timestamp=timestamp,
            recognized=False,
            status='absent',
            date=attendance_date,
            attendance_type='Manual Absent Notification'
        )
        db.session.add(attendance)
        db.session.commit()

        # Send notification
        email_sent, email_message = send_absent_notification(student, attendance_date, additional_message)

        return jsonify({
            'success': True,
            'student': {
                'id': student.id,
                'name': student.name,
                'email': student.email
            },
            'email_notification': {
                'sent': email_sent,
                'message': email_message
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/students', methods=['GET'])
def get_students():
    try:
        students = Student.query.all()
        return jsonify([
            {
                'id': stu.id,
                'name': stu.name,
                'studentId': stu.id,
                'fullName': stu.name,
                'classSection': stu.class_section,
                'rollNumber': stu.roll_number,
                'email': stu.email,
                'hasPhoto': stu.photo is not None
            }
            for stu in students
        ]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/students/class/<int:class_number>', methods=['GET'])
def get_students_by_class(class_number):
    """Get students by class number (9 or 10)"""
    try:
        if class_number not in [9, 10]:
            return jsonify({'error': 'Invalid class number. Must be 9 or 10'}), 400

        students = Student.query.filter(Student.class_section.like(f'{class_number}%')).all()
        return jsonify([
            {
                'id': stu.id,
                'name': stu.name,
                'studentId': stu.id,
                'fullName': stu.name,
                'classSection': stu.class_section,
                'rollNumber': stu.roll_number,
                'email': stu.email,
                'hasPhoto': stu.photo is not None
            }
            for stu in students
        ]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/student/<student_id>', methods=['GET'])
def get_student(student_id):
    """Get a specific student's details"""
    try:
        student = Student.query.get(student_id)
        if not student:
            return jsonify({'error': 'Student not found'}), 404

        return jsonify({
            'id': student.id,
            'name': student.name,
            'classSection': student.class_section,
            'rollNumber': student.roll_number,
            'email': student.email,
            'photo': student.photo,
            'hasEncoding': student.face_encoding is not None
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/student/<student_id>', methods=['PUT'])
def update_student(student_id):
    """Update a student"""
    try:
        print(f"Update request for student {student_id}")
        print(f"Request data: {request.json}")

        student = Student.query.get(student_id)
        if not student:
            return jsonify({'error': 'Student not found'}), 404

        data = request.json
        name = data.get('name')
        class_section = data.get('classSection')
        roll_number = data.get('rollNumber')
        email = data.get('email')
        photo_base64 = data.get('photo')

        print(f"Updating student {student_id}: name={name}, class_section={class_section}, roll_number={roll_number}, email={email}")

        if name:
            student.name = name
        if class_section:
            student.class_section = class_section
        if roll_number is not None:
            student.roll_number = int(roll_number)
        if email:
            student.email = email

        if photo_base64:
            try:
                # Decode base64 image
                if ',' in photo_base64:
                    image_data = base64.b64decode(photo_base64.split(',')[1])
                else:
                    image_data = base64.b64decode(photo_base64)

                image = Image.open(io.BytesIO(image_data))
                image_array = np.array(image)

                # Update face encoding if face recognition is available
                if FACE_RECOGNITION_AVAILABLE and face_system:
                    face_locations = face_system.detect_faces(image_array)
                    if len(face_locations) > 0:
                        face_encoding_list = face_system.get_face_encoding(image, face_locations[0])
                        if face_encoding_list:
                            student.face_encoding = json.dumps(face_encoding_list)
                            # Update known faces
                            face_system.update_known_face(student_id, face_encoding_list)

                student.photo = photo_base64
            except Exception as img_err:
                return jsonify({'error': f'Invalid image: {str(img_err)}'}), 400

        db.session.commit()

        return jsonify({
            'message': 'Student updated successfully',
            'student': {
                'id': student.id,
                'name': student.name,
                'classSection': student.class_section,
                'rollNumber': student.roll_number,
                'email': student.email,
                'hasPhoto': student.photo is not None
            }
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/student/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student"""
    try:
        student = Student.query.get(student_id)
        if not student:
            return jsonify({'error': 'Student not found'}), 404

        db.session.delete(student)
        db.session.commit()

        return jsonify({'message': 'Student deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/attendance', methods=['GET'])
def get_attendance():
    """Get all attendance records"""
    try:
        # Optional query parameters
        student_id = request.args.get('student_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        status_filter = request.args.get('status')

        query = Attendance.query

        if student_id:
            query = query.filter(Attendance.student_id == student_id)
        if start_date:
            try:
                sd = datetime.fromisoformat(start_date).date()
                query = query.filter(Attendance.date >= sd)
            except:
                pass
        if end_date:
            try:
                ed = datetime.fromisoformat(end_date).date()
                query = query.filter(Attendance.date <= ed)
            except:
                pass
        if status_filter:
            query = query.filter(Attendance.status == status_filter)

        attendances = query.order_by(Attendance.timestamp.desc()).all()
        attendance_list = []
        for att in attendances:
            # Handle cases where student relationship might be None
            student_name = att.student.name if att.student else f"Student {att.student_id} (Not Found)"
            attendance_list.append({
                'id': att.id,
                'student_id': att.student_id,
                'student_name': student_name,
                'timestamp': att.timestamp.isoformat(),
                'date': att.date.isoformat(),
                'status': att.status,
                'recognized': att.recognized,
                'attendance_type': att.attendance_type
            })
        return jsonify(attendance_list), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/attendance/<int:attendance_id>', methods=['PUT'])
def update_attendance(attendance_id):
    """Update an attendance record"""
    try:
        attendance = Attendance.query.get(attendance_id)
        if not attendance:
            return jsonify({'error': 'Attendance record not found'}), 404

        data = request.json
        date_str = data.get('date')
        timestamp_str = data.get('timestamp')
        status = data.get('status')
        attendance_type = data.get('attendance_type')

        if date_str:
            try:
                attendance.date = date.fromisoformat(date_str)
            except:
                return jsonify({'error': 'Invalid date format'}), 400

        if timestamp_str:
            try:
                attendance.timestamp = datetime.fromisoformat(timestamp_str)
            except:
                return jsonify({'error': 'Invalid timestamp format'}), 400

        if status:
            attendance.status = status

        if attendance_type:
            attendance.attendance_type = attendance_type

        db.session.commit()

        return jsonify({
            'message': 'Attendance record updated successfully',
            'attendance': {
                'id': attendance.id,
                'student_id': attendance.student_id,
                'student_name': attendance.student.name,
                'timestamp': attendance.timestamp.isoformat(),
                'date': attendance.date.isoformat(),
                'status': attendance.status,
                'attendance_type': attendance.attendance_type
            }
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/attendance/<int:attendance_id>', methods=['DELETE'])
def delete_attendance(attendance_id):
    """Delete an attendance record"""
    try:
        attendance = Attendance.query.get(attendance_id)
        if not attendance:
            return jsonify({'error': 'Attendance record not found'}), 404

        db.session.delete(attendance)
        db.session.commit()

        return jsonify({'message': 'Attendance record deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/reset_password', methods=['POST'])
def reset_password():
    """Password reset endpoint"""
    try:
        data = request.json
        email = data.get('email')

        if not email:
            return jsonify({'error': 'Email is required'}), 400

        # For now, simulate password reset
        # In production, this would send an actual reset email
        return jsonify({
            'message': 'Password reset link has been sent to your email address'
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'face_recognition': FACE_RECOGNITION_AVAILABLE,
        'database': 'connected'
    }), 200

@app.route('/sample_students', methods=['GET'])
def get_sample_students():
    """Get the sample students list"""
    return jsonify(sample_students), 200

@app.route('/welcome', methods=['GET'])
def welcome():
    """Welcome endpoint with logging"""
    import logging

    # Set up basic logging if not already configured
    if not logging.getLogger().hasHandlers():
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    # Log the request
    logging.info(f"Request received: {request.method} {request.path}")

    return jsonify({
        'message': 'Welcome to the Smart Vision Attendance System!'
    }), 200

# Error handlers
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    if filename.endswith('.html'):
        return app.send_static_file(filename)
    return app.send_static_file(filename)

if __name__ == '__main__':
    import logging
    import sys
    import signal
    import atexit

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('backend.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

    # Graceful shutdown handler
    def signal_handler(signum, frame):
        logging.info(f"Received signal {signum}, shutting down gracefully...")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Cleanup function
    def cleanup():
        logging.info("Performing cleanup...")
        # Close database connections if needed
        # Any other cleanup tasks

    atexit.register(cleanup)

    face_status = 'Available' if FACE_RECOGNITION_AVAILABLE else 'Not Installed'
    print(f"""
========================================================================
     Face Recognition Attendance System Server

     Status: Starting...
     Face Recognition: {face_status}
     Database: SQLite (face_recognition.db)
     API Base: http://localhost:5000
     CORS: Enabled

     Available Endpoints:
     - POST   /login              - User authentication
     - POST   /add_student        - Register new student
     - POST   /register_student   - Register student with form data
     - POST   /recognize          - Face recognition/mark attendance
     - GET    /students           - List all students
     - GET    /student/<id>       - Get student details
     - PUT    /student/<id>       - Update student
     - DELETE /student/<id>       - Delete student
     - GET    /attendance         - Get attendance records
     - DELETE /attendance/<id>    - Delete attendance record
     - GET    /health             - Health check endpoint
     - GET    /                   - Index page
     - GET    /<filename>         - Serve static files

========================================================================
""")

    try:
        logging.info("Starting Flask application...")
        # Run on HTTP for development to avoid certificate issues
        app.run(
            debug=False,
            host='0.0.0.0',
            port=5000,
            threaded=True,  # Enable threading for better concurrency
            use_reloader=False  # Disable reloader when using service manager
        )
    except Exception as e:
        logging.error(f"Failed to start Flask application: {str(e)}")
        sys.exit(1)
    finally:
        logging.info("Flask application stopped")
