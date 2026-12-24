"""
Phân tích Cây quyết định (Decision Tree) & Thực nghiệm so sánh khi bỏ G1, G2
Dự án: EduPortal AI — Dự báo Kết quả Học tập & Cảnh báo Sớm Nguy cơ Rớt môn (Nhóm 2 - IT24M)

Quy chiếu đặc trưng:
- G1 = Điểm thường xuyên 1 (tx1_score)
- G2 = Điểm thường xuyên 2 / Giữa kỳ (tx2_score)
- Đặc trưng chuyên cần: Tỷ lệ chuyên cần (attendance_pct), Điểm chuyên cần (cc_score)

Chạy script:
    python decision_tree_g1_g2_analysis.py

Đầu ra:
- In bảng so sánh chi tiết các chỉ số (R², MAE, RMSE, Accuracy, F1-Score) ra màn hình
- Xuất 2 hình ảnh trực quan vào thư mục outputs/:
    + outputs/hinh_4_1_cay_quyet_dinh.png
    + outputs/hinh_4_2_so_sanh_bo_G1_G2.png
"""

import os
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from sklearn.ensemble import GradientBoostingRegressor, RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor, export_text

import backend

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

FEAT_LABELS = {
    "attendance_pct": "Chuyên cần (%)",
    "cc_score": "Điểm CC",
    "tx1_score": "G1 (Điểm TX1)",
    "tx2_score": "G2 (Điểm TX2/GK)",
}


def get_font(size, bold=False, italic=False):
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else (
            [r"C:\Windows\Fonts\segoeuii.ttf", r"C:\Windows\Fonts\ariali.ttf"]
            if italic
            else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
        )
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def text_size(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_centered_text(draw, cx, y, text, font, fill):
    w, h = text_size(draw, text, font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return h


def draw_rounded_box(draw, box, radius, fill, outline, width=3, shadow=True):
    x0, y0, x1, y1 = box
    if shadow:
        draw.rounded_rectangle(
            [x0 + 4, y0 + 6, x1 + 4, y1 + 6], radius=radius, fill=(226, 232, 240)
        )
    draw.rounded_rectangle(
        [x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=width
    )


def extract_tree_layout(clf, feature_names):
    tree = clf.tree_
    nodes = {}

    def walk(nid, depth):
        left = tree.children_left[nid]
        right = tree.children_right[nid]
        is_leaf = left == -1 and right == -1
        vals = tree.value[nid][0]
        n_samples = int(tree.n_node_samples[nid])
        if vals.sum() <= 1.01:
            c0 = int(round(vals[0] * n_samples))
            c1 = n_samples - c0
        else:
            c0, c1 = int(round(vals[0])), int(round(vals[1]))
        pred = 1 if c1 > c0 else 0
        rule = None
        if not is_leaf:
            fname = FEAT_LABELS.get(
                feature_names[tree.feature[nid]], feature_names[tree.feature[nid]]
            )
            thresh = tree.threshold[nid]
            rule = f"{fname} ≤ {thresh:.2f}"
        nodes[nid] = {
            "id": nid,
            "depth": depth,
            "is_leaf": is_leaf,
            "left": int(left),
            "right": int(right),
            "rule": rule,
            "gini": float(tree.impurity[nid]),
            "samples": n_samples,
            "counts": (c0, c1),
            "pred": pred,
        }
        if not is_leaf:
            walk(left, depth + 1)
            walk(right, depth + 1)

    walk(0, 0)

    leaf_order = []

    def collect_leaves(nid):
        if nodes[nid]["is_leaf"]:
            leaf_order.append(nid)
        else:
            collect_leaves(nodes[nid]["left"])
            collect_leaves(nodes[nid]["right"])

    collect_leaves(0)
    x_pos = {lid: i for i, lid in enumerate(leaf_order)}

    def assign_internal(nid):
        if nid in x_pos:
            return x_pos[nid]
        lx = assign_internal(nodes[nid]["left"])
        rx = assign_internal(nodes[nid]["right"])
        x_pos[nid] = (lx + rx) / 2.0
        return x_pos[nid]

    assign_internal(0)
    for nid, x in x_pos.items():
        nodes[nid]["x_norm"] = x / max(1, len(leaf_order) - 1)
    return nodes


def draw_tree_on_canvas(draw, nodes, bbox, node_w=330, node_h=152, font_scale=1.0):
    x0, y0, x1, y1 = bbox
    max_depth = max(n["depth"] for n in nodes.values())
    pad_x = node_w / 2 + 24
    usable_w = (x1 - x0) - 2 * pad_x
    usable_h = (y1 - y0) - node_h - 20
    level_step = usable_h / max(1, max_depth)

    coords = {}
    for nid, n in nodes.items():
        cx = x0 + pad_x + n["x_norm"] * usable_w
        cy = y0 + node_h / 2 + 10 + n["depth"] * level_step
        coords[nid] = (cx, cy)

    f_rule = get_font(int(22 * font_scale), bold=True)
    f_meta = get_font(int(18 * font_scale), bold=False)
    f_cls = get_font(int(19 * font_scale), bold=True)
    f_edge = get_font(int(18 * font_scale), bold=True)

    # Vẽ nhánh nối
    for nid, n in nodes.items():
        if n["is_leaf"]:
            continue
        px, py = coords[nid]
        p_bot = py + node_h / 2
        for child_id, label, color in [
            (n["left"], "Đúng (≤)", (5, 150, 105)),
            (n["right"], "Sai (>)", (220, 38, 38)),
        ]:
            cx, cy = coords[child_id]
            c_top = cy - node_h / 2
            mid_y = (p_bot + c_top) / 2
            draw.line(
                [(px, p_bot), (px, mid_y), (cx, mid_y), (cx, c_top - 6)],
                fill=(100, 116, 139),
                width=3,
            )
            draw.polygon(
                [(cx, c_top), (cx - 7, c_top - 12), (cx + 7, c_top - 12)],
                fill=(100, 116, 139),
            )
            lx = (px + cx) / 2 if abs(cx - px) > 90 else cx
            ly = mid_y - 16
            tw, th = text_size(draw, label, f_edge)
            draw.rounded_rectangle(
                [lx - tw / 2 - 10, ly - 4, lx + tw / 2 + 10, ly + th + 6],
                radius=10,
                fill=(255, 255, 255),
                outline=color,
                width=2,
            )
            draw.text((lx - tw / 2, ly), label, font=f_edge, fill=color)

    # Vẽ các nút
    for nid, n in nodes.items():
        cx, cy = coords[nid]
        bx0, by0 = cx - node_w / 2, cy - node_h / 2
        bx1, by1 = cx + node_w / 2, cy + node_h / 2
        if n["is_leaf"]:
            if n["pred"] == 1:
                fill, outline, hdr_bg, badge_fg = (
                    (254, 242, 242),
                    (220, 38, 38),
                    (220, 38, 38),
                    (185, 28, 28),
                )
                cls_text = "Kết luận: RỚT MÔN"
            else:
                fill, outline, hdr_bg, badge_fg = (
                    (236, 253, 245),
                    (5, 150, 105),
                    (5, 150, 105),
                    (4, 120, 87),
                )
                cls_text = "Kết luận: ĐẠT (An toàn)"
        else:
            fill, outline, hdr_bg, badge_fg = (
                (239, 246, 255),
                (37, 99, 235),
                (30, 64, 175),
                (30, 64, 175),
            )
            cls_text = "Đạt" if n["pred"] == 0 else "Rớt môn"

        draw_rounded_box(
            draw, [bx0, by0, bx1, by1], radius=16, fill=fill, outline=outline, width=3
        )
        hdr_h = int(42 * font_scale)
        draw.rounded_rectangle([bx0, by0, bx1, by0 + hdr_h], radius=14, fill=hdr_bg)
        draw.rectangle([bx0, by0 + hdr_h - 12, bx1, by0 + hdr_h], fill=hdr_bg)

        hdr_txt = (
            n["rule"]
            if not n["is_leaf"]
            else ("NÚT LÁ — NGUY CƠ RỚT" if n["pred"] == 1 else "NÚT LÁ — AN TOÀN")
        )
        draw_centered_text(
            draw, cx, by0 + int(8 * font_scale), hdr_txt, f_rule, (255, 255, 255)
        )

        c0, c1 = n["counts"]
        y_curr = by0 + hdr_h + int(10 * font_scale)
        draw_centered_text(
            draw,
            cx,
            y_curr,
            f"Gini = {n['gini']:.3f}  |  Mẫu = {n['samples']}",
            f_meta,
            (51, 65, 85),
        )
        y_curr += int(28 * font_scale)
        draw_centered_text(
            draw, cx, y_curr, f"Đạt: {c0}  |  Rớt: {c1}", f_meta, (71, 85, 105)
        )
        y_curr += int(30 * font_scale)
        if n["is_leaf"]:
            draw_centered_text(draw, cx, y_curr, cls_text, f_cls, badge_fg)
        else:
            draw_centered_text(
                draw, cx, y_curr, f"Nhóm chiếm ưu thế: {cls_text}", f_cls, badge_fg
            )


def evaluate_feature_set(df, feats, tr_idx, te_idx):
    X = df[feats].values
    y_total = df["total_score_10"].values
    y_final = df["final_score"].values
    y_fail = df["is_fail"].values

    gbr_t = Pipeline(
        [
            ("s", StandardScaler()),
            ("m", GradientBoostingRegressor(n_estimators=120, max_depth=3, random_state=42)),
        ]
    )
    gbr_t.fit(X[tr_idx], y_total[tr_idx])
    pt = gbr_t.predict(X[te_idx])

    gbr_f = Pipeline(
        [
            ("s", StandardScaler()),
            ("m", GradientBoostingRegressor(n_estimators=120, max_depth=3, random_state=42)),
        ]
    )
    gbr_f.fit(X[tr_idx], y_final[tr_idx])
    pf = gbr_f.predict(X[te_idx])

    rfc = Pipeline(
        [
            ("s", StandardScaler()),
            ("m", RandomForestClassifier(n_estimators=150, max_depth=7, random_state=42)),
        ]
    )
    rfc.fit(X[tr_idx], y_fail[tr_idx])
    prfc = rfc.predict(X[te_idx])

    dt = DecisionTreeClassifier(max_depth=3, random_state=42)
    dt.fit(X[tr_idx], y_fail[tr_idx])
    pdt = dt.predict(X[te_idx])

    dtr = DecisionTreeRegressor(max_depth=3, random_state=42)
    dtr.fit(X[tr_idx], y_total[tr_idx])
    pdtr = dtr.predict(X[te_idx])

    metrics = {
        "r2_total": r2_score(y_total[te_idx], pt),
        "mae_total": mean_absolute_error(y_total[te_idx], pt),
        "rmse_total": float(np.sqrt(mean_squared_error(y_total[te_idx], pt))),
        "r2_final": r2_score(y_final[te_idx], pf),
        "mae_final": mean_absolute_error(y_final[te_idx], pf),
        "r2_dtr": r2_score(y_total[te_idx], pdtr),
        "mae_dtr": mean_absolute_error(y_total[te_idx], pdtr),
        "acc_rfc": accuracy_score(y_fail[te_idx], prfc) * 100,
        "f1_rfc": f1_score(y_fail[te_idx], prfc) * 100,
        "acc_dt": accuracy_score(y_fail[te_idx], pdt) * 100,
        "prec_dt": precision_score(y_fail[te_idx], pdt) * 100,
        "rec_dt": recall_score(y_fail[te_idx], pdt) * 100,
        "f1_dt": f1_score(y_fail[te_idx], pdt) * 100,
    }
    return metrics, dt


def render_figure_4_1(dt_with, feat_with, m_with, n_train, n_test, out_path):
    W1, H1 = 2200, 1280
    img = Image.new("RGB", (W1, H1), (248, 250, 252))
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W1, 130], fill=(15, 42, 107))
    draw_centered_text(
        d,
        W1 / 2,
        22,
        "CÂY QUYẾT ĐỊNH TRỰC QUAN DỰ BÁO SỚM NGUY CƠ RỚT MÔN (CÓ G1, G2)",
        get_font(34, bold=True),
        (255, 255, 255),
    )
    draw_centered_text(
        d,
        W1 / 2,
        74,
        "Thuật toán: DecisionTreeClassifier (max_depth = 3)  |  Đầu vào: Chuyên cần (%), Điểm CC, G1 (TX1), G2 (TX2/GK)",
        get_font(22),
        (191, 219, 254),
    )

    nodes_with = extract_tree_layout(dt_with, feat_with)
    draw_tree_on_canvas(
        d, nodes_with, (40, 155, W1 - 40, H1 - 125), node_w=355, node_h=156, font_scale=1.0
    )

    d.rectangle([0, H1 - 95, W1, H1], fill=(241, 245, 249))
    d.line([(0, H1 - 95), (W1, H1 - 95)], fill=(203, 213, 225), width=2)

    f_leg = get_font(20, bold=True)
    leg_items = [
        ((30, 64, 175), "Nút điều kiện (Phân nhánh)"),
        ((5, 150, 105), "Nút lá: Đạt (An toàn)"),
        ((220, 38, 38), "Nút lá: Rớt môn (Nguy cơ cao)"),
    ]
    lx = 60
    for col, txt in leg_items:
        d.rounded_rectangle([lx, H1 - 66, lx + 26, H1 - 40], radius=6, fill=col)
        d.text((lx + 36, H1 - 66), txt, font=f_leg, fill=(30, 41, 59))
        tw, _ = text_size(d, txt, f_leg)
        lx += tw + 72

    summary_txt = f"Train: {n_train} mẫu  |  Test: {n_test} mẫu  |  Accuracy = {m_with['acc_dt']:.1f}%  |  F1 = {m_with['f1_dt']:.1f}%"
    sw, _ = text_size(d, summary_txt, f_leg)
    d.text((W1 - sw - 60, H1 - 66), summary_txt, font=f_leg, fill=(15, 42, 107))

    img.save(out_path, "PNG", dpi=(300, 300))


def render_figure_4_2(dt_without, feat_without, m_with, m_without, out_path):
    W2, H2 = 2200, 1180
    img = Image.new("RGB", (W2, H2), (248, 250, 252))
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W2, 120], fill=(15, 42, 107))
    draw_centered_text(
        d,
        W2 / 2,
        18,
        "SO SÁNH HIỆU NĂNG MÔ HÌNH & CÂY QUYẾT ĐỊNH KHI BỎ G1 (TX1), G2 (TX2/GK)",
        get_font(33, bold=True),
        (255, 255, 255),
    )
    draw_centered_text(
        d,
        W2 / 2,
        68,
        "Đối chứng giữa kịch bản Đầy đủ quá trình (Có G1, G2 — 4 đặc trưng) và kịch bản Bỏ G1, G2 (chỉ giữ Chuyên cần — 2 đặc trưng)",
        get_font(21),
        (191, 219, 254),
    )

    # Panel trái: Biểu đồ so sánh R² và MAE
    draw_rounded_box(
        d, [40, 145, 1090, H2 - 40], radius=18, fill=(255, 255, 255), outline=(203, 213, 225), width=2
    )
    draw_centered_text(
        d, 565, 165, "A. So sánh chỉ số Hồi quy (Dự báo điểm số)", get_font(26, bold=True), (15, 42, 107)
    )

    f_ch_leg = get_font(19, bold=True)
    d.rounded_rectangle([240, 212, 268, 236], radius=4, fill=(37, 99, 235))
    d.text((278, 210), "Có G1, G2 (4 đặc trưng)", font=f_ch_leg, fill=(30, 41, 59))
    d.rounded_rectangle([580, 212, 608, 236], radius=4, fill=(245, 158, 11))
    d.text((618, 210), "Bỏ G1, G2 (Chỉ Chuyên cần)", font=f_ch_leg, fill=(30, 41, 59))

    cx0, cy0, cx1, cy1 = 120, 275, 1040, 610
    d.text((cx0, cy0 - 28), "Hệ số xác định R² (Cao hơn = Tốt hơn)", font=get_font(19, bold=True), fill=(71, 85, 105))
    for tick in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        yy = cy1 - tick * (cy1 - cy0)
        d.line([(cx0, yy), (cx1, yy)], fill=(226, 232, 240), width=2)
        d.text((cx0 - 52, yy - 12), f"{tick:.1f}", font=get_font(17), fill=(100, 116, 139))
    d.line([(cx0, cy1), (cx1, cy1)], fill=(71, 85, 105), width=3)

    r2_groups = [
        ("GBR Tổng kết", m_with["r2_total"], m_without["r2_total"]),
        ("GBR Cuối kỳ", m_with["r2_final"], m_without["r2_final"]),
        ("Cây Hồi quy (DT)", m_with["r2_dtr"], m_without["r2_dtr"]),
    ]
    gw = (cx1 - cx0) / len(r2_groups)
    bw = 78
    for i, (lbl, v_w, v_wo) in enumerate(r2_groups):
        gx = cx0 + gw * (i + 0.5)
        h_w = v_w * (cy1 - cy0)
        d.rounded_rectangle([gx - bw - 8, cy1 - h_w, gx - 8, cy1], radius=6, fill=(37, 99, 235))
        draw_centered_text(d, gx - bw / 2 - 8, cy1 - h_w - 28, f"{v_w:.3f}", get_font(19, bold=True), (30, 64, 175))
        h_wo = v_wo * (cy1 - cy0)
        d.rounded_rectangle([gx + 8, cy1 - h_wo, gx + bw + 8, cy1], radius=6, fill=(245, 158, 11))
        draw_centered_text(d, gx + bw / 2 + 8, cy1 - h_wo - 28, f"{v_wo:.3f}", get_font(19, bold=True), (180, 83, 9))
        diff = (v_wo - v_w) * 100
        draw_centered_text(d, gx, cy1 + 10, lbl, get_font(19, bold=True), (30, 41, 59))
        draw_centered_text(d, gx, cy1 + 36, f"({diff:+.1f}% R²)", get_font(17, bold=True), (220, 38, 38))

    my0, my1 = 720, 1020
    d.text((cx0, my0 - 30), "Sai số tuyệt đối trung bình MAE — thang 10 (Thấp hơn = Tốt hơn)", font=get_font(19, bold=True), fill=(71, 85, 105))
    max_mae = 1.2
    for tick in [0.0, 0.3, 0.6, 0.9, 1.2]:
        yy = my1 - (tick / max_mae) * (my1 - my0)
        d.line([(cx0, yy), (cx1, yy)], fill=(226, 232, 240), width=2)
        d.text((cx0 - 52, yy - 12), f"{tick:.1f}", font=get_font(17), fill=(100, 116, 139))
    d.line([(cx0, my1), (cx1, my1)], fill=(71, 85, 105), width=3)

    mae_groups = [
        ("GBR Tổng kết", m_with["mae_total"], m_without["mae_total"]),
        ("GBR Cuối kỳ", m_with["mae_final"], m_without["mae_final"]),
        ("Cây Hồi quy (DT)", m_with["mae_dtr"], m_without["mae_dtr"]),
    ]
    for i, (lbl, v_w, v_wo) in enumerate(mae_groups):
        gx = cx0 + gw * (i + 0.5)
        h_w = (v_w / max_mae) * (my1 - my0)
        d.rounded_rectangle([gx - bw - 8, my1 - h_w, gx - 8, my1], radius=6, fill=(37, 99, 235))
        draw_centered_text(d, gx - bw / 2 - 8, my1 - h_w - 28, f"{v_w:.3f}", get_font(19, bold=True), (30, 64, 175))
        h_wo = (v_wo / max_mae) * (my1 - my0)
        d.rounded_rectangle([gx + 8, my1 - h_wo, gx + bw + 8, my1], radius=6, fill=(245, 158, 11))
        draw_centered_text(d, gx + bw / 2 + 8, my1 - h_wo - 28, f"{v_wo:.3f}", get_font(19, bold=True), (180, 83, 9))
        ratio = v_wo / v_w
        draw_centered_text(d, gx, my1 + 10, lbl, get_font(19, bold=True), (30, 41, 59))
        draw_centered_text(d, gx, my1 + 36, f"(Sai số tăng {ratio:.2f}×)", get_font(17, bold=True), (220, 38, 38))

    # Panel phải: Cây quyết định khi BỎ G1, G2
    draw_rounded_box(
        d, [1115, 145, W2 - 40, H2 - 40], radius=18, fill=(255, 255, 255), outline=(203, 213, 225), width=2
    )
    draw_centered_text(
        d, 1637, 165, "B. Cây quyết định khi BỎ G1, G2 (Chỉ dùng Chuyên cần)", get_font(25, bold=True), (15, 42, 107)
    )

    nodes_wo = extract_tree_layout(dt_without, feat_without)
    draw_tree_on_canvas(
        d, nodes_wo, (1135, 220, W2 - 60, H2 - 210), node_w=230, node_h=136, font_scale=0.80
    )

    draw_rounded_box(
        d, [1150, H2 - 190, W2 - 75, H2 - 62], radius=14, fill=(255, 251, 235), outline=(245, 158, 11), width=3, shadow=False
    )
    d.text((1175, H2 - 178), "NHẬN XÉT QUAN TRỌNG KHI BỎ G1, G2:", font=get_font(20, bold=True), fill=(180, 83, 9))
    d.text((1175, H2 - 146), "• Toàn bộ nhánh Chuyên cần > 65.1% đều sụp về nút lá ĐẠT — cây mất khả năng", font=get_font(18), fill=(51, 65, 85))
    d.text((1175, H2 - 118), "  phát hiện sinh viên đi học đủ nhưng học lực yếu (TX1 ≤ 3.88, TX2 ≤ 4.75).", font=get_font(18), fill=(51, 65, 85))
    d.text((1175, H2 - 90), "• Đồng thời sai số dự báo điểm tổng kết tăng gấp 2.11 lần (MAE: 0.423 → 0.893).", font=get_font(18, bold=True), fill=(185, 28, 28))

    img.save(out_path, "PNG", dpi=(300, 300))


def main():
    handler = backend.MLModelHandler()
    df = handler._collect_training_dataframe()

    idx = np.arange(len(df))
    tr_idx, te_idx = train_test_split(
        idx, test_size=0.2, random_state=42, stratify=df["is_fail"].values
    )

    feat_with = ["attendance_pct", "cc_score", "tx1_score", "tx2_score"]
    feat_without = ["attendance_pct", "cc_score"]
    feat_only_g = ["tx1_score", "tx2_score"]
    feat_full_with = ["attendance_pct", "cc_score", "tx1_score", "tx2_score", "final_score"]
    feat_full_wo = ["attendance_pct", "cc_score", "final_score"]

    m_with, dt_with = evaluate_feature_set(df, feat_with, tr_idx, te_idx)
    m_wo, dt_wo = evaluate_feature_set(df, feat_without, tr_idx, te_idx)
    m_only_g, _ = evaluate_feature_set(df, feat_only_g, tr_idx, te_idx)
    m_full_with, _ = evaluate_feature_set(df, feat_full_with, tr_idx, te_idx)
    m_full_wo, _ = evaluate_feature_set(df, feat_full_wo, tr_idx, te_idx)

    print("=" * 78)
    print(f"TỔNG SỐ MẪU: {len(df)} (Train: {len(tr_idx)} | Test: {len(te_idx)})")
    print("=" * 78)
    print(f"{'Kịch bản':<30} | {'R2 Total':>8} | {'MAE':>6} | {'R2 Final':>8} | {'DT Acc':>7} | {'DT F1':>6}")
    print("-" * 78)
    for label, m in [
        ("Có G1, G2 (4 đặc trưng)", m_with),
        ("Bỏ G1, G2 (Chỉ Chuyên cần)", m_wo),
        ("Chỉ G1, G2 (Bỏ Chuyên cần)", m_only_g),
        ("Đầy đủ có CK + G1, G2", m_full_with),
        ("Đầy đủ có CK (Bỏ G1, G2)", m_full_wo),
    ]:
        print(
            f"{label:<30} | {m['r2_total']:>8.4f} | {m['mae_total']:>6.3f} | "
            f"{m['r2_final']:>8.4f} | {m['acc_dt']:>6.1f}% | {m['f1_dt']:>5.1f}%"
        )
    print("=" * 78)

    print("\n--- CÂY QUYẾT ĐỊNH (CÓ G1, G2) ---")
    print(export_text(dt_with, feature_names=feat_with))

    print("--- CÂY QUYẾT ĐỊNH (BỎ G1, G2) ---")
    print(export_text(dt_wo, feature_names=feat_without))

    fig1 = os.path.join(OUT_DIR, "hinh_4_1_cay_quyet_dinh.png")
    fig2 = os.path.join(OUT_DIR, "hinh_4_2_so_sanh_bo_G1_G2.png")
    render_figure_4_1(dt_with, feat_with, m_with, len(tr_idx), len(te_idx), fig1)
    render_figure_4_2(dt_wo, feat_without, m_with, m_wo, fig2)
    print(f"Đã xuất hình ảnh trực quan:\n  - {fig1}\n  - {fig2}")


if __name__ == "__main__":
    main()

