import pandas as pd
import re
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Đọc dữ liệu từ file CSV
try:
    # Sử dụng đường dẫn tương đối
    df = pd.read_csv('results/cars_data.csv')
except FileNotFoundError:
    print("Lỗi: Không tìm thấy tệp results/cars_data.csv. Vui lòng chạy car_crawler.py trước.")
    exit()

# --- 1. Loại bỏ các cột không cần thiết ---
df_cleaned = df.drop([
    'ten_xe', 'dia_diem', 'nguoi_ban', 'dia_chi', 'so_dien_thoai', 
    'ma_xe', 'link', 'mau_ngoai_that'
], axis=1)

# --- 2. Chuẩn hóa cột giá xe ---
def convert_price(price):
    try:
        price_str = str(price).lower().replace(' ', '')
        total_price = 0
        if 'tỷ' in price_str:
            parts = price_str.split('tỷ')
            total_price += float(parts[0].replace(',', '.')) * 1_000_000_000
            price_str = parts[1]
        if 'triệu' in price_str:
            total_price += float(price_str.replace('triệu', '').replace(',', '.')) * 1_000_000
        return total_price if total_price > 0 else np.nan
    except (ValueError, IndexError):
        return np.nan

df_cleaned['gia'] = df_cleaned['gia'].apply(convert_price)

# --- 3. Xử lý cột số và tạo đặc trưng 'tuoi_xe' ---
df_cleaned['so_km'] = pd.to_numeric(df_cleaned['so_km'].astype(str).str.replace(',', ''), errors='coerce')
df_cleaned['nam_sx'] = pd.to_numeric(df_cleaned['nam_sx'], errors='coerce')
df_cleaned['dung_tich_dong_co'] = pd.to_numeric(df_cleaned['dung_tich_dong_co'], errors='coerce')
df_cleaned['so_cho'] = pd.to_numeric(df_cleaned['so_cho'], errors='coerce')

df_cleaned.dropna(subset=['gia', 'nam_sx'], inplace=True)
current_year = 2025
df_cleaned['tuoi_xe'] = current_year - df_cleaned['nam_sx']
df_cleaned = df_cleaned.drop('nam_sx', axis=1)

# --- 4. Xử lý giá trị bị thiếu (NaN) ---
for col in ['so_km', 'dung_tich_dong_co', 'so_cho']:
    df_cleaned[col].fillna(df_cleaned[col].median(), inplace=True)

for col in ['tinh_trang', 'dong_co', 'hop_so']:
    df_cleaned[col].fillna(df_cleaned[col].mode()[0], inplace=True)

    
# *** BƯỚC MỚI: XỬ LÝ GIÁ TRỊ NGOẠI LAI ***
# --- 5. Loại bỏ Outliers bằng phương pháp IQR ---
print("--- Bắt đầu xử lý giá trị ngoại lai ---")
print(f"Số lượng dòng dữ liệu trước khi xử lý outliers: {len(df_cleaned)}")

# Xác định các cột số để kiểm tra (không bao gồm các cột đã được mã hóa)
numeric_cols_for_outliers = ['so_km', 'dung_tich_dong_co', 'so_cho', 'tuoi_xe', 'gia']

# Tạo một bản sao để so sánh
df_before_outliers = df_cleaned.copy()

# Lặp qua từng cột số để xác định và lọc bỏ outliers
for col in numeric_cols_for_outliers:
    Q1 = df_cleaned[col].quantile(0.25)
    Q3 = df_cleaned[col].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    # Giữ lại các dòng không phải là outlier
    df_cleaned = df_cleaned[(df_cleaned[col] >= lower_bound) & (df_cleaned[col] <= upper_bound)]

print(f"Số lượng dòng dữ liệu sau khi loại bỏ outliers: {len(df_cleaned)}")
print(f"Tổng số dòng outliers đã bị loại bỏ: {len(df_before_outliers) - len(df_cleaned)}")

# Trực quan hóa so sánh trước và sau khi xử lý outliers
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
sns.boxplot(data=df_before_outliers[['so_km', 'tuoi_xe', 'gia']], ax=axes[0])
axes[0].set_title('Trước khi loại bỏ Outliers')
sns.boxplot(data=df_cleaned[['so_km', 'tuoi_xe', 'gia']], ax=axes[1])
axes[1].set_title('Sau khi loại bỏ Outliers')
plt.suptitle('So sánh dữ liệu trước và sau khi xử lý Outliers', fontsize=16)
plt.show()

# --- 6. Mã hóa One-Hot Encoding cho các cột hạng mục ---
df_processed = pd.get_dummies(df_cleaned, columns=['tinh_trang', 'dong_co', 'hop_so'], drop_first=True, dtype=int)


# --- 7. Hiển thị kết quả và lưu file ---
print("\n5 dòng đầu tiên của dữ liệu cuối cùng (đã xử lý outliers):")
print(df_processed.head())

# Lưu dữ liệu đã được làm sạch vào file CSV mới
output_path = 'cars_data_final_no_outliers.csv'
df_processed.to_csv(output_path, index=False, encoding='utf-8-sig')

print(f"\nĐã xử lý và lưu dữ liệu thành công vào file: '{output_path}'")