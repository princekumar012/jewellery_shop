import customtkinter as ctk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime
from decimal import Decimal
import hashlib

# ============================================================
# SUNAINA JEWELLERS
# FINAL GOLD SHOP MANAGEMENT SYSTEM
# Warm Ivory + Burgundy + Gold UI
#
# IMPORTANT:
# This program is designed to work with the existing
# `gold_shopp` database without assuming that every table uses
# exactly the same column names.
#
# Change ONLY DB_PASSWORD below.
# ============================================================

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "0000000"
DB_NAME = "gold_shopp"

SHOP_NAME = "SUNAINA JEWELLERS"
SHOP_TAGLINE = "Trust  •  Purity  •  Tradition"
SHOP_ADDRESS = "Anand Bazar, Gandhi Chowk, Danapur, Patna - 801503"
SHOP_MOBILE = "9473383372, 8210789252, 9504493924"

# ---------------- APP / THEME ----------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title(f"{SHOP_NAME} - Gold Shop Management System")
app.geometry("1500x900")
app.minsize(1180, 720)

# Reference-style premium palette
BG = "#F3EEE5"          # warm ivory - NOT pure white
PANEL = "#FBF8F1"
CARD = "#FFFDF8"
CARD_SOFT = "#F7F1E6"
BURGUNDY = "#4B071D"
BURGUNDY_2 = "#650B29"
BURGUNDY_3 = "#7B1737"
GOLD = "#C9A24A"
GOLD_LIGHT = "#E8D18B"
TEXT = "#2B2430"
MUTED = "#776D68"
BORDER = "#E4D8C8"
GREEN = "#27855A"
GREEN_SOFT = "#E2F4EA"
RED = "#C64050"
RED_SOFT = "#F9E3E6"
BLUE = "#367DB8"
BLUE_SOFT = "#E4F0FA"
ORANGE = "#D77B20"
ORANGE_SOFT = "#FFF0DD"
PURPLE = "#7A4FB3"
PURPLE_SOFT = "#F0E7F9"

# ---------------- TREEVIEW STYLE ----------------
style = ttk.Style()
try:
    style.theme_use("clam")
except Exception:
    pass

style.configure(
    "Treeview",
    background=CARD,
    foreground=TEXT,
    fieldbackground=CARD,
    rowheight=36,
    borderwidth=0,
    relief="flat",
    font=("Segoe UI", 10)
)
style.configure(
    "Treeview.Heading",
    background=CARD_SOFT,
    foreground=TEXT,
    font=("Segoe UI", 10, "bold"),
    relief="flat",
    padding=(8, 9)
)
style.map(
    "Treeview",
    background=[("selected", "#F2DDA0")],
    foreground=[("selected", TEXT)]
)
style.map(
    "Treeview.Heading",
    background=[("active", "#EDE1CF")]
)

# ============================================================
# DATABASE / SCHEMA-SAFE HELPERS
# ============================================================

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="000000000",
        database="gold_shopp",
        auth_plugin="mysql_native_password"
    )


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def setup_users_table():
    """Create the login table and the first admin account if needed."""
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(64) NOT NULL,
                mobile VARCHAR(20) DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Upgrade an existing users table without requiring manual SQL.
        cur.execute("SHOW COLUMNS FROM users LIKE 'mobile'")
        if cur.fetchone() is None:
            cur.execute("ALTER TABLE users ADD COLUMN mobile VARCHAR(20) DEFAULT NULL")

        cur.execute("SELECT id FROM users LIMIT 1")
        if cur.fetchone() is None:
            cur.execute(
                "INSERT INTO users (username, password_hash, mobile) VALUES (%s, %s, %s)",
                ("admin", hash_password("1234"), None)
            )
        conn.commit()
        return True
    except Exception:
        if conn:
            try:
                conn.rollback()
            except Exception:
                pass
        return False
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


def authenticate_user(username, password):
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, username FROM users WHERE username=%s AND password_hash=%s LIMIT 1",
            (username, hash_password(password))
        )
        return cur.fetchone()
    except Exception:
        return None
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


def get_current_username():
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT username FROM users ORDER BY id LIMIT 1")
        row = cur.fetchone()
        return row[0] if row else "admin"
    except Exception:
        return "admin"
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


def get_account_details():
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT username, mobile FROM users ORDER BY id LIMIT 1")
        row = cur.fetchone()
        return (row[0], row[1] or "") if row else ("admin", "")
    except Exception:
        return ("admin", "")
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


def change_login_credentials(current_password, new_username, new_password, new_mobile):
    conn = cur = None
    try:
        if not new_username or not new_password:
            return False, "Username and new password are required."
        if new_mobile and (not new_mobile.isdigit() or len(new_mobile) != 10):
            return False, "Mobile number must be exactly 10 digits."

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id FROM users WHERE username=%s AND password_hash=%s LIMIT 1",
            (get_current_username(), hash_password(current_password))
        )
        row = cur.fetchone()
        if not row:
            return False, "Current password is incorrect."

        cur.execute(
            "SELECT id FROM users WHERE username=%s AND id<>%s LIMIT 1",
            (new_username, row[0])
        )
        if cur.fetchone():
            return False, "That username is already in use."

        cur.execute(
            "UPDATE users SET username=%s, password_hash=%s, mobile=%s WHERE id=%s",
            (new_username, hash_password(new_password), new_mobile or None, row[0])
        )
        conn.commit()
        return True, "Username, password and mobile number changed successfully."
    except Exception as e:
        if conn:
            try:
                conn.rollback()
            except Exception:
                pass
        return False, str(e)
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


def db_columns(table_name):
    """Return real columns from MySQL. Never guess."""
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(f"SHOW COLUMNS FROM `{table_name}`")
        return [row[0] for row in cur.fetchall()]
    except Exception:
        return []
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


def col(table, candidates):
    """Find the first candidate that actually exists."""
    columns = db_columns(table)
    for name in candidates:
        if name in columns:
            return name
    return None


def qcol(name):
    return f"`{name}`"


def table_exists(table):
    return bool(db_columns(table))


def safe_float(value, default=0.0):
    try:
        if value is None or str(value).strip() == "":
            return default
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_int(value, default=0):
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def money(value):
    return f"₹ {safe_float(value):,.2f}"


def short_money(value):
    value = safe_float(value)
    if abs(value) >= 10000000:
        return f"₹ {value/10000000:.2f} Cr"
    if abs(value) >= 100000:
        return f"₹ {value/100000:.2f} L"
    if abs(value) >= 1000:
        return f"₹ {value/1000:.1f}K"
    return f"₹ {value:,.0f}"


def get_scalar(query, params=(), default=0):
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, params)
        row = cur.fetchone()
        return row[0] if row else default
    except Exception:
        return default
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


def friendly_db_error(error):
    text = str(error)
    if "1054" in text or "Unknown column" in text:
        return (
            "Database column mismatch was prevented/identified.\n\n"
            f"{text}\n\n"
            "The program now reads the real table columns before "
            "building Customer, Supplier and Gold Rate queries."
        )
    if "1146" in text or "doesn't exist" in text:
        return (
            f"{text}\n\n"
            "Required table is missing from database `gold_shopp`."
        )
    return text


def insert_dynamic(table, data):
    """
    Insert only columns that really exist.
    Returns lastrowid.
    """
    actual = db_columns(table)
    usable = [(k, v) for k, v in data.items() if k in actual]
    if not usable:
        raise Exception(
            f"No matching columns found in `{table}`.\n"
            f"Existing columns: {', '.join(actual) or 'table not found'}"
        )

    cols_sql = ", ".join(qcol(k) for k, _ in usable)
    placeholders = ", ".join(["%s"] * len(usable))
    values = tuple(v for _, v in usable)

    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            f"INSERT INTO `{table}` ({cols_sql}) VALUES ({placeholders})",
            values
        )
        conn.commit()
        return cur.lastrowid
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


def clear_frame(frame):
    for widget in frame.winfo_children():
        widget.destroy()


# ============================================================
# UI HELPERS
# ============================================================

def button(parent, text, command, width=150, fg=BURGUNDY,
           hover=BURGUNDY_3, text_color="#FFFFFF", height=38):
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width,
        height=height,
        fg_color=fg,
        hover_color=hover,
        text_color=text_color,
        corner_radius=7,
        font=ctk.CTkFont(size=12, weight="bold")
    )


def page_title(page, title, subtitle=""):
    top = ctk.CTkFrame(page, fg_color="transparent")
    top.pack(fill="x", padx=24, pady=(20, 8))

    left = ctk.CTkFrame(top, fg_color="transparent")
    left.pack(side="left")

    ctk.CTkLabel(
        left,
        text=title,
        font=ctk.CTkFont(size=25, weight="bold"),
        text_color=TEXT
    ).pack(anchor="w")

    if subtitle:
        ctk.CTkLabel(
            left,
            text=subtitle,
            font=ctk.CTkFont(size=12),
            text_color=MUTED
        ).pack(anchor="w", pady=(3, 0))

    ctk.CTkLabel(
        top,
        text=datetime.now().strftime("%d %b %Y"),
        font=ctk.CTkFont(size=12),
        text_color=MUTED
    ).pack(side="right", pady=8)


def card(parent, title=None, icon="", width=None):
    box = ctk.CTkFrame(
        parent,
        fg_color=CARD,
        corner_radius=10,
        border_width=1,
        border_color=BORDER,
        width=width if width else 0
    )
    if title:
        head = ctk.CTkFrame(box, fg_color="transparent")
        head.pack(fill="x", padx=16, pady=(13, 5))
        if icon:
            ctk.CTkLabel(
                head, text=icon,
                font=ctk.CTkFont(size=17),
                text_color=BURGUNDY
            ).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            head,
            text=title,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=TEXT
        ).pack(side="left")
    return box


def show_error(title, error):
    messagebox.showerror(title, friendly_db_error(error))


# ============================================================
# LOGIN SCREEN
# ============================================================

login_frame = ctk.CTkFrame(app, fg_color=BURGUNDY, corner_radius=0)

login_left = ctk.CTkFrame(login_frame, fg_color=BURGUNDY, corner_radius=0)
login_left.pack(side="left", fill="both", expand=True)

ctk.CTkLabel(
    login_left,
    text="SJ",
    font=ctk.CTkFont(size=86, weight="bold"),
    text_color=GOLD_LIGHT
).pack(pady=(120, 5))

ctk.CTkLabel(
    login_left,
    text=SHOP_NAME,
    font=ctk.CTkFont(size=32, weight="bold"),
    text_color="#F9E4A6"
).pack()

ctk.CTkLabel(
    login_left,
    text=SHOP_TAGLINE,
    font=ctk.CTkFont(size=14),
    text_color="#F3E4CC"
).pack(pady=8)

ctk.CTkLabel(
    login_left,
    text="Jewellery Billing & Management System",
    font=ctk.CTkFont(size=13),
    text_color="#E4CFC0"
).pack(pady=25)

ctk.CTkLabel(
    login_left,
    text="Quality\nTrust\nTradition",
    font=ctk.CTkFont(size=23, weight="bold"),
    text_color="#EACF83",
    justify="center"
).pack(pady=25)

login_right = ctk.CTkFrame(
    login_frame,
    fg_color=BG,
    corner_radius=0
)
login_right.pack(side="right", fill="both", expand=True)

login_box = ctk.CTkFrame(
    login_right,
    fg_color=CARD,
    corner_radius=14,
    border_width=1,
    border_color=BORDER,
    width=430,
    height=450
)
login_box.place(relx=0.5, rely=0.5, anchor="center")
login_box.pack_propagate(False)

ctk.CTkLabel(
    login_box,
    text="Welcome Back",
    font=ctk.CTkFont(size=25, weight="bold"),
    text_color=TEXT
).pack(pady=(50, 5))

ctk.CTkLabel(
    login_box,
    text="Login to your account",
    font=ctk.CTkFont(size=12),
    text_color=MUTED
).pack(pady=(0, 25))

login_user = ctk.CTkEntry(
    login_box,
    placeholder_text="Username",
    width=300,
    height=42
)
login_user.pack(pady=8)

login_pass = ctk.CTkEntry(
    login_box,
    placeholder_text="Password",
    show="•",
    width=300,
    height=42
)
login_pass.pack(pady=8)

login_status = ctk.CTkLabel(
    login_box, text="", text_color=RED
)
login_status.pack(pady=5)


def do_login():
    username = login_user.get().strip()
    password = login_pass.get().strip()

    if not username or not password:
        login_status.configure(text="Please enter username and password")
        return

    if authenticate_user(username, password):
        login_frame.pack_forget()
        main_frame.pack(fill="both", expand=True)
        show_dashboard()
    else:
        login_status.configure(text="Invalid username or password")


button(
    login_box,
    "LOGIN",
    do_login,
    width=300,
    height=42,
    fg=BURGUNDY,
    hover=BURGUNDY_3
).pack(pady=15)

ctk.CTkLabel(
    login_box,
    text="Default: admin / 1234",
    font=ctk.CTkFont(size=11),
    text_color=MUTED
).pack(pady=5)


# ============================================================
# MAIN LAYOUT
# ============================================================

main_frame = ctk.CTkFrame(app, fg_color=BG, corner_radius=0)

sidebar = ctk.CTkFrame(
    main_frame,
    width=225,
    fg_color=BURGUNDY,
    corner_radius=0
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = ctk.CTkFrame(
    main_frame,
    fg_color=BG,
    corner_radius=0
)
content.pack(side="right", fill="both", expand=True)

# ---------------- HEADER ----------------
header = ctk.CTkFrame(
    content,
    height=82,
    fg_color=BURGUNDY,
    corner_radius=0
)
header.pack(fill="x")
header.pack_propagate(False)

brand = ctk.CTkFrame(header, fg_color="transparent")
brand.pack(side="left", padx=24)

ctk.CTkLabel(
    brand,
    text="SJ",
    font=ctk.CTkFont(size=42, weight="bold"),
    text_color=GOLD_LIGHT
).pack(side="left", padx=(0, 13))

brand_text = ctk.CTkFrame(brand, fg_color="transparent")
brand_text.pack(side="left")

ctk.CTkLabel(
    brand_text,
    text=SHOP_NAME,
    font=ctk.CTkFont(size=23, weight="bold"),
    text_color="#F7D984"
).pack(anchor="w")

ctk.CTkLabel(
    brand_text,
    text=SHOP_TAGLINE,
    font=ctk.CTkFont(size=10),
    text_color="#E8D7C5"
).pack(anchor="w")

header_right = ctk.CTkFrame(header, fg_color="transparent")
header_right.pack(side="right", padx=22)

ctk.CTkLabel(
    header_right,
    text=SHOP_ADDRESS,
    font=ctk.CTkFont(size=11),
    text_color="#F0DFCC"
).pack(anchor="e")

ctk.CTkLabel(
    header_right,
    text="Mob: " + SHOP_MOBILE,
    font=ctk.CTkFont(size=10),
    text_color="#E5CCB8"
).pack(anchor="e")

clock_label = ctk.CTkLabel(
    header,
    text="",
    font=ctk.CTkFont(size=11, weight="bold"),
    text_color="#F7D984"
)
clock_label.pack(side="right", padx=20)


def update_clock():
    clock_label.configure(
        text=datetime.now().strftime("%d-%m-%Y  %I:%M:%S %p")
    )
    app.after(1000, update_clock)


update_clock()

# ---------------- SIDEBAR BRAND ----------------
ctk.CTkLabel(
    sidebar,
    text="SUNAINA",
    font=ctk.CTkFont(size=22, weight="bold"),
    text_color=GOLD_LIGHT
).pack(pady=(22, 0))

ctk.CTkLabel(
    sidebar,
    text="JEWELLERS",
    font=ctk.CTkFont(size=11),
    text_color="#E5CDBB"
).pack()

ctk.CTkFrame(
    sidebar,
    height=1,
    fg_color="#7D3048"
).pack(fill="x", padx=20, pady=18)

# ---------------- PAGES ----------------
dashboard_page = ctk.CTkFrame(content, fg_color=BG)
sales_page = ctk.CTkFrame(content, fg_color=BG)
purchase_page = ctk.CTkFrame(content, fg_color=BG)
products_page = ctk.CTkFrame(content, fg_color=BG)
customers_page = ctk.CTkFrame(content, fg_color=BG)
suppliers_page = ctk.CTkFrame(content, fg_color=BG)
payments_page = ctk.CTkFrame(content, fg_color=BG)
gold_rate_page = ctk.CTkFrame(content, fg_color=BG)
reports_page = ctk.CTkFrame(content, fg_color=BG)
settings_page = ctk.CTkFrame(content, fg_color=BG)

pages = [
    dashboard_page, sales_page, purchase_page, products_page,
    customers_page, suppliers_page, payments_page,
    gold_rate_page, reports_page, settings_page
]

for p in pages:
    p.place(x=0, y=0, relwidth=1, relheight=1)

# ---------------- NAVIGATION ----------------
nav_buttons = {}


def show_page(page):
    page.tkraise()


def nav_button(text, icon, page, command):
    b = ctk.CTkButton(
        sidebar,
        text=f"{icon}   {text}",
        anchor="w",
        height=43,
        fg_color="transparent",
        hover_color=BURGUNDY_2,
        text_color="#F7E7D5",
        corner_radius=7,
        font=ctk.CTkFont(size=12, weight="bold"),
        command=command
    )
    b.pack(fill="x", padx=10, pady=3)
    nav_buttons[page] = b
    return b


nav_button("Dashboard", "⌂", dashboard_page, lambda: show_dashboard())
nav_button("Sales / Billing", "₹", sales_page, lambda: show_sales())
nav_button("Purchase", "▣", purchase_page, lambda: show_purchase())
nav_button("Stock / Inventory", "◈", products_page, lambda: show_products())
nav_button("Customers", "●", customers_page, lambda: show_customers())
nav_button("Suppliers", "◆", suppliers_page, lambda: show_suppliers())
nav_button("Payments", "₹", payments_page, lambda: show_payments())
nav_button("Gold Rate", "◇", gold_rate_page, lambda: show_gold_rate())
nav_button("Reports", "▤", reports_page, lambda: show_reports())
nav_button("Settings", "⚙", settings_page, lambda: show_settings())

ctk.CTkFrame(
    sidebar,
    height=1,
    fg_color="#7D3048"
).pack(fill="x", padx=20, pady=14)


def logout():
    main_frame.pack_forget()
    login_pass.delete(0, "end")
    login_status.configure(text="")
    login_frame.pack(fill="both", expand=True)


ctk.CTkButton(
    sidebar,
    text="↪   Logout",
    anchor="w",
    height=40,
    fg_color="#3A0617",
    hover_color=BURGUNDY_2,
    text_color="#F5D7C5",
    corner_radius=7,
    command=logout
).pack(fill="x", padx=10, pady=3)

ctk.CTkLabel(
    sidebar,
    text="Quality • Trust • Tradition",
    font=ctk.CTkFont(size=10),
    text_color="#BFA092"
).pack(side="bottom", pady=18)


def active_nav(page):
    for p, b in nav_buttons.items():
        b.configure(
            fg_color=GOLD if p == page else "transparent",
            text_color=TEXT if p == page else "#F7E7D5",
            hover_color="#D9B45D" if p == page else BURGUNDY_2
        )


# ============================================================
# DASHBOARD
# ============================================================

def show_dashboard():
    active_nav(dashboard_page)
    show_page(dashboard_page)
    clear_frame(dashboard_page)

    page_title(
        dashboard_page,
        "Dashboard",
        "Welcome to Sunaina Jewellers"
    )

    # Top search / date area
    top = ctk.CTkFrame(dashboard_page, fg_color="transparent")
    top.pack(fill="x", padx=25, pady=(0, 8))

    search = ctk.CTkEntry(
        top,
        placeholder_text="⌕  Search Invoice / Customer / Product...",
        height=38
    )
    search.pack(side="left", fill="x", expand=True, padx=(0, 10))

    ctk.CTkLabel(
        top,
        text="Today",
        fg_color=CARD,
        corner_radius=7,
        text_color=MUTED,
        width=100,
        height=38
    ).pack(side="right")

    # Statistics
    stats = ctk.CTkFrame(dashboard_page, fg_color="transparent")
    stats.pack(fill="x", padx=25, pady=5)

    today_sales = get_scalar(
        "SELECT COALESCE(SUM(grand_total),0) FROM sales "
        "WHERE DATE(sale_date)=CURDATE()"
    ) if table_exists("sales") and "grand_total" in db_columns("sales") else 0

    today_purchase = get_scalar(
        "SELECT COALESCE(SUM(grand_total),0) FROM purchases "
        "WHERE DATE(purchase_date)=CURDATE()"
    ) if table_exists("purchases") and "grand_total" in db_columns("purchases") else 0

    total_stock = get_scalar(
        "SELECT COALESCE(SUM(quantity),0) FROM products"
    ) if table_exists("products") and "quantity" in db_columns("products") else 0

    customer_due = 0
    supplier_due = 0
    if table_exists("sales") and "due_amount" in db_columns("sales"):
        customer_due = get_scalar(
            "SELECT COALESCE(SUM(due_amount),0) FROM sales"
        )
    if table_exists("purchases") and "due_amount" in db_columns("purchases"):
        supplier_due = get_scalar(
            "SELECT COALESCE(SUM(due_amount),0) FROM purchases"
        )

    stat_data = [
        ("Today's Sales", money(today_sales), "Sales today", GREEN, "₹"),
        ("Today's Purchase", money(today_purchase), "Purchase today", BLUE, "▣"),
        ("Stock Quantity", str(safe_int(total_stock)), "Total items", PURPLE, "◇"),
        ("Customer Due", money(customer_due), "Outstanding", ORANGE, "●"),
        ("Supplier Due", money(supplier_due), "Outstanding", RED, "◆"),
    ]

    for title, value, sub, accent, icon in stat_data:
        box = ctk.CTkFrame(
            stats,
            fg_color=CARD,
            corner_radius=10,
            border_width=1,
            border_color=BORDER
        )
        box.pack(side="left", fill="both", expand=True, padx=5)

        ctk.CTkLabel(
            box, text=icon,
            width=38, height=38,
            corner_radius=19,
            fg_color=accent,
            text_color="white",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=15, pady=(13, 5))

        ctk.CTkLabel(
            box, text=title,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=15)

        ctk.CTkLabel(
            box, text=value,
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=15, pady=2)

        ctk.CTkLabel(
            box, text=sub,
            font=ctk.CTkFont(size=10),
            text_color=MUTED
        ).pack(anchor="w", padx=15, pady=(0, 13))

    # Middle area
    body = ctk.CTkFrame(dashboard_page, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=25, pady=10)

    left = ctk.CTkFrame(body, fg_color="transparent")
    left.pack(side="left", fill="both", expand=True, padx=(0, 8))

    right = ctk.CTkFrame(body, fg_color="transparent", width=285)
    right.pack(side="right", fill="y", padx=(8, 0))
    right.pack_propagate(False)

    # Recent sales
    recent = card(left, "Today's Sales (Recent)", "▣")
    recent.pack(fill="both", expand=True, pady=(0, 8))

    tree = ttk.Treeview(
        recent,
        columns=("Invoice", "Customer", "Amount", "Date"),
        show="headings"
    )
    for c, w in [
        ("Invoice", 150), ("Customer", 180),
        ("Amount", 140), ("Date", 170)
    ]:
        tree.heading(c, text=c)
        tree.column(c, width=w)

    tree.pack(fill="both", expand=True, padx=15, pady=(5, 15))

    if table_exists("sales"):
        sales_cols = db_columns("sales")
        customer_id_col = col("sales", ["customer_id"])
        invoice_col = col("sales", ["invoice_no", "invoice_number"])
        total_col = col("sales", ["grand_total", "total_amount", "total"])
        date_col = col("sales", ["sale_date", "created_at", "date"])

        customer_name_col = col(
            "customers",
            ["name", "customer_name", "customerName", "full_name"]
        ) if table_exists("customers") else None

        if invoice_col and total_col and date_col:
            conn = cur = None
            try:
                conn = get_connection()
                cur = conn.cursor()

                if customer_id_col and customer_name_col:
                    query = f"""
                        SELECT s.{qcol(invoice_col)},
                               COALESCE(c.{qcol(customer_name_col)}, 'Walk-in Customer'),
                               s.{qcol(total_col)},
                               s.{qcol(date_col)}
                        FROM sales s
                        LEFT JOIN customers c
                          ON s.{qcol(customer_id_col)} = c.{qcol(col('customers',['customer_id']) or 'customer_id')}
                        ORDER BY s.{qcol(date_col)} DESC
                        LIMIT 10
                    """
                else:
                    query = f"""
                        SELECT s.{qcol(invoice_col)}, 'Walk-in Customer',
                               s.{qcol(total_col)}, s.{qcol(date_col)}
                        FROM sales s
                        ORDER BY s.{qcol(date_col)} DESC
                        LIMIT 10
                    """

                cur.execute(query)
                for r in cur.fetchall():
                    date_value = (
                        r[3].strftime("%d-%m-%Y %I:%M %p")
                        if hasattr(r[3], "strftime") else str(r[3])
                    )
                    tree.insert(
                        "", "end",
                        values=(r[0], r[1], money(r[2]), date_value)
                    )
            except Exception:
                pass
            finally:
                try:
                    if cur:
                        cur.close()
                    if conn:
                        conn.close()
                except Exception:
                    pass

    # Quick actions
    quick = card(right, "Quick Actions", "⚡")
    quick.pack(fill="x", pady=(0, 10))

    button(
        quick, "New Sale", show_sales, width=230,
        fg=BURGUNDY, hover=BURGUNDY_3
    ).pack(padx=15, pady=(10, 5))

    button(
        quick, "New Purchase", show_purchase, width=230,
        fg=BURGUNDY_2, hover=BURGUNDY_3
    ).pack(padx=15, pady=5)

    button(
        quick, "Check Stock", show_products, width=230,
        fg=GOLD, hover="#D9B45D", text_color=TEXT
    ).pack(padx=15, pady=5)

    ctk.CTkLabel(
        quick,
        text="“Har khwaab ki shuruaat\nek sahi kadam se hoti hai...”",
        font=ctk.CTkFont(size=11, slant="italic"),
        text_color=MUTED,
        justify="center"
    ).pack(pady=16)

    # Stock summary
    stock_box = card(right, "Stock Summary", "◈")
    stock_box.pack(fill="both", expand=True)

    if table_exists("products"):
        pcols = db_columns("products")
        pname = col("products", ["product_name", "name"])
        pqty = col("products", ["quantity", "stock_quantity", "qty"])
        pcat = col("products", ["category", "product_category"])

        if pname and pqty:
            conn = cur = None
            try:
                conn = get_connection()
                cur = conn.cursor()
                select_cat = f"`{pcat}`" if pcat else "'Jewellery'"
                cur.execute(
                    f"SELECT {select_cat}, COALESCE(SUM(`{pqty}`),0) "
                    f"FROM products GROUP BY {select_cat} LIMIT 6"
                )
                rows = cur.fetchall()
                for category, qty in rows:
                    row = ctk.CTkFrame(stock_box, fg_color="transparent")
                    row.pack(fill="x", padx=15, pady=5)
                    ctk.CTkLabel(
                        row, text=str(category or "Jewellery"),
                        text_color=TEXT
                    ).pack(side="left")
                    ctk.CTkLabel(
                        row, text=str(safe_int(qty)),
                        text_color=BURGUNDY,
                        font=ctk.CTkFont(weight="bold")
                    ).pack(side="right")
            except Exception:
                pass
            finally:
                try:
                    if cur:
                        cur.close()
                    if conn:
                        conn.close()
                except Exception:
                    pass


# ============================================================
# SALES / BILLING
# ============================================================

sale_items = []


def show_sales():
    active_nav(sales_page)
    show_page(sales_page)
    clear_frame(sales_page)
    sale_items.clear()

    page_title(
        sales_page,
        "Sales / Billing",
        "Create jewellery invoice with HUID, weight, rate and charges"
    )

    outer = ctk.CTkScrollableFrame(
        sales_page,
        fg_color="transparent"
    )
    outer.pack(fill="both", expand=True, padx=20, pady=5)

    # Customer
    customer_box = card(outer, "Customer Details", "●")
    customer_box.pack(fill="x", pady=7)

    customer_row = ctk.CTkFrame(customer_box, fg_color="transparent")
    customer_row.pack(fill="x", padx=15, pady=(3, 15))

    customer_name = ctk.CTkEntry(
        customer_row, placeholder_text="Customer Name", height=38
    )
    customer_mobile = ctk.CTkEntry(
        customer_row, placeholder_text="Mobile", height=38
    )
    customer_address = ctk.CTkEntry(
        customer_row, placeholder_text="Address", height=38
    )

    for w in (customer_name, customer_mobile, customer_address):
        w.pack(side="left", fill="x", expand=True, padx=5)

    # Product section
    product_box = card(outer, "Sales - Product", "◇")
    product_box.pack(fill="x", pady=7)

    grid = ctk.CTkFrame(product_box, fg_color="transparent")
    grid.pack(fill="x", padx=15, pady=8)

    def entry(label, placeholder, row, col_index):
        ctk.CTkLabel(
            grid, text=label, text_color=MUTED
        ).grid(
            row=row*2, column=col_index,
            padx=6, pady=(4, 2), sticky="w"
        )
        e = ctk.CTkEntry(grid, placeholder_text=placeholder, height=36)
        e.grid(
            row=row*2+1, column=col_index,
            padx=6, pady=(0, 8), sticky="ew"
        )
        return e

    code_entry = entry("Item Code / Product ID", "e.g. 1", 0, 0)
    name_entry = entry("Product Name", "Gold Ring", 0, 1)
    huid_entry = entry("HUID", "HUID number", 0, 2)

    ctk.CTkLabel(
        grid, text="Purity", text_color=MUTED
    ).grid(row=0, column=3, padx=6, pady=(4,2), sticky="w")
    purity_combo = ctk.CTkComboBox(
        grid,
        values=["24K", "22K", "18K", "14K"],
        state="readonly",
        height=36
    )
    purity_combo.set("22K")
    purity_combo.grid(
        row=1, column=3, padx=6, pady=(0,8), sticky="ew"
    )

    gross_entry = entry("Gross Weight (g)", "0.000", 1, 0)
    stone_weight_entry = entry("Stone Weight (g)", "0.000", 1, 1)
    rate_entry = entry("Gold Rate / 10g", "0.00", 1, 2)
    making_entry = entry("Making Charge (₹)", "0.00", 1, 3)

    stone_charge_entry = entry("Stone Charge (₹)", "0.00", 2, 0)
    quantity_entry = entry("Quantity", "1", 2, 1)

    net_label = ctk.CTkLabel(
        grid,
        text="Net Weight: 0.000 g",
        text_color=GREEN,
        font=ctk.CTkFont(size=12, weight="bold")
    )
    net_label.grid(
        row=5, column=2, columnspan=2,
        padx=6, pady=8, sticky="e"
    )

    for i in range(4):
        grid.grid_columnconfigure(i, weight=1)

    def update_net(*args):
        gross = safe_float(gross_entry.get())
        stone = safe_float(stone_weight_entry.get())
        net_label.configure(
            text=f"Net Weight: {max(gross-stone,0):.3f} g"
        )

    gross_entry.bind("<KeyRelease>", update_net)
    stone_weight_entry.bind("<KeyRelease>", update_net)

    bill_frame = ctk.CTkFrame(product_box, fg_color="transparent")
    bill_frame.pack(fill="both", padx=15, pady=5)

    bill_cols = (
        "Code", "Product", "HUID", "Purity",
        "Net Wt", "Rate/10g", "Making", "Stone", "Qty", "Amount"
    )
    bill_tree = ttk.Treeview(
        bill_frame, columns=bill_cols, show="headings", height=7
    )
    widths = [70, 130, 120, 65, 75, 90, 85, 80, 55, 110]
    for c, w in zip(bill_cols, widths):
        bill_tree.heading(c, text=c)
        bill_tree.column(c, width=w, anchor="center")

    bill_tree.pack(fill="x", expand=False)

    def add_item():
        name = name_entry.get().strip()
        if not name:
            messagebox.showwarning("Required", "Enter product name.")
            return

        gross = safe_float(gross_entry.get())
        stone_wt = safe_float(stone_weight_entry.get())
        net = max(gross - stone_wt, 0)
        rate10 = safe_float(rate_entry.get())
        making = safe_float(making_entry.get())
        stone = safe_float(stone_charge_entry.get())
        qty = max(safe_int(quantity_entry.get(), 1), 1)

        gold = (net / 10) * rate10
        amount = (gold + making + stone) * qty

        item = {
            "product_id": safe_int(code_entry.get(), 0),
            "code": code_entry.get().strip(),
            "name": name,
            "huid": huid_entry.get().strip(),
            "purity": purity_combo.get(),
            "net": net,
            "rate10": rate10,
            "making": making,
            "stone": stone,
            "qty": qty,
            "gold_value": gold * qty,
            "amount": amount
        }
        sale_items.append(item)

        bill_tree.insert(
            "", "end",
            values=(
                item["code"], item["name"], item["huid"],
                item["purity"], f'{item["net"]:.3f}',
                f'{item["rate10"]:,.2f}',
                f'{item["making"]:,.2f}',
                f'{item["stone"]:,.2f}',
                item["qty"], money(item["amount"])
            )
        )
        recalculate()

    def remove_item():
        selected = bill_tree.selection()
        if not selected:
            return
        indexes = [bill_tree.index(x) for x in selected]
        for i in sorted(indexes, reverse=True):
            if 0 <= i < len(sale_items):
                sale_items.pop(i)
        for item in selected:
            bill_tree.delete(item)
        recalculate()

    action_row = ctk.CTkFrame(product_box, fg_color="transparent")
    action_row.pack(fill="x", padx=15, pady=10)

    button(
        action_row, "+ Add Item", add_item, width=140,
        fg=GOLD, hover="#D9B45D", text_color=TEXT
    ).pack(side="left", padx=5)

    button(
        action_row, "Remove Selected", remove_item, width=155,
        fg=RED, hover="#A92D3E"
    ).pack(side="left", padx=5)

    # Calculation + payment
    bottom = ctk.CTkFrame(outer, fg_color="transparent")
    bottom.pack(fill="x", pady=7)

    calc = card(bottom, "Calculation", "▤")
    calc.pack(side="left", fill="both", expand=True, padx=(0,7))

    pay = card(bottom, "Payment & Customer Balance", "₹")
    pay.pack(side="right", fill="both", expand=True, padx=(7,0))

    gold_value_label = ctk.CTkLabel(calc, text="Gold Value: ₹ 0.00")
    making_label = ctk.CTkLabel(calc, text="Making Charge: ₹ 0.00")
    stone_label = ctk.CTkLabel(calc, text="Stone Charge: ₹ 0.00")
    subtotal_label = ctk.CTkLabel(
        calc, text="Subtotal: ₹ 0.00",
        font=ctk.CTkFont(weight="bold")
    )
    gst_label = ctk.CTkLabel(calc, text="GST (3%): ₹ 0.00")
    grand_label = ctk.CTkLabel(
        calc, text="GRAND TOTAL: ₹ 0.00",
        font=ctk.CTkFont(size=16, weight="bold"),
        text_color=BURGUNDY
    )

    for w in (
        gold_value_label, making_label, stone_label,
        subtotal_label, gst_label, grand_label
    ):
        w.pack(anchor="w", padx=20, pady=4)

    discount_entry = ctk.CTkEntry(
        calc, placeholder_text="Discount (₹)", height=35
    )
    discount_entry.pack(fill="x", padx=20, pady=5)

    paid_entry = ctk.CTkEntry(
        pay, placeholder_text="Paid Amount (₹)", height=35
    )
    paid_entry.pack(fill="x", padx=20, pady=(15,7))

    payment_method = ctk.CTkComboBox(
        pay,
        values=["Cash", "UPI", "Card", "Bank Transfer", "Cheque"],
        state="readonly",
        height=35
    )
    payment_method.set("Cash")
    payment_method.pack(fill="x", padx=20, pady=7)

    due_label = ctk.CTkLabel(
        pay,
        text="Balance Due: ₹ 0.00",
        text_color=RED,
        font=ctk.CTkFont(size=14, weight="bold")
    )
    due_label.pack(anchor="w", padx=20, pady=8)

    ctk.CTkLabel(
        pay,
        text="Customer balance is calculated from this invoice.",
        text_color=MUTED,
        font=ctk.CTkFont(size=10)
    ).pack(anchor="w", padx=20, pady=(0, 15))

    def recalculate():
        gold = sum(x["gold_value"] for x in sale_items)
        making = sum(x["making"] for x in sale_items)
        stone = sum(x["stone"] * x["qty"] for x in sale_items)
        subtotal = gold + making + stone
        discount = safe_float(discount_entry.get())
        taxable = max(subtotal - discount, 0)
        gst = taxable * 0.03
        grand = taxable + gst
        paid = safe_float(paid_entry.get())
        due = max(grand - paid, 0)

        gold_value_label.configure(text=f"Gold Value: {money(gold)}")
        making_label.configure(text=f"Making Charge: {money(making)}")
        stone_label.configure(text=f"Stone Charge: {money(stone)}")
        subtotal_label.configure(text=f"Subtotal: {money(subtotal)}")
        gst_label.configure(text=f"GST (3%): {money(gst)}")
        grand_label.configure(text=f"GRAND TOTAL: {money(grand)}")
        due_label.configure(text=f"Balance Due: {money(due)}")

        return gold, making, stone, subtotal, discount, gst, grand, paid, due

    discount_entry.bind("<KeyRelease>", lambda e: recalculate())
    paid_entry.bind("<KeyRelease>", lambda e: recalculate())

    def save_sale():
        if not sale_items:
            messagebox.showwarning("Empty Bill", "Add at least one item.")
            return

        sales_cols = db_columns("sales")
        sale_items_cols = db_columns("sale_items")
        if not sales_cols:
            show_error("Sales Database Error", "The `sales` table was not found.")
            return
        if not sale_items_cols:
            show_error("Sales Database Error", "The `sale_items` table was not found.")
            return

        required_sales = ["invoice_no", "grand_total"]
        missing = [x for x in required_sales if x not in sales_cols]
        if missing:
            show_error(
                "Sales Database Error",
                "Required sales columns are missing: " +
                ", ".join(missing) +
                "\n\nExisting columns:\n" + ", ".join(sales_cols)
            )
            return

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            _, _, _, subtotal, discount, gst, grand, paid, due = recalculate()

            # ---------- CUSTOMER ----------
            customer_id = None
            if table_exists("customers"):
                ccols = db_columns("customers")
                cid = col("customers", ["customer_id", "id"])
                cname_col = col(
                    "customers",
                    ["name", "customer_name", "customerName", "full_name"]
                )
                cmobile_col = col(
                    "customers",
                    ["mobile", "phone", "contact", "contact_no", "mobile_no"]
                )
                caddress_col = col(
                    "customers",
                    ["address", "customer_address"]
                )

                cname = customer_name.get().strip()
                mobile = customer_mobile.get().strip()

                if cid and cmobile_col and mobile:
                    cur.execute(
                        f"SELECT `{cid}` FROM customers "
                        f"WHERE `{cmobile_col}`=%s LIMIT 1",
                        (mobile,)
                    )
                    row = cur.fetchone()
                    if row:
                        customer_id = row[0]

                if customer_id is None and cname and cname_col:
                    data = {cname_col: cname}
                    if cmobile_col:
                        data[cmobile_col] = mobile
                    if caddress_col:
                        data[caddress_col] = customer_address.get().strip()

                    cols_sql = ", ".join(qcol(k) for k in data)
                    placeholders = ", ".join(["%s"] * len(data))
                    cur.execute(
                        f"INSERT INTO customers ({cols_sql}) "
                        f"VALUES ({placeholders})",
                        tuple(data.values())
                    )
                    customer_id = cur.lastrowid

            # ---------- SALES ----------
            invoice_no = "SJ-" + datetime.now().strftime("%Y%m%d%H%M%S")

            sales_data = {
                "invoice_no": invoice_no,
                "customer_id": customer_id,
                "subtotal": subtotal,
                "discount": discount,
                "gst": gst,
                "grand_total": grand,
                "paid_amount": paid,
                "due_amount": due,
                "payment_method": payment_method.get(),
                "sale_date": datetime.now()
            }

            usable_sales = {
                k: v for k, v in sales_data.items()
                if k in sales_cols
            }
            cols_sql = ", ".join(qcol(k) for k in usable_sales)
            placeholders = ", ".join(["%s"] * len(usable_sales))
            cur.execute(
                f"INSERT INTO sales ({cols_sql}) VALUES ({placeholders})",
                tuple(usable_sales.values())
            )
            sale_id = cur.lastrowid

            # ---------- SALE ITEMS ----------
            for item in sale_items:
                item_data = {
                    "sale_id": sale_id,
                    "product_id": item["product_id"] if item["product_id"] > 0 else None,
                    "quantity": item["qty"],
                    "net_weight": item["net"],
                    "rate": item["rate10"],
                    "making_charge": item["making"],
                    "stone_charge": item["stone"],
                    "amount": item["amount"],
                    "item_code": item["code"],
                    "product_name": item["name"],
                    "huid": item["huid"],
                    "purity": item["purity"],
                    "gold_value": item["gold_value"]
                }
                usable_item = {
                    k: v for k, v in item_data.items()
                    if k in sale_items_cols
                }

                if "sale_id" not in usable_item:
                    raise Exception(
                        "`sale_items.sale_id` is required but was not found.\n"
                        "Existing columns: " + ", ".join(sale_items_cols)
                    )

                cols_sql = ", ".join(qcol(k) for k in usable_item)
                placeholders = ", ".join(["%s"] * len(usable_item))
                cur.execute(
                    f"INSERT INTO sale_items ({cols_sql}) "
                    f"VALUES ({placeholders})",
                    tuple(usable_item.values())
                )

                # ---------- STOCK ----------
                product_id_col = col("products", ["product_id", "id"]) \
                    if table_exists("products") else None
                qty_col = col("products", ["quantity", "stock_quantity", "qty"]) \
                    if table_exists("products") else None

                if product_id_col and qty_col and item["product_id"] > 0:
                    cur.execute(
                        f"UPDATE products SET `{qty_col}` = "
                        f"GREATEST(COALESCE(`{qty_col}`,0)-%s,0) "
                        f"WHERE `{product_id_col}`=%s",
                        (item["qty"], item["product_id"])
                    )

            # ---------- PAYMENT ----------
            if paid > 0 and table_exists("payments"):
                pcols = db_columns("payments")
                payment_data = {
                    "payment_type": "SALE",
                    "reference_id": sale_id,
                    "amount": paid,
                    "payment_method": payment_method.get(),
                    "due_amount": due,
                    "payment_date": datetime.now(),
                    "notes": f"Sale invoice {invoice_no}"
                }
                usable_payment = {
                    k: v for k, v in payment_data.items()
                    if k in pcols
                }
                if usable_payment:
                    cols_sql = ", ".join(qcol(k) for k in usable_payment)
                    placeholders = ", ".join(["%s"] * len(usable_payment))
                    cur.execute(
                        f"INSERT INTO payments ({cols_sql}) "
                        f"VALUES ({placeholders})",
                        tuple(usable_payment.values())
                    )

            conn.commit()
            messagebox.showinfo(
                "Sale Saved",
                f"Sale saved successfully.\n\nInvoice: {invoice_no}\n"
                f"Grand Total: {money(grand)}\n"
                f"Balance Due: {money(due)}"
            )
            show_sales()

        except Exception as e:
            if conn:
                conn.rollback()
            show_error("Sale Save Error", e)
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    button(
        outer,
        "SAVE SALE  /  GENERATE INVOICE",
        save_sale,
        width=280,
        height=46,
        fg=BURGUNDY,
        hover=BURGUNDY_3
    ).pack(fill="x", pady=14)


# ============================================================
# PRODUCTS / STOCK
# ============================================================

def show_products():
    active_nav(products_page)
    show_page(products_page)
    clear_frame(products_page)

    page_title(
        products_page,
        "Stock / Inventory",
        "Manage jewellery products, HUID, purity, weight and quantity"
    )

    outer = ctk.CTkScrollableFrame(
        products_page, fg_color="transparent"
    )
    outer.pack(fill="both", expand=True, padx=20, pady=5)

    form = card(outer, "Product Details", "◈")
    form.pack(fill="x", pady=7)

    grid = ctk.CTkFrame(form, fg_color="transparent")
    grid.pack(fill="x", padx=15, pady=10)

    def make_entry(label, placeholder, row, c):
        ctk.CTkLabel(
            grid, text=label, text_color=MUTED
        ).grid(row=row*2, column=c, padx=6, pady=(3,2), sticky="w")
        e = ctk.CTkEntry(
            grid, placeholder_text=placeholder, height=36
        )
        e.grid(row=row*2+1, column=c, padx=6, pady=(0,8), sticky="ew")
        return e

    pname = make_entry("Product Name", "Gold Ring", 0, 0)
    huid = make_entry("HUID", "HUID number", 0, 1)

    ctk.CTkLabel(
        grid, text="Purity", text_color=MUTED
    ).grid(row=0, column=2, padx=6, pady=(3,2), sticky="w")

    purity = ctk.CTkComboBox(
        grid,
        values=["24K", "22K", "18K", "14K"],
        state="readonly",
        height=36
    )
    purity.set("22K")
    purity.grid(row=1, column=2, padx=6, pady=(0,8), sticky="ew")

    quantity = make_entry("Stock Quantity", "1", 0, 3)
    gross = make_entry("Gross Weight (g)", "0.000", 1, 0)
    stone_wt = make_entry("Stone Weight (g)", "0.000", 1, 1)
    making = make_entry("Making Charge (₹)", "0.00", 1, 2)
    stone_charge = make_entry("Stone Charge (₹)", "0.00", 1, 3)

    net_label = ctk.CTkLabel(
        grid,
        text="Net Weight: 0.000 g",
        text_color=GREEN,
        font=ctk.CTkFont(size=12, weight="bold")
    )
    net_label.grid(
        row=4, column=0, columnspan=2,
        padx=6, pady=7, sticky="w"
    )

    for i in range(4):
        grid.grid_columnconfigure(i, weight=1)

    def update_net(*args):
        net_label.configure(
            text=f"Net Weight: "
                 f"{max(safe_float(gross.get()) - safe_float(stone_wt.get()),0):.3f} g"
        )

    gross.bind("<KeyRelease>", update_net)
    stone_wt.bind("<KeyRelease>", update_net)

    button_row = ctk.CTkFrame(form, fg_color="transparent")
    button_row.pack(fill="x", padx=15, pady=(3,15))

    def clear_product():
        for e in (pname, huid, quantity, gross, stone_wt, making, stone_charge):
            e.delete(0, "end")
        purity.set("22K")
        net_label.configure(text="Net Weight: 0.000 g")

    def save_product():
        name = pname.get().strip()
        if not name:
            messagebox.showwarning("Required", "Product name is required.")
            return

        pcols = db_columns("products")
        if not pcols:
            show_error("Product Database Error", "The `products` table was not found.")
            return

        data = {
            "product_name": name,
            "name": name,
            "huid": huid.get().strip(),
            "purity": purity.get(),
            "gross_weight": safe_float(gross.get()),
            "stone_weight": safe_float(stone_wt.get()),
            "net_weight": max(
                safe_float(gross.get()) - safe_float(stone_wt.get()), 0
            ),
            "making_charge": safe_float(making.get()),
            "stone_charge": safe_float(stone_charge.get()),
            "quantity": max(safe_int(quantity.get(), 1), 0),
            "stock_quantity": max(safe_int(quantity.get(), 1), 0),
        }

        usable = {}
        for key in pcols:
            if key in data:
                usable[key] = data[key]

        # product name is the only truly required user field
        if not any(k in usable for k in ("product_name", "name")):
            show_error(
                "Product Database Error",
                "No product-name column was found.\n"
                "Existing columns: " + ", ".join(pcols)
            )
            return

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cols_sql = ", ".join(qcol(k) for k in usable)
            placeholders = ", ".join(["%s"] * len(usable))
            cur.execute(
                f"INSERT INTO products ({cols_sql}) VALUES ({placeholders})",
                tuple(usable.values())
            )
            conn.commit()
            messagebox.showinfo("Success", "Product saved successfully.")
            clear_product()
            load_product_table()
        except Exception as e:
            if conn:
                conn.rollback()
            show_error("Product Save Error", e)
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    button(
        button_row, "SAVE PRODUCT", save_product,
        width=150, fg=BURGUNDY, hover=BURGUNDY_3
    ).pack(side="right", padx=5)

    button(
        button_row, "CLEAR", clear_product,
        width=100, fg=CARD_SOFT, hover="#E8DDCB", text_color=TEXT
    ).pack(side="right", padx=5)

    # Product list
    list_box = card(outer, "Product List", "▤")
    list_box.pack(fill="both", expand=True, pady=7)

    list_frame = ctk.CTkFrame(list_box, fg_color="transparent")
    list_frame.pack(fill="both", expand=True, padx=12, pady=(0,12))

    p_tree_cols = (
        "ID", "Code", "Product", "HUID", "Purity",
        "Gross", "Net", "Making", "Stone", "Qty"
    )
    p_tree = ttk.Treeview(
        list_frame, columns=p_tree_cols,
        show="headings", height=12
    )
    pwidths = [55, 70, 150, 110, 65, 80, 80, 90, 80, 60]
    for c, w in zip(p_tree_cols, pwidths):
        p_tree.heading(c, text=c)
        p_tree.column(c, width=w, anchor="center")
    p_tree.pack(fill="both", expand=True)

    def load_product_table():
        for item in p_tree.get_children():
            p_tree.delete(item)

        pcols = db_columns("products")
        if not pcols:
            return

        idc = col("products", ["product_id", "id"])
        namec = col("products", ["product_name", "name"])
        huidc = col("products", ["huid", "HUID"])
        purityc = col("products", ["purity"])
        grossc = col("products", ["gross_weight"])
        netc = col("products", ["net_weight"])
        makingc = col("products", ["making_charge"])
        stonec = col("products", ["stone_charge"])
        qtyc = col("products", ["quantity", "stock_quantity", "qty"])

        if not namec:
            return

        selected_cols = [
            idc, namec, huidc, purityc, grossc,
            netc, makingc, stonec, qtyc
        ]

        expressions = [
            f"`{x}`" if x else "NULL"
            for x in selected_cols
        ]

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "SELECT " + ", ".join(expressions) +
                " FROM products ORDER BY " +
                (f"`{idc}` DESC" if idc else f"`{namec}`")
            )
            for r in cur.fetchall():
                p_id = r[0]
                p_name = r[1] or ""
                p_huid = r[2] or ""
                p_purity = r[3] or ""
                p_gross = r[4] or 0
                p_net = r[5] or 0
                p_making = r[6] or 0
                p_stone = r[7] or 0
                p_qty = r[8] or 0

                p_tree.insert(
                    "", "end",
                    values=(
                        p_id, p_id, p_name, p_huid, p_purity,
                        f"{safe_float(p_gross):.3f}",
                        f"{safe_float(p_net):.3f}",
                        money(p_making),
                        money(p_stone),
                        safe_int(p_qty)
                    )
                )
        except Exception:
            pass
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    load_product_table()


# ============================================================
# CUSTOMER MODULE
# ============================================================

def show_customers():
    active_nav(customers_page)
    show_page(customers_page)
    clear_frame(customers_page)

    page_title(
        customers_page,
        "Customers",
        "Customer master, mobile and address management"
    )

    outer = ctk.CTkScrollableFrame(
        customers_page, fg_color="transparent"
    )
    outer.pack(fill="both", expand=True, padx=20, pady=5)

    form = card(outer, "Customer Details", "●")
    form.pack(fill="x", pady=7)

    grid = ctk.CTkFrame(form, fg_color="transparent")
    grid.pack(fill="x", padx=15, pady=10)

    ctk.CTkLabel(
        grid, text="Customer Name", text_color=MUTED
    ).grid(row=0, column=0, padx=6, sticky="w")
    name = ctk.CTkEntry(grid, placeholder_text="Customer name", height=37)
    name.grid(row=1, column=0, padx=6, pady=(0,10), sticky="ew")

    ctk.CTkLabel(
        grid, text="Mobile", text_color=MUTED
    ).grid(row=0, column=1, padx=6, sticky="w")
    mobile = ctk.CTkEntry(grid, placeholder_text="Mobile number", height=37)
    mobile.grid(row=1, column=1, padx=6, pady=(0,10), sticky="ew")

    ctk.CTkLabel(
        grid, text="Address", text_color=MUTED
    ).grid(row=0, column=2, padx=6, sticky="w")
    address = ctk.CTkEntry(grid, placeholder_text="Address", height=37)
    address.grid(row=1, column=2, padx=6, pady=(0,10), sticky="ew")

    ctk.CTkLabel(
        grid, text="City / State (optional)", text_color=MUTED
    ).grid(row=0, column=3, padx=6, sticky="w")
    city = ctk.CTkEntry(grid, placeholder_text="City / State", height=37)
    city.grid(row=1, column=3, padx=6, pady=(0,10), sticky="ew")

    for i in range(4):
        grid.grid_columnconfigure(i, weight=1)

    actions = ctk.CTkFrame(form, fg_color="transparent")
    actions.pack(fill="x", padx=15, pady=(0,13))

    list_box = card(outer, "Customer List", "▤")
    list_box.pack(fill="both", expand=True, pady=7)

    tree = ttk.Treeview(
        list_box,
        columns=("ID", "Name", "Mobile", "Address"),
        show="headings"
    )
    for c, w in [
        ("ID", 70), ("Name", 220),
        ("Mobile", 180), ("Address", 420)
    ]:
        tree.heading(c, text=c)
        tree.column(c, width=w)
    tree.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def clear_form():
        for e in (name, mobile, address, city):
            e.delete(0, "end")

    def load():
        for i in tree.get_children():
            tree.delete(i)

        if not table_exists("customers"):
            return

        idc = col("customers", ["customer_id", "id"])
        namec = col(
            "customers",
            ["name", "customer_name", "customerName", "full_name"]
        )
        mobilec = col(
            "customers",
            ["mobile", "phone", "contact", "contact_no", "mobile_no"]
        )
        addressc = col(
            "customers",
            ["address", "customer_address"]
        )

        if not idc or not namec:
            messagebox.showerror(
                "Customers Database",
                "Customer ID/name columns were not found.\n\n"
                "Existing columns:\n" +
                ", ".join(db_columns("customers"))
            )
            return

        expressions = [
            f"`{idc}`",
            f"`{namec}`",
            f"`{mobilec}`" if mobilec else "NULL",
            f"`{addressc}`" if addressc else "NULL"
        ]

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "SELECT " + ", ".join(expressions) +
                f" FROM customers ORDER BY `{idc}` DESC"
            )
            for r in cur.fetchall():
                tree.insert(
                    "", "end",
                    values=(r[0], r[1] or "", r[2] or "", r[3] or "")
                )
        except Exception as e:
            show_error("Customers Error", e)
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    def save():
        if not name.get().strip():
            messagebox.showwarning(
                "Required", "Customer name is required."
            )
            return

        actual = db_columns("customers")
        if not actual:
            show_error(
                "Customers Database",
                "The `customers` table was not found."
            )
            return

        namec = col(
            "customers",
            ["name", "customer_name", "customerName", "full_name"]
        )
        mobilec = col(
            "customers",
            ["mobile", "phone", "contact", "contact_no", "mobile_no"]
        )
        addressc = col(
            "customers",
            ["address", "customer_address"]
        )
        cityc = col("customers", ["city", "state", "city_state"])

        if not namec:
            show_error(
                "Customers Database",
                "No customer-name column exists.\n\nExisting columns:\n" +
                ", ".join(actual)
            )
            return

        data = {namec: name.get().strip()}
        if mobilec:
            data[mobilec] = mobile.get().strip()
        if addressc:
            data[addressc] = address.get().strip()
        if cityc:
            data[cityc] = city.get().strip()

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cols_sql = ", ".join(qcol(k) for k in data)
            placeholders = ", ".join(["%s"] * len(data))
            cur.execute(
                f"INSERT INTO customers ({cols_sql}) VALUES ({placeholders})",
                tuple(data.values())
            )
            conn.commit()
            messagebox.showinfo("Success", "Customer saved successfully.")
            clear_form()
            load()
        except Exception as e:
            if conn:
                conn.rollback()
            show_error("Customer Save Error", e)
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    button(
        actions, "SAVE CUSTOMER", save,
        width=155, fg=BURGUNDY, hover=BURGUNDY_3
    ).pack(side="right", padx=5)

    button(
        actions, "CLEAR", clear_form,
        width=100, fg=CARD_SOFT, hover="#E8DDCB",
        text_color=TEXT
    ).pack(side="right", padx=5)

    load()


# ============================================================
# SUPPLIER MODULE
# ============================================================

def show_suppliers():
    active_nav(suppliers_page)
    show_page(suppliers_page)
    clear_frame(suppliers_page)

    page_title(
        suppliers_page,
        "Suppliers",
        "Supplier master, contact and GST information"
    )

    outer = ctk.CTkScrollableFrame(
        suppliers_page, fg_color="transparent"
    )
    outer.pack(fill="both", expand=True, padx=20, pady=5)

    form = card(outer, "Supplier Details", "◆")
    form.pack(fill="x", pady=7)

    grid = ctk.CTkFrame(form, fg_color="transparent")
    grid.pack(fill="x", padx=15, pady=10)

    def f(label, placeholder, row, c):
        ctk.CTkLabel(
            grid, text=label, text_color=MUTED
        ).grid(row=row*2, column=c, padx=6, pady=(3,2), sticky="w")
        e = ctk.CTkEntry(grid, placeholder_text=placeholder, height=36)
        e.grid(row=row*2+1, column=c, padx=6, pady=(0,8), sticky="ew")
        return e

    sname = f("Supplier Name", "Sharma & Co.", 0, 0)
    smobile = f("Mobile", "Supplier mobile", 0, 1)
    saddress = f("Address", "Supplier address", 0, 2)
    s_city = f("City / State", "Patna, Bihar", 0, 3)
    s_gstin = f("GSTIN (optional)", "GSTIN", 1, 0)

    for i in range(4):
        grid.grid_columnconfigure(i, weight=1)

    actions = ctk.CTkFrame(form, fg_color="transparent")
    actions.pack(fill="x", padx=15, pady=(0,13))

    list_box = card(outer, "Supplier List", "▤")
    list_box.pack(fill="both", expand=True, pady=7)

    tree = ttk.Treeview(
        list_box,
        columns=("ID", "Name", "Mobile", "Address"),
        show="headings"
    )
    for c, w in [
        ("ID", 70), ("Name", 220),
        ("Mobile", 180), ("Address", 420)
    ]:
        tree.heading(c, text=c)
        tree.column(c, width=w)
    tree.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def clear_form():
        for e in (sname, smobile, saddress, s_city, s_gstin):
            e.delete(0, "end")

    def load():
        for i in tree.get_children():
            tree.delete(i)

        if not table_exists("suppliers"):
            return

        idc = col("suppliers", ["supplier_id", "id"])
        namec = col(
            "suppliers",
            ["name", "supplier_name", "supplierName", "company_name"]
        )
        mobilec = col(
            "suppliers",
            ["mobile", "phone", "contact", "contact_no", "mobile_no"]
        )
        addressc = col(
            "suppliers",
            ["address", "supplier_address"]
        )

        if not idc or not namec:
            messagebox.showerror(
                "Suppliers Database",
                "Supplier ID/name columns were not found.\n\n"
                "Existing columns:\n" +
                ", ".join(db_columns("suppliers"))
            )
            return

        expressions = [
            f"`{idc}`",
            f"`{namec}`",
            f"`{mobilec}`" if mobilec else "NULL",
            f"`{addressc}`" if addressc else "NULL"
        ]

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "SELECT " + ", ".join(expressions) +
                f" FROM suppliers ORDER BY `{idc}` DESC"
            )
            for r in cur.fetchall():
                tree.insert(
                    "", "end",
                    values=(r[0], r[1] or "", r[2] or "", r[3] or "")
                )
        except Exception as e:
            show_error("Suppliers Error", e)
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    def save():
        if not sname.get().strip():
            messagebox.showwarning(
                "Required", "Supplier name is required."
            )
            return

        actual = db_columns("suppliers")
        if not actual:
            show_error(
                "Suppliers Database",
                "The `suppliers` table was not found."
            )
            return

        namec = col(
            "suppliers",
            ["name", "supplier_name", "supplierName", "company_name"]
        )
        mobilec = col(
            "suppliers",
            ["mobile", "phone", "contact", "contact_no", "mobile_no"]
        )
        addressc = col(
            "suppliers",
            ["address", "supplier_address"]
        )
        cityc = col("suppliers", ["city", "state", "city_state"])
        gstc = col("suppliers", ["gstin", "gst_no", "gst_number"])

        if not namec:
            show_error(
                "Suppliers Database",
                "No supplier-name column exists.\n\nExisting columns:\n" +
                ", ".join(actual)
            )
            return

        data = {namec: sname.get().strip()}
        if mobilec:
            data[mobilec] = smobile.get().strip()
        if addressc:
            data[addressc] = saddress.get().strip()
        if cityc:
            data[cityc] = s_city.get().strip()
        if gstc:
            data[gstc] = s_gstin.get().strip()

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cols_sql = ", ".join(qcol(k) for k in data)
            placeholders = ", ".join(["%s"] * len(data))
            cur.execute(
                f"INSERT INTO suppliers ({cols_sql}) VALUES ({placeholders})",
                tuple(data.values())
            )
            conn.commit()
            messagebox.showinfo("Success", "Supplier saved successfully.")
            clear_form()
            load()
        except Exception as e:
            if conn:
                conn.rollback()
            show_error("Supplier Save Error", e)
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    button(
        actions, "SAVE SUPPLIER", save,
        width=155, fg=BURGUNDY, hover=BURGUNDY_3
    ).pack(side="right", padx=5)

    button(
        actions, "CLEAR", clear_form,
        width=100, fg=CARD_SOFT, hover="#E8DDCB",
        text_color=TEXT
    ).pack(side="right", padx=5)

    load()


# ============================================================
# GOLD RATE
# ============================================================

def show_gold_rate():
    active_nav(gold_rate_page)
    show_page(gold_rate_page)
    clear_frame(gold_rate_page)

    page_title(
        gold_rate_page,
        "Gold Rate",
        "Daily market rate management • rates stored per 10 grams"
    )

    outer = ctk.CTkScrollableFrame(
        gold_rate_page, fg_color="transparent"
    )
    outer.pack(fill="both", expand=True, padx=20, pady=5)

    box = card(outer, "Today's Gold Rate", "◇")
    box.pack(fill="x", pady=7)

    grid = ctk.CTkFrame(box, fg_color="transparent")
    grid.pack(fill="x", padx=15, pady=15)

    rate24 = ctk.CTkEntry(
        grid, placeholder_text="24K Rate / 10g", height=42
    )
    rate22 = ctk.CTkEntry(
        grid, placeholder_text="22K Rate / 10g", height=42
    )
    rate18 = ctk.CTkEntry(
        grid, placeholder_text="18K Rate / 10g", height=42
    )

    for i, w in enumerate((rate24, rate22, rate18)):
        w.grid(row=0, column=i, padx=7, sticky="ew")
        grid.grid_columnconfigure(i, weight=1)

    status = ctk.CTkLabel(
        box, text="", text_color=MUTED
    )
    status.pack(anchor="w", padx=22, pady=(0,8))

    history_box = card(outer, "Rate History", "▤")
    history_box.pack(fill="both", expand=True, pady=7)

    tree = ttk.Treeview(
        history_box,
        columns=("ID", "Date", "24K", "22K", "18K"),
        show="headings",
        height=14
    )
    for c, w in [
        ("ID", 80), ("Date", 180),
        ("24K", 170), ("22K", 170), ("18K", 170)
    ]:
        tree.heading(c, text=c)
        tree.column(c, width=w)
    tree.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def load_history():
        for item in tree.get_children():
            tree.delete(item)

        columns = db_columns("gold_rates")
        if not columns:
            status.configure(
                text="gold_rates table not found.",
                text_color=RED
            )
            return

        idc = col("gold_rates", ["rate_id", "id"])
        datec = col("gold_rates", ["rate_date", "date", "created_at", "updated_at"])
        r24 = col("gold_rates", ["rate_24k", "rate24k", "rate_24K", "rate24"])
        r22 = col("gold_rates", ["rate_22k", "rate22k", "rate_22K", "rate22"])
        r18 = col("gold_rates", ["rate_18k", "rate18k", "rate_18K", "rate18"])

        if not (r24 and r22 and r18):
            status.configure(
                text="Gold rate columns not found. Existing columns: " +
                     ", ".join(columns),
                text_color=RED
            )
            return

        expressions = [
            f"`{idc}`" if idc else "NULL",
            f"`{datec}`" if datec else "NULL",
            f"`{r24}`", f"`{r22}`", f"`{r18}`"
        ]

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            query = "SELECT " + ", ".join(expressions) + " FROM gold_rates"
            if datec:
                query += f" ORDER BY `{datec}` DESC"
            elif idc:
                query += f" ORDER BY `{idc}` DESC"
            query += " LIMIT 100"
            cur.execute(query)

            for r in cur.fetchall():
                tree.insert(
                    "", "end",
                    values=(
                        r[0],
                        str(r[1]),
                        money(r[2]),
                        money(r[3]),
                        money(r[4])
                    )
                )

            status.configure(
                text="Gold rate history loaded successfully.",
                text_color=GREEN
            )
        except Exception as e:
            status.configure(
                text=friendly_db_error(e),
                text_color=RED
            )
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    def save_rates():
        r24v = safe_float(rate24.get())
        r22v = safe_float(rate22.get())
        r18v = safe_float(rate18.get())

        if min(r24v, r22v, r18v) <= 0:
            messagebox.showwarning(
                "Invalid Rate",
                "Enter valid 24K, 22K and 18K rates."
            )
            return

        columns = db_columns("gold_rates")
        if not columns:
            show_error(
                "Gold Rate Database",
                "The `gold_rates` table was not found."
            )
            return

        r24c = col("gold_rates", ["rate_24k", "rate24k", "rate_24K", "rate24"])
        r22c = col("gold_rates", ["rate_22k", "rate22k", "rate_22K", "rate22"])
        r18c = col("gold_rates", ["rate_18k", "rate18k", "rate_18K", "rate18"])
        datec = col("gold_rates", ["rate_date", "date", "created_at", "updated_at"])

        if not (r24c and r22c and r18c):
            show_error(
                "Gold Rate Database",
                "Required rate columns were not found.\n\nExisting columns:\n" +
                ", ".join(columns)
            )
            return

        data = {
            r24c: r24v,
            r22c: r22v,
            r18c: r18v
        }

        if datec:
            # DATE columns accept date strings; DATETIME columns accept
            # datetime values. MySQL converts compatible values.
            data[datec] = datetime.now()

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cols_sql = ", ".join(qcol(k) for k in data)
            placeholders = ", ".join(["%s"] * len(data))
            cur.execute(
                f"INSERT INTO gold_rates ({cols_sql}) VALUES ({placeholders})",
                tuple(data.values())
            )
            conn.commit()

            rate24.delete(0, "end")
            rate22.delete(0, "end")
            rate18.delete(0, "end")

            status.configure(
                text="Today's gold rates saved successfully.",
                text_color=GREEN
            )
            load_history()

        except Exception as e:
            if conn:
                conn.rollback()
            show_error("Gold Rate Save Error", e)
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    actions = ctk.CTkFrame(box, fg_color="transparent")
    actions.pack(fill="x", padx=15, pady=(0,15))

    button(
        actions, "SAVE TODAY'S RATES", save_rates,
        width=190, fg=BURGUNDY, hover=BURGUNDY_3
    ).pack(side="right", padx=5)

    button(
        actions, "REFRESH HISTORY", load_history,
        width=160, fg=CARD_SOFT, hover="#E8DDCB",
        text_color=TEXT
    ).pack(side="right", padx=5)

    load_history()


# ============================================================
# PAYMENTS
# ============================================================

def show_payments():
    active_nav(payments_page)
    show_page(payments_page)
    clear_frame(payments_page)

    page_title(
        payments_page,
        "Payments",
        "Payment and outstanding balance records"
    )

    box = card(payments_page, "Payment Records", "₹")
    box.pack(fill="both", expand=True, padx=25, pady=10)

    cols = (
        "ID", "Type", "Reference",
        "Amount", "Method", "Due", "Date"
    )
    tree = ttk.Treeview(
        box, columns=cols, show="headings"
    )
    for c, w in [
        ("ID", 70), ("Type", 100), ("Reference", 100),
        ("Amount", 150), ("Method", 130), ("Due", 150), ("Date", 180)
    ]:
        tree.heading(c, text=c)
        tree.column(c, width=w)
    tree.pack(fill="both", expand=True, padx=12, pady=12)

    if not table_exists("payments"):
        ctk.CTkLabel(
            box,
            text="payments table not found.",
            text_color=RED
        ).pack(pady=10)
        return

    pcols = db_columns("payments")
    fields = [
        col("payments", ["payment_id", "id"]),
        col("payments", ["payment_type", "type"]),
        col("payments", ["reference_id", "reference"]),
        col("payments", ["amount", "paid_amount"]),
        col("payments", ["payment_method", "method"]),
        col("payments", ["due_amount", "due"]),
        col("payments", ["payment_date", "date", "created_at"])
    ]

    expressions = [
        f"`{x}`" if x else "NULL"
        for x in fields
    ]

    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        order_col = fields[0] or fields[-1]
        query = "SELECT " + ", ".join(expressions) + " FROM payments"
        if order_col:
            query += f" ORDER BY `{order_col}` DESC"
        query += " LIMIT 200"
        cur.execute(query)

        for r in cur.fetchall():
            tree.insert(
                "", "end",
                values=(
                    r[0] or "",
                    r[1] or "",
                    r[2] or "",
                    money(r[3]),
                    r[4] or "",
                    money(r[5]),
                    str(r[6] or "")
                )
            )
    except Exception as e:
        show_error("Payments Error", e)
    finally:
        try:
            if cur:
                cur.close()
            if conn:
                conn.close()
        except Exception:
            pass


# ============================================================
# PURCHASE
# ============================================================

def show_purchase():
    active_nav(purchase_page)
    show_page(purchase_page)
    clear_frame(purchase_page)

    page_title(
        purchase_page,
        "Purchase",
        "Record jewellery purchases from suppliers"
    )

    outer = ctk.CTkScrollableFrame(
        purchase_page, fg_color="transparent"
    )
    outer.pack(fill="both", expand=True, padx=20, pady=5)

    box = card(outer, "Purchase Entry", "▣")
    box.pack(fill="x", pady=7)

    grid = ctk.CTkFrame(box, fg_color="transparent")
    grid.pack(fill="x", padx=15, pady=15)

    supplier_name = ctk.CTkEntry(
        grid, placeholder_text="Supplier Name", height=38
    )
    invoice = ctk.CTkEntry(
        grid, placeholder_text="Purchase Invoice No.", height=38
    )
    amount = ctk.CTkEntry(
        grid, placeholder_text="Purchase Amount", height=38
    )
    paid = ctk.CTkEntry(
        grid, placeholder_text="Paid Amount", height=38
    )

    for i, w in enumerate((supplier_name, invoice, amount, paid)):
        w.grid(row=0, column=i, padx=6, sticky="ew")
        grid.grid_columnconfigure(i, weight=1)

    due_label = ctk.CTkLabel(
        box,
        text="Due: ₹ 0.00",
        text_color=RED,
        font=ctk.CTkFont(weight="bold")
    )
    due_label.pack(anchor="w", padx=22, pady=5)

    def update_due(*args):
        due_label.configure(
            text=f"Due: {money(max(safe_float(amount.get()) - safe_float(paid.get()),0))}"
        )

    amount.bind("<KeyRelease>", update_due)
    paid.bind("<KeyRelease>", update_due)

    actions = ctk.CTkFrame(box, fg_color="transparent")
    actions.pack(fill="x", padx=15, pady=(5,15))

    def save_purchase():
        if not table_exists("purchases"):
            show_error(
                "Purchase Database",
                "The `purchases` table was not found."
            )
            return

        pcols = db_columns("purchases")
        supplier_id = None

        # Resolve supplier by name if possible.
        if table_exists("suppliers") and supplier_name.get().strip():
            sid = col("suppliers", ["supplier_id", "id"])
            snc = col(
                "suppliers",
                ["name", "supplier_name", "supplierName", "company_name"]
            )
            if sid and snc:
                conn2 = cur2 = None
                try:
                    conn2 = get_connection()
                    cur2 = conn2.cursor()
                    cur2.execute(
                        f"SELECT `{sid}` FROM suppliers "
                        f"WHERE `{snc}`=%s LIMIT 1",
                        (supplier_name.get().strip(),)
                    )
                    row = cur2.fetchone()
                    if row:
                        supplier_id = row[0]
                except Exception:
                    pass
                finally:
                    try:
                        if cur2:
                            cur2.close()
                        if conn2:
                            conn2.close()
                    except Exception:
                        pass

        total = safe_float(amount.get())
        paid_amount = safe_float(paid.get())
        due = max(total - paid_amount, 0)

        data = {
            "supplier_id": supplier_id,
            "invoice_no": invoice.get().strip(),
            "purchase_invoice": invoice.get().strip(),
            "total_amount": total,
            "subtotal": total,
            "grand_total": total,
            "paid_amount": paid_amount,
            "due_amount": due,
            "purchase_date": datetime.now(),
            "payment_method": "Cash"
        }

        usable = {k: v for k, v in data.items() if k in pcols}

        if not usable:
            show_error(
                "Purchase Database",
                "No matching purchase columns were found.\n\nExisting columns:\n" +
                ", ".join(pcols)
            )
            return

        conn = cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cols_sql = ", ".join(qcol(k) for k in usable)
            placeholders = ", ".join(["%s"] * len(usable))
            cur.execute(
                f"INSERT INTO purchases ({cols_sql}) VALUES ({placeholders})",
                tuple(usable.values())
            )
            purchase_id = cur.lastrowid

            if paid_amount > 0 and table_exists("payments"):
                pmt_cols = db_columns("payments")
                payment_data = {
                    "payment_type": "PURCHASE",
                    "reference_id": purchase_id,
                    "amount": paid_amount,
                    "payment_method": "Cash",
                    "due_amount": due,
                    "payment_date": datetime.now(),
                    "notes": f"Purchase invoice {invoice.get().strip()}"
                }
                payment_data = {
                    k: v for k, v in payment_data.items()
                    if k in pmt_cols
                }
                if payment_data:
                    csql = ", ".join(qcol(k) for k in payment_data)
                    ph = ", ".join(["%s"] * len(payment_data))
                    cur.execute(
                        f"INSERT INTO payments ({csql}) VALUES ({ph})",
                        tuple(payment_data.values())
                    )

            conn.commit()
            messagebox.showinfo(
                "Purchase Saved",
                f"Purchase saved successfully.\n"
                f"Amount: {money(total)}\nDue: {money(due)}"
            )
            show_purchase()

        except Exception as e:
            if conn:
                conn.rollback()
            show_error("Purchase Save Error", e)
        finally:
            try:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            except Exception:
                pass

    button(
        actions, "SAVE PURCHASE", save_purchase,
        width=170, fg=BURGUNDY, hover=BURGUNDY_3
    ).pack(side="right")


# ============================================================
# REPORTS
# ============================================================

def show_reports():
    active_nav(reports_page)
    show_page(reports_page)
    clear_frame(reports_page)

    page_title(
        reports_page,
        "Reports",
        "Simple business summary from your existing database"
    )

    outer = ctk.CTkScrollableFrame(
        reports_page, fg_color="transparent"
    )
    outer.pack(fill="both", expand=True, padx=20, pady=5)

    box = card(outer, "Business Summary", "▤")
    box.pack(fill="x", pady=7)

    sales_total = 0
    purchase_total = 0
    products_count = 0
    stock_qty = 0

    if table_exists("sales"):
        c = db_columns("sales")
        totalc = col("sales", ["grand_total", "total_amount", "total"])
        if totalc:
            sales_total = get_scalar(
                f"SELECT COALESCE(SUM(`{totalc}`),0) FROM sales"
            )

    if table_exists("purchases"):
        c = db_columns("purchases")
        totalc = col("purchases", ["grand_total", "total_amount", "total"])
        if totalc:
            purchase_total = get_scalar(
                f"SELECT COALESCE(SUM(`{totalc}`),0) FROM purchases"
            )

    if table_exists("products"):
        idc = col("products", ["product_id", "id"])
        qtyc = col("products", ["quantity", "stock_quantity", "qty"])
        products_count = get_scalar(
            "SELECT COUNT(*) FROM products"
        )
        if qtyc:
            stock_qty = get_scalar(
                f"SELECT COALESCE(SUM(`{qtyc}`),0) FROM products"
            )

    rows = [
        ("Total Sales", money(sales_total)),
        ("Total Purchase", money(purchase_total)),
        ("Total Products", str(safe_int(products_count))),
        ("Total Stock Quantity", str(safe_int(stock_qty))),
    ]

    for label, value in rows:
        r = ctk.CTkFrame(
            box,
            fg_color=CARD_SOFT,
            corner_radius=8
        )
        r.pack(fill="x", padx=18, pady=6)

        ctk.CTkLabel(
            r, text=label,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=MUTED
        ).pack(side="left", padx=15, pady=14)

        ctk.CTkLabel(
            r, text=value,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=BURGUNDY
        ).pack(side="right", padx=15)


# ============================================================
# SETTINGS / DATABASE DIAGNOSTICS
# ============================================================

def show_settings():
    active_nav(settings_page)
    show_page(settings_page)
    clear_frame(settings_page)

    page_title(
        settings_page,
        "Settings",
        "Shop details and database diagnostics"
    )

    outer = ctk.CTkScrollableFrame(
        settings_page, fg_color="transparent"
    )
    outer.pack(fill="both", expand=True, padx=20, pady=5)

    info = card(outer, "Application Settings", "⚙")
    info.pack(fill="x", pady=7)

    details = [
        ("Shop Name", SHOP_NAME),
        ("Address", SHOP_ADDRESS),
        ("Database", DB_NAME),
        ("MySQL User", DB_USER),
        ("MySQL Host", DB_HOST),
        ("Interface", "Warm Ivory / Burgundy / Gold"),
        ("Login", get_current_username() + " / password hidden"),
    ]

    for label, value in details:
        row = ctk.CTkFrame(info, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=6)

        ctk.CTkLabel(
            row, text=label, width=150,
            text_color=MUTED,
            anchor="w"
        ).pack(side="left")

        ctk.CTkLabel(
            row, text=value,
            text_color=TEXT,
            anchor="w"
        ).pack(side="left")

    # ---------------- ACCOUNT & SECURITY ----------------
    user_box = card(outer, "Account & Security", "🔐")
    user_box.pack(fill="x", pady=7)

    current_username, current_mobile = get_account_details()

    ctk.CTkLabel(
        user_box,
        text="Change username, password or registered mobile number. No OTP or external service is required.",
        text_color=MUTED
    ).pack(anchor="w", padx=20, pady=(12, 8))

    current_row = ctk.CTkFrame(user_box, fg_color="transparent")
    current_row.pack(fill="x", padx=20, pady=5)

    ctk.CTkLabel(current_row, text="Current Username", width=140, anchor="w", text_color=MUTED).pack(side="left")
    current_user_entry = ctk.CTkEntry(current_row, width=220, height=38)
    current_user_entry.insert(0, current_username)
    current_user_entry.configure(state="disabled")
    current_user_entry.pack(side="left", padx=(0, 20))

    ctk.CTkLabel(current_row, text="Registered Mobile", width=140, anchor="w", text_color=MUTED).pack(side="left")
    current_mobile_entry = ctk.CTkEntry(current_row, width=220, height=38)
    current_mobile_entry.insert(0, current_mobile)
    current_mobile_entry.configure(state="disabled")
    current_mobile_entry.pack(side="left")

    new_row = ctk.CTkFrame(user_box, fg_color="transparent")
    new_row.pack(fill="x", padx=20, pady=5)

    new_user_entry = ctk.CTkEntry(new_row, placeholder_text="New username", width=220, height=38)
    new_user_entry.insert(0, current_username)
    new_user_entry.pack(side="left", padx=(0, 10))

    new_mobile_entry = ctk.CTkEntry(new_row, placeholder_text="New mobile number (10 digits)", width=220, height=38)
    new_mobile_entry.insert(0, current_mobile)
    new_mobile_entry.pack(side="left", padx=10)

    new_pass_entry = ctk.CTkEntry(new_row, placeholder_text="New password", show="•", width=220, height=38)
    new_pass_entry.pack(side="left", padx=10)

    confirm_row = ctk.CTkFrame(user_box, fg_color="transparent")
    confirm_row.pack(fill="x", padx=20, pady=5)

    current_pass_entry = ctk.CTkEntry(confirm_row, placeholder_text="Current password", show="•", width=220, height=38)
    current_pass_entry.pack(side="left", padx=(0, 10))

    confirm_pass_entry = ctk.CTkEntry(confirm_row, placeholder_text="Confirm new password", show="•", width=220, height=38)
    confirm_pass_entry.pack(side="left", padx=10)

    user_status = ctk.CTkLabel(user_box, text="", text_color=RED)
    user_status.pack(anchor="w", padx=20, pady=3)

    def save_account_changes():
        current_password = current_pass_entry.get().strip()
        new_username = new_user_entry.get().strip()
        new_mobile = new_mobile_entry.get().strip()
        new_password = new_pass_entry.get().strip()
        confirm_password = confirm_pass_entry.get().strip()

        if not current_password:
            user_status.configure(text="Enter your current password.", text_color=RED)
            return
        if not new_username:
            user_status.configure(text="Enter a username.", text_color=RED)
            return
        if len(new_password) < 4:
            user_status.configure(text="New password must be at least 4 characters.", text_color=RED)
            return
        if new_password != confirm_password:
            user_status.configure(text="New password and confirmation do not match.", text_color=RED)
            return
        if new_mobile and (not new_mobile.isdigit() or len(new_mobile) != 10):
            user_status.configure(text="Mobile number must be exactly 10 digits.", text_color=RED)
            return

        ok, msg = change_login_credentials(
            current_password, new_username, new_password, new_mobile
        )
        if ok:
            user_status.configure(text=msg, text_color=GREEN)
            current_user_entry.configure(state="normal")
            current_user_entry.delete(0, "end")
            current_user_entry.insert(0, new_username)
            current_user_entry.configure(state="disabled")
            current_mobile_entry.configure(state="normal")
            current_mobile_entry.delete(0, "end")
            current_mobile_entry.insert(0, new_mobile)
            current_mobile_entry.configure(state="disabled")
            current_pass_entry.delete(0, "end")
            new_pass_entry.delete(0, "end")
            confirm_pass_entry.delete(0, "end")
        else:
            user_status.configure(text=msg, text_color=RED)

    button(
        user_box, "SAVE ACCOUNT CHANGES", save_account_changes,
        width=220, fg=BURGUNDY, hover=BURGUNDY_3
    ).pack(anchor="e", padx=20, pady=(5, 15))

    diag = card(outer, "Database Tables & Real Columns", "▤")
    diag.pack(fill="both", expand=True, pady=7)

    tree = ttk.Treeview(
        diag,
        columns=("Table", "Columns"),
        show="headings"
    )
    tree.heading("Table", text="Table")
    tree.heading("Columns", text="Actual Columns")
    tree.column("Table", width=180)
    tree.column("Columns", width=900)
    tree.pack(fill="both", expand=True, padx=12, pady=(0,12))

    tables = [
        "products", "customers", "suppliers",
        "sales", "sale_items", "purchases",
        "purchase_items", "payments", "gold_rates", "users"
    ]

    def load_diagnostics():
        for i in tree.get_children():
            tree.delete(i)

        for t in tables:
            cols = db_columns(t)
            tree.insert(
                "", "end",
                values=(
                    t,
                    ", ".join(cols) if cols else "NOT FOUND / CONNECTION ERROR"
                )
            )

    button(
        info, "REFRESH DATABASE CHECK", load_diagnostics,
        width=210, fg=BURGUNDY, hover=BURGUNDY_3
    ).pack(anchor="e", padx=20, pady=15)

    load_diagnostics()


# ============================================================
# START
# ============================================================

# Prepare database-backed login accounts. If MySQL is not configured yet,
# the application still opens and will show the normal database errors when used.
setup_users_table()

# Login is the first screen.
login_frame.pack(fill="both", expand=True)

app.mainloop()
