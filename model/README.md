# 🎓 Hệ Thống Giám Sát Thi Trực Tuyến - AI Proctoring System

Ứng dụng phát hiện gian lận trong kỳ thi trực tuyến sử dụng AI, được xây dựng bằng Python, OpenCV và YOLOv8.

## 📋 Mô Tả

Hệ thống giám sát học sinh trong quá trình thi trực tuyến và phát hiện các hành vi gian lận theo thời gian thực:

### 🎯 **Tính Năng Phát Hiện**

- 🎭 **Xác thực danh tính** - Nhận diện khuôn mặt, cảnh báo nếu không phải người thi đúng
- 👀 **Nhìn chệch khỏi màn hình** - Phát hiện khi học sinh không tập trung vào màn hình thi (dựa vào vị trí đôi mắt)
- 📱 **Sử dụng điện thoại** - Nhận diện điện thoại di động trong khung hình
- 📚 **Sử dụng tài liệu** - Phát hiện sách vở, tài liệu tham khảo
- 👥 **Nhiều người** - Cảnh báo khi có nhiều hơn 1 người trong khung hình
- 🔊 **Phát hiện âm thanh bất thường** - Phân tích âm lượng thời gian thực, cảnh báo tiếng nói/tiếng ồn
- 🎥 **Ghi hình tự động** - Lưu video toàn bộ buổi thi để review
- 📁 **Lưu trữ theo phiên** - Mỗi phiên thi lưu trong folder riêng: `logs/YYYYMMDD_HHMMSS/`

## ✨ Tính Năng Nổi Bật

- ✅ **Tự động hiệu chuẩn** - Hệ thống tự động hiệu chỉnh vị trí chuẩn trước khi bắt đầu- ✅ **Nhận diện danh tính** - Xác thực đúng người thi bằng face recognition- ✅ **Phát hiện khuôn mặt** - Sử dụng OpenCV Haar Cascade để phát hiện khuôn mặt
- ✅ **Nhận diện vật thể** - YOLOv8 phát hiện điện thoại, sách vở
- ✅ **Theo dõi đôi mắt** - Phát hiện nhìn chệch dựa vào vị trí mắt
- ✅ **Phân tích âm thanh** - Phát hiện âm thanh bất thường thới gian thực
- ✅ **Ghi âm tự động** - Ghi âm toàn bộ buổi thi
- ✅ **Screen Recording** - Ghi lại toàn bộ buổi thi
- ✅ **Folder theo phiên** - Mỗi phiên thi lưu riêng: `logs/YYYYMMDD_HHMMSS/`
- ✅ **Báo cáo chi tiết** - Thống kê đầy đủ sau khi kết thúc

## 🛠️ Công Nghệ Sử Dụng

- **Python 3.13** - Ngôn ngữ lập trình chính
- **OpenCV** - Xử lý hình ảnh và phát hiện khuôn mặt
- **YOLOv8** - Mô hình AI phát hiện vật thể
- **DeepFace** - Nhận diện và xác thực khuôn mặt (sử dụng FaceNet model)
- **TensorFlow** - Framework deep learning cho DeepFace
- **NumPy** - Tính toán số học
- **PyAudio** - Xử lý âm thanh
- **Threading** - Xử lý đa luồng cho audio recording

## 📦 Yêu Cầu Hệ Thống

- Python 3.13 trở lên
- Webcam (camera tích hợp hoặc rời)
- Microphone
- Windows/Linux/MacOS
- RAM: Tối thiểu 4GB (khuyến nghị 8GB)
- Ổ cứng: ~500MB (cho recordings)
- Kết nối Internet (lần đầu chạy để tải model)

## 🚀 Hướng Dẫn Cài Đặt

### Bước 1: Clone hoặc tải dự án về

```bash
git clone https://github.com/BQBao-Hedspi4K67/DATN_LMS_EXAM_CHEATING_DETECTION.git
cd DATN_LMS_EXAM_CHEATING_DETECTION/model
```

### Bước 2: Tạo môi trường ảo (Virtual Environment)

```bash
python -m venv .venv
```

### Bước 3: Kích hoạt môi trường ảo

**Windows (Git Bash):**
```bash
source .venv/Scripts/activate
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Linux/MacOS:**
```bash
source .venv/bin/activate
```

### Bước 4: Cài đặt thư viện

```bash
pip install -r requirements.txt
```

**Lưu ý:** Tất cả files cần thiết (haarcascade XMLs, yolov8n.pt, bao.jpg) đã có sẵn trong folder `model/`.

### Bước 5: Chuẩn bị ảnh người thi (Đối với Face Recognition)

Thay thế file **`bao.jpg`** trong folder `model/` bằng ảnh của người thi:
```bash
# Ảnh phải chứa rõ khuôn mặt
# Kích thước khuyến nghị: 640x480 trở lên
# Ánh sáng tốt, nhìn thẳng vào camera
```

### Bước 6: Chạy ứng dụng

```bash
python main_exam_cheating_detection.py
```

hoặc

```bash
.venv/Scripts/python main_exam_cheating_detection.py
```

## 📖 Hướng Dẫn Sử Dụng

### 1️⃣ Khởi động ứng dụng
Chạy lệnh `python main_exam_cheating_detection.py` trong folder `model/`

### 2️⃣ Chuẩn bị (5 giây)
- Màn hình sẽ đếm ngược từ 5 → 1
- Ngồi thẳng trước camera
- Đảm bảo ánh sáng đủ sáng
- Microphone hoạt động tốt

### 3️⃣ Hiệu chuẩn (3 giây)
- **QUAN TRỌNG:** Nhìn thẳng vào camera
- Giữ khuôn mặt ở giữa màn hình
- Không di chuyển đầu
- Hệ thống ghi nhớ vị trí chuẩn

### 4️⃣ Giám sát
Ứng dụng bắt đầu theo dõi và hiển thị:
- ⚠️ **"WARNING: WRONG PERSON!"** - Không phải người thi đúng
- ⚠️ **"WARNING: LOOKING AWAY!"** - Nhìn chệch (phát hiện qua đôi mắt)
- ⚠️ **"WARNING: PHONE DETECTED!"** - Điện thoại
- ⚠️ **"WARNING: MULTIPLE PEOPLE!"** - Nhiều người
- ⚠️ **"WARNING: AUDIO ANOMALY!"** - Âm thanh bất thường (tiếng nói/ồn)
- 📊 **Frames** - Số lượng frame đã xử lý
- 📊 **Violations** - Tổng số vi phạm phát hiện
- 📊 **Audio alerts** - Số lần phát hiện âm thanh bất thường

### 5️⃣ Kết thúc
- Nhấn phím **`q`** để dừng (cửa sổ camera phải đang được chọn)
- Xem báo cáo chi tiết trong terminal
- Tất cả file được lưu trong folder phiên: **`logs/YYYYMMDD_HHMMSS/`**
  - `exam_session.avi` - Video recording
  - `exam_audio.wav` - Audio recording
  - `exam_log.txt` - Báo cáo chi tiết

## 📊 Kết Quả Mẫu

```
==================================================
  EXAM SESSION REPORT
==================================================
Session ID: 20250129_143022
Duration: 1800 seconds (30 minutes)
Total frames: 36000

--- VIOLATION STATISTICS ---
Looking away: 15.20% (5472 frames)
Phone detected: 1.50% (540 frames)
Multiple people: 0.00% (0 frames)
Wrong person detected: 0 times
Audio anomalies: 23 times
Total violations: 6012 frames

--- RECORDED FILES ---
Video: logs/20250129_143022/exam_session.avi
Audio: logs/20250129_143022/exam_audio.wav
Log: logs/20250129_143022/exam_log.txt
==================================================
```

## 🎯 Cách Hoạt Động

### 1. Phát hiện khuôn mặt
- Sử dụng **Haar Cascade Classifier** của OpenCV
- Phát hiện vị trí và kích thước khuôn mặt
- So sánh với vị trí đã hiệu chuẩn

### 1.1. Xác thực danh tính (Face Recognition với DeepFace)
```python
# Load ảnh reference từ bao.jpg
reference_image = cv2.imread("bao.jpg")

# Xác thực khuôn mặt với DeepFace (FaceNet model)
result = DeepFace.verify(
    current_face_region, 
    "bao.jpg",
    model_name='Facenet',
    enforce_detection=False
)

if not result['verified'] or result['distance'] > 0.4:  # Không khớp
    → "WARNING: WRONG PERSON!"
```

### 2. Phát hiện nhìn chệch (Eye Movement Detection)
```python
# Trong phase calibration: Lưu vị trí đôi mắt chuẩn
for (ex, ey, ew, eh) in eyes:
    calibrated_eye_positions.append((ex + ew//2, ey + eh//2))

# Trong monitoring: Tính khoảng cách chuyển động mắt
current_eye_x = ex + ew // 2
current_eye_y = ey + eh // 2

distance = sqrt((current_eye_x - calibrated_x)² + (current_eye_y - calibrated_y)²)

if distance > 50 pixels:  # Mắt di chuyển quá xa vị trí chuẩn
    → "WARNING: LOOKING AWAY!"
```

### 3. Phát hiện vật thể (YOLOv8)
```python
if detected_object == "cell phone":
    → "WARNING: PHONE DETECTED!"
if detected_object == "book":
    → "WARNING: BOOK DETECTED!"
```

### 4. Ghi hình và ghi âm
```python
# Video
video_writer.write(frame)  # 20 FPS
→ Lưu vào: logs/YYYYMMDD_HHMMSS/exam_session.avi

# Audio
audio_thread.record()  # 44100 Hz
→ Lưu vào: logs/YYYYMMDD_HHMMSS/exam_audio.wav

# Log file
→ Lưu vào: logs/YYYYMMDD_HHMMSS/exam_log.txt
```

### 5. Phát hiện âm thanh bất thường (Real-time Audio Detection)
```python
# Phân tích âm lượng trong background thread
audio_data = np.frombuffer(data, dtype=np.int16)
volume = np.abs(audio_data).mean()

if volume > 1000:  # Ngưỡng phát hiện tiếng ồn
    audio_anomaly_count += 1
    → "WARNING: AUDIO ANOMALY!"
```

## ⚙️ Tùy Chỉnh

### Điều chỉnh độ nhạy
Mở file `main_exam_cheating_detection.py` và sửa các ngưỡng:

```python
# Ngưỡng hiện tại - Eye movement based detection
EYE_MOVEMENT_THRESHOLD = 50    # pixels - Chuyển động mắt (giảm = nhạy hơn)
AUDIO_VOLUME_THRESHOLD = 1000  # Ngưỡng âm lượng (giảm = nhạy hơn)
FACE_RECOGNITION_THRESHOLD = 0.4  # DeepFace distance (giảm = nghiêm ngặt hơn)
```

### Thay đổi thư mục lưu file
```python
# Mặc định lưu trong folder logs/YYYYMMDD_HHMMSS/
session_log_dir = f"logs/{session_timestamp}"

# Để lưu nơi khác:
session_log_dir = f"D:/recordings/{session_timestamp}"
```

## 🌐 Tích Hợp với LMS (Learning Management System)

Hệ thống này được thiết kế để dễ dàng tích hợp vào các LMS như Moodle, Canvas, Blackboard, hoặc hệ thống tự phát triển.

### **Kiến Trúc Tích Hợp**

```
┌─────────────────┐
│   LMS Frontend  │ (React/Vue/Angular)
│   (Browser)     │
└────────┬────────┘
         │ WebSocket + WebRTC
         │
┌────────▼────────┐
│  Backend API    │ (FastAPI/Flask)
│  Python Server  │
└────────┬────────┘
         │
┌────────▼────────┐
│  AI Processing  │ (main_exam_cheating_detection.py)
│  - Face Detect  │
│  - YOLO         │
│  - Audio        │
└─────────────────┘
```

### **Phương Pháp Tích Hợp**

#### **1. REST API Integration**
```python
# Tạo API endpoints cho LMS
@app.post("/api/exam/start")
async def start_exam(student_id: str, exam_id: str):
    session = create_monitoring_session(student_id, exam_id)
    return {"session_id": session.id}

@app.post("/api/exam/violation")
async def log_violation(session_id: str, violation: dict):
    save_violation_to_db(session_id, violation)
    return {"status": "logged"}

@app.post("/api/exam/end")
async def end_exam(session_id: str):
    report = generate_final_report(session_id)
    return report
```

#### **2. WebSocket Real-time Communication**
```javascript
// Frontend JavaScript
const ws = new WebSocket('ws://your-api.com/monitor');

// Send video frames
ws.send(JSON.stringify({
    frame: base64_encoded_frame,
    student_id: studentId,
    exam_id: examId
}));

// Receive violations
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    showWarning(data.violation);
    updateRiskScore(data.risk_score);
};
```

#### **3. Browser-based Detection**
```javascript
// Detect tab switching
document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        logViolation('tab_switch');
    }
});

// Disable copy/paste
document.addEventListener('copy', (e) => e.preventDefault());
document.addEventListener('paste', (e) => e.preventDefault());

// Fullscreen enforcement
document.documentElement.requestFullscreen();
```

### **Database Schema**

```sql
-- Phiên thi
CREATE TABLE exam_sessions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    exam_id INT,
    start_time DATETIME,
    end_time DATETIME,
    ai_risk_score INT,
    risk_level VARCHAR(20),
    video_url VARCHAR(255),
    audio_url VARCHAR(255)
);

-- Vi phạm
CREATE TABLE violations (
    id INT PRIMARY KEY AUTO_INCREMENT,
    session_id INT,
    violation_type VARCHAR(50),
    timestamp DATETIME,
    severity INT,
    FOREIGN KEY (session_id) REFERENCES exam_sessions(id)
);
```

### **Luồng Hoạt Động Tích Hợp**

```
1. Học sinh login LMS → Chọn bài thi
2. LMS gọi API /exam/start → Nhận session_id
3. Browser yêu cầu quyền camera + microphone
4. Kết nối WebSocket → Bắt đầu streaming
5. AI xử lý real-time → Phát hiện vi phạm
6. Gửi violations → LMS database
7. Kết thúc thi → Upload recordings
8. Generate report → Hiển thị cho giáo viên
```

## 🐛 Khắc Phục Sự Cố

### ❌ Lỗi: "Could not open camera"
**Giải pháp:**
- Kiểm tra ứng dụng khác đang dùng camera
- Cấp quyền camera cho Python
- Thử `cv2.VideoCapture(1)` thay vì `0`

### ❌ Lỗi: "Could not load cascade classifier"
**Giải pháp:**
```bash
curl -o haarcascade_frontalface_default.xml https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml
curl -o haarcascade_eye.xml https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_eye.xml
curl -o haarcascade_smile.xml https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_smile.xml
```

### ❌ Lỗi: PyAudio không cài được (Windows)
**Giải pháp:**
```bash
# Download wheel file từ: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
pip install PyAudio-0.2.14-cp313-cp313-win_amd64.whl
```

### ❌ Phát hiện không chính xác
**Giải pháp:**
- Ánh sáng đầy đủ (không quá tối/sáng)
- Camera ngang tầm mắt, cách 50-100cm
- Nền đơn giản, ít nhiễu
- Điều chỉnh ngưỡng trong code

### ❌ Lỗi âm thanh
**Giải pháp:**
- Kiểm tra microphone hoạt động
- Cấp quyền microphone
- Kiểm tra PyAudio: `python -c "import pyaudio"`

## 📁 Cấu Trúc Dự Án

```
Exam-Cheating-Detection-Application-Using-Python/
├── .venv/                              # Môi trường ảo Python
├── .gitignore                          # Git ignore rules
├── LICENSE                             # Giấy phép MIT
├── README.md                           # File này
├── requirements.txt                    # Danh sách thư viện
├── main_exam_cheating_detection.py     # ⭐ File chính
├── haarcascade_frontalface_default.xml # Phát hiện mặt
├── haarcascade_eye.xml                 # Phát hiện mắt
├── haarcascade_smile.xml               # Phát hiện môi
├── yolov8n.pt                          # YOLOv8 model (auto-download)
├── exam_session_*.avi                  # Video recordings (auto-gen)
└── exam_audio_*.wav                    # Audio recordings (auto-gen)
```

## 📝 Ghi Chú

- ✅ Tương thích Python 3.13
- ✅ Tự động download YOLOv8 model lần đầu (~6MB)
- ✅ Recording tự động lưu với timestamp
- ✅ Có thể chạy offline sau khi download model
- ✅ Hỗ trợ multi-threading cho audio
- ⚠️ Cần ~500MB ổ cứng cho mỗi buổi thi 30 phút

## 📄 Giấy Phép

MIT License - Xem file [LICENSE](LICENSE) để biết thêm chi tiết

## 🤝 Đóng Góp

Mọi đóng góp đều được chào đón! Hãy tạo Pull Request hoặc Issue nếu bạn có ý tưởng cải thiện.

### Roadmap Phát Triển
- [ ] Web-based interface
- [ ] FastAPI REST API
- [ ] React/Vue frontend
- [ ] Cloud storage integration
- [ ] Admin dashboard
- [ ] Multi-language support
- [ ] Mobile app support

## 📧 Liên Hệ

Nếu có thắc mắc hoặc cần hỗ trợ, vui lòng tạo Issue trên GitHub hoặc liên hệ: buiquocbao213@gmail.com

---

**Phát triển bởi:** Bùi Quốc Bảo  
**Công nghệ:** Python 3.13 + OpenCV + YOLOv8 + PyAudio  
**Năm:** 2025  
**Mục đích:** Đồ án tốt nghiệp - Hệ thống LMS tích hợp AI Proctoring
