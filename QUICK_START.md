# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Start MySQL (XAMPP)
1. Open XAMPP Control Panel
2. Start MySQL service

### Step 2: Start Django Server
```bash
cd face_api_project
python manage.py runserver
```
Server runs at: http://127.0.0.1:8000

### Step 3: Login to Admin Panel
1. Open: http://127.0.0.1:8000/admin-panel/
2. Username: `admin`
3. Password: `admin123`

### Step 4: Add Persons
- Click "Add New Person"
- Fill in details
- Paste face encoding from AI team
- Save

### Step 5: Run Recognition
```bash
python face_recognition_system.py
```

## 📋 Complete Workflow

### For AI Team (Adding Persons via API):
```python
import requests

data = {
    "name": "John Doe",
    "department": "Computer Science",
    "person_type": "student",
    "face_encoding": [0.123, 0.456, ...]  # 128 values
}

response = requests.post(
    "http://127.0.0.1:8000/api/add-person/",
    json=data
)
print(response.json())
```

### For Recognition:
```python
import requests

# Recognize a face
response = requests.post(
    "http://127.0.0.1:8000/api/recognize/",
    json={
        "face_encoding": [0.123, 0.456, ...],
        "tolerance": 0.6
    }
)

result = response.json()
if result['recognized']:
    print(f"Found: {result['person']['name']}")
    print(f"Confidence: {result['confidence']}")
```

### For Real-Time Recognition:
```bash
python face_recognition_system.py
```

## 🎯 Key Features

✅ **Mask Support** - Works with face masks  
✅ **Duplicate Detection** - Prevents duplicate registrations  
✅ **Real-Time Recognition** - Fast and accurate  
✅ **Admin Interface** - Easy management  
✅ **Production Ready** - Logging, error handling, security  

## 📚 Full Documentation

- **Usage Guide**: See `USAGE_GUIDE.md`
- **Production Setup**: See `face_api_project/PRODUCTION_SETUP.md`
- **API Documentation**: See `face_api_project/README.md`

## 🔧 Troubleshooting

**Can't connect to API?**
→ Make sure Django server is running

**No faces recognized?**
→ Check if persons are registered in admin panel

**Database error?**
→ Make sure MySQL is running in XAMPP

**Recognition slow?**
→ Reduce camera resolution or increase FRAME_SKIP

## 📞 Support

Check logs:
- Django: `face_api_project/logs/django.log`
- Recognition: `face_recognition.log`

