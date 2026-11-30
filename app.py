from datetime import datetime, timedelta
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


# Data in-memory (tanpa database)
users = [
    {
        "id": "U01",
        "name": "Admin Lab",
        "role": "Laboran",
        "email": "admin@lab.ac.id",
        "password": "password123",
    }
]

equipment = [
    {"id": "E01", "name": "Oscilloscope", "category": "Electronics", "stock": 3, "condition": "good"},
    {"id": "E02", "name": "Binocular Microscope", "category": "Biology", "stock": 4, "condition": "good"},
    {"id": "E03", "name": "Digital Multimeter", "category": "Electronics", "stock": 5, "condition": "good"},
    {"id": "E04", "name": "Analytical Balance", "category": "Chemistry", "stock": 2, "condition": "needs_check"},
]

members = [
    {"id": "M01", "name": "Nadia Kusuma", "nim": "1301220001", "email": "nadia@student.telkomuniversity.ac.id", "phone": "0812000001"},
    {"id": "M02", "name": "Rafi Pratama", "nim": "1301220002", "email": "rafi@student.telkomuniversity.ac.id", "phone": "0812000002"},
    {"id": "M03", "name": "Bima Sakti", "nim": "1301220003", "email": "bima@student.telkomuniversity.ac.id", "phone": "0812000003"},
]

loans = [
    {
        "id": "L01",
        "member_id": "M01",
        "equipment_id": "E01",
        "quantity": 1,
        "loan_date": "2026-11-10",
        "due_date": "2026-11-17",
        "return_date": None,
        "status": "Overdue",
    },
]


def _next_id(prefix, items):
    return f"{prefix}{len(items) + 1:02d}"


def _enrich_loan(loan):
    member = next((m for m in members if m["id"] == loan["member_id"]), None)
    eq = next((e for e in equipment if e["id"] == loan["equipment_id"]), None)
    today_str = datetime.now().strftime("%Y-%m-%d")

    if loan["return_date"] is not None:
        status = "Returned"
    elif loan["due_date"] < today_str:
        status = "Overdue"
    else:
        status = "Active"

    return {
        **loan,
        "status": status,
        "member_name": member["name"] if member else "-",
        "member_nim": member["nim"] if member else "-",
        "equipment_name": eq["name"] if eq else "-",
        "category": eq["category"] if eq else "General",
    }


@app.route("/", methods=["GET"])
def serve_index():
    return send_from_directory(".", "index.html")


@app.route("/<path:filename>", methods=["OPTIONS"])
def options_handler(filename):
    return ("", 204)


# --- AUTH ---
@app.route("/auth/login", methods=["POST"])
def login():
    body = request.get_json(silent=True) or {}
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    user = next(
        (u for u in users if u["email"].lower() == email and u["password"] == password),
        None,
    )
    if not user:
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify({
        "message": "Login success",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "role": user["role"],
            "email": user["email"],
        },
    })


@app.route("/auth/register", methods=["POST"])
def register():
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    role = (body.get("role") or "Lab Assistant").strip()

    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required"}), 400

    if any(u["email"].lower() == email for u in users):
        return jsonify({"error": "Email already registered"}), 409

    new_user = {
        "id": _next_id("U", users),
        "name": name,
        "role": role,
        "email": email,
        "password": password,
    }
    users.append(new_user)
    return jsonify({
        "message": "Registration success",
        "user": {
            "id": new_user["id"],
            "name": new_user["name"],
            "role": new_user["role"],
            "email": new_user["email"],
        },
    }), 201


# --- EQUIPMENT ---
@app.route("/equipment", methods=["GET"])
def list_equipment():
    q = (request.args.get("q") or "").strip().lower()
    available_only = request.args.get("available_only") == "true"

    data = equipment
    if q:
        data = [
            e for e in data
            if q in e["name"].lower() or q in e["category"].lower() or q in e["id"].lower()
        ]
    if available_only:
        data = [e for e in data if e["stock"] > 0]
    return jsonify(data)


@app.route("/equipment/<eq_id>", methods=["GET"])
def get_equipment(eq_id):
    eq = next((e for e in equipment if e["id"] == eq_id), None)
    if not eq:
        return jsonify({"error": "Equipment not found"}), 404
    return jsonify(eq)


@app.route("/equipment", methods=["POST"])
def create_equipment():
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    category = (body.get("category") or "General").strip()
    stock = int(body.get("stock") or 0)
    condition = (body.get("condition") or "good").strip()

    if not name or stock < 0:
        return jsonify({"error": "Name and non-negative stock are required"}), 400

    item = {
        "id": _next_id("E", equipment),
        "name": name,
        "category": category,
        "stock": stock,
        "condition": condition,
    }
    equipment.append(item)
    return jsonify(item), 201


@app.route("/equipment/<eq_id>", methods=["PUT"])
def update_equipment(eq_id):
    eq = next((e for e in equipment if e["id"] == eq_id), None)
    if not eq:
        return jsonify({"error": "Equipment not found"}), 404

    body = request.get_json(silent=True) or {}
    for field in ("name", "category", "condition"):
        if field in body and str(body[field]).strip():
            eq[field] = str(body[field]).strip()
    if "stock" in body and int(body["stock"]) >= 0:
        eq["stock"] = int(body["stock"])
    return jsonify(eq)


@app.route("/equipment/<eq_id>", methods=["DELETE"])
def delete_equipment(eq_id):
    global equipment
    before = len(equipment)
    equipment = [e for e in equipment if e["id"] != eq_id]
    if len(equipment) == before:
        return jsonify({"error": "Equipment not found"}), 404
    return jsonify({"message": "Equipment deleted"})


# --- MEMBERS ---
@app.route("/members", methods=["GET"])
def list_members():
    q = (request.args.get("q") or "").strip().lower()
    data = members
    if q:
        data = [
            m for m in data
            if q in m["name"].lower() or q in m["nim"].lower() or q in m["email"].lower()
        ]
    return jsonify(data)


@app.route("/members/<member_id>", methods=["GET"])
def get_member(member_id):
    m = next((item for item in members if item["id"] == member_id), None)
    if not m:
        return jsonify({"error": "Member not found"}), 404
    return jsonify(m)


@app.route("/members", methods=["POST"])
def create_member():
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    nim = (body.get("nim") or "").strip()
    email = (body.get("email") or "").strip()
    phone = (body.get("phone") or "").strip()

    if not name or not nim or not email:
        return jsonify({"error": "Name, NIM, and email are required"}), 400

    item = {
        "id": _next_id("M", members),
        "name": name,
        "nim": nim,
        "email": email,
        "phone": phone,
    }
    members.append(item)
    return jsonify(item), 201


@app.route("/members/<member_id>", methods=["PUT"])
def update_member(member_id):
    m = next((item for item in members if item["id"] == member_id), None)
    if not m:
        return jsonify({"error": "Member not found"}), 404

    body = request.get_json(silent=True) or {}
    for field in ("name", "nim", "email", "phone"):
        if field in body and str(body[field]).strip():
            m[field] = str(body[field]).strip()
    return jsonify(m)


@app.route("/members/<member_id>", methods=["DELETE"])
def delete_member(member_id):
    global members
    before = len(members)
    members = [m for m in members if m["id"] != member_id]
    if len(members) == before:
        return jsonify({"error": "Member not found"}), 404
    return jsonify({"message": "Member deleted"})


@app.route("/members/<member_id>/history", methods=["GET"])
def member_loan_history(member_id):
    m = next((item for item in members if item["id"] == member_id), None)
    if not m:
        return jsonify({"error": "Member not found"}), 404
    history = [_enrich_loan(ln) for ln in loans if ln["member_id"] == member_id]
    return jsonify({"member": m, "history": history})


# --- LOANS & REPORTS ---
@app.route("/loans", methods=["GET"])
def list_loans():
    q = (request.args.get("q") or "").strip().lower()
    status_filter = (request.args.get("status") or "").strip().lower()
    data = [_enrich_loan(ln) for ln in loans]

    if status_filter:
        data = [ln for ln in data if ln["status"].lower() == status_filter]
    if q:
        data = [
            ln for ln in data
            if q in ln["id"].lower()
            or q in ln["member_name"].lower()
            or q in ln["equipment_name"].lower()
            or q in ln["status"].lower()
        ]
    return jsonify(data)


@app.route("/loans/<loan_id>", methods=["GET"])
def get_loan(loan_id):
    ln = next((item for item in loans if item["id"] == loan_id), None)
    if not ln:
        return jsonify({"error": "Loan not found"}), 404
    return jsonify(_enrich_loan(ln))


@app.route("/loans", methods=["POST"])
def create_loan():
    body = request.get_json(silent=True) or {}
    member_id = (body.get("member_id") or "").strip()
    equipment_id = (body.get("equipment_id") or "").strip()
    quantity = int(body.get("quantity") or 1)
    days = int(body.get("loan_days") or 7)

    member = next((m for m in members if m["id"] == member_id), None)
    if not member:
        return jsonify({"error": "Member not registered"}), 404

    eq = next((e for e in equipment if e["id"] == equipment_id), None)
    if not eq:
        return jsonify({"error": "Equipment not found"}), 404

    if quantity <= 0 or eq["stock"] < quantity:
        return jsonify({"error": "Insufficient equipment stock"}), 400

    eq["stock"] -= quantity
    now = datetime.now()
    loan = {
        "id": _next_id("L", loans),
        "member_id": member["id"],
        "equipment_id": eq["id"],
        "quantity": quantity,
        "loan_date": now.strftime("%Y-%m-%d"),
        "due_date": (now + timedelta(days=days)).strftime("%Y-%m-%d"),
        "return_date": None,
        "status": "Active",
    }
    loans.append(loan)
    return jsonify(_enrich_loan(loan)), 201


@app.route("/loans/<loan_id>", methods=["PUT"])
def update_loan(loan_id):
    ln = next((item for item in loans if item["id"] == loan_id), None)
    if not ln:
        return jsonify({"error": "Loan not found"}), 404

    body = request.get_json(silent=True) or {}
    if "due_date" in body and str(body["due_date"]).strip():
        ln["due_date"] = str(body["due_date"]).strip()
    if "status" in body and str(body["status"]).strip():
        ln["status"] = str(body["status"]).strip()
    return jsonify(_enrich_loan(ln))


@app.route("/loans/<loan_id>/return", methods=["PUT"])
def return_equipment(loan_id):
    ln = next((item for item in loans if item["id"] == loan_id), None)
    if not ln:
        return jsonify({"error": "Loan not found"}), 404

    if ln["return_date"] is None:
        ln["return_date"] = datetime.now().strftime("%Y-%m-%d")
        ln["status"] = "Returned"
        eq = next((e for e in equipment if e["id"] == ln["equipment_id"]), None)
        if eq:
            eq["stock"] += ln["quantity"]

    return jsonify(_enrich_loan(ln))


@app.route("/loans/<loan_id>", methods=["DELETE"])
def delete_loan(loan_id):
    global loans
    before = len(loans)
    loans = [item for item in loans if item["id"] != loan_id]
    if len(loans) == before:
        return jsonify({"error": "Loan not found"}), 404
    return jsonify({"message": "Loan deleted"})


@app.route("/reports/overdue", methods=["GET"])
def overdue_report():
    overdue_items = [ln for ln in (_enrich_loan(item) for item in loans) if ln["status"] == "Overdue"]
    return jsonify(overdue_items)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)