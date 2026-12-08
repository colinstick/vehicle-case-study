# Vehicle Service

A small REST API for managing vehicles. Python + Flask + SQLite.

## Setup and run
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
The API runs at http://localhost:3000. The database file (`vehicles.db`) and table are created automatically.

## Run tests
```bash
pytest
```

## Endpoints
| Method | Path | Success | Description |
|---|---|---|---|
| GET | /vehicle | 200 | All vehicles |
| POST | /vehicle | 201 | Create a vehicle, returns it |
| GET | /vehicle/{vin} | 200 | One vehicle |
| PUT | /vehicle/{vin} | 200 | Update a vehicle, returns it |
| DELETE | /vehicle/{vin} | 204 | Delete a vehicle |

## Vehicle JSON
```json
{
  "vin": "1HGCM82633A004352",
  "manufacturer_name": "Honda",
  "description": "Sedan",
  "horse_power": 240,
  "model_name": "Accord",
  "model_year": 2003,
  "purchase_price": 15999.99,
  "fuel_type": "Gasoline"
}
```

## Errors
- **400 Bad Request** - body isn't valid JSON (or isn't a JSON object): `{"error": "..."}`
- **422 Unprocessable Entity** - valid JSON but invalid values (null/wrong type/out of range, or duplicate VIN):
  `{"errors": {"horse_power": "must be a positive integer"}}`
- **404 Not Found** - no vehicle with that VIN (GET/PUT/DELETE)

## Notes / design decisions
- The VIN is the unique identifier. It is the table's primary key with `COLLATE NOCASE`, so uniqueness and lookups ignore case.
- VIN must be 17 letters/digits, excluding I, O, Q.
- On PUT, the VIN in the URL is used; the VIN can't be changed.
- A duplicate VIN on POST returns 422.
- SQLite was chosen to keep setup to zero. Prices are stored as REAL.

## Files
- `app.py` - the API (routes + validation + SQL)
- `schema.sql` - the table definition
- `test_app.py` - tests
