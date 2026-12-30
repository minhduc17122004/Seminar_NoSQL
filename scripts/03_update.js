{
  const orders = db.getSiblingDB("SalesDB").orders;
  const tag = {orderId: "ORD001", _id: "seminar-salesdb-ORD001"};
  const result = orders.updateOne({...tag, status: "Pending"}, {$set: {status: "Completed"}});
  if (result.modifiedCount !== 1) throw Error("Cần đúng đơn mẫu đang chờ.");
  printjson({
    matchedCount: result.matchedCount,
    modifiedCount: result.modifiedCount,
    status: orders.findOne(tag).status
  });
}
