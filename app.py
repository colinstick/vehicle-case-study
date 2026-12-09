import os
import re
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
app.config["DB_PATH"] = os.environ.get("DB_PATH", "vehicles.db")

STRING_FIELDS = ["manufacturer_name", "description", "model_name", "fuel_type", "color"]
FIELDS = ["vin", "manufacturer_name", "description", "horse_power",
          "model_name", "model_year", "purchase_price", "fuel_type", "color"]


def get_db():
    db = sqlite3.connect(app.config["DB_PATH"])
    db.row_factory = sqlite3.Row
    with open(os.path.join(os.path.dirname(__file__), "schema.sql")) as f:
        db.executescript(f.read())
    return db


def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)

def is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validate(v):
    # Returns a dict of {field: error message}
    errors = {}

    if not (isinstance(v.get("vin"), str) and re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", v["vin"], re.I)):
        errors["vin"] = "must be 17 letters/digits (no I, O, Q)"

    # reject non real fuel types
    if(v["fuel_type"].lower() not in ["gasoline", "diesel", "electric", "hybrid"]):
        errors["fuel_type"] = "must be a valid fuel type (Gasoline, Disel, Electric, Hybrid)"


    for f in STRING_FIELDS:
        if not (isinstance(v.get(f), str) and v[f].strip()):
            errors[f] = "must be a non-empty string"

    if not (is_int(v.get("horse_power")) and v["horse_power"] > 0):
        errors["horse_power"] = "must be a positive integer"

    if not (is_int(v.get("model_year")) and 1886 <= v["model_year"] <= 2100):
        errors["model_year"] = "must be an integer between 1886 and 2100"

    p = v.get("purchase_price")
    if not (is_number(p) and p >= 0 and abs(p * 100 - round(p * 100)) < 1e-6):
        errors["purchase_price"] = "must be a number >= 0 with at most 2 decimals"

    return errors


def read_body():
    # returns the JSON object from the request, or None if it can't be parsed
    body = request.get_json(force=True, silent=True)
    return body if isinstance(body, dict) else None


def bad_request():
    return jsonify(error="Request body is not a valid JSON object"), 400


def invalid(errors):
    return jsonify(errors=errors), 422


def not_found():
    return jsonify(error="Vehicle not found"), 404


def get_vehicle(db, vin):
    row = db.execute("SELECT * FROM vehicle WHERE vin = ?", (vin,)).fetchone()
    return dict(row) if row else None


@app.get("/vehicle")
def list_vehicles():
    db = get_db()

    ft = request.args.get("fuel_type", type=str)

    if ft is None:
        rows = db.execute("SELECT * FROM vehicle ORDER BY vin").fetchall()
    else:
        rows = db.execute("SELECT * FROM vehicle WHERE fuel_type = ? ORDER BY vin", (ft,)).fetchall()
    return jsonify([dict(r) for r in rows]), 200


@app.post("/vehicle")
def create_vehicle():
    body = read_body()

    if body is None:
        return bad_request()
    
    errors = validate(body)

    if errors:
        return invalid(errors)
    
    db = get_db()
    if get_vehicle(db, body["vin"]):
        return invalid({"vin": "a vehicle with this VIN already exists!"})
    
    db.execute(f"INSERT INTO vehicle ({', '.join(FIELDS)}) VALUES ({', '.join('?' * len(FIELDS))})",
               [body[f] for f in FIELDS])
    
    db.commit()
    return jsonify(get_vehicle(db, body["vin"])), 201


@app.get("/vehicle/<vin>")
def get_one(vin):
    vehicle = get_vehicle(get_db(), vin)
    return (jsonify(vehicle), 200) if vehicle else not_found()


@app.put("/vehicle/<vin>")
def update_vehicle(vin):
    body = read_body()
    if body is None:
        return bad_request()
    
    db = get_db()
    existing = get_vehicle(db, vin)

    if not existing:
        return not_found()
    
    body["vin"] = existing["vin"]

    errors = validate(body)
    if errors:
        return invalid(errors)
    
    sets = ", ".join(f"{f} = ?" for f in FIELDS if f != "vin")

    db.execute(f"UPDATE vehicle SET {sets} WHERE vin = ?",
               [body[f] for f in FIELDS if f != "vin"] + [vin])
    db.commit()
    return jsonify(get_vehicle(db, vin)), 200


@app.delete("/vehicle/<vin>")
def delete_vehicle(vin):
    db = get_db()
    if not get_vehicle(db, vin):
        return not_found()
    db.execute("DELETE FROM vehicle WHERE vin = ?", (vin,))
    db.commit()
    return "", 204


if __name__ == "__main__":
    app.run(port=3000)
