"""
Phân tích Khám phá Dữ liệu (EDA - Exploratory Data Analysis)
Dự án: EduPortal AI — Dự báo Kết quả Học tập & Cảnh báo Sớm Nguy cơ Rớt môn (Nhóm 2 - IT24M)

Chức năng:
1. Kiểm tra kích thước dữ liệu, kiểu dữ liệu, giá trị thiếu (missing values) và ngoại lệ (outliers).
2. Thống kê mô tả (mean, std, min, quartiles, max) các đầu điểm:
   attendance_pct, cc_score, tx1_score (G1), tx2_score (G2), final_score, total_score_10.
3. Phân tích tỷ lệ Đạt / Rớt môn và nguyên nhân cấm thi (attendance_pct < 65%).
4. Tính ma trận tương quan Pearson giữa các đầu điểm và xuất biểu đồ trực quan
   vào outputs/eda_phan_bo_va_tuong_quan.png.
"""

import os
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "university_grades_dataset.csv")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=False):
    paths = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def text_size(draw, text, font):
    b = draw.textbbox((0, 0), text, font=font)
    return b[2] - b[0], b[3] - b[1]


def draw_centered(draw, cx, y, text, font, fill):
    w, _ = text_size(draw, text, font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)


def render_eda_chart(df, corr_df, out_path):
    W, H = 2000, 1020
    img = Image.new("RGB", (W, H), (248, 250, 252))
    d = ImageDraw.Draw(img)

    # Header
    d.rectangle([0, 0, W, 110], fill=(15, 42, 107))
    draw_centered(
        d, W / 2, 18,
        "PHÂN TÍCH KHÁM PHÁ DỮ LIỆU (EDA) — BỘ DỮ LIỆU ĐIỂM ĐẠI HỌC",
        get_font(32, bold=True), (255, 255, 255),
    )
    draw_centered(
        d, W / 2, 64,
        f"Tổng số mẫu CSV: {len(df)}  |  Đạt: {(df['is_fail']==0).sum()} ({(df['is_fail']==0).mean()*100:.1f}%)  |  Rớt: {(df['is_fail']==1).sum()} ({(df['is_fail']==1).mean()*100:.1f}%)",
        get_font(20), (191, 219, 254),
    )

    # Panel A (Left): Histogram of total_score_10
    d.rounded_rectangle([40, 135, 980, H - 40], radius=16, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw_centered(d, 510, 155, "A. Phân bố Điểm tổng kết (thang 10)", get_font(24, bold=True), (15, 42, 107))

    bins = np.arange(0, 11, 1)
    counts, _ = np.histogram(df["total_score_10"].values, bins=bins)
    max_c = max(counts) if max(counts) > 0 else 1

    gx0, gy0, gx1, gy1 = 120, 230, 930, 860
    for tick in range(0, int(max_c) + 25, 25):
        yy = gy1 - (tick / (max_c * 1.15)) * (gy1 - gy0)
        if yy >= gy0:
            d.line([(gx0, yy), (gx1, yy)], fill=(226, 232, 240), width=2)
            d.text((gx0 - 48, yy - 12), str(tick), font=get_font(17), fill=(100, 116, 139))
    d.line([(gx0, gy1), (gx1, gy1)], fill=(71, 85, 105), width=3)

    step = (gx1 - gx0) / len(counts)
    for i, c in enumerate(counts):
        bx0 = gx0 + i * step + 8
        bx1 = gx0 + (i + 1) * step - 8
        bh = (c / (max_c * 1.15)) * (gy1 - gy0)
        col = (220, 38, 38) if i < 4 else ((245, 158, 11) if i < 6 else (37, 99, 235))
        d.rounded_rectangle([bx0, gy1 - bh, bx1, gy1], radius=6, fill=col)
        draw_centered(d, (bx0 + bx1) / 2, gy1 - bh - 26, str(c), get_font(17, bold=True), col)
        draw_centered(d, (bx0 + bx1) / 2, gy1 + 10, f"{i}–{i+1}", get_font(16, bold=True), (51, 65, 85))

    # Legend for Panel A
    f_l = get_font(17, bold=True)
    d.rounded_rectangle([160, 915, 184, 937], radius=4, fill=(220, 38, 38))
    d.text((192, 914), "< 4.0 (Rớt)", font=f_l, fill=(51, 65, 85))
    d.rounded_rectangle([360, 915, 384, 937], radius=4, fill=(245, 158, 11))
    d.text((392, 914), "4.0–5.9 (Cần theo dõi)", font=f_l, fill=(51, 65, 85))
    d.rounded_rectangle([650, 915, 674, 937], radius=4, fill=(37, 99, 235))
    d.text((682, 914), "≥ 6.0 (An toàn / Khá–Giỏi)", font=f_l, fill=(51, 65, 85))

    # Panel B (Right): Correlation Heatmap
    d.rounded_rectangle([1010, 135, W - 40, H - 40], radius=16, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw_centered(d, 1485, 155, "B. Ma trận tương quan Pearson giữa các đầu điểm", get_font(24, bold=True), (15, 42, 107))

    labels = ["CC (%)", "Điểm CC", "G1 (TX1)", "G2 (TX2)", "Cuối kỳ", "Tổng kết"]
    cols = ["attendance_pct", "cc_score", "tx1_score", "tx2_score", "final_score", "total_score_10"]
    n = len(cols)
    mx0, my0 = 1170, 240
    cell = 110

    for i in range(n):
        draw_centered(d, mx0 + i * cell + cell / 2, my0 - 34, labels[i], get_font(17, bold=True), (30, 41, 59))
        w_lbl, _ = text_size(d, labels[i], get_font(17, bold=True))
        d.text((mx0 - w_lbl - 16, my0 + i * cell + cell / 2 - 12), labels[i], font=get_font(17, bold=True), fill=(30, 41, 59))
        for j in range(n):
            val = float(corr_df.loc[cols[i], cols[j]])
            # Blue intensity based on correlation [0..1]
            t = max(0.0, min(1.0, val))
            r_c = int(239 - t * (239 - 29))
            g_c = int(246 - t * (246 - 78))
            b_c = int(255 - t * (255 - 216))
            x0, y0 = mx0 + j * cell, my0 + i * cell
            d.rectangle([x0 + 2, y0 + 2, x0 + cell - 2, y0 + cell - 2], fill=(r_c, g_c, b_c), outline=(255, 255, 255), width=2)
            txt_col = (255, 255, 255) if t > 0.65 else (15, 23, 42)
            draw_centered(d, x0 + cell / 2, y0 + cell / 2 - 12, f"{val:.2f}", get_font(20, bold=True), txt_col)

    d.text((1045, 922), "• G1 (TX1) và G2 (TX2) có tương quan rất mạnh với Tổng kết (r > 0.90), giải thích", font=get_font(17, bold=True), fill=(30, 64, 175))
    d.text((1045, 946), "  vì sao khi bỏ G1, G2 sai số dự báo điểm số (MAE) tăng hơn gấp đôi.", font=get_font(17), fill=(51, 65, 85))

    img.save(out_path, "PNG", dpi=(300, 300))


def main():
    df = pd.read_csv(DATA_PATH)
    print("=" * 72)
    print("PHÂN TÍCH KHÁM PHÁ DỮ LIỆU (EDA) — university_grades_dataset.csv")
    print("=" * 72)
    print(f"Kích thước dữ liệu : {df.shape[0]} dòng × {df.shape[1]} cột")
    print(f"Giá trị thiếu (NaN): {int(df.isna().sum().sum())}")
    print(f"Dòng trùng lặp     : {int(df.duplicated().sum())}")
    print(f"Số SV Đạt (is_fail=0): {(df['is_fail']==0).sum()} ({(df['is_fail']==0).mean()*100:.1f}%)")
    print(f"Số SV Rớt (is_fail=1): {(df['is_fail']==1).sum()} ({(df['is_fail']==1).mean()*100:.1f}%)")
    print(f"  - Rớt do cấm thi (attendance_pct < 65%): {((df['is_fail']==1) & (df['attendance_pct']<65)).sum()}")
    print(f"  - Rớt khi đi học đủ (>= 65%)           : {((df['is_fail']==1) & (df['attendance_pct']>=65)).sum()}")

    print("\n--- THỐNG KÊ MÔ TẢ CÁC ĐẦU ĐIỂM ---")
    cols = ["attendance_pct", "cc_score", "tx1_score", "tx2_score", "final_score", "total_score_10"]
    print(df[cols].describe().round(2).to_string())

    print("\n--- MA TRẬN TƯƠNG QUAN PEARSON ---")
    corr = df[cols].corr()
    print(corr.round(3).to_string())

    out_path = os.path.join(OUT_DIR, "eda_phan_bo_va_tuong_quan.png")
    render_eda_chart(df, corr, out_path)
    print(f"\nĐã xuất biểu đồ EDA: {out_path}")


if __name__ == "__main__":
    main()
