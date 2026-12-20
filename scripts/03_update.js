printjson(db.getSiblingDB("SalesDB").orders.updateOne(
  {orderId:"ORD001",_id:"seminar-salesdb-ORD001",status:"Pending"},
  {$set:{status:"Completed"}}
));
