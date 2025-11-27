import cv2
import face_recognition
import os
import numpy as np
import tkinter as tk
from tkinter import simpledialog, messagebox
import threading
import multiprocessing
import queue
import time

# ============================================================
# ADVANCED FACE RECOGNITION SYSTEM
# Features:
# 🔹 Multithreaded real-time recognition (No GUI freezing)
# 🔹 Automatic detection & display of unknown faces
# 🔹 One-click registration of unknown face
# 🔹 Immediate update → next frame recognizes new user
# 🔹 CPU-only safe, no GPU required
# ============================================================

DATASET_PATH = 'dataset'
TEMP_UNKNOWN_IMG = 'temp_unknown.jpg'

known_face_encodings = []
known_face_names = []

current_frame = None
last_unknown_face = None
ui_queue = queue.Queue()
stop_flag = False

import requests
import json
# ============================================================
# LOAD DATASET
# ============================================================
def load_known_faces():
    """
    Loads ALL faces from the API.
    """
    global known_face_encodings, known_face_names
    known_face_encodings = []
    known_face_names = []

    print("[INFO] Loading dataset from API...")
    try:
        response = requests.get("http://127.0.0.1:8000/api/persons/")
        if response.status_code == 200:
            persons = response.json()
            for person in persons:
                known_face_encodings.append(np.array(person['face_encoding']))
                known_face_names.append(person['name'])
            print(f"[DONE] Loaded: {len(known_face_names)} faces from API")
        else:
            print(f"[ERROR] Failed to load faces from API. Status code: {response.status_code}")
    except requests.exceptions.ConnectionError as e:
        print(f"[ERROR] Connection to API failed: {e}")


# ============================================================
# REGISTER NEW PERSON FROM BUTTON CLICK
# ============================================================
def register_unknown_face():
    global last_unknown_face
    if last_unknown_face is None:
        messagebox.showerror("Error", "No unknown face available.")
        return

    root.withdraw()
    person_name = simpledialog.askstring("Save Unknown User", "Enter Name:")
    if not person_name:
        root.deiconify()
        return
    department = simpledialog.askstring("Save Unknown User", "Enter Department:")
    root.deiconify()

    if not department: return


    # Get the face encoding
    rgb_unknown_face = cv2.cvtColor(last_unknown_face, cv2.COLOR_BGR2RGB)
    unknown_encodings = face_recognition.face_encodings(rgb_unknown_face)

    if not unknown_encodings:
        messagebox.showerror("Error", "Could not get face encoding from the image.")
        return

    face_encoding = unknown_encodings[0].tolist()

    data = {
        "name": person_name,
        "department": department,
        "person_type": "student",  # Default, can be changed in admin panel
        "face_encoding": face_encoding
    }

    try:
        response = requests.post("http://127.0.0.1:8000/api/add-person/", json=data)
        if response.status_code == 201:
            load_known_faces()  # Reload faces from API
            messagebox.showinfo("Success", f"{person_name} registered successfully!")
        else:
            error_msg = response.json().get('message', response.text) if response.headers.get('content-type', '').startswith('application/json') else response.text
            messagebox.showerror("Error", f"Failed to register person: {error_msg}")
    except requests.exceptions.ConnectionError as e:
        messagebox.showerror("Error", f"Could not connect to the API: {e}")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")

# ============================================================
# RECOGNITION THREAD
# ============================================================
def recognition_thread():
    global current_frame, last_unknown_face, stop_flag

    cap = cv2.VideoCapture(0)

    while not stop_flag:
        ret, frame = cap.read()
        if not ret: break

        small = cv2.resize(frame, (0,0), fx=0.25, fy=0.25)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        locations = face_recognition.face_locations(rgb, model="cnn")
        encodings = face_recognition.face_encodings(rgb, locations)

        names = []
        detected_unknown = None

        for enc in encodings:
            matches = face_recognition.compare_faces(known_face_encodings, enc, tolerance=0.5)
            name = "Unknown"
            distances = face_recognition.face_distance(known_face_encodings, enc)

            if len(distances):
                best = np.argmin(distances)
                if matches[best]: name = known_face_names[best]

            names.append(name)

        for (top, right, bottom, left), name in zip(locations, names):
            top*=4; right*=4; bottom*=4; left*=4
            color = (0,255,0) if name != "Unknown" else (0,0,255)

            cv2.rectangle(frame, (left,top),(right,bottom),color,2)
            cv2.putText(frame, name,(left, bottom+30),cv2.FONT_HERSHEY_SIMPLEX,1,color,2)

            if name == "Unknown":
                detected_unknown = frame[top:bottom,left:right]

        if detected_unknown is not None:
            last_unknown_face = detected_unknown.copy()
            ui_queue.put("UNKNOWN_DETECTED")
        else:
            last_unknown_face = None

        current_frame = frame

    cap.release()

# ============================================================
# UI REFRESH LOOP
# ============================================================
def update_gui_frame():
    if current_frame is not None:
        cv2.imshow("Recognition", current_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            stop_app()

    try:
        msg = ui_queue.get_nowait()
        if msg == "UNKNOWN_DETECTED": unknown_btn.config(state=tk.NORMAL)
    except queue.Empty: pass

    root.after(10, update_gui_frame)

# ============================================================
# START RECOGNITION WITH THREADING
# ============================================================
def start_recognition():
    global stop_flag
    stop_flag = False

    thread = threading.Thread(target=recognition_thread)
    thread.daemon = True
    thread.start()

    unknown_btn.config(state=tk.DISABLED)
    update_gui_frame()

# ============================================================
# STOP + CLOSE
# ============================================================
def stop_app():
    global stop_flag
    stop_flag = True
    cv2.destroyAllWindows()
    root.quit()

# ============================================================
# UI
# ============================================================
if __name__ == "__main__":
    load_known_faces()

    root = tk.Tk()
    root.title("AI Face Recognition System - Advanced")
    root.geometry("430x350")

    tk.Label(root, text="Face Recognition System", font=("Arial",18)).pack(pady=10)

    tk.Button(root, text="Start Recognition", bg="#2196F3", fg="white", width=30, height=2, command=start_recognition).pack(pady=5)

    unknown_btn = tk.Button(root, text="Save Unknown Face", bg="#f44336", fg="white", width=30, height=2, command=register_unknown_face, state=tk.DISABLED)
    unknown_btn.pack(pady=5)

    tk.Button(root, text="Exit", bg="#333", fg="white", width=30, height=2, command=stop_app).pack(pady=10)

    root.mainloop()
