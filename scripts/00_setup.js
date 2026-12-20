// Chạy từ thư mục gốc của repository.
{
  const sales = db.getSiblingDB("SalesDB");
  const read = name => JSON.parse(require("fs").readFileSync("data/" + name + ".json", "utf8"));
  for (const [name, key] of Object.entries({customers:"customerId", products:"productId", orders:"orderId"})) {
    const info = sales.getCollectionInfos({name})[0];
    if (!info) {
      sales.createCollection(name, name === "orders" ? {validator:read("validator")} : {});
      sales[name].createIndex({[key]:1}, {unique:true});
    } else {
      const valid = sales[name].getIndexes().some(i => i.unique && i.key[key]===1 && Object.keys(i.key).length===1);
      if (!valid || (name==="orders" && JSON.stringify(info.options.validator)!==JSON.stringify(read("validator"))))
        throw Error("Collection khác cấu hình mẫu. Hãy dùng máy chủ riêng cho demo.");
    }
    for (const doc of read(name))
      sales[name].updateOne({[key]:doc[key]}, {$setOnInsert:doc}, {upsert:true});
    print(name, sales[name].countDocuments({}));
  }
}
