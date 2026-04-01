# Backend Setup Guide

## Quick Start (Python 3.11+)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Optional: Install Face Recognition (Recommended)

Face recognition requires CMake for compilation. If you want face detection:

```bash
pip install numpy>=1.23.0
pip install opencv-python==4.8.0.76
pip install Pillow>=10.0.0
pip install flask-cors==4.0.0
pip install Flask==2.3.3
pip install Flask-SQLAlchemy==3.0.5
pip install face_recognition==1.3.0
```

### 2. Run the Server

```bash
python app.py
```

The server will start on `http://localhost:5000` with CORS enabled.

## API Endpoints

### Authentication

- **POST** `/login` - User authentication

### Employee Management

- **POST** `/add_employee` - Register new employee with photo
- **GET** `/employees` - List all employees
- **GET** `/employee/<id>` - Get specific employee details
- **DELETE** `/employee/<id>` - Delete employee

### Attendance

- **POST** `/recognize` - Face recognition or manual attendance marking
- **GET** `/attendance` - Get attendance records (supports filtering)
- **DELETE** `/attendance/<id>` - Delete attendance record

### System

- **GET** `/health` - Health check endpoint

## Database

The system uses **SQLite** (`face_recognition.db`) for data storage.

### Tables:

1. **Employee** - Stores employee data, face encodings, and photos
2. **Attendance** - Records attendance with date, time, and status

## Configuration

All configuration is done in `app.py`:

- Database: SQLite at `face_recognition.db`
- Host: `0.0.0.0` (accessible from any network interface)
- Port: `5000`
- Debug: `True` (development mode)

## Troubleshooting

### Import Errors

If you see "Import not resolved" warnings in VS Code:

- This is normal when dependencies aren't installed
- Run `pip install -r requirements.txt` to resolve
- Restart VS Code after installation

### Face Recognition Not Available

- The system gracefully handles this case
- Manual attendance marking still works
- Face recognition will show as unavailable in `/health` endpoint

### Database Issues

- Delete `face_recognition.db` to reset the database
- Tables will be recreated automatically on next run

## Response Formats

### Success Response

```json
{
  "recognized": true,
  "employee": {
    "employeeId": "E001",
    "fullName": "John Doe"
  },
  "status": "present",
  "timestamp": "2024-12-01T10:30:00"
}
```

### Error Response

```json
{
  "error": "Employee not found"
}
```

## Features

✅ **Face Recognition** - Automatic employee identification from photos
✅ **Manual Attendance** - Mark attendance without face detection
✅ **Date Filtering** - Filter attendance by date range or status
✅ **Offline Support** - Frontend stores data locally
✅ **Error Handling** - Comprehensive error messages and validation
✅ **Database** - Persistent storage with SQLite
✅ **CORS** - Enabled for cross-origin requests
