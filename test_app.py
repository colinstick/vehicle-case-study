import pytest

import app as app_module

VEHICLE = {
    "vin": "1HGCM82633A004352",
    "manufacturer_name": "Honda",
    "description": "Sedan",
    "horse_power": 240,
    "model_name": "Accord",
    "model_year": 2003,
    "purchase_price": 15999.99,
    "fuel_type": "Gasoline",
    "color": "red"
}


@pytest.fixture
def client(tmp_path):
    app_module.app.config["DB_PATH"] = str(tmp_path / "test.db")
    return app_module.app.test_client()


def test_create_and_get(client):
    r = client.post("/vehicle", json=VEHICLE)
    assert r.status_code == 201
    assert r.get_json() == VEHICLE
    assert client.get("/vehicle/1HGCM82633A004352").get_json() == VEHICLE


def test_list(client):
    assert client.get("/vehicle").get_json() == []
    client.post("/vehicle", json=VEHICLE)
    assert len(client.get("/vehicle").get_json()) == 1


def test_vin_lookup_is_case_insensitive(client):
    client.post("/vehicle", json=VEHICLE)
    assert client.get("/vehicle/1hgcm82633a004352").status_code == 200


def test_duplicate_vin_case_insensitive(client):
    client.post("/vehicle", json=VEHICLE)
    r = client.post("/vehicle", json={**VEHICLE, "vin": VEHICLE["vin"].lower()})
    assert r.status_code == 422


def test_update(client):
    client.post("/vehicle", json=VEHICLE)
    r = client.put("/vehicle/1HGCM82633A004352", json={**VEHICLE, "horse_power": 300})
    assert r.status_code == 200
    assert r.get_json()["horse_power"] == 300


def test_delete(client):
    client.post("/vehicle", json=VEHICLE)
    assert client.delete("/vehicle/1HGCM82633A004352").status_code == 204
    assert client.get("/vehicle/1HGCM82633A004352").status_code == 404


def test_not_found(client):
    assert client.get("/vehicle/NOPE").status_code == 404
    assert client.put("/vehicle/NOPE", json=VEHICLE).status_code == 404
    assert client.delete("/vehicle/NOPE").status_code == 404


def test_bad_json_is_400(client):
    r = client.post("/vehicle", data="{bad", content_type="application/json")
    assert r.status_code == 400
    assert "error" in r.get_json()


def test_non_object_json_is_400(client):
    assert client.post("/vehicle", json=[1, 2]).status_code == 400


def test_invalid_fields_are_422(client):
    r = client.post("/vehicle", json={**VEHICLE, "horse_power": "240", "model_name": None})
    assert r.status_code == 422
    errors = r.get_json()["errors"]
    assert "horse_power" in errors and "model_name" in errors


def test_bad_vin_and_price_are_422(client):
    r = client.post("/vehicle", json={**VEHICLE, "vin": "TOOSHORT", "purchase_price": 1.234})
    assert r.status_code == 422
    assert set(r.get_json()["errors"]) == {"vin", "purchase_price"}


def test_put_invalid_is_422(client):
    client.post("/vehicle", json=VEHICLE)
    r = client.put("/vehicle/1HGCM82633A004352", json={**VEHICLE, "model_year": 1800})
    assert r.status_code == 422

def test_chopped_fuel_type(client):
    r = client.post("/vehicle", json={**VEHICLE, "fuel_type": "Diesel"})
    assert r.status_code == 201
    r = client.post("/vehicle", json={**VEHICLE, "fuel_type": "Magic"})
    assert r.status_code == 422

def test_filter_by_fuel(client):
    r1 = client.post("/vehicle", json={**VEHICLE, "fuel_type": "Diesel"})
    r2 = client.post("/vehicle", json={**VEHICLE, "fuel_type": "Electric", "vin": "AAAAA82633A004352"})
    r3 = client.post("/vehicle", json={**VEHICLE, "fuel_type": "Diesel", "vin": "BBBBB82633A004352"})

    assert r1.status_code == 201 and r2.status_code == 201 and r3.status_code == 201

    rx = client.get("/vehicle")
    assert len(rx.get_json()) == 3
    

    rx = client.get("/vehicle?fuel_type=Diesel")
    assert len(rx.get_json()) == 2
    rx = client.get("/vehicle?fuel_type=notreal")
    assert len(rx.get_json()) == 0 and rx.status_code == 200
    rx = client.get("/vehicle?fuel_type=Electric")
    assert len(rx.get_json()) == 1
    rx = client.get("/vehicle?fuel_type=Hybrid")
    assert len(rx.get_json()) == 0
