from flask import Flask, jsonify, request
from flask_cors import CORS
import pymysql
import bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from functools import wraps

app = Flask(__name__)

# ================================
# CORS
# ================================
CORS(app)

# ================================
# JWT
# ================================
app.config["JWT_SECRET_KEY"] = "super-secret-key-very-long-key-for-security"
jwt = JWTManager(app)

# ================================
# DATABASE CONNECTION
# ================================
def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="habiba",
        database="pits",
        cursorclass=pymysql.cursors.DictCursor
    )

# ================================
# REGISTER
# ================================
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    username = data.get("username")
    password = data.get("password")
    role = data.get("role", "user")

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM user WHERE username=%s", (username,))
    existing = cursor.fetchone()

    if existing:
        conn.close()
        return jsonify({"error": "Username already exists"}), 400

    hashed = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    cursor.execute(
        "INSERT INTO user (username,password,role) VALUES (%s,%s,%s)",
        (username, hashed, role)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": f"{role} created successfully"}), 201


# ================================
# LOGIN
# ================================
@app.route("/login", methods=["POST"])
def login():

    data = request.json
    username = data.get("username")
    password = data.get("password")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id,username,password,role FROM user WHERE username=%s",
        (username,)
    )

    user = cursor.fetchone()
    conn.close()

    if not user:
        return jsonify({"error": "Invalid username or password"}), 401

    if not bcrypt.checkpw(
        password.encode("utf-8"),
        user["password"].encode("utf-8")
    ):
        return jsonify({"error": "Invalid username or password"}), 401

    token = create_access_token(identity=str(user["id"]))

    return jsonify({
        "message": "Login successful",
        "access_token": token,
        "role": user["role"]
    })


# ================================
# ADMIN CHECK
# ================================
def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT role FROM user WHERE id=%s", (user_id,))
        user = cursor.fetchone()

        conn.close()

        if user["role"] != "admin":
            return jsonify({"error": "Admins only"}), 403

        return fn(*args, **kwargs)

    return wrapper


# ================================
# HELPER FILTER
# ================================
def get_condition(period):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT MAX(visit_date) as max_date FROM visits")
    max_date = cursor.fetchone()["max_date"]

    conn.close()

    if period == "month":
        return f"WHERE visit_date >= DATE_SUB('{max_date}', INTERVAL 1 MONTH)"
    elif period == "quarter":
        return f"WHERE visit_date >= DATE_SUB('{max_date}', INTERVAL 3 MONTH)"
    elif period == "year":
        return f"WHERE visit_date >= DATE_SUB('{max_date}', INTERVAL 1 YEAR)"
    else:
        return ""


# ================================
# DASHBOARD SUMMARY (ADMIN ONLY)
# ================================
@app.route("/dashboard-summary")
@admin_required
def dashboard_summary():

    period = request.args.get("period", "all")
    condition = get_condition(period)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(f"SELECT COUNT(*) as total FROM visits {condition}")
    total_visits = cursor.fetchone()["total"]

    cursor.execute(f"SELECT SUM(total_cost) as revenue FROM visits {condition}")
    total_revenue = cursor.fetchone()["revenue"] or 0

    conn.close()

    avg_daily = total_visits / 30 if total_visits else 0

    return jsonify({
        "total_sales": total_visits,
        "total_revenue": float(total_revenue),
        "avg_daily_cases": avg_daily,
        "peak_day_cases": 13
    })


# ================================
# DAILY CASES
# ================================
@app.route("/daily-cases")
@jwt_required()
def daily_cases():

    period = request.args.get("period", "all")
    condition = get_condition(period)

    conn = get_connection()
    cursor = conn.cursor()

    query = f"""
    SELECT DATE(visit_date) as visit_date,
           diagnosis,
           COUNT(*) as cases
    FROM visits
    {condition}
    GROUP BY DATE(visit_date), diagnosis
    ORDER BY visit_date
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    conn.close()

    return jsonify(rows)


# ================================
# MONTHLY REVENUE
# ================================
@app.route("/monthly-revenue")
@jwt_required()
def monthly_revenue():

    period = request.args.get("period", "all")
    condition = get_condition(period)

    conn = get_connection()
    cursor = conn.cursor()

    query = f"""
    SELECT MONTH(visit_date) as month,
           SUM(total_cost) as revenue
    FROM visits
    {condition}
    GROUP BY MONTH(visit_date)
    ORDER BY month
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    conn.close()

    return jsonify(rows)


# ================================
# DOCTOR PERFORMANCE
# ================================
@app.route("/doctor-performance")
@jwt_required()
def doctor_performance():

    period = request.args.get("period", "all")
    condition = get_condition(period)

    conn = get_connection()
    cursor = conn.cursor()

    query = f"""
    SELECT D.name,
           COUNT(*) as cases
    FROM Doctor D
    LEFT JOIN visits V
    ON D.doctor_id = V.doctor_id
    {condition.replace("visit_date","V.visit_date")}
    GROUP BY D.name
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    conn.close()

    return jsonify(rows)


# ================================
# ALL VISITS
# ================================
@app.route("/all-visits")
@jwt_required()
def all_visits():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            V.visit_id,
            V.animal_id,
            V.doctor_id,
            D.name as doctor_name,
            V.visit_date,
            V.diagnosis,
            V.total_cost
        FROM visits V
        LEFT JOIN Doctor D
        ON V.doctor_id = D.doctor_id
        ORDER BY V.visit_date DESC
    """)

    data = cursor.fetchall()
    conn.close()

    return jsonify(data)


# ================================
# RUN SERVER
# ================================
if __name__ == "__main__":
    app.run(debug=True)