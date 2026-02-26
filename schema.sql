PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS resenas_web;
DROP TABLE IF EXISTS comentarios_sociales;
DROP TABLE IF EXISTS encuestas;
DROP TABLE IF EXISTS clientes;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS fuentes_datos;

CREATE TABLE fuentes_datos (
    id_fuente      INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_fuente  TEXT NOT NULL UNIQUE,
    nombre_fuente  TEXT NOT NULL,
    tipo_fuente    TEXT,
    url_fuente     TEXT,
    descripcion    TEXT
);

CREATE TABLE productos (
    id_producto      INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_producto  TEXT NOT NULL UNIQUE,
    nombre_producto  TEXT NOT NULL,
    categoria        TEXT,
    precio           REAL,
    moneda           TEXT DEFAULT 'DOP',
    fecha_registro   TEXT
);

CREATE TABLE clientes (
    id_cliente      INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_cliente  TEXT NOT NULL UNIQUE,
    nombre_cliente  TEXT NOT NULL,
    email           TEXT,
    pais            TEXT,
    ciudad          TEXT,
    fecha_registro  TEXT
);

CREATE TABLE encuestas (
    id_encuesta     INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente      INTEGER NOT NULL,
    id_producto     INTEGER NOT NULL,
    id_fuente       INTEGER NOT NULL,
    fecha_encuesta  TEXT,
    puntuacion      INTEGER,
    comentario      TEXT,
    FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente),
    FOREIGN KEY (id_producto) REFERENCES productos(id_producto),
    FOREIGN KEY (id_fuente) REFERENCES fuentes_datos(id_fuente)
);

CREATE TABLE comentarios_sociales (
    id_comentario_social INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente           INTEGER,
    id_producto          INTEGER,
    id_fuente            INTEGER NOT NULL,
    red_social           TEXT,
    usuario_red          TEXT,
    fecha_publicacion    TEXT,
    texto                TEXT NOT NULL,
    sentimiento          TEXT,
    likes                INTEGER,
    FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente),
    FOREIGN KEY (id_producto) REFERENCES productos(id_producto),
    FOREIGN KEY (id_fuente) REFERENCES fuentes_datos(id_fuente)
);

CREATE TABLE resenas_web (
    id_resena      INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente     INTEGER,
    id_producto    INTEGER,
    id_fuente      INTEGER NOT NULL,
    sitio_web      TEXT,
    fecha_resena   TEXT,
    rating         REAL,
    titulo         TEXT,
    texto          TEXT NOT NULL,
    sentimiento    TEXT,
    FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente),
    FOREIGN KEY (id_producto) REFERENCES productos(id_producto),
    FOREIGN KEY (id_fuente) REFERENCES fuentes_datos(id_fuente)
);
