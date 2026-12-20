{
  const orders = db.getSiblingDB("SalesDB").orders;
  printjson(orders.deleteOne({orderId:"ORD001",_id:"seminar-salesdb-ORD001",status:"Completed"}));
  printjson(orders.findOne({orderId:"ORD001"}));
}
