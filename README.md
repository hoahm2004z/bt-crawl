# Dự Đoán Giá Xe Ô Tô

Dự án khoa học dữ liệu về thu thập, xử lý dữ liệu và dự đoán giá xe ô tô sử dụng Machine Learning.

##  Mô Tả Dự Án

Dự án này bao gồm việc:
- Thu thập dữ liệu xe ô tô từ website Bonbanh.com
- Xử lý và làm sạch dữ liệu
- Xây dựng các mô hình Machine Learning để dự đoán giá xe
- Triển khai ứng dụng web để dự đoán giá xe trực tuyến

##  Tính Năng

- **Web Crawler**: Thu thập dữ liệu xe ô tô tự động từ Bonbanh.com
- **Data Processing**: Làm sạch và xử lý dữ liệu, loại bỏ outliers
- **Machine Learning**: 3 mô hình dự đoán (Linear Regression, Random Forest, XGBoost)
- **Web Application**: Giao diện web để dự đoán giá xe

##  Cấu Trúc Dự Án

```
bt-chuong/
├── car_crawler.py              # Script thu thập dữ liệu
├── data_processing.py          # Xử lý dữ liệu cơ bản
├── xu_ly_ngoai_lai.py         # Xử lý outliers
├── model/                      # Thư mục chứa mô hình và web app
│   ├── app.py                 # Flask web application
│   ├── templates/
│   │   └── index.html         # Giao diện web
│   └── *.joblib               # Các mô hình đã train
├── results/                   # Dữ liệu thu thập được
├── nhap mon khoa hoc du lieu/ # Notebook và dữ liệu phân tích
└── *.csv                     # Dữ liệu đã xử lý
```

## 📊 Sử Dụng

### 1. Thu Thập Dữ Liệu

```bash
python car_crawler.py
```

### 2. Xử Lý Dữ Liệu

```bash
# Xử lý dữ liệu cơ bản
python data_processing.py

# Xử lý outliers
python xu_ly_ngoai_lai.py
```

### 3. Chạy Ứng Dụng Web

```bash
cd model
python app.py
```

Truy cập http://localhost:5000 để sử dụng ứng dụng dự đoán giá xe.

Mô Hình Machine Learning

Dự án sử dụng 3 mô hình:

1. **Linear Regression**: Mô hình tuyến tính cơ bản
2. **Random Forest**: Ensemble learning với decision trees
3. **XGBoost**: Gradient boosting algorithm

### Đặc Trưng Sử Dụng
- Số km đã đi
- Dung tích động cơ
- Số chỗ ngồi
- Tuổi xe
- Tình trạng xe (mới/cũ)
- Loại động cơ (xăng/dầu)
- Hộp số (tự động/sàn)

## 📋 Kết Quả

- Thu thập được dữ liệu từ hàng trăm xe ô tô
- Xử lý và làm sạch dữ liệu, loại bỏ outliers
- Huấn luyện thành công 3 mô hình ML
- Triển khai ứng dụng web hoạt động ổn định



