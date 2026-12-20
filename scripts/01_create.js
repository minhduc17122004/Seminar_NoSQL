{
  const sales = db.getSiblingDB("SalesDB");
  const read = name => JSON.parse(require("fs").readFileSync("data/" + name + ".json","utf8"));
  const order = read("demo");
  if (sales.orders.countDocuments({}) !== 2 || !read("orders").every(o => sales.orders.findOne(o)))
    throw Error("Cần đúng hai đơn nền ORD002 và ORD003. Kiểm tra SalesDB.");
  if (!sales.customers.findOne({customerId:order.customerId})) throw Error("Thiếu khách hàng");
  for (const item of order.items) {
    const p = sales.products.findOne({productId:item.productId});
    if (!p || item.price!==p.price || item.product!==p.name) throw Error("Kiểm tra sản phẩm và giá");
  }
  if (order.items.reduce((sum,i)=>sum+i.price*i.quantity,0)!==order.total) throw Error("Sai tổng đơn");
  printjson(sales.orders.insertOne(order));
  printjson(sales.orders.findOne({orderId:"ORD001"}));
}
