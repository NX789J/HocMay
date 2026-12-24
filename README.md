# Cổng Đào tạo Đại học & Cảnh báo Sớm Rớt môn

EduPortal AI là ứng dụng máy học hỗ trợ quản lý học vụ đại học, theo dõi kết quả học tập và cảnh báo sớm sinh viên có nguy cơ rớt môn. Dự án gồm giao diện **Streamlit**, API **Flask** và cơ sở dữ liệu **SQLite**.

## Tính năng chính

- Đăng nhập theo hai phân hệ: giảng viên/đào tạo và sinh viên.
- Tổng quan học vụ: số sinh viên, lớp học phần, bảng điểm và cảnh báo.
- Quản lý danh sách sinh viên, học phần, đăng ký học phần và bảng điểm.
- Tra cứu thời khóa biểu, lịch thi, thông báo và thông tin cá nhân sinh viên.
- Dự báo sớm kết quả học phần từ chuyên cần, điểm chuyên cần, TX1 và TX2/Giữa kỳ.
- Dự báo đầy đủ khi đã có điểm cuối học phần.
- Ước lượng xác suất rớt môn, mức nguy cơ, điểm rớt và đề xuất hỗ trợ.
- Quản lý phiếu cảnh báo, lưu lịch sử dự báo và cập nhật trạng thái xử lý.
- Dự báo hàng loạt cho nhiều sinh viên và huấn luyện lại mô hình từ dữ liệu hiện có.

## Công nghệ sử dụng

| Thành phần | Công nghệ |
|---|---|
| Giao diện | Streamlit |
| API | Flask |
| Cơ sở dữ liệu | SQLite |
| Mô hình | scikit-learn |
| Xử lý dữ liệu | pandas, NumPy |
| Biểu đồ | Altair |
| Lưu mô hình | joblib |
| Gọi API từ giao diện | requests |

## Cấu trúc dự án

```text
HocMay/
├── backend.py                         # Flask API và mô hình ML
├── frontend.py                        # Giao diện Streamlit
├── database.py                        # Khởi tạo, truy vấn và seed SQLite
├── eduguard.db                        # Cơ sở dữ liệu SQLite
├── university_grades_dataset.csv      # Bộ dữ liệu điểm học phần
├── student_grade_ai_model.pkl         # Bundle mô hình đã huấn luyện
├── requirements.txt                   # Thư viện Python
├── README.md
└── gitignore
```

## Yêu cầu môi trường

- Python 3.9 trở lên.
- Trình duyệt web.
- Thư viện được khai báo trong `requirements.txt`.

Khuyến nghị sử dụng môi trường ảo để tránh xung đột thư viện.

```powershell
cd HocMay
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Nếu PowerShell không cho chạy script kích hoạt môi trường, có thể dùng:

```powershell
.venv\Scripts\activate.bat
```

## Chạy ứng dụng

Cần mở hai cửa sổ terminal tại thư mục gốc dự án.

### 1. Khởi chạy API

```powershell
python backend.py
```

API mặc định chạy tại `http://127.0.0.1:5000`.

Kiểm tra trạng thái:

```text
GET http://127.0.0.1:5000/api/health
```

### 2. Khởi chạy giao diện

```powershell
streamlit run frontend.py
```

Giao diện mặc định chạy tại `http://localhost:8501`.

Dữ liệu và mô hình được khởi tạo tự động khi backend bắt đầu nếu chưa tồn tại.

## Tài khoản demo

| Vai trò | Tài khoản | Mật khẩu |
|---|---|---|
| Giảng viên / Đào tạo | `giangvien` | `123456` |
| Giảng viên / Đào tạo thay thế | `admin` | `123456` |
| Sinh viên nguy cơ cao | `22CNTT001` | `123456` |
| Sinh viên thành tích tốt | `22CNTT002` | `123456` |

Tài khoản demo chỉ phù hợp cho môi trường phát triển và thử nghiệm.

## Các phân hệ giao diện

- **Tổng quan & Thông báo**: thống kê, bảng tin và thông báo học vụ.
- **Danh sách & Điểm Sinh viên**: xem danh sách sinh viên và hồ sơ học tập.
- **Sổ điểm học phần**: cập nhật chuyên cần, điểm chuyên cần, TX1, TX2/Giữa kỳ và điểm cuối.
- **Cổng Sinh viên**: GPA, bảng điểm, thời khóa biểu, đăng ký học phần và cảnh báo cá nhân.
- **Thời khóa biểu & Lịch thi**: tra cứu lịch học theo sinh viên hoặc lịch chung.
- **Dự báo AI**: nhập đầu điểm hoặc mô phỏng kết quả học phần.
- **Cảnh báo Sớm Rớt môn**: xem, lọc và cập nhật trạng thái phiếu cảnh báo.
- **Dự báo hàng loạt**: dự báo nhiều bản ghi bằng dữ liệu nhập trên giao diện.

## Luồng dự báo AI

Mô hình hỗ trợ hai tình huống:

### Dự báo sớm — 4 đầu điểm

Được sử dụng khi chưa có điểm cuối học phần:

- Tỷ lệ chuyên cần (`attendance_pct`), thang 0–100.
- Điểm chuyên cần (`cc_score`), thang 10.
- Điểm thường xuyên 1 (`tx1_score`), thang 10.
- Điểm thường xuyên 2 hoặc Giữa kỳ (`tx2_score`), thang 10.

Mô hình dự đoán điểm cuối học phần, điểm tổng kết và xác suất rớt môn.

### Đánh giá đầy đủ — 5 đầu điểm

Khi đã có điểm cuối học phần (`final_score`), mô hình sử dụng cả năm đầu điểm để dự đoán điểm tổng kết và xác suất rớt môn.

Điểm tổng kết trong dữ liệu huấn luyện được tính theo công thức:

```text
Tổng kết = 10% Điểm chuyên cần
         + 20% Điểm thường xuyên 1
         + 20% Điểm thường xuyên 2/Giữa kỳ
         + 50% Điểm cuối học phần
```

Một sinh viên được gắn nhãn rớt khi ít nhất một điều kiện sau xảy ra:

- Tổng kết thấp hơn 4.0.
- Chuyên cần thấp hơn 65%.
- Điểm cuối học phần thấp hơn 2.0.

## Quy trình dữ liệu và huấn luyện

Backend kết hợp dữ liệu từ:

- `university_grades_dataset.csv` — bộ dữ liệu tổng hợp mặc định.
- Các bản ghi học phần đã đủ điểm trong bảng `enrollments` của SQLite.

Hai lớp mô hình chính:

- **Gradient Boosting Regressor**: dự báo điểm cuối và điểm tổng kết.
- **Random Forest Classifier**: phân loại nguy cơ rớt môn.

Mô hình được lưu thành `student_grade_ai_model.pkl`. Có thể huấn luyện lại bằng API `POST /api/train` hoặc chức năng huấn luyện trên giao diện.

> Các chỉ số hiệu năng hiển thị trong ứng dụng được tính trên tập kiểm thử 20% với seed cố định. Chúng không thay thế đánh giá nghiệp vụ hoặc kiểm thử ngoại tuyến trên dữ liệu thực tế.

## Cơ sở dữ liệu SQLite

Database mặc định là `eduguard.db`, chứa các bảng:

- `students`: thông tin sinh viên.
- `courses`: học phần, giảng viên, phòng học và lịch học.
- `enrollments`: đăng ký, chuyên cần và điểm từng học phần.
- `announcements`: thông báo học vụ.
- `predictions`: lịch sử dự báo AI.
- `alerts`: phiếu cảnh báo sớm rớt môn.

File `database.py` chịu trách nhiệm khởi tạo, migration cột mới, truy vấn và seed dữ liệu mẫu.

## API chính

Base URL: `http://127.0.0.1:5000`

| Phương thức | Endpoint | Chức năng |
|---|---|---|
| `GET` | `/api/health` | Kiểm tra API và trạng thái mô hình |
| `GET` | `/api/model-info` | Xem chỉ số mô hình |
| `POST` | `/api/train` | Huấn luyện lại mô hình |
| `GET` | `/api/dashboard` | Dữ liệu tổng quan |
| `GET` | `/api/students/next-id` | Sinh mã sinh viên kế tiếp |
| `GET`, `POST` | `/api/students` | Danh sách hoặc tạo sinh viên |
| `POST` | `/api/predict` | Dự báo một bản ghi |
| `POST` | `/api/simulate` | Mô phỏng dự báo không lưu dữ liệu |
| `POST` | `/api/predict-batch` | Dự báo hàng loạt |
| `GET` | `/api/courses` | Danh sách học phần |
| `POST` | `/api/courses` | Tạo hoặc cập nhật học phần |
| `POST` | `/api/enroll` | Đăng ký học phần |
| `GET`, `POST` | `/api/gradebook/<course_code>` | Xem hoặc cập nhật sổ điểm |
| `GET` | `/api/student-portal/<student_id>` | Dữ liệu cổng sinh viên |
| `GET`, `POST` | `/api/announcements` | Xem hoặc tạo thông báo |
| `GET` | `/api/alerts` | Danh sách cảnh báo |
| `PATCH` | `/api/alerts/<alert_id>` | Cập nhật trạng thái cảnh báo |
| `GET` | `/api/history` | Lịch sử dự báo |

### Ví dụ gọi dự báo

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/predict" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"attendance_pct":82,"cc_score":7.5,"tx1_score":6.8,"tx2_score":7.0}'
```

Ví dụ JSON khi đã có điểm cuối:

```json
{
  "attendance_pct": 82,
  "cc_score": 7.5,
  "tx1_score": 6.8,
  "tx2_score": 7.0,
  "final_score": 6.5
}
```

## Cách đọc kết quả cảnh báo

- **Cao**: xác suất rớt môn cao hoặc vi phạm ngưỡng chuyên cần/điểm liệt.
- **Trung bình/Chờ theo dõi**: có một hoặc nhiều yếu tố rủi ro cần theo dõi.
- **Thấp/An toàn**: các chỉ tiêu dự báo chưa vượt ngưỡng cảnh báo.

Kết quả chỉ mang tính hỗ trợ ra quyết định. Cố vấn học tập cần đối chiếu quy định đào tạo, tình hình thực tế và dữ liệu điểm chuẩn của nhà trường.

## Xử lý lỗi thường gặp

### Frontend báo không kết nối được backend

1. Kiểm tra terminal backend còn chạy hay không.
2. Mở `http://127.0.0.1:5000/api/health`.
3. Chạy lại `python backend.py`.

### Port 5000 hoặc 8501 đã được sử dụng

Chạy ứng dụng với cổng khác nếu muốn, đồng thời cập nhật `BACKEND_URL` trong `frontend.py` khi đổi cổng của backend:

```python
BACKEND_URL = "http://127.0.0.1:5001"
```

Và đổi tham số `app.run` trong `backend.py` cho khớp:

```python
app.run(host="127.0.0.1", port=5001, debug=False, use_reloader=False)
```

### Thiếu thư viện

```powershell
pip install -r requirements.txt
```

Nếu máy thiếu thư viện Altair hoặc lỗi import, có thể cài trực tiếp:

```powershell
pip install altair
```

### Mô hình không tải được

Xóa `student_grade_ai_model.pkl` và khởi chạy lại backend để backend huấn luyện mô hình mặc định. Không xóa `eduguard.db` trừ khi chủ ý reset toàn bộ dữ liệu thử nghiệm.

### Muốn reset dữ liệu demo

Xóa `eduguard.db` trước khi chạy `python backend.py`. Backend sẽ khởi tạo lại database và dữ liệu mẫu.

## Ghi chú triển khai và bảo mật

- Hệ thống demo hiện dùng xác thực cố định phía giao diện, chưa có mật khẩu băm hoặc phiên OAuth/JWT.
- Không dùng dữ liệu thật hoặc tài khoản demo để triển khai công khai mà chưa bổ sung xác thực, phân quyền và mã hóa truyền tải.
- API hiện mở ở `127.0.0.1`; để triển khai mạng nội bộ cần cấu hình firewall, biến môi trường và xác thực API.
- SQLite phù hợp cho thử nghiệm và triển khai quy mô nhỏ; không nên coi là giải pháp đồng thời đa người dùng ở quy mô sản xuất.

## Giấy phép

Dự án được sử dụng cho mục đích học tập và thử nghiệm. Khi sử dụng lại nguồn trong một sản phẩm khác, cần bám sát yêu cầu của kho lưu trữ hoặc bổ sung giấy phép phù hợp.
