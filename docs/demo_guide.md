# SalesDB · Trình diễn trong 15 phút

Đức giới thiệu tình huống và thiết kế ở slide 23–26. Anh Thuật có 5 phút khám phá ở slide 27, 7 phút cho 5 thao tác và 3 phút kiểm chứng giá. [Lời dẫn và quiz](presentation_script.md) dùng cùng số trang.

## Trước giờ học

1. Làm theo [hướng dẫn chạy trên Windows](../README.md) hoặc [cài đặt cục bộ và Atlas](installation.md). Nạp dữ liệu một lần trên máy chủ thử nghiệm riêng. Dùng một người thao tác, một phiên ghi và dữ liệu giả.
2. Mở **Tổng quan**. Với bộ mẫu mới, cần 2 khách, 2 sản phẩm, 2 đơn với tổng 16.500.000 đ. ORD002 đã hoàn tất. ORD003 đang chờ. ORD001 chưa tồn tại. Mở sẵn [ảnh dự phòng](../screenshots) trên máy.
3. Chọn **Mở phần trình diễn**. Nếu có cảnh báo, kiểm tra đúng máy chủ và bản ghi được báo. Ứng dụng giữ nguyên dữ liệu đã sửa. Các trường bổ sung được phép.
4. Khi diễn bằng Streamlit, chọn **Lệnh mongosh** để giải thích truy vấn, **Kết quả JSON** để đọc phản hồi. Đừng chạy lại lệnh ghi bằng shell trong cùng lượt. Nếu dùng Compass, kết nối cùng máy chủ, vào `SalesDB → orders` rồi làm mới sau từng thao tác.

## Lịch trình

| Phút | Slide | Thao tác trên Streamlit | Cần chỉ cho lớp | Ảnh dự phòng |
|---|---|---|---|---|
| 0–1 | 27 | Mở **Ba collection** | Hai đơn nền và ba mã tra cứu. | [Dữ liệu](../screenshots/overview.png) |
| 1–3 | 23–27 | Chọn **So sánh sản phẩm** | SP001 có CPU, RAM. SP002 có Bluetooth, pin 30 giờ. Có thể chọn hai mã khác. | [Thông số](../screenshots/compare.png) |
| 3–5 | 26–27 | Mở **Đơn ORD003**, chọn lần lượt **Tham chiếu**, **Dữ liệu nhúng**, **Giá lúc đặt** | Trong JSON, chỉ mã khách, mã sản phẩm, mảng `items` và giá món đầu tiên. Mở truy vấn để xem địa chỉ giao hàng. | [ORD003](../screenshots/order.png) · [Giá](../screenshots/focus.png) |
| 5–6 | 28 | 01 · Tạo đơn ORD001 | An mua thêm một laptop trước khi giảm giá. Đơn mới Pending, giá 15 triệu đồng. | [Tạo](../screenshots/buoc1.png) |
| 6–7 | 28 | 02 · Tìm đơn đang chờ | ORD001 và ORD003, tổng 30,5 triệu đồng. Truy vấn chỉ lấy mã, trạng thái và tổng tiền. | [Tìm](../screenshots/buoc2.png) |
| 7–8 | 29 | 03 · Cập nhật ORD001 | Pending → Completed. `matchedCount` và `modifiedCount` đều bằng 1. | [Cập nhật](../screenshots/buoc3.png) |
| 8–10 | 29 | 04 · Thống kê theo trạng thái | Completed có ORD001 và ORD002, tổng 16 triệu. Pending còn ORD003, 15,5 triệu. Tổng 31,5 triệu bao gồm cả đơn chờ. | [Thống kê](../screenshots/buoc4.png) |
| 10–12 | 30 | 05 · Xóa đơn mẫu ORD001 | `deletedCount = 1`, tìm lại trả `null`. Hai đơn còn lại trị giá 16,5 triệu. So sánh `pickupStoreId` với `shippingAddress`. | [Xóa](../screenshots/buoc5.png) |
| 12–15 | 31 | Bấm **Kiểm chứng giá ORD003** | Giữ 14 triệu để khớp slide. Thử nhập `13000000` rồi Enter. Tổng giả định đổi từ 14,5 xuống 13,5 triệu. Đơn đã lưu luôn là 15,5 triệu. Mời Ngân chuyển sang quiz. | [Kiểm chứng](../screenshots/price.png) |

Ở slide 31, mở **Xem phép tính trên MongoDB** nếu lớp hỏi về pipeline. Nhấn **Lặp lại từ đầu** sau khi hoàn tất. Bước này chỉ đặt lại màn hình. Không sửa giá SP001 trong danh mục.

## Phương án mongosh

Dùng một lượt riêng. Chạy `mongosh` trên máy có mã nguồn, tại thư mục chứa `app.py`. Nếu MongoDB chạy trong Docker, có thể cài mongosh trên máy và kết nối qua cổng đã công bố. Tệp JS đọc `data/` và `scripts/` từ thư mục hiện hành. Nếu dùng Atlas, kiểm tra đúng URI trước khi chạy.

```js
use SalesDB
// Chỉ khi chưa nạp dữ liệu trên máy chủ demo
load("scripts/00_setup.js")
show collections
db.customers.findOne({customerId:"CUS001"})
db.products.find({productId:{$in:["SP001","SP002"]}})
db.orders.findOne({orderId:"ORD003"})
db.orders.findOne({orderId:"ORD001"})  // null
db.orders.find({}, {_id:0, orderId:1, total:1, status:1})
```

Chạy **từng dòng**, dừng để cả lớp đọc kết quả và đối chiếu với bảng trên.

```js
load("scripts/01_create.js")
load("scripts/02_read.js")
load("scripts/03_update.js")
load("scripts/04_aggregate.js")
load("scripts/05_delete.js")
load("scripts/06_verify_price.js")
```

Tệp 06 là truy vấn chỉ đọc, có thể chạy độc lập bất cứ khi nào ORD003 còn trong database. Mặc định dùng 14 triệu. Muốn thử mức khác trong cùng phiên, chạy lần lượt

```js
globalThis.trialPrice = 13000000
load("scripts/06_verify_price.js")
delete globalThis.trialPrice
```

So sánh `stored` (tổng đã lưu), `atPurchase` (tính từ từng món) và `simulated` (chỉ thay giá SP001 trong phép tính). Nếu hai giá trị đầu khác nhau, dừng và kiểm tra đơn gốc.

## Khôi phục giữa buổi

- Sau khi tải lại trình duyệt, mở lại **Trình diễn**. Nếu ORD001 đang chờ, tiếp tục ở bước 02. Nếu đã hoàn tất, chạy lại bước 04. Hai bước này chỉ đọc.
- Muốn bỏ lượt đang tập, mở **Khôi phục khi buổi tập bị gián đoạn → Đặt lại đơn trình diễn**. Với mongosh, dùng `load("scripts/reset_demo.js")`. Cả hai nhận diện đơn mẫu theo `_id` và `orderId`. Tệp JS còn bổ sung mã mẫu bị thiếu. Đơn trùng mã nhưng khác định danh được giữ nguyên.
- Nếu đơn khác xen vào hoặc giá/thông tin mẫu bị thay đổi, kiểm tra trên một máy chủ thử riêng. Không xóa hàng loạt và không ghi đè dữ liệu của người khác. Nếu thiếu thời gian, chuyển sang ảnh dự phòng.
- Khi cần kiểm tra sau bước 05, bỏ bộ lọc Pending trong Compass để thấy cả hai đơn.
