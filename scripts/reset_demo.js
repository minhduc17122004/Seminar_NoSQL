// Chỉ bỏ ORD001 do kịch bản này tạo, giữ lại đơn của người dùng.
printjson(db.getSiblingDB("SalesDB").orders.deleteOne({orderId:"ORD001",_id:"seminar-salesdb-ORD001"}));
load("scripts/00_setup.js");
