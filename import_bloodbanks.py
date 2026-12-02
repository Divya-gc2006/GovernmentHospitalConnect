import csv
import sqlite3

conn = sqlite3.connect("hospitals.db")
c = conn.cursor()

def get_taluk_id(district, taluk):
    row = c.execute("""
        SELECT t.id FROM taluks t JOIN districts d ON t.district_id = d.id
        WHERE d.name = ? AND t.name = ?""", (district, taluk)).fetchone()
    return row[0] if row else None

def num(v, cast):
    return cast(v) if v and v.strip() else None

added = 0
with open("bloodbanks.csv", newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        tid = get_taluk_id(r["district"].strip(), r["taluk"].strip())
        if tid is None:
            print("SKIPPED (taluk not found):", r["name"], "-", r["taluk"])
            continue
        c.execute("""
            INSERT INTO blood_banks
            (name, type, taluk_id, attached_hospital, address, phone, timings,
             open_24x7, components, latitude, longitude)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (r["name"], r["type"], tid, r["attached_hospital"], r["address"],
             r["phone"], r["timings"], num(r["open_24x7"], int) or 0,
             r["components"], num(r["latitude"], float), num(r["longitude"], float)))
        added += 1

conn.commit()
conn.close()
print(f"Imported {added} blood banks.")