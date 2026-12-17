"""SmartRetail HTTP application. Python 3.10+, standard library only."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs, urlencode
from http.cookies import SimpleCookie
from html import escape
from datetime import datetime, timedelta
from pathlib import Path
import argparse, json, secrets, sqlite3, hmac, os
import store as db
from translations import t, language, languages, product_names

ROOT = Path(__file__).parent
# Stable IDs also work with databases created before product photos.
PHOTOS = {
    int(path.stem): path
    for path in (ROOT / "static/products").glob("*.*")
    if path.stem.isdecimal() and path.suffix in (".jpeg", ".webp", ".png")
}
PHOTO_ROUTES = {"/static/products/" + path.name: path for path in PHOTOS.values()}


def product_photo(row, lazy=True):
    photo = PHOTOS.get(row["id"])
    if not photo:
        return E(row["emoji"])
    alt = E(t(row["name"]))
    loading = "lazy" if lazy else "eager"
    return f'<img src="/static/products/{photo.name}" alt="{alt}" width="480" height="480" loading="{loading}" decoding="async">'


PUBLIC = os.environ.get("SMARTRETAIL_PUBLIC") == "1"
E = lambda v: escape(str(v), quote=True)
M = lambda v: f"{int(v):,} ₸".replace(",", " ")


def table(headers, rows):
    return (
        '<div class="tablewrap"><table><thead><tr>'
        + "".join(f"<th>{E(t(h))}</th>" for h in headers)
        + "</tr></thead><tbody>"
        + "".join("<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>" for r in rows)
        + "</tbody></table></div>"
    )


def badge(v):
    return f'<span class="badge {"warn" if v in ("Low","Ordered","New") else ""}">{E(t(v))}</span>'


def heading(tag, title, desc):
    return f'<div class="pagehead"><p class="eyebrow">{E(t(tag))}</p><h1>{E(t(title))}</h1><p>{E(t(desc))}</p></div>'


def panel(title, body):
    return f'<section class="panel"><h2>{E(t(title))}</h2>{body}</section>'


class Handler(BaseHTTPRequestHandler):
    def session(self, c):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
        except Exception:
            pass
        preferred = (
            cookie["sr_lang"].value
            if "sr_lang" in cookie
            else self.headers.get("Accept-Language", "en")[:2].lower()
        )
        choice = self.q.get("lang", [preferred])[0]
        language.set(choice if choice in languages else "en")
        if "lang" in self.q:
            self.lang_cookie = language.get()
        token = cookie["sr_session"].value if "sr_session" in cookie else ""
        s = c.execute(
            "SELECT * FROM sessions WHERE token=? AND expires_at>?", (token, db.now())
        ).fetchone()
        self.cookie = None
        if not s:
            token = secrets.token_urlsafe(32)
            csrf = secrets.token_urlsafe(24)
            exp = (datetime.now() + timedelta(hours=12)).isoformat(timespec="seconds")
            c.execute(
                "INSERT INTO sessions(token,csrf,expires_at) VALUES(?,?,?)",
                (token, csrf, exp),
            )
            c.commit()
            self.cookie = token
            s = c.execute("SELECT * FROM sessions WHERE token=?", (token,)).fetchone()
        self.s = s
        self.user = c.execute(
            "SELECT u.*,c.name,c.segment FROM users u LEFT JOIN customers c ON c.id=u.customer_id WHERE u.id=?",
            (s["user_id"],),
        ).fetchone()
        self.cart = json.loads(s["cart"])

    def send(self, status, body="", location=None, mime="text/html; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header(
            "Cache-Control",
            "public, max-age=86400" if mime.startswith("image/") else "no-store",
        )
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
        )
        if getattr(self, "cookie", None):
            self.send_header(
                "Set-Cookie",
                f"sr_session={self.cookie}; Path=/; HttpOnly; SameSite=Lax; Max-Age=43200"
                + ("; Secure" if PUBLIC else ""),
            )
        if getattr(self, "lang_cookie", None):
            self.send_header(
                "Set-Cookie",
                f"sr_lang={self.lang_cookie}; Path=/; SameSite=Lax; Max-Age=31536000",
            )
        if location:
            self.send_header("Location", location)
        data = body if isinstance(body, bytes) else body.encode()
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, path, msg=None):
        self.send(
            303,
            location=(
                path + ("?" if "?" not in path else "&") + urlencode({"msg": msg})
                if msg
                else path
            ),
        )

    def role(self, *roles):
        return self.user is not None and self.user["role"] in roles

    def form(self, path, body):
        return f'<form method="post" action="{path}"><input type="hidden" name="csrf" value="{E(self.s["csrf"])}">{body}</form>'

    def action(self, path, label, **fields):
        return self.form(
            path,
            "".join(
                f'<input type="hidden" name="{E(k)}" value="{E(v)}">'
                for k, v in fields.items()
            )
            + f"<button>{E(t(label))}</button>",
        )

    def render(self, title, body, status=200):
        nav = []
        if self.role("customer"):
            nav = [
                ("/shop", "Catalog"),
                ("/cart", f'{t("Cart")} ({sum(self.cart.values())})'),
                ("/orders", "My orders"),
            ]
        elif self.role("staff"):
            nav = [
                ("/staff", "Fulfillment"),
                ("/inventory", "Inventory"),
                ("/supply", "Supply chain"),
            ]
        elif self.role("manager"):
            nav = [
                ("/manager", "Overview"),
                ("/inventory", "Inventory"),
                ("/supply", "Supply chain"),
                ("/crm", "CRM"),
                ("/forecast", "AI forecast"),
                ("/staff", "Orders"),
            ]
        msg = self.q.get("msg", [""])[0]
        links = "".join(
            f'<a class="{"active" if self.pathonly==p else ""}" href="{p}">{E(t(n))}</a>'
            for p, n in nav
        )
        profile = (
            f'<span class="profile">{E(self.user["name"] or self.user["username"])} · {E(t(self.user["role"].title()))}</span>'
            + self.form(
                "/logout", '<button class="ghost">' + t("Sign out") + "</button>"
            )
            if self.user
            else ""
        )
        path = (
            self.pathonly
            if self.command == "GET"
            and self.pathonly
            in [
                "/login",
                "/register",
                "/order",
                "/crm",
                "/forecast",
                "/shop",
                "/cart",
                "/staff",
                "/orders",
                "/inventory",
                "/manager",
                "/supply",
            ]
            else "/"
        )
        switch = ""
        for code, label in languages.items():
            url = path + "?" + urlencode({**self.q, "lang": [code]}, doseq=True)
            switch += f'<a lang="{code}" aria-current="{str(code==language.get()).lower()}" href="{E(url)}">{label}</a>'
        html = f"""<!doctype html><html lang="{language.get()}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(t(title))} | SmartRetail</title><link rel="stylesheet" href="/static/style.css"></head><body><header><div class="nav"><a class="brand" href="/"><span class="mark">S</span><span>smart<span class="green">retail</span></span></a><nav>{links}</nav><div class="account"><div class="languages">{switch}</div>{profile}</div></div></header><main>{('<div class="notice" role="status">'+E(t(msg))+'</div>') if msg else ''}{body}</main><footer><span>SmartRetail · {t("FBIS final project")}</span><span>{t("Independent academic prototype · Synthetic data · Test payments only")}</span></footer></body></html>"""
        self.send(status, html)

    def wants_cart_json(self):
        return self.pathonly == "/add" and self.headers.get("Accept") == "application/json"

    def fail(self, msg, status=400):
        if self.wants_cart_json():
            return self.send(status, json.dumps({"message": t(msg)}), mime="application/json")
        self.render(
            "Error",
            heading("Notice", msg, "Use the navigation to return to your workspace."),
            status,
        )

    def do_GET(self):
        u = urlsplit(self.path)
        self.pathonly = u.path
        self.q = parse_qs(u.query)
        if u.path == "/health":
            return self.send(200, "ok", mime="text/plain; charset=utf-8")
        if u.path in PHOTO_ROUTES:
            photo = PHOTO_ROUTES[u.path]
            return self.send(200, photo.read_bytes(), mime="image/" + photo.suffix[1:])
        if u.path == "/static/cart.js":
            return self.send(200, (ROOT / "static/cart.js").read_bytes(), mime="text/javascript")
        if u.path == "/static/style.css":
            return self.send(
                200,
                (ROOT / "static/style.css").read_text(),
                mime="text/css; charset=utf-8",
            )
        try:
            with db.connect() as c:
                self.session(c)
                if u.path == "/":
                    return self.redirect(
                        {"customer": "/shop", "staff": "/staff", "manager": "/manager"}[
                            self.user["role"]
                        ]
                        if self.user
                        else "/login"
                    )
                if u.path in ("/login", "/register"):
                    if self.user:
                        return self.redirect("/")
                    return self.login_page()
                access = {
                    "/shop": ("customer",),
                    "/cart": ("customer",),
                    "/orders": ("customer",),
                    "/order": ("customer", "staff", "manager"),
                    "/staff": ("staff", "manager"),
                    "/inventory": ("staff", "manager"),
                    "/supply": ("staff", "manager"),
                    "/crm": ("manager",),
                    "/manager": ("manager",),
                    "/forecast": ("manager",),
                }
                if u.path not in access:
                    return self.fail("Page not found", 404)
                if not self.user:
                    return self.redirect("/login")
                if not self.role(*access[u.path]):
                    return self.fail("Access denied", 403)
                return {
                    "/shop": self.shop,
                    "/cart": self.cartpage,
                    "/orders": self.orders,
                    "/order": self.order,
                    "/staff": self.staff,
                    "/inventory": self.inventory,
                    "/supply": self.supply,
                    "/crm": self.crm,
                    "/manager": self.manager,
                    "/forecast": self.forecast,
                }[u.path](c)
        except (ValueError, KeyError):
            self.fail("Page not found", 404)

    def do_POST(self):
        self.pathonly = urlsplit(self.path).path
        self.q = {}
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 16000:
                return self.send(413, "Request too large")
            f = {
                k: v[0]
                for k, v in parse_qs(
                    self.rfile.read(length).decode(), keep_blank_values=True
                ).items()
            }
            with db.connect() as c:
                self.session(c)
                if not hmac.compare_digest(f.get("csrf", ""), self.s["csrf"]):
                    return self.fail("Invalid form token. Reload the page.", 403)
                p = self.pathonly
                if p in ("/login", "/register"):
                    if self.user:
                        return self.redirect("/")
                    if p == "/register":
                        try:
                            uid = db.register(
                                c,
                                f.get("name", ""),
                                f.get("email", ""),
                                f.get("password", ""),
                            )
                        except ValueError as error:
                            return self.login_page(str(error), 400, f)
                        return self.sign_in(c, uid)
                    r = c.execute(
                        "SELECT * FROM users WHERE username=?",
                        (f.get("username", "").strip().lower(),),
                    ).fetchone()
                    if not r or not db.check_password(
                        f.get("password", ""), r["password"]
                    ):
                        return self.login_page("Incorrect username or password.", 401)
                    return self.sign_in(c, r["id"])
                if p == "/logout":
                    c.execute("DELETE FROM sessions WHERE token=?", (self.s["token"],))
                    c.commit()
                    self.cookie = secrets.token_urlsafe(32)
                    return self.redirect("/login")
                access = {
                    "/add": ("customer",),
                    "/update_cart": ("customer",),
                    "/checkout": ("customer",),
                    "/advance": ("staff", "manager"),
                    "/reorder": ("manager",),
                    "/receive": ("staff", "manager"),
                }
                if p not in access:
                    return self.fail("Page not found", 404)
                if not self.role(*access[p]):
                    return self.fail("Access denied", 403)
                if p in ("/add", "/update_cart"):
                    c.execute("BEGIN IMMEDIATE")
                    self.cart = json.loads(
                        c.execute(
                            "SELECT cart FROM sessions WHERE token=?",
                            (self.s["token"],),
                        ).fetchone()[0]
                    )
                    pid = str(int(f["pid"]))
                    q = int(f.get("qty", "1"))
                    r = c.execute(
                        "SELECT qty FROM stock WHERE product_id=?", (pid,)
                    ).fetchone()
                    new = self.cart.get(pid, 0) + q if p == "/add" else q
                    if (
                        not r
                        or q < 0
                        or new > min(99, r["qty"])
                        or (p == "/add" and q == 0)
                    ):
                        raise ValueError("Invalid quantity or insufficient stock.")
                    if new:
                        self.cart[pid] = new
                    else:
                        self.cart.pop(pid, None)
                    c.execute(
                        "UPDATE sessions SET cart=? WHERE token=?",
                        (json.dumps(self.cart), self.s["token"]),
                    )
                    c.commit()
                    if self.wants_cart_json():
                        return self.send(200, json.dumps({
                            "label": f'{t("Cart")} ({sum(self.cart.values())})',
                            "message": t("Cart updated"),
                        }), mime="application/json")
                    return self.redirect(
                        "/shop" if p == "/add" else "/cart", "Cart updated"
                    )
                if p == "/checkout":
                    # Reload cart inside the write transaction to prevent duplicate checkout on double submit.
                    c.execute("BEGIN IMMEDIATE")
                    live = json.loads(
                        c.execute(
                            "SELECT cart FROM sessions WHERE token=?",
                            (self.s["token"],),
                        ).fetchone()[0]
                    )
                    oid = db.checkout(
                        c, live, self.user["customer_id"], f.get("address", "")
                    )
                    c.execute(
                        "UPDATE sessions SET cart='{}' WHERE token=?",
                        (self.s["token"],),
                    )
                    c.commit()
                    return self.redirect(
                        "/order?id=" + str(oid), "Test payment approved. Order placed."
                    )
                if p == "/advance":
                    db.advance(c, int(f["id"]))
                    c.commit()
                    return self.redirect("/staff", "Order status updated")
                if p == "/reorder":
                    db.reorder(c, int(f["id"]))
                    c.commit()
                    return self.redirect("/supply", "Purchase order created")
                if p == "/receive":
                    db.receive(c, int(f["id"]))
                    c.commit()
                    return self.redirect("/supply", "Stock replenished")
        except (ValueError, KeyError, sqlite3.IntegrityError) as e:
            self.fail(
                t("Not enough stock")
                + ": "
                + t(str(e).removeprefix("Not enough stock: "))
                if str(e).startswith("Not enough stock: ")
                else str(e)
            )

    def sign_in(self, c, uid):
        token = secrets.token_urlsafe(32)
        c.execute("DELETE FROM sessions WHERE token=?", (self.s["token"],))
        c.execute(
            "INSERT INTO sessions(token,user_id,csrf,expires_at) VALUES(?,?,?,?)",
            (
                token,
                uid,
                secrets.token_urlsafe(24),
                (datetime.now() + timedelta(hours=12)).isoformat(timespec="seconds"),
            ),
        )
        c.commit()
        self.cookie = token
        return self.redirect("/")

    def login_page(self, error="", status=200, values=None):
        values = values or {}
        signup = self.pathonly == "/register"
        title = t("Create account" if signup else "Sign in")
        if signup:
            fields = f'<label>{t("Name")}<input name="name" value="{E(values.get("name",""))}" maxlength="80" autocomplete="name" required></label><label>{t("Email")}<input type="email" name="email" value="{E(values.get("email",""))}" maxlength="254" autocomplete="email" required></label>'
            fields += f'<label>{t("Password")}<input type="password" name="password" minlength="8" maxlength="128" autocomplete="new-password" required></label><small>{t("Use 8 to 128 characters.")}</small>'
            link = f'{t("Already registered?")} <a href="/login">{t("Sign in")}</a>'
        else:
            fields = f'<label>{t("Email or username")}<input name="username" autocomplete="username" required></label><label>{t("Password")}<input type="password" name="password" autocomplete="current-password" required></label>'
            link = f'{t("New here?")} <a href="/register">{t("Create account")}</a>'
        form = self.form(
            self.pathonly, fields + f'<button class="wide">{title} →</button>'
        )
        alert = f'<p class="error" role="alert">{E(t(error))}</p>' if error else ""
        body = f"""<div class="login"><section class="hero"><p class="eyebrow">SmartRetail</p><h1>{t("Fresh food for every day")}</h1><p>{t("Choose groceries and track your delivery in one place.")}</p><div class="fruit" aria-hidden="true"><i></i><i></i><i></i></div></section>
        <section class="panel loginpanel"><h2>{title}</h2>{alert}{form}<p class="alternate">{link}</p><small>{t("Demo only. Use fictional data.")}</small></section></div>"""
        self.render(title, body, status)

    def shop(self, c):
        rows = db.catalog(c)
        search = self.q.get("q", [""])[0]
        cat = self.q.get("category", ["All"])[0]
        cats = sorted({r["category"] for r in rows})
        filtered = [
            r
            for r in rows
            if any(
                search.strip().casefold() in name.casefold()
                for name in product_names(r["name"])
            )
            and (cat == "All" or r["category"] == cat)
        ]
        filters = (
            '<form class="filters" method="get"><input name="q" placeholder="'
            + t("Search groceries")
            + '" value="'
            + E(search)
            + '"><select name="category">'
            + "".join(
                f'<option value="{E(x)}" {"selected" if cat==x else ""}>{E(t(x))}</option>'
                for x in ["All"] + cats
            )
            + "</select><button>"
            + t("Search")
            + "</button></form>"
        )
        cards = []
        for r in filtered:
            add = (
                self.action("/add", "Add to cart", pid=r["id"])
                if r["qty"]
                else "<button disabled>" + t("Sold out") + "</button>"
            )
            cards.append(
                f'<article class="product"><div class="productpic">{product_photo(r, lazy=len(cards)>=6)}</div><p class="eyebrow">{E(t(r["category"]))}</p><h3>{E(t(r["name"]))}</h3><div class="price">{M(r["price"])}</div><p class="muted">{t("In stock")}: {r["qty"]}</p>{add}</article>'
            )
        promo = (
            '<div class="promo"><b>'
            + t("10% loyalty discount")
            + "</b><span>"
            + t("Automatically applied at checkout for Loyal customers.")
            + "</span></div>"
            if self.user["segment"] == "Loyal"
            else '<div class="promo"><b>'
            + t("Fresh groceries, simple checkout")
            + "</b><span>"
            + t("Your customer segment")
            + ": "
            + E(t(self.user["segment"]))
            + "</span></div>"
        )
        self.render(
            "Catalog",
            '<script src="/static/cart.js" defer></script>'
            + f'<div id="cart-status" role="status" data-error="{E(t("Error"))}" hidden></div>'
            + promo
            + filters
            + f'<p class="muted">{t("Products")}: {len(filtered)}</p><div class="products">'
            + ("".join(cards) or E(t("No products found")))
            + "</div>",
        )

    def cartpage(self, c):
        items, sub, disc, total = db.quote(c, self.cart, self.user["customer_id"])
        rows = []
        for r, q in items:
            form = self.form(
                "/update_cart",
                f'<input type="hidden" name="pid" value="{r["id"]}"><div class="inline"><input aria-label="{t("Quantity")}" type="number" name="qty" min="0" max="99" value="{q}"><button>{t("Update")}</button></div>',
            )
            rows.append(
                [
                    f'<div class="cart-item">{product_photo(r)}<span>{E(t(r["name"]))}</span></div>',
                    M(r["price"]),
                    form,
                    M(q * r["price"]),
                    self.action("/update_cart", "Remove", pid=r["id"], qty=0),
                ]
            )
        body = heading(
            "Customer / Checkout",
            "Your cart",
            "Review your order. Payment is a simulation; no real card data is collected.",
        )
        if not items:
            return self.render(
                "Cart",
                body
                + panel(
                    "Your cart is empty",
                    '<a class="button" href="/shop">' + t("Browse products") + "</a>",
                ),
            )
        pay = self.form(
            "/checkout",
            f'<label>{t("Delivery address")}<input name="address" maxlength="250" required placeholder="'
            + t("Demo address, Almaty")
            + '"></label><div class="demo">'
            + t(
                "Payment method: TEST gateway · Always simulates approval for valid stock."
            )
            + '</div><button class="wide">'
            + t("Pay in test mode")
            + "</button>",
        )
        self.render(
            "Cart",
            body
            + '<div class="split cartsplit">'
            + panel(
                "Items", table(["Product", "Price", "Quantity", "Amount", ""], rows)
            )
            + panel(
                "Order summary",
                f'<p>{t("Subtotal")} <b class="right">{M(sub)}</b></p><p>{t("Loyalty discount")} <b class="right">−{M(disc)}</b></p><hr><p class="price">{t("Total")} <b class="right">{M(total)}</b></p>'
                + pay,
            )
            + "</div>",
        )

    def orders(self, c):
        rows = c.execute(
            "SELECT * FROM orders WHERE customer_id=? ORDER BY id DESC",
            (self.user["customer_id"],),
        )
        self.render(
            "My orders",
            heading(
                "Customer / History",
                "My orders",
                "Track delivery and review your purchases.",
            )
            + panel(
                "Order history",
                table(
                    ["Order", "Date", "Status", "Total", ""],
                    [
                        [
                            f'#{r["id"]}',
                            E(r["created_at"][:10]),
                            badge(r["status"]),
                            M(r["total"]),
                            f'<a href="/order?id={r["id"]}">{t("Track →")}</a>',
                        ]
                        for r in rows
                    ],
                ),
            ),
        )

    def order(self, c):
        oid = int(self.q.get("id", ["0"])[0])
        r = c.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if not r or (
            self.role("customer") and r["customer_id"] != self.user["customer_id"]
        ):
            return self.fail("Order not found", 404)
        events = c.execute(
            "SELECT * FROM order_events WHERE order_id=? ORDER BY id", (oid,)
        ).fetchall()
        items = c.execute(
            "SELECT p.name,i.qty,i.price FROM order_items i JOIN products p ON p.id=i.product_id WHERE i.order_id=?",
            (oid,),
        )
        pay = c.execute("SELECT * FROM payments WHERE order_id=?", (oid,)).fetchone()
        timeline = "".join(
            f'<div class="step {"done" if s in [x["status"] for x in events] else ""}"><span>●</span>{E(t(s))}</div>'
            for s in ["Placed"] + db.STATUS
        )
        self.render(
            "Track order",
            heading(
                "Orders / Tracking",
                f'{t("Order")} #{oid}',
                f'{t("Current status")}: {t(r["status"])}',
            )
            + panel(
                "Delivery progress",
                '<div class="timeline">'
                + timeline
                + "</div>"
                + table(
                    ["Event", "Recorded at"],
                    [
                        [E(t(x["status"])), E(x["created_at"].replace("T", " "))]
                        for x in events
                    ],
                ),
            )
            + panel(
                "Order details",
                table(
                    ["Product", "Qty", "Unit price"],
                    [[E(t(x["name"])), str(x["qty"]), M(x["price"])] for x in items],
                )
                + f'<p>{t("Delivery")}: {E(r["address"])}</p><p>{t("Discount")}: {M(r["discount"])} · <b>{t("Total")}: {M(r["total"])}</b></p><p>{t("Test payment reference")}: {E(pay["reference"])}</p>',
            ),
        )

    def staff(self, c):
        rows = c.execute(
            "SELECT o.*,c.name FROM orders o JOIN customers c ON c.id=o.customer_id ORDER BY o.id DESC"
        ).fetchall()
        active = [r for r in rows if r["status"] != "Delivered"]
        done = [r for r in rows if r["status"] == "Delivered"]

        def rr(r):
            a = (
                self.action(
                    "/advance",
                    "Mark " + db.STATUS[db.STATUS.index(r["status"]) + 1],
                    id=r["id"],
                )
                if r["status"] != "Delivered"
                else "—"
            )
            return [
                f'<a href="/order?id={r["id"]}">#{r["id"]}</a>',
                E(r["name"]),
                badge(r["status"]),
                M(r["total"]),
                a,
            ]

        self.render(
            "Fulfillment",
            heading(
                "Operations / Orders",
                "Fulfillment queue",
                "Move paid orders through packing, dispatch and delivery.",
            )
            + panel(
                f'{t("Active orders")} ({len(active)})',
                (
                    table(
                        ["Order", "Customer", "Status", "Total", "Next step"],
                        [rr(r) for r in active],
                    )
                    if active
                    else "<p>"
                    + t(
                        "No active orders. Create a new customer order to demonstrate fulfillment."
                    )
                    + "</p>"
                ),
            )
            + panel(
                "Delivered orders",
                table(
                    ["Order", "Customer", "Status", "Total", "Next step"],
                    [rr(r) for r in done],
                ),
            ),
        )

    def inventory(self, c):
        rows = db.catalog(c)
        self.render(
            "Inventory",
            heading(
                "ERP / Inventory",
                "Stock control",
                "Live quantities from the shared database. Each successful checkout reduces stock.",
            )
            + panel(
                "Products and stock",
                table(
                    [
                        "Product",
                        "Category",
                        "Unit price",
                        "On hand",
                        "Threshold",
                        "State",
                    ],
                    [
                        [
                            E(t(r["name"])),
                            E(t(r["category"])),
                            M(r["price"]),
                            str(r["qty"]),
                            str(r["threshold"]),
                            badge("Low" if r["qty"] <= r["threshold"] else "Healthy"),
                        ]
                        for r in rows
                    ],
                ),
            ),
        )

    def supply(self, c):
        rows = db.catalog(c)
        pending = {
            r["product_id"]
            for r in c.execute(
                "SELECT product_id FROM purchase_orders WHERE status='Ordered'"
            )
        }
        low = [r for r in rows if r["qty"] <= r["threshold"]]
        suppliers = c.execute("SELECT * FROM suppliers ORDER BY id").fetchall()
        pos = c.execute(
            "SELECT po.*,p.name FROM purchase_orders po JOIN products p ON p.id=po.product_id ORDER BY po.id DESC"
        ).fetchall()
        alerts = (
            table(
                [
                    "Product",
                    "On hand",
                    "Suggested reorder",
                    "Supplier / lead time",
                    "Action",
                ],
                [
                    [
                        E(t(r["name"])),
                        badge(str(r["qty"])),
                        str(r["target"] - r["qty"]) + " " + t("units"),
                        E(r["supplier"]) + f' / {r["lead_days"]} {t("days")}',
                        (
                            t("Pending")
                            if r["id"] in pending
                            else (
                                self.action("/reorder", "Create reorder", id=r["id"])
                                if self.role("manager")
                                else t("Manager approval required")
                            )
                        ),
                    ]
                    for r in low
                ],
            )
            if low
            else "<p>" + t("All products are above their reorder thresholds.") + "</p>"
        )
        self.render(
            "Supply chain",
            heading(
                "Operations / Procurement",
                "Supply chain",
                "Reorder low-stock items to target stock; receive approved orders to replenish inventory.",
            )
            + panel(f'{t("Low-stock alerts")} ({len(low)})', alerts)
            + panel(
                "Purchase orders",
                table(
                    ["PO", "Product", "Qty", "Status", "Expected", "Action"],
                    [
                        [
                            f'#{r["id"]}',
                            E(t(r["name"])),
                            str(r["qty"]),
                            badge(r["status"]),
                            E(r["due_date"]),
                            (
                                self.action("/receive", "Receive stock", id=r["id"])
                                if r["status"] == "Ordered"
                                else "—"
                            ),
                        ]
                        for r in pos
                    ],
                ),
            )
            + panel(
                "Supplier directory",
                table(
                    ["Supplier", "Lead time", "Contact"],
                    [
                        [
                            E(t(r["name"])),
                            f'{r["lead_days"]} {t("days")}',
                            E(r["contact"]),
                        ]
                        for r in suppliers
                    ],
                ),
            ),
        )

    def crm(self, c):
        rows = c.execute(
            "SELECT c.*,COUNT(o.id) order_count,COALESCE(SUM(o.total),0) spend FROM customers c LEFT JOIN orders o ON o.customer_id=c.id GROUP BY c.id ORDER BY c.id"
        ).fetchall()
        cid = int(self.q.get("customer", ["1"])[0])
        customer = next((r for r in rows if r["id"] == cid), None)
        hist = c.execute(
            "SELECT * FROM orders WHERE customer_id=? ORDER BY id DESC", (cid,)
        ).fetchall()
        self.render(
            "CRM",
            heading(
                "Manager / Customer intelligence",
                "Customer relationships",
                "Segments are predefined demo data. Loyal customers receive an automatic 10% discount on every checkout.",
            )
            + '<div class="kpis">'
            + "".join(
                f'<div class="kpi"><small>{t(s)}</small><strong>{sum(r["segment"]==s for r in rows)}</strong><span>{t("10% automatic promotion") if s=="Loyal" else t("Standard pricing")}</span></div>'
                for s in ["Loyal", "Regular", "New"]
            )
            + "</div>"
            + panel(
                "Customer directory",
                table(
                    ["Customer", "Segment", "Orders", "Total spend", ""],
                    [
                        [
                            E(r["name"]),
                            badge(r["segment"]),
                            str(r["order_count"]),
                            M(r["spend"]),
                            f'<a href="/crm?customer={r["id"]}#history">{t("History →")}</a>',
                        ]
                        for r in rows
                    ],
                ),
            )
            + '<div id="history">'
            + panel(
                t("Order history")
                + ": "
                + (customer["name"] if customer else t("Unknown customer")),
                table(
                    ["Order", "Date", "Discount", "Total"],
                    [
                        [
                            f'<a href="/order?id={r["id"]}">#{r["id"]}</a>',
                            E(r["created_at"][:10]),
                            M(r["discount"]),
                            M(r["total"]),
                        ]
                        for r in hist
                    ],
                ),
            )
            + "</div>",
        )

    def manager(self, c):
        m = db.metrics(c)
        vals = [
            ("Paid sales", M(m["revenue"]), "Plan revenue and promotions"),
            ("Paid orders", str(m["orders"]), "Allocate fulfillment staff"),
            ("Units sold", str(m["units"]), "Plan inventory demand"),
            ("Low-stock SKUs", str(m["low"]), "Prioritize supplier reorders"),
        ]
        top = c.execute(
            "SELECT p.name,SUM(i.qty) units FROM order_items i JOIN products p ON p.id=i.product_id GROUP BY p.id ORDER BY units DESC LIMIT 5"
        ).fetchall()
        maxv = max([r["units"] for r in top] or [1])
        bars = "".join(
            f'<div class="barrow"><span>{E(t(r["name"]))}</span><div class="track"><div style="width:{r["units"]/maxv*100:.1f}%"></div></div><b>{r["units"]}</b></div>'
            for r in top
        )
        self.render(
            "Dashboard",
            heading(
                "Manager / Business intelligence",
                "Retail overview",
                "All-time paid sales and current inventory, calculated live from the shared database.",
            )
            + '<div class="kpis">'
            + "".join(
                f'<div class="kpi"><small>{E(t(k))}</small><strong>{E(t(v))}</strong><span>{E(t(note))}</span></div>'
                for k, v, note in vals
            )
            + '</div><div class="split">'
            + panel("Top products by units sold", bars)
            + panel(
                "Decision center",
                "<p>"
                + t(
                    "Use stock alerts to prioritize replenishment and AI demand forecasts to prepare next week’s inventory."
                )
                + '</p><p><a class="button" href="/supply">'
                + t("Open supply chain →")
                + '</a></p><p><a class="button secondary" href="/forecast">'
                + t("Open AI forecast →")
                + "</a></p>",
            )
            + "</div>",
        )

    def forecast(self, c):
        products = db.catalog(c)
        pid = int(self.q.get("product", ["1"])[0])
        r = next((r for r in products if r["id"] == pid), None)
        if not r:
            return self.fail("Unknown product", 404)
        f = db.forecast(c, pid)
        values = f["history"] + f["daily"]
        maxv = max(1, max(values))
        columns = "".join(
            f'<div class="chartbar {"prediction" if i>=28 else ""}" title="{t("Day")} {i+1}: {v:.1f} {t("units")}" style="height:{max(1,v/maxv*100):.1f}%"></div>'
            for i, v in enumerate(values)
        )
        selector = (
            '<form method="get" class="filters"><select name="product">'
            + "".join(
                f'<option value="{x["id"]}" {"selected" if x["id"]==pid else ""}>{E(t(x["name"]))}</option>'
                for x in products
            )
            + "</select><button>"
            + t("Run forecast")
            + "</button></form>"
        )
        self.render(
            "AI forecast",
            heading(
                "Manager / Machine learning",
                "Demand forecast",
                "A real ordinary least squares regression fitted on the last 28 complete days of paid order quantities.",
            )
            + selector
            + '<div class="kpis">'
            + "".join(
                f'<div class="kpi"><small>{t(k)}</small><strong>{v}</strong><span>{t(note)}</span></div>'
                for k, v, note in [
                    (
                        "7-day forecast",
                        f'{f["total"]:.1f} {t("units")}',
                        "Estimated demand",
                    ),
                    ("On hand", str(r["qty"]), "Current inventory"),
                    (
                        "Training MAE",
                        f'{f["mae"]:.2f}',
                        "In-sample error, not validation",
                    ),
                ]
            )
            + "</div>"
            + panel(
                t(r["name"]) + " · " + t("sales history and forecast"),
                '<div class="chart">'
                + columns
                + f'</div><div class="legend"><span>{t("■ 28 historical days")}</span><span class="orange">{t("■ 7 forecast days")}</span></div>'
                + table(
                    ["Forecast day", "Expected units"],
                    [[str(i + 1), f"{v:.2f}"] for i, v in enumerate(f["daily"])],
                )
                + f'<p><b>{t("Decision")}:</b> {t("Review replenishment before next week.") if f["total"]>r["qty"] else t("Current stock covers estimated next-week demand.")} {t("Forecast uses synthetic history; no accuracy guarantee.")}</p>',
            ),
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0" if PUBLIC else "127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8000)))
    args = parser.parse_args()
    if not PUBLIC and args.host not in ("127.0.0.1", "localhost"):
        parser.error(
            "External access requires SMARTRETAIL_PUBLIC=1 and private role passwords. See DEPLOY.md."
        )
    db.init()
    db.configure_public()
    print(f"SmartRetail running at http://{args.host}:{args.port}", flush=True)
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
