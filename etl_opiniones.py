import sqlite3
import pandas as pd
import unicodedata
from pathlib import Path

DB_NAME = "opiniones_clientes.db"
DATA_DIR = Path("data")
SCHEMA_FILE = "schema.sql"


def log(msg: str) -> None:
    print(f"[INFO] {msg}")


def warn(msg: str) -> None:
    print(f"[WARN] {msg}")


def normalize_colname(name: str) -> str:
    s = str(name).strip().lower()
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    s = s.replace("/", "_").replace("-", "_").replace(" ", "_")
    while "__" in s:
        s = s.replace("__", "_")
    return s


def normalize_text(value):
    if pd.isna(value):
        return None
    s = str(value).strip()
    return s if s else None


def normalize_date(value):
    if pd.isna(value) or value is None:
        return None
    try:
        dt = pd.to_datetime(value, errors="coerce", dayfirst=False)
        if pd.isna(dt):
            dt = pd.to_datetime(value, errors="coerce", dayfirst=True)
        if pd.isna(dt):
            return None
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return None


def normalize_price(value):
    if pd.isna(value) or value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    s = s.replace("RD$", "").replace("US$", "").replace("$", "").replace(",", "")
    try:
        return float(s)
    except Exception:
        return None


def normalize_int(value):
    if pd.isna(value) or value is None or str(value).strip() == "":
        return None
    try:
        return int(float(str(value).strip()))
    except Exception:
        return None


def normalize_float(value):
    if pd.isna(value) or value is None or str(value).strip() == "":
        return None
    s = str(value).strip().replace(",", ".")
    try:
        return float(s)
    except Exception:
        return None


def load_csv(path: Path):
    if not path.exists():
        warn(f"No existe {path}. Se omite.")
        return None
    try:
        df = pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="latin-1")
    df.columns = [normalize_colname(c) for c in df.columns]
    return df


def pick(row, aliases, default=None):
    for a in aliases:
        if a in row and pd.notna(row[a]) and str(row[a]).strip() != "":
            return row[a]
    return default


def execute_schema(conn: sqlite3.Connection):
    with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
        sql = f.read()
    conn.executescript(sql)
    conn.commit()
    log("Schema SQL ejecutado correctamente.")


def get_lookup(conn, table: str, code_col: str, id_col: str):
    cur = conn.cursor()
    cur.execute(f"SELECT {code_col}, {id_col} FROM {table}")
    return {row[0]: row[1] for row in cur.fetchall() if row[0] is not None}


def load_fuentes(conn):
    path = DATA_DIR / "fuentes_datos.csv"
    df = load_csv(path)
    if df is None:
        return

    rows = []
    for _, r in df.drop_duplicates().iterrows():
        codigo = normalize_text(pick(r, ["codigo_fuente", "id_fuente", "fuente_id", "fuente"]))
        nombre = normalize_text(pick(r, ["nombre_fuente", "nombre", "source_name", "fuente_nombre"]))
        tipo = normalize_text(pick(r, ["tipo_fuente", "tipo", "source_type"]))
        url = normalize_text(pick(r, ["url_fuente", "url", "link"]))
        desc = normalize_text(pick(r, ["descripcion", "detalle", "observacion", "notes"]))

        if not codigo:
            codigo = f"FUENTE_{len(rows)+1}"
        if not nombre:
            nombre = codigo

        rows.append((codigo, nombre, tipo, url, desc))

    cur = conn.cursor()
    cur.executemany(
        """
        INSERT OR IGNORE INTO fuentes_datos (codigo_fuente, nombre_fuente, tipo_fuente, url_fuente, descripcion)
        VALUES (?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    log("Fuentes cargadas.")


def load_productos(conn):
    path = DATA_DIR / "productos.csv"
    df = load_csv(path)
    if df is None:
        return

    df = df.drop_duplicates()
    rows = []
    for _, r in df.iterrows():
        codigo = normalize_text(pick(r, ["codigo_producto", "id_producto", "producto_id", "sku", "codigo"]))
        nombre = normalize_text(pick(r, ["nombre_producto", "producto", "nombre"]))
        categoria = normalize_text(pick(r, ["categoria", "category"]))
        precio = normalize_price(pick(r, ["precio", "price", "precio_unitario"]))
        moneda = normalize_text(pick(r, ["moneda", "currency"], "DOP"))
        fecha_reg = normalize_date(pick(r, ["fecha_registro", "fecha", "created_at"]))

        if not codigo and nombre:
            codigo = f"PROD_{abs(hash(nombre)) % 10**8}"
        if not (codigo and nombre):
            continue

        rows.append((codigo, nombre, categoria, precio, moneda, fecha_reg))

    cur = conn.cursor()
    cur.executemany(
        """
        INSERT OR IGNORE INTO productos (codigo_producto, nombre_producto, categoria, precio, moneda, fecha_registro)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    log("Productos cargados.")


def load_clientes(conn):
    path = DATA_DIR / "clientes.csv"
    df = load_csv(path)
    if df is None:
        return

    df = df.drop_duplicates()
    rows = []
    for _, r in df.iterrows():
        codigo = normalize_text(pick(r, ["codigo_cliente", "id_cliente", "cliente_id", "codigo"]))
        nombre = normalize_text(pick(r, ["nombre_cliente", "cliente", "nombre"]))
        email = normalize_text(pick(r, ["email", "correo", "correo_electronico"]))
        pais = normalize_text(pick(r, ["pais", "country"]))
        ciudad = normalize_text(pick(r, ["ciudad", "city"]))
        fecha_reg = normalize_date(pick(r, ["fecha_registro", "fecha", "created_at"]))

        if not codigo:
            base = email or nombre
            if base:
                codigo = f"CLI_{abs(hash(base)) % 10**8}"
        if not nombre:
            nombre = codigo

        if not codigo:
            continue

        rows.append((codigo, nombre, email, pais, ciudad, fecha_reg))

    cur = conn.cursor()
    cur.executemany(
        """
        INSERT OR IGNORE INTO clientes (codigo_cliente, nombre_cliente, email, pais, ciudad, fecha_registro)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    log("Clientes cargados.")


def load_encuestas(conn):
    path = DATA_DIR / "encuestas.csv"
    df = load_csv(path)
    if df is None:
        return

    clientes = get_lookup(conn, "clientes", "codigo_cliente", "id_cliente")
    productos = get_lookup(conn, "productos", "codigo_producto", "id_producto")
    fuentes = get_lookup(conn, "fuentes_datos", "codigo_fuente", "id_fuente")

    df = df.drop_duplicates()
    rows = []
    skipped = 0

    for _, r in df.iterrows():
        cod_cliente = normalize_text(pick(r, ["codigo_cliente", "cliente_id", "id_cliente"]))
        cod_producto = normalize_text(pick(r, ["codigo_producto", "producto_id", "id_producto"]))
        cod_fuente = normalize_text(pick(r, ["codigo_fuente", "fuente_id", "id_fuente"]))
        fecha = normalize_date(pick(r, ["fecha_encuesta", "fecha", "created_at"]))
        puntuacion = normalize_int(pick(r, ["puntuacion", "calificacion", "score", "rating"]))
        comentario = normalize_text(pick(r, ["comentario", "observacion", "texto"]))

        id_cliente = clientes.get(cod_cliente) if cod_cliente else None
        id_producto = productos.get(cod_producto) if cod_producto else None
        id_fuente = fuentes.get(cod_fuente) if cod_fuente else None

        if id_cliente is None or id_producto is None or id_fuente is None:
            skipped += 1
            continue

        rows.append((id_cliente, id_producto, id_fuente, fecha, puntuacion, comentario))

    cur = conn.cursor()
    cur.executemany(
        """
        INSERT INTO encuestas (id_cliente, id_producto, id_fuente, fecha_encuesta, puntuacion, comentario)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    log(f"Encuestas cargadas: {len(rows)} | omitidas por FK: {skipped}")


def load_comentarios_sociales(conn):
    path = DATA_DIR / "comentarios_sociales.csv"
    df = load_csv(path)
    if df is None:
        return

    clientes = get_lookup(conn, "clientes", "codigo_cliente", "id_cliente")
    productos = get_lookup(conn, "productos", "codigo_producto", "id_producto")
    fuentes = get_lookup(conn, "fuentes_datos", "codigo_fuente", "id_fuente")

    subset_cols = [c for c in ["texto", "comentario", "fecha_publicacion", "fecha"] if c in df.columns]
    df = df.drop_duplicates(subset=subset_cols) if subset_cols else df.drop_duplicates()

    rows = []
    skipped = 0

    for _, r in df.iterrows():
        cod_cliente = normalize_text(pick(r, ["codigo_cliente", "cliente_id", "id_cliente"]))
        cod_producto = normalize_text(pick(r, ["codigo_producto", "producto_id", "id_producto"]))
        cod_fuente = normalize_text(pick(r, ["codigo_fuente", "fuente_id", "id_fuente"]))
        red_social = normalize_text(pick(r, ["red_social", "red", "plataforma", "social_network"]))
        usuario_red = normalize_text(pick(r, ["usuario_red", "usuario", "author", "handle"]))
        fecha = normalize_date(pick(r, ["fecha_publicacion", "fecha", "created_at"]))
        texto = normalize_text(pick(r, ["texto", "comentario", "contenido", "mensaje"]))
        sentimiento = normalize_text(pick(r, ["sentimiento", "sentiment"]))
        likes = normalize_int(pick(r, ["likes", "me_gusta", "reacciones"]))

        id_cliente = clientes.get(cod_cliente) if cod_cliente else None
        id_producto = productos.get(cod_producto) if cod_producto else None
        id_fuente = fuentes.get(cod_fuente) if cod_fuente else None

        if id_fuente is None or not texto:
            skipped += 1
            continue

        rows.append((id_cliente, id_producto, id_fuente, red_social, usuario_red, fecha, texto, sentimiento, likes))

    cur = conn.cursor()
    cur.executemany(
        """
        INSERT INTO comentarios_sociales
        (id_cliente, id_producto, id_fuente, red_social, usuario_red, fecha_publicacion, texto, sentimiento, likes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    log(f"Comentarios sociales cargados: {len(rows)} | omitidos: {skipped}")


def load_resenas_web(conn):
    path = DATA_DIR / "resenas_web.csv"
    df = load_csv(path)
    if df is None:
        return

    clientes = get_lookup(conn, "clientes", "codigo_cliente", "id_cliente")
    productos = get_lookup(conn, "productos", "codigo_producto", "id_producto")
    fuentes = get_lookup(conn, "fuentes_datos", "codigo_fuente", "id_fuente")

    subset_cols = [c for c in ["texto", "resena", "fecha_resena", "fecha"] if c in df.columns]
    df = df.drop_duplicates(subset=subset_cols) if subset_cols else df.drop_duplicates()

    rows = []
    skipped = 0

    for _, r in df.iterrows():
        cod_cliente = normalize_text(pick(r, ["codigo_cliente", "cliente_id", "id_cliente"]))
        cod_producto = normalize_text(pick(r, ["codigo_producto", "producto_id", "id_producto"]))
        cod_fuente = normalize_text(pick(r, ["codigo_fuente", "fuente_id", "id_fuente"]))
        sitio_web = normalize_text(pick(r, ["sitio_web", "website", "portal", "sitio"]))
        fecha = normalize_date(pick(r, ["fecha_resena", "fecha", "created_at"]))
        rating = normalize_float(pick(r, ["rating", "calificacion", "score", "puntuacion"]))
        titulo = normalize_text(pick(r, ["titulo", "title"]))
        texto = normalize_text(pick(r, ["texto", "resena", "comentario", "contenido"]))
        sentimiento = normalize_text(pick(r, ["sentimiento", "sentiment"]))

        id_cliente = clientes.get(cod_cliente) if cod_cliente else None
        id_producto = productos.get(cod_producto) if cod_producto else None
        id_fuente = fuentes.get(cod_fuente) if cod_fuente else None

        if id_fuente is None or not texto:
            skipped += 1
            continue

        rows.append((id_cliente, id_producto, id_fuente, sitio_web, fecha, rating, titulo, texto, sentimiento))

    cur = conn.cursor()
    cur.executemany(
        """
        INSERT INTO resenas_web
        (id_cliente, id_producto, id_fuente, sitio_web, fecha_resena, rating, titulo, texto, sentimiento)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    log(f"Reseñas web cargadas: {len(rows)} | omitidas: {skipped}")


def show_counts(conn):
    cur = conn.cursor()
    print("\n=== RESUMEN DE REGISTROS ===")
    for t in ["fuentes_datos", "productos", "clientes", "encuestas", "comentarios_sociales", "resenas_web"]:
        n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"{t}: {n}")


def main():
    if not Path(SCHEMA_FILE).exists():
        raise FileNotFoundError(f"No se encontró {SCHEMA_FILE} en la carpeta actual")

    if not DATA_DIR.exists():
        warn("No existe la carpeta data/. Créala y coloca los CSV.")
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")

    execute_schema(conn)
    load_fuentes(conn)
    load_productos(conn)
    load_clientes(conn)
    load_encuestas(conn)
    load_comentarios_sociales(conn)
    load_resenas_web(conn)

    show_counts(conn)
    conn.close()
    log("Proceso ETL finalizado.")


if __name__ == "__main__":
    main()
