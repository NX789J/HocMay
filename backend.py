"""
Backend API cho EduPortal AI — Cổng Đào tạo Đại học & Cảnh báo Sớm Rớt môn
Mô hình Machine Learning huấn luyện trên các đầu điểm đại học thực tế:
- Tỷ lệ chuyên cần (%)
- Điểm chuyên cần (thang 10)
- Điểm thường xuyên 1 (thang 10)
- Điểm thường xuyên 2 / Giữa kỳ (thang 10)
- Điểm cuối học phần (thang 10 — tùy chọn; nếu chưa có, AI sẽ tự dự báo)
"""

import math
import os
import warnings
from datetime import datetime

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request
from sklearn.ensemble import GradientBoostingRegressor, RandomForestClassifier
from sklearn.metrics import accuracy_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import database as db

warnings.filterwarnings("ignore")


# ═══════════════════════════════════════════════════════════════════════════
#  MÔ HÌNH ML HUẤN LUYỆN TRÊN ĐẦU ĐIỂM ĐẠI HỌC
# ═══════════════════════════════════════════════════════════════════════════

class MLModelHandler:
    """Quản lý tạo dữ liệu, huấn luyện, tải mô hình ML và chấm điểm cảnh báo sớm"""

    EARLY_FEATURES = ["attendance_pct", "cc_score", "tx1_score", "tx2_score"]
    FULL_FEATURES = ["attendance_pct", "cc_score", "tx1_score", "tx2_score", "final_score"]

    def __init__(self, model_path="student_grade_ai_model.pkl", data_path="university_grades_dataset.csv"):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.model_path = os.path.join(base_dir, model_path)
        self.data_path = os.path.join(base_dir, data_path)
        self.bundle = None

    def generate_dataset_if_missing(self, n_samples=600, seed=42):
        """Sinh bộ dữ liệu điểm đại học thực tế (600 mẫu) nếu chưa tồn tại"""
        if os.path.exists(self.data_path):
            return pd.read_csv(self.data_path)

        rng = np.random.default_rng(seed)

        # Năng lực tiềm ẩn của sinh viên (phân bố thực tế)
        ability = np.clip(rng.normal(6.4, 2.0, size=n_samples), 1.0, 9.8)

        # Tỷ lệ chuyên cần (%) tương quan với ý thức học tập
        attendance_pct = np.clip(ability * 9.2 + rng.normal(18, 12, size=n_samples), 30, 100)
        attendance_pct = np.round(attendance_pct, 1)

        # Điểm chuyên cần (thang 10) tương quan chặt với tỷ lệ chuyên cần
        cc_score = np.clip(attendance_pct / 10.0 + rng.normal(0.0, 0.45, size=n_samples), 0.0, 10.0)
        cc_score = np.round(cc_score * 4) / 4  # bước 0.25

        # Điểm thường xuyên 1 (bài tập / kiểm tra TX1)
        tx1_score = np.clip(0.85 * ability + 0.15 * cc_score + rng.normal(0.0, 0.9, size=n_samples), 0.0, 10.0)
        tx1_score = np.round(tx1_score * 4) / 4

        # Điểm thường xuyên 2 / Giữa kỳ
        tx2_score = np.clip(0.55 * ability + 0.35 * tx1_score + 0.10 * cc_score + rng.normal(0.0, 0.85, size=n_samples), 0.0, 10.0)
        tx2_score = np.round(tx2_score * 4) / 4

        # Điểm thi cuối học phần (phụ thuộc năng lực + TX1 + TX2 + chuyên cần + độ biến động thi)
        final_score = np.clip(
            0.35 * tx2_score + 0.25 * tx1_score + 0.15 * cc_score + 0.25 * ability + rng.normal(-0.15, 0.95, size=n_samples),
            0.0,
            10.0,
        )
        final_score = np.round(final_score * 4) / 4

        # Công thức điểm tổng kết chuẩn đại học: CC 10% + TX1 20% + TX2 20% + CK 50%
        total_score_10 = np.round(0.10 * cc_score + 0.20 * tx1_score + 0.20 * tx2_score + 0.50 * final_score, 2)

        # Rớt môn nếu tổng kết < 4.0 hoặc chuyên cần < 65% (cấm thi) hoặc điểm cuối kỳ < 2.0 (điểm liệt)
        is_fail = ((total_score_10 < 4.0) | (attendance_pct < 65.0) | (final_score < 2.0)).astype(int)

        df = pd.DataFrame({
            "attendance_pct": attendance_pct,
            "cc_score": cc_score,
            "tx1_score": tx1_score,
            "tx2_score": tx2_score,
            "final_score": final_score,
            "total_score_10": total_score_10,
            "is_fail": is_fail,
        })
        df.to_csv(self.data_path, index=False)
        print(f"📊 Đã tạo bộ dữ liệu huấn luyện ({len(df)} mẫu): {self.data_path}")
        return df

    def _collect_training_dataframe(self):
        """Kết hợp bộ dữ liệu CSV + các bản ghi đã có đủ điểm trong CSDL SQLite"""
        df = self.generate_dataset_if_missing()

        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT
                    ROUND((e.attended_sessions * 100.0) / MAX(1, c.total_sessions), 1) AS attendance_pct,
                    e.cc_score,
                    e.bt_score AS tx1_score,
                    e.midterm_score AS tx2_score,
                    e.final_score,
                    e.total_score_10
                FROM enrollments e
                JOIN courses c ON c.course_code = e.course_code
                WHERE e.cc_score IS NOT NULL
                  AND e.bt_score IS NOT NULL
                  AND e.midterm_score IS NOT NULL
                  AND e.final_score IS NOT NULL
                  AND e.total_score_10 IS NOT NULL
            """)
            db_rows = [dict(r) for r in cur.fetchall()]
            conn.close()

            if db_rows:
                db_df = pd.DataFrame(db_rows)
                db_df["is_fail"] = (
                    (db_df["total_score_10"] < 4.0)
                    | (db_df["attendance_pct"] < 65.0)
                    | (db_df["final_score"] < 2.0)
                ).astype(int)
                df = pd.concat([df, db_df], ignore_index=True)
        except Exception:
            pass

        return df

    def train_model(self):
        """Huấn luyện lại cả 2 nhánh AI: Dự báo sớm (4 đầu điểm) & Đánh giá đủ (5 đầu điểm)"""
        print("🔄 Đang huấn luyện lại mô hình AI trên dữ liệu điểm đại học...")
        try:
            df = self._collect_training_dataframe()

            X_early = df[self.EARLY_FEATURES].values
            X_full = df[self.FULL_FEATURES].values
            y_final = df["final_score"].values
            y_total = df["total_score_10"].values
            y_fail = df["is_fail"].values

            idx = np.arange(len(df))
            tr_idx, te_idx = train_test_split(idx, test_size=0.2, random_state=42, stratify=y_fail)

            # 1. Mô hình dự báo sớm (chưa có điểm cuối học phần)
            early_final_reg = Pipeline([
                ("scaler", StandardScaler()),
                ("reg", GradientBoostingRegressor(n_estimators=120, max_depth=3, random_state=42)),
            ])
            early_final_reg.fit(X_early[tr_idx], y_final[tr_idx])

            early_total_reg = Pipeline([
                ("scaler", StandardScaler()),
                ("reg", GradientBoostingRegressor(n_estimators=120, max_depth=3, random_state=42)),
            ])
            early_total_reg.fit(X_early[tr_idx], y_total[tr_idx])

            early_fail_clf = Pipeline([
                ("scaler", StandardScaler()),
                ("clf", RandomForestClassifier(n_estimators=150, max_depth=7, random_state=42)),
            ])
            early_fail_clf.fit(X_early[tr_idx], y_fail[tr_idx])

            # 2. Mô hình đầy đủ (đã có điểm cuối học phần)
            full_total_reg = Pipeline([
                ("scaler", StandardScaler()),
                ("reg", GradientBoostingRegressor(n_estimators=140, max_depth=4, random_state=42)),
            ])
            full_total_reg.fit(X_full[tr_idx], y_total[tr_idx])

            full_fail_clf = Pipeline([
                ("scaler", StandardScaler()),
                ("clf", RandomForestClassifier(n_estimators=150, max_depth=7, random_state=42)),
            ])
            full_fail_clf.fit(X_full[tr_idx], y_fail[tr_idx])

            # Đánh giá chỉ số trên tập kiểm thử
            pred_total_early = early_total_reg.predict(X_early[te_idx])
            pred_fail_early = early_fail_clf.predict(X_early[te_idx])
            pred_total_full = full_total_reg.predict(X_full[te_idx])
            pred_fail_full = full_fail_clf.predict(X_full[te_idx])

            fi_early = early_fail_clf.named_steps["clf"].feature_importances_
            feature_importance = [
                {"feature": "Tỷ lệ chuyên cần (%)", "importance": round(float(fi_early[0]) * 100, 1)},
                {"feature": "Điểm chuyên cần", "importance": round(float(fi_early[1]) * 100, 1)},
                {"feature": "Điểm thường xuyên 1", "importance": round(float(fi_early[2]) * 100, 1)},
                {"feature": "Điểm thường xuyên 2 / GK", "importance": round(float(fi_early[3]) * 100, 1)},
            ]

            metrics = {
                "n_samples": int(len(df)),
                "train_samples": int(len(tr_idx)),
                "test_samples": int(len(te_idx)),
                "r2_early": round(float(r2_score(y_total[te_idx], pred_total_early)), 4),
                "mae_early": round(float(mean_absolute_error(y_total[te_idx], pred_total_early)), 3),
                "acc_early": round(float(accuracy_score(y_fail[te_idx], pred_fail_early)) * 100, 1),
                "r2_full": round(float(r2_score(y_total[te_idx], pred_total_full)), 4),
                "mae_full": round(float(mean_absolute_error(y_total[te_idx], pred_total_full)), 3),
                "acc_full": round(float(accuracy_score(y_fail[te_idx], pred_fail_full)) * 100, 1),
                "feature_importance": feature_importance,
                "trained_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

            self.bundle = {
                "early_final_reg": early_final_reg,
                "early_total_reg": early_total_reg,
                "early_fail_clf": early_fail_clf,
                "full_total_reg": full_total_reg,
                "full_fail_clf": full_fail_clf,
                "metrics": metrics,
            }

            joblib.dump(self.bundle, self.model_path)
            print(
                f"✅ Huấn luyện hoàn tất ({metrics['n_samples']} mẫu) | "
                f"Dự báo sớm: R²={metrics['r2_early']}, Acc={metrics['acc_early']}% | "
                f"Đầy đủ: R²={metrics['r2_full']}, Acc={metrics['acc_full']}%"
            )
            return True
        except Exception as e:
            print(f"❌ Lỗi huấn luyện mô hình: {str(e)}")
            return False

    def load_model(self):
        try:
            if os.path.exists(self.model_path):
                loaded = joblib.load(self.model_path)
                if isinstance(loaded, dict) and "early_total_reg" in loaded:
                    self.bundle = loaded
                    print(f"✅ Đã tải mô hình AI mới từ: {self.model_path}")
                    return True
            return self.train_model()
        except Exception as e:
            print(f"⚠️ Tải mô hình thất bại ({e}), tiến hành huấn luyện lại...")
            return self.train_model()

    def get_model_info(self):
        if self.bundle is None:
            self.load_model()
        return self.bundle["metrics"]

    def evaluate_risk_and_advice(self, attendance_pct, cc_score, tx1_score, tx2_score,
                                 final_score, score_10, fail_probability):
        risk_factors = []
        recommendations = []

        if attendance_pct < 65.0:
            risk_factors.append(f"Tỷ lệ chuyên cần quá thấp ({attendance_pct:.0f}% < 65% — nguy cơ cấm thi cuối kỳ)")
            recommendations.append("Đi học đầy đủ tất cả các buổi còn lại và liên hệ giảng viên để xác nhận điều kiện dự thi.")
        elif attendance_pct < 75.0:
            risk_factors.append(f"Tỷ lệ chuyên cần ở mức cảnh báo ({attendance_pct:.0f}%)")
            recommendations.append("Duy trì đi học đầy đủ từ 80% trở lên để tránh mất điểm chuyên cần và không bị cấm thi.")

        if cc_score < 5.0:
            risk_factors.append(f"Điểm chuyên cần thấp ({cc_score:.2f}/10)")
            recommendations.append("Tham gia phát biểu, điểm danh đúng giờ và hoàn thành các bài tập trên lớp để cải thiện điểm chuyên cần.")

        if tx1_score < 5.0:
            risk_factors.append(f"Điểm thường xuyên 1 dưới trung bình ({tx1_score:.2f}/10)")
            recommendations.append("Ôn lại phần kiến thức nửa đầu học kỳ và làm lại các bài tập thường xuyên bị mất điểm.")

        if tx2_score < 5.0:
            risk_factors.append(f"Điểm thường xuyên 2 / Giữa kỳ thấp ({tx2_score:.2f}/10)")
            recommendations.append("Đăng ký học nhóm hoặc buổi phụ đạo cùng trợ giảng để củng cố kiến thức trọng tâm trước kỳ thi.")

        if final_score is not None:
            if final_score < 2.0:
                risk_factors.append(f"Điểm cuối học phần rơi vào ngưỡng điểm liệt ({final_score:.2f}/10 < 2.0)")
            elif final_score < 4.0:
                risk_factors.append(f"Điểm cuối học phần chưa đạt ({final_score:.2f}/10)")

        # Tính điểm cuối kỳ tối thiểu cần đạt để tổng kết >= 4.0 (nếu chưa thi cuối kỳ)
        needed_final = None
        if final_score is None:
            current_part = 0.10 * cc_score + 0.20 * tx1_score + 0.20 * tx2_score
            needed_final = round(max(2.0, (4.0 - current_part) / 0.50), 2)
            if needed_final > 10.0:
                risk_factors.append("Điểm quá trình quá thấp, rất khó đạt tổng kết ≥ 4.0 kể cả khi thi cuối kỳ cao")
            elif needed_final >= 5.0:
                recommendations.append(f"Cần đạt tối thiểu **{needed_final:.2f}/10** ở bài thi cuối học phần để đảm bảo qua môn (≥ 4.0).")
            else:
                recommendations.append(f"Chỉ cần đạt từ **{needed_final:.2f}/10** ở bài thi cuối học phần để qua môn an toàn.")

        if score_10 < 4.5 or attendance_pct < 65.0 or fail_probability >= 60.0 or (final_score is not None and final_score < 2.0):
            risk_level = "Nguy cơ cao"
        elif score_10 < 6.0 or fail_probability >= 30.0:
            risk_level = "Cần theo dõi"
        else:
            risk_level = "An toàn"

        if not recommendations:
            recommendations.append("Kết quả các đầu điểm rất ổn định! Hãy duy trì nhịp ôn tập đều đặn để đạt điểm A/A+.")

        return risk_level, risk_factors, recommendations, needed_final

    def predict(self, attendance_pct, cc_score, tx1_score, tx2_score, final_score=None):
        if self.bundle is None:
            self.load_model()

        att = max(0.0, min(100.0, float(attendance_pct)))
        cc = max(0.0, min(10.0, float(cc_score)))
        tx1 = max(0.0, min(10.0, float(tx1_score)))
        tx2 = max(0.0, min(10.0, float(tx2_score)))

        has_final = final_score is not None and str(final_score).strip() != ""
        if has_final:
            fin = max(0.0, min(10.0, float(final_score)))
            X = np.array([[att, cc, tx1, tx2, fin]])
            pred_total = float(self.bundle["full_total_reg"].predict(X)[0])
            # Kết hợp sát thực tế với công thức trọng số chuẩn ĐH
            formula_total = 0.10 * cc + 0.20 * tx1 + 0.20 * tx2 + 0.50 * fin
            score_10 = round(max(0.0, min(10.0, 0.5 * pred_total + 0.5 * formula_total)), 2)
            ml_fail_prob = float(self.bundle["full_fail_clf"].predict_proba(X)[0][1]) * 100.0
            if att < 65.0 or score_10 < 4.0 or fin < 2.0:
                fail_prob = round(max(ml_fail_prob, 88.0), 1)
            else:
                fail_prob = round(min(ml_fail_prob, 25.0), 1)
            predicted_final_score = round(fin, 2)
            mode = "full"
        else:
            fin = None
            X = np.array([[att, cc, tx1, tx2]])
            predicted_final_score = round(max(0.0, min(10.0, float(self.bundle["early_final_reg"].predict(X)[0]))), 2)
            pred_total = float(self.bundle["early_total_reg"].predict(X)[0])
            score_10 = round(max(0.0, min(10.0, pred_total)), 2)
            fail_prob = round(float(self.bundle["early_fail_clf"].predict_proba(X)[0][1]) * 100.0, 1)
            if att < 65.0:
                fail_prob = max(fail_prob, 85.0)
            mode = "early"

        fail_prob = round(max(1.0, min(99.0, fail_prob)), 1)
        predicted_marks = round(score_10 * 10.0, 2)
        gpa_4, letter_grade, grade_label = db.convert_grade_vn(score_10)
        risk_level, risk_factors, recommendations, needed_final = self.evaluate_risk_and_advice(
            att, cc, tx1, tx2, fin, score_10, fail_prob
        )

        return {
            "mode": mode,
            "predicted_marks": predicted_marks,
            "rounded_marks": int(round(predicted_marks)),
            "score_10": score_10,
            "gpa_4": gpa_4,
            "letter_grade": letter_grade,
            "grade_label": grade_label,
            "predicted_final_score": predicted_final_score,
            "needed_final_score": needed_final,
            "performance_level": "High" if score_10 >= 6.0 else "Low",
            "fail_probability": fail_prob,
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "recommendations": recommendations,
        }

    def generate_improvement_roadmap(self, course_name, attendance_pct, cc_score, tx1_score, tx2_score, final_score=None):
        """
        Bộ máy AI tạo Lộ trình Cải thiện Điểm 4 tuần cá nhân hóa cho môn học bị cảnh báo:
        - Dùng mô hình ML thực chạy mô phỏng đối chứng (Counterfactual) Trước vs Sau.
        - Tính chính xác điểm thi cuối kỳ cần đạt để Qua môn (>=4.0), An toàn (>=5.5) và Khá (>=7.0).
        - Sinh kế hoạch hành động 4 tuần theo đúng kiến thức trọng tâm của môn học & điểm yếu nhất của SV.
        """
        att = max(0.0, min(100.0, float(attendance_pct)))
        cc = max(0.0, min(10.0, float(cc_score)))
        tx1 = max(0.0, min(10.0, float(tx1_score)))
        tx2 = max(0.0, min(10.0, float(tx2_score)))

        before = self.predict(att, cc, tx1, tx2, final_score=final_score)

        # Tìm kịch bản cải thiện tối ưu (Counterfactual AI) để đưa SV về vùng An toàn
        target_att = max(att, 80.0)
        target_cc = max(cc, 7.5)
        target_tx1 = tx1  # TX1 thường đã chốt
        target_tx2 = max(tx2, 6.5) if final_score is None else tx2

        part_now = 0.10 * cc + 0.20 * tx1 + 0.20 * tx2
        part_after = 0.10 * target_cc + 0.20 * target_tx1 + 0.20 * target_tx2

        needed_pass = round(max(2.0, (4.0 - part_now) / 0.50), 2)
        needed_safe = round(max(2.0, (5.5 - part_after) / 0.50), 2)
        needed_good = round(max(2.0, (7.0 - part_after) / 0.50), 2)
        max_possible = round(part_after + 0.50 * 10.0, 2)

        target_final = min(9.5, max(6.0, needed_safe if needed_safe <= 9.5 else 8.0))
        after = self.predict(target_att, target_cc, target_tx1, target_tx2, final_score=target_final)

        # Kho tri thức trọng tâm theo từng môn học đại học
        course_guides = {
            "Học máy": {
                "core_topics": "Hồi quy tuyến tính/Logistic, Cây quyết định, Random Forest, Gradient Boosting, Overfitting & Cross-Validation",
                "practice": "Tự cài đặt lại 3 bài lab scikit-learn (tiền xử lý, train/test split, tính R²/F1-score) và giải thích ý nghĩa từng chỉ số.",
                "exam_focus": "Ôn kỹ bài tập tính tay Entropy/Gini, Confusion Matrix, Precision/Recall và quy trình Pipeline chuẩn hóa dữ liệu.",
            },
            "Cấu trúc dữ liệu & Giải thuật": {
                "core_topics": "Danh sách liên kết, Ngăn xếp/Hàng đợi, Cây nhị phân tìm kiếm (BST/AVL), Đồ thị (BFS/DFS/Dijkstra), Sắp xếp",
                "practice": "Code lại ít nhất 10 bài tập kinh điển (duyệt cây, tìm đường đi ngắn nhất, QuickSort/MergeSort) và phân tích độ phức tạp Big-O.",
                "exam_focus": "Luyện vẽ trạng thái cây/đồ thị từng bước và viết mã giả rõ ràng cho các thuật toán tìm kiếm & sắp xếp.",
            },
            "Cơ sở dữ liệu": {
                "core_topics": "Mô hình ER, Chuẩn hóa (1NF, 2NF, 3NF, BCNF), Đại số quan hệ, Truy vấn SQL (JOIN, GROUP BY, Subquery), Giao dịch ACID",
                "practice": "Thực hành viết 20 câu truy vấn SQL tổng hợp trên SQLite/MySQL và chuyển đổi 3 sơ đồ ERD sang lược đồ quan hệ chuẩn 3NF.",
                "exam_focus": "Nắm chắc bài toán tìm khóa chính/bao đóng tập thuộc tính, tách bảng đạt chuẩn 3NF và tối ưu truy vấn SQL.",
            },
            "Mạng máy tính": {
                "core_topics": "Mô hình OSI & TCP/IP, Chia địa chỉ IP/Subnetting, Định tuyến (RIP/OSPF), Giao thức TCP/UDP, HTTP/DNS",
                "practice": "Làm nhuần nhuyễn 15 bài tập chia mạng con (VLSM/CIDR) và mô phỏng gói tin trên Cisco Packet Tracer / Wireshark.",
                "exam_focus": "Ôn kỹ quy trình bắt tay 3 bước TCP, bảng định tuyến, kiểm soát tắc nghẽn và bài toán tính dải địa chỉ IP.",
            },
            "Lập trình Web": {
                "core_topics": "HTML5/CSS3 Responsive, JavaScript ES6/DOM/Fetch API, Kiến trúc REST API, Xác thực phiên & Kết nối CSDL",
                "practice": "Xây dựng hoàn chỉnh 1 ứng dụng CRUD nhỏ (Frontend + API Backend + Database) để hiểu trọn luồng Request–Response.",
                "exam_focus": "Nắm vững vòng đời HTTP (GET/POST/PUT/DELETE), xử lý bất đồng bộ async/await và bảo mật cơ bản (SQL Injection, XSS).",
            },
            "Xác suất thống kê": {
                "core_topics": "Xác suất có điều kiện & Công thức Bayes, Biến ngẫu nhiên (Nhị thức, Chuẩn, Poisson), Ước lượng khoảng, Kiểm định giả thuyết",
                "practice": "Giải lại tối thiểu 5 dạng bài tập mẫu mỗi chương, lập bảng tra nhanh phân phối Chuẩn (Z) và Student (t).",
                "exam_focus": "Luyện kỹ bước đặt giả thuyết H0/H1, tính thống kê kiểm định và đọc đúng miền bác bỏ để tránh mất điểm trình bày.",
            },
        }
        guide = course_guides.get(course_name, {
            "core_topics": f"Hệ thống hóa toàn bộ chương trọng tâm, định nghĩa cốt lõi và dạng bài tập mẫu của môn {course_name}",
            "practice": f"Hoàn thành lại các bài tập thực hành/bài tập lớn và tổng hợp sổ tay lỗi sai thường gặp của môn {course_name}.",
            "exam_focus": f"Giải tối thiểu 3 đề thi các năm trước của môn {course_name} dưới áp lực thời gian thật.",
        })

        # Xác định điểm nghẽn ưu tiên số 1
        bottlenecks = []
        if att < 65.0:
            bottlenecks.append("Chuyên cần dưới 65% (nguy cơ bị cấm thi — ưu tiên xử lý số 1)")
        elif att < 75.0:
            bottlenecks.append(f"Chuyên cần còn thấp ({att:.0f}%, cần đẩy lên ≥ 80%)")
        if cc < 6.0:
            bottlenecks.append(f"Điểm chuyên cần thấp ({cc:.2f}/10)")
        if tx1 < 5.0:
            bottlenecks.append(f"Điểm thường xuyên 1 yếu ({tx1:.2f}/10 — hổng kiến thức nền)")
        if tx2 < 5.0:
            bottlenecks.append(f"Điểm thường xuyên 2 / Giữa kỳ thấp ({tx2:.2f}/10)")
        if not bottlenecks:
            bottlenecks.append("Cần nâng điểm thi cuối học phần để thoát vùng cảnh báo")

        # Sinh lộ trình 4 tuần cụ thể
        week1_tasks = [
            f"Gặp giảng viên / cố vấn học tập môn {course_name} để chốt lại các nội dung bị hổng.",
            f"Ôn tập lại kiến thức nền tảng: {guide['core_topics']}.",
        ]
        if att < 75.0:
            week1_tasks.insert(0, f"KHẨN CẤP: Đi học đủ 100% các buổi còn lại để kéo chuyên cần từ {att:.0f}% lên ≥ {target_att:.0f}% (tránh bị cấm thi).")

        roadmap_weeks = [
            {
                "week": "Tuần 1 — Chặn đà tụt & Vá lỗ hổng nền tảng",
                "goal": f"Đưa chuyên cần lên ≥ {target_att:.0f}% và nắm chắc lý thuyết cốt lõi",
                "hours_per_week": "6 – 8 giờ/tuần",
                "tasks": week1_tasks,
            },
            {
                "week": "Tuần 2 — Thực hành & Bài tập trọng tâm",
                "goal": f"Thành thạo các dạng bài tập xuất hiện nhiều trong đề thi môn {course_name}",
                "hours_per_week": "8 – 10 giờ/tuần",
                "tasks": [
                    guide["practice"],
                    "Tham gia buổi phụ đạo / học nhóm cùng bạn đạt loại Giỏi (≥ 8.0) để chữa trực tiếp các bài sai.",
                    "Ghi chú lại bảng công thức / lỗi sai hay mắc phải thành 1 trang tóm tắt (Cheat Sheet).",
                ],
            },
            {
                "week": "Tuần 3 — Luyện đề & Nâng điểm quá trình",
                "goal": f"Đạt tối thiểu {target_final:.1f}/10 ở các bài thi thử",
                "hours_per_week": "8 – 10 giờ/tuần",
                "tasks": [
                    guide["exam_focus"],
                    "Xin làm bài tập cộng điểm / bài kiểm tra cải thiện (nếu giảng viên cho phép) để nâng điểm quá trình.",
                    "Tự bấm giờ giải 2 đề thi mẫu từ đầu đến cuối, chấm điểm nghiêm túc và sửa triệt để câu mất điểm.",
                ],
            },
            {
                "week": "Tuần 4 — Tổng duyệt & Chốt điểm cuối kỳ",
                "goal": f"Thi cuối kỳ đạt ≥ {needed_pass:.1f}/10 (qua môn) — mục tiêu an toàn {target_final:.1f}/10",
                "hours_per_week": "6 – 8 giờ/tuần",
                "tasks": [
                    "Rà soát lại Cheat Sheet tóm tắt, chỉ ôn trọng tâm không học lan man.",
                    "Đảm bảo chiến thuật làm bài thi: làm chắc các câu cơ bản lấy ≥ 5.0 điểm trước khi làm câu nâng cao.",
                    "Ngủ đủ giấc trước ngày thi và kiểm tra lại lịch thi, phòng thi trên Cổng Sinh viên.",
                ],
            },
        ]

        return {
            "course_name": course_name,
            "bottlenecks": bottlenecks,
            "targets": {
                "needed_pass_final": needed_pass,
                "needed_safe_final": needed_safe,
                "needed_good_final": needed_good,
                "max_possible_score_10": max_possible,
                "recommended_att_pct": target_att,
                "recommended_final_score": target_final,
            },
            "before": {
                "score_10": before["score_10"],
                "letter_grade": before["letter_grade"],
                "fail_probability": before["fail_probability"],
                "risk_level": before["risk_level"],
            },
            "after": {
                "score_10": after["score_10"],
                "letter_grade": after["letter_grade"],
                "fail_probability": after["fail_probability"],
                "risk_level": after["risk_level"],
            },
            "roadmap_weeks": roadmap_weeks,
        }


# ═══════════════════════════════════════════════════════════════════════════
#  KHỞI TẠO FLASK APP & DATABASE
# ═══════════════════════════════════════════════════════════════════════════

app = Flask(__name__)
model_handler = MLModelHandler()


def ensure_initialized():
    db.init_db()
    if model_handler.bundle is None:
        model_handler.load_model()
    db.seed_sample_data_if_empty(model_handler.predict)


@app.before_request
def initialize():
    if model_handler.bundle is None:
        ensure_initialized()


# ═══════════════════════════════════════════════════════════════════════════
#  API ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "EduPortal AI - University Grade Prediction & Early Warning API",
        "model_loaded": model_handler.bundle is not None,
    }), 200


@app.route("/api/model-info", methods=["GET"])
def model_info_endpoint():
    return jsonify({"success": True, "metrics": model_handler.get_model_info()}), 200


@app.route("/api/train", methods=["POST"])
def train_model_endpoint():
    success = model_handler.train_model()
    if success:
        return jsonify({
            "success": True,
            "message": "Huấn luyện lại mô hình AI thành công!",
            "metrics": model_handler.get_model_info(),
        }), 200
    return jsonify({"success": False, "error": "Huấn luyện mô hình thất bại"}), 500


@app.route("/api/dashboard", methods=["GET"])
def dashboard_endpoint():
    return jsonify({"success": True, "data": db.get_dashboard_summary()}), 200


@app.route("/api/students/next-id", methods=["GET"])
def next_student_id_endpoint():
    return jsonify({"success": True, "next_id": db.generate_next_student_id()}), 200


@app.route("/api/students", methods=["GET", "POST"])
def students_endpoint():
    if request.method == "GET":
        return jsonify({"success": True, "students": db.get_all_students()}), 200

    data = request.get_json() or {}
    required = ["full_name", "department", "class_name", "academic_year"]
    missing = [f for f in required if not str(data.get(f, "")).strip()]
    if missing:
        return jsonify({"success": False, "error": f"Thiếu thông tin: {', '.join(missing)}"}), 400

    raw_sid = str(data.get("student_id", "")).strip()
    student_id = raw_sid if raw_sid else db.generate_next_student_id()

    sid = db.upsert_student(
        student_id=student_id,
        full_name=data["full_name"],
        department=data["department"],
        class_name=data["class_name"],
        academic_year=data["academic_year"],
        email=data.get("email", ""),
        advisor_name=data.get("advisor_name", "ThS. Nguyễn Minh Tuấn"),
    )
    return jsonify({"success": True, "student_id": sid, "message": f"Đã lưu hồ sơ sinh viên ({sid})"}), 201


@app.route("/api/predict", methods=["POST"])
def predict_endpoint():
    try:
        data = request.get_json() or {}
        required_fields = ["attendance_pct", "cc_score", "tx1_score", "tx2_score"]
        missing = [f for f in required_fields if f not in data]
        if missing:
            return jsonify({"success": False, "error": f"Thiếu đầu điểm: {', '.join(missing)}"}), 400

        final_score = data.get("final_score")
        result = model_handler.predict(
            attendance_pct=data["attendance_pct"],
            cc_score=data["cc_score"],
            tx1_score=data["tx1_score"],
            tx2_score=data["tx2_score"],
            final_score=final_score,
        )

        prediction_id = None
        alert_id = None
        if data.get("save_record", False) and data.get("student_id"):
            sid = db.upsert_student(
                student_id=data["student_id"],
                full_name=data.get("full_name") or data["student_id"],
                department=data.get("department", "Công nghệ thông tin"),
                class_name=data.get("class_name", "CNTT-K22A"),
                academic_year=data.get("academic_year", "Năm 3"),
            )
            features = {
                "attendance_pct": float(data["attendance_pct"]),
                "cc_score": float(data["cc_score"]),
                "tx1_score": float(data["tx1_score"]),
                "tx2_score": float(data["tx2_score"]),
                "final_score": float(final_score) if final_score not in (None, "") else None,
            }
            prediction_id, alert_id = db.save_prediction_and_alert(
                student_id=sid,
                course_name=data.get("course_name", "Học máy"),
                features=features,
                result=result,
            )

        return jsonify({
            "success": True,
            **result,
            "prediction_id": prediction_id,
            "alert_id": alert_id,
            "message": "Dự báo thành công",
        }), 200
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Lỗi server: {str(e)}"}), 500


@app.route("/api/simulate", methods=["POST"])
def simulate_endpoint():
    try:
        data = request.get_json() or {}
        result = model_handler.predict(
            attendance_pct=data["attendance_pct"],
            cc_score=data["cc_score"],
            tx1_score=data["tx1_score"],
            tx2_score=data["tx2_score"],
            final_score=data.get("final_score"),
        )
        return jsonify({"success": True, **result}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/predict-batch", methods=["POST"])
def predict_batch_endpoint():
    try:
        data = request.get_json() or {}
        rows = data.get("rows", [])
        save_records = bool(data.get("save_records", False))

        if not rows:
            return jsonify({"success": False, "error": "Danh sách sinh viên trống"}), 400

        results = []
        for idx, row in enumerate(rows):
            fin = row.get("final_score")
            if fin == "" or (isinstance(fin, float) and math.isnan(fin)):
                fin = None

            pred = model_handler.predict(
                attendance_pct=row["attendance_pct"],
                cc_score=row["cc_score"],
                tx1_score=row["tx1_score"],
                tx2_score=row["tx2_score"],
                final_score=fin,
            )

            sid = str(row.get("student_id") or f"SV{idx + 1:03d}").strip().upper()
            full_name = str(row.get("full_name") or sid).strip()
            course_name = str(row.get("course_name") or "Học máy").strip()
            dept = str(row.get("department") or "Công nghệ thông tin").strip()
            cls_name = str(row.get("class_name") or "CNTT-K22A").strip()
            year = str(row.get("academic_year") or "Năm 3").strip()

            if save_records:
                db.upsert_student(sid, full_name, dept, cls_name, year)
                features = {
                    "attendance_pct": float(row["attendance_pct"]),
                    "cc_score": float(row["cc_score"]),
                    "tx1_score": float(row["tx1_score"]),
                    "tx2_score": float(row["tx2_score"]),
                    "final_score": float(fin) if fin is not None else None,
                }
                db.save_prediction_and_alert(sid, course_name, features, pred)

            results.append({
                "student_id": sid,
                "full_name": full_name,
                "department": dept,
                "class_name": cls_name,
                "course_name": course_name,
                "attendance_pct": float(row["attendance_pct"]),
                "cc_score": float(row["cc_score"]),
                "tx1_score": float(row["tx1_score"]),
                "tx2_score": float(row["tx2_score"]),
                "final_score": float(fin) if fin is not None else None,
                **pred,
            })

        return jsonify({
            "success": True,
            "summary": {
                "total": len(results),
                "high_risk": sum(1 for r in results if r["risk_level"] == "Nguy cơ cao"),
                "watch_risk": sum(1 for r in results if r["risk_level"] == "Cần theo dõi"),
                "safe": sum(1 for r in results if r["risk_level"] == "An toàn"),
            },
            "results": results,
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": f"Lỗi dự báo hàng loạt: {str(e)}"}), 400


@app.route("/api/alerts", methods=["GET"])
def alerts_list_endpoint():
    status = request.args.get("status")
    risk_level = request.args.get("risk_level")
    return jsonify({"success": True, "alerts": db.get_alerts(status=status, risk_level=risk_level)}), 200


@app.route("/api/ai-roadmap", methods=["POST"])
def ai_roadmap_endpoint():
    """Tạo lộ trình AI cải thiện điểm 4 tuần cho bất kỳ môn học nào"""
    try:
        data = request.get_json() or {}
        roadmap = model_handler.generate_improvement_roadmap(
            course_name=data.get("course_name", "Học máy"),
            attendance_pct=data.get("attendance_pct", 65),
            cc_score=data.get("cc_score", 5.5),
            tx1_score=data.get("tx1_score", 4.5),
            tx2_score=data.get("tx2_score", 4.5),
            final_score=data.get("final_score"),
        )
        return jsonify({"success": True, "roadmap": roadmap}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/alerts/<int:alert_id>/roadmap", methods=["GET"])
def alert_roadmap_endpoint(alert_id):
    """Tạo lộ trình AI cải thiện điểm trực tiếp từ 1 phiếu cảnh báo sớm"""
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.*, p.attendance_pct, p.cc_score, p.tx1_score, p.tx2_score, p.final_score
        FROM alerts a
        LEFT JOIN predictions p ON p.id = a.prediction_id
        WHERE a.id = ?
    """, (alert_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return jsonify({"success": False, "error": "Không tìm thấy phiếu cảnh báo"}), 404

    r = dict(row)
    att = r["attendance_pct"] if r.get("attendance_pct") is not None else 60.0
    cc = r["cc_score"] if r.get("cc_score") is not None else round(att / 10.0, 2)
    tx1 = r["tx1_score"] if r.get("tx1_score") is not None else round((r["predicted_marks"] / 10.0), 2)
    tx2 = r["tx2_score"] if r.get("tx2_score") is not None else round((r["predicted_marks"] / 10.0), 2)

    roadmap = model_handler.generate_improvement_roadmap(
        course_name=r["course_name"],
        attendance_pct=att,
        cc_score=cc,
        tx1_score=tx1,
        tx2_score=tx2,
        final_score=r.get("final_score"),
    )
    return jsonify({"success": True, "roadmap": roadmap}), 200


@app.route("/api/alerts/<int:alert_id>", methods=["PATCH"])
def alert_update_endpoint(alert_id):
    data = request.get_json() or {}
    status = data.get("status")
    advisor_note = data.get("advisor_note", "")
    if status not in ("Mới", "Đang hỗ trợ", "Đã xử lý"):
        return jsonify({"success": False, "error": "Trạng thái không hợp lệ"}), 400

    ok = db.update_alert_status(alert_id, status, advisor_note)
    if not ok:
        return jsonify({"success": False, "error": "Không tìm thấy cảnh báo"}), 404
    return jsonify({"success": True, "message": "Đã cập nhật trạng thái cảnh báo"}), 200


@app.route("/api/history", methods=["GET"])
def history_endpoint():
    student_id = request.args.get("student_id")
    limit = int(request.args.get("limit", 100))
    return jsonify({"success": True, "history": db.get_predictions(student_id=student_id, limit=limit)}), 200


@app.route("/api/courses", methods=["GET", "POST"])
def courses_endpoint():
    if request.method == "GET":
        semester = request.args.get("semester")
        return jsonify({"success": True, "courses": db.get_all_courses(semester=semester)}), 200

    data = request.get_json() or {}
    required = [
        "course_code", "course_name", "lecturer", "room",
        "day_of_week", "time_slot", "start_date", "end_date", "exam_date"
    ]
    missing = [f for f in required if not str(data.get(f, "")).strip()]
    if missing:
        return jsonify({"success": False, "error": f"Thiếu thông tin học phần: {', '.join(missing)}"}), 400

    code = db.upsert_course(
        course_code=data["course_code"],
        course_name=data["course_name"],
        semester=data.get("semester", "HK1 2026-2027"),
        credits=data.get("credits", 3),
        lecturer=data["lecturer"],
        room=data["room"],
        day_of_week=data["day_of_week"],
        time_slot=data["time_slot"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        exam_date=data["exam_date"],
        total_sessions=data.get("total_sessions", 15),
        department=data.get("department", "Công nghệ thông tin"),
    )
    return jsonify({"success": True, "course_code": code, "message": "Đã lưu học phần & lịch học"}), 201


@app.route("/api/enroll", methods=["POST"])
def enroll_endpoint():
    data = request.get_json() or {}
    sid = data.get("student_id")
    code = data.get("course_code")
    if not sid or not code:
        return jsonify({"success": False, "error": "Cần cung cấp student_id và course_code"}), 400
    res = db.upsert_enrollment(
        student_id=sid,
        course_code=code,
        attended_sessions=data.get("attended_sessions", 12),
        cc_score=data.get("cc_score"),
        bt_score=data.get("bt_score"),
        midterm_score=data.get("midterm_score"),
        final_score=data.get("final_score"),
    )
    return jsonify({"success": True, "enrollment": res}), 201


@app.route("/api/gradebook/<course_code>", methods=["GET", "POST"])
def gradebook_endpoint(course_code):
    if request.method == "GET":
        rows = db.get_course_gradebook(course_code)
        return jsonify({"success": True, "rows": rows}), 200

    data = request.get_json() or {}
    rows = data.get("rows", [])
    run_ai_scan = bool(data.get("run_ai_scan", True))
    course_name = data.get("course_name", course_code)

    updated = []
    alerts_created = 0
    for r in rows:
        saved = db.upsert_enrollment(
            student_id=r["student_id"],
            course_code=course_code,
            attended_sessions=r.get("attended_sessions", 12),
            cc_score=r.get("cc_score"),
            bt_score=r.get("bt_score"),
            midterm_score=r.get("midterm_score"),
            final_score=r.get("final_score"),
        )
        updated.append(saved)

        if run_ai_scan:
            att = saved["attendance_pct"]
            cc = float(r["cc_score"]) if r.get("cc_score") not in (None, "") else round(att / 10.0, 2)
            tx1 = float(r["bt_score"]) if r.get("bt_score") not in (None, "") else 5.0
            tx2 = float(r["midterm_score"]) if r.get("midterm_score") not in (None, "") else 5.0
            fin = float(r["final_score"]) if r.get("final_score") not in (None, "") else None

            pred = model_handler.predict(
                attendance_pct=att,
                cc_score=cc,
                tx1_score=tx1,
                tx2_score=tx2,
                final_score=fin,
            )
            features = {
                "attendance_pct": att,
                "cc_score": cc,
                "tx1_score": tx1,
                "tx2_score": tx2,
                "final_score": fin,
            }
            _, aid = db.save_prediction_and_alert(r["student_id"], course_name, features, pred)
            if aid:
                alerts_created += 1

    return jsonify({
        "success": True,
        "updated_count": len(updated),
        "alerts_created": alerts_created,
        "message": f"Đã lưu bảng điểm cho {len(updated)} sinh viên (AI phát hiện {alerts_created} cảnh báo sớm)",
    }), 200


@app.route("/api/student-portal/<student_id>", methods=["GET"])
def student_portal_endpoint(student_id):
    data = db.get_student_portal_data(student_id)
    if not data:
        return jsonify({"success": False, "error": "Không tìm thấy sinh viên"}), 404
    return jsonify({"success": True, "data": data}), 200


@app.route("/api/announcements", methods=["GET", "POST"])
def announcements_endpoint():
    if request.method == "GET":
        return jsonify({"success": True, "announcements": db.get_announcements()}), 200

    data = request.get_json() or {}
    if not str(data.get("title", "")).strip() or not str(data.get("content", "")).strip():
        return jsonify({"success": False, "error": "Cần nhập tiêu đề và nội dung thông báo"}), 400
    aid = db.create_announcement(
        title=data["title"],
        content=data["content"],
        category=data.get("category", "Học vụ"),
        author=data.get("author", "Phòng Đào tạo"),
        is_important=bool(data.get("is_important", False)),
    )
    return jsonify({"success": True, "id": aid, "message": "Đã đăng thông báo mới"}), 201


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("🚀 EduPortal AI - Cổng Đào tạo Đại học & Cảnh báo Sớm Rớt môn")
    print("=" * 70)
    ensure_initialized()
    print("✅ Cơ sở dữ liệu SQLite & Mô hình AI đã sẵn sàng!")
    print("📍 API đang chạy tại: http://127.0.0.1:5000")
    print("=" * 70 + "\n")
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
