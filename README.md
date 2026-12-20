# Seminar: Các hệ quản trị cơ sở dữ liệu NoSQL

Kế hoạch và tài liệu chuẩn bị seminar cho học phần **Cơ sở dữ liệu (IT004)**, chủ đề **Topic 04 – NoSQL Database Systems**. Nhóm gồm 5 thành viên, thời lượng trình bày tối đa 60 phút.

## SalesDB · Demo MongoDB

**[Cài đặt](docs/installation.md) · [Kịch bản 10 phút](docs/demo_guide.md) · [Mô hình dữ liệu](docs/database_design.md) · [Lời dẫn, quiz và Q&A](docs/presentation_script.md) · [Ảnh dự phòng](screenshots/)**

![Tổng quan ứng dụng SalesDB](screenshots/dashboard.png)

Ứng dụng Streamlit dùng PyMongo để thao tác trên MongoDB thật. Có thể quản lý hồ sơ khách, sản phẩm và các đơn nhiều món, xem JSON, thống kê hoặc chuyển qua phần trình diễn từng bước. Ví dụ minh họa schema linh hoạt bằng các bộ thông số sản phẩm và hình thức nhận hàng khác nhau.

### Chạy nhanh

Dùng Python 3.11 hoặc 3.12 và MongoDB thử nghiệm đang chạy tại 127.0.0.1:27017. Mở terminal tại thư mục gốc trong môi trường Python riêng, thực hiện lần lượt:

```sh
python -m pip install -r requirements.txt
python -m app.database
python -m streamlit run app.py
```

Mở [giao diện local](http://127.0.0.1:8501) rồi chọn **Mở phần trình diễn**. Để chạy từng lệnh trong mongosh, xem [kịch bản](docs/demo_guide.md). Để dùng Atlas, xem [hướng dẫn](docs/installation.md). Không lưu URI có mật khẩu trong mã nguồn.

### Kiểm tra trước khi trình bày

- Cơ sở dữ liệu **SalesDB** có 2 khách, 2 sản phẩm, 2 đơn ORD002 và ORD003. ORD001 chỉ được tạo ở bước 1.
- Chạy lần lượt Create → Read → Update → Aggregate → Delete. Sau bước 4, hai đơn Completed tổng 16 triệu đồng và một đơn Pending 15,5 triệu đồng.
- Trên máy có MongoDB cục bộ, cài `python -m pip install -r requirements-dev.txt` và chạy `python -m pytest -q`. Bộ kiểm thử dùng database tạm riêng.
- Chỉ dùng dữ liệu giả và máy chủ demo. Ứng dụng phục vụ học tập trên máy cục bộ, chưa có xác thực người dùng.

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
| 5 | MongoDB và demo CRUD | Môi trường demo, script thao tác và phương án dự phòng |

Các thành viên cùng rà soát nội dung và tổng duyệt. Thành viên 4 và 5 thống nhất cấu trúc dữ liệu demo; thành viên 2 và 3 phối hợp hoàn thiện quiz.

## Kịch bản và thời lượng

| Thời gian | Nội dung |
|---|---|
| 00–08 phút | Giới thiệu, bối cảnh NoSQL và SQL so với NoSQL |
| 08–18 phút | Bốn mô hình NoSQL |
| 18–20 phút | Tổng kết mô hình và chuyển sang tình huống thực tế |
| 20–30 phút | Phân tích thương mại điện tử và thiết kế dữ liệu |
| 30–35 phút | Giới thiệu MongoDB và môi trường demo |
| 35–45 phút | Demo CRUD và truy vấn |
| 45–55 phút | Quiz và tương tác |
| 55–60 phút | Q&A và kết luận |

## Demo MongoDB

Demo sử dụng một đơn hàng mẫu trong collection `orders`, thực hiện lần lượt:

- **Create:** thêm đơn hàng.
- **Read:** tìm đơn hàng theo trạng thái.
- **Update:** cập nhật trạng thái đơn hàng.
- **Aggregate:** đếm và tính tổng giá trị đơn theo trạng thái.
- **Delete:** xóa đơn hàng mẫu.

Chuẩn bị trước database, collection, dữ liệu và kiểm thử lệnh. Chỉ sử dụng dữ liệu mẫu, không đưa thông tin cá nhân thật vào demo. Chuẩn bị ảnh chụp màn hình hoặc video dự phòng nếu môi trường demo trực tiếp gặp sự cố.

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
