import tkinter as tk
from tkinter import ttk, messagebox, font
import mysql.connector
from datetime import datetime
import hashlib
import re

# ─── DB CONFIG ────────────────────────────────────────────────────────────────
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Tejas@1234nagu",   # <-- Change this
    "database": "complaint_db"
}

# ─── PRIORITY KEYWORDS ────────────────────────────────────────────────────────
PRIORITY_KEYWORDS = {
    "High": [
        "emergency", "urgent", "fire", "flood", "accident", "critical", "danger",
        "threat", "hack", "breach", "explosion", "injury", "death", "severe",
        "immediate", "failure", "crash", "outage", "blackout", "attack", "violence"
    ],
    "Medium": [
        "broken", "not working", "issue", "problem", "error", "fault", "delay",
        "damage", "complaint", "defect", "malfunction", "disruption", "slow",
        "missing", "incorrect", "wrong", "failed", "unable", "stuck"
    ],
    "Low": []   # Default if no High/Medium keywords found
}

# ─── HELPERS ─────────────────────────────────────────────────────────────────
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def analyze_priority(description):
    text = description.lower()
    for word in PRIORITY_KEYWORDS["High"]:
        if word in text:
            return "High"
    for word in PRIORITY_KEYWORDS["Medium"]:
        if word in text:
            return "Medium"
    return "Low"

# ─── DATABASE SETUP ───────────────────────────────────────────────────────────
def setup_database():
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        cur = conn.cursor()
        cur.execute("CREATE DATABASE IF NOT EXISTS complaint_db")
        cur.execute("USE complaint_db")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                email VARCHAR(100),
                role ENUM('user','admin') DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                title VARCHAR(200) NOT NULL,
                description TEXT NOT NULL,
                category VARCHAR(100),
                priority ENUM('High','Medium','Low') DEFAULT 'Low',
                status ENUM('Pending','In Progress','Resolved') DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        # Default admin
        cur.execute("SELECT id FROM users WHERE username='admin'")
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO users (username,password,email,role) VALUES (%s,%s,%s,%s)",
                ("admin", hash_password("admin123"), "admin@org.com", "admin")
            )
        conn.commit()
        cur.close()
        conn.close()
        return True
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", f"Could not connect to MySQL:\n{e}\n\nPlease update DB_CONFIG in app.py")
        return False

# ═══════════════════════════════════════════════════════════════════════════════
# STYLES
# ═══════════════════════════════════════════════════════════════════════════════
COLORS = {
    "bg":        "#180f2a",
    "surface":   "#1e293b",
    "card":      "#334155",
    "accent":    "#6366f1",
    "accent2":   "#818cf8",
    "high":      "#ef4444",
    "medium":    "#f59e0b",
    "low":       "#22c55e",
    "pending":   "#f59e0b",
    "progress":  "#6366f1",
    "resolved":  "#22c55e",
    "text":      "#f1f5f9",
    "muted":     "#94a3b8",
    "border":    "#475569",
    "white":     "#ffffff",
}

def priority_color(p):
    return COLORS.get(p.lower(), COLORS["muted"])

def status_color(s):
    m = {"Pending": COLORS["pending"], "In Progress": COLORS["progress"], "Resolved": COLORS["resolved"]}
    return m.get(s, COLORS["muted"])

# ═══════════════════════════════════════════════════════════════════════════════
# BASE WINDOW HELPER
# ═══════════════════════════════════════════════════════════════════════════════
def style_entry(e):
    e.configure(bg=COLORS["card"], fg=COLORS["text"], insertbackground=COLORS["text"],
                relief="flat", bd=0, highlightthickness=1,
                highlightbackground=COLORS["border"], highlightcolor=COLORS["accent"])

def style_button(b, bg=None, fg=None):
    bg = bg or COLORS["accent"]
    fg = fg or COLORS["white"]
    b.configure(bg=bg, fg=fg, activebackground=COLORS["accent2"],
                activeforeground=COLORS["white"], relief="flat", bd=0,
                cursor="hand2", font=("Segoe UI", 10, "bold"))

# ═══════════════════════════════════════════════════════════════════════════════
# LOGIN WINDOW
# ═══════════════════════════════════════════════════════════════════════════════
class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Complaint Priority Analyzer")
        self.root.geometry("440x560")
        self.root.configure(bg=COLORS["bg"])
        self.root.resizable(False, False)
        self.center_window(440, 560)
        self.build()

    def center_window(self, w, h):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def build(self):
        # Logo area
        tk.Frame(self.root, bg=COLORS["bg"], height=40).pack()
        logo_frame = tk.Frame(self.root, bg=COLORS["accent"], width=64, height=64)
        logo_frame.pack()
        logo_frame.pack_propagate(False)
        tk.Label(logo_frame, text="⚑", font=("Segoe UI", 28), bg=COLORS["accent"],
                 fg=COLORS["white"]).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(self.root, text="Complaint Analyzer", font=("Segoe UI", 20, "bold"),
                 bg=COLORS["bg"], fg=COLORS["text"]).pack(pady=(16, 4))
        tk.Label(self.root, text="Sign in to your account", font=("Segoe UI", 10),
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack()

        # Card
        card = tk.Frame(self.root, bg=COLORS["surface"], bd=0)
        card.pack(padx=40, pady=24, fill="x")
        inner = tk.Frame(card, bg=COLORS["surface"])
        inner.pack(padx=30, pady=30, fill="x")

        self._field(inner, "Username", "username_var")
        tk.Frame(inner, bg=COLORS["surface"], height=12).pack()
        self._field(inner, "Password", "password_var", show="●")

        # Remember / forgot row
        row = tk.Frame(inner, bg=COLORS["surface"])
        row.pack(fill="x", pady=(10,0))
        self.remember_var = tk.BooleanVar()
        cb = tk.Checkbutton(row, text="Remember me", variable=self.remember_var,
                            bg=COLORS["surface"], fg=COLORS["muted"], selectcolor=COLORS["card"],
                            activebackground=COLORS["surface"], font=("Segoe UI", 9))
        cb.pack(side="left")

        # Login btn
        tk.Frame(inner, bg=COLORS["surface"], height=20).pack()
        btn = tk.Button(inner, text="Sign In", font=("Segoe UI", 11, "bold"),
                        command=self.login, height=2)
        style_button(btn)
        btn.pack(fill="x")

        # Register link
        tk.Frame(inner, bg=COLORS["surface"], height=10).pack()
        link_row = tk.Frame(inner, bg=COLORS["surface"])
        link_row.pack()
        tk.Label(link_row, text="Don't have an account? ", font=("Segoe UI", 9),
                 bg=COLORS["surface"], fg=COLORS["muted"]).pack(side="left")
        reg_btn = tk.Label(link_row, text="Register", font=("Segoe UI", 9, "underline"),
                           bg=COLORS["surface"], fg=COLORS["accent"], cursor="hand2")
        reg_btn.pack(side="left")
        reg_btn.bind("<Button-1>", lambda e: self.open_register())

        # Demo hint
        tk.Label(self.root, text="Demo: admin / admin123", font=("Segoe UI", 8),
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack()

    def _field(self, parent, label, varname, show=None):
        tk.Label(parent, text=label, font=("Segoe UI", 9, "bold"),
                 bg=COLORS["surface"], fg=COLORS["muted"]).pack(anchor="w")
        var = tk.StringVar()
        setattr(self, varname, var)
        kwargs = dict(textvariable=var, font=("Segoe UI", 11))
        if show:
            kwargs["show"] = show
        e = tk.Entry(parent, **kwargs)
        style_entry(e)
        e.pack(fill="x", ipady=8, pady=(4, 0))

    def login(self):
        uname = self.username_var.get().strip()
        pwd = self.password_var.get().strip()
        if not uname or not pwd:
            messagebox.showwarning("Input Error", "Please enter username and password.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                        (uname, hash_password(pwd)))
            user = cur.fetchone()
            cur.close(); conn.close()
            if user:
                self.root.destroy()
                new_root = tk.Tk()
                if user["role"] == "admin":
                    AdminDashboard(new_root, user)
                else:
                    UserDashboard(new_root, user)
                new_root.mainloop()
            else:
                messagebox.showerror("Login Failed", "Invalid username or password.")
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e))

    def open_register(self):
        RegisterWindow(self.root)


# ═══════════════════════════════════════════════════════════════════════════════
# REGISTER WINDOW
# ═══════════════════════════════════════════════════════════════════════════════
class RegisterWindow:
    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title("Register")
        self.win.geometry("400x480")
        self.win.configure(bg=COLORS["bg"])
        self.win.resizable(False, False)
        self.win.grab_set()
        self.build()

    def build(self):
        tk.Frame(self.win, bg=COLORS["bg"], height=20).pack()
        tk.Label(self.win, text="Create Account", font=("Segoe UI", 18, "bold"),
                 bg=COLORS["bg"], fg=COLORS["text"]).pack()
        tk.Label(self.win, text="Join the complaint management system",
                 font=("Segoe UI", 9), bg=COLORS["bg"], fg=COLORS["muted"]).pack(pady=(4,0))

        card = tk.Frame(self.win, bg=COLORS["surface"])
        card.pack(padx=30, pady=20, fill="x")
        inner = tk.Frame(card, bg=COLORS["surface"])
        inner.pack(padx=24, pady=24, fill="x")

        fields = [("Full Name / Username", "uname", None),
                  ("Email Address", "email", None),
                  ("Password", "pwd", "●"),
                  ("Confirm Password", "cpwd", "●")]
        self.vars = {}
        for label, key, show in fields:
            tk.Label(inner, text=label, font=("Segoe UI", 9, "bold"),
                     bg=COLORS["surface"], fg=COLORS["muted"]).pack(anchor="w")
            v = tk.StringVar()
            self.vars[key] = v
            kw = dict(textvariable=v, font=("Segoe UI", 10))
            if show: kw["show"] = show
            e = tk.Entry(inner, **kw)
            style_entry(e)
            e.pack(fill="x", ipady=7, pady=(3, 10))

        btn = tk.Button(inner, text="Create Account", font=("Segoe UI", 11, "bold"),
                        command=self.register, height=2)
        style_button(btn)
        btn.pack(fill="x")

    def register(self):
        uname = self.vars["uname"].get().strip()
        email = self.vars["email"].get().strip()
        pwd = self.vars["pwd"].get()
        cpwd = self.vars["cpwd"].get()

        if not all([uname, email, pwd, cpwd]):
            messagebox.showwarning("Input Error", "All fields are required.", parent=self.win)
            return
        if pwd != cpwd:
            messagebox.showerror("Error", "Passwords do not match.", parent=self.win)
            return
        if len(pwd) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters.", parent=self.win)
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO users (username,password,email) VALUES (%s,%s,%s)",
                        (uname, hash_password(pwd), email))
            conn.commit()
            cur.close(); conn.close()
            messagebox.showinfo("Success", "Account created! You can now log in.", parent=self.win)
            self.win.destroy()
        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "Username already exists.", parent=self.win)
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e), parent=self.win)


# ═══════════════════════════════════════════════════════════════════════════════
# BASE DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
class BaseDashboard:
    def __init__(self, root, user, title, geometry="1100x680"):
        self.root = root
        self.user = user
        self.root.title(f"{title} — {user['username']}")
        self.root.geometry(geometry)
        self.root.configure(bg=COLORS["bg"])
        self.root.resizable(True, True)
        self.center_window()
        self.current_frame = None
        self.build_layout()

    def center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_width() or 1100
        h = self.root.winfo_height() or 680
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"+{x}+{y}")

    def build_layout(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=COLORS["surface"], width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo
        logo = tk.Frame(self.sidebar, bg=COLORS["accent"], height=60)
        logo.pack(fill="x")
        logo.pack_propagate(False)
        tk.Label(logo, text="⚑  Complaint Analyzer", font=("Segoe UI", 11, "bold"),
                 bg=COLORS["accent"], fg=COLORS["white"]).place(relx=0.5, rely=0.5, anchor="center")

        # User info
        info = tk.Frame(self.sidebar, bg=COLORS["card"], pady=12)
        info.pack(fill="x", padx=12, pady=12)
        tk.Label(info, text="👤  " + self.user["username"], font=("Segoe UI", 10, "bold"),
                 bg=COLORS["card"], fg=COLORS["text"]).pack()
        role_color = COLORS["accent"] if self.user["role"] == "admin" else COLORS["low"]
        tk.Label(info, text=self.user["role"].upper(), font=("Segoe UI", 8),
                 bg=COLORS["card"], fg=role_color).pack()

        # Nav buttons container
        self.nav_frame = tk.Frame(self.sidebar, bg=COLORS["surface"])
        self.nav_frame.pack(fill="both", expand=True, pady=8)

        # Logout
        logout_btn = tk.Button(self.sidebar, text="⏻  Logout", font=("Segoe UI", 10),
                               command=self.logout, relief="flat", bd=0,
                               bg=COLORS["surface"], fg=COLORS["muted"],
                               activebackground=COLORS["card"], activeforeground=COLORS["high"],
                               cursor="hand2")
        logout_btn.pack(fill="x", padx=12, pady=12, ipady=8)

        # Main content
        self.content = tk.Frame(self.root, bg=COLORS["bg"])
        self.content.pack(side="right", fill="both", expand=True)

    def add_nav_btn(self, icon, text, command):
        f = tk.Frame(self.nav_frame, bg=COLORS["surface"])
        f.pack(fill="x", padx=10, pady=2)
        btn = tk.Button(f, text=f"  {icon}  {text}", font=("Segoe UI", 10),
                        command=command, relief="flat", bd=0,
                        bg=COLORS["surface"], fg=COLORS["text"],
                        activebackground=COLORS["accent"], activeforeground=COLORS["white"],
                        cursor="hand2", anchor="w")
        btn.pack(fill="x", ipady=9)
        return btn

    def show_frame(self, frame_class, *args):
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = frame_class(self.content, self, *args)
        self.current_frame.pack(fill="both", expand=True)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            new_root = tk.Tk()
            LoginWindow(new_root)
            new_root.mainloop()


# ═══════════════════════════════════════════════════════════════════════════════
# USER DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
class UserDashboard(BaseDashboard):
    def __init__(self, root, user):
        super().__init__(root, user, "User Dashboard")
        self.add_nav_btn("🏠", "Dashboard", lambda: self.show_frame(UserHomeFrame))
        self.add_nav_btn("📝", "Submit Complaint", lambda: self.show_frame(SubmitComplaintFrame))
        self.add_nav_btn("📋", "My Complaints", lambda: self.show_frame(MyComplaintsFrame))
        self.show_frame(UserHomeFrame)


# ═══════════════════════════════════════════════════════════════════════════════
# ADMIN DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
class AdminDashboard(BaseDashboard):
    def __init__(self, root, user):
        super().__init__(root, user, "Admin Dashboard")
        self.add_nav_btn("🏠", "Dashboard", lambda: self.show_frame(AdminHomeFrame))
        self.add_nav_btn("📋", "All Complaints", lambda: self.show_frame(AllComplaintsFrame))
        self.add_nav_btn("📊", "Reports", lambda: self.show_frame(ReportsFrame))
        self.add_nav_btn("👥", "Users", lambda: self.show_frame(UsersFrame))
        self.show_frame(AdminHomeFrame)


# ═══════════════════════════════════════════════════════════════════════════════
# REUSABLE COMPONENTS
# ═══════════════════════════════════════════════════════════════════════════════
def page_header(parent, title, subtitle=""):
    h = tk.Frame(parent, bg=COLORS["bg"])
    h.pack(fill="x", padx=30, pady=(24, 0))
    tk.Label(h, text=title, font=("Segoe UI", 20, "bold"),
             bg=COLORS["bg"], fg=COLORS["text"]).pack(anchor="w")
    if subtitle:
        tk.Label(h, text=subtitle, font=("Segoe UI", 10),
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack(anchor="w", pady=(2,0))
    tk.Frame(parent, bg=COLORS["border"], height=1).pack(fill="x", padx=30, pady=12)

def stat_card(parent, icon, label, value, color):
    card = tk.Frame(parent, bg=COLORS["surface"], width=160, height=100)
    card.pack(side="left", padx=8)
    card.pack_propagate(False)
    tk.Label(card, text=icon, font=("Segoe UI", 22),
             bg=COLORS["surface"], fg=color).place(x=14, y=12)
    tk.Label(card, text=str(value), font=("Segoe UI", 22, "bold"),
             bg=COLORS["surface"], fg=color).place(x=14, y=44)
    tk.Label(card, text=label, font=("Segoe UI", 9),
             bg=COLORS["surface"], fg=COLORS["muted"]).place(x=14, y=76)
    # Color strip
    tk.Frame(card, bg=color, width=4, height=100).place(x=0, y=0)

def badge(parent, text, color):
    b = tk.Label(parent, text=f"  {text}  ", font=("Segoe UI", 8, "bold"),
                 bg=color, fg=COLORS["white"], padx=4, pady=2)
    return b

def build_treeview(parent, columns, col_widths=None):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Custom.Treeview",
                    background=COLORS["surface"],
                    foreground=COLORS["text"],
                    fieldbackground=COLORS["surface"],
                    rowheight=32,
                    font=("Segoe UI", 9))
    style.configure("Custom.Treeview.Heading",
                    background=COLORS["card"],
                    foreground=COLORS["text"],
                    font=("Segoe UI", 9, "bold"),
                    relief="flat")
    style.map("Custom.Treeview",
              background=[("selected", COLORS["accent"])],
              foreground=[("selected", COLORS["white"])])

    frame = tk.Frame(parent, bg=COLORS["bg"])
    tree = ttk.Treeview(frame, columns=columns, show="headings", style="Custom.Treeview")
    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")

    for i, col in enumerate(columns):
        w = (col_widths[i] if col_widths else 120)
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="center")

    return frame, tree


# ═══════════════════════════════════════════════════════════════════════════════
# USER HOME FRAME
# ═══════════════════════════════════════════════════════════════════════════════
class UserHomeFrame(tk.Frame):
    def __init__(self, parent, dash):
        super().__init__(parent, bg=COLORS["bg"])
        self.dash = dash
        self.build()

    def build(self):
        page_header(self, f"Welcome, {self.dash.user['username']} 👋",
                    "Here's your complaint activity overview")
        try:
            conn = get_connection()
            cur = conn.cursor()
            uid = self.dash.user["id"]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE user_id=%s", (uid,))
            total = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE user_id=%s AND priority='High'", (uid,))
            high = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE user_id=%s AND status='Resolved'", (uid,))
            resolved = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE user_id=%s AND status='Pending'", (uid,))
            pending = cur.fetchone()[0]
            cur.close(); conn.close()
        except:
            total = high = resolved = pending = 0

        row = tk.Frame(self, bg=COLORS["bg"])
        row.pack(padx=30, pady=8, fill="x")
        stat_card(row, "📋", "Total Complaints", total, COLORS["accent"])
        stat_card(row, "🔴", "High Priority", high, COLORS["high"])
        stat_card(row, "✅", "Resolved", resolved, COLORS["low"])
        stat_card(row, "⏳", "Pending", pending, COLORS["pending"])

        # Quick submit
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x", padx=30, pady=16)
        quick = tk.Frame(self, bg=COLORS["surface"])
        quick.pack(padx=30, fill="x")
        qinner = tk.Frame(quick, bg=COLORS["surface"])
        qinner.pack(padx=24, pady=20, fill="x")
        tk.Label(qinner, text="Quick Submit", font=("Segoe UI", 13, "bold"),
                 bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")
        tk.Label(qinner, text="Briefly describe your complaint to get a priority estimate",
                 font=("Segoe UI", 9), bg=COLORS["surface"], fg=COLORS["muted"]).pack(anchor="w", pady=(2,10))
        self.quick_var = tk.StringVar()
        e = tk.Entry(qinner, textvariable=self.quick_var, font=("Segoe UI", 11))
        style_entry(e)
        e.pack(fill="x", ipady=8)
        e.bind("<KeyRelease>", self.live_priority)
        self.prio_label = tk.Label(qinner, text="", font=("Segoe UI", 10, "bold"),
                                   bg=COLORS["surface"], fg=COLORS["muted"])
        self.prio_label.pack(anchor="w", pady=(6,0))

        btn = tk.Button(qinner, text="Go to Submit Complaint →", font=("Segoe UI", 10, "bold"),
                        command=lambda: self.dash.show_frame(SubmitComplaintFrame))
        style_button(btn)
        btn.pack(anchor="w", pady=(12,0), ipadx=12, ipady=6)

    def live_priority(self, _=None):
        text = self.quick_var.get()
        if text:
            p = analyze_priority(text)
            color = priority_color(p)
            self.prio_label.configure(text=f"Predicted Priority: {p}", fg=color)
        else:
            self.prio_label.configure(text="")


# ═══════════════════════════════════════════════════════════════════════════════
# SUBMIT COMPLAINT FRAME
# ═══════════════════════════════════════════════════════════════════════════════
class SubmitComplaintFrame(tk.Frame):
    def __init__(self, parent, dash):
        super().__init__(parent, bg=COLORS["bg"])
        self.dash = dash
        self.build()

    def build(self):
        page_header(self, "Submit Complaint", "Fill in the details below")

        # Form card
        outer = tk.Frame(self, bg=COLORS["bg"])
        outer.pack(padx=30, fill="both", expand=True)

        left = tk.Frame(outer, bg=COLORS["surface"])
        left.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(left, bg=COLORS["surface"])
        inner.pack(padx=30, pady=24, fill="both", expand=True)

        # Title
        tk.Label(inner, text="Complaint Title *", font=("Segoe UI", 9, "bold"),
                 bg=COLORS["surface"], fg=COLORS["muted"]).pack(anchor="w")
        self.title_var = tk.StringVar()
        e = tk.Entry(inner, textvariable=self.title_var, font=("Segoe UI", 11))
        style_entry(e)
        e.pack(fill="x", ipady=8, pady=(4,14))

        # Category
        tk.Label(inner, text="Category *", font=("Segoe UI", 9, "bold"),
                 bg=COLORS["surface"], fg=COLORS["muted"]).pack(anchor="w")
        self.cat_var = tk.StringVar(value="General")
        cats = ["General", "Technical", "Security", "Infrastructure", "HR", "Other"]
        cb = ttk.Combobox(inner, textvariable=self.cat_var, values=cats,
                          font=("Segoe UI", 11), state="readonly")
        cb.pack(fill="x", ipady=6, pady=(4,14))

        # Description
        tk.Label(inner, text="Description *", font=("Segoe UI", 9, "bold"),
                 bg=COLORS["surface"], fg=COLORS["muted"]).pack(anchor="w")
        self.desc_text = tk.Text(inner, font=("Segoe UI", 10), height=7,
                                 bg=COLORS["card"], fg=COLORS["text"],
                                 insertbackground=COLORS["text"],
                                 relief="flat", bd=0,
                                 highlightthickness=1,
                                 highlightbackground=COLORS["border"],
                                 highlightcolor=COLORS["accent"])
        self.desc_text.pack(fill="x", pady=(4,8))
        self.desc_text.bind("<KeyRelease>", self.update_preview)

        # Preview
        prev_row = tk.Frame(inner, bg=COLORS["surface"])
        prev_row.pack(fill="x", pady=(4,14))
        tk.Label(prev_row, text="Auto-detected priority: ", font=("Segoe UI", 10),
                 bg=COLORS["surface"], fg=COLORS["muted"]).pack(side="left")
        self.prio_var = tk.StringVar(value="—")
        self.prio_disp = tk.Label(prev_row, textvariable=self.prio_var,
                                  font=("Segoe UI", 10, "bold"),
                                  bg=COLORS["surface"], fg=COLORS["muted"])
        self.prio_disp.pack(side="left")

        # Buttons
        btn_row = tk.Frame(inner, bg=COLORS["surface"])
        btn_row.pack(fill="x")
        sub_btn = tk.Button(btn_row, text="  Submit Complaint  ", font=("Segoe UI", 11, "bold"),
                            command=self.submit)
        style_button(sub_btn)
        sub_btn.pack(side="left", ipadx=8, ipady=8)
        clr_btn = tk.Button(btn_row, text="  Clear  ", font=("Segoe UI", 10),
                            command=self.clear)
        style_button(clr_btn, bg=COLORS["card"], fg=COLORS["muted"])
        clr_btn.pack(side="left", padx=10, ipadx=8, ipady=8)

    def update_preview(self, _=None):
        desc = self.desc_text.get("1.0", "end-1c")
        if desc.strip():
            p = analyze_priority(desc)
            self.prio_var.set(p)
            self.prio_disp.configure(fg=priority_color(p))
        else:
            self.prio_var.set("—")
            self.prio_disp.configure(fg=COLORS["muted"])

    def clear(self):
        self.title_var.set("")
        self.cat_var.set("General")
        self.desc_text.delete("1.0", "end")
        self.prio_var.set("—")
        self.prio_disp.configure(fg=COLORS["muted"])

    def submit(self):
        title = self.title_var.get().strip()
        category = self.cat_var.get()
        desc = self.desc_text.get("1.0", "end-1c").strip()

        if not title or not desc:
            messagebox.showwarning("Input Error", "Title and Description are required.")
            return

        priority = analyze_priority(desc)
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO complaints (user_id, title, description, category, priority)
                VALUES (%s, %s, %s, %s, %s)
            """, (self.dash.user["id"], title, desc, category, priority))
            conn.commit()
            cur.close(); conn.close()
            messagebox.showinfo("Success",
                f"Complaint submitted!\nPriority assigned: {priority}")
            self.clear()
            self.dash.show_frame(MyComplaintsFrame)
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# MY COMPLAINTS FRAME
# ═══════════════════════════════════════════════════════════════════════════════
class MyComplaintsFrame(tk.Frame):
    def __init__(self, parent, dash):
        super().__init__(parent, bg=COLORS["bg"])
        self.dash = dash
        self.build()

    def build(self):
        page_header(self, "My Complaints", "Track the status of your submitted complaints")

        # Filter row
        frow = tk.Frame(self, bg=COLORS["bg"])
        frow.pack(padx=30, pady=(0, 10), fill="x")
        tk.Label(frow, text="Filter by status:", font=("Segoe UI", 9),
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        for val in ["All", "Pending", "In Progress", "Resolved"]:
            tk.Radiobutton(frow, text=val, variable=self.filter_var, value=val,
                           command=self.load_data, bg=COLORS["bg"], fg=COLORS["text"],
                           selectcolor=COLORS["surface"], activebackground=COLORS["bg"],
                           font=("Segoe UI", 9)).pack(side="left", padx=8)

        cols = ["ID", "Title", "Category", "Priority", "Status", "Date"]
        widths = [50, 280, 110, 90, 110, 130]
        tf, self.tree = build_treeview(self, cols, widths)
        tf.pack(padx=30, fill="both", expand=True, pady=(0,16))
        self.load_data()

    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            conn = get_connection()
            cur = conn.cursor()
            uid = self.dash.user["id"]
            f = self.filter_var.get()
            if f == "All":
                cur.execute("""SELECT id, title, category, priority, status,
                               DATE_FORMAT(created_at,'%Y-%m-%d %H:%i')
                               FROM complaints WHERE user_id=%s ORDER BY created_at DESC""", (uid,))
            else:
                cur.execute("""SELECT id, title, category, priority, status,
                               DATE_FORMAT(created_at,'%Y-%m-%d %H:%i')
                               FROM complaints WHERE user_id=%s AND status=%s
                               ORDER BY created_at DESC""", (uid, f))
            rows = cur.fetchall()
            cur.close(); conn.close()
            for r in rows:
                self.tree.insert("", "end", values=r,
                                 tags=(r[3].lower(), r[4].lower().replace(" ", "_")))
            # Tag colors
            self.tree.tag_configure("high", foreground=COLORS["high"])
            self.tree.tag_configure("medium", foreground=COLORS["medium"])
            self.tree.tag_configure("low", foreground=COLORS["low"])
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# ADMIN HOME
# ═══════════════════════════════════════════════════════════════════════════════
class AdminHomeFrame(tk.Frame):
    def __init__(self, parent, dash):
        super().__init__(parent, bg=COLORS["bg"])
        self.dash = dash
        self.build()

    def build(self):
        page_header(self, "Admin Dashboard", "System-wide complaint overview")
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM complaints"); total = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE priority='High'"); high = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE priority='Medium'"); med = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE priority='Low'"); low = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE status='Pending'"); pend = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE status='In Progress'"); prog = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'"); res = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM users WHERE role='user'"); users = cur.fetchone()[0]
            cur.close(); conn.close()
        except:
            total = high = med = low = pend = prog = res = users = 0

        row1 = tk.Frame(self, bg=COLORS["bg"])
        row1.pack(padx=30, pady=4, fill="x")
        stat_card(row1, "📋", "Total", total, COLORS["accent"])
        stat_card(row1, "🔴", "High", high, COLORS["high"])
        stat_card(row1, "🟡", "Medium", med, COLORS["medium"])
        stat_card(row1, "🟢", "Low", low, COLORS["low"])

        row2 = tk.Frame(self, bg=COLORS["bg"])
        row2.pack(padx=30, pady=10, fill="x")
        stat_card(row2, "⏳", "Pending", pend, COLORS["pending"])
        stat_card(row2, "🔵", "In Progress", prog, COLORS["progress"])
        stat_card(row2, "✅", "Resolved", res, COLORS["low"])
        stat_card(row2, "👥", "Users", users, COLORS["accent2"])

        # Recent high priority
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x", padx=30, pady=12)
        tk.Label(self, text="🔴  Recent High Priority Complaints",
                 font=("Segoe UI", 12, "bold"), bg=COLORS["bg"], fg=COLORS["high"]).pack(anchor="w", padx=30)

        cols = ["ID", "Title", "Category", "User", "Status", "Date"]
        widths = [50, 260, 110, 100, 110, 130]
        tf, tree = build_treeview(self, cols, widths)
        tf.pack(padx=30, pady=(8,0), fill="both", expand=True)

        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""SELECT c.id, c.title, c.category, u.username, c.status,
                           DATE_FORMAT(c.created_at,'%Y-%m-%d %H:%i')
                           FROM complaints c JOIN users u ON c.user_id=u.id
                           WHERE c.priority='High' ORDER BY c.created_at DESC LIMIT 10""")
            for r in cur.fetchall():
                tree.insert("", "end", values=r)
            cur.close(); conn.close()
        except:
            pass


# ═══════════════════════════════════════════════════════════════════════════════
# ALL COMPLAINTS (ADMIN)
# ═══════════════════════════════════════════════════════════════════════════════
class AllComplaintsFrame(tk.Frame):
    def __init__(self, parent, dash):
        super().__init__(parent, bg=COLORS["bg"])
        self.dash = dash
        self.selected_id = None
        self.build()

    def build(self):
        page_header(self, "All Complaints", "Manage and update complaint statuses")

        # Filters
        frow = tk.Frame(self, bg=COLORS["bg"])
        frow.pack(padx=30, pady=(0, 8), fill="x")

        tk.Label(frow, text="Priority:", font=("Segoe UI", 9),
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack(side="left")
        self.prio_filter = tk.StringVar(value="All")
        for v in ["All", "High", "Medium", "Low"]:
            tk.Radiobutton(frow, text=v, variable=self.prio_filter, value=v,
                           command=self.load_data, bg=COLORS["bg"], fg=COLORS["text"],
                           selectcolor=COLORS["surface"], activebackground=COLORS["bg"],
                           font=("Segoe UI", 9)).pack(side="left", padx=6)

        tk.Label(frow, text="  |  Status:", font=("Segoe UI", 9),
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack(side="left")
        self.stat_filter = tk.StringVar(value="All")
        for v in ["All", "Pending", "In Progress", "Resolved"]:
            tk.Radiobutton(frow, text=v, variable=self.stat_filter, value=v,
                           command=self.load_data, bg=COLORS["bg"], fg=COLORS["text"],
                           selectcolor=COLORS["surface"], activebackground=COLORS["bg"],
                           font=("Segoe UI", 9)).pack(side="left", padx=6)

        # Table
        cols = ["ID", "Title", "Category", "User", "Priority", "Status", "Date"]
        widths = [50, 230, 100, 100, 90, 110, 120]
        tf, self.tree = build_treeview(self, cols, widths)
        tf.pack(padx=30, fill="both", expand=True, pady=(0, 8))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # Update panel
        panel = tk.Frame(self, bg=COLORS["surface"])
        panel.pack(padx=30, fill="x", pady=(0, 16))
        inner = tk.Frame(panel, bg=COLORS["surface"])
        inner.pack(padx=20, pady=14, fill="x")

        tk.Label(inner, text="Update Selected Complaint Status",
                 font=("Segoe UI", 10, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(side="left")
        self.new_status = tk.StringVar(value="Pending")
        cb = ttk.Combobox(inner, textvariable=self.new_status,
                          values=["Pending", "In Progress", "Resolved"],
                          font=("Segoe UI", 10), state="readonly", width=14)
        cb.pack(side="left", padx=12)
        upd_btn = tk.Button(inner, text="Update Status", font=("Segoe UI", 10, "bold"),
                            command=self.update_status)
        style_button(upd_btn)
        upd_btn.pack(side="left", ipadx=8, ipady=4)
        del_btn = tk.Button(inner, text="Delete", font=("Segoe UI", 10),
                            command=self.delete_complaint)
        style_button(del_btn, bg=COLORS["high"])
        del_btn.pack(side="left", padx=8, ipadx=8, ipady=4)

        self.load_data()

    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            conn = get_connection()
            cur = conn.cursor()
            q = """SELECT c.id, c.title, c.category, u.username, c.priority, c.status,
                   DATE_FORMAT(c.created_at,'%Y-%m-%d %H:%i')
                   FROM complaints c JOIN users u ON c.user_id=u.id WHERE 1=1"""
            params = []
            pf = self.prio_filter.get()
            sf = self.stat_filter.get()
            if pf != "All": q += " AND c.priority=%s"; params.append(pf)
            if sf != "All": q += " AND c.status=%s"; params.append(sf)
            q += " ORDER BY FIELD(c.priority,'High','Medium','Low'), c.created_at DESC"
            cur.execute(q, params)
            for r in cur.fetchall():
                self.tree.insert("", "end", values=r,
                                 tags=(r[4].lower(),))
            self.tree.tag_configure("high", foreground=COLORS["high"])
            self.tree.tag_configure("medium", foreground=COLORS["medium"])
            self.tree.tag_configure("low", foreground=COLORS["low"])
            cur.close(); conn.close()
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e))

    def on_select(self, _):
        sel = self.tree.selection()
        if sel:
            self.selected_id = self.tree.item(sel[0])["values"][0]

    def update_status(self):
        if not self.selected_id:
            messagebox.showwarning("Select", "Please select a complaint first.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("UPDATE complaints SET status=%s WHERE id=%s",
                        (self.new_status.get(), self.selected_id))
            conn.commit()
            cur.close(); conn.close()
            self.load_data()
            messagebox.showinfo("Updated", "Status updated successfully.")
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e))

    def delete_complaint(self):
        if not self.selected_id:
            messagebox.showwarning("Select", "Please select a complaint first.")
            return
        if messagebox.askyesno("Confirm Delete", f"Delete complaint #{self.selected_id}?"):
            try:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("DELETE FROM complaints WHERE id=%s", (self.selected_id,))
                conn.commit()
                cur.close(); conn.close()
                self.selected_id = None
                self.load_data()
            except mysql.connector.Error as e:
                messagebox.showerror("DB Error", str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# REPORTS FRAME
# ═══════════════════════════════════════════════════════════════════════════════
class ReportsFrame(tk.Frame):
    def __init__(self, parent, dash):
        super().__init__(parent, bg=COLORS["bg"])
        self.dash = dash
        self.build()

    def build(self):
        page_header(self, "Reports & Analytics", "Complaint trends and statistics")

        try:
            conn = get_connection()
            cur = conn.cursor()

            # Priority breakdown
            cur.execute("""SELECT priority, COUNT(*) FROM complaints
                           GROUP BY priority ORDER BY FIELD(priority,'High','Medium','Low')""")
            prio_data = cur.fetchall()

            # Status breakdown
            cur.execute("""SELECT status, COUNT(*) FROM complaints
                           GROUP BY status""")
            stat_data = cur.fetchall()

            # Category breakdown
            cur.execute("""SELECT category, COUNT(*) FROM complaints
                           GROUP BY category ORDER BY COUNT(*) DESC LIMIT 6""")
            cat_data = cur.fetchall()

            # Recent trend (last 7 days)
            cur.execute("""SELECT DATE(created_at) as d, COUNT(*) FROM complaints
                           WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
                           GROUP BY d ORDER BY d""")
            trend_data = cur.fetchall()

            cur.close(); conn.close()
        except:
            prio_data = stat_data = cat_data = trend_data = []

        outer = tk.Frame(self, bg=COLORS["bg"])
        outer.pack(padx=30, fill="both", expand=True)

        # --- Priority card ---
        self._report_table(outer, "Priority Breakdown", prio_data,
                           ["Priority", "Count"],
                           {r[0]: priority_color(r[0]) for r in prio_data}, side="left")

        # --- Status card ---
        self._report_table(outer, "Status Breakdown", stat_data,
                           ["Status", "Count"],
                           {"Pending": COLORS["pending"], "In Progress": COLORS["progress"],
                            "Resolved": COLORS["low"]}, side="left")

        outer2 = tk.Frame(self, bg=COLORS["bg"])
        outer2.pack(padx=30, pady=12, fill="both", expand=True)

        # --- Category card ---
        self._report_table(outer2, "Top Categories", cat_data,
                           ["Category", "Count"], {}, side="left")

        # --- Trend card ---
        trend_card = tk.Frame(outer2, bg=COLORS["surface"])
        trend_card.pack(side="left", fill="both", expand=True, padx=(8,0))
        tk.Label(trend_card, text="Last 7 Days Activity",
                 font=("Segoe UI", 11, "bold"), bg=COLORS["surface"],
                 fg=COLORS["text"]).pack(anchor="w", padx=16, pady=(14,4))
        if trend_data:
            max_val = max(r[1] for r in trend_data) or 1
            chart_frame = tk.Frame(trend_card, bg=COLORS["surface"])
            chart_frame.pack(padx=16, pady=8, fill="x")
            for date, count in trend_data:
                row = tk.Frame(chart_frame, bg=COLORS["surface"])
                row.pack(fill="x", pady=2)
                tk.Label(row, text=str(date), font=("Segoe UI", 8),
                         bg=COLORS["surface"], fg=COLORS["muted"], width=12).pack(side="left")
                bar_w = int((count / max_val) * 160)
                tk.Frame(row, bg=COLORS["accent"], width=max(bar_w,4), height=16).pack(side="left")
                tk.Label(row, text=f" {count}", font=("Segoe UI", 8),
                         bg=COLORS["surface"], fg=COLORS["text"]).pack(side="left")
        else:
            tk.Label(trend_card, text="No data in last 7 days",
                     font=("Segoe UI", 10), bg=COLORS["surface"],
                     fg=COLORS["muted"]).pack(pady=20)

    def _report_table(self, parent, title, data, headers, color_map, side="left"):
        card = tk.Frame(parent, bg=COLORS["surface"])
        card.pack(side=side, fill="both", expand=True, padx=(0, 8))
        tk.Label(card, text=title, font=("Segoe UI", 11, "bold"),
                 bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w", padx=16, pady=(14, 4))
        # Header
        hrow = tk.Frame(card, bg=COLORS["card"])
        hrow.pack(fill="x", padx=16)
        for h in headers:
            tk.Label(hrow, text=h, font=("Segoe UI", 9, "bold"),
                     bg=COLORS["card"], fg=COLORS["muted"], width=14).pack(side="left", ipady=6)
        for row in data:
            rrow = tk.Frame(card, bg=COLORS["surface"])
            rrow.pack(fill="x", padx=16)
            key = str(row[0])
            color = color_map.get(key, COLORS["text"])
            tk.Label(rrow, text=str(row[0]), font=("Segoe UI", 9),
                     bg=COLORS["surface"], fg=color, width=14).pack(side="left", ipady=5)
            tk.Label(rrow, text=str(row[1]), font=("Segoe UI", 9, "bold"),
                     bg=COLORS["surface"], fg=COLORS["text"], width=14).pack(side="left")
        if not data:
            tk.Label(card, text="No data", font=("Segoe UI", 9),
                     bg=COLORS["surface"], fg=COLORS["muted"]).pack(pady=10)


# ═══════════════════════════════════════════════════════════════════════════════
# USERS FRAME (ADMIN)
# ═══════════════════════════════════════════════════════════════════════════════
class UsersFrame(tk.Frame):
    def __init__(self, parent, dash):
        super().__init__(parent, bg=COLORS["bg"])
        self.dash = dash
        self.build()

    def build(self):
        page_header(self, "User Management", "View all registered users")
        cols = ["ID", "Username", "Email", "Role", "Registered"]
        widths = [60, 160, 200, 80, 150]
        tf, tree = build_treeview(self, cols, widths)
        tf.pack(padx=30, fill="both", expand=True, pady=(0, 20))
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""SELECT id, username, IFNULL(email,'—'), role,
                           DATE_FORMAT(created_at,'%Y-%m-%d %H:%i')
                           FROM users ORDER BY created_at DESC""")
            for r in cur.fetchall():
                tree.insert("", "end", values=r,
                            tags=("admin",) if r[3]=="admin" else ())
            tree.tag_configure("admin", foreground=COLORS["accent"])
            cur.close(); conn.close()
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    if setup_database():
        root = tk.Tk()
        LoginWindow(root)
        root.mainloop()