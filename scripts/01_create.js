{
  const sales = db.getSiblingDB("SalesDB");
  const read = name => JSON.parse(require("fs").readFileSync("data/" + name + ".json", "utf8"));
  const order = read("demo");
  // Các trường bổ sung không làm thay đổi kịch bản.
  function contains(value, sample) {
    if (Array.isArray(sample))
      return Array.isArray(value) && sample.length === value.length &&
        sample.every((v, i) => contains(value[i], v));
    if (sample && typeof sample === "object")
      return value && Object.keys(sample).every(k => contains(value[k], sample[k]));
    return value === sample;
  }
  if (sales.orders.countDocuments({}) !== 2) throw Error("Cần đúng hai đơn nền.");
  for (const [table, key] of Object.entries({customers:"customerId", products:"productId", orders:"orderId"})) {
    for (const row of read(table)) {
      if (!contains(sales[table].findOne({[key]: row[key]}), row))
        throw Error("Kiểm tra dữ liệu " + row[key] + " trong " + table);
    }
  }
  if (!sales.customers.findOne({customerId: order.customerId})) throw Error("Thiếu khách hàng");
  for (const item of order.items) {
    const p = sales.products.findOne({productId: item.productId});
    if (!p || item.price !== p.price || item.product !== p.name) throw Error("Kiểm tra sản phẩm và giá");
  }
  if (order.items.reduce((sum, i) => sum + i.price * i.quantity, 0) !== order.total)
    throw Error("Sai tổng đơn");
  const result = sales.orders.insertOne(order);
  printjson({acknowledged: result.acknowledged, document: sales.orders.findOne({orderId:"ORD001"})});
}
