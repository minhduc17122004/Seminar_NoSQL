"""SalesDB: kết nối và nạp dữ liệu dùng chung với mongosh."""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
URI = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017")
KEYS = {"customers": "customerId", "products": "productId", "orders": "orderId"}


def data(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))


def connect():
    client = MongoClient(URI, serverSelectionTimeoutMS=5000, timeoutMS=12000)
    client.admin.command("ping")
    if not client["SalesDB"].write_concern.acknowledged:
        raise ValueError("Cần bật xác nhận ghi dữ liệu.")
    return client["SalesDB"]


def setup(db):
    # Không ghi đè cấu hình của collection đã có.
    for name, key in KEYS.items():
        info = list(db.list_collections(filter={"name": name}))
        if info:
            idx = db[name].index_information().values()
            if not any(x.get("key") == [(key, 1)] and x.get("unique") for x in idx):
                raise ValueError(
                    f"{name} đã tồn tại với cấu hình khác. Hãy dùng máy chủ demo riêng."
                )
            if name == "orders" and info[0]["options"].get("validator") != data(
                "validator"
            ):
                raise ValueError("Validator orders khác mẫu. Dừng để bảo toàn dữ liệu.")
        else:
            db.create_collection(
                name, **({"validator": data("validator")} if name == "orders" else {})
            )
            db[name].create_index(key, unique=True)
        for doc in data(name):
            db[name].update_one({key: doc[key]}, {"$setOnInsert": doc}, upsert=True)


if __name__ == "__main__":
    db = connect()
    setup(db)
    print("SalesDB đã sẵn sàng.", {k: db[k].count_documents({}) for k in KEYS})
