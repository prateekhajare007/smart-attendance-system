import cv2
import face_recognition
import os
import numpy as np
import csv
from datetime import datetime
import pandas as pd

# =====================================================
# 1️⃣ YOUR TIMETABLE
# =====================================================

timetable = {
    "Monday": [
        "DBM (ARP) (TUT)",
        "DM (ALW)",
        "FOC (MR)",
        "MC (SSK)",
        "I&E (YSA)"
    ],
    "Tuesday": [
        "FOC (MR)",
        "DM (ALW)",
        "MC (SSK)",
        "TPA",
        "DBM (SSK)"
    ],
    "Wednesday": [
        "MC (SSK)",
        "I&E (YSA)",
        "DM (ALW)",
        "FOC (MR)",
        "MCL (SSK)"
    ],
    "Thursday": [
        "DM (ALW)",
        "FOC (MR)",
        "MC (SSK)",
        "GFM",
        "FOL (MR)"
    ],
    "Friday": [
        "Project Stage-II",
        None,
        "Project Stage-II",
        None,
        "Project Stage-II"
    ],
    "Saturday": [
        None,
        "Project Stage-II",
        None,
        "Project Stage-II",
        "ETSA Activity"
    ]
}

# =====================================================
# 2️⃣ TIME SLOTS (INDEX MATCHES TIMETABLE)
# =====================================================

time_slots = [
    ("09:00", "10:00"),   # 0
    ("10:00", "11:00"),   # 1
    ("11:15", "12:15"),   # 2
    ("12:15", "13:15"),   # 3
    ("14:00", "16:00")    # 4
]

# =====================================================
# 3️⃣ GET CURRENT SUBJECT FUNCTION
# =====================================================

def get_current_subject():
    now = datetime.now()
    today = now.strftime("%A")
    current_time = now.strftime("%H:%M")

    if today not in timetable:
        return None

    for index, (start, end) in enumerate(time_slots):
        if start <= current_time <= end:
            if index < len(timetable[today]):
                return timetable[today][index]

    return None


# =====================================================
# 4️⃣ ATTENDANCE CSV FUNCTION
# =====================================================

def mark_attendance(name, subject):
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    file_exists = os.path.isfile("attendance.csv")

    # Check duplicate entry
    if file_exists:
        with open("attendance.csv", "r") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0] == name and row[1] == subject and row[2] == date:
                    return

    # Write to CSV
    with open("attendance.csv", "a", newline="") as f:
        writer = csv.writer(f)

        # Write header if file is new
        if not file_exists:
            writer.writerow(["Name", "Subject", "Date", "Time"])

        writer.writerow([name, subject, date, time])

    print(f"{name} marked present for {subject}")


# =====================================================
# 5️⃣ LOAD DATASET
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

print("Dataset loaded successfully.")


# =====================================================
# 6️⃣ START CAMERA
# =====================================================

video = cv2.VideoCapture(0, cv2.CAP_V4L2)

if not video.isOpened():
    print("Camera not opened!")
    exit()

print("System Started... Press ESC to exit.")

current_subject = None
marked_students = set()

# =====================================================
# 7️⃣ MAIN LOOP
# =====================================================

while True:
    ret, frame = video.read()
    if not ret:
        break

    # 🔹 Detect current lecture
    subject = get_current_subject()

    if subject != current_subject:
        print("Lecture changed →", subject)
        current_subject = subject
        marked_students.clear()

    # Resize frame for faster performance
    small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):

        matches = face_recognition.compare_faces(known_encodings, face_encoding)
        name = "Unknown"

        face_distances = face_recognition.face_distance(known_encodings, face_encoding)

        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)

            if matches[best_match_index]:
                name = known_names[best_match_index]

                # Only mark if lecture active
                if current_subject is not None:
                    if name not in marked_students:
                        mark_attendance(name, current_subject)
                        marked_students.add(name)

        # Scale back up
        top *= 2
        right *= 2
        bottom *= 2
        left *= 2

        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, name, (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    # Display current subject on screen
    display_subject = current_subject if current_subject else "No Active Lecture"
    cv2.putText(frame, f"Subject: {display_subject}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    cv2.imshow("Smart Attendance System", frame)

    if cv2.waitKey(1) == 27:
        break

video.release()
cv2.destroyAllWindows()

df = pd.read_csv("attendance.csv")
df.to_excel("attendance.xlsx", index=False)