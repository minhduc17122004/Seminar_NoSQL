"""Giao diện cho buổi thực hành SalesDB."""

import json
from html import escape

import streamlit as st
from pymongo.errors import DuplicateKeyError, PyMongoError

from app.database import KEYS, ROOT, URI, connect, setup
from app.presentation import clear_demo, demo, money
from app.services import (
    STATES,
    TAG,
    create_order,
    delete_profile,
    save_profile,
    summary,
)

st.set_page_config(
    page_title="SalesDB · IT004", page_icon=":material/storefront:", layout="wide"
)
st.html(ROOT / "app/style.css")


def refresh(msg):
    st.session_state.flash = msg
    st.rerun()


def documents(rows):
    st.json(
        json.loads(json.dumps(rows, ensure_ascii=False, default=str)), expanded=True
    )


def orders_view(rows):
    if not rows:
        st.info("Chưa có đơn phù hợp.")
        return
    st.dataframe(
        [
            {
                "Mã đơn": o["orderId"],
                "Khách": o["customerId"],
                "Mặt hàng": ", ".join(
                    f"{x['quantity']} × {x['product']}" for x in o["items"]
                ),
                "Trạng thái": o["status"],
                "Tổng tiền": money(o["total"]),
            }
            for o in rows
        ],
        hide_index=True,
        width="stretch",
    )


def graph(rows):
    labels = {"Completed": "Đã hoàn tất", "Pending": "Đang chờ", "Cancelled": "Đã hủy"}
    colors = {"Completed": "#00877b", "Pending": "#e59f2f", "Cancelled": "#a0aebb"}
    total = sum(x["totalValue"] for x in rows)
    for x in rows:
        state = x["_id"]
        pct = 100 * x["totalValue"] / total if total else 0
        st.markdown(
            f"**{labels[state]}**　·　{x['count']} đơn　·　{money(x['totalValue'])}"
        )
        st.markdown(
            f'<div class="bar"><div style="width:{pct}%;background:{colors[state]}"></div></div>',
            unsafe_allow_html=True,
        )
    if not rows:
        st.caption("Chưa có dữ liệu thống kê.")


def dashboard(db):
    st.title("Tổng quan bán hàng")
    groups = summary(db)
    a, b, c, d = st.columns([1.6, 1, 1, 1])
    a.metric("Giá trị tất cả đơn", money(sum(r["totalValue"] for r in groups)))
    for col, name, label in [
        (b, "orders", "Đơn hàng"),
        (c, "products", "Sản phẩm"),
        (d, "customers", "Khách hàng"),
    ]:
        col.metric(label, db[name].count_documents({}))
    left, right = st.columns([1.35, 1])
    with left.container(border=True):
        st.subheader("Giá trị theo trạng thái")
        graph(groups)
        st.caption("Tổng giá trị bao gồm cả đơn chưa thanh toán hoặc đã hủy.")
    with right.container(border=True):
        st.subheader("Từ đơn hàng đến truy vấn")
        order = db.orders.find_one(TAG)
        st.write(
            "Đơn mẫu đang ở trạng thái " + order["status"]
            if order
            else "Nếu laptop giảm giá, đơn cũ của An có đổi?"
        )
        st.write(
            "Khám phá ORD003, thực hiện 5 thao tác MongoDB và kiểm chứng giá lúc mua."
        )
        st.button(
            "Mở phần trình diễn",
            icon=":material/play_arrow:",
            type="primary",
            on_click=lambda: st.session_state.update(view="Trình diễn"),
        )
    st.subheader("Danh sách đơn hàng")
    orders_view(list(db.orders.find().sort("orderId")))


def profile(db, table):
    key = KEYS[table]
    product = table == "products"
    label = "sản phẩm" if product else "khách hàng"
    st.title(label.capitalize())
    st.caption(f"SalesDB  /  {table}    ·    Mỗi hồ sơ có thể có các trường riêng.")
    search = (
        st.text_input("Tìm theo mã hoặc tên", placeholder="Nhập từ khóa…")
        .strip()
        .casefold()
    )
    docs = {
        r[key]: r
        for r in db[table].find().sort(key)
        if search in (r[key] + " " + r["name"]).casefold()
    }
    left, right = st.columns([1, 1.25])
    with left:
        if docs:
            st.dataframe(
                [
                    {
                        "Mã": k,
                        "Tên": x["name"],
                        **({"Giá": money(x["price"])} if product else {}),
                    }
                    for k, x in docs.items()
                ],
                hide_index=True,
                width="stretch",
            )
        else:
            st.caption("Không có kết quả.")
        choice = st.selectbox(
            "Chọn hồ sơ",
            [*docs, ""],
            format_func=lambda x: x or "＋ Thêm mới",
            key="choice" + table,
        )
        current = docs.get(choice)
        if current:
            documents(current)
    with right.container(border=True):
        st.subheader("Chỉnh sửa" if current else "Thêm " + label)
        example = (
            {
                "productId": "SP003",
                "name": "Đồng hồ",
                "price": 1200000,
                "specs": {"waterproof": True},
            }
            if product
            else {"customerId": "CUS003", "name": "Chi", "email": "chi@example.com"}
        )
        raw = {k: v for k, v in (current or example).items() if k != "_id"}
        st.caption("Có thể thêm thuộc tính, mảng hoặc đối tượng lồng nhau trong JSON.")
        with st.form("edit" + table + str(choice)):
            value = st.text_area(
                "Document",
                json.dumps(raw, indent=2, ensure_ascii=False),
                height=275,
                key=f"{table}-{choice}-{raw}",
            )
            if st.form_submit_button("Lưu " + label, type="primary"):
                save_profile(db, table, json.loads(value), current)
                refresh("Đã lưu " + label + ".")
        if current:
            with st.popover("Xóa " + label):
                st.write("Xóa " + choice + " nếu chưa có đơn tham chiếu?")
                if st.button("Xác nhận xóa"):
                    delete_profile(db, table, choice)
                    refresh("Đã xóa " + choice)


def orders(db):
    st.title("Đơn hàng")
    people = {x["customerId"]: x["name"] for x in db.customers.find()}
    products = {x["productId"]: x for x in db.products.find()}
    with st.expander("＋ Tạo đơn hàng"):
        if not people or not products:
            st.info("Thêm khách và sản phẩm trước khi tạo đơn.")
        else:
            a, b = st.columns(2)
            code = a.text_input("Mã đơn", placeholder="ORD004").strip()
            customer = b.selectbox(
                "Khách hàng", list(people), format_func=lambda k: f"{k} · {people[k]}"
            )
            pids = st.multiselect(
                "Chọn sản phẩm",
                list(products),
                format_func=lambda k: k + " · " + products[k]["name"],
            )
            lines = [
                (pid, st.number_input("Số lượng " + pid, 1, 100000, 1, key="qty" + pid))
                for pid in pids
            ]
            st.write(
                "**Tổng tiền**  "
                + money(sum(q * products[p]["price"] for p, q in lines))
            )
            extra = st.text_input(
                "Trường bổ sung (JSON)", "{}", placeholder='{"pickupStoreId":"STORE01"}'
            )
            if st.button("Tạo đơn", type="primary", disabled=not lines):
                create_order(db, code, customer, lines, json.loads(extra))
                refresh("Đã tạo " + code)
    a, b = st.columns(2)
    status = a.selectbox("Trạng thái", ["Tất cả", *STATES])
    keyword = b.text_input("Tìm theo mã đơn hoặc mã khách").strip().upper()
    rows = {
        r["orderId"]: r
        for r in db.orders.find({} if status == "Tất cả" else {"status": status}).sort(
            "orderId"
        )
        if keyword in r["orderId"] or keyword in r["customerId"]
    }
    orders_view(list(rows.values()))
    if not rows:
        return
    a, b = st.columns(2)
    with a:
        chosen = st.selectbox("Xem đơn", list(rows))
        row = rows[chosen]
        new = st.selectbox(
            "Đổi trạng thái",
            STATES,
            index=STATES.index(row["status"]),
            key=chosen + row["status"],
        )
        if st.button("Cập nhật", disabled=new == row["status"], type="primary"):
            res = db.orders.update_one(
                {"_id": row["_id"], "status": row["status"]}, {"$set": {"status": new}}
            )
            if res.modified_count:
                refresh("Đã cập nhật " + chosen)
            st.warning("Vui lòng tải lại đơn.")
        with st.popover("Xóa đơn"):
            st.write(f"Xóa vĩnh viễn {chosen} khỏi dữ liệu thực hành?")
            if st.button("Xác nhận xóa đơn"):
                db.orders.delete_one({"_id": row["_id"]})
                refresh("Đã xóa " + chosen)
    with b:
        documents(row)


@st.cache_resource
def database():
    try:
        return connect()
    except (ValueError, PyMongoError) as exc:
        raise PyMongoError("Không thể kết nối") from exc


with st.sidebar:
    st.markdown('<div class="brand">Sales<span>DB</span></div>', unsafe_allow_html=True)
    st.caption("IT004    /    SEMINAR NHÓM 4")
    st.divider()
    page = st.radio(
        "Điều hướng",
        ["Tổng quan", "Khách hàng", "Sản phẩm", "Đơn hàng", "Trình diễn"],
        key="view",
        label_visibility="collapsed",
    )
    st.divider()
    st.html(
        '<div class="dbtag">MongoDB　·　'
        + ("Atlas" if URI.startswith("mongodb+srv") else "SalesDB")
        + "</div>"
    )
    if st.button(
        "Tải lại dữ liệu", icon=":material/refresh:", width="stretch", type="primary"
    ):
        clear_demo()
try:
    db = database()
    st.html('<div class="kicker">SALESDB　 /　 ' + escape(page.upper()) + "</div>")
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))
    if not set(KEYS).issubset(db.list_collection_names()):
        st.info(
            "Khởi tạo các collection và nạp dữ liệu mẫu vào SalesDB trước buổi trình diễn."
        )
        if st.button("Khởi tạo SalesDB", type="primary"):
            setup(db)
            refresh("Đã khởi tạo SalesDB.")
    elif page == "Tổng quan":
        dashboard(db)
    elif page == "Trình diễn":
        demo(db)
    elif page == "Đơn hàng":
        orders(db)
    else:
        profile(db, "customers" if page == "Khách hàng" else "products")
except DuplicateKeyError:
    st.error("Mã đã tồn tại. Kiểm tra dữ liệu trước khi thử lại.")
except (ValueError, OverflowError) as error:
    st.error(
        "Dữ liệu chưa hợp lệ. " + str(error)
        if isinstance(error, ValueError) and not isinstance(error, json.JSONDecodeError)
        else "Kiểm tra định dạng JSON và số nguyên."
    )
except PyMongoError:
    st.error(
        "MongoDB chưa thực hiện được yêu cầu. Kiểm tra dịch vụ, URI, quyền truy cập và quy tắc của collection."
    )
