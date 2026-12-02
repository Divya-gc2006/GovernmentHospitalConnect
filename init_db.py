import sqlite3

conn = sqlite3.connect("hospitals.db")
c = conn.cursor()

c.executescript("""
DROP TABLE IF EXISTS blood_banks;
DROP TABLE IF EXISTS hospitals;
DROP TABLE IF EXISTS taluks;
DROP TABLE IF EXISTS districts;

CREATE TABLE districts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE taluks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    district_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    FOREIGN KEY (district_id) REFERENCES districts(id)
);

CREATE TABLE hospitals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT,                 -- District Hospital / Taluk Hospital / CHC / PHC
    taluk_id INTEGER NOT NULL,
    address TEXT,
    phone TEXT,
    specialities TEXT,         -- comma separated
    facilities TEXT,           -- comma separated
    timings TEXT,
    emergency_24x7 INTEGER DEFAULT 0,
    ambulance INTEGER DEFAULT 0,
    beds INTEGER,
    latitude REAL,
    longitude REAL,
    FOREIGN KEY (taluk_id) REFERENCES taluks(id)
);

CREATE TABLE blood_banks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT,                 -- Government / Charitable
    taluk_id INTEGER NOT NULL,
    attached_hospital TEXT,
    address TEXT,
    phone TEXT,
    timings TEXT,
    open_24x7 INTEGER DEFAULT 0,
    components TEXT,
    latitude REAL,
    longitude REAL,
    FOREIGN KEY (taluk_id) REFERENCES taluks(id)
);

""")

# ---- Districts & Taluks ----
data = {
    "Hassan": ["Alur", "Arkalgud", "Arsikere", "Belur", "Channarayapatna",
               "Hassan", "Holenarasipura", "Sakleshpur"],
    "Ramanagara": ["Channapatna", "Kanakapura", "Magadi", "Ramanagara", "Harohalli"],
}

for district, taluks in data.items():
    c.execute("INSERT INTO districts (name) VALUES (?)", (district,))
    did = c.lastrowid
    for t in taluks:
        c.execute("INSERT INTO taluks (district_id, name) VALUES (?, ?)", (did, t))

def taluk_id(name):
    return c.execute("SELECT id FROM taluks WHERE name = ?", (name,)).fetchone()[0]

# ---- SAMPLE hospitals (replace with verified real data) ----
hospitals = [  ]    

c.executemany("""
INSERT INTO hospitals
(name, type, taluk_id, address, phone, specialities, facilities, timings,
 emergency_24x7, ambulance, beds, latitude, longitude)
VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
""", hospitals)

conn.commit()
conn.close()
print("Database created successfully.")