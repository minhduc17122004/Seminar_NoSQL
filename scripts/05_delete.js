{
  const orders = db.getSiblingDB("SalesDB").orders;
  const result = orders.deleteOne({
    orderId: "ORD001", _id: "seminar-salesdb-ORD001", status: "Completed"
  });
  if (result.deletedCount !== 1) throw Error("Cần đúng đơn mẫu đã hoàn tất.");
  const rows = orders.find({}, {_id: 0, orderId: 1, total: 1}).sort({orderId: 1}).toArray();
  printjson({
    deletedCount: result.deletedCount,
    findOne: orders.findOne({orderId: "ORD001"}),
    remaining: rows.map(o => o.orderId),
    total: rows.reduce((sum, o) => sum + o.total, 0)
  });
}
