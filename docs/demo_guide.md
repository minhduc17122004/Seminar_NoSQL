# Chạy demo trong 10 phút

**Trước giờ học** · Dùng một máy, một người thao tác và một máy chủ MongoDB cho mỗi lượt. Chuẩn bị theo [hướng dẫn cài đặt](installation.md). Không mở đồng thời hai luồng ghi cùng đơn mẫu. Compass có thể mở để xem và làm mới kết quả.

## Cách 1 · Giao diện trình diễn

Chọn **Tổng quan → Mở phần trình diễn**. Mỗi lần bấm, Python thực hiện một bước trên MongoDB. Khung trái minh họa lệnh MQL tương đương, khung phải chứa kết quả JSON. Mỗi bước có ảnh dự phòng ở cột cuối.

| Phút | Bước | Điều cần đối chiếu | Ảnh |
|---|---|---|---|
| 0–2 | Create | An mua 1 laptop SP001. ORD001 có giá trị 15.000.000 đ và trạng thái Pending. | [01](../screenshots/buoc1.png) |
| 2–3 | Read | Bộ lọc Pending trả về ORD001 và ORD003. Chỉ lấy mã, trạng thái và tổng tiền. | [02](../screenshots/buoc2.png) |
| 3–5 | Update | matchedCount và modifiedCount đều bằng 1. ORD001 chuyển sang Completed. | [03](../screenshots/buoc3.png) |
| 5–7 | Aggregate | Completed có 2 đơn tổng 16.000.000 đ. Pending có 1 đơn 15.500.000 đ. | [04](../screenshots/buoc4.png) |
| 7–8 | Delete | deletedCount bằng 1. Tìm lại trả về null. ORD002 và ORD003 còn nguyên. | [05](../screenshots/buoc5.png) |
| 8–10 | Xem JSON | So sánh hai sản phẩm và hai cách nhận hàng, chốt lại cách dùng trường chung và riêng. | [Tổng quan](../screenshots/dashboard.png) |

**Kiểm chứng bằng tay** · ORD002 gồm hai tai nghe, mỗi chiếc 500.000 đ. ORD003 gồm laptop và tai nghe. Sau khi đổi trạng thái, ORD001 và ORD002 cộng lại là 16 triệu đồng. Tổng giá trị ba đơn là 31,5 triệu đồng, bao gồm cả đơn đang chờ. Xóa ORD001 xong, chỉ còn 16,5 triệu đồng.

## Cách 2 · Mongosh và Compass như bài giảng

Ở thư mục gốc, mở `mongosh`. Nếu kết nối Atlas, dùng URI do Atlas cung cấp. Nạp trước dữ liệu nếu chưa có bằng `load("scripts/00_setup.js")`. Chọn cơ sở dữ liệu và kiểm tra trước khi chiếu.

```js
use SalesDB
show collections
db.customers.findOne({customerId:"CUS001"})
db.products.findOne({productId:"SP001"})
db.orders.findOne({orderId:"ORD001"}) // null
db.orders.find({}, {_id:0,orderId:1,status:1,total:1})
```

Chạy từng dòng sau riêng biệt, chuyển qua Compass và bấm Refresh sau mỗi bước. Các tệp khai báo rõ SalesDB để tránh ghi vào database đang chọn khác.

```js
load("scripts/01_create.js")
load("scripts/02_read.js")
load("scripts/03_update.js")
load("scripts/04_aggregate.js")
load("scripts/05_delete.js")
```

Muốn minh họa thêm sắp xếp như video, sau bước 2 có thể chạy:

```js
db.orders.find({status:"Pending"}, {_id:0,orderId:1,total:1}).sort({total:-1})
```

ORD003 đứng trước ORD001 vì 15.500.000 lớn hơn 15.000.000. Đây là truy vấn chỉ đọc.

## Khi cần phục hồi

- Giữa buổi, nếu máy hoặc mạng lỗi, mở ngay thư mục screenshots đã tải về và chuyển đến ảnh buoc1.png–buoc5.png tương ứng. Diễn giải trên ảnh, không cài lại trước lớp.
- Lỡ dừng giữa chừng, mở **Khôi phục khi buổi tập bị gián đoạn** rồi chọn **Đặt lại đơn trình diễn**. Với mongosh dùng `load("scripts/reset_demo.js")` từ thư mục gốc. Script chỉ xóa ORD001 có đúng _id của kịch bản, bổ sung mã nền bị thiếu, không ghi đè bản ghi đã sửa.
- Nếu đã sửa giá, trạng thái nền hoặc thêm đơn ngoài kịch bản, kiểm tra lại với thư mục data. Cách an toàn là dùng một máy chủ demo riêng. Không xóa hàng loạt dữ liệu.
- Trước khi tập lại, xác nhận không còn ORD001, ORD002 đã hoàn tất, ORD003 đang chờ. Để thống kê khớp slide, chạy Aggregate sau Update và trước Delete.

## Khám phá ứng dụng sau phần diễn

Trong Khách hàng hoặc Sản phẩm, chọn **＋ Thêm mới** trong danh sách hồ sơ. Chỉnh các trường JSON, lưu, tìm theo mã hoặc tên rồi xem document. Thử thêm đồng hồ có thuộc tính waterproof. Ở Đơn hàng, chọn khách, nhiều sản phẩm, nhập số lượng và bổ sung trường JSON tùy nhu cầu. Dùng mã ORD004 trở đi. Có thể lọc đơn, đổi trạng thái hoặc xác nhận xóa đơn thử. Không dùng dữ liệu thật.
