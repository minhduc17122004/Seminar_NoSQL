printjson(db.getSiblingDB("SalesDB").orders.aggregate([
  {$sort: {orderId: 1}},
  {$group: {
    _id: "$status", totalValue: {$sum: "$total"},
    count: {$sum: 1}, orderIds: {$push: "$orderId"}
  }},
  {$sort: {_id: 1}}
]).toArray());
