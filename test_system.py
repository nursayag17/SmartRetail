"""Repeatable automated integration tests with isolated temporary SQLite DB."""

import os, tempfile, unittest, json, re, threading
from pathlib import Path
from urllib.request import build_opener, HTTPCookieProcessor, Request
from urllib.parse import urlencode
from urllib.error import HTTPError
from http.cookiejar import CookieJar
from http.server import ThreadingHTTPServer
import store, app


class Client:
    def __init__(self, base):
        self.base = base
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))
        self.csrf = ""

    def request(self, path, data=None, headers=None):
        if data is not None:
            data = urlencode({"csrf": self.csrf, **data}).encode()
        try:
            resp = self.opener.open(Request(self.base + path, data=data, headers=headers or {}), timeout=5)
        except HTTPError as e:
            resp = e
        with resp:
            body = resp.read().decode()
            status = resp.status
            url = resp.url
        m = re.search(r'name="csrf" value="([^"]+)"', body)
        if m:
            self.csrf = m.group(1)
        return status, body, url

    def login(self, role):
        self.request("/login")
        return self.request("/login", {"username": role, "password": "Demo1234!"})


class SystemTests(unittest.TestCase):
    def test_async_cart(self):
        client = self.client("customer")
        self.assertEqual(client.request("/static/cart.js")[0], 200)
        headers = {"Accept": "application/json"}
        for count in (1, 2):
            status, body, url = client.request("/add", {"pid": 1}, headers)
            self.assertEqual(status, 200)
            self.assertTrue(url.endswith("/add"))
            self.assertTrue(json.loads(body)["label"].endswith(f"({count})"))
        status, body, _ = client.request("/add", {"pid": 1, "qty": 100}, headers)
        self.assertEqual(status, 400)
        self.assertTrue(json.loads(body)["message"])

    def test_product_photos(self):
        client = self.client("customer")
        html = client.request("/shop")[1]
        paths = re.findall(r'<img src="(/static/products/[^"]+)"', html)
        self.assertEqual(len(set(paths)), len(store.PRODUCTS))
        for path in paths:
            with client.opener.open(self.base + path, timeout=5) as response:
                self.assertEqual(response.headers.get_content_maintype(), "image")
                self.assertEqual(response.read(), app.PHOTO_ROUTES[path].read_bytes())
        for lang, term in [("ru", "Самал"), ("kk", "Самал"), ("en", "Samal")]:
            html = client.request("/shop?" + urlencode(dict(lang=lang, q=term)))[1]
            self.assertIn("/static/products/20.webp", html)
            self.assertEqual(html.count('<article class="product">'), 1)
        client.request("/add", dict(pid=20))
        self.assertIn("/static/products/20.webp", client.request("/cart")[1])

    def test_signup_and_languages(self):
        a = Client(self.base)
        self.assertIn("Создать аккаунт", a.request("/register?lang=ru")[1])
        data = dict(
            name="Алия <test>",
            email="Aliya@example.test",
            password="private123",
            role="manager",
        )
        self.assertEqual(a.request("/register", dict(data, password="abc"))[0], 400)
        code, body, url = a.request("/register", data)
        self.assertEqual(code, 200)
        self.assertIn("Алия &lt;test&gt;", body)
        self.assertIn("В корзину", body)
        self.assertEqual(a.request("/manager")[0], 403)
        self.assertIn(
            "Цельное молоко", a.request("/shop?" + urlencode(dict(q="молоко")))[1]
        )
        a.request("/add", dict(pid=1))
        body = a.request("/shop?lang=kk&category=Dairy")[1]
        self.assertIn("Себет (1)", body)
        self.assertIn("lang=ru&amp;category=Dairy", body)
        self.assertIn("сүт", a.request("/shop?" + urlencode(dict(q="сүт")))[1])
        self.assertIn("Жеткізу мекенжайы", a.request("/cart")[1])
        _, body, url = a.request("/checkout", dict(address="Test"))
        self.assertIn("Төленді", body)
        self.assertIn("Оплачен", a.request(url.removeprefix(self.base) + "&lang=ru")[1])
        a.request("/logout", {})
        self.assertEqual(a.request("/register", data)[0], 400)
        self.assertIn(
            "Мои заказы",
            a.request(
                "/login", dict(username=data["email"], password=data["password"])
            )[1],
        )
        self.assertIn("My orders", a.request("/orders?lang=en")[1])
        with store.connect() as c:
            self.assertEqual(
                c.execute("SELECT count(*) FROM customers").fetchone()[0], 25
            )

    def test_no_credentials_in_guest_html(self):
        guest = Client(self.base)
        for lang in ("kk", "ru", "en"):
            for page in ("/login", "/register"):
                status, html, _ = guest.request(page + "?lang=" + lang)
                self.assertEqual(status, 200)
                self.assertNotRegex(
                    html.lower(), r"demo1234|customer|staff|manager|<details"
                )
            status, html, _ = guest.request(
                "/login", dict(username="staff", password="wrong")
            )
            self.assertEqual(status, 401)
            self.assertNotRegex(html.lower(), r"demo1234|customer|staff|manager")

    def test_public_passwords(self):
        from unittest.mock import patch

        with store.connect() as c:
            uid = store.register(c, "Test", "test@example.test", "unique123")
        with patch.dict(
            os.environ,
            SMARTRETAIL_PUBLIC="1",
            SMARTRETAIL_CUSTOMER_PASSWORD="customer-pass",
            SMARTRETAIL_MANAGER_PASSWORD="manager-pass",
            SMARTRETAIL_STAFF_PASSWORD="employee-pass",
        ):
            store.configure_public()
        os_password = dict(
            customer="customer-pass",
            customer02="customer-pass",
            manager="manager-pass",
            staff="employee-pass",
        )
        for role in os_password:
            guest = Client(self.base)
            self.assertEqual(guest.login(role)[0], 401)
            self.assertEqual(
                guest.request(
                    "/login", dict(username=role, password=os_password[role])
                )[0],
                200,
            )
        with store.connect() as c:
            hashed = c.execute(
                "SELECT password FROM users WHERE id=?", (uid,)
            ).fetchone()[0]
            self.assertTrue(store.check_password("unique123", hashed))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old = store.DB
        store.DB = Path(self.temp.name) / "test.sqlite3"
        store.init()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:" + str(self.server.server_port)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        store.DB = self.old
        self.temp.cleanup()

    def client(self, role):
        a = Client(self.base)
        self.assertEqual(a.login(role)[0], 200)
        return a

    def test_seed_and_forecast(self):
        with store.connect() as c:
            for t in [
                "customers",
                "users",
                "products",
                "suppliers",
                "stock",
                "orders",
                "order_items",
                "payments",
                "order_events",
                "purchase_orders",
            ]:
                self.assertGreaterEqual(
                    c.execute("SELECT COUNT(*) FROM " + t).fetchone()[0], 20, t
                )
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])
            f = store.forecast(c, 1)
            self.assertEqual(len(f["history"]), 28)
            self.assertEqual(len(f["daily"]), 7)
            self.assertGreaterEqual(f["total"], 0)
        m = self.client("manager")
        self.assertIn("ordinary least squares", m.request("/forecast?product=2")[1])
        self.assertIn("Run forecast", m.request("/forecast")[1])

    def test_exam_forecast(self):
        from statistics import linear_regression

        with store.connect() as c:
            forecast = store.forecast(c, 1)
        slope, intercept = linear_regression(range(28), forecast["history"])
        expected = [max(0, intercept + slope * i) for i in range(28, 35)]
        page = self.client("manager").request("/forecast?product=1")[1]
        self.assertIn(f"{sum(expected):.1f} units", page)
        for day, value in enumerate(expected, 1):
            self.assertAlmostEqual(value, forecast["daily"][day - 1])
            self.assertIn(f"<td>{day}</td><td>{value:.2f}</td>", page)
        print(
            "Milk forecast, days 1-7:",
            [round(v, 2) for v in expected],
            "Total:",
            forecast["total"],
            "MAE:",
            round(forecast["mae"], 2),
        )

    def test_full_business_story(self):
        a = self.client("customer")
        m = self.client("manager")
        s = self.client("staff")
        for url in ["/shop", "/orders", "/cart"]:
            self.assertEqual(a.request(url)[0], 200)
        for url in ["/manager", "/crm", "/supply", "/inventory", "/staff", "/forecast"]:
            self.assertEqual(m.request(url)[0], 200)
        with store.connect() as c:
            old = store.metrics(c)
            self.assertEqual(
                c.execute("SELECT qty FROM stock WHERE product_id=1").fetchone()[0], 6
            )

        def alerts():
            code, page, _ = m.request("/supply")
            self.assertEqual(code, 200)
            return page.split("<h2>Low-stock alerts (", 1)[1].split("</section>", 1)[0]

        self.assertNotIn("Whole milk 1 L", alerts())
        self.assertEqual(a.request("/add", {"pid": 1})[0], 200)
        self.assertIn("558", a.request("/cart")[1])
        code, body, url = a.request("/checkout", {"address": "Test address"})
        self.assertEqual(code, 200)
        self.assertIn("Test payment approved", body)
        oid = int(re.search(r"id=(\d+)", url).group(1))
        with store.connect() as c:
            new = store.metrics(c)
            self.assertEqual(
                new,
                {
                    "revenue": old["revenue"] + 558,
                    "orders": old["orders"] + 1,
                    "units": old["units"] + 1,
                    "low": old["low"] + 1,
                },
            )
            self.assertEqual(
                c.execute("SELECT qty FROM stock WHERE product_id=1").fetchone()[0], 5
            )
            self.assertEqual(
                c.execute(
                    "SELECT amount FROM payments WHERE order_id=?", (oid,)
                ).fetchone()[0],
                558,
            )
            amounts = c.execute(
                "SELECT subtotal,discount,total FROM orders WHERE id=?", (oid,)
            ).fetchone()
            self.assertEqual(tuple(amounts), (620, 62, 558))
        dashboard = m.request("/manager")[1]
        self.assertEqual(
            re.findall(
                r'<div class="kpi"><small>[^<]+</small><strong>([^<]+)</strong>',
                dashboard,
            ),
            [
                app.M(new["revenue"]),
                str(new["orders"]),
                str(new["units"]),
                str(new["low"]),
            ],
        )
        print("Dashboard before:", old, "after:", new)
        self.assertRegex(alerts(), r"Whole milk 1 L(?:(?!</tr>).)*30 units")

        self.assertIn(app.M(new["revenue"]), m.request("/manager")[1])
        self.assertIn("#" + str(oid), m.request("/crm?customer=1")[1])
        self.assertIn("#" + str(oid), a.request("/orders")[1])
        self.assertEqual(a.request("/checkout", {"address": "Duplicate"})[0], 400)
        for expected in ["Packing", "Out for delivery", "Delivered"]:
            self.assertEqual(s.request("/advance", {"id": oid})[0], 200)
            self.assertIn(
                "Current status: " + expected, a.request("/order?id=" + str(oid))[1]
            )
        self.assertEqual(s.request("/advance", {"id": oid})[0], 400)
        self.assertEqual(m.request("/reorder", {"id": 1})[0], 200)
        self.assertEqual(m.request("/reorder", {"id": 1})[0], 400)
        with store.connect() as c:
            po = c.execute(
                "SELECT id FROM purchase_orders WHERE product_id=1 AND status='Ordered'"
            ).fetchone()[0]
        self.assertEqual(s.request("/receive", {"id": po})[0], 200)
        self.assertEqual(s.request("/receive", {"id": po})[0], 400)
        with store.connect() as c:
            self.assertEqual(
                c.execute("SELECT qty FROM stock WHERE product_id=1").fetchone()[0], 35
            )
            self.assertEqual(store.metrics(c)["low"], old["low"])
        self.assertNotIn("Whole milk 1 L", alerts())

    def test_roles_and_validation(self):
        a = self.client("customer")
        b = self.client("customer02")
        s = self.client("staff")
        m = self.client("manager")
        anon = Client(self.base)
        self.assertIn("/login", anon.request("/manager")[2])
        self.assertEqual(a.request("/manager")[0], 403)
        self.assertEqual(s.request("/crm")[0], 403)
        self.assertEqual(m.request("/cart")[0], 403)
        self.assertEqual(a.request("/reorder", {"id": 1})[0], 403)
        self.assertEqual(s.request("/reorder", {"id": 1})[0], 403)
        a.request("/add", {"pid": 1})
        self.assertEqual(a.request("/update_cart", {"pid": 1, "qty": 999})[0], 400)
        self.assertEqual(a.request("/checkout", {"address": ""})[0], 400)
        with store.connect() as c:
            c.execute("UPDATE stock SET qty=0 WHERE product_id=1")
            before = store.metrics(c)
        self.assertEqual(a.request("/checkout", {"address": "Test"})[0], 400)
        with store.connect() as c:
            self.assertEqual(store.metrics(c), before)
            oid = c.execute(
                "SELECT id FROM orders WHERE customer_id=1 LIMIT 1"
            ).fetchone()[0]
        self.assertEqual(b.request("/order?id=" + str(oid))[0], 404)
        a.csrf = "bad"
        self.assertEqual(a.request("/add", {"pid": 2})[0], 403)
        b.request("/add", {"pid": 2})
        self.assertIn("980", b.request("/cart")[1])
        _, _, u = b.request("/checkout", {"address": "Regular demo"})
        with store.connect() as c:
            self.assertEqual(
                c.execute(
                    "SELECT discount FROM orders WHERE id=?",
                    (int(re.search(r"id=(\d+)", u).group(1)),),
                ).fetchone()[0],
                0,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
