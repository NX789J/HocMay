"""
Cơ sở dữ liệu SQLite cho Cổng Thông Tin Đào Tạo Đại Học Tích Hợp AI (EduPortal AI)
Bao gồm: Sinh viên, Học phần & Lịch học, Đăng ký & Bảng điểm thành phần,
Thông báo học vụ, Lịch sử dự báo AI và Trung tâm Cảnh báo Sớm Rớt môn.
"""

import json
import os
import sqlite3
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eduguard.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def convert_grade_vn(score_10):
    """Quy đổi điểm thang 10 sang thang 4.0, điểm chữ và xếp loại"""
    if score_10 is None:
        return None, "—", "Chưa có điểm"
    s = round(float(score_10), 2)
    if s >= 9.0:
        return 4.0, "A+", "Xuất sắc"
    if s >= 8.5:
        return 4.0, "A", "Giỏi"
    if s >= 8.0:
        return 3.5, "B+", "Khá giỏi"
    if s >= 7.0:
        return 3.0, "B", "Khá"
    if s >= 6.5:
        return 2.5, "C+", "Trung bình khá"
    if s >= 5.5:
        return 2.0, "C", "Trung bình"
    if s >= 5.0:
        return 1.5, "D+", "Trung bình yếu"
    if s >= 4.0:
        return 1.0, "D", "Đạt (sát ngưỡng)"
    return 0.0, "F", "Không đạt (Rớt môn)"


def init_db():
    """Khởi tạo đầy đủ các bảng của Cổng Đào tạo Đại học"""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            department TEXT NOT NULL,
            class_name TEXT NOT NULL,
            academic_year TEXT NOT NULL,
            email TEXT DEFAULT '',
            advisor_name TEXT DEFAULT 'ThS. Nguyễn Minh Tuấn',
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_code TEXT PRIMARY KEY,
            course_name TEXT NOT NULL,
            semester TEXT NOT NULL DEFAULT 'HK1 2026-2027',
            credits INTEGER NOT NULL DEFAULT 3,
            lecturer TEXT NOT NULL,
            room TEXT NOT NULL,
            day_of_week TEXT NOT NULL,
            time_slot TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            exam_date TEXT NOT NULL,
            total_sessions INTEGER NOT NULL DEFAULT 15,
            department TEXT NOT NULL DEFAULT 'Công nghệ thông tin',
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            course_code TEXT NOT NULL,
            attended_sessions INTEGER NOT NULL DEFAULT 12,
            cc_score REAL,
            bt_score REAL,
            midterm_score REAL,
            final_score REAL,
            total_score_10 REAL,
            gpa_4 REAL,
            letter_grade TEXT DEFAULT '—',
            status TEXT DEFAULT 'Đang học',
            updated_at TEXT NOT NULL,
            UNIQUE(student_id, course_code),
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (course_code) REFERENCES courses(course_code)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'Học vụ',
            content TEXT NOT NULL,
            author TEXT NOT NULL DEFAULT 'Phòng Đào tạo',
            is_important INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            course_name TEXT NOT NULL,
            attendance_pct REAL NOT NULL,
            cc_score REAL NOT NULL DEFAULT 7.0,
            tx1_score REAL NOT NULL DEFAULT 6.0,
            tx2_score REAL NOT NULL DEFAULT 6.0,
            final_score REAL,
            predicted_final_score REAL,
            predicted_marks REAL NOT NULL,
            score_10 REAL NOT NULL,
            gpa_4 REAL NOT NULL,
            letter_grade TEXT NOT NULL,
            fail_probability REAL NOT NULL,
            risk_level TEXT NOT NULL,
            risk_factors TEXT NOT NULL,
            recommendations TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        )
    """)

    # Migration tự động nếu bảng predictions cũ chưa có các cột điểm mới
    cur.execute("PRAGMA table_info(predictions)")
    existing_cols = {row[1] for row in cur.fetchall()}
    for col_name, col_def in [
        ("cc_score", "REAL DEFAULT 7.0"),
        ("tx1_score", "REAL DEFAULT 6.0"),
        ("tx2_score", "REAL DEFAULT 6.0"),
        ("final_score", "REAL"),
        ("predicted_final_score", "REAL"),
    ]:
        if col_name not in existing_cols:
            cur.execute(f"ALTER TABLE predictions ADD COLUMN {col_name} {col_def}")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            prediction_id INTEGER,
            course_name TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            fail_probability REAL NOT NULL,
            predicted_marks REAL NOT NULL,
            reason TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Mới',
            advisor_note TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (prediction_id) REFERENCES predictions(id)
        )
    """)

    conn.commit()
    conn.close()


# ─────────────────────────────────────────────────────────────────────────────
#  SINH VIÊN
# ─────────────────────────────────────────────────────────────────────────────

def generate_next_student_id(prefix="22CNTT"):
    """Tự động sinh mã số sinh viên tiếp theo (VD: 22CNTT013, 22CNTT014...)"""
    import re
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT student_id FROM students")
    existing = [r[0] for r in cur.fetchall()]
    conn.close()

    max_num = 0
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)$", re.IGNORECASE)
    for sid in existing:
        m = pattern.match(str(sid).strip())
        if m:
            max_num = max(max_num, int(m.group(1)))

    next_num = max_num + 1
    candidate = f"{prefix}{next_num:03d}"
    existing_set = {s.upper() for s in existing}
    while candidate.upper() in existing_set:
        next_num += 1
        candidate = f"{prefix}{next_num:03d}"
    return candidate


def upsert_student(student_id, full_name, department, class_name, academic_year,
                   email="", advisor_name="ThS. Nguyễn Minh Tuấn"):
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    student_id = student_id.strip().upper()
    if not email:
        email = f"{student_id.lower()}@sv.edu.vn"

    cur.execute("""
        INSERT INTO students (student_id, full_name, department, class_name, academic_year, email, advisor_name, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(student_id) DO UPDATE SET
            full_name=excluded.full_name,
            department=excluded.department,
            class_name=excluded.class_name,
            academic_year=excluded.academic_year,
            email=CASE WHEN excluded.email != '' THEN excluded.email ELSE students.email END,
            advisor_name=CASE WHEN excluded.advisor_name != '' THEN excluded.advisor_name ELSE students.advisor_name END
    """, (student_id, full_name.strip(), department, class_name, academic_year, email, advisor_name, now))
    conn.commit()
    conn.close()
    return student_id


def get_all_students():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            s.*,
            p.course_name AS latest_course,
            p.predicted_marks AS latest_marks,
            p.score_10 AS latest_score_10,
            p.letter_grade AS latest_grade,
            p.fail_probability AS latest_fail_prob,
            p.risk_level AS latest_risk_level,
            p.attendance_pct AS latest_attendance,
            p.created_at AS latest_assessed_at
        FROM students s
        LEFT JOIN predictions p ON p.id = (
            SELECT id FROM predictions
            WHERE student_id = s.student_id
            ORDER BY created_at DESC, id DESC
            LIMIT 1
        )
        ORDER BY
            CASE p.risk_level
                WHEN 'Nguy cơ cao' THEN 1
                WHEN 'Cần theo dõi' THEN 2
                WHEN 'An toàn' THEN 3
                ELSE 4
            END,
            s.student_id ASC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


# ─────────────────────────────────────────────────────────────────────────────
#  HỌC PHẦN & LỊCH HỌC (COURSES & TIMETABLE)
# ─────────────────────────────────────────────────────────────────────────────

def upsert_course(course_code, course_name, semester, credits, lecturer, room,
                  day_of_week, time_slot, start_date, end_date, exam_date,
                  total_sessions=15, department="Công nghệ thông tin"):
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    course_code = course_code.strip().upper()

    cur.execute("""
        INSERT INTO courses (
            course_code, course_name, semester, credits, lecturer, room,
            day_of_week, time_slot, start_date, end_date, exam_date,
            total_sessions, department, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(course_code) DO UPDATE SET
            course_name=excluded.course_name,
            semester=excluded.semester,
            credits=excluded.credits,
            lecturer=excluded.lecturer,
            room=excluded.room,
            day_of_week=excluded.day_of_week,
            time_slot=excluded.time_slot,
            start_date=excluded.start_date,
            end_date=excluded.end_date,
            exam_date=excluded.exam_date,
            total_sessions=excluded.total_sessions,
            department=excluded.department
    """, (
        course_code, course_name.strip(), semester, int(credits), lecturer.strip(),
        room.strip(), day_of_week, time_slot, start_date, end_date, exam_date,
        int(total_sessions), department, now
    ))
    conn.commit()
    conn.close()
    return course_code


def get_all_courses(semester=None):
    conn = get_connection()
    cur = conn.cursor()
    query = """
        SELECT c.*,
               (SELECT COUNT(*) FROM enrollments e WHERE e.course_code = c.course_code) AS enrolled_count
        FROM courses c
    """
    params = []
    if semester and semester != "Tất cả":
        query += " WHERE c.semester = ?"
        params.append(semester)
    query += """
        ORDER BY
            CASE c.day_of_week
                WHEN 'Thứ 2' THEN 2 WHEN 'Thứ 3' THEN 3 WHEN 'Thứ 4' THEN 4
                WHEN 'Thứ 5' THEN 5 WHEN 'Thứ 6' THEN 6 WHEN 'Thứ 7' THEN 7
                ELSE 8
            END,
            c.time_slot ASC, c.course_code ASC
    """
    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


# ─────────────────────────────────────────────────────────────────────────────
#  ĐĂNG KÝ HỌC PHẦN & BẢNG ĐIỂM THÀNH PHẦN (ENROLLMENTS & GRADEBOOK)
# ─────────────────────────────────────────────────────────────────────────────

def compute_enrollment_grade(attended_sessions, total_sessions, cc_score, bt_score, midterm_score, final_score):
    """Tính điểm tổng kết theo trọng số chuẩn ĐH: CC 10% + BT 20% + GK 20% + CK 50%"""
    att_pct = round((attended_sessions / max(1, total_sessions)) * 100.0, 1)
    if att_pct < 65.0:
        status = "Cấm thi (vắng >35%)"
    else:
        status = "Đang học"

    if final_score is not None and cc_score is not None and bt_score is not None and midterm_score is not None:
        total_10 = round(0.10 * cc_score + 0.20 * bt_score + 0.20 * midterm_score + 0.50 * final_score, 2)
        if att_pct < 65.0:
            total_10 = 0.0
            gpa_4, letter, _ = 0.0, "F", "Cấm thi"
            status = "Cấm thi"
        else:
            gpa_4, letter, _ = convert_grade_vn(total_10)
            status = "Đạt" if total_10 >= 4.0 else "Rớt môn"
        return total_10, gpa_4, letter, status

    return None, None, "—", status


def upsert_enrollment(student_id, course_code, attended_sessions=12,
                      cc_score=None, bt_score=None, midterm_score=None, final_score=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT total_sessions FROM courses WHERE course_code = ?", (course_code,))
    row = cur.fetchone()
    total_sessions = row["total_sessions"] if row else 15

    def _clean(val):
        if val is None or str(val).strip() == "":
            return None
        return round(max(0.0, min(10.0, float(val))), 2)

    cc = _clean(cc_score)
    bt = _clean(bt_score)
    mid = _clean(midterm_score)
    fin = _clean(final_score)
    att = max(0, min(int(total_sessions), int(attended_sessions)))

    total_10, gpa_4, letter, status = compute_enrollment_grade(att, total_sessions, cc, bt, mid, fin)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cur.execute("""
        INSERT INTO enrollments (
            student_id, course_code, attended_sessions, cc_score, bt_score,
            midterm_score, final_score, total_score_10, gpa_4, letter_grade, status, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(student_id, course_code) DO UPDATE SET
            attended_sessions=excluded.attended_sessions,
            cc_score=excluded.cc_score,
            bt_score=excluded.bt_score,
            midterm_score=excluded.midterm_score,
            final_score=excluded.final_score,
            total_score_10=excluded.total_score_10,
            gpa_4=excluded.gpa_4,
            letter_grade=excluded.letter_grade,
            status=excluded.status,
            updated_at=excluded.updated_at
    """, (student_id.strip().upper(), course_code.strip().upper(), att, cc, bt, mid, fin, total_10, gpa_4, letter, status, now))
    conn.commit()
    conn.close()
    return {
        "student_id": student_id.strip().upper(),
        "course_code": course_code.strip().upper(),
        "attended_sessions": att,
        "total_sessions": total_sessions,
        "attendance_pct": round((att / max(1, total_sessions)) * 100.0, 1),
        "total_score_10": total_10,
        "gpa_4": gpa_4,
        "letter_grade": letter,
        "status": status,
    }


def get_course_gradebook(course_code):
    """Lấy bảng điểm & chuyên cần của toàn bộ sinh viên trong 1 lớp học phần"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT e.*, s.full_name, s.class_name, s.department,
               c.course_name, c.total_sessions, c.credits, c.lecturer, c.room,
               c.day_of_week, c.time_slot, c.start_date, c.end_date, c.exam_date
        FROM enrollments e
        JOIN students s ON s.student_id = e.student_id
        JOIN courses c ON c.course_code = e.course_code
        WHERE e.course_code = ?
        ORDER BY s.student_id ASC
    """, (course_code.strip().upper(),))
    rows = []
    for r in cur.fetchall():
        d = dict(r)
        d["attendance_pct"] = round((d["attended_sessions"] / max(1, d["total_sessions"])) * 100.0, 1)
        rows.append(d)
    conn.close()
    return rows


def get_student_portal_data(student_id):
    """Tổng hợp hồ sơ, thời khóa biểu, bảng điểm, GPA tích lũy & cảnh báo của 1 sinh viên"""
    sid = student_id.strip().upper()
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM students WHERE student_id = ?", (sid,))
    stu = cur.fetchone()
    if not stu:
        conn.close()
        return None
    student = dict(stu)

    cur.execute("""
        SELECT e.*, c.course_name, c.semester, c.credits, c.lecturer, c.room,
               c.day_of_week, c.time_slot, c.start_date, c.end_date, c.exam_date, c.total_sessions
        FROM enrollments e
        JOIN courses c ON c.course_code = e.course_code
        WHERE e.student_id = ?
        ORDER BY c.semester DESC,
            CASE c.day_of_week
                WHEN 'Thứ 2' THEN 2 WHEN 'Thứ 3' THEN 3 WHEN 'Thứ 4' THEN 4
                WHEN 'Thứ 5' THEN 5 WHEN 'Thứ 6' THEN 6 WHEN 'Thứ 7' THEN 7
                ELSE 8
            END
    """, (sid,))
    enrollments = []
    total_credits_registered = 0
    earned_credits = 0
    weighted_gpa4 = 0.0
    weighted_10 = 0.0
    graded_credits = 0

    for r in cur.fetchall():
        d = dict(r)
        d["attendance_pct"] = round((d["attended_sessions"] / max(1, d["total_sessions"])) * 100.0, 1)
        enrollments.append(d)
        total_credits_registered += d["credits"]
        if d["total_score_10"] is not None:
            graded_credits += d["credits"]
            weighted_gpa4 += (d["gpa_4"] or 0.0) * d["credits"]
            weighted_10 += d["total_score_10"] * d["credits"]
            if d["status"] == "Đạt":
                earned_credits += d["credits"]

    gpa_4_cum = round(weighted_gpa4 / graded_credits, 2) if graded_credits > 0 else 0.0
    avg_10_cum = round(weighted_10 / graded_credits, 2) if graded_credits > 0 else 0.0

    cur.execute("""
        SELECT * FROM alerts
        WHERE student_id = ?
        ORDER BY created_at DESC
    """, (sid,))
    alerts = [dict(r) for r in cur.fetchall()]

    conn.close()
    return {
        "student": student,
        "summary": {
            "registered_credits": total_credits_registered,
            "earned_credits": earned_credits,
            "gpa_4": gpa_4_cum,
            "avg_10": avg_10_cum,
            "course_count": len(enrollments),
            "open_alerts": sum(1 for a in alerts if a["status"] != "Đã xử lý"),
        },
        "enrollments": enrollments,
        "alerts": alerts,
    }


# ─────────────────────────────────────────────────────────────────────────────
#  THÔNG BÁO HỌC VỤ (ANNOUNCEMENTS)
# ─────────────────────────────────────────────────────────────────────────────

def create_announcement(title, content, category="Học vụ", author="Phòng Đào tạo", is_important=False):
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
        INSERT INTO announcements (title, category, content, author, is_important, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title.strip(), category, content.strip(), author.strip(), 1 if is_important else 0, now))
    aid = cur.lastrowid
    conn.commit()
    conn.close()
    return aid


def get_announcements(limit=20):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM announcements
        ORDER BY is_important DESC, created_at DESC, id DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


# ─────────────────────────────────────────────────────────────────────────────
#  DỰ BÁO AI & CẢNH BÁO SỚM (PREDICTIONS & ALERTS)
# ─────────────────────────────────────────────────────────────────────────────

def save_prediction_and_alert(student_id, course_name, features, result, created_at=None):
    conn = get_connection()
    cur = conn.cursor()
    now = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Kiểm tra xem bảng có còn cột cũ NOT NULL từ phiên bản trước không
    cur.execute("PRAGMA table_info(predictions)")
    cols = {row[1] for row in cur.fetchall()}

    if "sits_where" in cols:
        cur.execute("""
            INSERT INTO predictions (
                student_id, course_name, attendance_pct,
                sits_where, pays_attention, asks_doubts, takes_notes,
                teacher_interaction, revisits_class_content, midterm_score,
                cc_score, tx1_score, tx2_score, final_score, predicted_final_score,
                predicted_marks, score_10, gpa_4, letter_grade,
                fail_probability, risk_level, risk_factors, recommendations, created_at
            ) VALUES (?, ?, ?, 'Middle', 'Sometimes', 'No', 'Yes', 'Rarely', 'Sometimes', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            student_id,
            course_name,
            features["attendance_pct"],
            features.get("tx2_score"),
            features["cc_score"],
            features["tx1_score"],
            features["tx2_score"],
            features.get("final_score"),
            result.get("predicted_final_score"),
            result["predicted_marks"],
            result["score_10"],
            result["gpa_4"],
            result["letter_grade"],
            result["fail_probability"],
            result["risk_level"],
            json.dumps(result["risk_factors"], ensure_ascii=False),
            json.dumps(result["recommendations"], ensure_ascii=False),
            now,
        ))
    else:
        cur.execute("""
            INSERT INTO predictions (
                student_id, course_name, attendance_pct,
                cc_score, tx1_score, tx2_score, final_score, predicted_final_score,
                predicted_marks, score_10, gpa_4, letter_grade,
                fail_probability, risk_level, risk_factors, recommendations, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            student_id,
            course_name,
            features["attendance_pct"],
            features["cc_score"],
            features["tx1_score"],
            features["tx2_score"],
            features.get("final_score"),
            result.get("predicted_final_score"),
            result["predicted_marks"],
            result["score_10"],
            result["gpa_4"],
            result["letter_grade"],
            result["fail_probability"],
            result["risk_level"],
            json.dumps(result["risk_factors"], ensure_ascii=False),
            json.dumps(result["recommendations"], ensure_ascii=False),
            now,
        ))
    prediction_id = cur.lastrowid

    alert_id = None
    # Tìm xem đã có phiếu cảnh báo đang mở cho cùng (sinh viên, môn học) chưa để tránh trùng lặp
    cur.execute("""
        SELECT id FROM alerts
        WHERE student_id = ? AND course_name = ? AND status != 'Đã xử lý'
        ORDER BY id DESC LIMIT 1
    """, (student_id, course_name))
    existing_alert = cur.fetchone()

    if result["risk_level"] in ("Nguy cơ cao", "Cần theo dõi"):
        reason = "; ".join(result["risk_factors"][:3]) if result["risk_factors"] else "Điểm dự báo dưới ngưỡng an toàn"
        if existing_alert:
            alert_id = existing_alert["id"]
            cur.execute("""
                UPDATE alerts
                SET prediction_id = ?, risk_level = ?, fail_probability = ?,
                    predicted_marks = ?, reason = ?, updated_at = ?
                WHERE id = ?
            """, (
                prediction_id,
                result["risk_level"],
                result["fail_probability"],
                result["predicted_marks"],
                reason,
                now,
                alert_id,
            ))
        else:
            cur.execute("""
                INSERT INTO alerts (
                    student_id, prediction_id, course_name, risk_level,
                    fail_probability, predicted_marks, reason, status, advisor_note,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Mới', '', ?, ?)
            """, (
                student_id,
                prediction_id,
                course_name,
                result["risk_level"],
                result["fail_probability"],
                result["predicted_marks"],
                reason,
                now,
                now,
            ))
            alert_id = cur.lastrowid
    elif existing_alert:
        # Sinh viên đã cải thiện lên mức An toàn -> tự động đóng cảnh báo cũ
        cur.execute("""
            UPDATE alerts
            SET status = 'Đã xử lý', updated_at = ?
            WHERE student_id = ? AND course_name = ? AND status != 'Đã xử lý'
        """, (now, student_id, course_name))

    conn.commit()
    conn.close()
    return prediction_id, alert_id


def get_predictions(student_id=None, limit=100):
    conn = get_connection()
    cur = conn.cursor()
    if student_id:
        cur.execute("""
            SELECT p.*, s.full_name, s.department, s.class_name, s.academic_year
            FROM predictions p
            JOIN students s ON s.student_id = p.student_id
            WHERE p.student_id = ?
            ORDER BY p.created_at DESC, p.id DESC
            LIMIT ?
        """, (student_id.strip().upper(), limit))
    else:
        cur.execute("""
            SELECT p.*, s.full_name, s.department, s.class_name, s.academic_year
            FROM predictions p
            JOIN students s ON s.student_id = p.student_id
            ORDER BY p.created_at DESC, p.id DESC
            LIMIT ?
        """, (limit,))

    rows = []
    for r in cur.fetchall():
        d = dict(r)
        d["risk_factors"] = json.loads(d["risk_factors"]) if d["risk_factors"] else []
        d["recommendations"] = json.loads(d["recommendations"]) if d["recommendations"] else []
        rows.append(d)
    conn.close()
    return rows


def get_alerts(status=None, risk_level=None):
    conn = get_connection()
    cur = conn.cursor()
    query = """
        SELECT a.*, s.full_name, s.department, s.class_name, s.academic_year, s.email, s.advisor_name
        FROM alerts a
        JOIN students s ON s.student_id = a.student_id
        WHERE 1=1
    """
    params = []
    if status and status != "Tất cả":
        query += " AND a.status = ?"
        params.append(status)
    if risk_level and risk_level != "Tất cả":
        query += " AND a.risk_level = ?"
        params.append(risk_level)

    query += """
        ORDER BY
            CASE a.status WHEN 'Mới' THEN 1 WHEN 'Đang hỗ trợ' THEN 2 ELSE 3 END,
            CASE a.risk_level WHEN 'Nguy cơ cao' THEN 1 ELSE 2 END,
            a.created_at DESC
    """
    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def update_alert_status(alert_id, status, advisor_note=""):
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
        UPDATE alerts
        SET status = ?, advisor_note = ?, updated_at = ?
        WHERE id = ?
    """, (status, advisor_note, now, alert_id))
    updated = cur.rowcount > 0
    conn.commit()
    conn.close()
    return updated


def get_dashboard_summary():
    students = get_all_students()
    alerts = get_alerts()
    predictions = get_predictions(limit=200)
    courses = get_all_courses()

    total_students = len(students)
    high_risk = sum(1 for s in students if s.get("latest_risk_level") == "Nguy cơ cao")
    watch_risk = sum(1 for s in students if s.get("latest_risk_level") == "Cần theo dõi")
    safe_count = sum(1 for s in students if s.get("latest_risk_level") == "An toàn")
    open_alerts = sum(1 for a in alerts if a["status"] != "Đã xử lý")

    scored = [s["latest_score_10"] for s in students if s.get("latest_score_10") is not None]
    avg_score_10 = round(sum(scored) / len(scored), 2) if scored else 0.0

    attendances = [s["latest_attendance"] for s in students if s.get("latest_attendance") is not None]
    avg_attendance = round(sum(attendances) / len(attendances), 1) if attendances else 0.0

    course_stats = {}
    for p in predictions:
        c = p["course_name"]
        if c not in course_stats:
            course_stats[c] = {"course_name": c, "count": 0, "sum_score_10": 0.0, "high_risk_count": 0}
        course_stats[c]["count"] += 1
        course_stats[c]["sum_score_10"] += p["score_10"]
        if p["risk_level"] == "Nguy cơ cao":
            course_stats[c]["high_risk_count"] += 1

    by_course = [
        {
            "course_name": v["course_name"],
            "count": v["count"],
            "avg_score_10": round(v["sum_score_10"] / v["count"], 2),
            "high_risk_count": v["high_risk_count"],
        }
        for v in course_stats.values()
    ]

    return {
        "total_students": total_students,
        "total_courses": len(courses),
        "high_risk_count": high_risk,
        "watch_risk_count": watch_risk,
        "safe_count": safe_count,
        "open_alerts_count": open_alerts,
        "avg_score_10": avg_score_10,
        "avg_attendance": avg_attendance,
        "by_course": by_course,
        "risk_distribution": [
            {"level": "Nguy cơ cao", "count": high_risk},
            {"level": "Cần theo dõi", "count": watch_risk},
            {"level": "An toàn", "count": safe_count},
        ],
    }


# ─────────────────────────────────────────────────────────────────────────────
#  KHỞI TẠO DỮ LIỆU MẪU ĐẠI HỌC THỰC TẾ
# ─────────────────────────────────────────────────────────────────────────────

def seed_sample_data_if_empty(predict_fn):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM students")
    stu_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM courses")
    course_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM announcements")
    ann_count = cur.fetchone()[0]
    conn.close()

    # 1. Seed học phần & thời khóa biểu
    if course_count == 0:
        sample_courses = [
            ("IT3190", "Học máy", "HK1 2026-2027", 3, "TS. Trần Quang Hải", "B1-302",
             "Thứ 2", "Tiết 1–3 (07:00 - 09:30)", "2026-09-07", "2026-12-21", "2027-01-05", 15, "Công nghệ thông tin"),
            ("IT3011", "Cấu trúc dữ liệu & Giải thuật", "HK1 2026-2027", 3, "ThS. Lê Thị Hồng Nhung", "C2-204",
             "Thứ 3", "Tiết 4–6 (09:40 - 12:10)", "2026-09-08", "2026-12-22", "2027-01-07", 15, "Khoa học máy tính"),
            ("IT3090", "Cơ sở dữ liệu", "HK1 2026-2027", 3, "TS. Phạm Đức Mạnh", "B1-405",
             "Thứ 4", "Tiết 1–3 (07:00 - 09:30)", "2026-09-09", "2026-12-23", "2027-01-09", 15, "Kỹ thuật phần mềm"),
            ("IT3080", "Mạng máy tính", "HK1 2026-2027", 3, "ThS. Nguyễn Văn Dũng", "D3-101",
             "Thứ 5", "Tiết 7–9 (13:00 - 15:30)", "2026-09-10", "2026-12-24", "2027-01-11", 15, "Công nghệ thông tin"),
            ("IT4409", "Lập trình Web", "HK1 2026-2027", 3, "ThS. Hoàng Anh Tuấn", "Lab AI-401",
             "Thứ 6", "Tiết 4–6 (09:40 - 12:10)", "2026-09-11", "2026-12-25", "2027-01-13", 15, "Kỹ thuật phần mềm"),
            ("MI2020", "Xác suất thống kê", "HK1 2026-2027", 3, "PGS.TS. Đỗ Thu Hương", "C1-108",
             "Thứ 7", "Tiết 1–3 (07:00 - 09:30)", "2026-09-12", "2026-12-26", "2027-01-15", 15, "Khoa học dữ liệu"),
        ]
        for c in sample_courses:
            upsert_course(*c)

    # 2. Seed thông báo học vụ
    if ann_count == 0:
        create_announcement(
            "Lịch thi cuối kỳ HK1 năm học 2026–2027 chính thức",
            "Phòng Đào tạo công bố lịch thi kết thúc học phần HK1 2026–2027 bắt đầu từ ngày 05/01/2027 đến 16/01/2027. Sinh viên kiểm tra phòng thi và điều kiện dự thi (chuyên cần ≥ 65%) trên Cổng Sinh viên.",
            category="Lịch thi",
            author="Phòng Đào tạo",
            is_important=True,
        )
        create_announcement(
            "Cảnh báo học vụ đợt 1 & Lịch phụ đạo miễn phí",
            "Hệ thống EduPortal AI đã tổng hợp danh sách sinh viên có nguy cơ rớt môn sau tuần học thứ 10. Sinh viên thuộc nhóm Nguy cơ cao cần liên hệ cố vấn học tập và tham gia lớp phụ đạo vào chiều Thứ 6 hàng tuần tại phòng B1-201.",
            category="Cảnh báo học vụ",
            author="Ban Cố vấn Học tập",
            is_important=True,
        )
        create_announcement(
            "Mở cổng đăng ký học phần HK2 năm học 2026–2027",
            "Cổng đăng ký tín chỉ HK2 sẽ mở từ 08:00 ngày 20/12/2026. Sinh viên cần hoàn thành khảo sát đánh giá giảng dạy trước khi đăng ký.",
            category="Đăng ký tín chỉ",
            author="Phòng Đào tạo",
            is_important=False,
        )

    # 3. Seed sinh viên + dự báo AI mẫu nếu chưa có
    if stu_count == 0:
        sample_records = [
            ("22CNTT001", "Nguyễn Minh Khang", "Công nghệ thông tin", "CNTT-K22A", "Năm 3", "Học máy", 54, 5.0, 4.0, 3.5, None),
            ("22CNTT002", "Trần Thị Ngọc Anh", "Công nghệ thông tin", "CNTT-K22A", "Năm 3", "Học máy", 92, 9.5, 9.0, 8.5, 8.8),
            ("22CNTT003", "Lê Hoàng Nam", "Khoa học máy tính", "KHMT-K22B", "Năm 3", "Cấu trúc dữ liệu & Giải thuật", 62, 5.5, 4.5, 4.0, None),
            ("22CNTT004", "Phạm Thu Hà", "Trí tuệ nhân tạo", "AI-K22A", "Năm 3", "Học máy", 86, 8.5, 8.0, 7.8, 8.2),
            ("22CNTT005", "Hoàng Đức Anh", "Kỹ thuật phần mềm", "KTPM-K23A", "Năm 2", "Cơ sở dữ liệu", 68, 6.5, 5.5, 5.0, None),
            ("22CNTT006", "Vũ Thị Mai Linh", "Khoa học dữ liệu", "KHDL-K22A", "Năm 3", "Xác suất thống kê", 58, 5.5, 4.5, 3.8, None),
            ("22CNTT007", "Đặng Quốc Bảo", "Công nghệ thông tin", "CNTT-K23B", "Năm 2", "Mạng máy tính", 76, 7.5, 6.5, 6.2, 6.5),
            ("22CNTT008", "Bùi Thảo Vy", "Kỹ thuật phần mềm", "KTPM-K23A", "Năm 2", "Lập trình Web", 95, 9.5, 9.0, 9.0, 9.5),
            ("22CNTT009", "Ngô Gia Huy", "Điện tử - Viễn thông", "DTVT-K22A", "Năm 3", "Mạng máy tính", 48, 4.0, 3.5, 3.0, None),
            ("22CNTT010", "Đỗ Khánh Linh", "Trí tuệ nhân tạo", "AI-K22A", "Năm 3", "Cấu trúc dữ liệu & Giải thuật", 82, 8.0, 7.5, 7.2, 7.5),
            ("22CNTT011", "Phan Văn Tùng", "Khoa học máy tính", "KHMT-K23A", "Năm 2", "Cơ sở dữ liệu", 71, 7.0, 6.0, 5.2, None),
            ("22CNTT012", "Lý Ngọc Trâm", "Khoa học dữ liệu", "KHDL-K22A", "Năm 3", "Xác suất thống kê", 89, 9.0, 8.5, 8.0, 8.4),
        ]

        base_time = datetime.now() - timedelta(days=5)
        for idx, rec in enumerate(sample_records):
            sid, name, dept, cls, year, course, att, cc, tx1, tx2, fin = rec
            upsert_student(sid, name, dept, cls, year)
            features = {
                "attendance_pct": att,
                "cc_score": cc,
                "tx1_score": tx1,
                "tx2_score": tx2,
                "final_score": fin,
            }
            result = predict_fn(**features)
            ts = (base_time + timedelta(hours=idx * 9)).strftime("%Y-%m-%d %H:%M:%S")
            save_prediction_and_alert(sid, course, features, result, created_at=ts)

    # 4. Seed đăng ký học phần & bảng điểm thành phần nếu chưa có
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM enrollments")
    enr_count = cur.fetchone()[0]
    conn.close()

    if enr_count == 0:
        sample_enrollments = [
            # Học máy (IT3190) — một số đã có điểm cuối kỳ, một số đang chờ thi cuối kỳ
            ("22CNTT001", "IT3190", 8,  5.0, 4.0, 3.5, None),
            ("22CNTT002", "IT3190", 14, 9.5, 9.0, 8.5, 8.8),
            ("22CNTT004", "IT3190", 13, 8.5, 8.0, 7.8, 8.2),
            ("22CNTT006", "IT3190", 9,  6.0, 5.0, 4.2, None),
            ("22CNTT010", "IT3190", 13, 8.0, 7.5, 7.2, None),
            # Cấu trúc dữ liệu & Giải thuật (IT3011)
            ("22CNTT001", "IT3011", 10, 6.5, 5.5, 4.5, None),
            ("22CNTT002", "IT3011", 15, 10.0, 9.0, 8.5, 9.0),
            ("22CNTT003", "IT3011", 9,  5.5, 4.5, 4.0, None),
            ("22CNTT010", "IT3011", 12, 8.0, 7.5, 7.2, 7.5),
            # Cơ sở dữ liệu (IT3090)
            ("22CNTT001", "IT3090", 11, 7.0, 6.0, 5.5, 5.8),
            ("22CNTT005", "IT3090", 10, 6.5, 5.5, 5.0, None),
            ("22CNTT008", "IT3090", 14, 9.0, 8.5, 8.8, 9.2),
            ("22CNTT011", "IT3090", 11, 7.0, 6.0, 5.2, None),
            # Mạng máy tính (IT3080)
            ("22CNTT007", "IT3080", 12, 7.5, 6.5, 6.2, 6.5),
            ("22CNTT009", "IT3080", 7,  4.0, 3.5, 3.0, None),
            ("22CNTT003", "IT3080", 10, 6.0, 5.5, 4.8, 4.5),
            # Lập trình Web (IT4409)
            ("22CNTT002", "IT4409", 14, 9.0, 9.5, 9.0, 9.2),
            ("22CNTT005", "IT4409", 12, 8.0, 7.5, 7.0, 7.4),
            ("22CNTT008", "IT4409", 15, 9.5, 9.0, 9.0, 9.5),
            # Xác suất thống kê (MI2020)
            ("22CNTT006", "MI2020", 9,  5.5, 4.5, 3.8, None),
            ("22CNTT012", "MI2020", 14, 9.0, 8.5, 8.0, 8.4),
            ("22CNTT004", "MI2020", 13, 8.5, 8.0, 7.5, 8.0),
        ]
        for enr in sample_enrollments:
            upsert_enrollment(*enr)
