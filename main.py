import cv2
import face_recognition
import os
import numpy as np
from datetime import datetime
from pymongo import MongoClient

# =====================================================
# 🔌 MONGODB CONNECTION
# =====================================================

client = MongoClient("mongodb://localhost:27017/")

try:
    client.admin.command('ping')
    print("Connected to MongoDB ✅")
except Exception as e:
    print("MongoDB connection failed ❌", e)
    exit()

db = client["attendance_system"]
collection = db["be_entc"]

# =====================================================
# 1️⃣ TIMETABLE
# =====================================================

timetable = {
    "Monday": ["DBM (ARP) (TUT)", "DM (ALW)", "FOC (MR)", "MC (SSK)", "I&E (YSA)"],
    "Tuesday": ["FOC (MR)", "DM (ALW)", "MC (SSK)", "TPA", "DBM (SSK)"],
    "Wednesday": ["MC (SSK)", "I&E (YSA)", "DM (ALW)", "FOC (MR)", "MCL (SSK)"],
    "Thursday": ["DM (ALW)", "FOC (MR)", "MC (SSK)", "GFM", "FOL (MR)"],
    "Friday": ["Project Stage-II", "break", "Project Stage-II", "break", "Project Stage-II"],
    "Saturday": [None, "Project Stage-II", None, "Project Stage-II", "ETSA Activity"]
}

time_slots = [
    ("09:00", "10:00"),
    ("10:00", "11:00"),
    ("11:15", "12:15"),
    ("12:15", "13:15"),
    ("14:00", "16:00")
]

# =====================================================
# 🧠 GET CURRENT SUBJECT
# =====================================================

def get_current_subject():
    now = datetime.now()
    today = now.strftime("%A")
    current_time = now.strftime("%H:%M")

    print(f"[TIME CHECK] {today} {current_time}")

    if today not in timetable:
        return None

    for index, (start, end) in enumerate(time_slots):
        if start <= current_time <= end:
            subject = timetable[today][index]
            print(f"[SLOT MATCH] {start}-{end} → {subject}")
            return subject

    print("[NO ACTIVE LECTURE]")
    return None

# =====================================================
# 📝 MARK ATTENDANCE (MONGODB)
# =====================================================

def mark_attendance(name, subject):
    print(f"[ATTEMPT] {name} → {subject}")

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    existing = collection.find_one({
        "name": name,
        "subject": subject,
        "date": date
    })

    if existing:
        print("[SKIP] Already marked")
        return

    record = {
        "name": name,
        "subject": subject,
        "date": date,
        "time": time,
        "timestamp": now
    }

    result = collection.insert_one(record)
    print("[INSERTED] ID:", result.inserted_id)

# =====================================================
# 📂 LOAD DATASET
# =====================================================

known_encodings = []
known_names = []

dataset_path = "dataset"

for student_name in os.listdir(dataset_path):
    student_folder = os.path.join(dataset_path, student_name)

    for image_name in os.listdir(student_folder):
        image_path = os.path.join(student_folder, image_name)
        print("Loading:", image_path)

        image = face_recognition.load_image_file(image_path)
        encodings = face_recognition.face_encodings(image)

        if len(encodings) > 0:
            known_encodings.append(encodings[0])
            known_names.append(student_name)

print("Dataset loaded successfully ✅")

# =====================================================
# 🎥 START CAMERA
# =====================================================

video = cv2.VideoCapture(0, cv2.CAP_V4L2)

if not video.isOpened():
    print("Camera not opened ❌")
    exit()

print("System Started... Press ESC to exit.")

current_subject = None
marked_students = set()

# =====================================================
# 🔁 MAIN LOOP
# =====================================================

while True:
    ret, frame = video.read()
    if not ret:
        break

    # 🔹 Get current lecture
    subject = get_current_subject()

    # 👉 TEST MODE (UNCOMMENT IF NEEDED)
    # subject = "TEST_SUBJECT"

    if subject != current_subject:
        print("Lecture changed →", subject)
        current_subject = subject
        marked_students.clear()

    # Resize for speed
    small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):

        matches = face_recognition.compare_faces(known_encodings, face_encoding)
        face_distances = face_recognition.face_distance(known_encodings, face_encoding)

        name = "Unknown"

        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)

            print("[FACE DISTANCE]", face_distances[best_match_index])

            if matches[best_match_index] or face_distances[best_match_index] < 0.6:
                name = known_names[best_match_index]
                print("[MATCHED]", name)

                if current_subject is not None:
                    if name not in marked_students:
                        mark_attendance(name, current_subject)
                        marked_students.add(name)
                    else:
                        print("[SKIP] Already marked in session")
                else:
                    print("[NO SUBJECT] Attendance not marked")

            else:
                print("[NO MATCH]")

        # Scale back
        top *= 2
        right *= 2
        bottom *= 2
        left *= 2

        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, name, (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    # Display subject
    display_subject = current_subject if current_subject else "No Active Lecture"

    cv2.putText(frame, f"Subject: {display_subject}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    cv2.imshow("Smart Attendance System", frame)

    if cv2.waitKey(1) == 27:
        break

video.release()
cv2.destroyAllWindows()