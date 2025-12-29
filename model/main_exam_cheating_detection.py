import cv2
import numpy as np
from ultralytics import YOLO
import time
import os
import pyaudio
import wave
import threading
from deepface import DeepFace
import tempfile

# Initialize YOLO
yolo_model = YOLO('yolov8n.pt')

# Initialize OpenCV face detection - use local files first to avoid path encoding issues
import os

# Check if local cascade files exist
local_face_cascade_path = 'haarcascade_frontalface_default.xml'
local_eye_cascade_path = 'haarcascade_eye.xml'

if os.path.exists(local_face_cascade_path):
    face_cascade = cv2.CascadeClassifier(local_face_cascade_path)
    print(f"Loaded face cascade from local file")
else:
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    print(f"Loaded face cascade from cv2.data")

if os.path.exists(local_eye_cascade_path):
    eye_cascade = cv2.CascadeClassifier(local_eye_cascade_path)
    print(f"Loaded eye cascade from local file")
else:
    eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
    print(f"Loaded eye cascade from cv2.data")

# Verify cascades loaded correctly
if face_cascade.empty():
    print("Error: Could not load face cascade classifier!")
    print(f"Tried: {local_face_cascade_path}")
    exit(1)
if eye_cascade.empty():
    print("Error: Could not load eye cascade classifier!")
    print(f"Tried: {local_eye_cascade_path}")
    exit(1)

print("Cascade classifiers loaded successfully!")

# Tracking variables
away_count = 0
phone_detected_count = 0
unauthorized_person_detected_count = 0
wrong_person_count = 0
audio_anomaly_count = 0
total_frames = 0

# Calibration values
calibrated_face_position = None
calibrated_face_size = None
calibrated_eye_positions = []  # Store calibrated eye positions for movement tracking

# Thresholds - Eye movement based detection
FACE_MOVEMENT_THRESHOLD = 100  # pixels
FACE_SIZE_THRESHOLD = 0.25  # 25% change in size
EYE_MOVEMENT_THRESHOLD = 35  # pixels - horizontal eye movement threshold (reduced)
EYE_VERTICAL_THRESHOLD = 30  # pixels - vertical threshold (looking up/down)
EYE_DETECTION_THRESHOLD = 0.5  # Minimum ratio of eyes detected
AUDIO_VOLUME_THRESHOLD = 1000  # Audio volume threshold
FACE_RECOGNITION_THRESHOLD = 0.4  # DeepFace distance threshold (lower = stricter)

# Consecutive frames needed to confirm looking away
LOOKING_AWAY_CONSECUTIVE_FRAMES = 3  # Reduced from 5 to 3 for faster detection
looking_away_frame_count = 0

# Load reference face image for verification
reference_face_img = None
reference_image_path = "bao.jpg"

if os.path.exists(reference_image_path):
    try:
        reference_face_img = cv2.imread(reference_image_path)
        if reference_face_img is not None:
            print(f"Reference face loaded from {reference_image_path}")
        else:
            print(f"Warning: Could not read {reference_image_path}")
    except Exception as e:
        print(f"Error loading reference image: {e}")
else:
    print(f"Warning: Reference image {reference_image_path} not found. Face verification disabled.")

# Create session-specific logs folder with timestamp
session_timestamp = time.strftime("%Y%m%d_%H%M%S")
session_log_dir = f"logs/{session_timestamp}"
if not os.path.exists(session_log_dir):
    os.makedirs(session_log_dir)
    print(f"Created session log folder: {session_log_dir}")

# Video Recording Setup
video_writer = None
recording_enabled = True

def setup_video_recording(width, height):
    """Initialize video recording"""
    filename = f"{session_log_dir}/exam_session.avi"
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    return cv2.VideoWriter(filename, fourcc, 20.0, (width, height)), filename

# Audio Recording Setup
audio_recording = False
audio_frames = []

def record_audio():
    """Record audio continuously in background"""
    global audio_recording, audio_frames
    
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 44100
    
    try:
        p = pyaudio.PyAudio()
        stream = p.open(format=FORMAT,
                       channels=CHANNELS,
                       rate=RATE,
                       input=True,
                       frames_per_buffer=CHUNK)
        
        print("Audio recording started...")
        
        while audio_recording:
            data = stream.read(CHUNK, exception_on_overflow=False)
            audio_frames.append(data)
            
            # Analyze audio volume for anomaly detection
            audio_data = np.frombuffer(data, dtype=np.int16)
            volume = np.abs(audio_data).mean()
            
            if volume > AUDIO_VOLUME_THRESHOLD:
                global audio_anomaly_count
                audio_anomaly_count += 1
        
        stream.stop_stream()
        stream.close()
        p.terminate()
        
        # Save audio file
        wf = wave.open(f"{session_log_dir}/exam_audio.wav", 'wb')
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(audio_frames))
        wf.close()
        print(f"Audio recording saved to {session_log_dir}/")
        
    except Exception as e:
        print(f"Audio recording error: {e}")

# Check if user is looking away based on eye movement
def is_looking_away_eye_movement(current_eyes):
    """Detect looking away based on actual eye position movement"""
    if not calibrated_eye_positions:
        return False  # Cannot detect if not calibrated
    
    if len(current_eyes) == 0:
        return True  # No eyes detected = looking away
    
    # Calculate average calibrated eye position
    avg_calibrated_x = np.mean([pos[0] for pos in calibrated_eye_positions])
    avg_calibrated_y = np.mean([pos[1] for pos in calibrated_eye_positions])
    
    # Calculate average of current eyes
    current_eye_x = [ex + ew // 2 for (ex, ey, ew, eh) in current_eyes]
    current_eye_y = [ey + eh // 2 for (ex, ey, ew, eh) in current_eyes]
    
    if not current_eye_x or not current_eye_y:
        return True
    
    avg_current_x = np.mean(current_eye_x)
    avg_current_y = np.mean(current_eye_y)
    
    # Calculate distances
    dx = abs(avg_current_x - avg_calibrated_x)
    dy = abs(avg_current_y - avg_calibrated_y)
    
    # Check if within threshold
    if dx < EYE_MOVEMENT_THRESHOLD and dy < EYE_VERTICAL_THRESHOLD:
        return False  # Eyes in good position
    
    return True  # Eyes moved significantly

# Detect multiple faces
def detect_multiple_faces(faces):
    return len(faces) > 1

# Verify face identity using DeepFace
def verify_face_identity(frame, face_location):
    """Verify if the detected face matches the reference person using DeepFace"""
    if reference_face_img is None:
        return True  # Skip verification if no reference image
    
    try:
        x, y, w, h = face_location
        # Extract face region from current frame
        face_region = frame[y:y+h, x:x+w]
        
        if face_region.size == 0:
            return True
        
        # Save temporary images for DeepFace verification
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_current:
            cv2.imwrite(temp_current.name, face_region)
            current_path = temp_current.name
        
        try:
            # Verify using DeepFace (disable face detection to avoid cascade errors)
            result = DeepFace.verify(
                current_path, 
                reference_image_path,
                model_name='Facenet',
                enforce_detection=False,
                detector_backend='skip'  # Skip detection, use full image
            )
            
            is_verified = result['verified'] and result['distance'] < FACE_RECOGNITION_THRESHOLD
            return is_verified
            
        finally:
            # Clean up temp file
            if os.path.exists(current_path):
                os.remove(current_path)
                
    except Exception as e:
        print(f"Face verification error: {e}")
        return True  # Don't flag if error occurs

# Start capturing
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open camera")
    exit()

# Get frame dimensions
ret, test_frame = cap.read()
if not ret:
    print("Error: Could not read from camera")
    exit()
frame_height, frame_width = test_frame.shape[:2]

# Setup video recording
if recording_enabled:
    video_writer, video_filename = setup_video_recording(frame_width, frame_height)
    print(f"Video recording to: {video_filename}")

# Start audio recording thread
audio_recording = True
audio_thread = threading.Thread(target=record_audio, daemon=True)
audio_thread.start()

# === PRE-CALIBRATION TIMER AND MESSAGE ===
for i in range(5, 0, -1):
    ret, frame = cap.read()
    if not ret:
        break
    cv2.putText(frame, "Please look straight at camera for calibration.", (50, 100), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(frame, f"Starting in: {i}", (50, 150), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    cv2.imshow("Exam Monitoring System", frame)
    cv2.waitKey(1000)

# === CALIBRATION PHASE ===
calibration_frames = []

print("Starting calibration...")
start_time = time.time()
while time.time() - start_time < 3:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    
    if len(faces) > 0:
        x, y, w, h = faces[0]
        face_center_x = x + w // 2
        face_center_y = y + h // 2
        face_size = w * h
        
        # Detect eyes for calibration
        roi_gray = gray[y:y+h, x:x+w]
        eyes = eye_cascade.detectMultiScale(roi_gray)
        eye_count = len(eyes)
        
        # Store AVERAGE eye position for this frame (for stability)
        if len(eyes) > 0:
            frame_eye_x = []
            frame_eye_y = []
            for (ex, ey, ew, eh) in eyes:
                # Convert from ROI coordinates to absolute frame coordinates
                eye_center_x_abs = x + ex + ew // 2
                eye_center_y_abs = y + ey + eh // 2
                frame_eye_x.append(eye_center_x_abs)
                frame_eye_y.append(eye_center_y_abs)
            
            # Store average position for this frame
            avg_frame_eye_x = int(np.mean(frame_eye_x))
            avg_frame_eye_y = int(np.mean(frame_eye_y))
            calibrated_eye_positions.append((avg_frame_eye_x, avg_frame_eye_y))
        
        calibration_frames.append((face_center_x, face_center_y, face_size, eye_count))

    seconds_left = 3 - int(time.time() - start_time)
    cv2.putText(frame, "Calibrating... Keep your position!", (50, 100), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(frame, f"Time remaining: {seconds_left}s", (50, 150), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    cv2.imshow("Exam Monitoring System", frame)
    cv2.waitKey(1)

if calibration_frames:
    calibrated_face_position = (
        int(np.mean([f[0] for f in calibration_frames])),
        int(np.mean([f[1] for f in calibration_frames]))
    )
    calibrated_face_size = np.mean([f[2] for f in calibration_frames])
    calibrated_eye_count = np.mean([f[3] for f in calibration_frames])
    print(f"Calibration complete! Position: {calibrated_face_position}, Size: {calibrated_face_size}, Eyes: {calibrated_eye_count:.1f}")
else:
    print("Warning: No face detected during calibration!")

# === MAIN MONITORING LOOP ===
start_session_time = time.time()

print("Starting monitoring...")
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    total_frames += 1
    height, width, _ = frame.shape
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Face detection
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    
    phone_detected = False
    face_detected = len(faces) > 0
    
    if face_detected:
        # Draw rectangles around faces
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
        # Check primary face
        x, y, w, h = faces[0]
        face_center_x = x + w // 2
        face_center_y = y + h // 2
        face_size = w * h
        
        # Detect eyes - critical for looking away detection
        roi_gray = gray[y:y+h, x:x+w]
        roi_color = frame[y:y+h, x:x+w]
        eyes = eye_cascade.detectMultiScale(roi_gray, 1.1, 5)
        eye_count = len(eyes)
        
        # Convert eyes to absolute frame coordinates
        eyes_absolute = []
        for (ex, ey, ew, eh) in eyes:
            # Convert ROI coordinates to frame coordinates
            eyes_absolute.append((x + ex, y + ey, ew, eh))
            # Draw eye rectangles
            cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)
        
        # Check if looking away based on eye movement (require consecutive frames)
        if is_looking_away_eye_movement(eyes_absolute):
            looking_away_frame_count += 1
            if looking_away_frame_count >= LOOKING_AWAY_CONSECUTIVE_FRAMES:
                away_count += 1
                cv2.putText(frame, "WARNING: LOOKING AWAY!", (50, 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        else:
            looking_away_frame_count = 0  # Reset if eyes back to normal
        
        # Verify face identity (every 30 frames to reduce processing)
        if total_frames % 30 == 0 and reference_face_img is not None:
            if not verify_face_identity(frame, (x, y, w, h)):
                wrong_person_count += 1
                cv2.putText(frame, "WARNING: WRONG PERSON!", (50, 90), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    else:
        # No face detected - person turned away or left
        if calibrated_face_position is not None:  # Only count after calibration
            away_count += 1
            cv2.putText(frame, "WARNING: FACE NOT DETECTED!", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    # Check for multiple people
    if detect_multiple_faces(faces):
        unauthorized_person_detected_count += 1
        cv2.putText(frame, "WARNING: MULTIPLE PEOPLE!", (50, 130), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    # YOLO object detection for phone/book
    yolo_results = yolo_model(frame, stream=True, verbose=False)
    for result in yolo_results:
        for box in result.boxes:
            cls = result.names[int(box.cls[0])]
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            if cls in ["cell phone", "book"]:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv2.putText(frame, cls, (x1, y1-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                phone_detected = cls == "cell phone"

    if phone_detected:
        phone_detected_count += 1
        cv2.putText(frame, "WARNING: PHONE DETECTED!", (50, 170), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    
    # Audio anomaly detection warning
    if audio_anomaly_count > 0 and total_frames % 30 == 0:
        cv2.putText(frame, "WARNING: AUDIO ANOMALY!", (50, 210), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 165, 0), 2)

    # Display session info
    cv2.putText(frame, f"Frames: {total_frames}", (width - 200, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, f"Violations: {away_count + phone_detected_count + unauthorized_person_detected_count + wrong_person_count}", 
                (width - 200, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    cv2.putText(frame, f"Audio alerts: {audio_anomaly_count}", 
                (width - 200, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 165, 0), 1)

    # Record video
    if recording_enabled and video_writer is not None:
        video_writer.write(frame)

    cv2.imshow("Exam Monitoring System", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
if video_writer is not None:
    video_writer.release()
audio_recording = False
cv2.destroyAllWindows()

# === SESSION SUMMARY ===
duration = int(time.time() - start_session_time)

# Create log content
log_content = f"""{'='*50}
  EXAM SESSION REPORT
{'='*50}
Session ID: {session_timestamp}
Duration: {duration} seconds ({duration//60} minutes)
Total frames: {total_frames}

--- VIOLATION STATISTICS ---
"""

if total_frames > 0:
    log_content += f"""Looking away: {away_count / total_frames * 100:.2f}% ({away_count} frames)
Phone detected: {phone_detected_count / total_frames * 100:.2f}% ({phone_detected_count} frames)
Multiple people: {unauthorized_person_detected_count / total_frames * 100:.2f}% ({unauthorized_person_detected_count} frames)
Wrong person detected: {wrong_person_count} times
Audio anomalies: {audio_anomaly_count} times
Total violations: {away_count + phone_detected_count + unauthorized_person_detected_count + wrong_person_count} frames
"""

if recording_enabled:
    log_content += f"""
--- RECORDED FILES ---
Video: {session_log_dir}/exam_session.avi
Audio: {session_log_dir}/exam_audio.wav
Log: {session_log_dir}/exam_log.txt
"""

log_content += f"{'='*50}\n"

# Print to console
print(log_content)

# Save to log file
log_file_path = f"{session_log_dir}/exam_log.txt"
with open(log_file_path, 'w', encoding='utf-8') as log_file:
    log_file.write(log_content)

print(f"\nLog saved to: {log_file_path}")
print(f"All session files saved to: {session_log_dir}/")
