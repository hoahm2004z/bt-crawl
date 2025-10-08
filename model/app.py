import pandas as pd
import numpy as np
from flask import Flask, request, render_template
import joblib

# Khởi tạo ứng dụng Flask
app = Flask(__name__)

# --- Tải các mô hình và công cụ đã được lưu ---
try:
    import os
    
    # Sử dụng đường dẫn tương đối để tương thích với mọi môi trường
    model_dir = os.path.dirname(os.path.abspath(__file__))
    
    scaler = joblib.load(os.path.join(model_dir, 'standard_scaler.joblib'))
    pca = joblib.load(os.path.join(model_dir, 'pca_transformer.joblib'))
    model_lr = joblib.load(os.path.join(model_dir, 'linear_regression_model.joblib'))
    model_rf = joblib.load(os.path.join(model_dir, 'random_forest_model.joblib'))
    model_xgb = joblib.load(os.path.join(model_dir, 'xgboost_model.joblib'))

except FileNotFoundError as e:  
    print(f"Lỗi khởi tạo: Không tìm thấy tệp mô hình cần thiết: {e}")
    exit()

@app.route('/', methods=['GET', 'POST'])
def home():
    predictions = None
    if request.method == 'POST':
        try:
            # --- 1. Nhận dữ liệu từ form HTML ---
            form_data = request.form.to_dict()
            
            # Chuyển đổi dữ liệu sang đúng kiểu số
            input_values = [
                float(form_data['so_km']),
                float(form_data['dung_tich_dong_co']),
                int(form_data['so_cho']),
                int(form_data['tuoi_xe']),
                int(form_data['tinh_trang_Xe_moi']),
                int(form_data['dong_co_Xang']),
                int(form_data['hop_so_So_tu_dong'])
            ]

            # --- 2. Tạo DataFrame cho dữ liệu đầu vào ---
            # Thứ tự cột phải chính xác như khi huấn luyện
            columns_order = [
                'so_km', 'dung_tich_dong_co', 'so_cho', 'tuoi_xe', 
                'tinh_trang_Xe mới', 'dong_co_Xăng', 'hop_so_Số tự động'
            ]
            input_df = pd.DataFrame([input_values], columns=columns_order)

            # --- 3. Áp dụng các bước tiền xử lý ---
            data_scaled = scaler.transform(input_df)
            data_pca = pca.transform(data_scaled) # Kết quả sẽ là dữ liệu 6 chiều

            # --- 4. Dự đoán bằng cả 3 mô hình ---
            pred_lr_log = model_lr.predict(data_pca)
            pred_rf_log = model_rf.predict(data_pca)
            pred_xgb_log = model_xgb.predict(data_pca)

            # --- 5. Chuyển đổi kết quả về giá trị thực ---
            price_lr = np.expm1(pred_lr_log)[0]
            price_rf = np.expm1(pred_rf_log)[0]
            price_xgb = np.expm1(pred_xgb_log)[0]
            
            # --- 6. Chuẩn bị kết quả để hiển thị ---
            predictions = {
                'Linear Regression': f"{price_lr:,.0f} VNĐ",
                'Random Forest': f"{price_rf:,.0f} VNĐ",
                'XGBoost': f"{price_xgb:,.0f} VNĐ"
            }

        except Exception as e:
            predictions = {'error': f"Đã xảy ra lỗi: {e}. Vui lòng kiểm tra lại dữ liệu đầu vào."}
    
    return render_template('index.html', predictions=predictions)

if __name__ == '__main__':
    app.run(debug=True)