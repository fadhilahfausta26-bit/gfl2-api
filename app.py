import os
import pymysql
from datetime import timedelta
from flask import Flask, request, jsonify, render_template
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "elmo-tactical-secret-key-2026")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=12)

jwt = JWTManager(app)


def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST") or os.getenv("MYSQL_HOST") or "127.0.0.1",
        user=os.getenv("DB_USER") or os.getenv("MYSQL_USER") or "fafa",
        password=os.getenv("DB_PASSWORD") or os.getenv("MYSQL_PASSWORD") or "",
        database=os.getenv("DB_NAME") or os.getenv("MYSQL_DB") or "db_gfl2_roster",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )


# ================= FRONTEND ROUTES =================
@app.route("/")
def index_page():
    return render_template("index.html")


@app.route("/auth")
def login_page():
    return render_template("login.html")


@app.route("/register-page")
def register_page():
    return render_template("register.html")


# ================= AUTH API =================
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"message": "Username and password are required"}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                return jsonify({"message": "Username is already registered"}), 409

            hashed_pw = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, hashed_pw)
            )
        return jsonify({"message": "Commander registered successfully"}), 201
    finally:
        conn.close()


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()

        if not user or not check_password_hash(user["password"], password):
            return jsonify({"message": "Invalid username or password"}), 401

        access_token = create_access_token(identity=username)
        return jsonify({
            "message": "Login successful",
            "access_token": access_token
        }), 200
    finally:
        conn.close()


# ================= T-DOLL CRUD API =================
ELEMENT_ORDER_SQL = '''
    CASE element
        WHEN 'Omni' THEN 1
        WHEN 'Burn' THEN 2
        WHEN 'Freeze' THEN 3
        WHEN 'Corrosion' THEN 4
        WHEN 'Hydro' THEN 5
        WHEN 'Electric' THEN 6
        WHEN 'Physical' THEN 7
        ELSE 8
    END ASC,
    CASE rarity WHEN 'SSR' THEN 1 ELSE 2 END ASC,
    id ASC
'''

@app.route("/dolls", methods=["GET"])
@jwt_required()
def get_dolls():
    element_filter = request.args.get("element")
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            if element_filter:
                cursor.execute(f"SELECT * FROM dolls WHERE element = %s ORDER BY {ELEMENT_ORDER_SQL}", (element_filter,))
            else:
                cursor.execute(f"SELECT * FROM dolls ORDER BY {ELEMENT_ORDER_SQL}")
            dolls = cursor.fetchall()
        return jsonify({"data": dolls}), 200
    finally:
        conn.close()


@app.route("/dolls", methods=["POST"])
@jwt_required()
def add_doll():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    element = data.get("element")
    rarity = data.get("rarity")

    if not name or not element or not rarity:
        return jsonify({"message": "Name, element, and rarity are required"}), 400

    fortification = int(data.get("fortification", 0))
    level = int(data.get("level", 60))
    remoulding = int(data.get("remoulding", 1))
    signature_weapon = data.get("signature_weapon", "No")
    weapon = data.get("weapon", "-")

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """INSERT INTO dolls
                   (name, element, rarity, weapon, fortification, level, remoulding, signature_weapon)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (name, element, rarity, weapon, fortification, level, remoulding, signature_weapon)
            )
        return jsonify({"message": f"T-Doll {name} deployed successfully"}), 201
    finally:
        conn.close()


@app.route("/dolls/<int:doll_id>", methods=["PUT"])
@jwt_required()
def update_doll(doll_id):
    data = request.get_json() or {}
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM dolls WHERE id = %s", (doll_id,))
            existing = cursor.fetchone()
            if not existing:
                return jsonify({"message": "T-Doll not found"}), 404

            name = data.get("name", existing["name"])
            element = data.get("element", existing["element"])
            rarity = data.get("rarity", existing["rarity"])
            weapon = data.get("weapon", existing.get("weapon") or "-")
            fortification = int(data.get("fortification", existing["fortification"]))
            level = int(data.get("level", existing.get("level") or 60))
            remoulding = int(data.get("remoulding", existing.get("remoulding") or 1))
            signature_weapon = data.get("signature_weapon", existing.get("signature_weapon") or "No")

            cursor.execute(
                """UPDATE dolls
                   SET name=%s, element=%s, rarity=%s, weapon=%s, fortification=%s,
                       level=%s, remoulding=%s, signature_weapon=%s
                   WHERE id=%s""",
                (name, element, rarity, weapon, fortification, level, remoulding, signature_weapon, doll_id)
            )
        return jsonify({"message": f"T-Doll {name} updated successfully"}), 200
    finally:
        conn.close()


@app.route("/dolls/<int:doll_id>", methods=["DELETE"])
@jwt_required()
def delete_doll(doll_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM dolls WHERE id = %s", (doll_id,))
            if cursor.rowcount == 0:
                return jsonify({"message": "T-Doll not found"}), 404

            # Urutkan ulang ID menjadi 1, 2, 3, ... dan reset AUTO_INCREMENT
            cursor.execute("SET @num := 0;")
            cursor.execute("UPDATE dolls SET id = (@num := @num + 1) ORDER BY id ASC;")
            cursor.execute("ALTER TABLE dolls AUTO_INCREMENT = 1;")
        return jsonify({"message": "T-Doll removed and roster IDs re-indexed"}), 200
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
