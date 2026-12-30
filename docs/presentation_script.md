# Lời dẫn và thao tác cho slide 23–31

Đức phụ trách tình huống và mô hình. Anh Thuật tiếp lời bằng cách mở chính đơn đã phân tích. [Bảng thao tác và ảnh dự phòng](demo_guide.md) dùng cho lúc tổng duyệt.

## Đức · Phần tình huống trong lượt trình bày 10 phút

Dành khoảng 1 phút đầu cho phần chuyển ý từ các mô hình. Bốn trang sau chiếm 9 phút còn lại.

### 23 · Tình huống (1 phút 30 giây)

“An vừa đặt một laptop Core i5, RAM 16 GB giá 15 triệu và một tai nghe Bluetooth giá 500 nghìn. Đơn ORD003 của An có tổng giá trị 15,5 triệu đồng. Giả sử ngày mai cửa hàng hạ giá laptop xuống 14 triệu. Khi An mở lại đơn cũ, bạn ấy sẽ thấy tổng bao nhiêu?”

Mời lớp dự đoán và giữ lại hai con số 14,5 và 15,5 triệu để cuối phần demo đối chiếu. “Còn một câu hỏi nữa. Laptop cần lưu CPU và RAM, trong khi tai nghe cần lưu kết nối và thời lượng pin. Ta tổ chức hai loại sản phẩm này ra sao?”

### 24 · Phân tích yêu cầu nghiệp vụ (2 phút)

“Nhân viên nhận cuộc gọi của An sẽ cần tìm cách liên hệ, xem đơn có mấy món và giá từng món lúc mua. Nếu An hỏi pin tai nghe dùng được bao lâu, nhân viên lại phải tra thông số sản phẩm. Với quản lý cửa hàng, câu hỏi là hôm nay còn những đơn nào đang chờ và mỗi trạng thái có tổng giá trị bao nhiêu.”

Chỉ lần lượt vào hai cột trên slide. “Mỗi câu hỏi quyết định dữ liệu nào cần được lưu cùng nhau. Từ đây ta có thể chọn cách lưu phù hợp.”

### 25 · Vì sao chọn MongoDB? (2 phút)

“Cùng một collection sản phẩm, ta cho mỗi loại một bộ thông số riêng trong specs. Còn những món thường được đọc cùng đơn thì nhúng vào items. Nhờ vậy, nhân viên đọc trọn đơn bằng một lần tìm. find lọc các đơn đang chờ, aggregate nhóm theo trạng thái và cộng tổng tiền.”

“SQL cũng có thể lưu giá lúc đặt. Lý do nhóm chọn MongoDB cho tình huống này là sự đa dạng của thông số và nhu cầu đọc trọn đơn. Khi dữ liệu lớn, MongoDB còn hỗ trợ phân mảnh theo shard key. Hôm nay chúng ta dùng một máy chủ để minh họa cách tổ chức và truy vấn dữ liệu.”

### 26 · Thiết kế mô hình dữ liệu SalesDB (3 phút 30 giây)

Chỉ từ ORD003 sang CUS001, SP001 và SP002. “Mã khách dùng để tra hồ sơ An. Mã sản phẩm dùng để tra thông số tại danh mục. Nếu nhà sản xuất bổ sung thông số, ta có thể cập nhật hồ sơ sản phẩm mà vẫn giữ dữ liệu đơn.”

“Trong mỗi dòng hàng, nhóm lưu cả tên, số lượng và đơn giá lúc đặt. Nhân số lượng với đơn giá từng dòng, rồi cộng lại, ta được 15,5 triệu đồng. Cách này lặp một phần dữ liệu nhưng cho phép xem lại giá đã bán. Khi tạo đơn, phải kiểm tra tổng khớp với từng dòng.”

**Bàn giao.** “Mời anh Thuật mở ORD003 để cả lớp thấy hai cách lưu ngay trên dữ liệu thật. Trước khi giả định giảm giá, nếu An đặt thêm một laptop thì danh sách đơn đang chờ sẽ đổi thế nào?”

## Anh Thuật · 15 phút

### 27 · Đơn hàng trong MongoDB (5 phút)

Mở **Trình diễn → Ba collection**. “SalesDB có customers, products và orders. Hiện tại có hai đơn. ORD002 của Bình đã hoàn tất, ORD003 của An đang chờ. ORD001 là đơn chúng ta sắp tạo. Mã đơn chỉ định danh đơn hàng.”

Mở **So sánh sản phẩm**. “Cùng là sản phẩm, hai document đều có tên và giá, nhưng chỉ laptop có specs.cpu và specs.ram. Chỉ tai nghe có specs.connection và specs.batteryHours. Ở đây ta tìm thấy câu trả lời cho An là 30 giờ.”

Mở **Đơn ORD003**. Lần lượt chọn ba mục làm nổi bật. “MongoDB lưu document dưới dạng BSON. Đây là bản JSON rút gọn để dễ đọc. Đi từ SalesDB đến orders, tìm document ORD003, vào mảng items, lấy trường price của phần tử đầu tiên. Con số là 15 triệu đồng. Mã sản phẩm còn cho phép tra thông số gốc khi cần.”

“Streamlit gửi lệnh qua PyMongo. Mình có thể xem dữ liệu trong Compass và chạy các lệnh tương đương bằng mongosh.” Chỉ dùng một luồng ghi trong mỗi lượt.

### 28 · Tạo và tìm đơn hàng (2 phút)

“An đặt thêm một laptop SP001 trước đợt giảm giá. Hãy đoán xem bây giờ có mấy đơn chờ.” Bấm **01**, chỉ vào ORD001 giá 15 triệu. Bấm **02**, đối chiếu ORD001 và ORD003. “find chọn Pending, còn phần chiếu giới hạn kết quả ở mã đơn, trạng thái và tổng tiền. Hai đơn có tổng giá trị 30,5 triệu. ORD002 đã hoàn tất nên được lọc ra.”

### 29 · Cập nhật và thống kê (3 phút)

Bấm **03**. “Bộ lọc kiểm tra đơn mẫu đang chờ. $set chỉ đổi status. Một đơn khớp, một đơn thay đổi, tổng giá trị vẫn là 15 triệu.”

Bấm **04**. “Mỗi document đầu vào là một đơn. $sum cộng total để có giá trị, cộng 1 để đếm đơn. $push gom mã để lớp đối chiếu. Nhóm Completed có ORD001 và ORD002, 15 cộng 1 bằng 16 triệu. Nhóm Pending chỉ còn ORD003 với 15,5 triệu.”

Hỏi lớp trước khi giải thích. “31,5 triệu có phải số tiền đã thu? Dữ liệu cho biết giá trị đơn hàng. Muốn xác định thực thu, ta cần thêm thông tin thanh toán.”

### 30 · Xóa đơn mẫu (2 phút)

“Để trả dữ liệu về ban đầu, mình kiểm tra orderId, _id riêng của bản ghi trình diễn và trạng thái Completed.” Bấm **05**. “Một bản ghi bị xóa, tìm lại trả null. Hai đơn nền vẫn còn, tổng 16,5 triệu. Bình nhận tại quầy nên có pickupStoreId, An nhận tại nhà nên có shippingAddress. Cửa hàng thường giữ lịch sử đơn đã hủy để đối soát.”

### 31 · Kiểm chứng giá ORD003 (3 phút)

“Quay lại câu hỏi Đức đặt ra. Nếu ngày mai laptop còn 14 triệu, An sẽ thấy 14,5 hay 15,5 triệu?” Đợi lớp trả lời rồi bấm **Kiểm chứng giá ORD003**.

“Cột lúc đặt lấy giá từ mỗi món trong đơn. Cột giả định chỉ thay giá laptop trong phép tính. Tổng lưu trên ORD003 và tổng tính từ các món đều là 15,5 triệu. Con số 14,5 triệu là giá trị nếu mua hai món theo mức giá giả định.”

Nếu còn thời gian, gõ 13000000, nhấn Enter và chỉ vào tổng 13,5 triệu. “Giá trị đơn cũ vẫn giữ nguyên. Chúng ta vừa trả lời cả hai câu hỏi về thông số riêng và giá lúc đặt. Mời Ngân tiếp tục phần quiz.”

## Quiz

**1. Khách chọn nhận tại cửa hàng. Dữ liệu nào phù hợp nhất với ví dụ?**
A. Bắt buộc ghi địa chỉ nhà · B. Ghi pickupStoreId · C. Xóa orderId · D. Bỏ toàn bộ items

**Đáp án B.** Mã điểm nhận mô tả đúng nghiệp vụ mà vẫn giữ các trường cần cho mọi đơn.

**2. Làm sao hiển thị đúng giá trên đơn cũ sau khi laptop giảm giá?**
A. Luôn lấy giá hiện tại · B. Bỏ giá khỏi đơn · C. Giữ giá trong items lúc mua · D. Đổi mã khách

**Đáp án C.** Giá trong dòng hàng là giá ở thời điểm bán.

**3. Sau khi tạo ORD001, trước cập nhật, bộ lọc Pending trả về những đơn nào?**
A. ORD001 và ORD003 · B. Chỉ ORD002 · C. ORD001 và ORD002 · D. Cả ba

**Đáp án A.** ORD002 đã hoàn tất.

**4. Trong $group, biểu thức nào đếm số đơn khi đầu vào là một document cho mỗi đơn?**
A. `{$sum:"$total"}` · B. `{$max:"$total"}` · C. `{$avg:"$total"}` · D. `{$sum:1}`

**Đáp án D.** Mỗi document đóng góp một đơn vị cho nhóm của mình.

## Bốn câu phản biện

1. **Đức · Schema linh hoạt có cho phép mọi giá trị không?** Nhóm chọn quy tắc cho các trường dùng chung như status và quantity. Các thông số riêng vẫn có thể thay đổi.
2. **Đức · Tại sao không dùng SQL?** SQL vẫn biểu diễn được đơn hàng và thuộc tính linh hoạt. Nhóm chọn Document để đọc danh sách món cùng đơn và minh họa thông số đa dạng. Khi cần nhiều ràng buộc liên bảng, SQL có thể thuận lợi hơn.
3. **Anh Thuật · Tại sao unique index chưa đủ?** Chỉ mục ngăn mã trùng trong một collection. Việc khách hàng có tồn tại hay không cần kiểm tra riêng.
4. **Anh Thuật · Có nên xóa đơn bán hàng thật?** Bước xóa ở đây chỉ để minh họa CRUD và dọn đơn mẫu. Hệ thống thật thường lưu trạng thái hủy và lịch sử để đối soát.
