"""Integration tests use a new, random, local database for each case."""

import pytest
from pymongo.errors import DuplicateKeyError, WriteError

from app.database import data, demo_issues, setup
from app.services import create_order, delete_profile, save_profile, step, verify_price


def test_three_full_walkthroughs(db):
    setup(db)
    assert not db.orders.find_one({"orderId": "ORD001"})
    original = list(db.orders.find().sort("orderId"))
    for _ in range(3):
        assert step(db, 1)["document"] == data("demo")
        pending = step(db, 2)
        assert [o["orderId"] for o in pending] == ["ORD001", "ORD003"]
        assert sum(o["total"] for o in pending) == 30_500_000
        assert all(set(o) == {"orderId", "status", "total"} for o in pending)
        assert step(db, 3) == {
            "matchedCount": 1,
            "modifiedCount": 1,
            "status": "Completed",
        }
        assert step(db, 4) == [
            {
                "_id": "Completed",
                "count": 2,
                "totalValue": 16000000,
                "orderIds": ["ORD001", "ORD002"],
            },
            {
                "_id": "Pending",
                "count": 1,
                "totalValue": 15500000,
                "orderIds": ["ORD003"],
            },
        ]
        assert step(db, 5) == {
            "deletedCount": 1,
            "findOne": None,
            "remaining": ["ORD002", "ORD003"],
            "total": 16_500_000,
        }
        assert verify_price(db)["simulated"] == 14_500_000
        assert list(db.orders.find().sort("orderId")) == original


@pytest.mark.parametrize("table", ["customers", "products", "orders"])
def test_unique_business_key(db, table):
    with pytest.raises(DuplicateKeyError):
        db[table].insert_one(data(table)[0])


@pytest.mark.parametrize(
    "field,bad",
    [
        ("items.0.quantity", 0),
        ("items.0.price", -1),
        ("items.0.quantity", 1.5),
        ("status", "Done"),
        ("total", -1),
        ("items", []),
    ],
)
def test_database_validator(db, field, bad):
    with pytest.raises(WriteError) as exc:
        db.orders.update_one({}, {"$set": {field: bad}})
    assert exc.value.code == 121


@pytest.mark.parametrize(
    "person,lines",
    [
        ("CUS999", [("SP001", 1)]),
        ("CUS001", [("SP999", 1)]),
        ("CUS001", []),
        ("CUS001", [("SP001", False)]),
    ],
)
def test_order_rejects_bad_input(db, person, lines):
    with pytest.raises(ValueError):
        create_order(db, "ORD004", person, lines)
    assert db.orders.count_documents({}) == 2


def test_flexible_fields_and_historical_prices(db):
    save_profile(
        db, "customers", {"customerId": "CUS003", "name": "Chi", "contacts": ["abc"]}
    )
    save_profile(
        db,
        "products",
        {
            "productId": "SP003",
            "name": "Đồng hồ",
            "price": 700,
            "specs": {"waterproof": True},
        },
    )
    order = create_order(
        db, "ORD004", "CUS003", [("SP003", 2), ("SP002", 1)], {"gift": True}
    )
    assert order["total"] == 501400 and order["gift"]
    original = db.products.find_one({"productId": "SP003"})
    save_profile(
        db,
        "products",
        {"productId": "SP003", "name": "Đồng hồ mới", "price": 900},
        original,
    )
    assert db.orders.find_one({"orderId": "ORD004"})["items"][0]["price"] == 700
    for table, code in [("customers", "CUS003"), ("products", "SP003")]:
        with pytest.raises(ValueError):
            delete_profile(db, table, code)
    db.orders.delete_one({"orderId": "ORD004"})
    delete_profile(db, "customers", "CUS003")
    delete_profile(db, "products", "SP003")


def test_cannot_change_total_via_extras(db):
    with pytest.raises(ValueError):
        create_order(db, "ORD007", "CUS001", [("SP001", 2)], {"total": 2})


def test_foreign_order_is_safe(db):
    doc = data("demo")
    doc.pop("_id")
    doc["status"] = "Completed"
    db.orders.insert_one(doc)
    for n in (1, 3, 5):
        with pytest.raises(ValueError):
            step(db, n)
    assert db.orders.find_one(doc)


def test_setup_preserves_user_edits(db):
    db.products.update_one({"productId": "SP001"}, {"$set": {"price": 20}})
    setup(db)
    assert db.products.find_one({"productId": "SP001"})["price"] == 20
    with pytest.raises(ValueError):
        step(db, 1)


@pytest.mark.parametrize("price", [0, 13_000_000, 14_000_000, 15_000_000, 16_000_000])
def test_readonly_price_comparison(db, price):
    def snapshot():
        return [
            list(db[c].find().sort("_id")) for c in ("products", "customers", "orders")
        ]

    before = snapshot()
    row = verify_price(db, price)
    assert row["_id"] == "ORD003"
    assert row["stored"] == row["atPurchase"] == 15_500_000
    assert row["simulated"] == price + 500_000
    assert [(x["price"], x["trialUnit"]) for x in row["lines"]] == [
        (15_000_000, price),
        (500_000, 500_000),
    ]
    assert snapshot() == before


def test_uses_item_codes_quantities_and_historical_prices(db):
    db.products.update_one({"productId": "SP001"}, {"$set": {"price": 999}})
    original = data("orders")[1]
    items = list(reversed(original["items"]))
    items[1]["quantity"] = 2
    query = {"orderId": "ORD003"}
    db.orders.update_one(query, {"$set": {"items": items, "total": 30500000}})
    result = verify_price(db)
    assert result["atPurchase"] == 30_500_000
    assert result["simulated"] == 28_500_000
    assert db.products.find_one({"productId": "SP001"})["price"] == 999
    db.orders.update_one(query, {"$inc": {"total": 1}})
    with pytest.raises(ValueError, match="không khớp"):
        verify_price(db)
    db.orders.delete_one(query)
    with pytest.raises(ValueError, match="Không tìm thấy"):
        verify_price(db)


@pytest.mark.parametrize("invalid", [-1, True, 1.75, "14000000", 1_000_000_001])
def test_reject_invalid_price(db, invalid):
    with pytest.raises(ValueError):
        verify_price(db, invalid)


def test_demo_checks_required_values_but_keeps_custom_fields(db):
    db.orders.update_one({"orderId": "ORD003"}, {"$set": {"items.0.color": "bạc"}})
    db.products.update_one({"productId": "SP001"}, {"$set": {"specs.gpu": "GPU"}})
    assert not demo_issues(db)
    step(db, 1)
    with pytest.raises(ValueError):
        step(db, 5)
    assert db.orders.count_documents({}) == 3
    assert db.orders.find_one({"orderId": "ORD003"})["items"][0]["color"] == "bạc"
