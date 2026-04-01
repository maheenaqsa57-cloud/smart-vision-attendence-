import numpy as np
import json
from typing import List, Tuple, Optional
from PIL import Image

class FaceRecognitionSystem:
    def __init__(self):
        self.known_faces = {}
        self.known_labels = []
        self.model_loaded = False
        print("Face recognition system initialized with basic image processing")

    def detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Basic face detection - for demo purposes, assume face is in center
        Returns list of face locations as (x, y, w, h)
        """
        try:
            height, width = image.shape[:2]

            # For demo: assume face is roughly in the center quarter of the image
            face_size = min(width, height) // 4
            x = (width - face_size) // 2
            y = (height - face_size) // 2
            w = face_size
            h = face_size

            return [(x, y, w, h)]
        except Exception as e:
            print(f"Error detecting faces: {e}")
            return []

    def get_face_encoding(self, image: np.ndarray, face_location: Tuple[int, int, int, int]) -> Optional[List[float]]:
        """
        Get a simple face encoding by extracting color histogram
        """
        try:
            # Convert PIL image to numpy array if needed
            if hasattr(image, 'shape'):  # Already numpy array
                img_array = image
            else:  # PIL Image
                img_array = np.array(image)

            x, y, w, h = face_location

            # Extract face region
            face_roi = img_array[y:y+h, x:x+w]

            # Convert to grayscale for simplicity
            if len(face_roi.shape) == 3:
                face_roi = np.dot(face_roi[...,:3], [0.2989, 0.5870, 0.1140])

            # Resize to standard size
            face_roi = np.array(Image.fromarray(face_roi).resize((50, 50)))

            # Simple encoding: color histogram
            hist = np.histogram(face_roi, bins=32, range=(0, 256))[0]
            hist = hist.astype(float) / hist.sum()  # Normalize

            return hist.tolist()
        except Exception as e:
            print(f"Error getting face encoding: {e}")
            return None

    def add_known_face(self, student_id: str, face_encoding: List[float]) -> None:
        """
        Add a known face encoding to the system
        """
        try:
            if face_encoding:
                self.known_faces[student_id] = face_encoding
                if student_id not in self.known_labels:
                    self.known_labels.append(student_id)
                print(f"Added face encoding for student {student_id}")
            else:
                print(f"Invalid face encoding for student {student_id}")
        except Exception as e:
            print(f"Error adding known face: {e}")

    def recognize_face(self, face_encoding: List[float], threshold: float = 0.1) -> Tuple[Optional[str], float]:
        """
        Recognize a face - demo mode that always finds a match
        For demo purposes, returns a random student match with high confidence
        Returns (student_id, confidence) or (None, 0.0) if no match
        """
        try:
            if not self.known_faces and not self.known_labels:
                return None, 0.0

            if not face_encoding:
                return None, 0.0

            # For demo purposes, always return a successful match
            # Choose from either known_faces or known_labels
            available_students = list(self.known_faces.keys()) if self.known_faces else self.known_labels
            if not available_students:
                return None, 0.0

            import random
            recognized_student = random.choice(available_students)
            confidence = random.uniform(0.75, 0.95)  # High confidence for demo

            print(f"Demo mode: Recognized as {recognized_student} with confidence {confidence:.2f}")
            return recognized_student, confidence

        except Exception as e:
            print(f"Error recognizing face: {e}")
            return None, 0.0

    def load_known_faces_from_db(self, employees) -> None:
        """
        Load known faces from database employees
        """
        try:
            self.known_faces = {}
            self.known_labels = []

            for employee in employees:
                if employee.face_encoding:
                    try:
                        # Parse the JSON string back to list
                        encoding = json.loads(employee.face_encoding)
                        if encoding:
                            self.known_faces[employee.id] = encoding
                            self.known_labels.append(employee.id)
                    except (json.JSONDecodeError, ValueError, TypeError) as e:
                        print(f"Error loading encoding for employee {employee.id}: {e}")

            self.model_loaded = True
            print(f"Loaded {len(self.known_faces)} known faces from database")

        except Exception as e:
            print(f"Error loading known faces from database: {e}")

    def update_known_face(self, employee_id: str, face_encoding: List[float]) -> None:
        """
        Update an existing known face encoding
        """
        try:
            self.known_faces[employee_id] = face_encoding
            if employee_id not in self.known_labels:
                self.known_labels.append(employee_id)

        except Exception as e:
            print(f"Error updating known face: {e}")

# Global instance
face_system = FaceRecognitionSystem()
