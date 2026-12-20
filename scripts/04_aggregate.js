printjson(db.getSiblingDB("SalesDB").orders.aggregate([
  {$group:{_id:"$status",totalValue:{$sum:"$total"},count:{$sum:1}}},
  {$sort:{_id:1}}
]).toArray());
