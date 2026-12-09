"""QuickNotes - API Flask de gestion de notes, stockées dans PostgreSQL."""
import os
import time

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False  # « Réviser » et non « Réviser »

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("POSTGRES_DB", "quicknotes"),
    "user": os.getenv("POSTGRES_USER", "notes"),
    "password": os.getenv("POSTGRES_PASSWORD", "notes"),
}


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


def init_db(retries=10, delay=2):
    """Crée la table au démarrage (avec quelques essais si la base n'est pas prête)."""
    for attempt in range(1, retries + 1):
        try:
            with get_conn() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS notes (
                        id SERIAL PRIMARY KEY,
                        text TEXT NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
                    )
                    """
                )
            return
        except psycopg2.OperationalError:
            print(f"Base indisponible (essai {attempt}/{retries}), nouvel essai dans {delay}s")
            time.sleep(delay)
    raise RuntimeError("Impossible de se connecter à PostgreSQL")


init_db()


@app.get("/health")
def health():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT 1")
    return jsonify(status="ok")


@app.get("/notes")
def list_notes():
    with get_conn() as conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute("SELECT id, text FROM notes ORDER BY id")
        return jsonify(cur.fetchall())


@app.post("/notes")
def create_note():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify(error="Le champ 'text' est obligatoire"), 400
    with get_conn() as conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute("INSERT INTO notes (text) VALUES (%s) RETURNING id, text", (text,))
        return jsonify(cur.fetchone()), 201


@app.delete("/notes/<int:note_id>")
def delete_note(note_id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
        if cur.rowcount == 0:
            return jsonify(error="Note introuvable"), 404
    return "", 204


@app.get("/")
def index():
    return INDEX_HTML


INDEX_HTML = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>QuickNotes</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:640px;margin:48px auto;padding:0 16px;background:#F5F7F4;color:#14213D}
 h1{margin-bottom:4px} p.sub{color:#4A5568;margin-top:0}
 form{display:flex;gap:8px;margin:24px 0} input{flex:1;padding:10px;font-size:16px;border:2px solid #D9E0E8;border-radius:8px}
 button{padding:10px 16px;font-size:16px;border:0;border-radius:8px;background:#1D63C7;color:#fff;cursor:pointer}
 li{display:flex;justify-content:space-between;align-items:center;background:#fff;border:2px solid #D9E0E8;border-radius:8px;padding:10px 14px;margin-bottom:8px;list-style:none}
 ul{padding:0} li button{background:#B3261E;padding:6px 10px;font-size:14px}
</style></head><body>
<h1>QuickNotes</h1><p class="sub">Nginx → Flask → PostgreSQL, orchestrés par Docker Compose</p>
<form id="f"><input id="t" placeholder="Nouvelle note…" required><button>Ajouter</button></form>
<ul id="l"></ul>
<script>
async function load(){
  const r = await fetch('/notes'); const notes = await r.json();
  const l = document.getElementById('l'); l.innerHTML='';
  for (const n of notes){
    const li=document.createElement('li'); const s=document.createElement('span'); s.textContent=n.text;
    const b=document.createElement('button'); b.textContent='Supprimer';
    b.onclick=async()=>{await fetch('/notes/'+n.id,{method:'DELETE'}); load();};
    li.append(s,b); l.append(li);
  }
}
document.getElementById('f').onsubmit=async e=>{
  e.preventDefault(); const t=document.getElementById('t');
  await fetch('/notes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t.value})});
  t.value=''; load();
};
load();
</script></body></html>"""
