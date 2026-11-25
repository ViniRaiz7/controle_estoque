import sqlite3

from conftest import create_product


def get_product(client, sku="TEC-001"):
    with sqlite3.connect(client.app.state.database) as db:
        db.row_factory = sqlite3.Row
        return db.execute("SELECT * FROM products WHERE sku = ?", (sku,)).fetchone()


def test_dashboard_requires_login(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 303
    assert "/login" in response.headers["location"]


def test_login_with_valid_credentials(client):
    response = client.post(
        "/login", data={"username": "admin", "password": "Admin@123"}, follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Estoque de produtos" in response.content


def test_login_rejects_invalid_password(client):
    response = client.post("/login", data={"username": "admin", "password": "errada"})
    assert response.status_code == 401
    assert "Usuário ou senha inválidos." in response.text


def test_create_product_with_valid_data(logged_client):
    response = create_product(logged_client)
    product = get_product(logged_client)
    assert response.status_code == 200
    assert product is not None
    assert product["quantity"] == 10
    assert product["price"] == 79.90


def test_create_product_accepts_zero_price_and_zero_stock(logged_client):
    response = create_product(logged_client, sku="ZERO-001", price="0", quantity="0", min_stock="0")
    product = get_product(logged_client, "ZERO-001")
    assert response.status_code == 200
    assert product is not None
    assert product["price"] == 0
    assert product["quantity"] == 0


def test_create_product_rejects_negative_price(logged_client):
    response = logged_client.post(
        "/products/new",
        data={"name": "Mouse", "sku": "MOU-001", "category": "Acessórios", "price": "-1", "quantity": "2", "min_stock": "1"},
    )
    assert response.status_code == 400
    assert "O preço deve ser um número maior ou igual a zero." in response.text
    assert get_product(logged_client, "MOU-001") is None


def test_create_product_rejects_duplicate_sku(logged_client):
    create_product(logged_client)
    response = create_product(logged_client, name="Outro teclado")
    assert response.status_code == 400
    assert "Já existe um produto cadastrado com esse SKU." in response.text


def test_create_product_rejects_fractional_quantity(logged_client):
    response = logged_client.post(
        "/products/new",
        data={"name": "Cabo", "sku": "CAB-001", "category": "Acessórios", "price": "10", "quantity": "1.5", "min_stock": "0"},
    )
    assert response.status_code == 400
    assert "A quantidade deve ser um número inteiro" in response.text


def test_edit_product_updates_data(logged_client, product_id):
    response = logged_client.post(
        f"/products/{product_id}/edit",
        data={"name": "Teclado Mecânico", "sku": "TEC-001", "category": "Informática", "price": "129.90", "quantity": "12", "min_stock": "3"},
        follow_redirects=True,
    )
    product = get_product(logged_client)
    assert response.status_code == 200
    assert product["name"] == "Teclado Mecânico"
    assert product["quantity"] == 12


def test_delete_product_removes_item(logged_client, product_id):
    response = logged_client.post(f"/products/{product_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert get_product(logged_client) is None


def test_stock_entry_increases_quantity_and_creates_history(logged_client, product_id, app):
    response = logged_client.post(
        f"/products/{product_id}/movement",
        data={"movement_type": "entrada", "quantity": "5"},
        follow_redirects=True,
    )
    product = get_product(logged_client)
    with sqlite3.connect(app.state.database) as db:
        movement = db.execute("SELECT movement_type, quantity FROM stock_movements WHERE product_id = ?", (product_id,)).fetchone()
    assert response.status_code == 200
    assert product["quantity"] == 15
    assert movement == ("entrada", 5)


def test_stock_exit_decreases_quantity(logged_client, product_id):
    response = logged_client.post(
        f"/products/{product_id}/movement",
        data={"movement_type": "saida", "quantity": "4"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert get_product(logged_client)["quantity"] == 6


def test_stock_exit_cannot_exceed_available_quantity(logged_client, product_id):
    response = logged_client.post(
        f"/products/{product_id}/movement",
        data={"movement_type": "saida", "quantity": "11"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Saída não permitida" in response.text
    assert get_product(logged_client)["quantity"] == 10


def test_stock_movement_rejects_zero_quantity(logged_client, product_id):
    response = logged_client.post(
        f"/products/{product_id}/movement",
        data={"movement_type": "entrada", "quantity": "0"},
        follow_redirects=True,
    )
    assert "A quantidade da movimentação deve ser um inteiro maior que zero." in response.text
    assert get_product(logged_client)["quantity"] == 10


def test_search_filters_by_name_or_sku(logged_client):
    create_product(logged_client)
    create_product(logged_client, name="Monitor", sku="MON-001", category="Vídeo")
    response = logged_client.get("/?q=MON-001")
    assert "Monitor" in response.text
    assert "Teclado USB" not in response.text


def test_product_history_page_displays_movements(logged_client, product_id):
    logged_client.post(
        f"/products/{product_id}/movement",
        data={"movement_type": "entrada", "quantity": "2"},
    )
    response = logged_client.get(f"/products/{product_id}/history")
    assert response.status_code == 200
    assert "Histórico de movimentações" in response.text
    assert "Entrada" in response.text


def test_create_product_rejects_price_with_more_than_two_decimal_places(logged_client):
    response = create_product(logged_client, sku="PREC-003", price="10.999")
    assert response.status_code == 400
    assert "O preço deve ter no máximo duas casas decimais." in response.text
    assert get_product(logged_client, "PREC-003") is None


def test_product_data_persists_after_app_restart(logged_client, app):
    from fastapi.testclient import TestClient
    from app import create_app

    create_product(logged_client, sku="PERS-001", name="Produto persistente")
    restarted_app = create_app({"SECRET_KEY": "restart-test-key", "DATABASE": app.state.database})
    with TestClient(restarted_app) as restarted_client:
        restarted_client.post("/login", data={"username": "admin", "password": "Admin@123"})
        response = restarted_client.get("/?q=PERS-001")
        assert response.status_code == 200
        assert "Produto persistente" in response.text


def test_responsive_stylesheet_is_served(client):
    response = client.get("/static/style.css")
    assert response.status_code == 200
    assert "@media(max-width:760px)" in response.text
