import requests

def test_api():
    base_url = 'http://localhost:5000'

    print("Testing API endpoints...")

    # Test health endpoint
    try:
        response = requests.get(f'{base_url}/health', timeout=5)
        print(f"Health endpoint: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Health endpoint failed: {e}")

    # Test students endpoint
    try:
        response = requests.get(f'{base_url}/students', timeout=5)
        print(f"\nStudents endpoint: {response.status_code}")
        students = response.json()
        print(f"Number of students: {len(students)}")
        if students:
            print("First student:", students[0])
    except Exception as e:
        print(f"Students endpoint failed: {e}")

    # Test attendance endpoint
    try:
        response = requests.get(f'{base_url}/attendance', timeout=5)
        print(f"\nAttendance endpoint: {response.status_code}")
        attendance = response.json()
        print(f"Number of attendance records: {len(attendance)}")
        if attendance:
            print("First attendance record:", attendance[0])
    except Exception as e:
        print(f"Attendance endpoint failed: {e}")

if __name__ == '__main__':
    test_api()
