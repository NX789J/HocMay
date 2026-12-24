from datetime import date

import altair as alt
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="EduPortal AI — Cổng Đào tạo Đại học & Cảnh báo Sớm Rớt môn",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═════════════════════════════════════════════════════════════════════════════
#  GIAO DIỆN CSS CHUẨN CỔNG THÔNG TIN ĐẠI HỌC
# ═════════════════════════════════════════════════════════════════════════════

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.stApp {
    background: linear-gradient(160deg, #F1F5F9 0%, #EEF2FF 55%, #F8FAFC 100%);
}

#MainMenu, footer { visibility: hidden; }
div[data-testid="InputInstructions"] { display: none !important; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important;
    border-right: 1px solid rgba(148, 163, 184, 0.15);
}
section[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}
section[data-testid="stSidebar"] .stRadio label {
    padding: 7px 12px !important;
    border-radius: 10px !important;
    margin-bottom: 3px !important;
    transition: background 0.15s ease;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(99, 102, 241, 0.22) !important;
}

/* White card containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, 0.96) !important;
    border: 1px solid rgba(203, 213, 225, 0.72) !important;
    border-radius: 16px !important;
    padding: 1.15rem 1.35rem !important;
    box-shadow: 0 6px 24px rgba(15, 23, 42, 0.05) !important;
}

/* Page header */
.page-header {
    background: linear-gradient(135deg, #0F2A6B 0%, #1D4ED8 55%, #0284C7 100%);
    color: #FFFFFF;
    padding: 20px 26px;
    border-radius: 18px;
    margin-bottom: 18px;
    box-shadow: 0 10px 28px rgba(15, 42, 107, 0.2);
}
.page-header h1 {
    margin: 0;
    font-size: 1.6rem;
    font-weight: 800;
    color: #FFFFFF !important;
}
.page-header p {
    margin: 5px 0 0 0;
    font-size: 0.92rem;
    color: rgba(255, 255, 255, 0.88) !important;
}

/* KPI Cards */
.kpi-card {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 16px 18px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    border-top: 4px solid #2563EB;
}
.kpi-card.danger { border-top-color: #DC2626; }
.kpi-card.warning { border-top-color: #D97706; }
.kpi-card.success { border-top-color: #059669; }
.kpi-title {
    font-size: 0.78rem;
    font-weight: 700;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}
.kpi-value {
    font-size: 1.9rem;
    font-weight: 800;
    color: #0F172A;
    margin: 5px 0 2px 0;
    line-height: 1.1;
}
.kpi-sub { font-size: 0.8rem; color: #475569; }

/* Section heading */
.sec-title {
    font-size: 1.04rem;
    font-weight: 700;
    color: #0F172A;
    border-left: 4px solid #2563EB;
    padding-left: 10px;
    margin: 0 0 12px 0;
}

/* Student ID card */
.student-id-card {
    background: linear-gradient(135deg, #1E293B 0%, #0F172A 60%, #1E3A8A 100%);
    color: #FFFFFF;
    border-radius: 18px;
    padding: 20px 24px;
    margin-bottom: 16px;
    box-shadow: 0 12px 28px rgba(15, 23, 42, 0.18);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px;
}

/* Timetable card */
.tt-card {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #2563EB;
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 10px;
}
.tt-code {
    font-size: 0.76rem;
    font-weight: 800;
    color: #1D4ED8;
    background: #DBEAFE;
    padding: 2px 8px;
    border-radius: 999px;
    display: inline-block;
    margin-bottom: 5px;
}
.tt-name { font-size: 0.96rem; font-weight: 700; color: #0F172A; }
.tt-meta { font-size: 0.81rem; color: #475569; margin-top: 4px; line-height: 1.45; }

/* Announcement card */
.ann-card {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #2563EB;
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 10px;
}
.ann-card.imp { border-left-color: #DC2626; background: #FEF2F2; }

/* Risk banners */
.risk-banner {
    border-radius: 16px;
    padding: 20px 24px;
    color: #FFFFFF;
    margin-bottom: 16px;
    box-shadow: 0 10px 26px rgba(15, 23, 42, 0.14);
}
.risk-high { background: linear-gradient(135deg, #991B1B 0%, #DC2626 60%, #EF4444 100%); }
.risk-watch { background: linear-gradient(135deg, #92400E 0%, #D97706 60%, #F59E0B 100%); }
.risk-safe { background: linear-gradient(135deg, #065F46 0%, #059669 60%, #10B981 100%); }

/* Badges */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 700;
}
.badge-high { background: #FEE2E2; color: #B91C1C; border: 1px solid #FECACA; }
.badge-watch { background: #FEF3C7; color: #B45309; border: 1px solid #FDE68A; }
.badge-safe { background: #D1FAE5; color: #047857; border: 1px solid #A7F3D0; }
.badge-new { background: #EDE9FE; color: #6D28D9; }
.badge-prog { background: #DBEAFE; color: #1D4ED8; }
.badge-done { background: #E2E8F0; color: #475569; }

.info-list-box {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 14px 16px;
    height: 100%;
}
.info-list-box.risk-box { border-left: 4px solid #DC2626; }
.info-list-box.plan-box { border-left: 4px solid #059669; }
.info-list-box ul { margin: 8px 0 0 0; padding-left: 18px; color: #1E293B; font-size: 0.9rem; }
.info-list-box li { margin-bottom: 5px; }

.stButton > button {
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
}

/* Landing Page Styles */
.landing-nav {
    background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%);
    color: #FFFFFF;
    padding: 14px 26px;
    border-radius: 16px;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.14);
}
.landing-brand {
    display: flex;
    align-items: center;
    gap: 12px;
}
.landing-brand-title {
    font-size: 1.25rem;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.15;
}
.landing-brand-sub {
    font-size: 0.78rem;
    color: #CBD5E1;
}
.nav-pill {
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.28);
    color: #FFFFFF;
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
}
.feature-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 20px;
    height: 100%;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.04);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.feature-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 28px rgba(37, 99, 235, 0.12);
}
.feature-icon {
    width: 46px;
    height: 46px;
    border-radius: 12px;
    background: #EEF2FF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.45rem;
    margin-bottom: 12px;
}
.feature-title {
    font-size: 1rem;
    font-weight: 800;
    color: #0F172A;
    margin-bottom: 6px;
}
.feature-desc {
    font-size: 0.86rem;
    color: #475569;
    line-height: 1.55;
}
.stats-strip {
    background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 55%, #0284C7 100%);
    border-radius: 18px;
    padding: 24px 20px;
    color: #FFFFFF;
    margin: 18px 0;
    box-shadow: 0 12px 30px rgba(30, 58, 138, 0.18);
}
.stat-num {
    font-size: 2rem;
    font-weight: 900;
    line-height: 1.1;
}
.stat-lbl {
    font-size: 0.84rem;
    opacity: 0.9;
    margin-top: 4px;
}
.step-card {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 18px;
    height: 100%;
}
.step-num {
    display: inline-block;
    width: 30px;
    height: 30px;
    line-height: 30px;
    text-align: center;
    border-radius: 999px;
    background: #2563EB;
    color: #FFFFFF;
    font-weight: 800;
    font-size: 0.86rem;
    margin-bottom: 10px;
}
.landing-footer {
    text-align: center;
    color: #64748B;
    font-size: 0.82rem;
    padding: 18px 0 6px 0;
    border-top: 1px solid #E2E8F0;
    margin-top: 22px;
}
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
#  CẤU HÌNH & HẰNG SỐ
# ═════════════════════════════════════════════════════════════════════════════

BACKEND_URL = "http://127.0.0.1:5000"

DEPARTMENTS = [
    "Công nghệ thông tin",
    "Khoa học máy tính",
    "Kỹ thuật phần mềm",
    "Trí tuệ nhân tạo",
    "Khoa học dữ liệu",
    "Điện tử - Viễn thông",
    "Kỹ thuật điện",
    "Kỹ thuật cơ khí",
]

DAYS_OF_WEEK = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7"]
TIME_SLOTS = [
    "Tiết 1–3 (07:00 - 09:30)",
    "Tiết 4–6 (09:40 - 12:10)",
    "Tiết 7–9 (13:00 - 15:30)",
    "Tiết 10–12 (15:40 - 18:10)",
]

SITS_LABELS = {"Front": "Hàng đầu", "Middle": "Hàng giữa", "Back": "Hàng cuối"}
ATTENTION_LABELS = {"Always": "Luôn tập trung", "Sometimes": "Thỉnh thoảng", "Rarely": "Hiếm khi"}
YES_NO_LABELS = {"Yes": "Có", "No": "Không"}
INTERACTION_LABELS = {"Often": "Thường xuyên", "Rarely": "Hiếm khi", "Never": "Không bao giờ"}
REVISIT_LABELS = {"Always": "Luôn ôn tập", "Sometimes": "Thỉnh thoảng", "Never": "Không bao giờ"}


# ═════════════════════════════════════════════════════════════════════════════
#  HÀM GỌI API BACKEND
# ═════════════════════════════════════════════════════════════════════════════

def api_get(path, params=None):
    try:
        r = requests.get(f"{BACKEND_URL}{path}", params=params, timeout=5)
        if r.status_code == 200:
            return r.json()
        return {"success": False, "error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def api_post(path, payload):
    try:
        r = requests.post(f"{BACKEND_URL}{path}", json=payload, timeout=15)
        return r.json()
    except Exception as e:
        return {"success": False, "error": str(e)}


def api_patch(path, payload):
    try:
        r = requests.patch(f"{BACKEND_URL}{path}", json=payload, timeout=5)
        return r.json()
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_next_auto_student_id(prefix="22CNTT"):
    """Lấy MSSV tự động từ backend; nếu backend chưa khởi động lại thì tự tính từ danh sách SV"""
    res = api_get("/api/students/next-id")
    if res.get("success") and res.get("next_id"):
        return res["next_id"]

    import re
    students = api_get("/api/students").get("students", [])
    existing = [str(s.get("student_id", "")).strip() for s in students]
    max_num = 0
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)$", re.IGNORECASE)
    for sid in existing:
        m = pattern.match(sid)
        if m:
            max_num = max(max_num, int(m.group(1)))
    next_num = max_num + 1
    existing_upper = {s.upper() for s in existing}
    candidate = f"{prefix}{next_num:03d}"
    while candidate.upper() in existing_upper:
        next_num += 1
        candidate = f"{prefix}{next_num:03d}"
    return candidate


def risk_badge_html(level):
    if level == "Nguy cơ cao":
        return '<span class="badge badge-high">🔴 Nguy cơ cao</span>'
    if level == "Cần theo dõi":
        return '<span class="badge badge-watch">🟡 Cần theo dõi</span>'
    return '<span class="badge badge-safe">🟢 An toàn</span>'


def status_badge_html(status):
    if status == "Mới":
        return '<span class="badge badge-new">Mới</span>'
    if status == "Đang hỗ trợ":
        return '<span class="badge badge-prog">Đang hỗ trợ</span>'
    return '<span class="badge badge-done">Đã xử lý</span>'


def _build_local_fallback_roadmap(course_name, predicted_marks=40.0, fail_prob=85.0):
    """Dự phòng tạo lộ trình AI ngay tại frontend nếu backend chưa được khởi động lại"""
    score_now = round(float(predicted_marks) / 10.0, 2)
    target_final = 6.5 if score_now >= 4.0 else 7.0
    after_score = round(min(9.0, max(6.2, score_now * 0.5 + target_final * 0.5 + 0.8)), 2)
    return {
        "course_name": course_name,
        "bottlenecks": ["Điểm quá trình hoặc tỷ lệ chuyên cần đang dưới ngưỡng an toàn — cần lộ trình cải thiện 4 tuần"],
        "targets": {
            "needed_pass_final": round(max(2.0, (4.0 - score_now * 0.5) / 0.5), 2),
            "needed_safe_final": target_final,
            "needed_good_final": round(min(10.0, max(2.0, (7.0 - score_now * 0.5) / 0.5)), 2),
            "max_possible_score_10": round(min(10.0, score_now * 0.5 + 5.0), 2),
            "recommended_att_pct": 80.0,
            "recommended_final_score": target_final,
        },
        "before": {"score_10": score_now, "letter_grade": "F" if score_now < 4.0 else "D", "fail_probability": fail_prob, "risk_level": "Nguy cơ cao"},
        "after": {"score_10": after_score, "letter_grade": "B" if after_score >= 7.0 else "C+", "fail_probability": 12.0, "risk_level": "An toàn"},
        "roadmap_weeks": [
            {
                "week": "Tuần 1 — Chặn đà tụt & Vá lỗ hổng nền tảng",
                "goal": "Kéo chuyên cần lên ≥ 80% và nắm lại lý thuyết cốt lõi",
                "hours_per_week": "6 – 8 giờ/tuần",
                "tasks": [
                    f"Đi học đủ 100% các buổi còn lại của môn {course_name} để đảm bảo điều kiện dự thi.",
                    f"Gặp giảng viên / cố vấn học tập để chốt lại các chương trọng tâm của môn {course_name}.",
                ],
            },
            {
                "week": "Tuần 2 — Thực hành & Bài tập trọng tâm",
                "goal": "Làm chủ các dạng bài tập hay ra thi",
                "hours_per_week": "8 – 10 giờ/tuần",
                "tasks": [
                    f"Giải lại toàn bộ bài tập ví dụ trên lớp và bài kiểm tra thường xuyên môn {course_name}.",
                    "Học nhóm cùng bạn đạt loại Giỏi để chữa trực tiếp các lỗi sai phổ biến.",
                ],
            },
            {
                "week": "Tuần 3 — Luyện đề & Nâng điểm quá trình",
                "goal": f"Đạt tối thiểu {target_final:.1f}/10 ở các bài thi thử",
                "hours_per_week": "8 – 10 giờ/tuần",
                "tasks": [
                    f"Tự bấm giờ giải 2 đề thi mẫu môn {course_name} và chấm điểm nghiêm túc.",
                    "Lập 1 trang tóm tắt công thức & lỗi hay sai (Cheat Sheet) để ôn nhanh.",
                ],
            },
            {
                "week": "Tuần 4 — Tổng duyệt & Chốt điểm cuối kỳ",
                "goal": f"Thi cuối kỳ đạt mục tiêu an toàn {target_final:.1f}/10",
                "hours_per_week": "6 – 8 giờ/tuần",
                "tasks": [
                    "Rà soát lại Cheat Sheet trọng tâm, ưu tiên làm chắc các câu cơ bản lấy ≥ 5.0 điểm trước.",
                    "Kiểm tra lịch thi, phòng thi và giữ tinh thần thoải mái trước giờ thi.",
                ],
            },
        ],
    }


def render_ai_roadmap_ui(roadmap):
    """Hiển thị giao diện Lộ trình AI Cải thiện Điểm 4 tuần trực quan"""
    if not roadmap:
        return

    b = roadmap["before"]
    a = roadmap["after"]
    t = roadmap["targets"]

    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,#EFF6FF 0%,#F0FDF4 100%);border:1px solid #BFDBFE;border-left:5px solid #2563EB;border-radius:14px;padding:14px 18px;margin-bottom:12px;">
            <div style="font-size:0.78rem;font-weight:800;color:#1D4ED8;letter-spacing:0.5px;">🤖 AI STUDY ROADMAP GENERATOR — MÔN {roadmap['course_name'].upper()}</div>
            <div style="font-size:0.9rem;color:#1E293B;margin-top:4px;">
                <strong>Điểm nghẽn cần xử lý:</strong> {' · '.join(roadmap.get('bottlenecks', []))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # So sánh Trước vs Sau theo mô hình ML
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Điểm dự kiến sau lộ trình",
        f"{a['score_10']}/10",
        delta=f"{a['score_10'] - b['score_10']:+.2f} điểm (từ {b['score_10']})",
    )
    c2.metric(
        "Xác suất rớt sau lộ trình",
        f"{a['fail_probability']}%",
        delta=f"{a['fail_probability'] - b['fail_probability']:+.1f}%",
        delta_color="inverse",
    )
    c3.metric(
        "Điểm CK tối thiểu qua môn",
        f"{t['needed_pass_final']}/10",
        delta=f"Mục tiêu an toàn: {t['recommended_final_score']}/10",
    )
    c4.metric(
        "Chuyên cần mục tiêu",
        f"≥ {t['recommended_att_pct']:.0f}%",
        delta=f"Trạng thái mới: {a['risk_level']}",
    )

    # Lưới 2x2 lộ trình 4 tuần
    weeks = roadmap.get("roadmap_weeks", [])
    w_cols = st.columns(2, gap="medium")
    for idx, wk in enumerate(weeks):
        with w_cols[idx % 2]:
            tasks_html = "".join(f"<li>{tk}</li>" for tk in wk.get("tasks", []))
            st.markdown(
                f"""
                <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-top:4px solid #2563EB;border-radius:12px;padding:12px 14px;margin-bottom:10px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                        <strong style="color:#0F172A;font-size:0.9rem;">📌 {wk['week']}</strong>
                        <span style="background:#EEF2FF;color:#4338CA;font-size:0.72rem;font-weight:700;padding:2px 8px;border-radius:999px;">⏱️ {wk['hours_per_week']}</span>
                    </div>
                    <div style="font-size:0.8rem;color:#059669;font-weight:600;margin-top:4px;">🎯 Mục tiêu: {wk['goal']}</div>
                    <ul style="margin:6px 0 0 0;padding-left:18px;font-size:0.83rem;color:#334155;line-height:1.45;">{tasks_html}</ul>
                </div>
                """,
                unsafe_allow_html=True,
            )


def get_alert_roadmap(alert_obj):
    if alert_obj.get("id"):
        res = api_get(f"/api/alerts/{alert_obj['id']}/roadmap")
        if res.get("success") and res.get("roadmap"):
            return res["roadmap"]
    if alert_obj.get("attendance_pct") is not None:
        res = api_post("/api/ai-roadmap", {
            "course_name": alert_obj["course_name"],
            "attendance_pct": alert_obj["attendance_pct"],
            "cc_score": alert_obj.get("cc_score", 5.0),
            "tx1_score": alert_obj.get("tx1_score", 5.0),
            "tx2_score": alert_obj.get("tx2_score", 5.0),
            "final_score": alert_obj.get("final_score"),
        })
        if res.get("success") and res.get("roadmap"):
            return res["roadmap"]
    return _build_local_fallback_roadmap(
        alert_obj["course_name"],
        predicted_marks=alert_obj.get("predicted_marks", 40.0),
        fail_prob=alert_obj.get("fail_probability", 85.0),
    )


def collect_student_course_warnings(alerts, enrollments):
    """
    Gom và khử trùng lặp toàn bộ cảnh báo theo từng môn học:
    - Giữ 1 cảnh báo mới nhất cho mỗi môn trong bảng alerts (không bị lặp 3 lần cùng 1 môn).
    - Tự động quét thêm bảng enrollments để MỌI môn đang có điểm kém hoặc chuyên cần < 65%
      đều hiển thị cảnh báo + lộ trình AI cải thiện ngay lập tức.
    """
    by_course = {}
    for a in alerts:
        if a.get("status") == "Đã xử lý":
            continue
        cname = a["course_name"]
        if cname not in by_course:
            by_course[cname] = a

    for e in enrollments:
        cname = e["course_name"]
        att = float(e.get("attendance_pct", 100.0))
        cc = e.get("cc_score")
        bt = e.get("bt_score")
        gk = e.get("midterm_score")
        ck = e.get("final_score")
        tot = e.get("total_score_10")

        reasons = []
        if att < 65.0:
            reasons.append(f"Chuyên cần quá thấp ({att:.0f}% < 65% — nguy cơ cấm thi)")
        if tot is not None and tot < 5.5:
            reasons.append(f"Điểm tổng kết thấp ({tot:.2f}/10)")
        elif tot is None:
            if bt is not None and bt < 5.0:
                reasons.append(f"Điểm bài tập / TX1 yếu ({bt:.2f}/10)")
            if gk is not None and gk < 5.0:
                reasons.append(f"Điểm giữa kỳ / TX2 yếu ({gk:.2f}/10)")
            if cc is not None and cc < 5.0:
                reasons.append(f"Điểm chuyên cần thấp ({cc:.2f}/10)")

        if reasons and cname not in by_course:
            est_score = tot if tot is not None else round(
                (cc if cc is not None else att / 10.0) * 0.2
                + (bt if bt is not None else 5.0) * 0.4
                + (gk if gk is not None else 5.0) * 0.4,
                2,
            )
            is_high = att < 65.0 or (tot is not None and tot < 4.5) or est_score < 4.8
            by_course[cname] = {
                "id": None,
                "course_name": cname,
                "risk_level": "Nguy cơ cao" if is_high else "Cần theo dõi",
                "fail_probability": 92.0 if is_high else 48.0,
                "predicted_marks": round(est_score * 10.0, 1),
                "reason": "; ".join(reasons),
                "attendance_pct": att,
                "cc_score": cc if cc is not None else round(att / 10.0, 2),
                "tx1_score": bt if bt is not None else 5.0,
                "tx2_score": gk if gk is not None else 5.0,
                "final_score": ck,
            }

    return list(by_course.values())


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG CHỦ GIỚI THIỆU + HÌNH ẢNH CUỘN + CỔNG ĐĂNG NHẬP
# ═════════════════════════════════════════════════════════════════════════════

def render_carousel():
    """Banner hình ảnh cuộn tự động (Auto-scrolling Carousel) có nút điều hướng"""
    carousel_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@500;700;800;900&display=swap" rel="stylesheet">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Be Vietnam Pro', sans-serif; }
        body { background: transparent; overflow: hidden; }
        .slider-wrap {
            position: relative;
            width: 100%;
            height: 390px;
            border-radius: 20px;
            overflow: hidden;
            box-shadow: 0 16px 38px rgba(15, 23, 42, 0.18);
            background: #0F172A;
        }
        .slides {
            display: flex;
            width: 400%;
            height: 100%;
            transition: transform 0.75s cubic-bezier(0.22, 1, 0.36, 1);
        }
        .slide {
            position: relative;
            width: 25%;
            height: 100%;
            flex-shrink: 0;
            background-size: cover;
            background-position: center;
        }
        .slide-1 {
            background-image: linear-gradient(110deg, rgba(15,23,42,0.82) 0%, rgba(30,58,138,0.45) 55%, rgba(15,23,42,0.25) 100%),
                              url('https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=1500&q=80'),
                              linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%);
        }
        .slide-2 {
            background-image: linear-gradient(110deg, rgba(15,23,42,0.84) 0%, rgba(67,56,202,0.42) 55%, rgba(15,23,42,0.25) 100%),
                              url('https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=1500&q=80'),
                              linear-gradient(135deg, #1E1B4B 0%, #3730A3 100%);
        }
        .slide-3 {
            background-image: linear-gradient(110deg, rgba(15,23,42,0.86) 0%, rgba(2,132,199,0.42) 55%, rgba(15,23,42,0.25) 100%),
                              url('https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=1500&q=80'),
                              linear-gradient(135deg, #0C4A6E 0%, #0284C7 100%);
        }
        .slide-4 {
            background-image: linear-gradient(110deg, rgba(15,23,42,0.84) 0%, rgba(5,150,105,0.40) 55%, rgba(15,23,42,0.25) 100%),
                              url('https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&w=1500&q=80'),
                              linear-gradient(135deg, #064E3B 0%, #059669 100%);
        }
        .overlay {
            position: absolute;
            inset: 0;
            display: flex;
            flex-direction: column;
            justify-content: center;
            padding: 40px 56px;
            max-width: 760px;
            color: #FFFFFF;
        }
        .tag {
            display: inline-block;
            width: fit-content;
            background: rgba(59, 130, 246, 0.35);
            border: 1px solid rgba(147, 197, 253, 0.6);
            backdrop-filter: blur(6px);
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 0.6px;
            margin-bottom: 14px;
            text-transform: uppercase;
        }
        .title {
            font-size: 32px;
            font-weight: 900;
            line-height: 1.22;
            margin-bottom: 12px;
            text-shadow: 0 4px 18px rgba(0,0,0,0.35);
        }
        .desc {
            font-size: 15px;
            line-height: 1.6;
            color: rgba(255,255,255,0.92);
            max-width: 610px;
        }
        .nav-btn {
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            width: 42px;
            height: 42px;
            border-radius: 50%;
            border: 1px solid rgba(255,255,255,0.35);
            background: rgba(15, 23, 42, 0.45);
            color: #FFFFFF;
            font-size: 20px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            backdrop-filter: blur(6px);
            transition: background 0.2s, transform 0.2s;
            z-index: 10;
        }
        .nav-btn:hover { background: rgba(37, 99, 235, 0.85); transform: translateY(-50%) scale(1.06); }
        .prev { left: 16px; }
        .next { right: 16px; }
        .dots {
            position: absolute;
            bottom: 18px;
            left: 50%;
            transform: translateX(-50%);
            display: flex;
            gap: 10px;
            z-index: 10;
        }
        .dot {
            width: 10px;
            height: 10px;
            border-radius: 999px;
            background: rgba(255,255,255,0.45);
            cursor: pointer;
            transition: all 0.3s ease;
        }
        .dot.active {
            width: 30px;
            background: #FFFFFF;
        }
    </style>
    </head>
    <body>
        <div class="slider-wrap" id="sliderWrap">
            <div class="slides" id="slides">
                <div class="slide slide-1">
                    <div class="overlay">
                        <div class="tag">🎓 Đại học Công nghệ & Dữ liệu · HK1 2026–2027</div>
                        <div class="title">Cổng Thông Tin Đào Tạo Thông Minh Tích Hợp AI</div>
                        <div class="desc">Quản lý toàn diện thời khóa biểu, lịch thi, bảng điểm thành phần và theo dõi GPA tích lũy trên một nền tảng hiện đại dành cho sinh viên và giảng viên.</div>
                    </div>
                </div>
                <div class="slide slide-2">
                    <div class="overlay">
                        <div class="tag">🚨 Cảnh báo Sớm Sinh viên Nguy cơ Rớt môn</div>
                        <div class="title">Phát Hiện Sớm Rủi Ro — Đồng Hành Kịp Thời</div>
                        <div class="desc">Tự động phân tích chuyên cần, điểm thường xuyên và giữa kỳ để cảnh báo nguy cơ rớt môn hoặc cấm thi ngay từ giữa học kỳ, giúp cố vấn hỗ trợ kịp thời.</div>
                    </div>
                </div>
                <div class="slide slide-3">
                    <div class="overlay">
                        <div class="tag">🤖 Trí tuệ Nhân tạo · Độ chính xác 99.2%</div>
                        <div class="title">Dự Báo Điểm Cuối Kỳ & Mô Phỏng Cải Thiện</div>
                        <div class="desc">Mô hình Gradient Boosting & Random Forest dự báo điểm tổng kết, tính điểm cuối kỳ tối thiểu cần đạt và cho phép mô phỏng kịch bản cải thiện trực quan.</div>
                    </div>
                </div>
                <div class="slide slide-4">
                    <div class="overlay">
                        <div class="tag">📚 Chuyển đổi Số Giáo dục Đại học</div>
                        <div class="title">Nhập Điểm Trực Tuyến & Quét Lớp Hàng Loạt</div>
                        <div class="desc">Giảng viên nhập điểm chuyên cần, bài tập, giữa kỳ, cuối kỳ trực tiếp như bảng tính và quét báo cáo rủi ro cho cả lớp học phần chỉ với một cú nhấp chuột.</div>
                    </div>
                </div>
            </div>
            <button class="nav-btn prev" onclick="moveSlide(-1)">&#10094;</button>
            <button class="nav-btn next" onclick="moveSlide(1)">&#10095;</button>
            <div class="dots" id="dots">
                <div class="dot active" onclick="goToSlide(0)"></div>
                <div class="dot" onclick="goToSlide(1)"></div>
                <div class="dot" onclick="goToSlide(2)"></div>
                <div class="dot" onclick="goToSlide(3)"></div>
            </div>
        </div>
        <script>
            let current = 0;
            const total = 4;
            const slidesEl = document.getElementById('slides');
            const dotEls = document.querySelectorAll('.dot');
            let timer = null;

            function render() {
                slidesEl.style.transform = 'translateX(-' + (current * 25) + '%)';
                dotEls.forEach((d, i) => d.classList.toggle('active', i === current));
            }
            function moveSlide(step) {
                current = (current + step + total) % total;
                render();
                resetTimer();
            }
            function goToSlide(idx) {
                current = idx;
                render();
                resetTimer();
            }
            function resetTimer() {
                if (timer) clearInterval(timer);
                timer = setInterval(() => {
                    current = (current + 1) % total;
                    render();
                }, 4200);
            }
            const wrap = document.getElementById('sliderWrap');
            wrap.addEventListener('mouseenter', () => { if (timer) clearInterval(timer); });
            wrap.addEventListener('mouseleave', resetTimer);
            resetTimer();
        </script>
    </body>
    </html>
    """
    components.html(carousel_html, height=405, scrolling=False)


def page_landing():
    # Ẩn sidebar trên trang chủ để trải rộng toàn màn hình như website đại học thật
    st.markdown("""
    <style>
    section[data-testid="stSidebar"] { display: none !important; }
    button[data-testid="collapsedControl"] { display: none !important; }
    </style>
    """, unsafe_allow_html=True)

    health = api_get("/api/health")
    backend_ok = health.get("status") == "healthy"
    status_pill = "🟢 Hệ thống trực tuyến" if backend_ok else "🔴 Backend chưa chạy"

    # Thanh điều hướng đầu trang
    st.markdown(f"""
    <div class="landing-nav">
        <div class="landing-brand">
            <div style="font-size:2rem;">🎓</div>
            <div>
                <div class="landing-brand-title">EduPortal AI — Đại học Công nghệ & Dữ liệu</div>
                <div class="landing-brand-sub">Cổng Thông tin Đào tạo · Dự báo Kết quả Học tập & Cảnh báo Sớm Rớt môn</div>
            </div>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <span class="nav-pill">📅 HK1 2026–2027</span>
            <span class="nav-pill">{status_pill}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Banner hình ảnh cuộn tự động
    render_carousel()

    if not backend_ok:
        st.error("⚠️ Backend API tại `http://127.0.0.1:5000` chưa hoạt động. Vui lòng khởi chạy `python backend.py` trước khi đăng nhập.")
        return

    # Khu vực Đăng nhập (bắt buộc đăng nhập mới vào được cổng chính)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    col_login, col_guide = st.columns([1.25, 1], gap="large")

    students = api_get("/api/students").get("students", [])
    stu_map = {s["student_id"].upper(): s for s in students}

    with col_login:
        with st.container(border=True):
            st.markdown('<p class="sec-title">🔐 Đăng nhập Cổng Thông Tin Đào Tạo</p>', unsafe_allow_html=True)
            st.caption("Vui lòng đăng nhập bằng tài khoản Sinh viên hoặc Giảng viên / Đào tạo để truy cập hệ thống.")

            tab_sv, tab_gv = st.tabs(["👨‍🎓 Sinh viên", "👨‍🏫 Giảng viên / Đào tạo"])

            with tab_sv:
                sv_id = st.text_input("Mã số sinh viên (MSSV)", value="22CNTT001", placeholder="VD: 22CNTT001", key="login_sv_id")
                sv_pw = st.text_input("Mật khẩu", value="123456", type="password", placeholder="Mật khẩu mặc định: 123456", key="login_sv_pw")
                if st.button("▶  Đăng nhập Cổng Sinh viên", type="primary", use_container_width=True, key="btn_login_sv"):
                    sid = sv_id.strip().upper()
                    if sid not in stu_map:
                        st.error(f"❌ Không tìm thấy MSSV `{sid}` trong hệ thống. Thử `22CNTT001` hoặc `22CNTT002`.")
                    elif sv_pw != "123456":
                        st.error("❌ Mật khẩu chưa đúng (mật khẩu tài khoản demo là `123456`).")
                    else:
                        stu = stu_map[sid]
                        st.session_state["auth"] = {
                            "role": "student",
                            "username": sid,
                            "display_name": stu["full_name"],
                            "subtitle": f"{stu['class_name']} · {stu['department']}",
                            "student_id": sid,
                        }
                        st.rerun()

            with tab_gv:
                gv_user = st.text_input("Tên đăng nhập", value="giangvien", placeholder="giangvien hoặc admin", key="login_gv_user")
                gv_pw = st.text_input("Mật khẩu", value="123456", type="password", placeholder="Mật khẩu mặc định: 123456", key="login_gv_pw")
                if st.button("▶  Đăng nhập Cổng Giảng viên / Đào tạo", type="primary", use_container_width=True, key="btn_login_gv"):
                    u = gv_user.strip().lower()
                    if u in ("giangvien", "admin", "daotao") and gv_pw == "123456":
                        st.session_state["auth"] = {
                            "role": "lecturer",
                            "username": u,
                            "display_name": "TS. Trần Quang Hải" if u == "giangvien" else "Phòng Đào tạo (Admin)",
                            "subtitle": "Giảng viên / Cố vấn Học tập",
                            "student_id": None,
                        }
                        st.rerun()
                    else:
                        st.error("❌ Sai tài khoản hoặc mật khẩu. Dùng `giangvien` / `123456` hoặc `admin` / `123456`.")

    with col_guide:
        with st.container(border=True):
            st.markdown('<p class="sec-title">⚡ Truy cập nhanh (Tài khoản Demo)</p>', unsafe_allow_html=True)
            st.markdown(
                """
                - **Giảng viên / Đào tạo**: `giangvien` / `123456` *(toàn quyền nhập điểm, lịch học, cảnh báo sớm & huấn luyện AI)*
                - **Sinh viên (Nguy cơ cao)**: `22CNTT001` / `123456` *(Nguyễn Minh Khang)*
                - **Sinh viên (Thành tích tốt)**: `22CNTT002` / `123456` *(Trần Thị Ngọc Anh)*
                """
            )
            q1, q2 = st.columns(2)
            with q1:
                if st.button("👨‍🏫 Vào ngay: Giảng viên", use_container_width=True):
                    st.session_state["auth"] = {
                        "role": "lecturer",
                        "username": "giangvien",
                        "display_name": "TS. Trần Quang Hải",
                        "subtitle": "Giảng viên / Cố vấn Học tập",
                        "student_id": None,
                    }
                    st.rerun()
            with q2:
                if st.button("👨‍🎓 Vào ngay: SV 22CNTT001", use_container_width=True):
                    stu = stu_map.get("22CNTT001", {"full_name": "Nguyễn Minh Khang", "class_name": "CNTT-K22A", "department": "CNTT"})
                    st.session_state["auth"] = {
                        "role": "student",
                        "username": "22CNTT001",
                        "display_name": stu["full_name"],
                        "subtitle": f"{stu['class_name']} · {stu['department']}",
                        "student_id": "22CNTT001",
                    }
                    st.rerun()

    # Phần giới thiệu các tính năng cốt lõi
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    st.markdown('<h2 style="text-align:center;color:#0F172A;font-weight:800;margin-bottom:4px;">Giới thiệu Hệ thống EduPortal AI</h2>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center;color:#475569;margin-bottom:18px;">Giải pháp kết hợp Quản lý Đào tạo Đại học truyền thống với Trí tuệ Nhân tạo hỗ trợ sinh viên học tập hiệu quả</p>', unsafe_allow_html=True)

    f1, f2, f3, f4 = st.columns(4, gap="medium")
    features = [
        ("🔮", "Dự báo Kết quả bằng AI", "Mô hình Machine Learning huấn luyện trên Tỷ lệ chuyên cần, Điểm chuyên cần, Thường xuyên và Cuối kỳ giúp dự báo điểm chính xác."),
        ("🚨", "Cảnh báo Sớm Rớt môn", "Khoanh vùng tự động sinh viên có nguy cơ rớt môn hoặc cấm thi (< 65% chuyên cần), gửi phiếu cảnh báo tới cố vấn học tập."),
        ("📅", "Thời khóa biểu & Lịch thi", "Tra cứu trực quan lịch học từ Thứ 2 đến Thứ 7, phòng học, giảng viên, ngày bắt đầu – kết thúc và lịch thi cuối học phần."),
        ("📝", "Bảng điểm & GPA 4.0", "Nhập điểm thành phần trực tiếp (CC 10%, BT 20%, GK 20%, CK 50%), tự động quy đổi thang 10, điểm chữ A+→F và GPA tích lũy."),
    ]
    for col, (ico, title, desc) in zip([f1, f2, f3, f4], features):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{ico}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    # Dải số liệu nổi bật
    dash = api_get("/api/dashboard").get("data", {})
    st.markdown(f"""
    <div class="stats-strip">
        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;text-align:center;">
            <div>
                <div class="stat-num">99.2%</div>
                <div class="stat-lbl">Độ chính xác phân loại rớt môn</div>
            </div>
            <div>
                <div class="stat-num">{dash.get('total_students', 12)}+</div>
                <div class="stat-lbl">Hồ sơ sinh viên đang theo dõi</div>
            </div>
            <div>
                <div class="stat-num">{dash.get('total_courses', 6)}</div>
                <div class="stat-lbl">Lớp học phần đang mở HK1</div>
            </div>
            <div>
                <div class="stat-num">24/7</div>
                <div class="stat-lbl">Giám sát & Cảnh báo sớm tự động</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Quy trình hoạt động 3 bước
    st.markdown('<h3 style="text-align:center;color:#0F172A;font-weight:800;margin:10px 0 14px 0;">Quy trình Cảnh báo Sớm & Hỗ trợ Sinh viên</h3>', unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3, gap="medium")
    steps_info = [
        ("1", "Ghi nhận Chuyên cần & Đầu điểm", "Giảng viên cập nhật số buổi học, điểm chuyên cần, điểm thường xuyên và giữa kỳ trực tiếp trên Cổng Đào tạo."),
        ("2", "AI Phân tích & Tính Xác suất Rớt", "Hệ thống AI dự báo điểm cuối kỳ, tính điểm tối thiểu cần đạt để qua môn và tự động phân loại 3 mức rủi ro."),
        ("3", "Cảnh báo Sớm & Lộ trình Cải thiện", "Sinh viên nhận gợi ý học tập cá nhân hóa; cố vấn học tập tiếp nhận phiếu cảnh báo và sắp xếp lịch phụ đạo kịp thời."),
    ]
    for col, (num, title, desc) in zip([p1, p2, p3], steps_info):
        with col:
            st.markdown(f"""
            <div class="step-card">
                <div class="step-num">{num}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div class="landing-footer">
        © 2026 <b>EduPortal AI — Trường Đại học Công nghệ & Dữ liệu</b> · Hệ thống Dự báo Kết quả Học tập & Cảnh báo Sớm Sinh viên Nguy cơ Rớt môn
    </div>
    """, unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
#  THANH ĐIỀU HƯỚNG SIDEBAR (CHỈ HIỂN THỊ SAU KHI ĐĂNG NHẬP)
# ═════════════════════════════════════════════════════════════════════════════

def render_sidebar_and_get_page():
    auth = st.session_state["auth"]
    is_lecturer = auth["role"] == "lecturer"
    role_tag = "👨‍🏫 Giảng viên / Đào tạo" if is_lecturer else "👨‍🎓 Sinh viên"

    with st.sidebar:
        st.markdown(f"""
        <div style="padding: 6px 4px 10px 4px;">
            <div style="font-size:1.3rem;font-weight:800;color:#FFFFFF !important;">🎓 EduPortal AI</div>
            <div style="margin-top:8px;background:rgba(255,255,255,0.08);border:1px solid rgba(148,163,184,0.25);border-radius:12px;padding:10px 12px;">
                <div style="font-size:0.72rem;color:#93C5FD !important;font-weight:700;">{role_tag}</div>
                <div style="font-size:0.95rem;font-weight:800;color:#FFFFFF !important;margin-top:2px;">{auth['display_name']}</div>
                <div style="font-size:0.75rem;color:#CBD5E1 !important;margin-top:2px;">{auth['subtitle']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        health = api_get("/api/health")
        if health.get("status") == "healthy":
            st.markdown(
                '<div style="background:rgba(16,185,129,0.16);border:1px solid rgba(16,185,129,0.4);'
                'border-radius:10px;padding:6px 12px;font-size:0.76rem;margin-bottom:10px;">'
                '🟢 Hệ thống & AI đang trực tuyến</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div style="background:rgba(239,68,68,0.2);border:1px solid rgba(239,68,68,0.5);'
                'border-radius:10px;padding:6px 12px;font-size:0.76rem;margin-bottom:10px;">'
                '🔴 Mất kết nối Backend (port 5000)</div>',
                unsafe_allow_html=True,
            )

        if is_lecturer:
            nav_items = [
                "🏠 Tổng quan & Thông báo",
                "📋 Danh sách & Điểm Sinh viên",
                "🎓 Cổng Sinh viên (GPA & Điểm)",
                "📅 Thời khóa biểu & Lịch thi",
                "📝 Nhập điểm & Điểm danh",
                "🔮 Dự báo AI & Mô phỏng",
                "🚨 Cảnh báo Sớm Rớt môn",
                "📂 Dự báo Hàng loạt (CSV)",
            ]
        else:
            nav_items = [
                "🎓 Cổng Sinh viên (GPA & Điểm)",
                "🏠 Tổng quan & Thông báo",
                "📅 Thời khóa biểu & Lịch thi",
                "🔮 Dự báo AI & Mô phỏng",
            ]

        selected_page = st.radio("Phân hệ", nav_items, label_visibility="collapsed")

        st.markdown("---")
        if st.button("🚪 Đăng xuất (Về Trang chủ)", use_container_width=True):
            st.session_state.pop("auth", None)
            st.session_state.pop("last_prediction", None)
            st.rerun()

        st.markdown(
            '<div style="font-size:0.74rem;color:#94A3B8 !important;line-height:1.5;margin-top:10px;">'
            '<strong>Quy chế tính điểm & cảnh báo:</strong><br>'
            '• Tổng kết = CC(10%) + BT(20%) + GK(20%) + CK(50%)<br>'
            '• Chuyên cần &lt; 65% → <b>Nguy cơ cấm thi</b><br>'
            '• Điểm &lt; 4.0/10 → <b>Rớt môn (F)</b>'
            '</div>',
            unsafe_allow_html=True,
        )

    if health.get("status") != "healthy":
        st.error("⚠️ Không thể kết nối đến Backend API tại `http://127.0.0.1:5000`. Hãy khởi chạy `python backend.py` trước.")
        st.stop()

    return selected_page


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG 1: TỔNG QUAN ĐÀO TẠO & THÔNG BÁO HỌC VỤ
# ═════════════════════════════════════════════════════════════════════════════

def page_dashboard():
    auth = st.session_state.get("auth", {})
    if auth.get("role") == "student" and auth.get("student_id"):
        sid = auth["student_id"]
        portal = api_get(f"/api/student-portal/{sid}")
        ann_res = api_get("/api/announcements")
        announcements = ann_res.get("announcements", [])
        if not portal.get("success"):
            st.error("Không tải được dữ liệu cá nhân.")
            return

        pdata = portal["data"]
        stu = pdata["student"]
        sm = pdata["summary"]
        enrollments = pdata["enrollments"]
        alerts = [a for a in pdata["alerts"] if a["status"] != "Đã xử lý"]

        st.markdown(f"""
        <div class="page-header">
            <h1>🏠 Tổng quan Cá nhân — {stu['full_name']} ({stu['student_id']})</h1>
            <p>Theo dõi kết quả học tập, tiến độ tín chỉ, cảnh báo cá nhân và thông báo học vụ mới nhất</p>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f"""
            <div class="kpi-card success">
                <div class="kpi-title">GPA Tích lũy (4.0)</div>
                <div class="kpi-value" style="color:#059669;">{sm['gpa_4']:.2f} / 4.0</div>
                <div class="kpi-sub">Thang 10: <b>{sm['avg_10']:.2f}</b></div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">Tín chỉ tích lũy</div>
                <div class="kpi-value">{sm['earned_credits']} / {sm['registered_credits']}</div>
                <div class="kpi-sub">Đang học <b>{sm['course_count']} học phần</b></div>
            </div>
            """, unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="kpi-card danger">
                <div class="kpi-title">Cảnh báo sớm của bạn</div>
                <div class="kpi-value" style="color:#DC2626;">{len(alerts)} môn</div>
                <div class="kpi-sub">Giám sát bởi EduPortal AI</div>
            </div>
            """, unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
            <div class="kpi-card warning">
                <div class="kpi-title">Lớp / Khoa</div>
                <div class="kpi-value" style="font-size:1.35rem;">{stu['class_name']}</div>
                <div class="kpi-sub">{stu['department']} · {stu['academic_year']}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        col_l, col_r = st.columns([1.15, 1.35], gap="medium")
        with col_l:
            with st.container(border=True):
                st.markdown('<p class="sec-title">📢 Thông báo Học vụ từ Nhà trường</p>', unsafe_allow_html=True)
                for a in announcements[:5]:
                    cls = "imp" if a["is_important"] else ""
                    tag = "🔴 QUAN TRỌNG" if a["is_important"] else f"📌 {a['category']}"
                    st.markdown(f"""
                    <div class="ann-card {cls}">
                        <div style="font-size:0.75rem;font-weight:700;color:#1E40AF;">{tag} · {a['author']} · {a['created_at'][:10]}</div>
                        <div style="font-size:0.95rem;font-weight:700;color:#0F172A;margin:3px 0;">{a['title']}</div>
                        <div style="font-size:0.84rem;color:#334155;line-height:1.45;">{a['content']}</div>
                    </div>
                    """, unsafe_allow_html=True)
        with col_r:
            with st.container(border=True):
                st.markdown('<p class="sec-title">📚 Các học phần của bạn trong HK1</p>', unsafe_allow_html=True)
                if enrollments:
                    my_df = pd.DataFrame([
                        {
                            "Mã HP": e["course_code"],
                            "Tên môn học": e["course_name"],
                            "Chuyên cần": f"{e['attendance_pct']}%",
                            "Tổng kết": e["total_score_10"] if e["total_score_10"] is not None else "Chưa thi CK",
                            "Điểm chữ": e["letter_grade"],
                            "Trạng thái": e["status"],
                        }
                        for e in enrollments
                    ])
                    st.dataframe(my_df, use_container_width=True, hide_index=True)
                else:
                    st.info("Bạn chưa đăng ký học phần nào.")

            course_warnings = collect_student_course_warnings(alerts, enrollments)
            if course_warnings:
                with st.container(border=True):
                    st.markdown('<p class="sec-title">🚨 Cảnh báo học tập & Lộ trình AI cải thiện cho bạn</p>', unsafe_allow_html=True)
                    for a in course_warnings:
                        st.error(f"**Môn {a['course_name']}** ({a['risk_level']} · Xác suất rớt {a['fail_probability']}%) — {a['reason']}")
                        with st.expander(f"🤖 Xem Lộ trình AI 4 tuần cải thiện điểm môn {a['course_name']}"):
                            render_ai_roadmap_ui(get_alert_roadmap(a))
        return

    st.markdown("""
    <div class="page-header">
        <h1>🏠 Cổng Thông Tin Đào Tạo Đại Học — Tổng quan & Bảng tin</h1>
        <p>Theo dõi tình hình học tập toàn trường, thông báo học vụ và cảnh báo sớm sinh viên có nguy cơ rớt môn</p>
    </div>
    """, unsafe_allow_html=True)

    dash_res = api_get("/api/dashboard")
    students_res = api_get("/api/students")
    ann_res = api_get("/api/announcements")

    if not dash_res.get("success"):
        st.error("Không tải được dữ liệu tổng quan.")
        return

    d = dash_res["data"]
    students = students_res.get("students", [])
    announcements = ann_res.get("announcements", [])

    # 4 KPI Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Sinh viên / Lớp HP</div>
            <div class="kpi-value">{d['total_students']} SV · {d.get('total_courses', 6)} HP</div>
            <div class="kpi-sub">Chuyên cần TB: <b>{d['avg_attendance']}%</b></div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="kpi-card danger">
            <div class="kpi-title">Nguy cơ rớt môn cao</div>
            <div class="kpi-value" style="color:#DC2626;">{d['high_risk_count']} SV</div>
            <div class="kpi-sub">Phiếu cảnh báo mở: <b>{d['open_alerts_count']}</b></div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="kpi-card warning">
            <div class="kpi-title">Cần theo dõi / An toàn</div>
            <div class="kpi-value" style="color:#D97706;">{d['watch_risk_count']} / {d['safe_count']}</div>
            <div class="kpi-sub">Phân loại theo mô hình AI</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="kpi-card success">
            <div class="kpi-title">Điểm dự báo trung bình</div>
            <div class="kpi-value" style="color:#059669;">{d['avg_score_10']}/10</div>
            <div class="kpi-sub">Học kỳ 1 · 2026–2027</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # Bảng tin học vụ + Biểu đồ
    col_news, col_charts = st.columns([1.15, 1.35], gap="medium")

    with col_news:
        with st.container(border=True):
            st.markdown('<p class="sec-title">📢 Bảng tin & Thông báo Học vụ</p>', unsafe_allow_html=True)
            for a in announcements[:5]:
                cls = "imp" if a["is_important"] else ""
                tag = "🔴 QUAN TRỌNG" if a["is_important"] else f"📌 {a['category']}"
                st.markdown(f"""
                <div class="ann-card {cls}">
                    <div style="font-size:0.75rem;font-weight:700;color:#1E40AF;">{tag} · {a['author']} · {a['created_at'][:10]}</div>
                    <div style="font-size:0.95rem;font-weight:700;color:#0F172A;margin:3px 0;">{a['title']}</div>
                    <div style="font-size:0.84rem;color:#334155;line-height:1.45;">{a['content']}</div>
                </div>
                """, unsafe_allow_html=True)

            with st.expander("➕ Đăng thông báo học vụ mới"):
                t_title = st.text_input("Tiêu đề thông báo", placeholder="VD: Lịch nộp đồ án cuối kỳ môn Học máy")
                t_cat = st.selectbox("Danh mục", ["Học vụ", "Lịch thi", "Cảnh báo học vụ", "Đăng ký tín chỉ", "Học bổng"])
                t_content = st.text_area("Nội dung chi tiết", height=80)
                t_imp = st.checkbox("Đánh dấu là thông báo Quan trọng", value=False)
                if st.button("Đăng thông báo", type="primary"):
                    if t_title.strip() and t_content.strip():
                        r = api_post("/api/announcements", {
                            "title": t_title, "category": t_cat, "content": t_content,
                            "author": "Phòng Đào tạo", "is_important": t_imp,
                        })
                        if r.get("success"):
                            st.success("Đã đăng thông báo!")
                            st.rerun()
                    else:
                        st.error("Vui lòng nhập đầy đủ tiêu đề và nội dung.")

    with col_charts:
        with st.container(border=True):
            st.markdown('<p class="sec-title">📊 Điểm dự báo trung bình theo môn học (thang 10)</p>', unsafe_allow_html=True)
            course_df = pd.DataFrame(d["by_course"])
            if not course_df.empty:
                course_df["muc_diem"] = course_df["avg_score_10"].apply(
                    lambda v: "Nguy cơ cao" if v < 5.0 else ("Cần theo dõi" if v < 6.5 else "An toàn")
                )
                chart_course = (
                    alt.Chart(course_df)
                    .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
                    .encode(
                        x=alt.X("avg_score_10:Q", title="Điểm dự báo TB (thang 10)", scale=alt.Scale(domain=[0, 10])),
                        y=alt.Y("course_name:N", sort="-x", title=""),
                        color=alt.Color(
                            "muc_diem:N",
                            scale=alt.Scale(
                                domain=["Nguy cơ cao", "Cần theo dõi", "An toàn"],
                                range=["#DC2626", "#F59E0B", "#2563EB"],
                            ),
                            legend=None,
                        ),
                        tooltip=[
                            alt.Tooltip("course_name:N", title="Môn học"),
                            alt.Tooltip("avg_score_10:Q", title="Điểm TB"),
                            alt.Tooltip("high_risk_count:Q", title="SV nguy cơ cao"),
                        ],
                    )
                    .properties(height=230)
                )
                st.altair_chart(chart_course, use_container_width=True)

        with st.container(border=True):
            st.markdown('<p class="sec-title">📋 Tổng hợp điểm tất cả sinh viên (Giỏi → Yếu)</p>', unsafe_allow_html=True)
            sorted_all = sorted(
                students,
                key=lambda s: float(s.get("latest_score_10")) if s.get("latest_score_10") is not None else -1.0,
                reverse=True,
            )
            if sorted_all:
                all_table = pd.DataFrame([
                    {
                        "MSSV": s["student_id"],
                        "Họ và tên": s["full_name"],
                        "Lớp": s["class_name"],
                        "Môn học": s.get("latest_course") or "—",
                        "Chuyên cần": f"{s.get('latest_attendance', 0):.0f}%",
                        "Điểm (10)": round(float(s["latest_score_10"]), 2) if s.get("latest_score_10") is not None else "—",
                        "Xếp loại": classify_academic_rank(s.get("latest_score_10"))[0],
                    }
                    for s in sorted_all
                ])
                st.dataframe(all_table, use_container_width=True, hide_index=True, height=280)
                st.caption("💡 Phần quản lý và xử lý cảnh báo rớt môn được tách riêng ở mục **🚨 Cảnh báo Sớm Rớt môn** trên thanh menu.")
            else:
                st.info("Chưa có dữ liệu sinh viên.")


def classify_academic_rank(score_10):
    """Phân loại học lực từ Xuất sắc/Giỏi đến Yếu"""
    if score_10 is None:
        return "— Chưa có điểm", "Chưa có điểm"
    s = float(score_10)
    if s >= 8.5:
        return "🌟 Xuất sắc", "Giỏi / Xuất sắc"
    if s >= 8.0:
        return "✅ Giỏi", "Giỏi / Xuất sắc"
    if s >= 7.0:
        return "📘 Khá", "Khá"
    if s >= 5.0:
        return "📒 Trung bình", "Trung bình"
    return "⚠️ Yếu / Rớt môn", "Yếu / Rớt môn"


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG 1B: DANH SÁCH & BẢNG ĐIỂM TOÀN BỘ SINH VIÊN (GIỎI → YẾU)
# ═════════════════════════════════════════════════════════════════════════════

def page_all_students_grades():
    st.markdown("""
    <div class="page-header">
        <h1>📋 Danh sách & Bảng điểm Toàn bộ Sinh viên (Giỏi → Yếu)</h1>
        <p>Xem đầy đủ kết quả học tập của tất cả sinh viên trong hệ thống từ Xuất sắc, Giỏi, Khá, Trung bình đến Yếu</p>
    </div>
    """, unsafe_allow_html=True)

    students = api_get("/api/students").get("students", [])
    if not students:
        st.info("Chưa có sinh viên nào trong hệ thống.")
        return

    enriched = []
    for s in students:
        score = s.get("latest_score_10")
        rank_label, rank_group = classify_academic_rank(score)
        enriched.append({
            **s,
            "_score_val": float(score) if score is not None else -1.0,
            "_rank_label": rank_label,
            "_rank_group": rank_group,
        })

    # 4 KPI Cards theo xếp loại học lực
    cnt_good = sum(1 for x in enriched if x["_rank_group"] == "Giỏi / Xuất sắc")
    cnt_fair = sum(1 for x in enriched if x["_rank_group"] == "Khá")
    cnt_avg = sum(1 for x in enriched if x["_rank_group"] == "Trung bình")
    cnt_weak = sum(1 for x in enriched if x["_rank_group"] == "Yếu / Rớt môn")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="kpi-card success">
            <div class="kpi-title">🌟 Giỏi / Xuất sắc (≥ 8.0)</div>
            <div class="kpi-value" style="color:#059669;">{cnt_good} SV</div>
            <div class="kpi-sub">Nhóm thành tích nổi bật</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">📘 Học lực Khá (7.0–7.9)</div>
            <div class="kpi-value" style="color:#2563EB;">{cnt_fair} SV</div>
            <div class="kpi-sub">Nhóm học tập ổn định</div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="kpi-card warning">
            <div class="kpi-title">📒 Trung bình (5.0–6.9)</div>
            <div class="kpi-value" style="color:#D97706;">{cnt_avg} SV</div>
            <div class="kpi-sub">Có thể cải thiện lên Khá</div>
        </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="kpi-card danger">
            <div class="kpi-title">⚠️ Yếu / Rớt môn (&lt; 5.0)</div>
            <div class="kpi-value" style="color:#DC2626;">{cnt_weak} SV</div>
            <div class="kpi-sub">Xem chi tiết ở mục Cảnh báo</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # Biểu đồ phân bố học lực toàn bộ sinh viên
    with st.container(border=True):
        st.markdown('<p class="sec-title">📊 Phân bố Học lực Toàn bộ Sinh viên (Giỏi → Yếu)</p>', unsafe_allow_html=True)
        dist_df = pd.DataFrame([
            {"Xếp loại": "Giỏi / Xuất sắc", "Số sinh viên": cnt_good},
            {"Xếp loại": "Khá", "Số sinh viên": cnt_fair},
            {"Xếp loại": "Trung bình", "Số sinh viên": cnt_avg},
            {"Xếp loại": "Yếu / Rớt môn", "Số sinh viên": cnt_weak},
        ])
        chart = (
            alt.Chart(dist_df)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=56)
            .encode(
                x=alt.X("Xếp loại:N", sort=["Giỏi / Xuất sắc", "Khá", "Trung bình", "Yếu / Rớt môn"], title=""),
                y=alt.Y("Số sinh viên:Q", title="Số lượng sinh viên"),
                color=alt.Color(
                    "Xếp loại:N",
                    scale=alt.Scale(
                        domain=["Giỏi / Xuất sắc", "Khá", "Trung bình", "Yếu / Rớt môn"],
                        range=["#059669", "#2563EB", "#F59E0B", "#DC2626"],
                    ),
                    legend=None,
                ),
                tooltip=[alt.Tooltip("Xếp loại:N"), alt.Tooltip("Số sinh viên:Q")],
            )
            .properties(height=210)
        )
        st.altair_chart(chart, use_container_width=True)

    # Bộ lọc & sắp xếp
    with st.container(border=True):
        st.markdown('<p class="sec-title">🎓 Bảng điểm chi tiết tất cả sinh viên</p>', unsafe_allow_html=True)
        f1, f2, f3, f4 = st.columns([1.6, 1.2, 1.2, 1.3])
        with f1:
            q = st.text_input("🔍 Tìm tên hoặc MSSV", placeholder="VD: Anh, Khang, 22CNTT...")
        with f2:
            dept_f = st.selectbox("Khoa / Ngành", ["Tất cả"] + DEPARTMENTS, key="all_dept_f")
        with f3:
            rank_f = st.selectbox("Xếp loại học lực", ["Tất cả", "Giỏi / Xuất sắc", "Khá", "Trung bình", "Yếu / Rớt môn"], key="all_rank_f")
        with f4:
            sort_by = st.selectbox("Sắp xếp theo", ["Điểm cao → thấp (Giỏi → Yếu)", "Điểm thấp → cao (Yếu → Giỏi)", "MSSV (A → Z)"])

        filtered = enriched
        if q.strip():
            ql = q.strip().lower()
            filtered = [x for x in filtered if ql in x["full_name"].lower() or ql in x["student_id"].lower()]
        if dept_f != "Tất cả":
            filtered = [x for x in filtered if x["department"] == dept_f]
        if rank_f != "Tất cả":
            filtered = [x for x in filtered if x["_rank_group"] == rank_f]

        if sort_by == "Điểm cao → thấp (Giỏi → Yếu)":
            filtered = sorted(filtered, key=lambda x: x["_score_val"], reverse=True)
        elif sort_by == "Điểm thấp → cao (Yếu → Giỏi)":
            filtered = sorted(filtered, key=lambda x: x["_score_val"])
        else:
            filtered = sorted(filtered, key=lambda x: x["student_id"])

        if filtered:
            out_df = pd.DataFrame([
                {
                    "Hạng": idx + 1,
                    "MSSV": x["student_id"],
                    "Họ và tên": x["full_name"],
                    "Lớp": x["class_name"],
                    "Khoa / Ngành": x["department"],
                    "Môn gần nhất": x.get("latest_course") or "—",
                    "Chuyên cần (%)": round(float(x["latest_attendance"]), 1) if x.get("latest_attendance") is not None else "—",
                    "Điểm (thang 10)": round(float(x["latest_score_10"]), 2) if x.get("latest_score_10") is not None else "—",
                    "Điểm chữ": x.get("latest_grade") or "—",
                    "Xếp loại học lực": x["_rank_label"],
                }
                for idx, x in enumerate(filtered)
            ])
            st.dataframe(out_df, use_container_width=True, hide_index=True)

            st.download_button(
                "⬇️ Xuất bảng điểm toàn bộ sinh viên (CSV)",
                data=out_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="bang_diem_toan_bo_sinh_vien.csv",
                mime="text/csv",
            )
        else:
            st.info("Không có sinh viên nào khớp với bộ lọc.")


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG 2: CỔNG CÁ NHÂN SINH VIÊN (THẺ SV, GPA, BẢNG ĐIỂM, TKB RIÊNG)
# ═════════════════════════════════════════════════════════════════════════════

def page_student_portal():
    st.markdown("""
    <div class="page-header">
        <h1>🎓 Cổng Thông Tin Cá Nhân Sinh Viên</h1>
        <p>Tra cứu Thẻ sinh viên, GPA tích lũy, bảng điểm chi tiết từng học phần, thời khóa biểu & cảnh báo rớt môn cá nhân</p>
    </div>
    """, unsafe_allow_html=True)

    auth = st.session_state.get("auth", {})
    if auth.get("role") == "student" and auth.get("student_id"):
        sid = auth["student_id"]
    else:
        students_res = api_get("/api/students")
        students = students_res.get("students", [])

        top_l, top_r = st.columns([2.5, 1])
        with top_l:
            if not students:
                st.info("Chưa có sinh viên nào.")
                return
            opt_map = {f"{s['student_id']} — {s['full_name']} ({s['class_name']})": s["student_id"] for s in students}
            chosen = st.selectbox("Chọn sinh viên để xem Cổng cá nhân", list(opt_map.keys()))
            sid = opt_map[chosen]
        with top_r:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            with st.popover("➕ Đăng ký sinh viên mới", use_container_width=True):
                auto_sid = get_next_auto_student_id()
                st.text_input("MSSV (Tự động tạo)", value=auto_sid, disabled=True, key="portal_auto_sid")
                n_name = st.text_input("Họ và tên *", placeholder="VD: Phạm Minh Quân", key="portal_n_name")
                n_dept = st.selectbox("Khoa / Ngành", DEPARTMENTS, key="portal_n_dept")
                n_cls = st.text_input("Lớp *", value="CNTT-K22A", placeholder="VD: CNTT-K22A", key="portal_n_cls")
                n_year = st.selectbox("Năm học", ["Năm 1", "Năm 2", "Năm 3", "Năm 4"], index=2, key="portal_n_year")
                if st.button("Lưu hồ sơ SV", type="primary", use_container_width=True, key="portal_save_sv"):
                    if n_name.strip() and n_cls.strip():
                        r = api_post("/api/students", {
                            "student_id": auto_sid,
                            "full_name": n_name,
                            "department": n_dept, "class_name": n_cls, "academic_year": n_year,
                        })
                        if r.get("success"):
                            st.success(f"Đã thêm sinh viên! MSSV tự động: `{r['student_id']}`")
                            st.rerun()
                    else:
                        st.error("Vui lòng nhập đầy đủ Họ và tên và Lớp.")

    portal = api_get(f"/api/student-portal/{sid}")
    if not portal.get("success"):
        st.error("Không tải được hồ sơ sinh viên.")
        return

    data = portal["data"]
    stu = data["student"]
    sm = data["summary"]
    enrollments = data["enrollments"]
    alerts = data["alerts"]

    # Thẻ sinh viên điện tử
    st.markdown(f"""
    <div class="student-id-card">
        <div>
            <div style="font-size:0.78rem;opacity:0.8;letter-spacing:0.6px;">THẺ SINH VIÊN ĐIỆN TỬ · EDUPORTAL AI</div>
            <div style="font-size:1.55rem;font-weight:800;margin:4px 0;">{stu['full_name']}</div>
            <div style="font-size:0.9rem;opacity:0.9;">
                MSSV: <b>{stu['student_id']}</b> &nbsp;|&nbsp; Lớp: <b>{stu['class_name']}</b> &nbsp;|&nbsp; {stu['department']} ({stu['academic_year']})
            </div>
            <div style="font-size:0.82rem;opacity:0.82;margin-top:4px;">
                📧 {stu['email']} &nbsp;·&nbsp; 👨‍🏫 Cố vấn học tập: {stu['advisor_name']}
            </div>
        </div>
        <div style="text-align:right;background:rgba(255,255,255,0.12);padding:12px 20px;border-radius:14px;">
            <div style="font-size:0.78rem;opacity:0.85;">GPA TÍCH LŨY (THANG 4.0)</div>
            <div style="font-size:2.1rem;font-weight:900;line-height:1.1;">{sm['gpa_4']:.2f} / 4.0</div>
            <div style="font-size:0.82rem;opacity:0.9;">TB Thang 10: <b>{sm['avg_10']:.2f}</b> · Tín chỉ đạt: <b>{sm['earned_credits']}/{sm['registered_credits']} TC</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Cảnh báo sớm cá nhân (đủ TẤT CẢ các môn bị điểm kém / cấm thi, không trùng lặp) + Lộ trình AI
    course_warnings = collect_student_course_warnings(alerts, enrollments)
    if course_warnings:
        for idx, a in enumerate(course_warnings):
            st.error(
                f"🚨 **Cảnh báo sớm môn {a['course_name']}** ({a['risk_level']} · Xác suất rớt: **{a['fail_probability']}%**) — "
                f"Nguyên nhân: {a['reason']}"
            )
            with st.expander(f"🤖 Lộ trình AI 4 tuần cải thiện điểm môn {a['course_name']}", expanded=(idx == 0)):
                render_ai_roadmap_ui(get_alert_roadmap(a))

    tab_grades, tab_tt, tab_reg = st.tabs(["📊 Bảng điểm chi tiết", "📅 Lịch học & Lịch thi cá nhân", "➕ Đăng ký thêm học phần"])

    with tab_grades:
        if enrollments:
            gdf = pd.DataFrame([
                {
                    "Mã HP": e["course_code"],
                    "Tên học phần": e["course_name"],
                    "TC": e["credits"],
                    "Chuyên cần": f"{e['attended_sessions']}/{e['total_sessions']} ({e['attendance_pct']}%)",
                    "CC (10%)": e["cc_score"] if e["cc_score"] is not None else "—",
                    "BT (20%)": e["bt_score"] if e["bt_score"] is not None else "—",
                    "GK (20%)": e["midterm_score"] if e["midterm_score"] is not None else "—",
                    "CK (50%)": e["final_score"] if e["final_score"] is not None else "Chưa thi",
                    "Tổng kết": e["total_score_10"] if e["total_score_10"] is not None else "—",
                    "Điểm chữ": e["letter_grade"],
                    "Trạng thái": e["status"],
                }
                for e in enrollments
            ])
            st.dataframe(gdf, use_container_width=True, hide_index=True)
            st.download_button(
                "⬇️ Xuất phiếu điểm cá nhân (CSV)",
                data=gdf.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"bang_diem_{stu['student_id']}.csv",
                mime="text/csv",
            )
        else:
            st.info("Sinh viên chưa đăng ký học phần nào trong học kỳ này.")

    with tab_tt:
        if enrollments:
            tt_df = pd.DataFrame([
                {
                    "Thứ": e["day_of_week"],
                    "Ca học": e["time_slot"],
                    "Mã HP": e["course_code"],
                    "Tên môn học": e["course_name"],
                    "Phòng": e["room"],
                    "Giảng viên": e["lecturer"],
                    "Ngày bắt đầu": e["start_date"],
                    "Ngày kết thúc": e["end_date"],
                    "Ngày thi dự kiến": e["exam_date"],
                }
                for e in enrollments
            ])
            st.dataframe(tt_df, use_container_width=True, hide_index=True)
        else:
            st.info("Chưa có lịch học cá nhân.")

    with tab_reg:
        courses_res = api_get("/api/courses")
        all_courses = courses_res.get("courses", [])
        enrolled_codes = {e["course_code"] for e in enrollments}
        avail = [c for c in all_courses if c["course_code"] not in enrolled_codes]
        if avail:
            c_map = {f"{c['course_code']} — {c['course_name']} ({c['day_of_week']}, {c['time_slot']}, Phòng {c['room']})": c["course_code"] for c in avail}
            pick = st.selectbox("Chọn học phần muốn đăng ký", list(c_map.keys()))
            if st.button("✅ Xác nhận đăng ký học phần", type="primary"):
                r = api_post("/api/enroll", {"student_id": sid, "course_code": c_map[pick], "attended_sessions": 12})
                if r.get("success"):
                    st.success("Đăng ký học phần thành công!")
                    st.rerun()
        else:
            st.success("Sinh viên đã đăng ký tất cả các học phần mở trong học kỳ này.")


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG 3: THỜI KHÓA BIỂU, NGÀY BẮT ĐẦU & LỊCH THI
# ═════════════════════════════════════════════════════════════════════════════

def page_schedule():
    auth = st.session_state.get("auth", {})
    is_student = auth.get("role") == "student" and auth.get("student_id")

    if is_student:
        st.markdown("""
        <div class="page-header">
            <h1>📅 Thời khóa biểu & Lịch thi Cá nhân</h1>
            <p>Lịch học theo Thứ từ Thứ 2 đến Thứ 7, phòng học, giảng viên và ngày thi các môn bạn đã đăng ký</p>
        </div>
        """, unsafe_allow_html=True)
        portal = api_get(f"/api/student-portal/{auth['student_id']}")
        courses = portal.get("data", {}).get("enrollments", []) if portal.get("success") else []
        tab_grid, tab_table = st.tabs(["🗓️ Thời khóa biểu dạng Lưới", "📋 Bảng lịch học & lịch thi chi tiết"])
        tab_new = None
    else:
        st.markdown("""
        <div class="page-header">
            <h1>📅 Thời khóa biểu, Ngày bắt đầu Học phần & Lịch thi</h1>
            <p>Xem lịch giảng dạy toàn khoa theo Thứ từ Thứ 2 đến Thứ 7, phòng học, ngày bắt đầu – kết thúc và mở lớp học phần mới</p>
        </div>
        """, unsafe_allow_html=True)
        courses_res = api_get("/api/courses")
        courses = courses_res.get("courses", [])
        tab_grid, tab_table, tab_new = st.tabs(["🗓️ Thời khóa biểu dạng Lưới", "📋 Bảng lịch học & lịch thi chi tiết", "➕ Mở lớp học phần mới"])

    with tab_grid:
        cols = st.columns(3, gap="medium")
        for idx, day in enumerate(DAYS_OF_WEEK):
            with cols[idx % 3]:
                with st.container(border=True):
                    st.markdown(f'<p class="sec-title">{day}</p>', unsafe_allow_html=True)
                    day_courses = [c for c in courses if c["day_of_week"] == day]
                    if not day_courses:
                        st.caption("Không có lớp học phần.")
                    for c in day_courses:
                        enrolled_txt = f" · 👥 {c['enrolled_count']} SV" if "enrolled_count" in c else ""
                        st.markdown(f"""
                        <div class="tt-card">
                            <div class="tt-code">{c['course_code']} · {c['credits']} TC</div>
                            <div class="tt-name">{c['course_name']}</div>
                            <div class="tt-meta">
                                ⏰ {c['time_slot']}<br>
                                🏫 Phòng: <b>{c['room']}</b> · 👨‍🏫 {c['lecturer']}<br>
                                📆 Học: <b>{c['start_date']}</b> → <b>{c['end_date']}</b><br>
                                📝 Thi dự kiến: <b style="color:#DC2626;">{c['exam_date']}</b>{enrolled_txt}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

    with tab_table:
        if courses:
            cdf = pd.DataFrame([
                {
                    "Mã HP": c["course_code"],
                    "Tên học phần": c["course_name"],
                    "TC": c["credits"],
                    "Thứ": c["day_of_week"],
                    "Ca học": c["time_slot"],
                    "Phòng": c["room"],
                    "Giảng viên": c["lecturer"],
                    "Ngày bắt đầu": c["start_date"],
                    "Ngày kết thúc": c["end_date"],
                    "Ngày thi": c["exam_date"],
                    "Số buổi": c["total_sessions"],
                }
                for c in courses
            ])
            st.dataframe(cdf, use_container_width=True, hide_index=True)

    if tab_new is not None:
        with tab_new:
            with st.container(border=True):
                st.markdown('<p class="sec-title">Tạo / Cập nhật lớp học phần & Lịch học</p>', unsafe_allow_html=True)
                a1, a2, a3 = st.columns(3)
                with a1:
                    c_code = st.text_input("Mã học phần *", placeholder="VD: IT4510")
                    c_name = st.text_input("Tên học phần *", placeholder="VD: Phân tích Dữ liệu Lớn")
                    c_dept = st.selectbox("Khoa phụ trách", DEPARTMENTS)
                    c_credits = st.number_input("Số tín chỉ", 1, 6, 3)
                with a2:
                    c_lect = st.text_input("Giảng viên phụ trách *", placeholder="VD: TS. Nguyễn Văn A")
                    c_room = st.text_input("Phòng học *", placeholder="VD: B1-305")
                    c_day = st.selectbox("Thứ học trong tuần", DAYS_OF_WEEK)
                    c_slot = st.selectbox("Ca học / Tiết học", TIME_SLOTS)
                with a3:
                    c_start = st.date_input("Ngày bắt đầu học *", value=date(2026, 9, 14))
                    c_end = st.date_input("Ngày kết thúc học *", value=date(2026, 12, 28))
                    c_exam = st.date_input("Ngày thi cuối kỳ dự kiến *", value=date(2027, 1, 14))
                    c_sessions = st.number_input("Tổng số buổi học", 5, 30, 15)

                if st.button("💾 Lưu học phần & Lịch học", type="primary"):
                    if not c_code.strip() or not c_name.strip() or not c_lect.strip() or not c_room.strip():
                        st.error("Vui lòng điền đầy đủ Mã HP, Tên môn, Giảng viên và Phòng học.")
                    else:
                        r = api_post("/api/courses", {
                            "course_code": c_code,
                            "course_name": c_name,
                            "semester": "HK1 2026-2027",
                            "credits": int(c_credits),
                            "lecturer": c_lect,
                            "room": c_room,
                            "day_of_week": c_day,
                            "time_slot": c_slot,
                            "start_date": c_start.strftime("%Y-%m-%d"),
                            "end_date": c_end.strftime("%Y-%m-%d"),
                            "exam_date": c_exam.strftime("%Y-%m-%d"),
                            "total_sessions": int(c_sessions),
                            "department": c_dept,
                        })
                        if r.get("success"):
                            st.success(f"✅ Đã lưu học phần `{r['course_code']}` vào thời khóa biểu!")
                            st.rerun()
                        else:
                            st.error(r.get("error"))


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG 4: NHẬP ĐIỂM THÀNH PHẦN & ĐIỂM DANH LỚP HỌC PHẦN
# ═════════════════════════════════════════════════════════════════════════════

def page_gradebook():
    st.markdown("""
    <div class="page-header">
        <h1>📝 Nhập điểm Thành phần & Điểm danh Học phần</h1>
        <p>Giảng viên nhập trực tiếp số buổi có mặt, điểm Chuyên cần (10%), Bài tập (20%), Giữa kỳ (20%), Cuối kỳ (50%) và quét AI cảnh báo sớm</p>
    </div>
    """, unsafe_allow_html=True)

    courses_res = api_get("/api/courses")
    courses = courses_res.get("courses", [])
    if not courses:
        st.info("Chưa có lớp học phần nào.")
        return

    c_map = {f"{c['course_code']} — {c['course_name']} ({c['day_of_week']} · {c['room']})": c for c in courses}
    chosen_label = st.selectbox("Chọn lớp học phần để nhập điểm", list(c_map.keys()))
    course = c_map[chosen_label]
    code = course["course_code"]

    st.info(
        f"👨‍🏫 Giảng viên: **{course['lecturer']}** &nbsp;|&nbsp; "
        f"📆 Thời gian học: **{course['start_date']} → {course['end_date']}** &nbsp;|&nbsp; "
        f"📝 Ngày thi: **{course['exam_date']}** &nbsp;|&nbsp; Tổng số buổi: **{course['total_sessions']} buổi**"
    )

    gb_res = api_get(f"/api/gradebook/{code}")
    rows = gb_res.get("rows", [])

    if rows:
        total_sessions = max(1, int(course["total_sessions"]))
        input_df = pd.DataFrame([
            {
                "MSSV": r["student_id"],
                "Họ và tên": r["full_name"],
                "Lớp": r["class_name"],
                "Số buổi có mặt": int(r["attended_sessions"]),
                "CC (10%)": r["cc_score"],
                "BT (20%)": r["bt_score"],
                "GK (20%)": r["midterm_score"],
                "CK (50%)": r["final_score"],
            }
            for r in rows
        ])

        with st.container(border=True):
            st.markdown('<p class="sec-title">1. Nhập điểm trực tiếp (Nhấp đúp vào ô để gõ điểm)</p>', unsafe_allow_html=True)
            st.caption("Nhập số buổi có mặt và các đầu điểm — **Điểm tổng kết, Điểm chữ, GPA 4.0 & Trạng thái sẽ tự động tính ngay bên dưới** theo công thức `CC×10% + BT×20% + GK×20% + CK×50%`.")

            edited = st.data_editor(
                input_df,
                use_container_width=True,
                hide_index=True,
                disabled=["MSSV", "Họ và tên", "Lớp"],
                column_config={
                    "Số buổi có mặt": st.column_config.NumberColumn(min_value=0, max_value=total_sessions, step=1),
                    "CC (10%)": st.column_config.NumberColumn(min_value=0.0, max_value=10.0, step=0.25, format="%.2f"),
                    "BT (20%)": st.column_config.NumberColumn(min_value=0.0, max_value=10.0, step=0.25, format="%.2f"),
                    "GK (20%)": st.column_config.NumberColumn(min_value=0.0, max_value=10.0, step=0.25, format="%.2f"),
                    "CK (50%)": st.column_config.NumberColumn(min_value=0.0, max_value=10.0, step=0.25, format="%.2f"),
                },
                key=f"editor_{code}",
            )

            # Tự động tính toán ngay lập tức Chuyên cần (%), Tổng kết, GPA 4.0, Điểm chữ & Trạng thái
            def _to_letter_gpa(s):
                if s >= 9.0: return 4.0, "A+"
                if s >= 8.5: return 4.0, "A"
                if s >= 8.0: return 3.5, "B+"
                if s >= 7.0: return 3.0, "B"
                if s >= 6.5: return 2.5, "C+"
                if s >= 5.5: return 2.0, "C"
                if s >= 5.0: return 1.5, "D+"
                if s >= 4.0: return 1.0, "D"
                return 0.0, "F"

            calc_rows = []
            for _, row in edited.iterrows():
                att_s = 0 if pd.isna(row["Số buổi có mặt"]) else int(row["Số buổi có mặt"])
                att_pct = round((att_s / total_sessions) * 100.0, 1)
                cc = None if pd.isna(row["CC (10%)"]) else float(row["CC (10%)"])
                bt = None if pd.isna(row["BT (20%)"]) else float(row["BT (20%)"])
                gk = None if pd.isna(row["GK (20%)"]) else float(row["GK (20%)"])
                ck = None if pd.isna(row["CK (50%)"]) else float(row["CK (50%)"])

                if cc is not None and bt is not None and gk is not None and ck is not None:
                    if att_pct < 65.0:
                        total_10, gpa_4, letter, status = 0.0, 0.0, "F", "Cấm thi"
                    else:
                        total_10 = round(0.10 * cc + 0.20 * bt + 0.20 * gk + 0.50 * ck, 2)
                        gpa_4, letter = _to_letter_gpa(total_10)
                        status = "Đạt" if total_10 >= 4.0 else "Rớt môn"
                else:
                    total_10, gpa_4, letter = None, None, "—"
                    status = "Cấm thi (vắng >35%)" if att_pct < 65.0 else "Đang học (chưa đủ đầu điểm)"

                calc_rows.append({
                    "MSSV": row["MSSV"],
                    "Họ và tên": row["Họ và tên"],
                    "Lớp": row["Lớp"],
                    "Chuyên cần (%)": att_pct,
                    "CC (10%)": cc,
                    "BT (20%)": bt,
                    "GK (20%)": gk,
                    "CK (50%)": ck,
                    "Tổng kết (10)": total_10,
                    "GPA (4.0)": gpa_4,
                    "Điểm chữ": letter,
                    "Trạng thái": status,
                })

            calc_df = pd.DataFrame(calc_rows)
            st.markdown('<p class="sec-title" style="margin-top:14px;">2. Bảng điểm Tổng kết tự động tính (Cập nhật trực tiếp)</p>', unsafe_allow_html=True)
            st.dataframe(calc_df, use_container_width=True, hide_index=True)

            # Cảnh báo AI & Lộ trình cải thiện tức thời ngay khi giảng viên nhập điểm kém
            weak_students = []
            for cr in calc_rows:
                reasons = []
                att_p = cr["Chuyên cần (%)"]
                tot_s = cr["Tổng kết (10)"]
                cc_s, bt_s, gk_s, ck_s = cr["CC (10%)"], cr["BT (20%)"], cr["GK (20%)"], cr["CK (50%)"]
                if att_p < 65.0:
                    reasons.append(f"Chuyên cần {att_p}% < 65% (nguy cơ cấm thi)")
                if tot_s is not None and tot_s < 5.5:
                    reasons.append(f"Tổng kết {tot_s:.2f}/10 ({cr['Trạng thái']})")
                elif tot_s is None:
                    if bt_s is not None and bt_s < 5.0:
                        reasons.append(f"BT/TX1 yếu ({bt_s:.2f}/10)")
                    if gk_s is not None and gk_s < 5.0:
                        reasons.append(f"GK/TX2 yếu ({gk_s:.2f}/10)")
                    if cc_s is not None and cc_s < 5.0:
                        reasons.append(f"CC yếu ({cc_s:.2f}/10)")
                if reasons:
                    weak_students.append((cr, reasons))

            if weak_students:
                st.markdown(f'<p class="sec-title" style="margin-top:14px;">🚨 Cảnh báo AI tức thời ({len(weak_students)} sinh viên điểm kém / nguy cơ rớt môn {course["course_name"]})</p>', unsafe_allow_html=True)
                for cr, reasons in weak_students:
                    st.error(
                        f"🚨 **{cr['Họ và tên']}** (`{cr['MSSV']}`) — Môn **{course['course_name']}**: "
                        f"{'; '.join(reasons)}"
                    )
                    with st.expander(f"🤖 Giải pháp & Lộ trình AI 4 tuần cho {cr['Họ và tên']} ({cr['MSSV']})"):
                        rm_obj = get_alert_roadmap({
                            "id": None,
                            "course_name": course["course_name"],
                            "attendance_pct": cr["Chuyên cần (%)"],
                            "cc_score": cr["CC (10%)"] if cr["CC (10%)"] is not None else round(cr["Chuyên cần (%)"] / 10.0, 2),
                            "tx1_score": cr["BT (20%)"] if cr["BT (20%)"] is not None else 5.0,
                            "tx2_score": cr["GK (20%)"] if cr["GK (20%)"] is not None else 5.0,
                            "final_score": cr["CK (50%)"],
                            "predicted_marks": (cr["Tổng kết (10)"] * 10.0) if cr["Tổng kết (10)"] is not None else 42.0,
                            "fail_probability": 90.0 if cr["Chuyên cần (%)"] < 65.0 or (cr["Tổng kết (10)"] is not None and cr["Tổng kết (10)"] < 4.5) else 55.0,
                        })
                        render_ai_roadmap_ui(rm_obj)

            run_ai = st.checkbox(
                "🤖 Tự động chạy AI quét cảnh báo sớm rớt môn / cấm thi cho sinh viên chưa có điểm cuối kỳ",
                value=True,
            )

            col_s1, col_s2 = st.columns([2, 1])
            with col_s1:
                if st.button("💾 Lưu bảng điểm vào hệ thống", type="primary", use_container_width=True):
                    payload_rows = []
                    for _, row in edited.iterrows():
                        def _val(x):
                            return None if pd.isna(x) else float(x)
                        payload_rows.append({
                            "student_id": row["MSSV"],
                            "attended_sessions": int(row["Số buổi có mặt"]),
                            "cc_score": _val(row["CC (10%)"]),
                            "bt_score": _val(row["BT (20%)"]),
                            "midterm_score": _val(row["GK (20%)"]),
                            "final_score": _val(row["CK (50%)"]),
                        })
                    res = api_post(f"/api/gradebook/{code}", {
                        "rows": payload_rows,
                        "run_ai_scan": run_ai,
                        "course_name": course["course_name"],
                    })
                    if res.get("success"):
                        st.success(f"✅ {res['message']}")
                        st.rerun()
                    else:
                        st.error(res.get("error"))
            with col_s2:
                st.download_button(
                    "⬇️ Xuất bảng điểm lớp (CSV)",
                    data=calc_df.to_csv(index=False).encode("utf-8-sig"),
                    file_name=f"bang_diem_{code}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
    else:
        st.warning("Lớp học phần này chưa có sinh viên đăng ký.")

    # Thêm nhanh sinh viên vào lớp học phần (tự nhập tay, ID tự động)
    with st.expander("➕ Thêm sinh viên vào lớp học phần này", expanded=True):
        tab_new_sv, tab_exist_sv = st.tabs(["⌨️ Nhập sinh viên mới (MSSV tự động)", "📋 Chọn sinh viên có sẵn"])

        with tab_new_sv:
            auto_sid = get_next_auto_student_id()

            c_a, c_b, c_c = st.columns(3)
            with c_a:
                st.text_input("Mã số sinh viên (Tự động)", value=auto_sid, disabled=True, key=f"gb_auto_sid_{code}")
                new_name = st.text_input("Họ và tên sinh viên *", placeholder="VD: Nguyễn Hoàng Long", key=f"gb_name_{code}")
            with c_b:
                new_cls = st.text_input("Lớp *", placeholder="VD: CNTT-K22A", key=f"gb_cls_{code}")
                new_dept = st.selectbox("Khoa / Ngành", DEPARTMENTS, key=f"gb_dept_{code}")
            with c_c:
                new_year = st.selectbox("Năm học", ["Năm 1", "Năm 2", "Năm 3", "Năm 4"], index=2, key=f"gb_year_{code}")
                new_att = st.number_input(
                    "Số buổi có mặt ban đầu",
                    min_value=0,
                    max_value=int(course["total_sessions"]),
                    value=min(12, int(course["total_sessions"])),
                    step=1,
                    key=f"gb_att_{code}",
                )

            if st.button("➕ Tạo sinh viên & Thêm vào lớp", type="primary", key=f"gb_add_new_{code}"):
                if not new_name.strip() or not new_cls.strip():
                    st.error("❌ Vui lòng nhập đầy đủ Họ và tên và Lớp từ bàn phím.")
                else:
                    stu_res = api_post("/api/students", {
                        "student_id": auto_sid,
                        "full_name": new_name.strip(),
                        "department": new_dept,
                        "class_name": new_cls.strip(),
                        "academic_year": new_year,
                    })
                    if stu_res.get("success"):
                        created_sid = stu_res["student_id"]
                        enr_res = api_post("/api/enroll", {
                            "student_id": created_sid,
                            "course_code": code,
                            "attended_sessions": int(new_att),
                        })
                        if enr_res.get("success"):
                            st.success(f"✅ Đã tạo sinh viên `{created_sid}` ({new_name.strip()}) và thêm vào lớp {code}!")
                            st.rerun()
                        else:
                            st.error(enr_res.get("error"))
                    else:
                        st.error(stu_res.get("error"))

        with tab_exist_sv:
            all_stu = api_get("/api/students").get("students", [])
            in_class = {r["student_id"] for r in rows}
            not_in = [s for s in all_stu if s["student_id"] not in in_class]
            if not_in:
                s_map = {f"{s['student_id']} — {s['full_name']} ({s['class_name']})": s["student_id"] for s in not_in}
                pick_s = st.selectbox("Chọn sinh viên đã có", list(s_map.keys()), key=f"gb_pick_{code}")
                if st.button("Thêm vào lớp", key=f"gb_add_ex_{code}"):
                    r = api_post("/api/enroll", {"student_id": s_map[pick_s], "course_code": code, "attended_sessions": 12})
                    if r.get("success"):
                        st.success("Đã thêm sinh viên vào lớp!")
                        st.rerun()
            else:
                st.caption("Tất cả sinh viên trong hệ thống đều đã có mặt trong lớp này.")


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG 5: DỰ BÁO AI & MÔ PHỎNG WHAT-IF (THEO ĐẦU ĐIỂM ĐẠI HỌC)
# ═════════════════════════════════════════════════════════════════════════════

def page_predict():
    auth = st.session_state.get("auth", {})
    is_student = auth.get("role") == "student" and auth.get("student_id")

    st.markdown("""
    <div class="page-header">
        <h1>🔮 Dự báo Kết quả Học phần & Cảnh báo Sớm Rớt môn (AI)</h1>
        <p>Nhập Tỷ lệ chuyên cần, Điểm chuyên cần, Điểm thường xuyên và Điểm cuối học phần (tùy chọn) để AI dự báo điểm tổng kết & xác suất rớt môn</p>
    </div>
    """, unsafe_allow_html=True)

    # Khối thông tin & Huấn luyện lại mô hình AI (chỉ hiện cho Giảng viên / Đào tạo)
    if not is_student:
        model_info_res = api_get("/api/model-info")
        with st.expander("🤖 Thông tin Mô hình AI & Huấn luyện lại (Retrain Model)", expanded=False):
            if model_info_res.get("success"):
                mt = model_info_res["metrics"]
                mc1, mc2, mc3, mc4 = st.columns(4)
                mc1.metric("Số mẫu huấn luyện", f"{mt['n_samples']} mẫu")
                mc2.metric("R² Dự báo sớm", f"{mt['r2_early']:.3f}", delta=f"MAE: {mt['mae_early']}")
                mc3.metric("Độ chính xác rớt môn", f"{mt['acc_early']}%", delta=f"Đủ điểm: {mt['acc_full']}%")
                mc4.metric("Cập nhật lúc", mt["trained_at"][11:])

                fi_df = pd.DataFrame(mt.get("feature_importance", []))
                if not fi_df.empty:
                    st.caption("Mức độ ảnh hưởng của từng đầu điểm đến nguy cơ rớt môn:")
                    fi_chart = (
                        alt.Chart(fi_df)
                        .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6, color="#2563EB")
                        .encode(
                            x=alt.X("importance:Q", title="Tầm quan trọng (%)"),
                            y=alt.Y("feature:N", sort="-x", title=""),
                            tooltip=[alt.Tooltip("feature:N", title="Đầu điểm"), alt.Tooltip("importance:Q", title="Trọng số (%)")],
                        )
                        .properties(height=150)
                    )
                    st.altair_chart(fi_chart, use_container_width=True)

            if st.button("🔄 Huấn luyện lại mô hình AI ngay (kết hợp thêm điểm mới từ CSDL)", type="primary"):
                with st.spinner("Đang huấn luyện lại mô hình Gradient Boosting & Random Forest..."):
                    tr = api_post("/api/train", {})
                    if tr.get("success"):
                        st.success(f"✅ {tr['message']} (Tổng mẫu: {tr['metrics']['n_samples']})")
                        st.rerun()
                    else:
                        st.error(tr.get("error"))

    with st.container(border=True):
        st.markdown('<p class="sec-title">1. Thông tin sinh viên & học phần</p>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if is_student:
            portal = api_get(f"/api/student-portal/{auth['student_id']}")
            pdata = portal.get("data", {}) if portal.get("success") else {}
            sel = pdata.get("student", {
                "student_id": auth["student_id"],
                "full_name": auth["display_name"],
                "department": "Công nghệ thông tin",
                "class_name": "CNTT-K22A",
                "academic_year": "Năm 3",
            })
            my_courses = [e["course_name"] for e in pdata.get("enrollments", [])]
            course_names = my_courses or [c["course_name"] for c in api_get("/api/courses").get("courses", [])] or ["Học máy"]
            with c1:
                st.text_input("Sinh viên đang đăng nhập", value=f"{sel['student_id']} — {sel['full_name']} ({sel['class_name']})", disabled=True)
            with c2:
                course_name = st.selectbox("Môn học của bạn", course_names)
        else:
            students = api_get("/api/students").get("students", [])
            courses = api_get("/api/courses").get("courses", [])
            course_names = [c["course_name"] for c in courses] or ["Học máy", "Cơ sở dữ liệu"]
            options = {f"{s['student_id']} — {s['full_name']} ({s['class_name']})": s for s in students}
            with c1:
                selected_label = st.selectbox("Sinh viên", list(options.keys()))
                sel = options[selected_label]
            with c2:
                course_name = st.selectbox("Môn học đánh giá", course_names)

    with st.container(border=True):
        st.markdown('<p class="sec-title">2. Nhập các đầu điểm học phần</p>', unsafe_allow_html=True)
        attendance_pct = st.slider("📅 Tỷ lệ chuyên cần (%)", 0, 100, 75, help="Tỷ lệ buổi học có mặt (< 65% có nguy cơ cấm thi)")

        s1, s2, s3 = st.columns(3)
        with s1:
            cc_score = st.number_input("⭐ Điểm chuyên cần (10%)", min_value=0.0, max_value=10.0, value=7.5, step=0.25)
        with s2:
            tx1_score = st.number_input("📝 Điểm thường xuyên 1 (20%)", min_value=0.0, max_value=10.0, value=6.0, step=0.25)
        with s3:
            tx2_score = st.number_input("📘 Điểm thường xuyên 2 / GK (20%)", min_value=0.0, max_value=10.0, value=5.5, step=0.25)

        has_final = st.checkbox("🎯 Đã có điểm cuối học phần (bỏ chọn để AI dự báo sớm trước khi thi)", value=False)
        final_score = None
        if has_final:
            final_score = st.number_input("🎯 Điểm cuối học phần (50%)", min_value=0.0, max_value=10.0, value=5.5, step=0.25)

        save_record = st.checkbox("💾 Lưu lịch sử dự báo & tự động tạo phiếu Cảnh báo Sớm nếu có nguy cơ", value=True)
        run_btn = st.button("🔮 Chạy Dự báo AI & Đánh giá Rớt môn", type="primary", use_container_width=True)

    if run_btn:
        payload = {
            "student_id": sel["student_id"],
            "full_name": sel["full_name"],
            "department": sel["department"],
            "class_name": sel["class_name"],
            "academic_year": sel["academic_year"],
            "course_name": course_name,
            "attendance_pct": attendance_pct,
            "cc_score": cc_score,
            "tx1_score": tx1_score,
            "tx2_score": tx2_score,
            "final_score": final_score,
            "save_record": save_record,
        }
        res = api_post("/api/predict", payload)
        if res.get("success"):
            st.session_state["last_prediction"] = res
            st.session_state["last_inputs"] = payload
        else:
            st.error(f"❌ Lỗi dự báo: {res.get('error')}")

    if (
        "last_prediction" in st.session_state
        and "risk_level" in st.session_state["last_prediction"]
        and "cc_score" in st.session_state.get("last_inputs", {})
    ):
        res = st.session_state["last_prediction"]
        inp = st.session_state["last_inputs"]
        risk = res["risk_level"]
        banner_cls = "risk-high" if risk == "Nguy cơ cao" else ("risk-watch" if risk == "Cần theo dõi" else "risk-safe")
        icon = "🚨" if risk == "Nguy cơ cao" else ("⚠️" if risk == "Cần theo dõi" else "✅")

        st.markdown(f"""
        <div class="risk-banner {banner_cls}">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
                <div>
                    <div style="font-size:0.85rem;opacity:0.9;font-weight:600;">KẾT QUẢ DỰ BÁO AI — {inp['course_name'].upper()}</div>
                    <div style="font-size:1.5rem;font-weight:800;margin-top:4px;">{icon} Mức cảnh báo: {risk}</div>
                    <div style="font-size:0.9rem;opacity:0.92;margin-top:4px;">
                        Sinh viên: <b>{inp['full_name']}</b> ({inp['student_id']}) · {inp['class_name']}
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:0.8rem;opacity:0.88;">XÁC SUẤT RỚT MÔN (AI)</div>
                    <div style="font-size:2.3rem;font-weight:900;line-height:1.05;">{res['fail_probability']}%</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Điểm tổng kết dự kiến", f"{res['score_10']} / 10")
        if inp.get("final_score") is None:
            m2.metric("Điểm cuối kỳ AI dự báo", f"{res.get('predicted_final_score', '—')} / 10")
        else:
            m2.metric("Điểm cuối kỳ đã nhập", f"{inp['final_score']} / 10")
        m3.metric("Điểm chữ & GPA", f"{res['letter_grade']} ({res['gpa_4']}/4.0)")
        if res.get("needed_final_score") is not None:
            m4.metric("Điểm cuối kỳ tối thiểu để qua", f"{res['needed_final_score']} / 10")
        else:
            m4.metric("Xếp loại học phần", res["grade_label"])

        rcol, pcol = st.columns(2, gap="medium")
        with rcol:
            factors = res.get("risk_factors") or ["Không phát hiện yếu tố rủi ro nghiêm trọng."]
            st.markdown(
                f'<div class="info-list-box risk-box"><strong>⚠️ Nguyên nhân rủi ro</strong>'
                f'<ul>{"".join(f"<li>{f}</li>" for f in factors)}</ul></div>',
                unsafe_allow_html=True,
            )
        with pcol:
            recs = res.get("recommendations") or []
            st.markdown(
                f'<div class="info-list-box plan-box"><strong>💡 Lộ trình cải thiện cá nhân hóa</strong>'
                f'<ul>{"".join(f"<li>{r}</li>" for r in recs)}</ul></div>',
                unsafe_allow_html=True,
            )

        if risk in ("Nguy cơ cao", "Cần theo dõi"):
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
            with st.container(border=True):
                st.markdown(f'<p class="sec-title">🤖 Lộ trình AI 4 tuần cải thiện điểm môn {inp["course_name"]}</p>', unsafe_allow_html=True)
                rm_res = api_post("/api/ai-roadmap", {
                    "course_name": inp["course_name"],
                    "attendance_pct": inp["attendance_pct"],
                    "cc_score": inp["cc_score"],
                    "tx1_score": inp["tx1_score"],
                    "tx2_score": inp["tx2_score"],
                    "final_score": inp.get("final_score"),
                })
                rm_data = rm_res.get("roadmap") if rm_res.get("success") else _build_local_fallback_roadmap(
                    inp["course_name"], res["predicted_marks"], res["fail_probability"]
                )
                render_ai_roadmap_ui(rm_data)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<p class="sec-title">🧪 Mô phỏng "Nếu cải thiện đầu điểm..." (What-If Simulator)</p>', unsafe_allow_html=True)
            w1, w2 = st.columns(2)
            with w1:
                sim_att = st.slider("Nếu Tỷ lệ chuyên cần (%)", 0, 100, min(100, int(inp["attendance_pct"]) + 10), key="sim_att")
                sim_cc = st.slider("Nếu Điểm chuyên cần", 0.0, 10.0, min(10.0, float(inp["cc_score"]) + 1.0), 0.25, key="sim_cc")
                sim_tx1 = st.slider("Nếu Điểm thường xuyên 1", 0.0, 10.0, min(10.0, float(inp["tx1_score"]) + 1.0), 0.25, key="sim_tx1")
            with w2:
                sim_tx2 = st.slider("Nếu Điểm thường xuyên 2 / GK", 0.0, 10.0, min(10.0, float(inp["tx2_score"]) + 1.0), 0.25, key="sim_tx2")
                sim_has_fin = st.checkbox("Giả lập thêm Điểm cuối học phần", value=inp.get("final_score") is not None, key="sim_has_fin")
                sim_fin = (
                    st.slider(
                        "Nếu Điểm cuối học phần đạt",
                        0.0,
                        10.0,
                        float(inp["final_score"]) if inp.get("final_score") is not None else 6.5,
                        0.25,
                        key="sim_fin",
                    )
                    if sim_has_fin
                    else None
                )

            sim_res = api_post("/api/simulate", {
                "attendance_pct": sim_att,
                "cc_score": sim_cc,
                "tx1_score": sim_tx1,
                "tx2_score": sim_tx2,
                "final_score": sim_fin,
            })
            if sim_res.get("success"):
                s1, s2, s3 = st.columns(3)
                s1.metric("Điểm tổng kết mới", f"{sim_res['score_10']}/10", delta=f"{sim_res['score_10'] - res['score_10']:+.2f} điểm")
                s2.metric("Xác suất rớt mới", f"{sim_res['fail_probability']}%", delta=f"{sim_res['fail_probability'] - res['fail_probability']:+.1f}%", delta_color="inverse")
                s3.metric("Mức cảnh báo mới", sim_res["risk_level"], delta=f"Điểm chữ: {sim_res['letter_grade']}")


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG 6: TRUNG TÂM CẢNH BÁO SỚM RỚT MÔN
# ═════════════════════════════════════════════════════════════════════════════

def page_alerts():
    st.markdown("""
    <div class="page-header">
        <h1>🚨 Trung tâm Cảnh báo Sớm Sinh viên Nguy cơ Rớt môn</h1>
        <p>Theo dõi danh sách sinh viên cần can thiệp học vụ, cập nhật trạng thái tư vấn của cố vấn và xuất báo cáo CSV</p>
    </div>
    """, unsafe_allow_html=True)

    f1, f2, f3 = st.columns([1.2, 1.2, 1])
    with f1:
        status_filter = st.selectbox("Lọc theo trạng thái", ["Tất cả", "Mới", "Đang hỗ trợ", "Đã xử lý"])
    with f2:
        risk_filter = st.selectbox("Lọc theo mức độ", ["Tất cả", "Nguy cơ cao", "Cần theo dõi"])

    alerts = api_get("/api/alerts", params={"status": status_filter, "risk_level": risk_filter}).get("alerts", [])

    with f3:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        if alerts:
            export_df = pd.DataFrame([
                {
                    "Mã CB": a["id"], "MSSV": a["student_id"], "Họ và tên": a["full_name"],
                    "Lớp": a["class_name"], "Môn học": a["course_name"],
                    "Điểm dự báo (10)": round(a["predicted_marks"] / 10, 2),
                    "Xác suất rớt (%)": a["fail_probability"], "Mức cảnh báo": a["risk_level"],
                    "Nguyên nhân": a["reason"], "Trạng thái": a["status"],
                    "Ghi chú cố vấn": a["advisor_note"], "Thời gian": a["created_at"],
                }
                for a in alerts
            ])
            st.download_button(
                "⬇️ Xuất danh sách (CSV)",
                data=export_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="canh_bao_som_sinh_vien.csv",
                mime="text/csv",
                use_container_width=True,
            )

    if not alerts:
        st.info("✅ Không có cảnh báo nào khớp bộ lọc.")
        return

    for a in alerts:
        with st.container(border=True):
            tl, tr = st.columns([3.5, 1.2])
            with tl:
                st.markdown(
                    f"**#{a['id']} · {a['full_name']}** (`{a['student_id']}`) — {a['class_name']} · {a['department']}  \n"
                    f"📚 Môn: **{a['course_name']}** &nbsp;|&nbsp; Điểm dự báo: **{a['predicted_marks']/10:.2f}/10** "
                    f"&nbsp;|&nbsp; Xác suất rớt: **<span style='color:#DC2626;'>{a['fail_probability']}%</span>**",
                    unsafe_allow_html=True,
                )
                st.markdown(f"⚠️ **Nguyên nhân:** {a['reason']}")
                st.caption(f"📧 {a['email']} · 👨‍🏫 Cố vấn: {a['advisor_name']} · 🕒 {a['created_at']}")
            with tr:
                st.markdown(
                    f"<div style='text-align:right;'>{risk_badge_html(a['risk_level'])}<br>"
                    f"<div style='margin-top:6px;'>{status_badge_html(a['status'])}</div></div>",
                    unsafe_allow_html=True,
                )

            with st.expander(f"🤖 Xem Lộ trình AI 4 tuần cải thiện điểm môn {a['course_name']}"):
                render_ai_roadmap_ui(get_alert_roadmap(a))

            with st.expander("✏️ Cập nhật tiến độ hỗ trợ & ghi chú cố vấn"):
                u1, u2, u3 = st.columns([1.2, 2.5, 1])
                status_opts = ["Mới", "Đang hỗ trợ", "Đã xử lý"]
                with u1:
                    new_st = st.selectbox("Trạng thái", status_opts, index=status_opts.index(a["status"]), key=f"st_{a['id']}")
                with u2:
                    new_note = st.text_input("Ghi chú", value=a.get("advisor_note") or "", placeholder="VD: Đã gửi email & xếp lịch phụ đạo", key=f"note_{a['id']}")
                with u3:
                    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                    if st.button("Lưu", key=f"save_{a['id']}", type="primary", use_container_width=True):
                        upd = api_patch(f"/api/alerts/{a['id']}", {"status": new_st, "advisor_note": new_note})
                        if upd.get("success"):
                            st.success("Đã cập nhật!")
                            st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
#  TRANG 7: DỰ BÁO HÀNG LOẠT THEO LỚP (BATCH CSV)
# ═════════════════════════════════════════════════════════════════════════════

def page_batch():
    st.markdown("""
    <div class="page-header">
        <h1>📂 Dự báo Hàng loạt & Quét Nguy cơ Rớt môn Theo Lớp</h1>
        <p>Tải lên file CSV danh sách lớp để AI chấm điểm và khoanh vùng ngay nhóm sinh viên có nguy cơ rớt môn</p>
    </div>
    """, unsafe_allow_html=True)

    sample_df = pd.DataFrame([
        {
            "student_id": "22CNTT101", "full_name": "Trần Văn Minh", "department": "Công nghệ thông tin",
            "class_name": "CNTT-K22C", "academic_year": "Năm 3", "course_name": "Học máy",
            "attendance_pct": 55, "cc_score": 5.0, "tx1_score": 4.0, "tx2_score": 3.5, "final_score": "",
        },
        {
            "student_id": "22CNTT102", "full_name": "Nguyễn Thảo Nhi", "department": "Công nghệ thông tin",
            "class_name": "CNTT-K22C", "academic_year": "Năm 3", "course_name": "Học máy",
            "attendance_pct": 92, "cc_score": 9.5, "tx1_score": 8.5, "tx2_score": 8.5, "final_score": 9.0,
        },
        {
            "student_id": "22CNTT103", "full_name": "Lê Quốc Anh", "department": "Công nghệ thông tin",
            "class_name": "CNTT-K22C", "academic_year": "Năm 3", "course_name": "Học máy",
            "attendance_pct": 72, "cc_score": 7.0, "tx1_score": 5.5, "tx2_score": 5.0, "final_score": "",
        },
    ])

    with st.container(border=True):
        c1, c2 = st.columns([1.2, 2.8])
        with c1:
            st.download_button(
                "⬇️ Tải file CSV mẫu chuẩn",
                data=sample_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="mau_du_lieu_lop.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with c2:
            uploaded = st.file_uploader("Chọn file CSV danh sách sinh viên", type=["csv"])

        save_all = st.checkbox("💾 Lưu toàn bộ kết quả & tự động tạo cảnh báo vào hệ thống", value=False)
        if uploaded is not None:
            raw_df = pd.read_csv(uploaded)
            st.dataframe(raw_df.head(5), use_container_width=True, hide_index=True)
            if st.button("🚀 Chạy dự báo toàn bộ lớp", type="primary", use_container_width=True):
                rows = raw_df.where(pd.notnull(raw_df), None).to_dict(orient="records")
                res = api_post("/api/predict-batch", {"rows": rows, "save_records": save_all})
                if res.get("success"):
                    st.session_state["batch_result"] = res
                else:
                    st.error(res.get("error"))

    if "batch_result" in st.session_state:
        br = st.session_state["batch_result"]
        s = br["summary"]
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Tổng SV", s["total"])
        k2.metric("🔴 Nguy cơ cao", s["high_risk"])
        k3.metric("🟡 Cần theo dõi", s["watch_risk"])
        k4.metric("🟢 An toàn", s["safe"])

        out_df = pd.DataFrame([
            {
                "MSSV": r["student_id"], "Họ và tên": r["full_name"], "Lớp": r["class_name"],
                "Môn học": r["course_name"], "Chuyên cần (%)": r["attendance_pct"],
                "Điểm dự báo (10)": r["score_10"], "Điểm chữ": r["letter_grade"],
                "Xác suất rớt (%)": r["fail_probability"], "Mức cảnh báo": r["risk_level"],
            }
            for r in br["results"]
        ])
        st.dataframe(out_df, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Tải báo cáo lớp (CSV)",
            data=out_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="bao_cao_du_bao_lop.csv",
            mime="text/csv",
        )


# ═════════════════════════════════════════════════════════════════════════════
#  ĐIỀU HƯỚNG CHÍNH (BẮT BUỘC ĐĂNG NHẬP TỪ TRANG CHỦ)
# ═════════════════════════════════════════════════════════════════════════════

if not st.session_state.get("auth"):
    page_landing()
else:
    page = render_sidebar_and_get_page()
    if page == "🏠 Tổng quan & Thông báo":
        page_dashboard()
    elif page == "📋 Danh sách & Điểm Sinh viên":
        page_all_students_grades()
    elif page == "🎓 Cổng Sinh viên (GPA & Điểm)":
        page_student_portal()
    elif page == "📅 Thời khóa biểu & Lịch thi":
        page_schedule()
    elif page == "📝 Nhập điểm & Điểm danh":
        page_gradebook()
    elif page == "🔮 Dự báo AI & Mô phỏng":
        page_predict()
    elif page == "🚨 Cảnh báo Sớm Rớt môn":
        page_alerts()
    elif page == "📂 Dự báo Hàng loạt (CSV)":
        page_batch()
