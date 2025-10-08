import requests
from bs4 import BeautifulSoup
import os
import time
import random
import json
import re
import pandas as pd

def extract_car_info(car_item):
    """Trích xuất thông tin từ một phần tử xe"""
    car_info = {}
    
    try:
        # Tên xe
        name_elem = car_item.select_one('.cb2_02 h3')
        car_info['ten_xe'] = name_elem.get_text(strip=True) if name_elem else 'N/A'

        # Năm sản xuất
        year_elem = car_item.select_one('.cb1 b')
        car_info['nam_sx'] = year_elem.get_text(strip=True) if year_elem else 'N/A'

        # Tình trạng
        status_elem = car_item.select_one('.cb1')
        car_info['tinh_trang'] = status_elem.contents[0].strip() if status_elem else 'N/A'

        # Giá
        price_elem = car_item.select_one('.cb3 b')
        car_info['gia'] = price_elem.get_text(strip=True) if price_elem else 'N/A'

        # Địa điểm
        location_elem = car_item.select_one('.cb4 b')
        car_info['dia_diem'] = location_elem.get_text(strip=True) if location_elem else 'N/A'

        # Link xe và mã xe
        link_elem = car_item.select_one('a[href]')
        if link_elem:
            href = link_elem.get('href')
            car_info['link'] = f"https://bonbanh.com/{href}"
            # Lấy mã xe từ link
            car_info['ma_xe'] = href.split('-')[-1] if href else 'N/A'

        # Thông tin chi tiết từ mô tả
        desc_elem = car_item.select_one('.cb6_02')
        if desc_elem:
            desc_text = desc_elem.get_text(strip=True)
            
            # Động cơ
            if 'máy xăng' in desc_text.lower():
                car_info['dong_co'] = 'Xăng'
            elif 'máy dầu' in desc_text.lower():
                car_info['dong_co'] = 'Dầu'
            else:
                car_info['dong_co'] = 'N/A'

            # Số km đã đi
            km_match = re.search(r'đã đi (\d+[,.]\d+|\d+)\s*km', desc_text)
            car_info['so_km'] = km_match.group(1) if km_match else 'N/A'

            # Màu xe
            colors = ['trắng', 'đen', 'xám', 'đỏ', 'vàng', 'xanh', 'nâu', 'bạc']
            car_info['mau_ngoai_that'] = 'N/A'
            for color in colors:
                if color in desc_text.lower():
                    car_info['mau_ngoai_that'] = color.title()
                    break

            # Hộp số
            if 'số tự động' in desc_text.lower():
                car_info['hop_so'] = 'Số tự động'
            elif 'số sàn' in desc_text.lower():
                car_info['hop_so'] = 'Số sàn'
            else:
                car_info['hop_so'] = 'N/A'

            # Số chỗ và dung tích động cơ
            seats_match = re.search(r'(\d+)\s*chỗ', desc_text)
            engine_size_match = re.search(r'máy\s+\w+\s+(\d+(?:\.\d+)?)\s*L', desc_text, re.IGNORECASE)
            
            # Lưu số chỗ dạng số
            car_info['so_cho'] = int(seats_match.group(1)) if seats_match else None
            # Lưu dung tích động cơ dạng số thập phân
            car_info['dung_tich_dong_co'] = float(engine_size_match.group(1)) if engine_size_match else None

        # Thông tin liên hệ
        contact_div = car_item.select_one('.cb7')
        if contact_div:
            name_elem = contact_div.select_one('b')
            car_info['nguoi_ban'] = name_elem.get_text(strip=True) if name_elem else 'N/A'
            
            address_elem = contact_div.select_one('span')
            car_info['dia_chi'] = address_elem.get_text(strip=True) if address_elem else 'N/A'
            
            # Số điện thoại
            phone_text = contact_div.get_text()
            phone_match = re.search(r'ĐT: ([\d\s-]+)', phone_text)
            car_info['so_dien_thoai'] = phone_match.group(1).strip() if phone_match else 'N/A'

        return car_info
    except Exception as e:
        print(f"Lỗi khi trích xuất thông tin xe: {str(e)}")
        return None

def scrape_bonbanh_data(start_page=1, num_pages=5):
    # Tạo session và lấy cookies
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br',
        'Cache-Control': 'no-cache',
        'Pragma': 'no-cache',
        'Sec-Ch-Ua': '"Google Chrome";v="117", "Not;A=Brand";v="8", "Chromium";v="117"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Windows"',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Upgrade-Insecure-Requests': '1',
    }

    # Tạo session để tái sử dụng kết nối
    session = requests.Session()
    
    try:
        print(f"Bắt đầu cào dữ liệu từ Bonbanh (trang {start_page} đến {start_page + num_pages - 1})...")
        
        # Tạo thư mục results nếu chưa có
        if not os.path.exists('results'):
            os.makedirs('results')
        
        # List để lưu thông tin của tất cả xe từ mọi trang
        all_cars_data = []
        
        # Lặp qua các trang
        for page in range(start_page, start_page + num_pages):
            url = f'https://bonbanh.com/oto/page,{page}'
            print(f"\nĐang tải trang {page}/{start_page + num_pages - 1}: {url}")
            
            # Thêm delay ngẫu nhiên giữa các request
            time.sleep(random.uniform(3, 6))
            
            # Gửi request với session
            response = session.get(url, headers=headers, timeout=30)
            print(f"Status code: {response.status_code}")
            
            if response.status_code != 200:
                print(f"Lỗi khi tải trang {page}: HTTP {response.status_code}")
                continue
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Lưu HTML của trang đầu tiên để debug
            if page == start_page:
                with open('results/original.html', 'w', encoding='utf-8') as f:
                    f.write(soup.prettify())
            
            # Tìm tất cả các xe trong trang hiện tại
            print("\nĐang tìm thông tin xe...")
            car_items = soup.find_all('li', class_='car-item')
            print(f"Tìm thấy {len(car_items)} xe trong trang {page}")
            
            # Kiểm tra nếu không còn xe nào trong trang hiện tại
            if len(car_items) == 0:
                print(f"\nKhông tìm thấy xe nào trong trang {page}. Dừng cào dữ liệu.")
                break
            
            # Xử lý từng xe trong trang hiện tại
            for i, car_item in enumerate(car_items, 1):
                print(f"\nĐang xử lý xe {i}/{len(car_items)} trong trang {page}...")
                car_info = extract_car_info(car_item)
                if car_info:
                    all_cars_data.append(car_info)
                    print(f"Đã lấy được thông tin: {car_info['ten_xe']}")
                    
                # Thêm delay nhỏ giữa các xe để tránh tải quá nhanh
                time.sleep(random.uniform(0.5, 1))
            
            # In tổng số xe đã cào được đến thời điểm hiện tại
            print(f"\nTổng số xe đã cào được: {len(all_cars_data)}")
            
            # Lưu dữ liệu tạm thời sau mỗi trang để tránh mất dữ liệu
            temp_df = pd.DataFrame(all_cars_data)
            temp_df.to_csv(f'results/cars_data_temp_page_{page}.csv', index=False, encoding='utf-8-sig')
            print(f"Đã lưu dữ liệu tạm thời cho trang {page}")
            
        # Lưu toàn bộ dữ liệu khi hoàn thành
        if all_cars_data:
            df = pd.DataFrame(all_cars_data)
            # Sắp xếp các cột
            columns = [
                'ten_xe', 'nam_sx', 'tinh_trang', 'so_km', 'dong_co', 'dung_tich_dong_co',
                'mau_ngoai_that', 'hop_so', 'so_cho', 'gia', 'dia_diem',
                'nguoi_ban', 'dia_chi', 'so_dien_thoai', 'ma_xe', 'link'
            ]
            # Chỉ giữ lại các cột có trong DataFrame
            columns = [col for col in columns if col in df.columns]
            df = df[columns]
            
            # Lưu file
            csv_file = 'results/cars_data.csv'
            df.to_csv(csv_file, index=False, encoding='utf-8-sig')
            print(f"\nĐã lưu {len(df)} xe vào {csv_file}")
            
            # Lưu thông tin chi tiết dạng JSON
            json_file = 'results/cars_data.json'
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(all_cars_data, f, ensure_ascii=False, indent=2)
            print(f"Đã lưu dữ liệu JSON vào {json_file}")
        else:
            print("\nKhông có dữ liệu để lưu")

    except Exception as e:
        print(f"Đã xảy ra lỗi: {e}")
        # Nếu có lỗi, lưu dữ liệu đã cào được
        if all_cars_data:
            print("Lưu dữ liệu đã cào được trước khi dừng...")
            df = pd.DataFrame(all_cars_data)
            df.to_csv('results/cars_data_error_backup.csv', index=False, encoding='utf-8-sig')
    
    finally:
        # Dọn dẹp các file tạm
        temp_files = [f for f in os.listdir('results') if f.startswith('cars_data_temp_page_')]
        for temp_file in temp_files:
            try:
                os.remove(os.path.join('results', temp_file))
            except:
                pass

if __name__ == "__main__":
    # Chạy hàm cào dữ liệu (5 trang đầu tiên)
    scrape_bonbanh_data(start_page=1, num_pages=100)