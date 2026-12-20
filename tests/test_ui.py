from pathlib import Path

from streamlit.testing.v1 import AppTest

from app import database


def test_navigation_and_demo(db, monkeypatch):
    monkeypatch.setattr(database, "connect", lambda: db)
    app = AppTest.from_file(
        str(Path(__file__).parents[1] / "app.py"), default_timeout=12
    ).run()
    for page in ("Khách hàng", "Sản phẩm", "Đơn hàng", "Trình diễn"):
        app.radio[0].set_value(page).run()
        assert not app.exception and not app.error
    for i in range(1, 6):
        next(b for b in app.button if b.label.startswith(f"{i:02}")).click().run()
        assert not app.exception and not app.error
    assert app.success


def test_edit_profile_and_place_order(db, monkeypatch):
    from streamlit import cache_resource

    cache_resource.clear()
    monkeypatch.setattr(database, "connect", lambda: db)
    app = AppTest.from_file(
        str(Path(__file__).parents[1] / "app.py"), default_timeout=12
    ).run()

    def click(label):
        next(b for b in app.button if b.label == label).click().run()
        assert not app.exception and not app.error

    app.radio[0].set_value("Sản phẩm").run()
    app.selectbox[0].set_value("").run()
    click("Lưu sản phẩm")
    assert db.products.find_one({"productId": "SP003"})["specs"]["waterproof"]
    app.radio[0].set_value("Khách hàng").run()
    app.selectbox[0].set_value("").run()
    click("Lưu khách hàng")
    app.radio[0].set_value("Đơn hàng").run()
    app.text_input[0].set_value("ORD004")
    app.selectbox[0].set_value("CUS003")
    app.multiselect[0].set_value(["SP001", "SP003"]).run()
    click("Tạo đơn")
    order = db.orders.find_one({"orderId": "ORD004"})
    assert order["total"] == 16200000
    next(s for s in app.selectbox if s.label == "Xem đơn").set_value("ORD004").run()
    next(s for s in app.selectbox if s.label == "Đổi trạng thái").set_value(
        "Cancelled"
    ).run()
    click("Cập nhật")
    assert db.orders.find_one({"orderId": "ORD004"})["status"] == "Cancelled"
    click("Xác nhận xóa đơn")
    assert db.orders.count_documents({}) == 2
    cache_resource.clear()
