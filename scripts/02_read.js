{
  const rows = db.getSiblingDB("SalesDB").orders.find(
    {status: "Pending"}, {_id: 0, orderId: 1, total: 1, status: 1}
  ).sort({orderId: 1}).toArray();
  printjson(rows);
  print("Tổng giá trị đơn đang chờ (đ)", rows.reduce((sum, o) => sum + o.total, 0));
}
