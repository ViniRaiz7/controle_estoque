from __future__ import annotations

import os
import sqlite3
import hashlib
import hmac
import secrets
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.templating import Jinja2Templates


def generate_password_hash(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("ascii"), 260_000)
    return f"pbkdf2_sha256$260000${salt}${digest.hex()}"


def check_password_hash(stored: str, password: str) -> bool:
    try:
        algorithm, iterations, salt, expected = stored.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("ascii"), int(iterations))
        return hmac.compare_digest(digest.hex(), expected)
    except (ValueError, TypeError):
        return False


def create_app(test_config: dict | None = None) -> FastAPI:
    config: dict[str, Any] = {
        "SECRET_KEY": os.environ.get("SECRET_KEY", "troque-esta-chave-em-producao"),
        "DATABASE": os.environ.get("DATABASE_PATH", str(Path(__file__).resolve().parent.parent / "instance" / "estoque.sqlite3")),
    }
    if test_config:
        config.update(test_config)

    database_path = Path(config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)
    app = FastAPI(title="Estoque Fácil", version="1.0.0")
    templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent / "templates"))
    app.mount("/static", StaticFiles(directory=str(Path(__file__).resolve().parent / "static")), name="static")

    def get_db() -> sqlite3.Connection:
        db = sqlite3.connect(str(database_path))
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def init_db() -> None:
        db = get_db()
        try:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    sku TEXT NOT NULL UNIQUE,
                    category TEXT NOT NULL DEFAULT '',
                    price REAL NOT NULL CHECK(price >= 0),
                    quantity INTEGER NOT NULL CHECK(quantity >= 0),
                    min_stock INTEGER NOT NULL DEFAULT 0 CHECK(min_stock >= 0),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS stock_movements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    movement_type TEXT NOT NULL CHECK(movement_type IN ('entrada', 'saida')),
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
                );
                """
            )
            exists = db.execute("SELECT id FROM users WHERE username = ?", ("admin",)).fetchone()
            if exists is None:
                db.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    ("admin", generate_password_hash("Admin@123")),
                )
            db.commit()
        finally:
            db.close()

    init_db()
    app.state.database = str(database_path)

    def flash(request: Request, message: str, category: str = "success") -> None:
        request.session.setdefault("_flashes", []).append((category, message))

    def render(request: Request, template: str, context: dict | None = None, status_code: int = 200) -> HTMLResponse:
        flashes = request.session.pop("_flashes", [])
        page_context = {
            "request": request,
            "session": request.session,
            "get_flashed_messages": lambda with_categories=False: flashes if with_categories else [m for _, m in flashes],
        }
        if context:
            page_context.update(context)
        return templates.TemplateResponse(request=request, name=template, context=page_context, status_code=status_code)

    def validate_product(form) -> tuple[dict | None, list[str]]:
        errors: list[str] = []
        name = str(form.get("name", "")).strip()
        sku = str(form.get("sku", "")).strip().upper()
        category = str(form.get("category", "")).strip()
        price_text = str(form.get("price", "")).strip().replace(",", ".")
        quantity_text = str(form.get("quantity", "")).strip()
        min_stock_text = str(form.get("min_stock", "0")).strip()

        if not name or len(name) > 100:
            errors.append("Informe um nome com até 100 caracteres.")
        if not sku or len(sku) > 30:
            errors.append("Informe um código SKU com até 30 caracteres.")
        try:
            price_decimal = Decimal(price_text)
            if not price_decimal.is_finite() or price_decimal < 0:
                raise ValueError
            if price_decimal.as_tuple().exponent < -2:
                errors.append("O preço deve ter no máximo duas casas decimais.")
            price = float(price_decimal)
        except (TypeError, ValueError, InvalidOperation):
            errors.append("O preço deve ser um número maior ou igual a zero.")
            price = 0.0
        try:
            quantity = int(quantity_text)
            if quantity < 0:
                raise ValueError
        except (TypeError, ValueError):
            errors.append("A quantidade deve ser um número inteiro maior ou igual a zero.")
            quantity = 0
        try:
            min_stock = int(min_stock_text)
            if min_stock < 0:
                raise ValueError
        except (TypeError, ValueError):
            errors.append("O estoque mínimo deve ser um inteiro maior ou igual a zero.")
            min_stock = 0
        if len(category) > 60:
            errors.append("A categoria deve ter até 60 caracteres.")
        if errors:
            return None, errors
        return {"name": name, "sku": sku, "category": category, "price": price, "quantity": quantity, "min_stock": min_stock}, []

    @app.middleware("http")
    async def protect_pages(request: Request, call_next):
        public_paths = {"/login", "/openapi.json", "/docs", "/redoc"}
        if request.url.path not in public_paths and not request.url.path.startswith("/static/"):
            if not request.session.get("user_id"):
                next_path = request.url.path
                return RedirectResponse(url=f"/login?next={next_path}", status_code=303)
        return await call_next(request)

    app.add_middleware(SessionMiddleware, secret_key=config["SECRET_KEY"], same_site="lax", https_only=False)

    @app.get("/login", response_class=HTMLResponse, name="login")
    async def login_page(request: Request):
        if request.session.get("user_id"):
            return RedirectResponse(url="/", status_code=303)
        return render(request, "login.html")

    @app.post("/login", response_class=HTMLResponse, name="login_submit")
    async def login_submit(request: Request):
        form = await request.form()
        username = str(form.get("username", "")).strip()
        password = str(form.get("password", ""))
        db = get_db()
        try:
            user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        finally:
            db.close()
        if user is None or not check_password_hash(user["password_hash"], password):
            flash(request, "Usuário ou senha inválidos.", "error")
            return render(request, "login.html", status_code=401)
        request.session.clear()
        request.session["user_id"] = user["id"]
        request.session["username"] = user["username"]
        return RedirectResponse(url="/", status_code=303)

    @app.post("/logout", name="logout")
    async def logout(request: Request):
        request.session.clear()
        return RedirectResponse(url="/login", status_code=303)

    @app.get("/", response_class=HTMLResponse, name="dashboard")
    async def dashboard(request: Request, q: str = ""):
        search = q.strip()
        db = get_db()
        try:
            if search:
                products = db.execute(
                    "SELECT * FROM products WHERE name LIKE ? OR sku LIKE ? ORDER BY name COLLATE NOCASE",
                    (f"%{search}%", f"%{search.upper()}%"),
                ).fetchall()
            else:
                products = db.execute("SELECT * FROM products ORDER BY name COLLATE NOCASE").fetchall()
            summary = db.execute(
                """SELECT COUNT(*) AS total, COALESCE(SUM(quantity), 0) AS units,
                   COALESCE(SUM(CASE WHEN quantity <= min_stock THEN 1 ELSE 0 END), 0) AS low_stock
                   FROM products"""
            ).fetchone()
        finally:
            db.close()
        return render(request, "dashboard.html", {"products": products, "search": search, "summary": summary})

    @app.get("/products/new", response_class=HTMLResponse, name="create_product")
    async def create_product_page(request: Request):
        return render(request, "product_form.html", {"product": {}, "errors": [], "title": "Novo produto"})

    @app.post("/products/new", response_class=HTMLResponse, name="create_product_submit")
    async def create_product_submit(request: Request):
        form = await request.form()
        data, errors = validate_product(form)
        db = get_db()
        try:
            if data:
                try:
                    db.execute(
                        "INSERT INTO products (name, sku, category, price, quantity, min_stock) VALUES (:name, :sku, :category, :price, :quantity, :min_stock)",
                        data,
                    )
                    db.commit()
                    flash(request, "Produto cadastrado com sucesso.")
                    return RedirectResponse(url="/", status_code=303)
                except sqlite3.IntegrityError:
                    db.rollback()
                    errors.append("Já existe um produto cadastrado com esse SKU.")
        finally:
            db.close()
        return render(request, "product_form.html", {"product": dict(form), "errors": errors, "title": "Novo produto"}, 400)

    @app.get("/products/{product_id}/edit", response_class=HTMLResponse, name="edit_product")
    async def edit_product_page(request: Request, product_id: int):
        db = get_db()
        try:
            product = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        finally:
            db.close()
        if product is None:
            return Response(status_code=404)
        return render(request, "product_form.html", {"product": dict(product), "errors": [], "title": "Editar produto"})

    @app.post("/products/{product_id}/edit", response_class=HTMLResponse, name="edit_product_submit")
    async def edit_product_submit(request: Request, product_id: int):
        form = await request.form()
        data, errors = validate_product(form)
        db = get_db()
        try:
            current = db.execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone()
            if current is None:
                return Response(status_code=404)
            if data:
                try:
                    db.execute(
                        "UPDATE products SET name=:name, sku=:sku, category=:category, price=:price, quantity=:quantity, min_stock=:min_stock WHERE id=:id",
                        {**data, "id": product_id},
                    )
                    db.commit()
                    flash(request, "Produto atualizado com sucesso.")
                    return RedirectResponse(url="/", status_code=303)
                except sqlite3.IntegrityError:
                    db.rollback()
                    errors.append("Já existe outro produto cadastrado com esse SKU.")
        finally:
            db.close()
        return render(request, "product_form.html", {"product": dict(form), "errors": errors, "title": "Editar produto"}, 400)

    @app.post("/products/{product_id}/delete", name="delete_product")
    async def delete_product(request: Request, product_id: int):
        db = get_db()
        try:
            row = db.execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone()
            if row is None:
                return Response(status_code=404)
            db.execute("DELETE FROM products WHERE id = ?", (product_id,))
            db.commit()
        finally:
            db.close()
        flash(request, "Produto excluído com sucesso.")
        return RedirectResponse(url="/", status_code=303)

    @app.post("/products/{product_id}/movement", name="stock_movement")
    async def stock_movement(request: Request, product_id: int):
        form = await request.form()
        movement_type = str(form.get("movement_type", "")).strip().lower()
        quantity_text = str(form.get("quantity", "")).strip()
        errors: list[str] = []
        try:
            quantity = int(quantity_text)
            if quantity <= 0:
                raise ValueError
        except (TypeError, ValueError):
            quantity = 0
            errors.append("A quantidade da movimentação deve ser um inteiro maior que zero.")
        if movement_type not in {"entrada", "saida"}:
            errors.append("Selecione uma movimentação válida: entrada ou saída.")

        db = get_db()
        try:
            product = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            if product is None:
                return Response(status_code=404)
            if movement_type == "saida" and quantity > product["quantity"]:
                errors.append("Saída não permitida: quantidade maior que o estoque disponível.")
            if errors:
                for error in errors:
                    flash(request, error, "error")
                return RedirectResponse(url="/", status_code=303)
            new_quantity = product["quantity"] + quantity if movement_type == "entrada" else product["quantity"] - quantity
            db.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_quantity, product_id))
            db.execute("INSERT INTO stock_movements (product_id, movement_type, quantity) VALUES (?, ?, ?)", (product_id, movement_type, quantity))
            db.commit()
        finally:
            db.close()
        flash(request, "Movimentação registrada com sucesso.")
        return RedirectResponse(url="/", status_code=303)

    @app.get("/products/{product_id}/history", response_class=HTMLResponse, name="product_history")
    async def product_history(request: Request, product_id: int):
        db = get_db()
        try:
            product = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            if product is None:
                return Response(status_code=404)
            movements = db.execute("SELECT * FROM stock_movements WHERE product_id = ? ORDER BY id DESC", (product_id,)).fetchall()
        finally:
            db.close()
        return render(request, "history.html", {"product": product, "movements": movements})

    return app
