CREATE TABLE IF NOT EXISTS vehicle (
    vin               TEXT PRIMARY KEY COLLATE NOCASE,
    manufacturer_name TEXT NOT NULL,
    description       TEXT NOT NULL,
    horse_power       INTEGER NOT NULL,
    model_name        TEXT NOT NULL,
    model_year        INTEGER NOT NULL,
    purchase_price    REAL NOT NULL,
    fuel_type         TEXT NOT NULL,
    color             TEXT NOT NULL
);
