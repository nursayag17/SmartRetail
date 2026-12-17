"""Shared SQLite data layer; all amounts are whole KZT. Demo data only."""

import sqlite3, hashlib, secrets, os, random
from pathlib import Path
from datetime import date, timedelta, datetime
from contextlib import contextmanager

DB = Path(
    os.environ.get("SMARTRETAIL_DB", Path(__file__).with_name("smartretail.sqlite3"))
)
STATUS = ["Paid", "Packing", "Out for delivery", "Delivered"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, segment TEXT NOT NULL CHECK(segment IN ('Regular','Loyal','New')));
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('customer','staff','manager')), customer_id INTEGER UNIQUE REFERENCES customers(id));
CREATE TABLE IF NOT EXISTS suppliers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, lead_days INTEGER NOT NULL CHECK(lead_days>0), contact TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, price INTEGER NOT NULL CHECK(price>0), supplier_id INTEGER NOT NULL REFERENCES suppliers(id), emoji TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS stock(product_id INTEGER PRIMARY KEY REFERENCES products(id), qty INTEGER NOT NULL CHECK(qty>=0), threshold INTEGER NOT NULL CHECK(threshold>=0), target INTEGER NOT NULL CHECK(target>threshold));
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), created_at TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('Paid','Packing','Out for delivery','Delivered')), subtotal INTEGER NOT NULL, discount INTEGER NOT NULL, total INTEGER NOT NULL, address TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS order_items(order_id INTEGER REFERENCES orders(id), product_id INTEGER REFERENCES products(id), qty INTEGER NOT NULL CHECK(qty>0), price INTEGER NOT NULL, PRIMARY KEY(order_id, product_id));
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, order_id INTEGER UNIQUE REFERENCES orders(id), amount INTEGER NOT NULL, method TEXT NOT NULL, reference TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS order_events(id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders(id), status TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS purchase_orders(id INTEGER PRIMARY KEY, product_id INTEGER REFERENCES products(id), qty INTEGER NOT NULL CHECK(qty>0), status TEXT NOT NULL CHECK(status IN ('Ordered','Received')), created_at TEXT NOT NULL, due_date TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER REFERENCES users(id), csrf TEXT NOT NULL, cart TEXT NOT NULL DEFAULT '{}', expires_at TEXT NOT NULL);
"""


def now():
    return datetime.now().isoformat(timespec="seconds")


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return (
        salt
        + ":"
        + hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt), 160000
        ).hex()
    )


def check_password(password, value):
    return secrets.compare_digest(password_hash(password, value.split(":")[0]), value)


@contextmanager
def connect():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


PRODUCTS = [
    ("Whole milk 1 L", "Dairy", 620, "🥛"),
    ("Greek yogurt 400 g", "Dairy", 980, "🥣"),
    ("Cheddar 200 g", "Dairy", 1450, "🧀"),
    ("Eggs 10 pcs", "Dairy", 1150, "🥚"),
    ("Bananas 1 kg", "Produce", 890, "🍌"),
    ("Apples 1 kg", "Produce", 760, "🍎"),
    ("Tomatoes 1 kg", "Produce", 1190, "🍅"),
    ("Carrots 1 kg", "Produce", 420, "🥕"),
    ("Potatoes 1 kg", "Produce", 380, "🥔"),
    ("Oranges 1 kg", "Produce", 990, "🍊"),
    ("White bread 500 g", "Bakery", 380, "🍞"),
    ("Croissant 2 pcs", "Bakery", 690, "🥐"),
    ("Oats 500 g", "Pantry", 790, "🌾"),
    ("Rice 1 kg", "Pantry", 1050, "🍚"),
    ("Pasta 500 g", "Pantry", 680, "🍝"),
    ("Sunflower oil 1 L", "Pantry", 990, "🌻"),
    ("Green tea 25 bags", "Drinks", 850, "🍵"),
    ("Coffee 200 g", "Drinks", 2490, "☕"),
    ("Orange juice 1 L", "Drinks", 920, "🧃"),
    ("Mineral water 1.5 L", "Drinks", 320, "💧"),
    ("Chicken breast 1 kg", "Meat", 2490, "🍗"),
    ("Beef mince 500 g", "Meat", 2190, "🥩"),
    ("Dark chocolate 90 g", "Snacks", 790, "🍫"),
    ("Almonds 200 g", "Snacks", 1790, "🥜"),
]


def init():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with connect() as c:
        c.executescript(SCHEMA)
        c.execute("BEGIN IMMEDIATE")
        if c.execute("SELECT COUNT(*) FROM products").fetchone()[0]:
            return
        for i in range(1, 25):
            segment = "Loyal" if i % 3 == 1 else ("Regular" if i % 3 == 2 else "New")
            c.execute(
                "INSERT INTO customers VALUES(?,?,?,?)",
                (i, "Demo Customer %02d" % i, "customer%02d@example.test" % i, segment),
            )
            c.execute(
                "INSERT INTO suppliers VALUES(?,?,?,?)",
                (
                    i,
                    "Demo Supplier %02d" % i,
                    1 + i % 5,
                    "supplier%02d@example.test" % i,
                ),
            )
        shared = password_hash("Demo1234!")
        for i in range(1, 25):
            c.execute(
                "INSERT INTO users(username,password,role,customer_id) VALUES(?,?,?,?)",
                ("customer" if i == 1 else "customer%02d" % i, shared, "customer", i),
            )
        for role in ("staff", "manager"):
            c.execute(
                "INSERT INTO users(username,password,role) VALUES(?,?,?)",
                (role, password_hash("Demo1234!"), role),
            )
        for i, (name, cat, price, emoji) in enumerate(PRODUCTS, 1):
            c.execute(
                "INSERT INTO products VALUES(?,?,?,?,?,?)",
                (i, name, cat, price, i, emoji),
            )
            c.execute(
                "INSERT INTO stock VALUES(?,?,?,?)",
                (i, 6 if i == 1 else (3 if i in (7, 15) else 20 + i % 12), 5, 35),
            )
        rng = random.Random(57)
        # Historical orders and payments are synthetic. Current stock is a seeded opening balance after these historical sales.
        for days in range(28, 0, -1):
            dt = (date.today() - timedelta(days=days)).isoformat() + "T12:00:00"
            for j in range(4):
                cid = rng.randint(1, 24)
                ids = rng.sample(range(1, 25), 3)
                items = [(i, rng.randint(1, 3), PRODUCTS[i - 1][2]) for i in ids]
                subtotal = sum(q * p for i, q, p in items)
                discount = subtotal // 10 if cid % 3 == 1 else 0
                oid = c.execute(
                    "INSERT INTO orders(customer_id,created_at,status,subtotal,discount,total,address) VALUES(?,?,?,?,?,?,?)",
                    (
                        cid,
                        dt,
                        "Delivered",
                        subtotal,
                        discount,
                        subtotal - discount,
                        "Demo address",
                    ),
                ).lastrowid
                c.executemany(
                    "INSERT INTO order_items VALUES(?,?,?,?)",
                    [(oid, i, q, p) for i, q, p in items],
                )
                c.execute(
                    "INSERT INTO payments(order_id,amount,method,reference) VALUES(?,?,?,?)",
                    (oid, subtotal - discount, "TEST", "SEED-%04d" % oid),
                )
                for s in ["Placed"] + STATUS:
                    c.execute(
                        "INSERT INTO order_events(order_id,status,created_at) VALUES(?,?,?)",
                        (oid, s, dt),
                    )
        for i in range(1, 21):
            dt = (date.today() - timedelta(days=35)).isoformat()
            c.execute(
                "INSERT INTO purchase_orders(product_id,qty,status,created_at,due_date) VALUES(?,?,?,?,?)",
                (i, 30, "Received", dt, dt),
            )


def configure_public():
    """Set role-specific credentials on startup; never accept demo passwords online."""
    if os.environ.get("SMARTRETAIL_PUBLIC") != "1":
        return
    passwords = {
        r: os.environ.get("SMARTRETAIL_" + r.upper() + "_PASSWORD", "")
        for r in ("customer", "staff", "manager")
    }
    if (
        any(len(p) < 12 or p == "Demo1234!" for p in passwords.values())
        or len(set(passwords.values())) != 3
    ):
        raise SystemExit(
            "Set three distinct SMARTRETAIL role passwords, each at least 12 characters."
        )
    with connect() as c:
        changed = False
        for r, p in passwords.items():
            for u in c.execute(
                "SELECT id,password FROM users WHERE role=? AND (role!='customer' OR customer_id BETWEEN 1 AND 24)",
                (r,),
            ).fetchall():
                if not check_password(p, u["password"]):
                    c.execute(
                        "UPDATE users SET password=? WHERE id=?",
                        (password_hash(p), u["id"]),
                    )
                    changed = True
        if changed:
            c.execute("DELETE FROM sessions")


def catalog(c):
    return c.execute(
        "SELECT p.*,s.qty,s.threshold,s.target,su.name supplier,su.lead_days FROM products p JOIN stock s ON s.product_id=p.id JOIN suppliers su ON su.id=p.supplier_id ORDER BY p.id"
    ).fetchall()


def quote(c, cart, cid):
    rows = {str(r["id"]): r for r in catalog(c)}
    items = []
    for k, q in cart.items():
        if k not in rows or not isinstance(q, int) or q < 1 or q > 99:
            raise ValueError("Invalid cart item.")
        r = rows[k]
        items.append((r, q))
    subtotal = sum(r["price"] * q for r, q in items)
    segment = c.execute("SELECT segment FROM customers WHERE id=?", (cid,)).fetchone()[
        0
    ]
    discount = subtotal // 10 if segment == "Loyal" else 0
    return items, subtotal, discount, subtotal - discount


def checkout(c, cart, cid, address):
    if not cart or not address.strip() or len(address) > 250:
        raise ValueError("Enter a delivery address and add products.")

    if not c.in_transaction:
        c.execute("BEGIN IMMEDIATE")
    items, subtotal, discount, total = quote(c, cart, cid)
    for r, q in items:
        if (
            c.execute(
                "UPDATE stock SET qty=qty-? WHERE product_id=? AND qty>=?",
                (q, r["id"], q),
            ).rowcount
            != 1
        ):
            raise ValueError("Not enough stock: " + r["name"])
    dt = now()
    oid = c.execute(
        "INSERT INTO orders(customer_id,created_at,status,subtotal,discount,total,address) VALUES(?,?,?,?,?,?,?)",
        (cid, dt, "Paid", subtotal, discount, total, address.strip()),
    ).lastrowid
    c.executemany(
        "INSERT INTO order_items VALUES(?,?,?,?)",
        [(oid, r["id"], q, r["price"]) for r, q in items],
    )
    c.execute(
        "INSERT INTO payments(order_id,amount,method,reference) VALUES(?,?,?,?)",
        (oid, total, "TEST", "TEST-" + secrets.token_hex(8)),
    )
    for s in ("Placed", "Paid"):
        c.execute(
            "INSERT INTO order_events(order_id,status,created_at) VALUES(?,?,?)",
            (oid, s, dt),
        )
    return oid


def advance(c, oid):
    c.execute("BEGIN IMMEDIATE")
    r = c.execute("SELECT status FROM orders WHERE id=?", (oid,)).fetchone()
    if not r or r["status"] == STATUS[-1]:
        raise ValueError("No next status.")
    nxt = STATUS[STATUS.index(r["status"]) + 1]
    c.execute("UPDATE orders SET status=? WHERE id=?", (nxt, oid))
    c.execute(
        "INSERT INTO order_events(order_id,status,created_at) VALUES(?,?,?)",
        (oid, nxt, now()),
    )


def metrics(c):
    return dict(
        c.execute(
            "SELECT COALESCE(SUM(total),0) revenue, COUNT(*) orders FROM orders"
        ).fetchone()
    ) | {
        "units": c.execute("SELECT COALESCE(SUM(qty),0) FROM order_items").fetchone()[
            0
        ],
        "low": c.execute("SELECT COUNT(*) FROM stock WHERE qty<=threshold").fetchone()[
            0
        ],
    }


def forecast(c, pid):
    """Ordinary least squares on last 28 complete days, including zero-sale days; 7-day forecast."""
    start = date.today() - timedelta(days=28)
    end = date.today()
    data = {
        r["day"]: r["units"]
        for r in c.execute(
            "SELECT substr(o.created_at,1,10) day,SUM(i.qty) units FROM order_items i JOIN orders o ON o.id=i.order_id WHERE i.product_id=? AND o.created_at>=? AND o.created_at<? GROUP BY day",
            (pid, start.isoformat(), end.isoformat()),
        )
    }
    y = [data.get((start + timedelta(days=i)).isoformat(), 0) for i in range(28)]
    n = len(y)
    mx = (n - 1) / 2
    my = sum(y) / n
    slope = sum((i - mx) * (v - my) for i, v in enumerate(y)) / sum(
        (i - mx) ** 2 for i in range(n)
    )
    intercept = my - slope * mx
    pred = [max(0, intercept + slope * i) for i in range(n, n + 7)]
    mae = sum(abs(v - (intercept + slope * i)) for i, v in enumerate(y)) / n
    return {
        "history": y,
        "daily": pred,
        "total": round(sum(pred), 1),
        "slope": slope,
        "mae": mae,
    }


def reorder(c, pid):
    c.execute("BEGIN IMMEDIATE")
    r = c.execute(
        "SELECT s.*,su.lead_days FROM stock s JOIN products p ON p.id=s.product_id JOIN suppliers su ON su.id=p.supplier_id WHERE product_id=?",
        (pid,),
    ).fetchone()
    if not r or r["qty"] > r["threshold"]:
        raise ValueError("This product is not low in stock.")
    if c.execute(
        "SELECT 1 FROM purchase_orders WHERE product_id=? AND status='Ordered'", (pid,)
    ).fetchone():
        raise ValueError("Reorder already pending.")
    c.execute(
        "INSERT INTO purchase_orders(product_id,qty,status,created_at,due_date) VALUES(?,?,?,?,?)",
        (
            pid,
            r["target"] - r["qty"],
            "Ordered",
            now(),
            (date.today() + timedelta(days=r["lead_days"])).isoformat(),
        ),
    )


def receive(c, poid):
    c.execute("BEGIN IMMEDIATE")
    r = c.execute(
        "SELECT * FROM purchase_orders WHERE id=? AND status='Ordered'", (poid,)
    ).fetchone()
    if not r:
        raise ValueError("Purchase order already received or missing.")
    c.execute(
        "UPDATE stock SET qty=qty+? WHERE product_id=?", (r["qty"], r["product_id"])
    )
    c.execute("UPDATE purchase_orders SET status='Received' WHERE id=?", (poid,))


def register(c, name, email, password):
    import re

    name = name.strip()
    email = email.strip().lower()
    if not 1 <= len(name) <= 80 or not name.isprintable():
        raise ValueError("Enter your name.")
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", email):
        raise ValueError("Enter a valid email.")
    if not 8 <= len(password) <= 128 or not password.strip():
        raise ValueError("Use 8 to 128 characters.")
    hashed = password_hash(password)
    c.execute("BEGIN IMMEDIATE")
    try:
        cid = c.execute(
            "INSERT INTO customers(name,email,segment) VALUES(?,?,'New')", (name, email)
        ).lastrowid
        return c.execute(
            "INSERT INTO users(username,password,role,customer_id) VALUES(?,?,'customer',?)",
            (email, hashed, cid),
        ).lastrowid
    except sqlite3.IntegrityError:
        c.rollback()
        raise ValueError("Email already registered.")
