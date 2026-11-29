from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__)

# In-memory data store untuk usaha Bakso & Mie Ayam
users = [
    {
        "id": "USR-01",
        "name": "Admin Warung",
        "role": "Pemilik usaha",
        "email": "admin@mangkuk.id",
        "password": "password123",
    }
]

menu_items = [
    {"id": "MN-01", "name": "Bakso Urat Komplit", "category": "Bakso", "price": 22000, "available": True},
    {"id": "MN-02", "name": "Mie Ayam Bakso", "category": "Mie Ayam", "price": 20000, "available": True},
    {"id": "MN-03", "name": "Bakso Telur Asin", "category": "Bakso", "price": 24000, "available": True},
    {"id": "MN-04", "name": "Es Teh Manis", "category": "Minuman", "price": 5000, "available": True},
]

orders = [
    {
        "id": "PS-0048",
        "customer": "Meja 05",
        "menu_id": "MN-01",
        "menu_name": "Bakso Urat Komplit",
        "qty": 2,
        "total": 44000,
        "status": "Dimasak",
        "paid": False,
        "payment_method": "Cash",
        "time": "12:15",
    },
    {
        "id": "PS-0047",
        "customer": "Ibu Sari",
        "menu_id": "MN-02",
        "menu_name": "Mie Ayam Bakso",
        "qty": 1,
        "total": 20000,
        "status": "Siap disajikan",
        "paid": True,
        "payment_method": "QRIS",
        "time": "12:08",
    },
    {
        "id": "PS-0046",
        "customer": "Meja 02",
        "menu_id": "MN-03",
        "menu_name": "Bakso Telur Asin",
        "qty": 2,
        "total": 48000,
        "status": "Dimasak",
        "paid": False,
        "payment_method": "Cash",
        "time": "12:02",
    },
    {
        "id": "PS-0045",
        "customer": "Pak Andi",
        "menu_id": "MN-02",
        "menu_name": "Mie Ayam Bakso",
        "qty": 2,
        "total": 40000,
        "status": "Siap disajikan",
        "paid": True,
        "payment_method": "Transfer",
        "time": "11:50",
    },
]


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = next(
        (u for u in users if u["email"].lower() == email and u["password"] == password),
        None,
    )
    if not user:
        return jsonify({"error": "Email atau password salah."}), 401

    return jsonify({
        "message": "Login berhasil",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "role": user["role"],
            "email": user["email"],
        },
    })


@app.route("/auth/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name or not email or not password:
        return jsonify({"error": "Nama, email, dan password wajib diisi."}), 400

    if any(u["email"].lower() == email for u in users):
        return jsonify({"error": "Email sudah terdaftar."}), 409

    new_user = {
        "id": f"USR-{len(users) + 1:02d}",
        "name": name,
        "role": "Kasir",
        "email": email,
        "password": password,
    }
    users.append(new_user)
    return jsonify({"message": "Registrasi berhasil", "user": new_user}), 201


@app.route("/menu", methods=["GET"])
def get_menu():
    q = (request.args.get("q") or "").strip().lower()
    only_available = request.args.get("available_only") == "true"

    result = menu_items
    if q:
        result = [
            m for m in result
            if q in m["name"].lower() or q in m["category"].lower()
        ]
    if only_available:
        result = [m for m in result if m["available"]]
    return jsonify(result)


@app.route("/menu", methods=["POST"])
def add_menu():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    category = (data.get("category") or "Bakso").strip()
    price = int(data.get("price") or 0)

    if not name or price <= 0:
        return jsonify({"error": "Nama menu dan harga (> 0) wajib diisi."}), 400

    item = {
        "id": f"MN-{len(menu_items) + 1:02d}",
        "name": name,
        "category": category,
        "price": price,
        "available": True,
    }
    menu_items.append(item)
    return jsonify(item), 201


@app.route("/menu/<menu_id>/toggle", methods=["PUT"])
def toggle_menu_availability(menu_id):
    item = next((m for m in menu_items if m["id"] == menu_id), None)
    if not item:
        return jsonify({"error": "Menu tidak ditemukan."}), 404
    item["available"] = not item["available"]
    return jsonify(item)


@app.route("/menu/<menu_id>", methods=["DELETE"])
def delete_menu(menu_id):
    global menu_items
    before = len(menu_items)
    menu_items = [m for m in menu_items if m["id"] != menu_id]
    if len(menu_items) == before:
        return jsonify({"error": "Menu tidak ditemukan."}), 404
    return jsonify({"message": "Menu berhasil dihapus."})


@app.route("/orders", methods=["GET"])
def get_orders():
    unpaid_only = request.args.get("unpaid_only") == "true"
    q = (request.args.get("q") or "").strip().lower()

    result = orders
    if unpaid_only:
        result = [o for o in result if not o["paid"]]
    if q:
        result = [
            o for o in result
            if q in o["id"].lower() or q in o["customer"].lower() or q in o["menu_name"].lower()
        ]
    return jsonify(result)


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True) or {}
    customer = (data.get("customer") or "").strip()
    menu_id = (data.get("menu_id") or "").strip()
    qty = int(data.get("qty") or 1)
    payment_method = (data.get("payment_method") or "Cash").strip()

    if not customer or qty <= 0:
        return jsonify({"error": "Nama/meja pelanggan dan jumlah (> 0) wajib diisi."}), 400

    item = next((m for m in menu_items if m["id"] == menu_id), None)
    if not item:
        return jsonify({"error": "Menu tidak ditemukan."}), 404
    if not item["available"]:
        return jsonify({"error": "Menu sedang habis / tidak tersedia."}), 400

    order = {
        "id": f"PS-{45 + len(orders):04d}",
        "customer": customer,
        "menu_id": item["id"],
        "menu_name": item["name"],
        "qty": qty,
        "total": item["price"] * qty,
        "status": "Dimasak",
        "paid": False,
        "payment_method": payment_method,
        "time": datetime.now().strftime("%H:%M"),
    }
    orders.append(order)
    return jsonify(order), 201


@app.route("/orders/<order_id>/status", methods=["PUT"])
def update_order_status(order_id):
    order = next((o for o in orders if o["id"] == order_id), None)
    if not order:
        return jsonify({"error": "Pesanan tidak ditemukan."}), 404
    order["status"] = "Siap disajikan" if order["status"] == "Dimasak" else "Dimasak"
    return jsonify(order)


@app.route("/orders/<order_id>/pay", methods=["PUT"])
def pay_order(order_id):
    data = request.get_json(silent=True) or {}
    order = next((o for o in orders if o["id"] == order_id), None)
    if not order:
        return jsonify({"error": "Pesanan tidak ditemukan."}), 404

    if data.get("payment_method"):
        order["payment_method"] = data["payment_method"]
    order["paid"] = True
    return jsonify(order)


if __name__ == "__main__":
    app.run(debug=True)