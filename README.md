# SalesDB · Seminar NoSQL (IT004)

Nếu ngày mai laptop giảm từ 15 xuống 14 triệu đồng, đơn ORD003 của An sẽ hiển thị bao nhiêu? Nhóm 4 dùng Streamlit, PyMongo và MongoDB để khám phá dữ liệu, xử lý đơn mới và kiểm chứng giá lúc mua bằng một truy vấn chỉ đọc.

[Trình diễn 15 phút](docs/demo_guide.md) · [Thiết kế dữ liệu](docs/database_design.md) · [Compass và Atlas](docs/installation.md) · [Lời dẫn trang 23–31 và quiz](docs/presentation_script.md) · [Ảnh dự phòng](screenshots/)

![Xem đơn ORD003 và trường tham chiếu](screenshots/order.png)

## Cài đặt lần đầu trên Windows

Cài [Git](https://git-scm.com/download/win), [Python](https://www.python.org/downloads/windows/) 3.11 hoặc 3.12 và [Docker Desktop](https://www.docker.com/products/docker-desktop/). Mở Docker Desktop và chờ Docker Engine chạy. Bạn không cần cài thêm MongoDB Server, Compass hay mongosh trên Windows nếu chỉ dùng giao diện web.

Các lệnh dưới đây chạy trong **PowerShell**. Cấu hình đã kiểm thử gồm Python 3.11.7, MongoDB 8.0.17, Streamlit 1.51.0 và PyMongo 4.15.4.

### 1. Tải mã nguồn

```powershell
git clone https://github.com/minhduc17122004/Seminar_NoSQL.git
cd Seminar_NoSQL
```

Nếu đã có mã nguồn, mở PowerShell tại thư mục chứa `app.py` và `requirements.txt`. Chạy tất cả lệnh tiếp theo từ thư mục này.

### 2. Tạo môi trường Python

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Nếu dùng Python 3.12, thay `-3.11` bằng `-3.12`. Tệp `requirements-dev.txt` cài cả ứng dụng và pytest. Các lệnh gọi trực tiếp Python trong `.venv` nên bạn có thể bỏ qua bước kích hoạt môi trường.

### 3. Khởi tạo MongoDB riêng cho demo

Kiểm tra cổng 27017 trước khi tạo container. Nếu lệnh trả về một tiến trình đang lắng nghe, hãy xác định dịch vụ đó trước khi tiếp tục để tránh ghi dữ liệu mẫu vào máy chủ khác.

```powershell
Get-NetTCPConnection -LocalPort 27017 -State Listen -ErrorAction SilentlyContinue
```

Khi cổng trống, chạy lệnh sau **một lần**. Docker lưu dữ liệu trong volume `salesdb-seminar` để giữ lại khi dừng container.

```powershell
docker run -d --name salesdb-seminar -p 127.0.0.1:27017:27017 -v salesdb-seminar:/data/db mongo:8.0.17
docker exec salesdb-seminar mongosh --quiet --eval "db.adminCommand({ping: 1})"
```

Chờ kết quả `{ ok: 1 }` trước khi nạp dữ liệu. Nếu MongoDB còn khởi động, chạy lại riêng lệnh `docker exec` sau vài giây.

### 4. Nạp dữ liệu và mở ứng dụng

```powershell
$env:MONGODB_URI = "mongodb://127.0.0.1:27017"
.\.venv\Scripts\python.exe -m app.database
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
```

Mở **[http://127.0.0.1:8501](http://127.0.0.1:8501)** và giữ cửa sổ PowerShell đang chạy. Với database mới, trang tổng quan hiển thị **2 khách hàng, 2 sản phẩm, 2 đơn hàng** và tổng giá trị **16.500.000 đ**.

Lệnh nạp dữ liệu chỉ bổ sung mã còn thiếu và giữ các chỉnh sửa trước đó. Ứng dụng chưa có đăng nhập. Chỉ dùng dữ liệu giả trên máy cục bộ và không đưa tệp `.env` chứa thông tin kết nối lên Git.

![Trang tổng quan SalesDB](screenshots/dashboard.png)

## Chạy lại sau khi khởi động máy

Mở Docker Desktop rồi chạy các lệnh sau trong thư mục dự án. Nếu container đang chạy, có thể bỏ qua dòng đầu.

```powershell
docker start salesdb-seminar
$env:MONGODB_URI = "mongodb://127.0.0.1:27017"
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
```

Để kết thúc, nhấn **Ctrl+C** trong cửa sổ Streamlit rồi chạy `docker stop salesdb-seminar`.

## Trình diễn theo slide 23–31

Từ **Tổng quan**, bấm **Mở phần trình diễn**. Dùng dữ liệu mẫu trên một máy chủ thử riêng. Mỗi lượt chỉ có một người thao tác, chọn Streamlit hoặc mongosh để ghi dữ liệu. Có thể quan sát trên Compass.

| Slide | Thao tác | Kết quả cần thấy |
| --- | --- | --- |
| 23–27 | [Khám phá](screenshots/overview.png) | Đối chiếu hai sản phẩm và hai đơn ORD002, ORD003. Chọn từng mục để làm nổi bật mã tham chiếu, mảng items và giá lúc mua. |
| 28 | [01 · Tạo](screenshots/buoc1.png) | Trước khi giảm giá, An đặt thêm một laptop giá 15.000.000 đ. ORD001 đang chờ. |
| 28 | [02 · Tìm](screenshots/buoc2.png) | Hai đơn Pending là ORD001 và ORD003, tổng 30.500.000 đ. |
| 29 | [03 · Cập nhật](screenshots/buoc3.png) | ORD001 chuyển sang Completed. Một bản ghi khớp và một bản ghi được sửa. |
| 29 | [04 · Thống kê](screenshots/buoc4.png) | Completed có 2 đơn, tổng 16.000.000 đ. Pending còn 1 đơn, tổng 15.500.000 đ. Chưa thể suy ra số tiền thực thu. |
| 30 | [05 · Xóa đơn mẫu](screenshots/buoc5.png) | Tìm lại ORD001 trả về `null`. ORD002 và ORD003 còn nguyên, tổng 16.500.000 đ. |
| 31 | [Kiểm chứng](screenshots/price.png) | Laptop giả định 14 triệu cho tổng tính thử 14,5 triệu đồng. Đơn cũ vẫn là 15,5 triệu đồng. |

Chọn **Kiểm chứng giá ORD003** sau bước 05. Nhập mức giá khác rồi nhấn Enter để tính thử. Cả đơn hàng lẫn danh mục đều được giữ nguyên. **Lặp lại từ đầu** mở lại màn hình khám phá. Nếu buổi tập bị gián đoạn, xem [hướng dẫn tiếp tục và đặt lại](docs/demo_guide.md#khôi-phục-giữa-buổi).

![So sánh giá lúc mua và giá giả định](screenshots/price.png)

## Kiểm thử và xử lý sự cố

Khi MongoDB đang chạy, mở PowerShell thứ hai tại thư mục dự án và chạy

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Bộ kiểm thử gồm **34 ca**, trong đó có ba lượt chạy liên tiếp, khôi phục sau khi tải lại, thử nhiều mức giá và kiểm tra dữ liệu trước và sau phép tính. Mỗi ca tạo rồi xóa một database tạm trên `127.0.0.1:27017`. Bộ kiểm thử luôn dùng địa chỉ này, kể cả khi ứng dụng trỏ tới Atlas.

| Hiện tượng | Cách xử lý |
| --- | --- |
| Không tìm thấy Python 3.11 | Chạy `py -0p` để xem phiên bản đã cài. Nếu có 3.12, dùng `py -3.12` ở bước 2. |
| Docker báo tên container đã tồn tại | Kiểm tra bằng `docker ps -a --filter name=salesdb-seminar`. Nếu đúng container demo đã tạo, dùng `docker start salesdb-seminar`. |
| Không kết nối được MongoDB | Mở Docker Desktop, kiểm tra `docker ps` và chạy lại lệnh ping ở bước 3. |
| Cổng 8501 đang được dùng | Nếu SalesDB đã chạy, mở lại trang hiện tại. Nếu ứng dụng khác dùng cổng, đổi sang `--server.port 8502` rồi mở [cổng 8502](http://127.0.0.1:8502). |
| Bước Create bị chặn | Kiểm tra hai đơn nền, tên và giá SP001 trong [dữ liệu mẫu](data/products.json). Nếu có đơn ngoài kịch bản, dùng database demo riêng để tránh mất dữ liệu. |


## Mục tiêu

- Giải thích bối cảnh ra đời của NoSQL và lý do sử dụng NoSQL bên cạnh cơ sở dữ liệu quan hệ.
- Phân biệt bốn mô hình **Key-Value**, **Document**, **Wide-Column** và **Graph**.
- Phân tích cách lựa chọn mô hình dữ liệu theo yêu cầu của bài toán, không mặc định NoSQL luôn phù hợp hơn SQL.
- Minh họa mô hình Document bằng MongoDB qua tình huống quản lý khách hàng, sản phẩm và đơn hàng trong hệ thống thương mại điện tử.

## Nội dung seminar

1. Bối cảnh NoSQL và so sánh SQL với NoSQL.
2. Tổng quan bốn mô hình dữ liệu NoSQL, đặc điểm, ưu nhược điểm và tình huống sử dụng.
3. Phân tích yêu cầu của hệ thống thương mại điện tử và lý do lựa chọn MongoDB.
4. Thiết kế các collection `customers`, `products` và `orders`.
5. Demo CRUD và truy vấn với MongoDB.
6. Quiz, hỏi đáp và tổng kết.

## Phân công dự kiến

| Thành viên | Nội dung chính | Sản phẩm |
|---|---|---|
| 1 | Giới thiệu, bối cảnh NoSQL, so sánh SQL/NoSQL và điều phối | Slide mở đầu, outline, tổng kết và tài liệu tham khảo |
| 2 | Mô hình Key-Value và Document | Slide, sơ đồ, so sánh và câu hỏi quiz |
| 3 | Mô hình Wide-Column và Graph | Slide, sơ đồ, so sánh và câu hỏi quiz |
| 4 | Use case thương mại điện tử và thiết kế dữ liệu | Slide phân tích, cấu trúc collection và dữ liệu mẫu |
| 5 | MongoDB, CRUD, thống kê và kiểm chứng giá | Môi trường demo, script thao tác và phương án dự phòng |

Các thành viên cùng rà soát nội dung và tổng duyệt. Thành viên 4 và 5 thống nhất cấu trúc dữ liệu demo; thành viên 2 và 3 phối hợp hoàn thiện quiz.

## Kịch bản và thời lượng

| Thời gian | Nội dung |
|---|---|
| 00–08 phút | Giới thiệu, bối cảnh NoSQL và SQL so với NoSQL |
| 08–18 phút | Bốn mô hình NoSQL |
| 18–20 phút | Tổng kết mô hình và chuyển sang tình huống thực tế |
| 20–30 phút | Phân tích thương mại điện tử và thiết kế dữ liệu |
| 30–35 phút | Khám phá document, tham chiếu và dữ liệu nhúng |
| 35–45 phút | Thao tác với ORD001 và kiểm chứng giá ORD003 |
| 45–55 phút | Quiz và tương tác |
| 55–60 phút | Q&A và kết luận |

## Kế hoạch chuẩn bị

1. Chốt đề cương, phạm vi và phân công.
2. Nghiên cứu nội dung, phân tích use case và chuẩn bị MongoDB.
3. Thống nhất thiết kế dữ liệu, dataset và nguồn tham khảo.
4. Hoàn thiện slide, quiz và kiểm thử demo.
5. Review chéo nội dung, tổng duyệt trong giới hạn 60 phút và kiểm tra phương án dự phòng.

## Checklist trước seminar

- [ ] Hoàn thiện nội dung về bốn mô hình NoSQL và so sánh SQL/NoSQL.
- [ ] Thống nhất tình huống thương mại điện tử và thiết kế dữ liệu MongoDB.
- [ ] Kiểm thử CRUD, truy vấn và dữ liệu mẫu.
- [ ] Chuẩn bị 10–20 câu quiz có đáp án và giải thích.
- [ ] Trích dẫn nguồn trên slide và tổng hợp tài liệu tham khảo.
- [ ] Chuẩn bị bản demo dự phòng và tổng duyệt đúng thời lượng.

## Lưu ý học thuật

Diễn giải kiến thức bằng lời của nhóm, trích dẫn nguồn đáng tin cậy và kiểm chứng ví dụ kỹ thuật trong môi trường thực tế. Lựa chọn NoSQL cần dựa trên yêu cầu cụ thể của bài toán; không xem NoSQL là giải pháp luôn tốt hơn SQL.
