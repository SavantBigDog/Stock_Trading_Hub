from flask import (
    Flask,
    render_template,
    jsonify,
    request,
    redirect,
    url_for,
    session,
    flash,
)
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user,
)
from werkzeug.security import generate_password_hash, check_password_hash
from screener_logic import StockScreener
import json
import os
import sqlite3
import random
import string

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.secret_key = (
    "super_secret_key_change_this_in_production"  # Required for session/flash
)

# --- Database & User Model ---
DB_NAME = "users.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  phone TEXT)"""
    )

    # Check if default user exists
    c.execute("SELECT * FROM users WHERE email=?", ("jim@jimcawley.com",))
    if not c.fetchone():
        print("Creating default user...")
        hashed_pw = generate_password_hash("Hv81^U32e")
        c.execute(
            "INSERT INTO users (email, password, phone) VALUES (?, ?, ?)",
            ("jim@jimcawley.com", hashed_pw, "6027215071"),
        )
        conn.commit()
    conn.close()


class User(UserMixin):
    def __init__(self, id, email, phone):
        self.id = id
        self.email = email
        self.phone = phone

    @staticmethod
    def get(user_id):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE id=?", (user_id,))
        user = c.fetchone()
        conn.close()
        if user:
            return User(id=user[0], email=user[1], phone=user[3])
        return None

    @staticmethod
    def get_by_email(email):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=?", (email,))
        user = c.fetchone()
        conn.close()
        return user  # Returns tuple (id, email, password, phone)


# --- Login Manager Setup ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)


# --- App Logic ---
screener = StockScreener()
DEFAULT_TICKERS = [
    "AAPL",
    "MSFT",
    "NVDA",
    "AMD",
    "GOOGL",
    "META",
    "TSLA",
    "AVGO",
    "ADBE",
    "INTC",
]
PRESETS_FILE = "presets.json"


def load_presets():
    if not os.path.exists(PRESETS_FILE):
        return {}
    try:
        with open(PRESETS_FILE, "r") as f:
            return json.load(f)
    except:
        return {}


def save_presets(presets):
    with open(PRESETS_FILE, "w") as f:
        json.dump(presets, f, indent=4)


# --- Auth Routes ---


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user_data = User.get_by_email(email)

        if user_data and check_password_hash(user_data[2], password):
            # Generate 2FA Code
            code = "".join(random.choices(string.digits, k=6))
            session["2fa_code"] = code
            session["2fa_user_id"] = user_data[0]

            # MOCK SMS SENDING
            print(f"\n{'='*40}")
            print(f"MOCK SMS TO {user_data[3]}: Your code is {code}")
            print(f"{'='*40}\n")

            return redirect(url_for("verify_2fa"))
        else:
            flash("Invalid email or password", "error")

    return render_template("login.html")


@app.route("/verify-2fa", methods=["GET", "POST"])
def verify_2fa():
    if "2fa_user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        code = request.form.get("code")
        correct_code = session.get("2fa_code")

        if code == correct_code:
            user_id = session["2fa_user_id"]
            user = User.get(user_id)
            login_user(user)

            # Clear 2FA session data
            session.pop("2fa_code", None)
            session.pop("2fa_user_id", None)

            return redirect(url_for("index"))
        else:
            flash("Invalid code. Check the console logs.", "error")

    return render_template("verify_2fa.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


def update_env_file(key, value):
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    try:
        # Read existing
        lines = []
        if os.path.exists(env_path):
            with open(env_path, "r") as f:
                lines = f.readlines()

        # Check if key exists
        key_found = False
        new_lines = []
        for line in lines:
            if line.startswith(f"{key}="):
                new_lines.append(f"{key}={value}\n")
                key_found = True
            else:
                new_lines.append(line)

        if not key_found:
            # Append if not found
            if new_lines and not new_lines[-1].endswith("\n"):
                new_lines.append("\n")
            new_lines.append(f"{key}={value}\n")

        # Write back
        with open(env_path, "w") as f:
            f.writelines(new_lines)

        # Update current process env as well
        os.environ[key] = value
        return True
    except Exception as e:
        print(f"Error updating .env: {e}")
        return False


@app.route("/account", methods=["GET", "POST"])
@login_required
def account():
    if request.method == "POST":
        # Check which form was submitted
        if "api_settings" in request.form:
            # API Settings Update
            polygon_key = request.form.get("polygon_key", "")
            finnhub_key = request.form.get("finnhub_key", "")
            twilio_sid = request.form.get("twilio_sid", "")
            twilio_token = request.form.get("twilio_token", "")
            twilio_from = request.form.get("twilio_from", "")
            target_phone = request.form.get("target_phone", "")

            update_env_file("POLYGON_API_KEY", polygon_key)
            update_env_file("FINNHUB_API_KEY", finnhub_key)
            update_env_file("TWILIO_ACCOUNT_SID", twilio_sid)
            update_env_file("TWILIO_AUTH_TOKEN", twilio_token)
            update_env_file("TWILIO_PHONE_NUMBER", twilio_from)
            update_env_file("TARGET_PHONE_NUMBER", target_phone)

            # Re-init notification manager with new keys if needed (or rely on restart)
            # screener.notifier = NotificationManager() # Optional immediate reload

            flash(
                "API Configuration saved. Valid keys will take effect immediately.",
                "success",
            )
            return redirect(url_for("account"))

        else:
            # Profile Update
            email = request.form.get("email")
            phone = request.form.get("phone")
            new_password = request.form.get("new_password")
            current_password = request.form.get("current_password")

            # Verify current password
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("SELECT password FROM users WHERE id=?", (current_user.id,))
            stored_pw = c.fetchone()[0]

            if not check_password_hash(stored_pw, current_password):
                flash("Incorrect current password", "error")
                conn.close()
                return redirect(url_for("account"))

            # Update fields
            try:
                if new_password:
                    hashed_new = generate_password_hash(new_password)
                    c.execute(
                        "UPDATE users SET email=?, phone=?, password=? WHERE id=?",
                        (email, phone, hashed_new, current_user.id),
                    )
                else:
                    c.execute(
                        "UPDATE users SET email=?, phone=? WHERE id=?",
                        (email, phone, current_user.id),
                    )
                conn.commit()
                flash("Account updated successfully", "success")
            except sqlite3.IntegrityError:
                flash("Email already in use", "error")
            finally:
                conn.close()

            return redirect(url_for("account"))

    # GET: Prepare template data
    api_config = {
        "polygon_key": os.getenv("POLYGON_API_KEY", ""),
        "finnhub_key": os.getenv("FINNHUB_API_KEY", ""),
        "twilio_sid": os.getenv("TWILIO_ACCOUNT_SID", ""),
        "twilio_token": os.getenv("TWILIO_AUTH_TOKEN", ""),
        "twilio_from": os.getenv("TWILIO_PHONE_NUMBER", ""),
        "target_phone": os.getenv("TARGET_PHONE_NUMBER", ""),
    }

    return render_template("account.html", api_config=api_config)


# --- Main Routes (Protected) ---


@app.route("/api/presets", methods=["GET", "POST"])
@login_required
def handle_presets():
    if request.method == "GET":
        return jsonify(load_presets())

    if request.method == "POST":
        data = request.json
        name = data.get("name")
        settings = data.get("settings")

        if not name or not settings:
            return jsonify({"error": "Missing name or settings"}), 400

        presets = load_presets()
        presets[name] = settings
        save_presets(presets)
        return jsonify({"success": True, "presets": presets})


@app.route("/")
@login_required
def index():
    return render_template("menu.html")


@app.route("/ai")
@login_required
def ai_indicator():
    return render_template(
        "ai_indicator.html", default_tickers=",".join(DEFAULT_TICKERS)
    )


@app.route("/earnings")
@login_required
def earnings_app():
    return render_template("earnings.html")


@app.route("/scan", methods=["POST"])
@login_required
def scan():
    data = request.json
    tickers_str = data.get("tickers", "")
    sector = data.get(
        "sector", "All"
    )  # Can be string "All" or list ["Tech", "Finance"]
    exchange = data.get("exchange", "Any")
    limit = int(data.get("limit", 50))

    # Determine tickers to scan
    # If user manually entered tickers (and it's not the default placeholder), use those
    if tickers_str and tickers_str != DEFAULT_TICKERS and tickers_str.strip():
        tickers = [t.strip().upper() for t in tickers_str.split(",") if t.strip()]
    else:
        # Use Sector/Exchange logic
        tickers = screener.get_tickers(sector=sector, exchange=exchange, limit=limit)

    timeframe = data.get("timeframe", "1d")

    # Parse timeframe
    multiplier = 1
    timespan = "day"

    if timeframe == "1m":
        multiplier = 1
        timespan = "minute"
    elif timeframe == "5m":
        multiplier = 5
        timespan = "minute"
    elif timeframe == "15m":
        multiplier = 15
        timespan = "minute"
    elif timeframe == "30m":
        multiplier = 30
        timespan = "minute"
    elif timeframe == "1h":
        multiplier = 1
        timespan = "hour"
    elif timeframe == "4h":
        multiplier = 4
        timespan = "hour"
    elif timeframe == "1d":
        multiplier = 1
        timespan = "day"

    # Extract advanced parameters
    params = {
        "window": data.get("window"),
        "sigma": data.get("sigma"),
        "mult": data.get("mult"),
        "rsi_len": data.get("rsi_len"),
        "rsi_bull": data.get("rsi_bull"),
        "rsi_bear": data.get("rsi_bear"),
        "vol_len": data.get("vol_len"),
        "vol_mult": data.get("vol_mult"),
        "bias_method": data.get("bias_method"),
    }

    # Filter out None values to let screener use defaults
    params = {k: v for k, v in params.items() if v is not None}

    results, metadata = screener.scan(
        tickers, multiplier=multiplier, timespan=timespan, params=params
    )
    return jsonify({"results": results, "metadata": metadata})


if __name__ == "__main__":
    init_db()  # Initialize DB on startup
    app.run(debug=True, port=5000)
