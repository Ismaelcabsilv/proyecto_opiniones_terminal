import sqlite3

DB="opiniones_clientes.db"
tables = ["fuentes_datos","productos","clientes","encuestas","comentarios_sociales","resenas_web"]

conn = sqlite3.connect(DB)
cur = conn.cursor()

print("=== CONTEO POR TABLA ===")
for t in tables:
    n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"{t}: {n}")

print("\n=== RESULT SET (10 filas por tabla) ===")
for t in tables:
    print(f"\n--- {t} ---")
    rows = cur.execute(f"SELECT * FROM {t} LIMIT 10").fetchall()
    cols = [d[0] for d in cur.description]
    print(" | ".join(cols))
    for r in rows:
        print(" | ".join("" if v is None else str(v) for v in r))

conn.close()
