# University Face Recognition System - Usage Guide

## System Overview

This is a production-ready face recognition system designed for universities to recognize students, faculty, and staff. The system works even when people are wearing masks.

## Architecture

```
┌─────────────────────┐
│  Face Recognition   │
│      System         │  ← Real-time recognition from webcam
└──────────┬──────────┘
           │
           │ HTTP API
           ▼
┌─────────────────────┐
│   Django Backend    │  ← REST API + Admin Panel
│   (MySQL Database)   │
└─────────────────────┘
```

## Components

### 1. Django API Backend (`face_api_project/`)
- REST API for managing persons
- Admin panel for easy management
- MySQL database storage
- Face encoding duplicate detection

### 2. Face Recognition System (`face_recognition_system.py`)
- Real-time face recognition from webcam
- Mask-wearing support
- Automatic person registration
- Performance optimized

### 3. Legacy GUI System (`main.py`)
- Tkinter-based GUI
- Simple interface for testing

## How to Use the System

### Step 1: Start the Django Server

```bash
cd face_api_project
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000`

### Step 2: Access Admin Panel

1. Open browser: `http://127.0.0.1:8000/admin-panel/`
2. Login with:
   - Username: `admin`
   - Password: `admin123`

### Step 3: Add Persons

**Option A: Via Admin Panel**
1. Click "Add New Person"
2. Fill in:
   - Name (required)
   - Person Type (Student/Faculty/Staff)
   - Department (optional)
   - Face Encoding (128-value array from AI team)
3. Click "Add Person"

**Option B: Via API**
```bash
POST http://127.0.0.1:8000/api/add-person/
Content-Type: application/json

{
  "name": "John Doe",
  "department": "Computer Science",
  "person_type": "student",
  "face_encoding": [0.123, 0.456, ...]
}
```

### Step 4: Run Face Recognition

**Option A: Production Script (Recommended)**
```bash
python face_recognition_system.py
```

Features:
- Real-time recognition
- Automatic face reloading
- Statistics display
- Mask support
- Performance optimized

**Controls:**
- `q` - Quit
- `r` - Reload faces from API
- `s` - Show statistics

**Option B: Legacy GUI**
```bash
python main.py
```

### Step 5: Recognize Faces via API

```bash
POST http://127.0.0.1:8000/api/recognize/
Content-Type: application/json

{
  "face_encoding": [0.123, 0.456, ...],
  "tolerance": 0.6
}
```

Response:
```json
{
  "status": "success",
  "recognized": true,
  "person": {
    "id": 1,
    "name": "John Doe",
    "department": "Computer Science",
    "person_type": "student"
  },
  "confidence": 0.95,
  "distance": 0.12,
  "processing_time_ms": 45
}
```

## API Endpoints

### Person Management
- `GET /api/persons/` - List all persons
- `POST /api/add-person/` - Add new person
- `POST /api/recognize/` - Recognize a face
- `POST /api/batch-recognize/` - Recognize multiple faces

### Admin Panel
- `GET /admin-panel/` - Main admin interface
- `GET /admin-panel/add/` - Add person form
- `GET /admin-panel/edit/<id>/` - Edit person form
- `POST /admin-panel/delete/<id>/` - Delete person

## Workflow Examples

### Example 1: Register a New Student

1. Student stands in front of camera
2. AI team captures face encoding
3. Admin adds student via admin panel or API
4. System automatically detects duplicates
5. Student is now recognized in real-time

### Example 2: Real-Time Recognition

1. Start recognition system: `python face_recognition_system.py`
2. Person stands in front of camera
3. System recognizes person (even with mask)
4. Displays name, confidence, and person type
5. Statistics updated in real-time

### Example 3: Batch Recognition

```python
import requests

encodings = [
    [0.123, 0.456, ...],  # Face 1
    [0.789, 0.012, ...],  # Face 2
]

response = requests.post(
    "http://127.0.0.1:8000/api/batch-recognize/",
    json={"face_encodings": encodings}
)

results = response.json()
for result in results['results']:
    if result['recognized']:
        print(f"Found: {result['person']['name']}")
```

## Features

### ✅ Duplicate Prevention
- Name + Department uniqueness
- Face encoding similarity detection
- Automatic duplicate warnings

### ✅ Mask Support
- Works with face masks
- Optimized for partial face visibility
- High accuracy even with masks

### ✅ Performance
- Frame skipping for speed
- Caching for faster recognition
- Optimized face detection

### ✅ Production Ready
- Error handling
- Logging
- Statistics tracking
- API documentation

## Troubleshooting

### Issue: Cannot connect to API
**Solution:** Make sure Django server is running:
```bash
cd face_api_project
python manage.py runserver
```

### Issue: No faces recognized
**Solution:** 
1. Check if persons are registered
2. Verify face encodings are valid (128 values)
3. Adjust tolerance (default 0.6)

### Issue: Recognition is slow
**Solution:**
1. Reduce frame resolution
2. Increase FRAME_SKIP in script
3. Use HOG model instead of CNN

### Issue: Database connection error
**Solution:**
1. Check MySQL is running (XAMPP)
2. Verify .env file has correct credentials
3. Run: `python create_database.py`

## Performance Tips

1. **For Better Speed:**
   - Use HOG model (default) instead of CNN
   - Increase FRAME_SKIP value
   - Reduce camera resolution

2. **For Better Accuracy:**
   - Use CNN model (slower but more accurate)
   - Lower tolerance value (0.5 instead of 0.6)
   - Ensure good lighting

3. **For Production:**
   - Use Gunicorn + Nginx
   - Enable caching
   - Use Redis for session storage
   - Set up monitoring

## Support

For issues or questions:
1. Check logs: `face_api_project/logs/django.log`
2. Check recognition log: `face_recognition.log`
3. Review API responses for error messages

