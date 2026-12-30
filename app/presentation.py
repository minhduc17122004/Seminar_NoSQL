"""Trình diễn theo slide 23–31. Mọi kết quả đều lấy từ MongoDB."""

import json
from html import escape

import streamlit as st

from app.database import KEYS, demo_issues
from app.services import DEMO_PIPELINE, PRICE_PIPELINE, TAG, step, verify_price


def money(n):
    return f"{n:,} đ".replace(",", ".")


def txt(x):
    return escape(str(x))


def pretty(x):
    return json.dumps(x, default=str, ensure_ascii=False, indent=2)


def table(headers, rows, *, total=None, numeric=()):
    def row(values, tag="td"):
        pieces = []
        for i, val in enumerate(values):
            cls = "num" if i in numeric else ""
            value = txt(val)
            if val in ("Completed", "Pending", "Cancelled"):
                value = f'<span class="status {val}">{value}</span>'
            pieces.append(f'<{tag} class="{cls}">{value}</{tag}>')
        return "<tr>" + "".join(pieces) + "</tr>"

    footer = "<tfoot>" + row(total) + "</tfoot>" if total else ""
    st.html(
        '<div class="sheet"><table><thead>'
        + row(headers, "th")
        + "</thead><tbody>"
        + "".join(map(row, rows))
        + "</tbody>"
        + footer
        + "</table></div>"
    )


def note(title, detail):
    st.html(f'<div class="lesson"><strong>{txt(title)}</strong>{txt(detail)}</div>')


def code_panel(query, result):
    query_tab, result_tab = st.tabs(["Lệnh mongosh", "Kết quả JSON"])
    with query_tab:
        st.code(query, language="javascript", wrap_lines=True)
    with result_tab:
        st.code(pretty(result), language="json", wrap_lines=True)


def fields(document, prefix=""):
    """Tên trường có thể khác nhau theo sản phẩm, kể cả phần lồng nhau."""
    flat = {}
    for k, v in document.items():
        if not prefix and k in ("_id", "productId"):
            continue
        label = prefix + k
        if isinstance(v, dict) and v:
            flat.update(fields(v, label + "."))
        elif k == "price" and isinstance(v, int):
            flat[label] = money(v)
        else:
            flat[label] = (
                v
                if isinstance(v, str)
                else json.dumps(v, ensure_ascii=False, default=str)
            )
    return flat


def compare_products(db):
    products = {p["productId"]: p for p in db.products.find().sort("productId")}
    if len(products) < 2:
        st.warning("Cần ít nhất hai sản phẩm để so sánh.")
        return
    a, b = st.columns(2)

    def label(code):
        return f"{code}  ·  {products[code]['name']}"

    left = a.selectbox(
        "Sản phẩm thứ nhất",
        list(products),
        format_func=label,
        label_visibility="collapsed",
    )
    right = b.selectbox(
        "Đối chiếu với",
        [k for k in products if k != left],
        format_func=label,
        label_visibility="collapsed",
    )
    one, two = fields(products[left]), fields(products[right])
    table(
        ["Thuộc tính", label(left), label(right)],
        [
            (k, one.get(k, "—"), two.get(k, "—"))
            for k in sorted(
                one.keys() | two.keys(),
                key=lambda k: (
                    0 if k in {"name", "price"} else 1 if k.startswith("specs.") else 2,
                    k,
                ),
            )
        ],
    )
    st.caption(
        "Dấu — cho biết document không có trường này. Mỗi sản phẩm có thể có bộ thông số riêng."
    )
    with st.expander("Truy vấn và hai document đầy đủ"):
        code_panel(
            "db.products.find({productId: {$in: " + json.dumps([left, right]) + "}})",
            [products[left], products[right]],
        )


def order_view(db):
    order = db.orders.find_one({"orderId": "ORD003"}, {"_id": 0})
    if not order:
        st.warning("Thiếu đơn ORD003. Hãy kiểm tra dữ liệu mẫu.")
        return
    customer = db.customers.find_one({"customerId": order["customerId"]}) or {}
    left, right = st.columns([1.22, 1], gap="medium")
    with left:
        st.html(
            f'<div class="orderhead"><div><b>ORD003</b><span>{txt(customer.get("name", "?"))} · {txt(order["customerId"])}</span></div><span class="status {txt(order["status"])}">{txt(order["status"])}</span></div>'
        )
        table(
            ["Sản phẩm", "Mã hàng", "SL", "Đơn giá khi đặt"],
            [
                (i["product"], i["productId"], i["quantity"], money(i["price"]))
                for i in order["items"]
            ],
            total=("Tổng giá trị", "", "", money(order["total"])),
            numeric=(2, 3),
        )
        focus = st.radio(
            "Làm nổi bật trong JSON",
            ["Tham chiếu", "Dữ liệu nhúng", "Giá lúc đặt"],
            horizontal=True,
        )
        title, detail, keys = {
            "Tham chiếu": (
                "Tra cứu theo mã",
                "Dùng customerId để tìm hồ sơ khách và productId để tra thông số sản phẩm.",
                ["customerId", "productId"],
            ),
            "Dữ liệu nhúng": (
                "Đọc trọn đơn hàng",
                "Mảng items lưu tên, số lượng và đơn giá của từng món ngay trong đơn.",
                ["items", "product", "quantity", "price"],
            ),
            "Giá lúc đặt": (
                "Giá của món đầu tiên",
                "Trường items[0].price lưu "
                + money(order["items"][0]["price"])
                + " tại thời điểm An đặt hàng.",
                ["price"],
            ),
        }[focus]
        note(title, detail)
    with right:
        # Trích các trường của ví dụ, định dạng gọn và chỉ tô sáng tên khóa.
        parts = []
        for k in ("orderId", "customerId", "status"):
            parts.append(f'  "{k}": {json.dumps(order[k], ensure_ascii=False)}')
        lines = [
            json.dumps(
                {k: i[k] for k in ("productId", "product", "quantity", "price")},
                ensure_ascii=False,
            ).replace(', "quantity"', ',\n     "quantity"')
            for i in order["items"]
        ]
        parts += [
            '  "items": [\n    ' + ",\n    ".join(lines) + "\n  ]",
            f'  "total": {order["total"]}',
        ]
        fragment = escape("{\n" + ",\n".join(parts) + "\n}", quote=False)
        for key in keys:
            fragment = fragment.replace(f'"{key}":', f'<mark>"{key}"</mark>:')
        st.html(
            '<div class="jsonpaper"><div>SalesDB　/　orders　/　ORD003</div><pre>'
            + fragment
            + "</pre></div>"
        )
        with st.expander("Xem truy vấn và JSON đầy đủ"):
            code_panel('db.orders.findOne({orderId: "ORD003"}, {_id: 0})', order)


def collections_view(db):
    names = {"customers": "Khách hàng", "orders": "Đơn hàng", "products": "Sản phẩm"}
    table(
        ["Collection", "Nội dung", "Mã tra cứu", "Document"],
        [(k, names[k], v, db[k].count_documents({})) for k, v in KEYS.items()],
        numeric=(3,),
    )
    customers = {c["customerId"]: c["name"] for c in db.customers.find()}
    orders = list(db.orders.find().sort("orderId"))
    table(
        ["Đơn hàng", "Khách hàng", "Trạng thái", "Giá trị"],
        [
            (
                o["orderId"],
                customers.get(o["customerId"], o["customerId"]),
                o["status"],
                money(o["total"]),
            )
            for o in orders
        ],
        total=("Tổng cộng", "", "", money(sum(o["total"] for o in orders))),
        numeric=(3,),
    )
    with st.expander("Xem từng document"):
        name = st.selectbox("Collection", list(KEYS))
        code_panel(
            f"db.{name}.find().sort({{{KEYS[name]}: 1}})",
            list(db[name].find().sort(KEYS[name])),
        )


# Năm nút đánh số tương ứng với năm tệp thao tác. Hai màn hình hai đầu chỉ đọc.
TITLES = [
    ("23–27", "Khám phá SalesDB", "Khám phá"),
    ("28", "Tạo đơn ORD001", "01  Tạo"),
    ("28", "Tìm đơn đang chờ", "02  Tìm"),
    ("29", "Cập nhật ORD001", "03  Cập nhật"),
    ("29", "Thống kê theo trạng thái", "04  Thống kê"),
    ("30", "Xóa đơn mẫu và kiểm tra dữ liệu", "05  Xóa"),
    ("31", "Giá laptop giảm, đơn ORD003 có đổi?", "Kiểm chứng"),
]
QUESTIONS = [
    "Trước đợt giảm giá, An đặt thêm một laptop. Đơn mới có giá trị bao nhiêu?",
    "Sau khi tạo ORD001, những đơn nào đang chờ xử lý?",
    "Nếu hoàn tất ORD001, đơn nào còn ở trạng thái Pending?",
    "Mỗi trạng thái có bao nhiêu đơn và tổng giá trị bao nhiêu?",
    "Xóa đơn mẫu ORD001 thì hai đơn ban đầu có còn nguyên?",
    "Nếu laptop giảm còn 14 triệu đồng, An sẽ thấy bao nhiêu trên đơn cũ?",
]
QUERIES = [
    "",
    'db.orders.insertOne(order)\ndb.orders.findOne({orderId: "ORD001"})',
    'db.orders.find(\n  {status: "Pending"},\n  {_id: 0, orderId: 1, status: 1, total: 1}\n).sort({orderId: 1})',
    'db.orders.updateOne(\n  {orderId: "ORD001",\n   _id: "seminar-salesdb-ORD001",\n   status: "Pending"},\n  {$set: {status: "Completed"}}\n)',
    "db.orders.aggregate([\n  "
    + ",\n  ".join(json.dumps(stage) for stage in DEMO_PIPELINE)
    + "\n])",
    'db.orders.deleteOne({\n  orderId: "ORD001",\n  _id: "seminar-salesdb-ORD001",\n  status: "Completed"\n})\ndb.orders.findOne({orderId: "ORD001"})\ndb.orders.find({}, {_id: 0, orderId: 1, total: 1}).sort({orderId: 1})',
]


def header(n):
    slide, title, _ = TITLES[n]
    segments = "".join(
        f'<span class="{"active" if i == n else "passed" if i < n else ""}">{label}</span>'
        for i, (_, _, label) in enumerate(TITLES)
    )
    st.html(
        f'<div class="heading"><h1>{title}</h1><div>Slide {slide}</div></div><div class="track">{segments}</div>'
    )


def render_step(db, n, result):
    a, b = st.columns([1.32, 1], gap="medium")
    with a:
        if n == 1:
            o = result["document"]
            st.subheader("Đơn hàng vừa tạo")
            table(
                ["Mã đơn", "Khách", "Trạng thái", "Tổng tiền"],
                [(o["orderId"], o["customerId"], o["status"], money(o["total"]))],
                numeric=(3,),
            )
            note(
                "MongoDB đã xác nhận ghi đơn",
                "An mua thêm một laptop SP001. Đơn ORD003 vẫn giữ cả hai món ban đầu.",
            )
        elif n == 2:
            st.subheader(f"{len(result)} đơn đang chờ")
            table(
                ["Mã đơn", "Trạng thái", "Tổng tiền"],
                [(x["orderId"], x["status"], money(x["total"])) for x in result],
                total=("Tổng giá trị", "", money(sum(x["total"] for x in result))),
                numeric=(2,),
            )
            note(
                "Vì sao thiếu ORD002?",
                "Đơn của Bình đã hoàn tất. Bộ lọc chỉ lấy trạng thái Pending.",
            )
        elif n == 3:
            order = db.orders.find_one(TAG)
            st.subheader("Trạng thái đơn hàng")
            table(
                ["Mã đơn", "Trước", "Sau", "Tổng tiền"],
                [("ORD001", "Pending", result["status"], money(order["total"]))],
                numeric=(3,),
            )
            note(
                (
                    f"matchedCount = {result['matchedCount']}   ·   modifiedCount = {result['modifiedCount']}"
                    if "matchedCount" in result
                    else "Đã đọc lại ORD001 ở trạng thái Completed"
                ),
                "MongoDB chỉ cập nhật status. Số lượng, đơn giá và tổng tiền vẫn giữ nguyên.",
            )
        elif n == 4:
            total = sum(x["totalValue"] for x in result)
            table(
                ["Trạng thái", "Mã đơn", "Số đơn", "Tổng giá trị"],
                [
                    (
                        x["_id"],
                        ", ".join(x["orderIds"]),
                        x["count"],
                        money(x["totalValue"]),
                    )
                    for x in result
                ],
                total=("Tổng cộng", "", sum(x["count"] for x in result), money(total)),
                numeric=(2, 3),
            )
            for x in result:
                share = 100 * x["totalValue"] / total if total else 0
                color = "#007b82" if x["_id"] == "Completed" else "#e79e32"
                st.html(
                    f'<div class="share">{txt(x["_id"])}<b>{share:.1f}%</b></div><div class="bar"><div style="width:{share:.3f}%;background:{color}"></div></div>'
                )
            note(
                "Cửa hàng đã thu đủ số tiền này chưa?",
                "Đây là tổng giá trị các đơn. Cần dữ liệu thanh toán để biết số tiền thực thu.",
            )
        else:
            rows = list(db.orders.find().sort("orderId"))
            st.subheader("Đơn hàng còn lại")
            table(
                ["Mã đơn", "Trường nhận hàng", "Giá trị"],
                [
                    (
                        x["orderId"],
                        "pickupStoreId"
                        if "pickupStoreId" in x
                        else "shippingAddress"
                        if "shippingAddress" in x
                        else "—",
                        money(x["total"]),
                    )
                    for x in rows
                ],
                total=("Tổng giá trị", "", money(result["total"])),
                numeric=(2,),
            )
            note(
                f"deletedCount = {result['deletedCount']}   ·   findOne() = {json.dumps(result['findOne'], default=str)}",
                "Bình nhận tại cửa hàng, An nhận tại nhà. Chỉ xóa đơn mẫu để chạy lại buổi diễn.",
            )
            if result["remaining"] == ["ORD002", "ORD003"]:
                st.success("Đã hoàn thành 5 thao tác. Hai đơn nền vẫn còn.")
    with b:
        code_panel(QUERIES[n], result)
        if n == 1:
            st.caption("`order` là document trong `data/demo.json`.")
        if n == 4:
            st.caption(
                "`$sum` cộng giá trị và đếm đơn. `$push` gom mã đơn để đối chiếu."
            )


def price_view(db):
    a, b = st.columns([1, 1.9], gap="medium")
    with a:
        price = st.number_input(
            "Giá laptop giả định (đ)",
            min_value=0,
            max_value=1_000_000_000,
            value=14_000_000,
            step=500_000,
            key="trial_price",
        )
        result = verify_price(db, price)
        st.caption(
            "Thay số rồi nhấn Enter để tính lại. Truy vấn chỉ đọc dữ liệu của ORD003."
        )
        st.html(
            f'<div class="receipt">Tổng trên đơn của An<b>{money(result["stored"])}</b><small>Đã đối chiếu với từng dòng hàng</small></div>'
        )
    with b:
        st.subheader("Cùng một đơn, hai cách tính", anchor=False)
        table(
            ["Sản phẩm", "SL", "Lúc đặt hàng", "Giả định"],
            [
                (
                    x["product"],
                    x["quantity"],
                    money(x["price"] * x["quantity"]),
                    money(x["trialUnit"] * x["quantity"]),
                )
                for x in result["lines"]
            ],
            total=(
                "Tổng tiền",
                "",
                money(result["atPurchase"]),
                money(result["simulated"]),
            ),
            numeric=(1, 2, 3),
        )
        delta = result["simulated"] - result["atPurchase"]
        change = (
            ("cao hơn" if delta > 0 else "thấp hơn") + " " + money(abs(delta))
            if delta
            else "bằng giá trị đơn cũ"
        )
        note(
            "Đơn ORD003 vẫn giữ nguyên",
            f"Kết quả tính thử {change}. Đơn cũ dùng giá trong items.price của từng món.",
        )
    with st.expander("Xem phép tính trên MongoDB"):
        code_panel(
            "db.orders.aggregate([\n  "
            + ",\n  ".join(json.dumps(x) for x in PRICE_PIPELINE)
            + "\n], {let: {trialPrice: "
            + str(price)
            + "}})",
            result,
        )


def clear_demo():
    for k in ("last", "result", "trial_price"):
        st.session_state.pop(k, None)


def demo(db):
    state = st.session_state
    order = db.orders.find_one(TAG)
    # Sau khi người dùng tải lại trang, không ghi lại thao tác đã thành công.
    status = order["status"] if order else None
    n = state.get("last", 0)
    expected = {1: "Pending", 2: "Pending", 3: "Completed", 4: "Completed"}.get(n)
    if status != expected:
        clear_demo()
        if status == "Pending":
            state.last = 1
            state.result = {"document": order}
        elif status == "Completed":
            state.last = 3
            state.result = {"status": status}
        if status in ("Pending", "Completed"):
            st.info("Đã đọc lại trạng thái ORD001 từ MongoDB. Có thể tiếp tục từ đây.")
    n = state.get("last", 0)
    header(n)
    problems = demo_issues(db) if n in (0, 5) else []
    if problems:
        st.warning(" ".join(problems) + " Dữ liệu đã có được giữ nguyên.")
    if n < 6:
        left, right = st.columns([1.85, 1], vertical_alignment="center")
        left.html(f'<div class="question"><span>?</span>{QUESTIONS[n]}</div>')
        label = f"{n + 1:02}   {TITLES[n + 1][1]}" if n < 5 else "Kiểm chứng giá ORD003"
        if n == 4:
            label = "05   Xóa đơn mẫu ORD001"
        if right.button(
            label,
            type="primary",
            width="stretch",
            icon=":material/arrow_forward:",
            disabled=bool(problems),
        ):
            if n < 5:
                state.result = step(db, n + 1)
            state.last = n + 1
            st.rerun()
    if n == 0:
        order_tab, product_tab, overview = st.tabs(
            ["Đơn ORD003", "So sánh sản phẩm", "Ba collection"]
        )
        with order_tab:
            order_view(db)
        with product_tab:
            compare_products(db)
        with overview:
            collections_view(db)
    elif n == 6:
        price_view(db)
    else:
        render_step(db, n, state.result)
    if n >= 5:
        st.button("Lặp lại từ đầu", on_click=clear_demo, icon=":material/replay:")
    else:
        with st.expander("Khôi phục khi buổi tập bị gián đoạn"):
            st.write(
                "Chỉ xóa ORD001 mang đúng _id của kịch bản. Các đơn khác được giữ nguyên."
            )
            if st.button("Đặt lại đơn trình diễn"):
                db.orders.delete_one(TAG)
                clear_demo()
                st.rerun()
