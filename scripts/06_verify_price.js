// Slide 31. Chỉ đọc. Có thể đặt globalThis.trialPrice trước khi load tệp.
{
  const trialPrice = globalThis.trialPrice === undefined ? 14000000 : globalThis.trialPrice;
  if (!Number.isSafeInteger(trialPrice) || trialPrice < 0 || trialPrice > 1000000000)
    throw Error("Giá giả định phải là số nguyên từ 0 đến 1 tỷ đồng.");
  const pipeline = JSON.parse(require("fs").readFileSync("scripts/price_pipeline.json", "utf8"));
  const [result] = db.getSiblingDB("SalesDB").orders.aggregate(
    pipeline, {let: {trialPrice}}
  ).toArray();
  if (!result || !result.lines.some(line => line.productId === "SP001"))
    throw Error("Không tìm thấy ORD003 có laptop SP001.");
  if (result.stored !== result.atPurchase)
    throw Error("Tổng lưu trong ORD003 không khớp với các dòng hàng.");
  printjson(result);
}
