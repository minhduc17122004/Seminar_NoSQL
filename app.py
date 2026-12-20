"""Giao diện cho buổi thực hành SalesDB."""

import json
from html import escape

import streamlit as st
from pymongo.errors import DuplicateKeyError, PyMongoError

from app.database import KEYS, URI, connect, setup
from app.services import (
    STATES,
    TAG,
    create_order,
    delete_profile,
    save_profile,
    step,
    summary,
)

st.set_page_config(
    page_title="SalesDB · IT004", page_icon=":material/storefront:", layout="wide"
)
st.markdown(
    """<style>
[data-testid="stHeader"] {background:transparent}
.block-container {padding-top:2.7rem;max-width:1410px}
[data-testid="stSidebar"] {background:#0b3342}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] small {color:#e0f7f4}
[data-testid="stSidebar"] [data-testid="stRadio"] label {padding:.65rem .9rem;border-radius:.6rem;width:100%;margin-bottom:.15rem}
[data-testid="stSidebar"] label:has(input:checked) {background:#16605f}
[data-testid="stSidebar"] [role="radiogroup"] {width:100%;gap:.25rem}
[data-testid="stSidebar"] [role="radiogroup"] label>div:first-child {display:none}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#154958}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stMetric"] {background:white;border-color:#dbe6eb!important}
[data-testid="stMetric"] {padding:1rem 1.3rem;border-radius:14px;border:1px solid}
[data-testid="stMetricValue"] {font-weight:650;color:#0a5261;letter-spacing:-1px}
h1,h2,h3 {letter-spacing:-.035em}
.kicker {color:#00776d;font-size:.78rem;font-weight:bold;letter-spacing:.13em}
.brand {font-size:2rem;letter-spacing:-.055em;font-weight:750;color:white}
.brand span{color:#59dbc2}
.rail {display:flex;gap:8px;margin:4px 0 9px}
.rail div {flex:1;border-top:4px solid #cfdde2;padding:.55em 0;color:#5b7480;font-size:.9rem}
.rail .done {border-color:#5ec1ac;color:#00776d}
.rail .now {border-color:#00776d;color:#004f4b;font-weight:bold}
.amount {font-size:1.65rem;font-weight:bold}
.bar {height:12px;background:#eaf1f4;border-radius:5px;margin:6px 0 18px;overflow:hidden}
.bar div {height:100%;border-radius:5px}
@media(max-width:640px){.rail div{font-size:.68rem}.block-container{padding-top:4rem}}
</style>""",
    unsafe_allow_html=True,
)


def money(n):
    return f"{n:,} đ".replace(",", ".")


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
        st.subheader("Kịch bản ORD001")
        order = db.orders.find_one(TAG)
        st.write(
            "Đơn mẫu đang ở trạng thái " + order["status"]
            if order
            else "An đặt thêm một laptop giá 15.000.000 đ."
        )
        st.write("Tạo đơn, tìm đơn chờ, cập nhật, thống kê và xóa đơn mẫu.")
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


STEPS = [
    (
        "Create",
        "Tạo đơn ORD001",
        "An mua một laptop SP001 với giá 15.000.000 đ.",
        "db.orders.insertOne(order)",
    ),
    (
        "Read",
        "Tìm đơn đang chờ",
        "Lọc theo trạng thái và chỉ trả về ba trường cần xem.",
        """db.orders.find(
  { status: "Pending" },
  { _id: 0, orderId: 1, total: 1, status: 1 }
).sort({ orderId: 1 })""",
    ),
    (
        "Update",
        "Hoàn tất ORD001",
        "Chỉ thay đổi trạng thái. Đơn giá và các dòng hàng được giữ nguyên.",
        """db.orders.updateOne(
  { orderId: "ORD001", _id: "seminar-salesdb-ORD001",
    status: "Pending" },
  { $set: { status: "Completed" } }
)""",
    ),
    (
        "Aggregate",
        "Thống kê theo trạng thái",
        "Nhóm theo status, cộng tổng tiền và đếm số đơn.",
        """db.orders.aggregate([
  { $group: { _id: "$status",
      totalValue: { $sum: "$total" },
      count: { $sum: 1 } } },
  { $sort: { _id: 1 } }
])""",
    ),
    (
        "Delete",
        "Xóa đơn mẫu ORD001",
        "Xóa đúng đơn mẫu đã hoàn tất rồi tìm lại để kiểm chứng.",
        """db.orders.deleteOne({
  orderId: "ORD001", _id: "seminar-salesdb-ORD001",
  status: "Completed"
})
db.orders.findOne({ orderId: "ORD001" })""",
    ),
]


def demo(db):
    state = st.session_state
    if "last" not in state:
        existing = db.orders.find_one(TAG)
        state.last = (
            0 if not existing else (3 if existing["status"] == "Completed" else 1)
        )
    last = state.last
    st.title("Vòng đời một đơn hàng")
    rail = "".join(
        f'<div class="{"now" if i == last else "done" if i < last else ""}">{i:02}　{s[0]}</div>'
        for i, s in enumerate(STEPS, 1)
    )
    st.markdown('<div class="rail">' + rail + "</div>", unsafe_allow_html=True)
    left, right = st.columns([1, 1.1])
    index = max(1, last)
    _name, title, desc, query = STEPS[index - 1]
    with left.container(border=True):
        st.caption("SALESDB   /   orders     ·     MQL")
        st.subheader(title if last else "Trước khi bắt đầu")
        st.write(
            desc
            if last
            else "Kiểm tra hai đơn nền ORD002 và ORD003. Đơn ORD001 sẽ được thêm ở bước đầu."
        )
        st.code(
            query if last else "db.orders.find({}, { _id: 0, orderId: 1 })",
            language="javascript",
        )
        if last == 4 and "result" in state:
            graph(state.result)
        if last == 1:
            st.caption(
                "order là document trong data/demo.json. Kiểm tra mã khách, mã hàng và giá trước khi ghi."
            )
        if last == 5:
            st.success("Đã hoàn thành cả năm bước.")
        if last < 5:
            if st.button(
                f"{last + 1:02}   {STEPS[last][1]}",
                type="primary",
                icon=":material/play_arrow:",
                width="stretch",
            ):
                state.result = step(db, last + 1)
                state.last += 1
                st.rerun()
        elif st.button("Lặp lại từ đầu", type="primary"):
            state.pop("last", None)
            state.pop("result", None)
            st.rerun()
    with right.container(border=True):
        st.caption("KẾT QUẢ MONGODB   /   JSON")
        if "result" in state:
            documents(state.result)
        else:
            documents(
                list(db.orders.find({}, {"_id": 0, "orderId": 1}).sort("orderId"))
            )
    with st.expander("Khôi phục khi buổi tập bị gián đoạn"):
        st.write(
            "Chỉ xóa ORD001 có mã định danh của kịch bản. Dữ liệu ngoài kịch bản sẽ được giữ nguyên."
        )
        if st.button("Đặt lại đơn trình diễn"):
            db.orders.delete_one(TAG)
            state.pop("last", None)
            state.pop("result", None)
            st.rerun()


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
    st.caption(
        "MongoDB   ·   "
        + ("Atlas / SRV" if URI.startswith("mongodb+srv") else "SalesDB")
    )
    if st.button(
        "Tải lại dữ liệu", icon=":material/refresh:", width="stretch", type="primary"
    ):
        st.session_state.pop("last", None)
        st.session_state.pop("result", None)
try:
    db = database()
    st.markdown(
        '<div class="kicker">SALESDB　 /　 ' + escape(page.upper()) + "</div>",
        unsafe_allow_html=True,
    )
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
