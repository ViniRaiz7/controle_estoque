import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.fixture()
def app(tmp_path):
    database = tmp_path / "test_estoque.sqlite3"
    return create_app({"SECRET_KEY": "test-secret-key", "DATABASE": str(database)})


@pytest.fixture()
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def logged_client(client):
    client.post("/login", data={"username": "admin", "password": "Admin@123"})
    return client


def create_product(client, **overrides):
    data = {
        "name": "Teclado USB",
        "sku": "TEC-001",
        "category": "Informática",
        "price": "79.90",
        "quantity": "10",
        "min_stock": "2",
    }
    data.update(overrides)
    return client.post("/products/new", data=data, follow_redirects=True)


@pytest.fixture()
def product_id(logged_client, app):
    create_product(logged_client)
    with sqlite3.connect(app.state.database) as db:
        row = db.execute("SELECT id FROM products WHERE sku = 'TEC-001'").fetchone()
    return row[0]
