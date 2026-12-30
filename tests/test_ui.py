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


def test_explore_verify_and_replay(db, monkeypatch):
    from streamlit import cache_resource

    from app.presentation import fields

    cache_resource.clear()
    db.products.update_one({"productId": "SP002"}, {"$set": {"specs.wireless": True}})
    assert (
        fields(db.products.find_one({"productId": "SP002"}))["specs.wireless"] == "true"
    )
    monkeypatch.setattr(database, "connect", lambda: db)
    app = AppTest.from_file(
        str(Path(__file__).parents[1] / "app.py"), default_timeout=15
    ).run()
    app.radio[0].set_value("Trình diễn").run()

    def click(prefix):
        next(b for b in app.button if b.label.startswith(prefix)).click().run()
        assert not app.exception and not app.error

    def html():
        return "\n".join(h.proto.body for h in app.get("html"))

    assert "specs.wireless" in html()
    next(r for r in app.radio if "Giá lúc đặt" in r.options).set_value(
        "Giá lúc đặt"
    ).run()
    assert "items[0].price" in html()
    for i in range(1, 6):
        click(f"{i:02}")
    click("Kiểm chứng")
    assert "14.500.000 đ" in html()
    app.number_input[0].set_value(13_000_000).run()
    assert "13.500.000 đ" in html() and "15.500.000 đ" in html()
    click("Lặp lại từ đầu")
    assert "last" not in app.session_state
    click("01")
    click("Đặt lại đơn")
    assert db.orders.count_documents({}) == 2
    cache_resource.clear()


def test_resume_after_refresh(db, monkeypatch):
    from streamlit import cache_resource

    from app.services import step

    cache_resource.clear()
    monkeypatch.setattr(database, "connect", lambda: db)
    step(db, 1)
    for expected in ["02", "04"]:
        app = AppTest.from_file(
            str(Path(__file__).parents[1] / "app.py"), default_timeout=15
        ).run()
        app.radio[0].set_value("Trình diễn").run()
        assert not app.exception and not app.error
        assert any(b.label.startswith(expected) for b in app.button)
        assert db.orders.count_documents({}) == 3
        if expected == "02":
            step(db, 3)
    cache_resource.clear()
