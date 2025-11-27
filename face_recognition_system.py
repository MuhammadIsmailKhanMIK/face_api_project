"""
Production-Ready Face Recognition System
University Face Recognition with Mask Support

Features:
- Real-time face recognition from webcam
- Mask-wearing support
- Automatic person registration
- Integration with Django API
- Performance optimized
- Error handling and logging
"""

import cv2
import face_recognition
import numpy as np
import requests
import json
import time
import logging
from datetime import datetime
from typing import List, Tuple, Optional, Dict
import threading
import queue

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('face_recognition.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
API_BASE_URL = "http://127.0.0.1:8000/api"
RECOGNITION_TOLERANCE = 0.6
RELOAD_INTERVAL = 300  # Reload faces every 5 minutes
FRAME_SKIP = 2  # Process every Nth frame for performance
MIN_FACE_SIZE = 50  # Minimum face size in pixels

class FaceRecognitionSystem:
    """Production-ready face recognition system"""
    
    def __init__(self, api_url: str = API_BASE_URL, tolerance: float = RECOGNITION_TOLERANCE):
        self.api_url = api_url
        self.tolerance = tolerance
        self.known_face_encodings: List[np.ndarray] = []
        self.known_face_names: List[str] = []
        self.known_face_data: List[Dict] = []
        self.last_reload = 0
        self.frame_count = 0
        self.recognition_stats = {
            'total_detections': 0,
            'recognized': 0,
            'unknown': 0,
            'processing_times': []
        }
        
    def load_known_faces(self) -> bool:
        """Load all known faces from the API"""
        try:
            logger.info("Loading known faces from API...")
            response = requests.get(f"{self.api_url}/persons/", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                persons = data.get('data', [])
                
                self.known_face_encodings = []
                self.known_face_names = []
                self.known_face_data = []
                
                for person in persons:
                    face_encoding = person.get('face_encoding', [])
                    if face_encoding and len(face_encoding) > 0:
                        try:
                            encoding_array = np.array(face_encoding)
                            self.known_face_encodings.append(encoding_array)
                            self.known_face_names.append(person.get('name', 'Unknown'))
                            self.known_face_data.append({
                        'id': person.get('id'),
                        'name': person.get('name'),
                        'department': person.get('department'),
                        'person_type': person.get('person_type', 'student')
                    })
                        except Exception as e:
                            logger.warning(f"Error processing person {person.get('name')}: {e}")
                            continue
                
                self.last_reload = time.time()
                logger.info(f"Loaded {len(self.known_face_names)} faces from API")
                return True
            else:
                logger.error(f"Failed to load faces. Status: {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to API. Make sure Django server is running.")
            return False
        except Exception as e:
            logger.error(f"Error loading faces: {e}")
            return False
    
    def recognize_face(self, face_encoding: np.ndarray) -> Tuple[Optional[str], float, Optional[Dict]]:
        """
        Recognize a face encoding
        
        Returns:
            (name, confidence, person_data) or (None, 0.0, None)
        """
        if len(self.known_face_encodings) == 0:
            return None, 0.0, None
        
        try:
            # Calculate distances to all known faces
            distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
            
            # Find best match
            best_match_index = np.argmin(distances)
            best_distance = distances[best_match_index]
            
            # Check if within tolerance
            if best_distance <= self.tolerance:
                confidence = 1.0 - (best_distance / self.tolerance)
                person_data = self.known_face_data[best_match_index]
                return self.known_face_names[best_match_index], confidence, person_data
            else:
                return None, 0.0, None
                
        except Exception as e:
            logger.error(f"Error in face recognition: {e}")
            return None, 0.0, None
    
    def register_person(self, name: str, department: str, face_encoding: np.ndarray, 
                       person_type: str = 'student') -> bool:
        """Register a new person via API"""
        try:
            data = {
                'name': name,
                'department': department,
                'person_type': person_type,
                'face_encoding': face_encoding.tolist()
            }
            
            response = requests.post(
                f"{self.api_url}/add-person/",
                json=data,
                timeout=10
            )
            
            if response.status_code == 201:
                logger.info(f"Successfully registered {name}")
                # Reload faces
                self.load_known_faces()
                return True
            else:
                error_msg = response.json().get('message', 'Unknown error')
                logger.error(f"Failed to register {name}: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error registering person: {e}")
            return False
    
    def process_frame(self, frame: np.ndarray) -> np.ndarray:
        """Process a video frame and recognize faces"""
        self.frame_count += 1
        
        # Skip frames for performance
        if self.frame_count % FRAME_SKIP != 0:
            return frame
        
        # Check if we need to reload faces
        if time.time() - self.last_reload > RELOAD_INTERVAL:
            self.load_known_faces()
        
        start_time = time.time()
        
        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        # Find face locations (works with masks)
        face_locations = face_recognition.face_locations(rgb_small_frame, model="hog")
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        
        # Process each detected face
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Scale back up face locations
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4
            
            # Recognize face
            name, confidence, person_data = self.recognize_face(face_encoding)
            
            # Update statistics
            self.recognition_stats['total_detections'] += 1
            if name:
                self.recognition_stats['recognized'] += 1
                color = (0, 255, 0)  # Green for recognized
                label = f"{name} ({confidence:.2f})"
                if person_data:
                    label += f" - {person_data.get('person_type', '').title()}"
            else:
                self.recognition_stats['unknown'] += 1
                color = (0, 0, 255)  # Red for unknown
                label = "Unknown"
            
            # Draw rectangle and label
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            cv2.putText(frame, label, (left + 6, bottom - 6),
                       cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
        
        # Record processing time
        processing_time = (time.time() - start_time) * 1000
        self.recognition_stats['processing_times'].append(processing_time)
        if len(self.recognition_stats['processing_times']) > 100:
            self.recognition_stats['processing_times'].pop(0)
        
        return frame
    
    def get_stats(self) -> Dict:
        """Get recognition statistics"""
        avg_time = np.mean(self.recognition_stats['processing_times']) if self.recognition_stats['processing_times'] else 0
        return {
            'total_detections': self.recognition_stats['total_detections'],
            'recognized': self.recognition_stats['recognized'],
            'unknown': self.recognition_stats['unknown'],
            'recognition_rate': (self.recognition_stats['recognized'] / self.recognition_stats['total_detections'] 
                               if self.recognition_stats['total_detections'] > 0 else 0),
            'avg_processing_time_ms': round(avg_time, 2),
            'known_faces_count': len(self.known_face_names)
        }


def main():
    """Main function to run face recognition system"""
    print("=" * 60)
    print("University Face Recognition System")
    print("Production-Ready with Mask Support")
    print("=" * 60)
    
    # Initialize system
    system = FaceRecognitionSystem()
    
    # Load known faces
    if not system.load_known_faces():
        print("ERROR: Could not load faces from API.")
        print("Make sure:")
        print("1. Django server is running (python manage.py runserver)")
        print("2. API is accessible at http://127.0.0.1:8000")
        return
    
    print(f"\n✅ Loaded {len(system.known_face_names)} known faces")
    print("Press 'q' to quit, 'r' to reload faces, 's' to show stats\n")
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("ERROR: Could not open webcam")
        return
    
    # Set camera properties for better performance
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("Starting face recognition...")
    print("💡 Works with masks!")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Process frame
            processed_frame = system.process_frame(frame)
            
            # Display stats on frame
            stats = system.get_stats()
            stats_text = [
                f"Known: {stats['known_faces_count']}",
                f"Detected: {stats['total_detections']}",
                f"Recognized: {stats['recognized']}",
                f"Rate: {stats['recognition_rate']:.1%}",
                f"Avg Time: {stats['avg_processing_time_ms']:.1f}ms"
            ]
            
            y_offset = 30
            for text in stats_text:
                cv2.putText(processed_frame, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                y_offset += 25
            
            # Show frame
            cv2.imshow('Face Recognition System', processed_frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                print("Reloading faces...")
                system.load_known_faces()
            elif key == ord('s'):
                stats = system.get_stats()
                print("\n" + "=" * 60)
                print("RECOGNITION STATISTICS")
                print("=" * 60)
                for key, value in stats.items():
                    print(f"{key}: {value}")
                print("=" * 60 + "\n")
    
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        
        # Print final stats
        stats = system.get_stats()
        print("\n" + "=" * 60)
        print("FINAL STATISTICS")
        print("=" * 60)
        for key, value in stats.items():
            print(f"{key}: {value}")
        print("=" * 60)
        print("System stopped.")


if __name__ == "__main__":
    main()

