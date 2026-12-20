# Lời dẫn cho trang 15–22

Đức trình bày 10 phút, anh Thuật trình bày 15 phút bao gồm thời gian thao tác. Dùng [kịch bản thực hành](demo_guide.md) để đối chiếu khi tập.

## 15. Laptop và tai nghe có cần cùng bộ thông số?

**Đức · 2 phút**

Giả sử An mua một laptop giá 15 triệu và một tai nghe giá 500 nghìn. Nhân viên mở đơn ORD003 và thấy cả hai món, tổng cộng 15,5 triệu đồng. Câu hỏi đầu tiên là nên lưu thông tin nào về từng sản phẩm.

Nếu thêm một mẫu tai nghe mới, cửa hàng cần biết thời lượng pin. Laptop lại có RAM và CPU. Ta có thể đặt cả hai trong products và để mỗi sản phẩm mang bộ thông số phù hợp với nó.

Nếu tuần sau laptop giảm giá, khi mở lại ORD003, An nên thấy giá nào?

## 16. Trường nào cần có để trả lời câu hỏi?

**Đức · 3 phút**

Cửa hàng cần liên hệ với khách. Hồ sơ của An có thể có email, còn khách khác có số điện thoại. Trường liên hệ có thể khác nhau nhưng mã khách giúp hệ thống tìm đúng người, kể cả khi hai người trùng tên.

Đơn giao tận nhà có thể có shippingAddress. Đơn nhận tại quầy có thể có pickupStoreId. Khi cần liệt kê các đơn đang chờ, nhân viên vẫn dùng cùng trường status. Để tìm đơn của riêng An, ta lọc thêm customerId.

Nếu một đơn thiếu địa chỉ, hãy kiểm tra cách nhận hàng trước khi kết luận dữ liệu bị thiếu.

## 17. Chọn mô hình theo truy vấn của cửa hàng

**Đức · 2 phút**

Có ba nhu cầu chính. Thông số sản phẩm thay đổi theo loại hàng. Khi mở đơn, nhân viên muốn đọc tất cả các món cùng lúc. Cuối ngày, cửa hàng cần lọc và tổng hợp theo trạng thái. MongoDB đáp ứng cả ba nhu cầu này.

Nếu cần tra giỏ hàng theo mã phiên, có thể dùng Key-Value. Nếu cần lưu nhật ký lớn theo thời gian, có thể cân nhắc Wide-Column. Graph giúp tìm quan hệ mua kèm. SQL vẫn phù hợp với thanh toán có nhiều ràng buộc. MongoDB cũng hỗ trợ giao dịch ACID.

Vậy dữ liệu nào nên nằm ngay trong đơn và dữ liệu nào chỉ cần tham chiếu bằng mã?

## 18. Mã để tra cứu, giá để lưu lịch sử

**Đức · 3 phút**

Ba đoạn trên slide là ví dụ rút gọn. CUS001 xác định khách An. SP001 là laptop có specs gồm ram và cpu. Một tai nghe SP002 có thể chỉ có specs.connection. Nhóm có thể bổ sung trường khác khi phát sinh nhu cầu.

Trong đơn ORD001, customerId trỏ đến khách, productId xác định sản phẩm. Mảng items giữ tên và giá lúc mua. Vì vậy, khi danh mục đổi giá, đơn cũ vẫn giữ nguyên. Đổi lại, ta phải lưu lặp một phần thông tin sản phẩm.

Đức chuyển lời cho anh Thuật bằng câu hỏi “Nếu An đặt thêm một laptop, SalesDB sẽ thay đổi ra sao?”

## 19. Từ cơ sở dữ liệu đến một trường trong đơn

**Anh Thuật · 5 phút**

MongoDB là hệ quản trị cơ sở dữ liệu hướng tài liệu. Ta đọc từ lớn đến nhỏ. SalesDB là database, orders là một collection, đơn ORD003 là một document và status là một field. MongoDB lưu document dưới dạng BSON, còn ví dụ trên slide dùng JSON cho dễ đọc.

Atlas cung cấp môi trường đám mây. Nhóm cũng có thể dùng MongoDB cục bộ. Với cả hai cách, mongosh dùng để nhập lệnh và Compass giúp quan sát các document. Bắt đầu với ORD002 đã hoàn tất và ORD003 đang chờ. ORD001 chưa tồn tại.

Hãy dự đoán có bao nhiêu đơn đang chờ nếu An đặt thêm một laptop.

## 20. Tạo ORD001 rồi lọc các đơn đang chờ

**Anh Thuật · 3 phút**

An đặt một laptop SP001. Trước khi thêm, cần xác nhận CUS001 và SP001 tồn tại, kiểm tra số lượng rồi tính tổng từ các dòng hàng. Một chiếc giá 15 triệu đồng nên tổng của ORD001 là 15 triệu. Nhóm chọn trạng thái ban đầu là Pending.

Ở bước đọc, bộ lọc chọn những đơn đang chờ. Phép chiếu quyết định các trường cần hiện. Dự kiến hai đơn thỏa điều kiện là ORD001 và ORD003. ORD002 đã hoàn tất nên không xuất hiện. Ở đây ta lọc tất cả đơn Pending, chưa giới hạn theo khách.

Giờ nhân viên xử lý xong ORD001. Đơn nào sẽ còn trong danh sách chờ?

## 21. Một đơn đổi nhóm, tổng giá trị vẫn giữ nguyên

**Anh Thuật · 4 phút**

Bắt đầu ở bước 03. Chỉ đổi status của ORD001 thành Completed. Trước khi đổi, nhóm Pending có 30,5 triệu, còn Completed có 1 triệu. Sau khi đổi, 15 triệu từ ORD001 chuyển từ nhóm chờ sang nhóm hoàn tất.

Đến bước 04, gom theo status và tính hai đại lượng. Cộng total cho biết tổng giá trị, còn cộng 1 cho từng đơn cho biết số lượng. Completed gồm 15 triệu và 1 triệu. Pending chỉ còn ORD003 trị giá 15,5 triệu. Dòng cả hai nhóm là phép cộng để đối chiếu.

31,5 triệu là tổng giá trị ba đơn, gồm cả đơn đang chờ. Số này chưa cho biết cửa hàng đã thu được bao nhiêu tiền.

## 22. Xóa đúng đơn mẫu và kiểm tra lại

**Anh Thuật · 3 phút**

Chỉ chọn mã ORD001. Sau khi xóa, kết quả mong đợi là một đơn bị xóa. Khi tìm lại theo mã, findOne() trả về null. Kiểm tra thêm ORD002 và ORD003 để xác nhận hai đơn nền vẫn còn.

Đây là bước dọn dữ liệu phục vụ buổi trình diễn. Trong hệ thống bán hàng thực, nhóm có thể lưu trạng thái Cancelled để giữ lịch sử hủy đơn. Các trạng thái Pending, Completed và Cancelled là quy ước của ví dụ SalesDB.

Kết lại bằng một câu hỏi cho lớp. Nếu thêm đồng hồ thông minh có trường chống nước, cần sửa lại những document laptop nào?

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
