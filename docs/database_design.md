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
## Kiểm chứng giá lúc mua ở slide 31

Cả [Streamlit](../app/services.py) và [mongosh](../scripts/06_verify_price.js) dùng cùng [pipeline](../scripts/price_pipeline.json) trên MongoDB 8.0.17. Truy vấn dùng tùy chọn `let` của MongoDB 5.0 trở lên. Giá giả định là số nguyên VND từ 0 đến 1 tỷ đồng. Không sửa giá sản phẩm trước hay sau khi chạy.

1. `$match` chọn ORD003. `$unwind` tách các dòng hàng.
2. `$set` trong pipeline tạo trường tạm. `$cond` chỉ gán giá thử cho SP001. Sản phẩm khác giữ nguyên đơn giá lúc mua.
3. `$group` lấy tổng đã lưu một lần bằng `$first`. Với mỗi cách tính, `$multiply` nhân số lượng với đơn giá và `$sum` cộng lại. Không cộng lặp tổng đơn sau khi tách mảng.
4. `stored` và `atPurchase` phải bằng 15.500.000 đ với dữ liệu mẫu. Nếu không khớp, ứng dụng báo lỗi. Thử laptop 14.000.000 đ thì `simulated` là 14.500.000 đ. Pipeline không có bước ghi kết quả vào collection.

Ở slide 29, mỗi document đầu vào là một đơn. Bước thống kê theo trạng thái không tách mảng hàng hóa. Nhờ vậy `$sum: 1` đếm số đơn chính xác. `$push` liệt kê mã đơn để đối chiếu trên bộ dữ liệu nhỏ này.

## Ranh giới kiểm tra

MongoDB duy trì _id và ba unique index trên các mã nghiệp vụ. [Validator](../data/validator.json) của orders yêu cầu mã đơn, mã khách, ít nhất một dòng hàng, tổng tiền nguyên không âm và trạng thái Pending, Completed hoặc Cancelled. Mỗi dòng cần productId, product, quantity nguyên dương và price nguyên không âm. Các trường khác được phép bổ sung.

Ứng dụng kiểm tra khách và từng sản phẩm, lấy giá từ products rồi tính tổng số lượng × đơn giá theo VND. App từ chối xóa hồ sơ có đơn tham chiếu. Khi nhập bằng mongosh, tập lệnh kiểm mã và đối chiếu tổng của đơn mẫu. Việc ghi tùy ý ngoài các luồng này có thể bỏ qua logic ứng dụng.

Đây là demo một người dùng, không có xác thực ứng dụng. Chỉ dùng dữ liệu giả, giữ app và MongoDB cục bộ trên loopback. Kiểm tra tham chiếu trước khi ghi không tạo ràng buộc khóa ngoại khi có nhiều người ghi đồng thời. Hệ thống thật cần chính sách phân quyền, đồng thời, kiểm toán và xử lý giao dịch. MongoDB cũng hỗ trợ giao dịch nhiều document trên cấu hình phù hợp.

## Nguồn

- Chuc Nguyen Van, [MongoDB Introduction](https://www.youtube.com/watch?v=dmS6t9tNzys) — schema linh hoạt, mô hình tài liệu, công cụ và ứng dụng Python.
- MongoDB Manual, [Data Modeling](https://www.mongodb.com/docs/manual/data-modeling/) và [Embedded Data](https://www.mongodb.com/docs/manual/data-modeling/embedding/).
- MongoDB Manual, [Schema Validation](https://www.mongodb.com/docs/manual/core/schema-validation/) và [Unique Indexes](https://www.mongodb.com/docs/manual/core/index-unique/).
- MongoDB Manual, [CRUD](https://www.mongodb.com/docs/manual/crud/), [$group](https://www.mongodb.com/docs/manual/reference/operator/aggregation/group/) và [Transactions](https://www.mongodb.com/docs/manual/core/transactions/).
