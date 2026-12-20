# Mô hình dữ liệu SalesDB

Các document có thể mang thuộc tính khác nhau. Ta thống nhất phần dữ liệu cần để truy vấn và cho phép bổ sung trường theo nghiệp vụ. Các tệp JSON chỉ là một bộ ví dụ.

| Collection | Mã có chỉ mục duy nhất | Ví dụ về tính linh hoạt |
|---|---|---|
| [customers](../data/customers.json) | customerId | An có email, city. Bình có phone và member gồm hạng, điểm. |
| [products](../data/products.json) | productId | Laptop có RAM, CPU và bảo hành. Tai nghe có kết nối, thời lượng pin và danh sách màu. |
| [orders](../data/orders.json) | orderId | Đơn lấy tại quầy có pickupStoreId. Đơn giao tận nhà có shippingAddress. |

```text
SalesDB
  customers                 products
    customerId ◄──┐           productId ◄──┐
                  │                        │
  orders          │                        │
    customerId ───┘                        │
    orderId, status, total                 │
    items[]                                │
      productId ───────────────────────────┘
      product, quantity, price
```

## Khi nào nhúng, khi nào tham chiếu?

- Đơn hàng được đọc cùng các dòng hàng, nên lưu chúng trong items. Nhân viên xem trọn đơn bằng một lần đọc. Lưu tên và giá bán tại lúc đặt giúp hiển thị lịch sử sau khi sản phẩm đổi giá.
- Mã khách và mã sản phẩm tham chiếu về hồ sơ gốc. Cách này tránh sao chép toàn bộ thông tin liên hệ hoặc cấu hình sản phẩm. Đổi lại, cần theo dõi phần dữ liệu lặp và kích thước mảng.
- Ví dụ, với SP003 có thể lưu thêm `{"specs":{"waterproof":true},"sizes":[40,42]}` mà không phải cập nhật SP001 và SP002. Trong app, nhập cả productId, name và price khi tạo sản phẩm.
- Thử đổi giá laptop **sau khi diễn**, rồi xem giá cũ trong ORD003. Đưa giá về 15000000 trước lần tập sau.

## Ranh giới kiểm tra

MongoDB duy trì _id và ba unique index trên các mã nghiệp vụ. [Validator](../data/validator.json) của orders yêu cầu mã đơn, mã khách, ít nhất một dòng hàng, tổng tiền nguyên không âm và trạng thái Pending, Completed hoặc Cancelled. Mỗi dòng cần productId, product, quantity nguyên dương và price nguyên không âm. Các trường khác được phép bổ sung.

Ứng dụng kiểm tra khách và từng sản phẩm, lấy giá từ products rồi tính tổng số lượng × đơn giá theo VND. App từ chối xóa hồ sơ có đơn tham chiếu. Khi nhập bằng mongosh, tập lệnh kiểm mã và đối chiếu tổng của đơn mẫu. Việc ghi tùy ý ngoài các luồng này có thể bỏ qua logic ứng dụng.

Đây là demo một người dùng, không có xác thực ứng dụng. Chỉ dùng dữ liệu giả, giữ app và MongoDB cục bộ trên loopback. Kiểm tra tham chiếu trước khi ghi không tạo ràng buộc khóa ngoại khi có nhiều người ghi đồng thời. Hệ thống thật cần chính sách phân quyền, đồng thời, kiểm toán và xử lý giao dịch. MongoDB cũng hỗ trợ giao dịch nhiều document trên cấu hình phù hợp.

## Nguồn

- Chuc Nguyen Van, [MongoDB Introduction](https://www.youtube.com/watch?v=dmS6t9tNzys) — schema linh hoạt, mô hình tài liệu, công cụ và ứng dụng Python.
- MongoDB Manual, [Data Modeling](https://www.mongodb.com/docs/manual/data-modeling/) và [Embedded Data](https://www.mongodb.com/docs/manual/data-modeling/embedding/).
- MongoDB Manual, [Schema Validation](https://www.mongodb.com/docs/manual/core/schema-validation/) và [Unique Indexes](https://www.mongodb.com/docs/manual/core/index-unique/).
- MongoDB Manual, [CRUD](https://www.mongodb.com/docs/manual/crud/), [$group](https://www.mongodb.com/docs/manual/reference/operator/aggregation/group/) và [Transactions](https://www.mongodb.com/docs/manual/core/transactions/).
