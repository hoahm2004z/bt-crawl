import pandas as pd
import re
import numpy as np

# Đọc dữ liệu từ file CSV
# Vui lòng đảm bảo đường dẫn này là chính xác trên máy tính của bạn
try:
    # Sử dụng đường dẫn tương đối
    df = pd.read_csv('results/cars_data.csv')
except FileNotFoundError:
    print("Lỗi: Không tìm thấy tệp results/cars_data.csv. Vui lòng chạy car_crawler.py trước.")
    exit()


# --- 1. Loại bỏ các cột không cần thiết ---
df_cleaned = df.drop([
    'ten_xe', 
    'dia_diem', 
    'nguoi_ban', 
    'dia_chi',
    'so_dien_thoai', 
    'ma_xe', 
    'link', 
    'mau_ngoai_that'
], axis=1)

# --- 2. Chuẩn hóa cột giá xe ---
def convert_price(price):
    """
    Chuyển đổi giá trị dạng chuỗi (ví dụ: '1 Tỷ 250 Triệu') thành dạng số nguyên (ví dụ: 1250000000).
    """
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

# --- 3. Xử lý và tạo đặc trưng mới từ các cột số ---
df_cleaned['so_km'] = pd.to_numeric(df_cleaned['so_km'].astype(str).str.replace(',', ''), errors='coerce')
df_cleaned['nam_sx'] = pd.to_numeric(df_cleaned['nam_sx'], errors='coerce')
df_cleaned['dung_tich_dong_co'] = pd.to_numeric(df_cleaned['dung_tich_dong_co'], errors='coerce')
df_cleaned['so_cho'] = pd.to_numeric(df_cleaned['so_cho'], errors='coerce')


# *** SỬA ĐỔI BẮT ĐẦU TỪ ĐÂY ***

# --- 4. Tạo đặc trưng 'tuoi_xe' và xóa 'nam_sx' ---
# Bỏ các dòng thiếu giá hoặc năm sản xuất trước khi tính toán
df_cleaned.dropna(subset=['gia', 'nam_sx'], inplace=True)

# Tạo cột 'tuoi_xe'
current_year = 2025
df_cleaned['tuoi_xe'] = current_year - df_cleaned['nam_sx']

# Xóa cột 'nam_sx' gốc
df_cleaned = df_cleaned.drop('nam_sx', axis=1)


# --- 5. Xử lý giá trị bị thiếu (NaN) ---
# Điền giá trị thiếu cho các cột số còn lại bằng giá trị trung vị (median)
for col in ['so_km', 'dung_tich_dong_co', 'so_cho']:
    df_cleaned[col].fillna(df_cleaned[col].median(), inplace=True)

# Điền giá trị thiếu cho các cột hạng mục bằng giá trị phổ biến nhất (mode)
for col in ['tinh_trang', 'dong_co', 'hop_so']:
    df_cleaned[col].fillna(df_cleaned[col].mode()[0], inplace=True)

# --- 6. Mã hóa One-Hot Encoding cho các cột hạng mục ---
df_processed = pd.get_dummies(df_cleaned, columns=['tinh_trang', 'dong_co', 'hop_so'], drop_first=True, dtype=int)


# --- Hiển thị kết quả và lưu file ---
print("5 dòng đầu tiên của dữ liệu đã được xử lý (đã thay thế 'nam_sx' bằng 'tuoi_xe'):")
print(df_processed.head())

# Lưu dữ liệu đã được làm sạch vào một file CSV mới
# Vui lòng đảm bảo bạn có quyền ghi vào thư mục này
output_path = 'cars_data_final.csv'
df_processed.to_csv(output_path, index=False, encoding='utf-8-sig')

print(f"\nĐã xử lý và lưu dữ liệu thành công vào file '{output_path}'")