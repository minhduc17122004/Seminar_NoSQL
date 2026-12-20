printjson(db.getSiblingDB("SalesDB").orders.find(
  {status:"Pending"}, {_id:0,orderId:1,total:1,status:1}
).sort({orderId:1}).toArray());
