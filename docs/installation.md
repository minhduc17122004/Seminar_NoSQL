# Cài SalesDB cho buổi seminar

Dùng máy chiếu thử ngay từ đầu. Ứng dụng dành cho một người thao tác trên dữ liệu giả lập. Nếu máy có sẵn database cùng tên, hãy dùng một máy chủ MongoDB riêng để tránh trộn dữ liệu.

## 1. Chuẩn bị

- Cài [Python](https://www.python.org/downloads/) 3.11 hoặc 3.12, [MongoDB Community Server](https://www.mongodb.com/try/download/community), [mongosh](https://www.mongodb.com/try/download/shell) và [Compass](https://www.mongodb.com/try/download/compass). Compass chỉ là giao diện quản lý. Để kết nối cục bộ, cần chạy dịch vụ MongoDB.
- Mở terminal trong thư mục có `README.md`, `app.py` và `scripts/`. Mọi lệnh phía dưới đều chạy ở đây. Giữ nguyên tên cơ sở dữ liệu `SalesDB`.
- Cấu hình đã kiểm thử tại máy phát triển gồm Python 3.12, MongoDB 8.0.17, mongosh 2.5.10, PyMongo 4.15.4 và Streamlit 1.51.0.

## 2. Kết nối cục bộ

Trên Windows, lúc cài Community Server chọn chạy MongoDB dưới dạng Windows Service. Mở Services và kiểm tra MongoDB đang ở trạng thái Running. Trên macOS hoặc Linux, khởi động dịch vụ theo hướng dẫn cho hệ điều hành của bạn.

```sh
mongosh "mongodb://127.0.0.1:27017" --quiet --eval "db.version()"
```

Nếu dùng Docker thay cho dịch vụ trên máy, chọn một cổng 27017 còn trống và chạy lệnh sau một lần. Tải image trước khi đến lớp.

```sh
docker run -d --name salesdb-seminar -p 127.0.0.1:27017:27017 -v salesdb-seminar:/data/db mongo:8.0.17
```

Các lần sau dùng `docker start salesdb-seminar`. Cài mongosh trên máy nếu muốn chạy file JavaScript từ terminal.

## 3. Khởi động ứng dụng

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.database
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Nếu sử dụng Python 3.11, thay `-3.12` bằng `-3.11`. Khi tập lại chỉ cần lệnh cuối nếu dữ liệu nền đã sẵn sàng.

**macOS hoặc Linux**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app.database
python -m streamlit run app.py
```

Mở [SalesDB trên máy](http://127.0.0.1:8501). Màn hình ban đầu có 2 khách, 2 sản phẩm, 2 đơn với tổng giá trị 16.500.000 đ. Chọn **Mở phần trình diễn**. Khi kết thúc, nhấn Ctrl+C ở terminal để dừng.

Lệnh khởi tạo tạo chỉ mục, quy tắc kiểm tra đơn, rồi chỉ bổ sung các mã chưa có. Có thể thay lệnh `python -m app.database` bằng `mongosh --quiet --file scripts/00_setup.js` cho MongoDB cục bộ. Hai cách dùng chung thư mục data.

## 4. Quan sát bằng MongoDB Compass

1. Tạo kết nối mới với `mongodb://127.0.0.1:27017`, chọn Connect.
2. Mở SalesDB, xem hai document trong products ở chế độ JSON. So sánh specs.ram với specs.connection.
3. Mở orders và dùng bộ lọc `{"status":"Pending"}`. Làm mới sau từng bước ở ứng dụng. Bỏ bộ lọc nếu muốn xem cả đơn Completed.
4. Mở Indexes để minh họa ba chỉ mục duy nhất, mỗi collection một mã nghiệp vụ. Trong orders mở Validation để xem ràng buộc.

## 5. Tùy chọn Atlas

1. Tạo cluster dành riêng cho nhóm, tạo database user với quyền đọc ghi trên SalesDB, cho phép IP hiện tại trong Network Access. Hạn chế quyền theo nhu cầu và dùng kết nối TLS mặc định.
2. Trong Connect → Drivers, lấy URI ứng dụng. Sao chép `.env.example` thành `.env` ở thư mục gốc, đặt `MONGODB_URI` bằng URI của nhóm. Mã hóa phần ký tự đặc biệt trong tên hoặc mật khẩu theo URI. Không gửi file này lên GitHub, không chiếu chuỗi kết nối.
3. Dừng Streamlit rồi chạy lại bước khởi tạo và mở ứng dụng. App luôn chọn SalesDB. Trong Compass chọn kết nối Atlas tương ứng, trong mongosh dùng hướng dẫn Connect → Shell của Atlas và nhập mật khẩu khi được hỏi. Chạy các lệnh `load(...)` từ [kịch bản](demo_guide.md). Mongosh không tự đọc file .env của Python.
4. Để trở về local, bỏ biến môi trường MONGODB_URI nếu đã export, đổi tên .env và khởi động lại ứng dụng. Dữ liệu local và Atlas độc lập.

## 6. Khắc phục nhanh

| Hiện tượng | Cách xử lý |
|---|---|
| Không kết nối | Kiểm tra dịch vụ, cổng, URI, quyền và IP Atlas. Kiểm tra app và Compass cùng máy chủ. |
| Báo không thấy data hoặc scripts | Chuyển về thư mục gốc repo rồi mở lại mongosh. |
| Không tạo được ORD001 | Xem có đơn mẫu cũ không. Dùng mục khôi phục hoặc script reset. Kiểm tra tên, giá SP001 và hai đơn nền. |
| Thống kê khác slide | Kiểm tra đơn ngoài kịch bản và thời điểm chạy. Dùng dữ liệu demo riêng, giữ nguyên dữ liệu người dùng. |
| Mất mạng | Chạy local đã chuẩn bị sẵn hoặc mở ảnh trong screenshots theo thứ tự. |

## 7. Kiểm thử tự động

Kích hoạt môi trường Python, chạy MongoDB thử nghiệm cục bộ ở 127.0.0.1:27017 rồi chạy:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Mỗi ca dùng database cục bộ ngẫu nhiên có tiền tố `salesdb_test_` và xóa đúng database tạm khi kết thúc. Cần quyền tạo và dọn database trong môi trường thử. Các ca không ghi vào SalesDB của nhóm hay cluster Atlas.
