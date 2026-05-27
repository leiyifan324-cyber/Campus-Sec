from __future__ import annotations

import os
import secrets
import sqlite3
from contextlib import closing
from functools import wraps
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from markupsafe import Markup
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "campus_market.db"


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("CAMPUSSEC_SECRET_KEY", secrets.token_hex(32)),
        DATABASE=str(DB_PATH),
    )
    if test_config:
        app.config.update(test_config)

    @app.before_request
    def localhost_only() -> None:
        if request.remote_addr not in {"127.0.0.1", "::1", None}:
            abort(403, description="This training lab only accepts local requests.")

    def get_db() -> sqlite3.Connection:
        db = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row
        return db

    def reset_db() -> None:
        db_file = Path(app.config["DATABASE"])
        db_file.parent.mkdir(parents=True, exist_ok=True)
        with closing(get_db()) as db:
            db.executescript(
                """
                DROP TABLE IF EXISTS users;
                DROP TABLE IF EXISTS products;
                DROP TABLE IF EXISTS orders;

                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    display_name TEXT NOT NULL,
                    role TEXT NOT NULL
                );
                CREATE TABLE products (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    seller TEXT NOT NULL
                );
                CREATE TABLE orders (
                    id INTEGER PRIMARY KEY,
                    owner_id INTEGER NOT NULL,
                    item TEXT NOT NULL,
                    address TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    FOREIGN KEY (owner_id) REFERENCES users (id)
                );
                """
            )
            users = [
                (1, "alice", generate_password_hash("alice123"), "Alice Zhang", "student"),
                (2, "bob", generate_password_hash("bob123"), "Bob Li", "student"),
                (3, "admin", generate_password_hash("admin123"), "Lab Admin", "admin"),
            ]
            products = [
                (1, "二手路由器", "可用于家庭网络实验", "alice"),
                (2, "网络安全教材", "Web 安全基础入门", "bob"),
                (3, "管理员巡检终端", "internal asset - admin only", "admin"),
            ]
            orders = [
                (1001, 1, "二手路由器", "东区宿舍 3-201", "13800000001"),
                (1002, 2, "网络安全教材", "西区宿舍 5-410", "13800000002"),
            ]
            db.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?)", users)
            db.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", products)
            db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)
            db.commit()

    def login_required(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                flash("请先使用演示账号登录。", "warning")
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapped_view

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/reset", methods=["POST"])
    def reset():
        reset_db()
        session.clear()
        flash("实验数据已恢复到初始状态。", "success")
        return redirect(url_for("index"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username", "")
            password = request.form.get("password", "")
            with closing(get_db()) as db:
                user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
                session["display_name"] = user["display_name"]
                flash(f"已登录：{user['display_name']}", "success")
                return redirect(url_for("index"))
            flash("账号或密码错误。", "danger")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.route("/lab/sqli/search")
    def sqli_search():
        keyword = request.args.get("q", "")
        mode = request.args.get("mode", "vulnerable")
        results = []
        statement = ""
        if keyword:
            with closing(get_db()) as db:
                if mode == "secure":
                    statement = (
                        "SELECT id, name, description, seller FROM products "
                        "WHERE name LIKE ? OR description LIKE ?"
                    )
                    like = f"%{keyword}%"
                    results = db.execute(
                        "SELECT id, name, description, seller FROM products "
                        "WHERE name LIKE ? OR description LIKE ?",
                        (like, like),
                    ).fetchall()
                else:
                    statement = (
                        "SELECT id, name, description, seller FROM products WHERE name LIKE '%"
                        + keyword
                        + "%' OR description LIKE '%"
                        + keyword
                        + "%'"
                    )
                    try:
                        results = db.execute(statement).fetchall()
                    except sqlite3.Error as exc:
                        flash(f"数据库报错：{exc}", "danger")
        return render_template(
            "sqli.html", keyword=keyword, mode=mode, results=results, statement=statement
        )

    @app.route("/lab/xss/feedback", methods=["GET", "POST"])
    def xss_feedback():
        mode = request.values.get("mode", "vulnerable")
        message = request.form.get("message", "")
        rendered_message = Markup(message) if mode == "vulnerable" else message
        return render_template(
            "xss.html", mode=mode, message=message, rendered_message=rendered_message
        )

    @app.route("/lab/idor/order/<int:order_id>")
    @login_required
    def idor_order(order_id: int):
        mode = request.args.get("mode", "vulnerable")
        with closing(get_db()) as db:
            order = db.execute(
                "SELECT orders.*, users.display_name FROM orders "
                "JOIN users ON users.id = orders.owner_id WHERE orders.id = ?",
                (order_id,),
            ).fetchone()
        if not order:
            abort(404)
        if mode == "secure" and order["owner_id"] != session["user_id"]:
            abort(403, description="安全模式已拦截：当前账号无权查看该订单。")
        return render_template("idor.html", mode=mode, order=order)

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("error.html", code=403, message=error.description), 403

    @app.errorhandler(404)
    def missing(error):
        return render_template("error.html", code=404, message="页面或数据不存在。"), 404

    app.reset_db = reset_db  # type: ignore[attr-defined]
    return app


app = create_app()

if __name__ == "__main__":
    app.reset_db()  # type: ignore[attr-defined]
    print("Local training lab: http://127.0.0.1:5000")
    print("Only test this intentionally vulnerable application on your own machine.")
    app.run(host="127.0.0.1", port=5000, debug=False)
