import sqlite3
from flask import (Flask, render_template, request, g, jsonify, abort,
                   session, redirect, url_for)
from translations import EN, KN, TERMS_KN

app = Flask(__name__)
app.secret_key = "gh-connect-k92mx7-hassan-2026"
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
app.config["TEMPLATES_AUTO_RELOAD"] = True

import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "hospitals.db")

KN_TO_EN = {v: k for k, v in TERMS_KN.items()}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.context_processor
def inject_i18n():
    lang = session.get("lang", "en")
    table = KN if lang == "kn" else EN

    def t(key, **kw):
        text = table.get(key) or EN.get(key, key)
        return text.format(**kw) if kw else text

    def tr(term):
        if not term:
            return term
        term = term.strip()
        return TERMS_KN.get(term, term) if lang == "kn" else term

    return dict(t=t, tr=tr, lang=lang)


@app.route("/lang/<code>")
def set_lang(code):
    if code in ("en", "kn"):
        session["lang"] = code
    return redirect(request.referrer or url_for("index"))


@app.route("/")
def index():
    db = get_db()
    districts = db.execute("SELECT * FROM districts ORDER BY name").fetchall()
    return render_template("index.html", districts=districts)


@app.route("/api/taluks/<int:district_id>")
def api_taluks(district_id):
    db = get_db()
    lang = session.get("lang", "en")
    rows = db.execute(
        "SELECT id, name FROM taluks WHERE district_id = ? ORDER BY name",
        (district_id,),
    ).fetchall()
    return jsonify([
        {"id": r["id"], "name": r["name"],
         "label": TERMS_KN.get(r["name"], r["name"]) if lang == "kn" else r["name"]}
        for r in rows
    ])


@app.route("/hospitals")
def hospitals():
    db = get_db()
    district_id = request.args.get("district", type=int)
    taluk_id = request.args.get("taluk", type=int)
    speciality = request.args.get("speciality", "").strip()
    speciality = KN_TO_EN.get(speciality, speciality)
    q = request.args.get("q", "").strip()
    emergency = request.args.get("emergency")

    sql = """
        SELECT h.*, t.name AS taluk, d.name AS district
        FROM hospitals h
        JOIN taluks t ON h.taluk_id = t.id
        JOIN districts d ON t.district_id = d.id
        WHERE 1=1
    """
    params = []
    if district_id:
        sql += " AND d.id = ?"
        params.append(district_id)
    if taluk_id:
        sql += " AND t.id = ?"
        params.append(taluk_id)
    if speciality:
        sql += " AND h.specialities LIKE ?"
        params.append(f"%{speciality}%")
    if q:
        sql += " AND h.name LIKE ?"
        params.append(f"%{q}%")
    if emergency:
        sql += " AND h.emergency_24x7 = 1"
    sql += " ORDER BY d.name, t.name, h.name"

    results = db.execute(sql, params).fetchall()
    districts = db.execute("SELECT * FROM districts ORDER BY name").fetchall()
    return render_template(
        "hospitals.html",
        hospitals=results,
        districts=districts,
        selected={"district": district_id, "taluk": taluk_id,
                  "speciality": speciality, "q": q, "emergency": emergency},
    )


@app.route("/hospital/<int:hospital_id>")
def detail(hospital_id):
    db = get_db()
    h = db.execute("""
        SELECT h.*, t.name AS taluk, d.name AS district
        FROM hospitals h
        JOIN taluks t ON h.taluk_id = t.id
        JOIN districts d ON t.district_id = d.id
        WHERE h.id = ?
    """, (hospital_id,)).fetchone()
    if h is None:
        abort(404)
    return render_template("detail.html", h=h)


@app.route("/bloodbanks")
def bloodbanks():
    db = get_db()
    district_id = request.args.get("district", type=int)
    taluk_id = request.args.get("taluk", type=int)
    btype = request.args.get("btype", "").strip()
    q = request.args.get("q", "").strip()

    sql = """
        SELECT b.*, t.name AS taluk, d.name AS district
        FROM blood_banks b
        JOIN taluks t ON b.taluk_id = t.id
        JOIN districts d ON t.district_id = d.id
        WHERE 1=1
    """
    params = []
    if district_id:
        sql += " AND d.id = ?"
        params.append(district_id)
    if taluk_id:
        sql += " AND t.id = ?"
        params.append(taluk_id)
    if btype:
        sql += " AND b.type = ?"
        params.append(btype)
    if q:
        sql += " AND (b.name LIKE ? OR b.attached_hospital LIKE ?)"
        params += [f"%{q}%", f"%{q}%"]
    sql += " ORDER BY d.name, t.name, b.name"

    results = db.execute(sql, params).fetchall()
    districts = db.execute("SELECT * FROM districts ORDER BY name").fetchall()
    return render_template(
        "bloodbanks.html",
        banks=results,
        districts=districts,
        types=["Government", "Charitable"],
        selected={"district": district_id, "taluk": taluk_id,
                  "btype": btype, "q": q},
    )


if __name__ == "__main__":
    app.run(debug=True)