from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
import secrets
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime


app = Flask(__name__)

SECRET_KEY = os.environ.get("ISLAM_ZAKY_SECRET_KEY")

if not SECRET_KEY:
    if os.environ.get("PRODUCTION", "0") == "1":
        raise RuntimeError(
            "ISLAM_ZAKY_SECRET_KEY must be set when PRODUCTION=1"
        )
    SECRET_KEY = secrets.token_hex(32)

app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("PRODUCTION", "0") == "1"
)

# ==========================================
# SECURITY HEADERS
# ==========================================

@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = (
        "strict-origin-when-cross-origin"
    )
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    if os.environ.get("PRODUCTION", "0") == "1":
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )

    return response


DATABASE = "database.db"


# ==========================================
# DATABASE
# ==========================================

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():

    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            level TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# LOGIN REQUIRED
# ==========================================

def login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


# ==========================================
# HOME
# ==========================================

@app.route("/")
@login_required
def home():

    return render_template("index.html")


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("home"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:

            flash("من فضلك أدخل البريد الإلكتروني وكلمة المرور.")

            return render_template("login.html")

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(
            user["password_hash"],
            password
        ):

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_level"] = user["level"]

            return redirect(url_for("home"))

        flash("البريد الإلكتروني أو كلمة المرور غير صحيحة.")

    return render_template("login.html")


# ==========================================
# REGISTER
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if "user_id" in session:
        return redirect(url_for("home"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        level = request.form.get("level", "").strip()

        if not name or not email or not password or not level:

            flash("من فضلك أكمل جميع البيانات.")

            return render_template("register.html")

        if password != confirm_password:

            flash("كلمتا المرور غير متطابقتين.")

            return render_template("register.html")

        if len(password) < 6:

            flash("كلمة المرور يجب أن تكون 6 أحرف على الأقل.")

            return render_template("register.html")

        if level not in [
            "المرحلة الإعدادية",
            "المرحلة الثانوية"
        ]:

            flash("اختار المرحلة الدراسية.")

            return render_template("register.html")

        conn = get_db()

        existing_user = conn.execute(
            "SELECT id FROM users WHERE email=?",
            (email,)
        ).fetchone()

        if existing_user:

            conn.close()

            flash("البريد الإلكتروني مستخدم بالفعل.")

            return render_template("register.html")

        password_hash = generate_password_hash(password)

        created_at = datetime.now().isoformat()

        cursor = conn.execute("""
            INSERT INTO users
            (name, email, password_hash, level, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            email,
            password_hash,
            level,
            created_at
        ))

        user_id = cursor.lastrowid

        conn.commit()
        conn.close()

        session["user_id"] = user_id
        session["user_name"] = name
        session["user_level"] = level

        return redirect(url_for("home"))

    return render_template("register.html")


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# ==========================================
# SUBJECTS
# ==========================================

@app.route("/subjects")
@login_required
def subjects():

    subjects_data = [

        {
            "name": "الأحياء",
            "icon": "🧬",
            "description": "افهم عالم الكائنات الحية بطريقة سهلة وممتعة.",
            "slug": "biology"
        },

        {
            "name": "الجيولوجيا",
            "icon": "🪨",
            "description": "اكتشف أسرار الأرض وتكوينها.",
            "slug": "geology"
        },

        {
            "name": "العلوم المتكاملة",
            "icon": "⚗️",
            "description": "اربط العلوم ببعضها وافهم الصورة كاملة.",
            "slug": "integrated-science"
        },

        {
            "name": "العلوم",
            "icon": "🔬",
            "description": "ابني أساس قوي في العلوم.",
            "slug": "science"
        }

    ]

    return render_template(
        "subjects.html",
        subjects=subjects_data
    )


# ==========================================
# SUBJECT PAGE
# ==========================================

@app.route("/subject/<subject_name>")
@login_required
def subject(subject_name):

    subjects_data = {

        "biology": {
            "name": "الأحياء",
            "icon": "🧬",
            "description": "رحلة لفهم الكائنات الحية.",
            "units": [
                "أساسيات الأحياء",
                "الخلية",
                "جسم الإنسان",
                "التنوع الحيوي"
            ]
        },

        "geology": {
            "name": "الجيولوجيا",
            "icon": "🪨",
            "description": "اكتشف أسرار الأرض.",
            "units": [
                "الصخور",
                "المعادن",
                "طبقات الأرض",
                "تاريخ الأرض"
            ]
        },

        "integrated-science": {
            "name": "العلوم المتكاملة",
            "icon": "⚗️",
            "description": "اربط العلوم مع بعضها.",
            "units": [
                "الطاقة",
                "الكيمياء",
                "الفيزياء",
                "الأحياء"
            ]
        },

        "science": {
            "name": "العلوم",
            "icon": "🔬",
            "description": "علوم الإعدادية.",
            "units": [
                "المادة",
                "الطاقة",
                "القوى",
                "البيئة"
            ]
        }

    }

    if subject_name not in subjects_data:

        return "المادة غير موجودة", 404

    return render_template(
        "subject.html",
        subject=subjects_data[subject_name]
    )


# ==========================================
# GRADES
# ==========================================

@app.route("/grades/<level>")
@login_required
def grades(level):

    if level == "prep":

        grades_list = [
            "أولى إعدادي",
            "ثانية إعدادي",
            "ثالثة إعدادي"
        ]

        level_name = "المرحلة الإعدادية"

    elif level == "secondary":

        grades_list = [
            "أولى ثانوي",
            "ثانية ثانوي",
            "ثالثة ثانوي"
        ]

        level_name = "المرحلة الثانوية"

    else:

        return "المرحلة غير موجودة", 404

    return render_template(
        "grades.html",
        grades=grades_list,
        level_name=level_name,
        level=level
    )


# ==========================================
# GRADE PAGE
# ==========================================

@app.route("/grade/<level>/<year>")
@login_required
def grade(level, year):

    if level not in [
        "secondary",
        "prep"
    ]:

        return "المرحلة غير موجودة", 404

    if year not in [
        "first",
        "second",
        "third"
    ]:

        return "السنة غير موجودة", 404

    return render_template(
        "grade.html",
        level=level,
        year=year,
        phone="01016012813",
        whatsapp="201125591191"
    )


# ==========================================
# PROFILE / STUDENT ACCOUNT
# ==========================================
#
# حسابي أصبح يفتح الـDashboard الجديدة
# ==========================================

@app.route("/profile")
@login_required
def profile():

    return render_template(
        "dashboard.html",
        user_name=session.get("user_name"),
        user_level=session.get("user_level")
    )


# ==========================================
# OLD DASHBOARD ROUTE
# ==========================================
#
# لو حد فتح /dashboard مباشرة،
# نوديه لنفس صفحة حسابي الجديدة.
# ==========================================

@app.route("/dashboard")
@login_required
def dashboard():

    return redirect(url_for("profile"))


# ==========================================
# CONTACT
# ==========================================

@app.route("/contact")
@login_required
def contact():

    return render_template(
        "contact.html",
        phone="01016012813",
        whatsapp="201125591191"
    )


# ==========================================
# START APP
# ==========================================

if __name__ == "__main__":
    init_database()

    app.run(
        debug=False,
        host="0.0.0.0",
        port=5000
    )