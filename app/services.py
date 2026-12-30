"""Các thao tác nghiệp vụ. Tất cả giá trị tiền đều là số nguyên VND."""

import json
import re

from .database import KEYS, ROOT, data, demo_issues

DEMO = data("demo")
TAG = {"_id": DEMO["_id"], "orderId": DEMO["orderId"]}
STATES = ("Pending", "Completed", "Cancelled")
PIPELINE = [
    {
        "$group": {
            "_id": "$status",
            "totalValue": {"$sum": "$total"},
            "count": {"$sum": 1},
        }
    },
    {"$sort": {"_id": 1}},
]


# Giữ thống kê tổng quan gọn nhẹ. Chỉ cần danh sách mã cho bước 04.
DEMO_PIPELINE = [
    {"$sort": {"orderId": 1}},
    {"$group": {**PIPELINE[0]["$group"], "orderIds": {"$push": "$orderId"}}},
    PIPELINE[1],
]
PRICE_PIPELINE = json.loads(
    (ROOT / "scripts/price_pipeline.json").read_text(encoding="utf-8")
)


def verify_price(db, trial_price=14_000_000):
    """Tính hai tổng trên cùng một bản ghi. Không cập nhật đơn hay danh mục."""
    require(
        type(trial_price) is int and 0 <= trial_price <= 1_000_000_000,
        "Giá giả định phải là số nguyên từ 0 đến 1 tỷ đồng.",
    )
    row = next(
        db.orders.aggregate(PRICE_PIPELINE, let={"trialPrice": trial_price}), None
    )
    require(
        row and any(x["productId"] == "SP001" for x in row["lines"]),
        "Không tìm thấy ORD003 có laptop SP001.",
    )
    require(
        row["stored"] == row["atPurchase"],
        "Tổng lưu trong ORD003 không khớp với các dòng hàng.",
    )
    return row


def require(check, msg):
    if not check:
        raise ValueError(msg)


def check_fields(x):
    if isinstance(x, dict):
        for k, v in x.items():
            require(
                k and not k.startswith("$") and "." not in k and "\0" not in k,
                "Tên trường không hợp lệ.",
            )
            check_fields(v)
    elif isinstance(x, list):
        for item in x:
            check_fields(item)
    elif isinstance(x, int):
        require(-(2**63) <= x < 2**63, "Số vượt giới hạn BSON.")


def save_profile(db, table, doc, original=None):
    key = KEYS[table]
    prefix = "CUS" if table == "customers" else "SP"
    require(
        table in ("customers", "products") and isinstance(doc, dict),
        "Cần một đối tượng JSON.",
    )
    check_fields(doc)
    require("_id" not in doc, "MongoDB quản lý _id.")
    code = doc.get(key)
    require(
        isinstance(code, str) and re.fullmatch(prefix + r"[0-9]{3,}", code),
        f"Mã phải có dạng {prefix}xxx.",
    )
    require(isinstance(doc.get("name"), str) and doc["name"].strip(), "Cần có tên.")
    if table == "products":
        require(
            type(doc.get("price")) is int and doc["price"] >= 0,
            "Giá phải là số nguyên không âm.",
        )
    if original is None:
        db[table].insert_one(dict(doc))
    else:
        require(code == original[key], "Giữ nguyên mã khi sửa.")
        res = db[table].replace_one({"_id": original["_id"], key: code}, doc)
        require(res.matched_count, "Dữ liệu đã thay đổi. Hãy tải lại.")


def delete_profile(db, table, code):
    path = "customerId" if table == "customers" else "items.productId"
    require(
        isinstance(code, str) and table in ("customers", "products"), "Mã không hợp lệ."
    )
    require(not db.orders.find_one({path: code}), "Đang có đơn tham chiếu đến mã này.")
    require(
        db[table].delete_one({KEYS[table]: code}).deleted_count,
        "Không tìm thấy bản ghi.",
    )


def create_order(db, code, customer, lines, extras=None, *, demo=False):
    require(
        isinstance(code, str) and re.fullmatch(r"ORD[0-9]{3,}", code),
        "Mã đơn có dạng ORDxxx.",
    )
    require(demo or code != "ORD001", "ORD001 dành riêng cho phần trình diễn.")
    require(
        isinstance(customer, str) and db.customers.find_one({"customerId": customer}),
        "Không có khách này.",
    )
    require(lines, "Đơn cần ít nhất một món.")
    items = []
    for pid, qty in lines:
        require(
            isinstance(pid, str) and type(qty) is int and qty > 0,
            "Số lượng phải là số nguyên dương.",
        )
        product = db.products.find_one({"productId": pid})
        require(product, "Không tìm thấy sản phẩm.")
        price = product["price"]
        require(
            isinstance(price, int) and not isinstance(price, bool) and price >= 0,
            "Giá không hợp lệ.",
        )
        items.append(
            {
                "productId": pid,
                "product": product["name"],
                "quantity": qty,
                "price": price,
            }
        )
    doc = {
        "orderId": code,
        "customerId": customer,
        "items": items,
        "status": "Pending",
        "total": sum(x["quantity"] * x["price"] for x in items),
    }
    if extras is not None:
        require(
            isinstance(extras, dict) and not (set(extras) & (set(doc) | {"_id"})),
            "Thông tin thêm phải là JSON và không trùng trường chính.",
        )
        doc.update(extras)
    check_fields(doc)
    if demo:
        doc.update(_id=TAG["_id"])
        require(doc == DEMO, "Hãy kiểm tra giá và tên của SP001 trước khi trình diễn.")
    result = db.orders.insert_one(doc)
    require(result.acknowledged, "Máy chủ chưa xác nhận ghi đơn hàng.")
    return doc


def summary(db):
    return list(db.orders.aggregate(PIPELINE))


def step(db, n):
    if n == 1:
        issues = demo_issues(db)
        require(not issues, " ".join(issues))
        doc = create_order(db, "ORD001", "CUS001", [("SP001", 1)], demo=True)
        return {"acknowledged": True, "document": doc}
    if n == 2:
        return list(
            db.orders.find(
                {"status": "Pending"}, {"_id": 0, "orderId": 1, "status": 1, "total": 1}
            ).sort("orderId")
        )
    if n == 3:
        r = db.orders.update_one(
            {**TAG, "status": "Pending"}, {"$set": {"status": "Completed"}}
        )
        require(r.modified_count == 1, "Chỉ cập nhật đơn mẫu đang chờ.")
        return {
            "matchedCount": r.matched_count,
            "modifiedCount": r.modified_count,
            "status": db.orders.find_one(TAG)["status"],
        }
    if n == 4:
        return list(db.orders.aggregate(DEMO_PIPELINE))
    if n == 5:
        r = db.orders.delete_one({**TAG, "status": "Completed"})
        require(r.deleted_count == 1, "Chỉ xóa đơn trình diễn đã hoàn tất.")
        remaining = list(db.orders.find({}, {"_id": 0}).sort("orderId"))
        return {
            "deletedCount": r.deleted_count,
            "findOne": db.orders.find_one({"orderId": "ORD001"}),
            "remaining": [o["orderId"] for o in remaining],
            "total": sum(o["total"] for o in remaining),
        }
    raise ValueError("Bước không hợp lệ.")
